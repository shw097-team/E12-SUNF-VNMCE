"""A-to-B handoff contract.

The handoff carries the same candidate identity as the SBB envelope, preserves
the frozen A-surface intent without loss, and ends only in ``HANDED_OFF``.
It never creates acceptance authority or a second authority root.
"""

from __future__ import annotations

import copy
from typing import Any, Mapping, Sequence

from .intent import validate_intent_card
from .primitives import (
    CLAIM_CEILING,
    SHA256_RE,
    STATUS_HANDED_OFF,
    digest_obj,
    guard_forbidden_claims,
    normalize_sha256,
    prefixed_sha256_text,
    refuse,
)
from .sbb import (
    REQUIRED_TRUTH_REF_TYPES,
    derive_candidate_identity,
    validate_sbb_envelope,
)

HANDOFF_SCHEMA = "MAKER-A-TO-B-HANDOFF/1"
LOSS_CHECK_SCHEMA = "MAKER-LOSS-CHECK/1"
PHASE_BUILD = "A_TO_B_HANDOFF"
PHASE_B = "B_HANDOFF_CHECK"


def _component_summary(components: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    return sorted(
        (
            {
                "component_id": item["component_id"],
                "source_id": item["source_id"],
                "sha256": item["sha256"],
                "reuse_mode": item["reuse_mode"],
            }
            for item in components
        ),
        key=lambda row: row["component_id"],
    )


def _preserved_intent(card: Mapping[str, Any]) -> dict[str, Any]:
    keys = (
        "intent_verbatim",
        "intent_hash",
        "scope",
        "acceptance_definition",
        "budget",
        "assumptions",
        "assumption_lock",
        "readback",
        "ambiguity_check",
    )
    return {key: copy.deepcopy(card[key]) for key in keys}


def _internal_loss_checks(
    *,
    preserved: Mapping[str, Any],
    truth_refs: Sequence[Mapping[str, Any]],
    reused_component_summary: Sequence[Mapping[str, Any]],
    intent_card_digest: str,
    intent_hash: str,
    candidate_id: str,
    candidate_identity: str,
    authority_root: Mapping[str, Any],
) -> dict[str, bool]:
    verbatim = preserved.get("intent_verbatim")
    verbatim_ok = (
        isinstance(verbatim, str)
        and bool(verbatim.strip())
        and preserved.get("intent_hash") == prefixed_sha256_text(verbatim)
        and preserved.get("intent_hash") == intent_hash
    )

    scope = preserved.get("scope")
    scope_ok = False
    if isinstance(scope, Mapping) and isinstance(scope.get("scope_digest"), str):
        scope_core = {k: v for k, v in scope.items() if k != "scope_digest"}
        scope_ok = scope["scope_digest"] == digest_obj(scope_core)

    acceptance = preserved.get("acceptance_definition")
    acceptance_ok = False
    if isinstance(acceptance, Mapping):
        acceptance_core = {
            "criteria": acceptance.get("criteria"),
            "denominator": acceptance.get("denominator"),
            "mandatory_criteria_count": acceptance.get("mandatory_criteria_count"),
        }
        acceptance_ok = (
            acceptance.get("frozen_before_work") is True
            and acceptance.get("frozen") is True
            and acceptance.get("maker_is_acceptor") is False
            and acceptance.get("frozen_digest") == digest_obj(acceptance_core)
        )

    budget = preserved.get("budget")
    budget_ok = False
    if isinstance(budget, Mapping) and isinstance(budget.get("budget_digest"), str):
        budget_core = {k: v for k, v in budget.items() if k != "budget_digest"}
        budget_ok = (
            budget.get("real_cost") == 0
            and budget.get("real_spend") == 0
            and budget["budget_digest"] == digest_obj(budget_core)
        )

    assumptions = preserved.get("assumptions")
    assumption_lock = preserved.get("assumption_lock")
    assumptions_ok = False
    if isinstance(assumptions, list) and isinstance(assumption_lock, Mapping):
        lock_core = {
            "locked": True,
            "assumptions": assumptions,
            "policy": "ASSUMPTIONS_LOCKED_AS_UNVERIFIED_NO_SILENT_PROMOTION",
        }
        assumptions_ok = (
            assumption_lock.get("locked") is True
            and assumption_lock.get("lock_digest") == digest_obj(lock_core)
        )

    present_truth_types = {
        str(ref.get("truth_type"))
        for ref in truth_refs
        if isinstance(ref, Mapping)
    }
    truth_complete = all(role in present_truth_types for role in REQUIRED_TRUTH_REF_TYPES)
    truth_hashes_ok = bool(truth_refs) and all(
        isinstance(ref, Mapping)
        and ref.get("admitted") is True
        and isinstance(ref.get("sha256"), str)
        and SHA256_RE.fullmatch(ref["sha256"]) is not None
        for ref in truth_refs
    )
    components_ok = bool(reused_component_summary) and all(
        isinstance(comp, Mapping)
        and isinstance(comp.get("sha256"), str)
        and SHA256_RE.fullmatch(comp["sha256"]) is not None
        for comp in reused_component_summary
    )

    replayed_id, replayed_identity = derive_candidate_identity(
        {"card_digest": intent_card_digest, "intent_hash": intent_hash},
        reused_component_summary,
        truth_refs,
    )
    identity_ok = (
        replayed_id == candidate_id
        and replayed_identity == candidate_identity
    )
    authority_ok = (
        authority_root.get("authority_root_count") == 1
        and authority_root.get("root_id") == candidate_id
        and authority_root.get("root_digest") == candidate_identity
        and authority_root.get("second_authority_root_created") is False
        and authority_root.get("acceptance_authority_created") is False
        and authority_root.get("release_authority_created") is False
    )

    return {
        "owner_verbatim_preserved": verbatim_ok,
        "scope_preserved": scope_ok,
        "acceptance_frozen_preserved": bool(acceptance_ok),
        "budget_preserved": budget_ok,
        "assumptions_locked_preserved": assumptions_ok,
        "truth_refs_complete": truth_complete,
        "truth_ref_hashes_present": truth_hashes_ok,
        "reused_component_hashes_present": components_ok,
        "candidate_identity_replayed": identity_ok,
        "single_authority_root": authority_ok,
    }


def _loss_check_from_checks(checks: Mapping[str, bool]) -> dict[str, Any]:
    losses = sorted(key for key, ok in checks.items() if not ok)
    core = {
        "schema": LOSS_CHECK_SCHEMA,
        "checks": dict(checks),
        "loss_count": len(losses),
        "loss_items": losses,
        "status": (
            "NO_LOSS_DETECTED_CANDIDATE_ONLY"
            if not losses
            else "LOSS_DETECTED"
        ),
        "candidate_only": True,
    }
    return {**core, "loss_check_digest": digest_obj(core)}


def build_handoff(
    intent_card: Mapping[str, Any],
    sbb_envelope: Mapping[str, Any],
) -> dict[str, Any]:
    """Build the A-to-B handoff; success terminal state is only HANDED_OFF."""

    card = validate_intent_card(intent_card)
    envelope = validate_sbb_envelope(sbb_envelope)

    if (
        envelope.get("intent_card_digest") != card.get("card_digest")
        or envelope.get("intent_hash") != card.get("intent_hash")
        or envelope.get("intent_card_id") != card.get("intent_card_id")
        or envelope.get("intent_binding_id") != card.get("intent_binding_id")
    ):
        refuse(
            "HANDOFF_CANDIDATE_IDENTITY_MISMATCH",
            PHASE_BUILD,
            str(card.get("intent_card_id", "intent_card")),
            "SBB envelope does not bind the same intent card identity",
        )

    truth_refs = copy.deepcopy(envelope.get("truth_refs", []))
    present_types = {
        str(ref.get("truth_type"))
        for ref in truth_refs
        if isinstance(ref, Mapping)
    }
    missing_types = [
        role for role in REQUIRED_TRUTH_REF_TYPES if role not in present_types
    ]
    if missing_types:
        refuse(
            "HANDOFF_TRUTH_REF_INCOMPLETE",
            PHASE_BUILD,
            str(card["intent_card_id"]),
            "missing required truth refs: " + ", ".join(missing_types),
        )
    if not all(
        isinstance(ref, Mapping)
        and ref.get("admitted") is True
        and isinstance(ref.get("sha256"), str)
        and SHA256_RE.fullmatch(ref["sha256"]) is not None
        for ref in truth_refs
    ):
        refuse(
            "HANDOFF_TRUTH_REF_INCOMPLETE",
            PHASE_BUILD,
            str(card["intent_card_id"]),
            "truth refs must be admitted with real sha256 values",
        )

    candidate_id = str(envelope["candidate_id"])
    candidate_identity = str(envelope["candidate_identity"])
    expected_id, expected_identity = derive_candidate_identity(
        card,
        envelope["reused_components"],
        truth_refs,
    )
    if (
        envelope["candidate_id"] != expected_id
        or envelope["candidate_identity"] != expected_identity
    ):
        refuse(
            "HANDOFF_CANDIDATE_IDENTITY_MISMATCH",
            PHASE_BUILD,
            candidate_id,
            "SBB envelope candidate identity does not replay from the intent card",
        )

    preserved = _preserved_intent(card)
    component_summary = _component_summary(envelope["reused_components"])
    authority_root = {
        "root_kind": "SINGLE_CANDIDATE_IDENTITY_ROOT",
        "root_id": candidate_id,
        "root_digest": candidate_identity,
        "authority_root_count": 1,
        "second_authority_root_created": False,
        "acceptance_authority_created": False,
        "release_authority_created": False,
    }
    checks = _internal_loss_checks(
        preserved=preserved,
        truth_refs=truth_refs,
        reused_component_summary=component_summary,
        intent_card_digest=str(card["card_digest"]),
        intent_hash=str(card["intent_hash"]),
        candidate_id=candidate_id,
        candidate_identity=candidate_identity,
        authority_root=authority_root,
    )
    # Exact preservation from A card to handoff is checked before sealing.
    for section in (
        "intent_verbatim",
        "scope",
        "acceptance_definition",
        "budget",
        "assumptions",
        "assumption_lock",
        "readback",
        "ambiguity_check",
    ):
        checks[f"card_section_{section}_copied"] = (
            preserved.get(section) == card.get(section)
        )
    loss_check = _loss_check_from_checks(checks)
    if loss_check["loss_count"] != 0:
        refuse(
            "HANDOFF_LOSS_DETECTED",
            PHASE_BUILD,
            candidate_id,
            "loss check failed: " + ", ".join(loss_check["loss_items"]),
        )

    acceptance_block = {
        "maker_is_acceptor": False,
        "candidate_accepted": False,
        "acceptance_created": False,
        "owner_acceptance_status": "NOT_SIGNED_BY_MAKER",
        "acceptance_authority": "OWNER_OR_INDEPENDENT_ACCEPTOR",
        "release_created": False,
        "completion_created": False,
    }
    core: dict[str, Any] = {
        "schema": HANDOFF_SCHEMA,
        "claim_ceiling": CLAIM_CEILING,
        "status": STATUS_HANDED_OFF,
        "terminal_state": STATUS_HANDED_OFF,
        "candidate_id": candidate_id,
        "candidate_identity": candidate_identity,
        "intent_card_id": card["intent_card_id"],
        "intent_binding_id": card["intent_binding_id"],
        "intent_card_digest": card["card_digest"],
        "intent_hash": card["intent_hash"],
        "sbb_envelope_digest": envelope["envelope_digest"],
        "reuse_receipt_id": envelope["reuse_receipt"]["receipt_id"],
        "preserved_intent": preserved,
        "truth_refs": truth_refs,
        "reused_component_summary": component_summary,
        "loss_check": loss_check,
        "authority_root": authority_root,
        "acceptance": acceptance_block,
        "downstream_contract": {
            "b_must_verify_truth_refs": True,
            "missing_truth_ref_result": "NACK",
            "maker_remains_candidate_only": True,
            "acceptance_authority": "OWNER_OR_INDEPENDENT_ACCEPTOR",
        },
    }
    handoff_id = "HO-" + digest_obj(core)[7:23].upper()
    handoff = {**core, "handoff_id": handoff_id}
    handoff["handoff_digest"] = digest_obj(handoff)
    validate_handoff(handoff, intent_card=card, sbb_envelope=envelope)
    return handoff


def validate_handoff(
    handoff: Mapping[str, Any],
    *,
    intent_card: Mapping[str, Any] | None = None,
    sbb_envelope: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate handoff integrity, single-root authority, and non-loss."""

    if not isinstance(handoff, Mapping):
        refuse("HANDOFF_INVALID", PHASE_BUILD, "handoff", "handoff must be an object")
    h = copy.deepcopy(dict(handoff))
    subject_ref = str(h.get("handoff_id") or "handoff")
    guard_forbidden_claims(h, phase=PHASE_BUILD, subject_ref=subject_ref)

    if h.get("schema") != HANDOFF_SCHEMA:
        refuse("HANDOFF_INVALID", PHASE_BUILD, subject_ref, "wrong handoff schema")
    if h.get("claim_ceiling") != CLAIM_CEILING:
        refuse("HANDOFF_INVALID", PHASE_BUILD, subject_ref, "claim_ceiling must be TEST_ENV_ONLY")
    if h.get("status") != STATUS_HANDED_OFF or h.get("terminal_state") != STATUS_HANDED_OFF:
        refuse(
            "HANDOFF_INVALID_STATUS",
            PHASE_BUILD,
            subject_ref,
            "successful handoff terminal state must be HANDED_OFF",
        )

    authority_root = h.get("authority_root")
    if not isinstance(authority_root, Mapping):
        refuse("HANDOFF_INVALID", PHASE_BUILD, subject_ref, "authority_root is missing")
    if (
        authority_root.get("authority_root_count") != 1
        or authority_root.get("root_id") != h.get("candidate_id")
        or authority_root.get("root_digest") != h.get("candidate_identity")
        or authority_root.get("second_authority_root_created") is not False
        or authority_root.get("acceptance_authority_created") is not False
        or authority_root.get("release_authority_created") is not False
    ):
        refuse(
            "HANDOFF_SECOND_AUTHORITY_ROOT_FORBIDDEN",
            PHASE_BUILD,
            subject_ref,
            "handoff must keep one candidate authority root and no second authority root",
        )

    acceptance = h.get("acceptance")
    if not isinstance(acceptance, Mapping):
        refuse("HANDOFF_INVALID", PHASE_BUILD, subject_ref, "acceptance block is missing")
    if (
        acceptance.get("maker_is_acceptor") is not False
        or acceptance.get("candidate_accepted") is not False
        or acceptance.get("acceptance_created") is not False
        or acceptance.get("release_created") is not False
        or acceptance.get("completion_created") is not False
    ):
        refuse(
            "MAKER_SELF_ACCEPTANCE_FORBIDDEN",
            PHASE_BUILD,
            subject_ref,
            "handoff must not create acceptance, release, or completion",
        )

    preserved = h.get("preserved_intent")
    if not isinstance(preserved, Mapping):
        refuse("HANDOFF_LOSS_DETECTED", PHASE_BUILD, subject_ref, "preserved_intent is missing")
    truth_refs = h.get("truth_refs")
    if not isinstance(truth_refs, list) or not truth_refs:
        refuse(
            "HANDOFF_TRUTH_REF_INCOMPLETE",
            PHASE_BUILD,
            subject_ref,
            "handoff truth refs are missing",
        )
    present_types = {
        str(ref.get("truth_type"))
        for ref in truth_refs
        if isinstance(ref, Mapping)
    }
    missing_types = [role for role in REQUIRED_TRUTH_REF_TYPES if role not in present_types]
    if missing_types:
        refuse(
            "HANDOFF_TRUTH_REF_INCOMPLETE",
            PHASE_BUILD,
            subject_ref,
            "handoff missing required truth refs: " + ", ".join(missing_types),
        )

    component_summary = h.get("reused_component_summary")
    if not isinstance(component_summary, list) or not component_summary:
        refuse("HANDOFF_LOSS_DETECTED", PHASE_BUILD, subject_ref, "reused component summary missing")

    checks = _internal_loss_checks(
        preserved=preserved,
        truth_refs=truth_refs,
        reused_component_summary=component_summary,
        intent_card_digest=str(h.get("intent_card_digest", "")),
        intent_hash=str(h.get("intent_hash", "")),
        candidate_id=str(h.get("candidate_id", "")),
        candidate_identity=str(h.get("candidate_identity", "")),
        authority_root=authority_root,
    )
    loss_check = _loss_check_from_checks(checks)
    stored_loss = h.get("loss_check")
    if not isinstance(stored_loss, Mapping):
        refuse("HANDOFF_LOSS_DETECTED", PHASE_BUILD, subject_ref, "loss_check is missing")
    stored_checks = stored_loss.get("checks")
    if (
        stored_loss.get("status") != "NO_LOSS_DETECTED_CANDIDATE_ONLY"
        or stored_loss.get("loss_count") != 0
        or stored_loss.get("loss_items") != []
        or not isinstance(stored_checks, Mapping)
        or any(value is not True for value in stored_checks.values())
        or any(value is not True for value in checks.values())
    ):
        failed = sorted(
            key
            for key, ok in {**checks, **(stored_checks if isinstance(stored_checks, Mapping) else {})}.items()
            if ok is not True
        )
        refuse(
            "HANDOFF_LOSS_DETECTED",
            PHASE_BUILD,
            subject_ref,
            "loss check failed: " + (", ".join(failed) if failed else "loss_check_inconsistent"),
        )
    stored_without_digest = {k: v for k, v in stored_loss.items() if k != "loss_check_digest"}
    if stored_loss.get("loss_check_digest") != digest_obj(stored_without_digest):
        refuse("HANDOFF_LOSS_DETECTED", PHASE_BUILD, subject_ref, "loss_check_digest mismatch")

    if intent_card is not None:
        card = validate_intent_card(intent_card)
        if (
            h.get("intent_card_digest") != card["card_digest"]
            or h.get("intent_hash") != card["intent_hash"]
            or h.get("intent_card_id") != card["intent_card_id"]
            or h.get("intent_binding_id") != card["intent_binding_id"]
        ):
            refuse(
                "HANDOFF_CANDIDATE_IDENTITY_MISMATCH",
                PHASE_BUILD,
                subject_ref,
                "handoff is not bound to the supplied intent card",
            )
        for section in (
            "intent_verbatim",
            "intent_hash",
            "scope",
            "acceptance_definition",
            "budget",
            "assumptions",
            "assumption_lock",
            "readback",
            "ambiguity_check",
        ):
            if preserved.get(section) != card.get(section):
                refuse(
                    "HANDOFF_LOSS_DETECTED",
                    PHASE_BUILD,
                    subject_ref,
                    f"intent section {section} differs between card and handoff",
                )
        replayed_id, replayed_identity = derive_candidate_identity(
            card,
            component_summary,
            truth_refs,
        )
        if (
            h.get("candidate_id") != replayed_id
            or h.get("candidate_identity") != replayed_identity
        ):
            refuse(
                "HANDOFF_CANDIDATE_IDENTITY_MISMATCH",
                PHASE_BUILD,
                subject_ref,
                "handoff candidate identity does not replay from intent card",
            )

    if sbb_envelope is not None:
        envelope = validate_sbb_envelope(sbb_envelope)
        if (
            h.get("sbb_envelope_digest") != envelope["envelope_digest"]
            or h.get("candidate_id") != envelope["candidate_id"]
            or h.get("candidate_identity") != envelope["candidate_identity"]
            or h.get("intent_card_digest") != envelope["intent_card_digest"]
            or h.get("intent_hash") != envelope["intent_hash"]
            or truth_refs != envelope["truth_refs"]
            or component_summary != _component_summary(envelope["reused_components"])
        ):
            refuse(
                "HANDOFF_CANDIDATE_IDENTITY_MISMATCH",
                PHASE_BUILD,
                subject_ref,
                "handoff does not match the supplied SBB envelope",
            )

    expected_id = "HO-" + digest_obj(
        {k: v for k, v in h.items() if k not in {"handoff_id", "handoff_digest"}}
    )[7:23].upper()
    if h.get("handoff_id") != expected_id:
        refuse("HANDOFF_DIGEST_MISMATCH", PHASE_BUILD, subject_ref, "handoff_id mismatch")
    without_digest = {k: v for k, v in h.items() if k != "handoff_digest"}
    if h.get("handoff_digest") != digest_obj(without_digest):
        refuse("HANDOFF_DIGEST_MISMATCH", PHASE_BUILD, subject_ref, "handoff_digest mismatch")
    return h


def _normalize_b_truth_refs(
    b_truth_refs: Any,
    *,
    subject_ref: str,
) -> dict[str, str | None]:
    """Return mapping of truth_ref_id -> optional normalized hash."""

    mapping: dict[str, str | None] = {}
    if isinstance(b_truth_refs, Mapping):
        for key, value in b_truth_refs.items():
            ref_id = str(key)
            if isinstance(value, Mapping):
                raw_hash = value.get("sha256", value.get("hash"))
            else:
                raw_hash = value
            if raw_hash is None or raw_hash == "":
                mapping[ref_id] = None
            else:
                mapping[ref_id] = normalize_sha256(
                    raw_hash,
                    phase=PHASE_B,
                    subject_ref=subject_ref,
                    code="HANDOFF_TRUTH_REF_HASH_MISMATCH",
                )
        return mapping
    if isinstance(b_truth_refs, (list, tuple, set)):
        for item in b_truth_refs:
            if isinstance(item, str):
                mapping[item] = None
            elif isinstance(item, Mapping):
                ref_id = item.get("truth_ref_id", item.get("id"))
                if not isinstance(ref_id, str) or not ref_id.strip():
                    refuse(
                        "HANDOFF_TRUTH_REF_HASH_MISMATCH",
                        PHASE_B,
                        subject_ref,
                        "B truth ref object needs truth_ref_id",
                    )
                raw_hash = item.get("sha256", item.get("hash"))
                if raw_hash is None or raw_hash == "":
                    mapping[ref_id] = None
                else:
                    mapping[ref_id] = normalize_sha256(
                        raw_hash,
                        phase=PHASE_B,
                        subject_ref=subject_ref,
                        code="HANDOFF_TRUTH_REF_HASH_MISMATCH",
                    )
            else:
                refuse(
                    "HANDOFF_TRUTH_REF_HASH_MISMATCH",
                    PHASE_B,
                    subject_ref,
                    "B truth refs must be ids or objects",
                )
        return mapping
    refuse(
        "HANDOFF_TRUTH_REF_HASH_MISMATCH",
        PHASE_B,
        subject_ref,
        "B truth refs must be a mapping or list",
    )


def b_check_handoff(
    handoff: Mapping[str, Any],
    b_truth_refs: Any,
    *,
    intent_card: Mapping[str, Any] | None = None,
    sbb_envelope: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """B-side handoff gate: ACK returns HANDED_OFF, missing truth refs NACK."""

    h = validate_handoff(handoff, intent_card=intent_card, sbb_envelope=sbb_envelope)
    subject_ref = str(h["handoff_id"])
    b_map = _normalize_b_truth_refs(b_truth_refs, subject_ref=subject_ref)

    missing: list[str] = []
    mismatched: list[str] = []
    verified: list[str] = []
    for ref in h["truth_refs"]:
        ref_id = str(ref["truth_ref_id"])
        if ref_id not in b_map:
            missing.append(ref_id)
            continue
        b_hash = b_map[ref_id]
        if b_hash is not None and b_hash != ref["sha256"]:
            mismatched.append(ref_id)
            continue
        verified.append(ref_id)

    if missing or mismatched:
        code = (
            "HANDOFF_TRUTH_REF_MISSING"
            if missing
            else "HANDOFF_TRUTH_REF_HASH_MISMATCH"
        )
        reason_parts: list[str] = []
        if missing:
            reason_parts.append("missing truth refs: " + ", ".join(sorted(missing)))
        if mismatched:
            reason_parts.append("hash mismatch truth refs: " + ", ".join(sorted(mismatched)))
        reason = "; ".join(reason_parts)
        return {
            "schema": "MAKER-B-HANDOFF-NACK/1",
            "decision": "NACK",
            "status": "NACK",
            "code": code,
            "phase": PHASE_B,
            "subject_ref": subject_ref,
            "reason": reason,
            "evidence_ref": str(h["handoff_digest"]),
            "retryable": False,
            "handoff_id": subject_ref,
            "candidate_id": h["candidate_id"],
            "candidate_identity": h["candidate_identity"],
            "missing_truth_refs": sorted(missing),
            "hash_mismatch_truth_refs": sorted(mismatched),
            "handed_off": False,
            "acceptance_created": False,
            "second_authority_root_created": False,
            "claim_ceiling": CLAIM_CEILING,
        }

    return {
        "schema": "MAKER-B-HANDOFF-ACK/1",
        "decision": "ACK",
        "status": STATUS_HANDED_OFF,
        "handoff_id": subject_ref,
        "candidate_id": h["candidate_id"],
        "candidate_identity": h["candidate_identity"],
        "truth_refs_verified": sorted(verified),
        "truth_ref_count": len(verified),
        "maker_is_acceptor": False,
        "candidate_accepted": False,
        "acceptance_created": False,
        "second_authority_root_created": False,
        "ack_scope": "HANDOFF_RECEIPT_ONLY_NOT_ACCEPTANCE",
        "claim_ceiling": CLAIM_CEILING,
    }


__all__ = [
    "HANDOFF_SCHEMA",
    "LOSS_CHECK_SCHEMA",
    "b_check_handoff",
    "build_handoff",
    "validate_handoff",
]
