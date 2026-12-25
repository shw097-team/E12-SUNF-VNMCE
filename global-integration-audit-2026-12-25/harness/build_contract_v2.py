from __future__ import annotations

import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
BASE = REPO / "e12-cre-kaf-blueprint-2026-12-25" / "deliverables" / "contracts"
V1_SCHEMA = BASE / "e12-cre-kaf-integration-contract-v1.schema.json"
V1_EXAMPLES = BASE / "examples"
OUT_SCHEMA = ROOT / "deliverables" / "contracts" / "e12-cre-kaf-integration-contract-v2.schema.json"
OUT_EXAMPLES = ROOT / "deliverables" / "contracts" / "examples-v2"

HEX64 = "^[0-9a-f]{64}$"
DT = r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$"


def nullable_string(pattern: str | None = None) -> dict:
    p: dict = {"type": ["string", "null"]}
    if pattern:
        p["pattern"] = pattern
    return p


def string_array(min_items: int = 0) -> dict:
    p: dict = {"type": "array", "items": {"type": "string"}}
    if min_items:
        p["minItems"] = min_items
    return p


def set_schema_version_v2(obj: object) -> None:
    if isinstance(obj, dict):
        if obj.get("schema_version") is not None:
            obj["schema_version"] = 2
        if obj.get("properties", {}).get("schema_version", {}).get("const") == 1:
            obj["properties"]["schema_version"]["const"] = 2
        for value in obj.values():
            set_schema_version_v2(value)
    elif isinstance(obj, list):
        for value in obj:
            set_schema_version_v2(value)


