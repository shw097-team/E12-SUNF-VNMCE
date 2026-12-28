"""SBB candidate envelope built only from admitted real assets.

Every reused component and truth reference is resolved through the source
registry, read from disk, and assigned a real SHA-256. The envelope never
claims newly developed components.
"""

from __future__ import annotations

import copy
from typing import Any, Mapping, Sequence

from .intent import validate_intent_card
from .primitives import (
    ARTIFICIAL_LEVEL,
    CLAIM_CEILING,
    OS_LEVEL_ARTIFICIAL_CLAIM,
    SHA256_RE,
    STATUS_CANDIDATE_ONLY,
    digest_obj,
    guard_forbidden_claims,
    refuse,
    require_id,
    require_mapping,
    require_text,
)
from .registry import SourceRegistry

SBB_SCHEMA = "MAKER-SBB-CANDIDATE-ENVELOPE/1"
REUSE_RECEIPT_SCHEMA = "MAKER-SBB-REUSE-RECEIPT/1"
RIGHTS_GATE_SCHEMA = "MAKER-SBB-RIGHTS-GATE/1"
CANDIDATE_IDENTITY_SCHEMA = "MAKER-CANDIDATE-IDENTITY/1"
PHASE = "SBB"

REQUIRED_TRUTH_REF_TYPES = (
    "GOVERNANCE_SPEC",
    "INTERFACE_SCHEMA",
    "MODULE_CONTRACT",
)

ALLOWED_REUSE_MODES = {
    "IMPORTED_UNCHANGED",
    "REFERENCED_READ_ONLY",
    "CONTRACT_REFERENCE",
    "SCHEMA_REFERENCE",
}


def _identity_from_parts(
    *,
    intent_card_digest: str,
    intent_hash: str,
    reused_components: Sequence[Mapping[str, Any]],
    truth_refs: Sequence[Mapping[str, Any]],
) -> tuple[str, str]:
    component_material = sorted(
        (
            {
                "component_id": item.get("component_id"),
                "source_id": item.get("source_id"),
                "sha256": item.get("sha256"),
                "reuse_mode": item.get("reuse_mode"),
            }
            for item in reused_components
        ),
        key=lambda row: str(row["component_id"]),
    )
    truth_material = sorted(
        (
            {
                "truth_ref_id": item.get("truth_ref_id"),
                "truth_type": item.get("truth_type"),
                "sha256": item.get("sha256"),
            }
            for item in truth_refs
        ),
        key=lambda row: str(row["truth_ref_id"]),
    )
    material = {
        "schema": CANDIDATE_IDENTITY_SCHEMA,
        "intent_card_digest": intent_card_digest,
        "intent_hash": intent_hash,
        "reused_components": component_material,
        "truth_refs": truth_material,
        "composition_mode": "COMPOSE",
    }
    identity = digest_obj(material)
    candidate_id = "CAND-" + identity[7:23].upper()
    return candidate_id, identity


def derive_candidate_identity(
    intent_card: Mapping[str, Any],
    reused_components: Sequence[Mapping[str, Any]],
    truth_refs: Sequence[Mapping[str, Any]],
) -> tuple[str, str]:
    return _identity_from_parts(
        intent_card_digest=str(intent_card.get("card_digest", "")),
        intent_hash=str(intent_card.get("intent_hash", "")),
        reused_components=reused_components,
        truth_refs=truth_refs,
    )


def _checked_rights(admission: Mapping[str, Any], *, source_id: str) -> dict[str, Any]:
    rights = admission.get("rights_gate")
    if not isinstance(rights, Mapping):
        refuse(
            "SBB_RIGHTS_GATE_FAILED",
            PHASE,
            source_id,
            "admitted source has no rights gate record",
        )
    if rights.get("decision") != "ALLOW_READ_ONLY_CANDIDATE_REUSE":
        refuse(
            "SBB_RIGHTS_GATE_FAILED",
            PHASE,
            source_id,
            "rights gate did not allow read-only candidate reuse",
        )
    if rights.get("reuse_allowed") is not True or rights.get("read_allowed") is not True:
        refuse(
            "SBB_RIGHTS_GATE_FAILED",
            PHASE,
            source_id,
            "rights gate lacks read/reuse permission",
        )
    if rights.get("external_publish_allowed") is not False:
        refuse(
            "SBB_RIGHTS_GATE_FAILED",
            PHASE,
            source_id,
            "external publication must remain denied",
        )
    if rights.get("credential_content_read") is not False:
        refuse(
            "SBB_RIGHTS_GATE_FAILED",
            PHASE,
            source_id,
            "credential content must not be read",
        )
    return dict(rights)


