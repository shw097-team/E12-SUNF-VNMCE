"""COMPOSE orchestrator.

Combines A intent compilation, admitted-source SBB reuse, and the A-to-B
handoff into one Artifact Candidate. It writes no code and performs no
acceptance or completion.
"""

from __future__ import annotations

import copy
from typing import Any, Mapping, Sequence

from .handoff import build_handoff, validate_handoff
from .intent import compile_intent_card, validate_intent_card
from .primitives import (
    ARTIFICIAL_LEVEL,
    CLAIM_CEILING,
    OS_LEVEL_ARTIFICIAL_CLAIM,
    STATUS_CANDIDATE_ONLY,
    STATUS_HANDED_OFF,
    digest_obj,
    guard_forbidden_claims,
    refuse,
)
from .registry import SourceRegistry
from .sbb import build_sbb_envelope, validate_sbb_envelope

ARTIFACT_CANDIDATE_SCHEMA = "MAKER-ARTIFACT-CANDIDATE/1"
COMPOSE_RECEIPT_SCHEMA = "MAKER-COMPOSE-RECEIPT/1"
PHASE = "COMPOSE"


def compose_candidate(
    intent_input: Mapping[str, Any],
    *,
    registry: SourceRegistry,
    component_specs: Sequence[Mapping[str, Any]],
    truth_specs: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Compose an Artifact Candidate using only existing admitted assets."""

    if not isinstance(intent_input, Mapping):
        refuse("COMPOSE_INPUT_INVALID", PHASE, "intent_input", "intent_input must be an object")
    guard_forbidden_claims(intent_input, phase=PHASE, subject_ref="compose_input")
    mode = intent_input.get("mode", "COMPOSE")
    if mode != "COMPOSE":
        refuse(
            "COMPOSE_MODE_ONLY",
            PHASE,
            "intent_input",
            "this thin slice supports COMPOSE mode only",
        )
    if intent_input.get("wrote_code") is True or intent_input.get("write_code") is True:
        refuse(
            "COMPOSE_WRITE_CODE_FORBIDDEN",
            PHASE,
            "compose_input",
            "COMPOSE must not write code",
        )

    card = compile_intent_card(intent_input)
    envelope = build_sbb_envelope(
        card,
        registry=registry,
        component_specs=component_specs,
        truth_specs=truth_specs,
    )
    handoff = build_handoff(card, envelope)

    compose_receipt = {
        "schema": COMPOSE_RECEIPT_SCHEMA,
        "mode": "COMPOSE",
        "steps": [
            "A_INTENT_COMPILED_TO_CANDIDATE_CARD",
            "REGISTERED_SBB_ASSETS_RESOLVED_AND_HASHED",
            "SBB_CANDIDATE_ENVELOPE_BUILT",
            "LOSS_CHECKED_AND_HANDED_OFF",
        ],
        "wrote_code": False,
        "file_writes_performed_by_compose": 0,
        "acceptance_performed": False,
        "verification_performed_by_maker": False,
        "maker_is_acceptor": False,
        "maker_is_verifier": False,
        "single_candidate_authority_root": True,
        "second_authority_root_created": False,
        "intent_card_digest": card["card_digest"],
        "sbb_envelope_digest": envelope["envelope_digest"],
        "handoff_digest": handoff["handoff_digest"],
        "output_status": STATUS_CANDIDATE_ONLY,
        "terminal_handoff_status": STATUS_HANDED_OFF,
    }
    candidate: dict[str, Any] = {
        "schema": ARTIFACT_CANDIDATE_SCHEMA,
        "claim_ceiling": CLAIM_CEILING,
        "status": STATUS_CANDIDATE_ONLY,
        "artifact_level": ARTIFICIAL_LEVEL,
        "os_level_artificial_claim": OS_LEVEL_ARTIFICIAL_CLAIM,
        "mode": "COMPOSE",
        "candidate_id": envelope["candidate_id"],
        "candidate_identity": envelope["candidate_identity"],
        "candidate_only": True,
        "accepted": False,
        "completed": False,
        "wrote_code": False,
        "maker_is_acceptor": False,
        "maker_is_verifier": False,
        "handoff_terminal_status": STATUS_HANDED_OFF,
        "intent_card": card,
        "sbb_candidate_envelope": envelope,
        "handoff": handoff,
        "compose_receipt": compose_receipt,
    }
    candidate["artifact_candidate_digest"] = digest_obj(candidate)
    validate_artifact_candidate(candidate, registry=registry)
    return candidate


def validate_artifact_candidate(
    candidate: Mapping[str, Any],
    *,
    registry: SourceRegistry | None = None,
) -> dict[str, Any]:
    """Validate a COMPOSE Artifact Candidate and its embedded chain."""

    if not isinstance(candidate, Mapping):
        refuse("COMPOSE_INVALID", PHASE, "artifact_candidate", "candidate must be an object")
    c = copy.deepcopy(dict(candidate))
    subject_ref = str(c.get("candidate_id") or "artifact_candidate")
    guard_forbidden_claims(c, phase=PHASE, subject_ref=subject_ref)
    if c.get("schema") != ARTIFACT_CANDIDATE_SCHEMA:
        refuse("COMPOSE_INVALID", PHASE, subject_ref, "wrong artifact candidate schema")
    if c.get("claim_ceiling") != CLAIM_CEILING:
        refuse("COMPOSE_INVALID", PHASE, subject_ref, "claim_ceiling must be TEST_ENV_ONLY")
    if c.get("status") != STATUS_CANDIDATE_ONLY:
        refuse("COMPOSE_INVALID", PHASE, subject_ref, "artifact candidate must be CANDIDATE_ONLY")
    if c.get("artifact_level") != ARTIFICIAL_LEVEL or c.get("os_level_artificial_claim") is not False:
        refuse(
            "MAKER_OS_LEVEL_CLAIM_FORBIDDEN",
            PHASE,
            subject_ref,
            "artifact candidate must not claim OS-level ARTIFICIAL",
        )
    if c.get("mode") != "COMPOSE" or c.get("wrote_code") is not False:
        refuse(
            "COMPOSE_WRITE_CODE_FORBIDDEN",
            PHASE,
            subject_ref,
            "COMPOSE candidate must not write code",
        )
    if (
        c.get("candidate_only") is not True
        or c.get("accepted") is not False
        or c.get("completed") is not False
        or c.get("maker_is_acceptor") is not False
        or c.get("maker_is_verifier") is not False
        or c.get("handoff_terminal_status") != STATUS_HANDED_OFF
    ):
        refuse(
            "MAKER_SELF_ACCEPTANCE_FORBIDDEN",
            PHASE,
            subject_ref,
            "candidate flags must stay candidate-only and not accepted/completed",
        )

    card = validate_intent_card(c.get("intent_card"))
    envelope = validate_sbb_envelope(c.get("sbb_candidate_envelope"), registry=registry)
    handoff = validate_handoff(
        c.get("handoff"),
        intent_card=card,
        sbb_envelope=envelope,
    )
    if (
        c.get("candidate_id") != envelope["candidate_id"]
        or c.get("candidate_id") != handoff["candidate_id"]
        or c.get("candidate_identity") != envelope["candidate_identity"]
        or c.get("candidate_identity") != handoff["candidate_identity"]
        or card["card_digest"] != envelope["intent_card_digest"]
        or envelope["envelope_digest"] != handoff["sbb_envelope_digest"]
    ):
        refuse(
            "COMPOSE_IDENTITY_MISMATCH",
            PHASE,
            subject_ref,
            "artifact candidate, SBB envelope, and handoff identities do not match",
        )
    receipt = c.get("compose_receipt")
    if not isinstance(receipt, Mapping) or (
        receipt.get("schema") != COMPOSE_RECEIPT_SCHEMA
        or receipt.get("wrote_code") is not False
        or receipt.get("file_writes_performed_by_compose") != 0
        or receipt.get("acceptance_performed") is not False
        or receipt.get("verification_performed_by_maker") is not False
        or receipt.get("intent_card_digest") != card["card_digest"]
        or receipt.get("sbb_envelope_digest") != envelope["envelope_digest"]
        or receipt.get("handoff_digest") != handoff["handoff_digest"]
    ):
        refuse("COMPOSE_INVALID", PHASE, subject_ref, "compose_receipt is inconsistent")

    without_digest = {k: v for k, v in c.items() if k != "artifact_candidate_digest"}
    if c.get("artifact_candidate_digest") != digest_obj(without_digest):
        refuse("COMPOSE_INVALID", PHASE, subject_ref, "artifact_candidate_digest mismatch")
    return c


__all__ = [
    "ARTIFACT_CANDIDATE_SCHEMA",
    "COMPOSE_RECEIPT_SCHEMA",
    "compose_candidate",
    "validate_artifact_candidate",
]