def build_schema() -> dict:
    schema = json.loads(V1_SCHEMA.read_text(encoding="utf-8"))
    schema["$id"] = "https://example.invalid/e12-cre-kaf-integration-contract-v2.schema.json"
    schema["title"] = "E12-CRE x E12-KAF Integration Contract v2 (Global Audit Remediation)"
    schema["schema_version"] = 2
    defs = schema["$defs"]
    for definition in defs.values():
        if isinstance(definition, dict) and isinstance(definition.get("properties"), dict):
            if isinstance(definition["properties"].get("schema_version"), dict):
                definition["properties"]["schema_version"]["const"] = 2

    # KafRecordEnvelope v2: add the canonical envelope fields that v1 only suggested.
    kaf = defs["KafRecordEnvelope"]
    kaf["properties"]["profile"]["pattern"] = "^(E10-10T|E12-11\\+1|PRIOR-11\\+1|HY-LTK|hqmcf-qfc-mcf|GENERAL)$"
    kaf["required"] += [
        "claim_scope",
        "access_scope",
        "rights_ref",
        "valid_from",
        "valid_to",
        "observation_time",
        "recorded_at",
        "created_by",
        "reviewer_receipt_refs",
        "revoke_ref",
        "disposition",
    ]
    kaf["properties"].update(
        {
            "claim_scope": {"type": "string", "minLength": 1},
            "access_scope": {
                "enum": [
                    "PUBLIC_READ_ONLY",
                    "RESTRICTED_INTERNAL",
                    "PRIVATE_ISOLATED",
                    "QUARANTINED",
                ]
            },
            "rights_ref": {"type": "string", "minLength": 1},
            "valid_from": {"type": "string", "pattern": DT},
            "valid_to": nullable_string(DT),
            "observation_time": {"type": "string", "pattern": DT},
            "recorded_at": {"type": "string", "pattern": DT},
            "created_by": {"type": "string", "minLength": 1},
            "reviewer_receipt_refs": string_array(),
            "revoke_ref": nullable_string(),
            "disposition": {
                "enum": [
                    "UNSPECIFIED",
                    "SUPPORT_ONLY",
                    "QUARANTINED",
                    "LIMITED_REFERENCE",
                    "PRIVATE_ISOLATED",
                ]
            },
        }
    )

    # HandoffEnvelope v2: align exactly with the SUNF v3 strict handoff fields.
    defs["HandoffEnvelope"] = {
        "type": "object",
        "additionalProperties": False,
        "required": [
            "schema_version",
            "kind",
            "handoff_id",
            "from_domain",
            "to_domain",
            "work_order_ref",
            "aes_manifest_ref",
            "subject_digest",
            "scope_ref",
            "scope_digest",
            "contract_versions",
            "ontology_version",
            "mapped_types",
            "records",
            "inputs",
            "outputs",
            "evidence_refs",
            "open_crs",
            "requested_authority",
            "authority_granted",
            "issued_at",
            "expires_at",
        ],
        "properties": {
            "schema_version": {"const": 2},
            "kind": {"const": "HandoffEnvelope"},
            "handoff_id": {"type": "string", "pattern": "^HO-[A-Z0-9_-]+$"},
            "from_domain": {
                "enum": ["AES", "AES-CKRS", "12-EDD", "E12-CTFE", "E12-KAF", "PA-ASES", "FDE", "SUNF-VNMCE"]
            },
            "to_domain": {
                "enum": ["AES", "AES-CKRS", "12-EDD", "E12-CTFE", "E12-KAF", "PA-ASES", "FDE", "SUNF-VNMCE"]
            },
            "work_order_ref": {"type": "string", "minLength": 1},
            "aes_manifest_ref": {"type": "string", "minLength": 1},
            "subject_digest": {"type": "string", "pattern": HEX64},
            "scope_ref": {"type": "string", "minLength": 1},
            "scope_digest": {"type": "string", "pattern": HEX64},
            "contract_versions": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["contract", "version"],
                    "properties": {
                        "contract": {"type": "string", "minLength": 1},
                        "version": {"type": "string", "minLength": 1},
                    },
                },
            },
            "ontology_version": {"const": "GEN2_ONTOLOGY_V3"},
            "mapped_types": {
                "type": "array",
                "minItems": 1,
                "uniqueItems": True,
                "items": {"type": "string", "minLength": 1},
            },
            "records": string_array(),
            "inputs": string_array(),
            "outputs": string_array(),
            "evidence_refs": string_array(),
            "open_crs": string_array(),
            "requested_authority": {"enum": ["NONE", "READ_ONLY", "ENGINEERING_BUILD", "RUNTIME_EFFECT"]},
            "authority_granted": {"const": False},
            "issued_at": {"type": "string", "pattern": DT},
            "expires_at": {"type": "string", "pattern": DT},
        },
    }

    # EffectReceipt v2: align with SUNF v3 + preserve the local disposition/retry gate.
    defs["EffectReceipt"] = {
        "type": "object",
        "additionalProperties": False,
        "required": [
            "schema_version",
            "kind",
            "mission_id",
            "effect_id",
            "attempt_id",
            "attempt",
            "idempotency_key",
            "intent_ref",
            "aes_effect_ref",
            "grant_ref",
            "receiver_id",
            "payload_digest",
            "scope_digest",
            "provider_receipt_ref",
            "observed_outcome",
            "observed_digest",
            "readback_ref",
            "readback_digest",
            "readback_observed_at",
            "reconcile_evidence_ref",
            "reconciled_at",
            "disposition",
            "retry_count",
        ],
        "properties": {
            "schema_version": {"const": 2},
            "kind": {"const": "EffectReceipt"},
            "mission_id": {"type": "string", "minLength": 3},
            "effect_id": {"type": "string", "minLength": 3},
            "attempt_id": {"type": "string", "minLength": 3},
            "attempt": {"type": "integer", "minimum": 1, "maximum": 2},
            "idempotency_key": {"type": "string", "minLength": 3},
            "intent_ref": {"type": "string", "minLength": 1},
            "aes_effect_ref": {"type": "string", "minLength": 1},
            "grant_ref": {"type": "string", "minLength": 1},
            "receiver_id": {"type": "string", "minLength": 1},
            "payload_digest": {"type": "string", "pattern": HEX64},
            "scope_digest": {"type": "string", "pattern": HEX64},
            "provider_receipt_ref": nullable_string(),
            "observed_outcome": {"enum": ["APPLIED", "NOT_APPLIED", "UNKNOWN"]},
            "observed_digest": nullable_string(HEX64),
            "readback_ref": nullable_string(),
            "readback_digest": nullable_string(HEX64),
            "readback_observed_at": nullable_string(DT),
            "reconcile_evidence_ref": nullable_string(),
            "reconciled_at": nullable_string(DT),
            "disposition": {
                "enum": [
                    "ACCEPTED",
                    "APPLIED_VERIFIED",
                    "SAFE_HOLD",
                    "RECONCILE_REQUIRED",
                    "ONE_RETRY_ALLOWED",
                    "RETRY_ALLOWED_ONCE",
                    "DENIED",
                ]
            },
            "retry_count": {"type": "integer", "minimum": 0, "maximum": 1},
        },
    }

    # Additional strict candidate definitions added by the global audit.
    defs["TypedEdge"] = {
        "type": "object",
        "additionalProperties": False,
        "required": [
            "schema_version",
            "kind",
            "edge_id",
            "edge_type",
            "from_id",
            "from_revision",
            "from_digest",
            "to_id",
            "to_revision",
            "to_digest",
            "scope",
            "required",
            "created_at",
        ],
        "properties": {
            "schema_version": {"const": 2},
            "kind": {"const": "TypedEdge"},
            "edge_id": {"type": "string", "minLength": 3},
            "edge_type": {
                "enum": [
                    "DERIVED_FROM", "IMPLEMENTS", "CALLS", "DEPENDS_ON", "VALIDATED_BY",
                    "CONTRADICTS", "SUPERSEDES", "REVOKED_BY", "REQUIRES", "FEEDBACK_TO_REVISE",
                ]
            },
            "from_id": {"type": "string", "minLength": 1},
            "from_revision": {"type": "integer", "minimum": 1},
            "from_digest": {"type": "string", "pattern": HEX64},
            "to_id": {"type": "string", "minLength": 1},
            "to_revision": {"type": "integer", "minimum": 1},
            "to_digest": {"type": "string", "pattern": HEX64},
            "scope": {"type": "string", "minLength": 1},
            "required": {"type": "boolean"},
            "created_at": {"type": "string", "pattern": DT},
        },
    }
    # Allow typed_edges to be either legacy string notation or strict TypedEdge objects.
    kaf["properties"]["typed_edges"] = {
        "type": "array",
        "items": {"oneOf": [{"type": "string"}, {"$ref": "#/$defs/TypedEdge"}]},
    }

    defs["ExecutionGrant"] = {
        "type": "object",
        "additionalProperties": False,
        "required": [
            "schema_version", "kind", "grant_id", "mission_id", "task_id", "scope_class",
            "issuer", "subject", "goal_digest", "plan_digest", "oracle_digest", "scope_digest",
            "write_scope", "payload_digest", "idempotency_key", "lease_ref", "lease_id",
            "fencing_token", "valid_until", "issued_at", "revoked", "parallel_authority",
            "verify_grant_receipt_ref",
        ],
        "properties": {
            "schema_version": {"const": 2},
            "kind": {"const": "ExecutionGrant"},
            "grant_id": {"type": "string", "minLength": 3},
            "mission_id": {"type": "string", "minLength": 3},
            "task_id": {"type": "string", "minLength": 1},
            "scope_class": {"enum": ["ENGINEERING_BUILD", "RUNTIME_EFFECT"]},
            "issuer": {"type": "string", "minLength": 1},
            "subject": {"type": "string", "minLength": 1},
            "goal_digest": {"type": "string", "pattern": HEX64},
            "plan_digest": {"type": "string", "pattern": HEX64},
            "oracle_digest": {"type": "string", "pattern": HEX64},
            "scope_digest": {"type": "string", "pattern": HEX64},
            "write_scope": string_array(1),
            "payload_digest": {"type": "string", "pattern": HEX64},
            "idempotency_key": {"type": "string", "minLength": 3},
            "lease_ref": {"type": "string", "minLength": 1},
            "lease_id": {"type": "string", "minLength": 1},
            "fencing_token": {"type": "string", "minLength": 1},
            "valid_until": {"type": "string", "pattern": DT},
            "issued_at": {"type": "string", "pattern": DT},
            "revoked": {"const": False},
            "parallel_authority": {"const": False},
            "verify_grant_receipt_ref": nullable_string(),
        },
    }

    defs["EffectIntent"] = {
        "type": "object",
        "additionalProperties": False,
        "required": [
            "schema_version", "kind", "mission_id", "effect_id", "attempt_id", "idempotency_key",
            "handoff_ref", "aes_manifest_ref", "grant_ref", "lease_ref", "fencing_token",
            "receiver_id", "payload_digest", "scope_digest", "requested_effect", "scope",
            "attempt", "created_at",
        ],
        "properties": {
            "schema_version": {"const": 2},
            "kind": {"const": "EffectIntent"},
            "mission_id": {"type": "string", "minLength": 3},
            "effect_id": {"type": "string", "minLength": 3},
            "attempt_id": {"type": "string", "minLength": 3},
            "idempotency_key": {"type": "string", "minLength": 3},
            "handoff_ref": {"type": "string", "minLength": 1},
            "aes_manifest_ref": {"type": "string", "minLength": 1},
            "grant_ref": {"type": "string", "minLength": 1},
            "lease_ref": {"type": "string", "minLength": 1},
            "fencing_token": {"type": "string", "minLength": 1},
            "receiver_id": {"type": "string", "minLength": 1},
            "payload_digest": {"type": "string", "pattern": HEX64},
            "scope_digest": {"type": "string", "pattern": HEX64},
            "requested_effect": {"type": "string", "minLength": 1},
            "scope": {
                "type": "object",
                "additionalProperties": False,
                "required": ["scope_id", "targets", "may_effect"],
                "properties": {
                    "scope_id": {"type": "string", "minLength": 1},
                    "targets": string_array(1),
                    "may_effect": {"type": "boolean"},
                },
            },
            "attempt": {"type": "integer", "minimum": 1, "maximum": 2},
            "created_at": {"type": "string", "pattern": DT},
        },
    }

    defs["EffectAttemptRecord"] = {
        "type": "object",
        "additionalProperties": False,
        "required": [
            "schema_version", "kind", "mission_id", "effect_id", "attempt_id", "state",
            "retry_count", "evidence_ref", "reconcile_ref", "updated_at",
        ],
        "properties": {
            "schema_version": {"const": 2},
            "kind": {"const": "EffectAttemptRecord"},
            "mission_id": {"type": "string", "minLength": 3},
            "effect_id": {"type": "string", "minLength": 3},
            "attempt_id": {"type": "string", "minLength": 3},
            "state": {"enum": ["IN_FLIGHT", "APPLIED", "NOT_APPLIED", "UNKNOWN", "RECONCILED", "SAFE_HOLD"]},
            "retry_count": {"type": "integer", "minimum": 0, "maximum": 1},
            "evidence_ref": nullable_string(),
            "reconcile_ref": nullable_string(),
            "updated_at": {"type": "string", "pattern": DT},
        },
    }

    defs["ResearchDecision"] = {
        "type": "object",
        "additionalProperties": False,
        "required": [
            "schema_version", "kind", "decision_id", "research_channel", "scientific_stratum",
            "distillation_kind", "question", "alternatives", "chosen_ref", "impact",
            "counterevidence_refs", "authorization_ref", "span_dispositions", "status", "created_at",
        ],
        "properties": {
            "schema_version": {"const": 2},
            "kind": {"const": "ResearchDecision"},
            "decision_id": {"type": "string", "minLength": 3},
            "research_channel": {"enum": ["A", "B", "A_AND_B"]},
            "scientific_stratum": {"enum": ["T", "R", "QI", "Q"]},
            "distillation_kind": {"enum": ["DOCUMENT_KNOWLEDGE", "METHOD_CAPABILITY", "MODEL_PARAMETER"]},
            "question": {"type": "string", "minLength": 1},
            "alternatives": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "chosen_ref": nullable_string(),
            "impact": {"type": "string", "minLength": 1},
            "counterevidence_refs": string_array(),
            "authorization_ref": nullable_string(),
            "span_dispositions": {
                "type": "array",
                "items": {"enum": ["MAPPED", "AMBIGUOUS", "NOT_APPLICABLE", "REJECTED", "UNREVIEWED"]},
            },
            "status": {"enum": ["CANDIDATE", "HOLD", "NOT_RUN"]},
            "created_at": {"type": "string", "pattern": DT},
        },
    }

    # Strengthen Navigator, CompileStageRecord, AfcCandidate and MaturityClaim.
    nav = defs["EngineeringNavigatorDecision"]
    nav["properties"].update({
        "adapter_version": nullable_string(),
        "adapter_scope": nullable_string(),
        "gap_ref": nullable_string(),
        "negative_evidence_refs": string_array(),
        "constraint_ref": nullable_string(),
        "span_dispositions": {
            "type": "array",
            "items": {"enum": ["MAPPED", "AMBIGUOUS", "NOT_APPLICABLE", "REJECTED", "UNREVIEWED"]},
        },
    })
    comp = defs["CompileStageRecord"]
    comp["properties"].update({
        "approved_bridge": {"type": "boolean"},
        "cp_ref": nullable_string(),
        "tp_ref": nullable_string(),
        "tni_ref": nullable_string(),
        "profile_level": nullable_string(HEX64 if False else r"^MCF-L[0-5]$|^GENERAL$"),
    })
    afc = defs["AfcCandidate"]
    afc["required"] = [
        "schema_version", "kind", "candidate_id", "profile", "record_id", "revision",
        "parent_digest", "content_digest", "algorithm_ref", "function_refs", "code_refs",
        "domain", "ir_level", "candidate_stage", "asset_key", "evidence_refs", "status",
        "authority_granted",
    ]
    afc["properties"].update({
        "profile": {"type": "string", "pattern": "^(E10-10T|E12-11\\+1|PRIOR-11\\+1|HY-LTK|hqmcf-qfc-mcf|GENERAL)$"},
        "record_id": {"type": "string", "minLength": 1},
        "revision": {"type": "integer", "minimum": 1},
        "parent_digest": nullable_string(HEX64),
        "content_digest": {"type": "string", "pattern": HEX64},
        "algorithm_ref": nullable_string(),
        "function_refs": string_array(),
        "code_refs": string_array(),
        "candidate_stage": {"enum": ["D5", "D6", "D7"]},
        "asset_key": {"type": "string", "minLength": 1},
        "status": {"enum": ["CANDIDATE", "HOLD", "NOT_RUN"]},
    })
    mat = defs["MaturityClaim"]
    mat["properties"]["allowed_claim"] = {
        "enum": [
            "READ_ONLY_CANDIDATE_REFERENCE_PROFILE",
            "LOCAL_STRUCTURAL_PASS_ONLY",
            "NO_PERFORMANCE_CLAIM",
            "NOT_RUN",
            "HOLD",
            "CANDIDATE_ONLY",
        ]
    }
    # Add dual-channel research metadata to EvidenceClaim.
    ev = defs["EvidenceClaim"]
    ev["required"].append("research_channel")
    ev["properties"]["research_channel"] = {"enum": ["A", "B", "A_AND_B"]}
    # WorkPackage write_scope must be a non-empty list of strings.
    wp = defs["WorkPackage"]
    wp["properties"]["write_scope"] = string_array(1)
    # E12 adopts SUNF v3 strict schemas for these shared governance objects.
    schema["cross_schema_refs"] = {
        "GateReceipt": "sunf-hmgf-contract-v3.schema.json#/$defs/GateReceipt",
        "QualificationReceipt": "sunf-hmgf-contract-v3.schema.json#/$defs/QualificationReceipt",
        "ReleaseDecision": "sunf-hmgf-contract-v3.schema.json#/$defs/ReleaseDecision",
        "LKGManifest": "sunf-hmgf-contract-v3.schema.json#/$defs/LKGManifest",
    }
    return schema