def build_sbb_envelope(
    intent_card: Mapping[str, Any],
    *,
    registry: SourceRegistry,
    component_specs: Sequence[Mapping[str, Any]],
    truth_specs: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Build a CANDIDATE_ONLY SBB envelope from real admitted assets."""

    card = validate_intent_card(intent_card)
    if not isinstance(registry, SourceRegistry):
        refuse("SBB_INPUT_INVALID", PHASE, "registry", "registry must be a SourceRegistry")
    if not isinstance(component_specs, (list, tuple)) or not component_specs:
        refuse(
            "SBB_NO_REUSED_COMPONENTS",
            PHASE,
            str(card["intent_card_id"]),
            "at least one reused component is required",
        )
    if not isinstance(truth_specs, (list, tuple)) or not truth_specs:
        refuse(
            "SBB_TRUTH_REF_INCOMPLETE",
            PHASE,
            str(card["intent_card_id"]),
            "truth refs are required",
        )

    guard_forbidden_claims(
        {"component_specs": list(component_specs), "truth_specs": list(truth_specs)},
        phase=PHASE,
        subject_ref=str(card["intent_card_id"]),
    )

    reused_components: list[dict[str, Any]] = []
    seen_component_ids: set[str] = set()
    used_admissions: dict[str, dict[str, Any]] = {}
    for idx, raw_spec in enumerate(component_specs):
        spec = require_mapping(
            raw_spec,
            field=f"component_specs[{idx}]",
            phase=PHASE,
            subject_ref=str(card["intent_card_id"]),
            code="SBB_INPUT_INVALID",
        )
        component_id = require_id(
            spec.get("component_id"),
            field="component_id",
            phase=PHASE,
            subject_ref=str(card["intent_card_id"]),
            code="SBB_INPUT_INVALID",
        )
        if component_id in seen_component_ids:
            refuse(
                "SBB_INPUT_INVALID",
                PHASE,
                component_id,
                "duplicate component_id",
            )
        seen_component_ids.add(component_id)
        if spec.get("new_development") is True or spec.get("newly_developed") is True:
            refuse(
                "SBB_NEW_DEVELOPMENT_CLAIM_FORBIDDEN",
                PHASE,
                component_id,
                "SBB may not claim new development",
            )
        reuse_mode = spec.get("reuse_mode")
        if not isinstance(reuse_mode, str) or reuse_mode not in ALLOWED_REUSE_MODES:
            refuse(
                "SBB_NEW_DEVELOPMENT_CLAIM_FORBIDDEN",
                PHASE,
                component_id,
                "component reuse_mode must describe existing-asset reuse",
            )
        source_id = require_id(
            spec.get("source_id"),
            field="source_id",
            phase=PHASE,
            subject_ref=component_id,
            code="SBB_INPUT_INVALID",
        )
        component_type = require_text(
            spec.get("component_type"),
            field="component_type",
            phase=PHASE,
            subject_ref=component_id,
            code="SBB_INPUT_INVALID",
        ).strip()
        reused_as = require_text(
            spec.get("reused_as"),
            field="reused_as",
            phase=PHASE,
            subject_ref=component_id,
            code="SBB_INPUT_INVALID",
        ).strip()
        admission = registry.resolve(source_id)
        rights = _checked_rights(admission, source_id=source_id)
        reused_components.append(
            {
                "component_id": component_id,
                "source_id": source_id,
                "component_type": component_type,
                "reuse_mode": reuse_mode,
                "reused_as": reused_as,
                "locator": admission["locator"],
                "sha256": admission["sha256"],
                "size": admission["size"],
                "mtime_ns": admission["mtime_ns"],
                "mtime_utc": admission["mtime_utc"],
                "admission_id": admission["admission_id"],
                "rights_basis": rights["basis"],
                "new_development": False,
                "reused_from_existing_asset": True,
                "hash_verified_by_registry": True,
            }
        )
        used_admissions[source_id] = {
            "source_id": source_id,
            "locator": admission["locator"],
            "sha256": admission["sha256"],
            "size": admission["size"],
            "mtime_ns": admission["mtime_ns"],
            "mtime_utc": admission["mtime_utc"],
            "admission_id": admission["admission_id"],
            "rights": rights,
        }

    reused_components.sort(key=lambda row: row["component_id"])

    truth_refs: list[dict[str, Any]] = []
    seen_truth_ids: set[str] = set()
    for idx, raw_spec in enumerate(truth_specs):
        spec = require_mapping(
            raw_spec,
            field=f"truth_specs[{idx}]",
            phase=PHASE,
            subject_ref=str(card["intent_card_id"]),
            code="SBB_INPUT_INVALID",
        )
        truth_ref_id = require_id(
            spec.get("truth_ref_id"),
            field="truth_ref_id",
            phase=PHASE,
            subject_ref=str(card["intent_card_id"]),
            code="SBB_INPUT_INVALID",
        )
        if truth_ref_id in seen_truth_ids:
            refuse(
                "SBB_INPUT_INVALID",
                PHASE,
                truth_ref_id,
                "duplicate truth_ref_id",
            )
        seen_truth_ids.add(truth_ref_id)
        source_id = require_id(
            spec.get("source_id"),
            field="source_id",
            phase=PHASE,
            subject_ref=truth_ref_id,
            code="SBB_INPUT_INVALID",
        )
        truth_type = require_text(
            spec.get("truth_type"),
            field="truth_type",
            phase=PHASE,
            subject_ref=truth_ref_id,
            code="SBB_INPUT_INVALID",
        ).strip().upper()
        anchor = spec.get("anchor", "")
        if not isinstance(anchor, str):
            refuse(
                "SBB_INPUT_INVALID",
                PHASE,
                truth_ref_id,
                "truth ref anchor must be a string",
            )
        admission = registry.resolve(source_id)
        rights = _checked_rights(admission, source_id=source_id)
        truth_refs.append(
            {
                "truth_ref_id": truth_ref_id,
                "source_id": source_id,
                "truth_type": truth_type,
                "anchor": anchor.strip(),
                "locator": admission["locator"],
                "sha256": admission["sha256"],
                "size": admission["size"],
                "mtime_ns": admission["mtime_ns"],
                "mtime_utc": admission["mtime_utc"],
                "admission_id": admission["admission_id"],
                "rights_basis": rights["basis"],
                "admitted": True,
                "hash_verified_by_registry": True,
            }
        )
        used_admissions[source_id] = {
            "source_id": source_id,
            "locator": admission["locator"],
            "sha256": admission["sha256"],
            "size": admission["size"],
            "mtime_ns": admission["mtime_ns"],
            "mtime_utc": admission["mtime_utc"],
            "admission_id": admission["admission_id"],
            "rights": rights,
        }

    truth_refs.sort(key=lambda row: row["truth_ref_id"])
    present_truth_types = {row["truth_type"] for row in truth_refs}
    missing_truth_types = [
        role for role in REQUIRED_TRUTH_REF_TYPES if role not in present_truth_types
    ]
    if missing_truth_types:
        refuse(
            "SBB_TRUTH_REF_INCOMPLETE",
            PHASE,
            str(card["intent_card_id"]),
            "missing required truth ref types: " + ", ".join(missing_truth_types),
        )

    sorted_sources = sorted(used_admissions.values(), key=lambda row: row["source_id"])
    per_source_rights = [
        {
            "source_id": item["source_id"],
            "basis": item["rights"]["basis"],
            "decision": item["rights"]["decision"],
            "external_publish_allowed": item["rights"]["external_publish_allowed"],
            "credential_content_read": item["rights"]["credential_content_read"],
        }
        for item in sorted_sources
    ]
    rights_gate = {
        "schema": RIGHTS_GATE_SCHEMA,
        "gate_status": "ALLOWED_INTERNAL_READ_ONLY_CANDIDATE_ONLY",
        "all_sources_admitted": True,
        "all_rights_decisions_allow_readonly_reuse": all(
            item["decision"] == "ALLOW_READ_ONLY_CANDIDATE_REUSE"
            for item in per_source_rights
        ),
        "external_publish_allowed": False,
        "credential_content_read": False,
        "unknown_rights_sources": [],
        "per_source": per_source_rights,
    }
    if not rights_gate["all_rights_decisions_allow_readonly_reuse"]:
        refuse(
            "SBB_RIGHTS_GATE_FAILED",
            PHASE,
            str(card["intent_card_id"]),
            "one or more reused sources failed the rights gate",
        )

    reused_source_manifest = [
        {
            "source_id": item["source_id"],
            "locator": item["locator"],
            "sha256": item["sha256"],
            "size": item["size"],
            "mtime_ns": item["mtime_ns"],
            "mtime_utc": item["mtime_utc"],
            "admission_id": item["admission_id"],
        }
        for item in sorted_sources
    ]
    receipt_core = {
        "schema": REUSE_RECEIPT_SCHEMA,
        "registry_id": registry.registry_id,
        "registry_snapshot_digest": registry.snapshot_digest(),
        "component_count": len(reused_components),
        "truth_ref_count": len(truth_refs),
        "unique_source_count": len(sorted_sources),
        "all_sources_admitted": True,
        "all_hashes_verified_against_current_files": True,
        "all_reused_components_existing_assets": True,
        "new_development_claimed": False,
        "newly_developed_components": [],
        "verification_method": "SOURCE_REGISTRY_RESOLVE_AND_SHA256_RECOMPUTE",
        "reused_source_manifest": reused_source_manifest,
    }
    reuse_receipt = {
        **receipt_core,
        "receipt_id": "RR-" + digest_obj(receipt_core)[7:23].upper(),
    }
    reuse_receipt["receipt_digest"] = digest_obj(reuse_receipt)

    candidate_id, candidate_identity = derive_candidate_identity(
        card,
        reused_components,
        truth_refs,
    )
    envelope: dict[str, Any] = {
        "schema": SBB_SCHEMA,
        "claim_ceiling": CLAIM_CEILING,
        "status": STATUS_CANDIDATE_ONLY,
        "artifact_level": ARTIFICIAL_LEVEL,
        "os_level_artificial_claim": OS_LEVEL_ARTIFICIAL_CLAIM,
        "candidate_id": candidate_id,
        "candidate_identity": candidate_identity,
        "candidate_identity_schema": CANDIDATE_IDENTITY_SCHEMA,
        "composition_mode": "COMPOSE",
        "intent_card_id": card["intent_card_id"],
        "intent_binding_id": card["intent_binding_id"],
        "intent_card_digest": card["card_digest"],
        "intent_hash": card["intent_hash"],
        "reuse_only": True,
        "new_development_claimed": False,
        "newly_developed_components": [],
        "reused_components": reused_components,
        "truth_refs": truth_refs,
        "rights_gate": rights_gate,
        "reuse_receipt": reuse_receipt,
        "authority": {
            "authority_root_count": 1,
            "single_authority_root": candidate_id,
            "second_authority_root_created": False,
            "maker_is_acceptor": False,
            "acceptance_created": False,
            "writes_code": False,
        },
    }
    envelope["envelope_digest"] = digest_obj(envelope)
    validate_sbb_envelope(envelope, registry=registry)
    return envelope


def validate_sbb_envelope(
    envelope: Mapping[str, Any],
    *,
    registry: SourceRegistry | None = None,
) -> dict[str, Any]:
    """Validate SBB envelope structure, hashes, rights, and identity."""

    if not isinstance(envelope, Mapping):
        refuse("SBB_ENVELOPE_INVALID", PHASE, "sbb_envelope", "envelope must be an object")
    env = copy.deepcopy(dict(envelope))
    subject_ref = str(env.get("candidate_id") or "sbb_envelope")
    guard_forbidden_claims(env, phase=PHASE, subject_ref=subject_ref)

    if env.get("schema") != SBB_SCHEMA:
        refuse("SBB_ENVELOPE_INVALID", PHASE, subject_ref, "wrong SBB envelope schema")
    if env.get("claim_ceiling") != CLAIM_CEILING:
        refuse("SBB_ENVELOPE_INVALID", PHASE, subject_ref, "claim_ceiling must be TEST_ENV_ONLY")
    if env.get("status") != STATUS_CANDIDATE_ONLY:
        refuse("SBB_ENVELOPE_INVALID", PHASE, subject_ref, "status must be CANDIDATE_ONLY")
    if env.get("artifact_level") != ARTIFICIAL_LEVEL:
        refuse(
            "MAKER_OS_LEVEL_CLAIM_FORBIDDEN",
            PHASE,
            subject_ref,
            "artifact_level must remain application-level, not OS-level",
        )
    if env.get("os_level_artificial_claim") is not False:
        refuse("MAKER_OS_LEVEL_CLAIM_FORBIDDEN", PHASE, subject_ref, "OS-level claim forbidden")
    if env.get("reuse_only") is not True or env.get("new_development_claimed") is not False:
        refuse(
            "SBB_NEW_DEVELOPMENT_CLAIM_FORBIDDEN",
            PHASE,
            subject_ref,
            "SBB must be reuse-only and must not claim new development",
        )
    if env.get("newly_developed_components") not in ([], None):
        refuse(
            "SBB_NEW_DEVELOPMENT_CLAIM_FORBIDDEN",
            PHASE,
            subject_ref,
            "newly_developed_components must be empty",
        )

    components = env.get("reused_components")
    if not isinstance(components, list) or not components:
        refuse("SBB_NO_REUSED_COMPONENTS", PHASE, subject_ref, "reused_components is empty")
    for idx, comp in enumerate(components):
        if not isinstance(comp, Mapping):
            refuse("SBB_ENVELOPE_INVALID", PHASE, subject_ref, f"reused_components[{idx}] invalid")
        if comp.get("new_development") is not False or comp.get("reused_from_existing_asset") is not True:
            refuse(
                "SBB_NEW_DEVELOPMENT_CLAIM_FORBIDDEN",
                PHASE,
                subject_ref,
                f"reused_components[{idx}] must be marked as existing-asset reuse",
            )
        if not isinstance(comp.get("sha256"), str) or not SHA256_RE.fullmatch(comp["sha256"]):
            refuse(
                "SBB_ENVELOPE_INVALID",
                PHASE,
                subject_ref,
                f"reused_components[{idx}] lacks a valid sha256",
            )
        if comp.get("reuse_mode") not in ALLOWED_REUSE_MODES:
            refuse(
                "SBB_NEW_DEVELOPMENT_CLAIM_FORBIDDEN",
                PHASE,
                subject_ref,
                f"reused_components[{idx}] has an invalid reuse_mode",
            )

    truth_refs = env.get("truth_refs")
    if not isinstance(truth_refs, list) or not truth_refs:
        refuse("SBB_TRUTH_REF_INCOMPLETE", PHASE, subject_ref, "truth_refs is empty")
    present_types: set[str] = set()
    for idx, ref in enumerate(truth_refs):
        if not isinstance(ref, Mapping):
            refuse("SBB_ENVELOPE_INVALID", PHASE, subject_ref, f"truth_refs[{idx}] invalid")
        if ref.get("admitted") is not True:
            refuse(
                "SBB_TRUTH_REF_INCOMPLETE",
                PHASE,
                subject_ref,
                f"truth_refs[{idx}] is not admitted",
            )
        if not isinstance(ref.get("sha256"), str) or not SHA256_RE.fullmatch(ref["sha256"]):
            refuse(
                "SBB_ENVELOPE_INVALID",
                PHASE,
                subject_ref,
                f"truth_refs[{idx}] lacks a valid sha256",
            )
        if isinstance(ref.get("truth_type"), str):
            present_types.add(ref["truth_type"])
    missing_types = [role for role in REQUIRED_TRUTH_REF_TYPES if role not in present_types]
    if missing_types:
        refuse(
            "SBB_TRUTH_REF_INCOMPLETE",
            PHASE,
            subject_ref,
            "missing required truth ref types: " + ", ".join(missing_types),
        )

    rights_gate = env.get("rights_gate")
    if not isinstance(rights_gate, Mapping):
        refuse("SBB_RIGHTS_GATE_FAILED", PHASE, subject_ref, "rights_gate is missing")
    if (
        rights_gate.get("gate_status") != "ALLOWED_INTERNAL_READ_ONLY_CANDIDATE_ONLY"
        or rights_gate.get("all_sources_admitted") is not True
        or rights_gate.get("all_rights_decisions_allow_readonly_reuse") is not True
        or rights_gate.get("external_publish_allowed") is not False
        or rights_gate.get("credential_content_read") is not False
    ):
        refuse("SBB_RIGHTS_GATE_FAILED", PHASE, subject_ref, "rights gate did not allow reuse")

    receipt = env.get("reuse_receipt")
    if not isinstance(receipt, Mapping):
        refuse("SBB_ENVELOPE_INVALID", PHASE, subject_ref, "reuse_receipt is missing")
    receipt_core = {
        k: v for k, v in receipt.items() if k not in {"receipt_id", "receipt_digest"}
    }
    expected_receipt_id = "RR-" + digest_obj(receipt_core)[7:23].upper()
    if receipt.get("receipt_id") != expected_receipt_id:
        refuse("SBB_ENVELOPE_INVALID", PHASE, subject_ref, "reuse receipt_id mismatch")
    receipt_without_digest = {k: v for k, v in receipt.items() if k != "receipt_digest"}
    if receipt.get("receipt_digest") != digest_obj(receipt_without_digest):
        refuse("SBB_ENVELOPE_INVALID", PHASE, subject_ref, "reuse receipt_digest mismatch")
    if (
        receipt.get("component_count") != len(components)
        or receipt.get("truth_ref_count") != len(truth_refs)
        or receipt.get("all_sources_admitted") is not True
        or receipt.get("all_hashes_verified_against_current_files") is not True
        or receipt.get("all_reused_components_existing_assets") is not True
        or receipt.get("new_development_claimed") is not False
        or receipt.get("newly_developed_components") != []
    ):
        refuse("SBB_ENVELOPE_INVALID", PHASE, subject_ref, "reuse receipt facts are inconsistent")

    authority = env.get("authority")
    if not isinstance(authority, Mapping):
        refuse("SBB_ENVELOPE_INVALID", PHASE, subject_ref, "authority block is missing")
    if (
        authority.get("authority_root_count") != 1
        or authority.get("single_authority_root") != env.get("candidate_id")
        or authority.get("second_authority_root_created") is not False
    ):
        refuse(
            "SBB_SECOND_AUTHORITY_ROOT_FORBIDDEN",
            PHASE,
            subject_ref,
            "SBB must retain exactly one candidate authority root",
        )
    if authority.get("maker_is_acceptor") is not False or authority.get("acceptance_created") is not False:
        refuse(
            "MAKER_SELF_ACCEPTANCE_FORBIDDEN",
            PHASE,
            subject_ref,
            "SBB must not create acceptance",
        )

    if registry is not None:
        if not isinstance(registry, SourceRegistry):
            refuse("SBB_INPUT_INVALID", PHASE, subject_ref, "registry must be a SourceRegistry")
        for comp in components:
            admission = registry.resolve(
                comp["source_id"],
                expected_sha256=comp["sha256"],
            )
            if (
                admission["locator"] != comp.get("locator")
                or admission["admission_id"] != comp.get("admission_id")
            ):
                refuse(
                    "SBB_ENVELOPE_INVALID",
                    PHASE,
                    subject_ref,
                    f"component {comp.get('component_id')} admission facts drifted",
                )
        for ref in truth_refs:
            admission = registry.resolve(
                ref["source_id"],
                expected_sha256=ref["sha256"],
            )
            if (
                admission["locator"] != ref.get("locator")
                or admission["admission_id"] != ref.get("admission_id")
            ):
                refuse(
                    "SBB_ENVELOPE_INVALID",
                    PHASE,
                    subject_ref,
                    f"truth ref {ref.get('truth_ref_id')} admission facts drifted",
                )

    expected_candidate_id, expected_identity = _identity_from_parts(
        intent_card_digest=str(env.get("intent_card_digest", "")),
        intent_hash=str(env.get("intent_hash", "")),
        reused_components=components,
        truth_refs=truth_refs,
    )
    if (
        env.get("candidate_identity") != expected_identity
        or env.get("candidate_id") != expected_candidate_id
    ):
        refuse(
            "SBB_CANDIDATE_IDENTITY_MISMATCH",
            PHASE,
            subject_ref,
            "candidate identity does not match replayed identity material",
        )

    without_digest = {k: v for k, v in env.items() if k != "envelope_digest"}
    if env.get("envelope_digest") != digest_obj(without_digest):
        refuse(
            "SBB_ENVELOPE_DIGEST_MISMATCH",
            PHASE,
            subject_ref,
            "envelope_digest mismatch",
        )
    return env


__all__ = [
    "ALLOWED_REUSE_MODES",
    "CANDIDATE_IDENTITY_SCHEMA",
    "REQUIRED_TRUTH_REF_TYPES",
    "SBB_SCHEMA",
    "build_sbb_envelope",
    "derive_candidate_identity",
    "validate_sbb_envelope",
]