def build_examples() -> dict[str, dict]:
    examples = {
        p.name: json.loads(p.read_text(encoding="utf-8"))
        for p in sorted(V1_EXAMPLES.glob("*.json"))
    }
    for obj in examples.values():
        obj["schema_version"] = 2

    for key in ("kaf-record-knowledge.json", "kaf-record-algorithm.json"):
        obj = examples[key]
        obj.update(
            {
                "claim_scope": "candidate-research-only",
                "access_scope": "RESTRICTED_INTERNAL",
                "rights_ref": "RIGHT-E12-CANDIDATE-ONLY",
                "valid_from": "2026-12-25T00:00:00Z",
                "valid_to": None,
                "observation_time": "2026-12-25T00:00:00Z",
                "recorded_at": "2026-12-25T00:00:00Z",
                "created_by": "main",
                "reviewer_receipt_refs": [],
                "revoke_ref": None,
                "disposition": "SUPPORT_ONLY",
            }
        )
        obj["typed_edges"] = [
            {
                "schema_version": 2,
                "kind": "TypedEdge",
                "edge_id": "EDGE-001",
                "edge_type": "DERIVED_FROM",
                "from_id": obj["record_id"],
                "from_revision": 1,
                "from_digest": obj["content_digest"],
                "to_id": "SP-001",
                "to_revision": 1,
                "to_digest": "b" * 64,
                "scope": "candidate-research-only",
                "required": True,
                "created_at": "2026-12-25T00:00:00Z",
            }
        ]

    examples["evidence-claim.json"].update(
        {
            "research_channel": "A",
            "axes": {
                "provenance": "VERIFIED",
                "independence": "SINGLE_ORIGIN",
                "semantic_alignment": "VERIFIED",
                "challenge": "RESISTED",
            },
            "maturity": "SUPPORTED",
            "challenge_required": True,
        }
    )
    examples["navigator-decision.json"].update(
        {
            "adapter_version": "1.0.0-candidate",
            "adapter_scope": "scope://e12-kaf/read-only",
            "gap_ref": None,
            "negative_evidence_refs": [],
            "constraint_ref": None,
            "span_dispositions": ["MAPPED"],
        }
    )
    examples["compile-stage-d7.json"].update(
        {
            "approved_bridge": True,
            "cp_ref": "CP-001",
            "tp_ref": "TP-001",
            "tni_ref": "TNI-001",
            "profile_level": "GENERAL",
        }
    )
    examples["afc-candidate.json"].update(
        {
            "profile": "E12-11+1",
            "record_id": "KAF-A-001",
            "revision": 1,
            "parent_digest": None,
            "content_digest": "a" * 64,
            "candidate_stage": "D7",
            "asset_key": "profile=E12-11+1;stable_id=KAF-A-001;kind=algorithm;revision=1;digest=" + "a" * 64,
            "status": "CANDIDATE",
        }
    )
    examples["maturity-claim.json"].update(
        {
            "allowed_claim": "READ_ONLY_CANDIDATE_REFERENCE_PROFILE",
            "evidence_refs": ["E12-CRE_Workspace/HY-LTK_Workspace/CLOSEOUT.md:1-5"],
        }
    )
    examples["kaf-record-algorithm.json"]["source_refs"] = ["HY-WS:delivery_manifest_main.json#metadata-only"]

    examples["handoff-envelope.json"] = {
        "schema_version": 2,
        "kind": "HandoffEnvelope",
        "handoff_id": "HO-001",
        "from_domain": "E12-KAF",
        "to_domain": "SUNF-VNMCE",
        "work_order_ref": "WO-READONLY-DRYRUN-001",
        "aes_manifest_ref": "AESMANIFEST-LOCAL-DEMO-001",
        "subject_digest": "b" * 64,
        "scope_ref": "scope://e12-kaf/read-only",
        "scope_digest": "c" * 64,
        "contract_versions": [
            {"contract": "HandoffEnvelope", "version": "v3"},
            {"contract": "E12-KAF-Integration", "version": "v2"},
        ],
        "ontology_version": "GEN2_ONTOLOGY_V3",
        "mapped_types": ["CellProfile", "IntentContract"],
        "records": ["KAF-K-001"],
        "inputs": ["SP-001"],
        "outputs": ["dry-run-only"],
        "evidence_refs": ["EV-DEMO-001"],
        "open_crs": ["CR-KAF-01"],
        "requested_authority": "READ_ONLY",
        "authority_granted": False,
        "issued_at": "2026-12-25T00:00:00Z",
        "expires_at": "2026-12-26T00:00:00Z",
    }

    examples["effect-receipt.json"] = {
        "schema_version": 2,
        "kind": "EffectReceipt",
        "mission_id": "e12-sunf-global-audit-20261225",
        "effect_id": "EFF-DEMO-001",
        "attempt_id": "ATT-001",
        "attempt": 1,
        "idempotency_key": "IDEM-DEMO-001",
        "intent_ref": "INTENT-DEMO-001",
        "aes_effect_ref": "AES-EFFECT-DEMO-001",
        "grant_ref": "GRANT-DEMO-001",
        "receiver_id": "receiver:local-dry-run",
        "payload_digest": "d" * 64,
        "scope_digest": "e" * 64,
        "provider_receipt_ref": None,
        "observed_outcome": "UNKNOWN",
        "observed_digest": None,
        "readback_ref": None,
        "readback_digest": None,
        "readback_observed_at": None,
        "reconcile_evidence_ref": "RECON-EVIDENCE-DEMO-001",
        "reconciled_at": None,
        "disposition": "SAFE_HOLD",
        "retry_count": 0,
    }
    examples["typed-edge.json"] = examples["kaf-record-knowledge.json"]["typed_edges"][0]
    examples["execution-grant.json"] = {
        "schema_version": 2,
        "kind": "ExecutionGrant",
        "grant_id": "GRANT-DEMO-001",
        "mission_id": "e12-sunf-global-audit-20261225",
        "task_id": "T07",
        "scope_class": "ENGINEERING_BUILD",
        "issuer": "aes-orchestrator-local",
        "subject": "main",
        "goal_digest": "1" * 64,
        "plan_digest": "2" * 64,
        "oracle_digest": "3" * 64,
        "scope_digest": "4" * 64,
        "write_scope": ["harness/", "research/lanes/toolchain/"],
        "payload_digest": "5" * 64,
        "idempotency_key": "IDEM-GRANT-DEMO-001",
        "lease_ref": "LEASE-DEMO-001",
        "lease_id": "LEASE-ID-DEMO-001",
        "fencing_token": "FENCE-001",
        "valid_until": "2026-12-26T00:00:00Z",
        "issued_at": "2026-12-25T00:00:00Z",
        "revoked": False,
        "parallel_authority": False,
        "verify_grant_receipt_ref": None,
    }
    examples["effect-intent.json"] = {
        "schema_version": 2,
        "kind": "EffectIntent",
        "mission_id": "e12-sunf-global-audit-20261225",
        "effect_id": "EFF-DEMO-001",
        "attempt_id": "ATT-001",
        "idempotency_key": "IDEM-DEMO-001",
        "handoff_ref": "HO-001",
        "aes_manifest_ref": "AESMANIFEST-LOCAL-DEMO-001",
        "grant_ref": "GRANT-DEMO-001",
        "lease_ref": "LEASE-DEMO-001",
        "fencing_token": "FENCE-001",
        "receiver_id": "receiver:local-dry-run",
        "payload_digest": "d" * 64,
        "scope_digest": "e" * 64,
        "requested_effect": "candidate sandbox read — not executed",
        "scope": {
            "scope_id": "scope://e12-kaf/read-only",
            "targets": ["read-only-preview"],
            "may_effect": True,
        },
        "attempt": 1,
        "created_at": "2026-12-25T00:00:00Z",
    }
    examples["effect-attempt-record.json"] = {
        "schema_version": 2,
        "kind": "EffectAttemptRecord",
        "mission_id": "e12-sunf-global-audit-20261225",
        "effect_id": "EFF-DEMO-001",
        "attempt_id": "ATT-001",
        "state": "UNKNOWN",
        "retry_count": 0,
        "evidence_ref": "RECON-EVIDENCE-DEMO-001",
        "reconcile_ref": None,
        "updated_at": "2026-12-25T00:00:00Z",
    }
    examples["research-decision.json"] = {
        "schema_version": 2,
        "kind": "ResearchDecision",
        "decision_id": "RD-DEMO-001",
        "research_channel": "A",
        "scientific_stratum": "T",
        "distillation_kind": "DOCUMENT_KNOWLEDGE",
        "question": "Which evidence supports the candidate contract?",
        "alternatives": ["retain as candidate", "hold for missing rights"],
        "chosen_ref": "CLM-KAF-001",
        "impact": "candidate-only; no qualification or runtime permission",
        "counterevidence_refs": [],
        "authorization_ref": None,
        "span_dispositions": ["MAPPED"],
        "status": "CANDIDATE",
        "created_at": "2026-12-25T00:00:00Z",
    }
    return examples


def main() -> int:
    schema = build_schema()
    examples = build_examples()
    OUT_SCHEMA.parent.mkdir(parents=True, exist_ok=True)
    OUT_EXAMPLES.mkdir(parents=True, exist_ok=True)
    OUT_SCHEMA.write_text(json.dumps(schema, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name, obj in examples.items():
        (OUT_EXAMPLES / name).write_text(
            json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    print(json.dumps({"schema": str(OUT_SCHEMA), "definitions": len(schema["$defs"]), "examples": len(examples)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
