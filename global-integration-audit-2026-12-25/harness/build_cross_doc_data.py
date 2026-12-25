from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def write(rel: str, obj) -> None:
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


events = [
    ("CellSpawned", "Native Habitat", "Native Habitat", "CELL-HABITAT", "生命周期/資源", "scope/resource/lifecycle"),
    ("ChartProjected", "SUNDF", "SUNDF", "SUNDF", "投影", "projection/information loss"),
    ("CompositionProposed", "Semantic Topology JIT", "Semantic Topology JIT", "ST-JIT", "候選", "no authority"),
    ("CompositionValidated", "原生共同可行性責任", "SUNF/HMGF joint feasibility", "HMGF-JOINT", "共同可行", "TopologyWitness"),
    ("LeaseGranted", "ONE ECP/alias", "AES Execution Admission (AES-EAG) candidate／OWNER_HOLD", "AES-EAG", "AES orchestrator single writer", "lease/scope/fence + TEST_ENV_ONLY"),
    ("EffectRequested", "MHC/RPEP", "MHC/RPEP + AES RoundGuard", "AES-RG", "AES RoundGuard", "effect intent/admission"),
    ("EffectObserved", "Provider", "Provider/Native Host", "PROVIDER", "provider readback", "actual readback triple"),
    ("EffectReconciled", "SUNDF/RPEP", "AES RoundGuard + SUNDF projection", "AES-RG", "AES RoundGuard", "UNKNOWN reconcile only"),
    ("TaskAccepted", "TQAEP alias", "AES Independent Assurance (AES-IAG) candidate／OWNER_HOLD", "AES-IAG", "only from verify_accept", "RRR/ABAR/FSAR/exact-set"),
    ("EvolutionProposed", "SREM/MAKER", "SREM/MAKER", "SUNF-EVOLUTION", "candidate only", "no self-approval"),
    ("CapabilityQualified", "原生資格權威", "AES-IAG + Owner", "AES-IAG", "Owner qualification", "independent receipt/scope/expiry"),
    ("CellDissolved", "Native Habitat", "Native Habitat", "CELL-HABITAT", "effect/resources settled", "history preserved"),
]
write(
    "deliverables/remediation/SUNF-12-EVENT-TRACEABILITY.json",
    {
        "schema_version": 1,
        "kind": "SUNF_12_EVENT_TRACEABILITY",
        "source": "source/SUNF-VNMCE V2.0-HMGF_討論.md:14498-14517",
        "note": "Event owner mapping is candidate under ASC-SUNF-E12-001; authority-bearing rows remain HOLD until Owner ADR. All events require ID/scope/version/source/causal parent/time/evidence/idempotency key.",
        "events": [
            {
                "event": e,
                "legacy_source_owner": lo,
                "v4_owner": vo,
                "unique_writer_candidate": w,
                "responsibility": r,
                "minimal_invariants": inv,
                "status": "CANDIDATE_OWNER_HOLD" if e in ("LeaseGranted", "TaskAccepted", "CapabilityQualified") else "CANDIDATE",
            }
            for e, lo, vo, w, r, inv in events
        ],
        "events_total": 12,
    },
)

write(
    "deliverables/remediation/RELEASE-GATE-CROSSWALK.json",
    {
        "schema_version": 1,
        "kind": "RELEASE_GATE_6X6_CROSSWALK",
        "source": "source/SUNF-VNMCE V2.0-HMGF_討論.md:14804-14815",
        "note": "evaluate_release requires all six required gates, exact bool true, resolvable receipt refs, owner_ack binding, local_only_marker=false, release_scope/decided_at, no_blocking_cr=true, no_stale=true and all six conjunct evidence true.",
        "conjuncts": [
            {"conjunct": "BaselineVerified", "gate_or_condition": "AES-EXECUTION-GRANT + current PlanRevision/AES baseline", "test": "test_gate_qualification_release_and_lkg_hard_gates"},
            {"conjunct": "ContractConformant", "gate_or_condition": "PA-ASS-SURE-EXACT-SET + contract_conformance conjunct", "test": "test_gate_qualification_release_and_lkg_hard_gates"},
            {"conjunct": "NativeEffectVerified", "gate_or_condition": "AES-EFFECT-RECONCILE + actual readback triple", "test": "test_effect_v2_applied_readback_triple"},
            {"conjunct": "IndependentAcceptance", "gate_or_condition": "AES-FSAR-INDEPENDENT + AES-VERIFY-ACCEPT-MISSION", "test": "test_gate_qualification_release_and_lkg_hard_gates"},
            {"conjunct": "RegressionPassed", "gate_or_condition": "regression conjunct / FSAR+PA exact-set regression result", "test": "test_compile_ir4_and_navigator_and_afc"},
            {"conjunct": "RollbackAvailable", "gate_or_condition": "AES-LKG-ROLLBACK + restore_tested + restore readback digest", "test": "test_gate_qualification_release_and_lkg_hard_gates"},
        ],
        "non_compensable": ["no_blocking_cr", "no_stale", "owner_ack", "local_only_marker=false"],
    },
)

write(
    "deliverables/remediation/CROSS_DOCUMENT_CONSISTENCY_MATRIX.json",
    {
        "schema_version": 1,
        "kind": "CROSS_DOCUMENT_CONSISTENCY_MATRIX",
        "rows": [
            {"concern": "authority_supersession", "canonical": "CANONICAL:22/234-235/252/315 legacy names", "sunf_v4": "A0 clause ASC-SUNF-E12-001 CANDIDATE_OWNER_HOLD", "e12_v2": "R-E12-01 references same clause", "status": "HOLD_PENDING_OWNER_ADR", "test": "test_authority_supersession_requires_hold_until_ratified"},
            {"concern": "16_contracts", "canonical": "CANONICAL:315 explicit mapping", "sunf_v4": "§9.1 + traceability JSON", "e12_v2": "R-E12-24 + same traceability", "status": "TRACEABLE_IMPLEMENTATION_HOLD", "test": "validate_traceability"},
            {"concern": "24_invariants", "canonical": "CANONICAL:40/300/309 hard AND", "sunf_v4": "§9.2 + traceability JSON", "e12_v2": "§5.4 + same traceability", "status": "TRACEABLE_LOCAL_PARTIAL", "test": "validate_traceability"},
            {"concern": "12_events", "canonical": "CANONICAL:315 + source:14498-14517", "sunf_v4": "§9.3 + 12-event traceability", "e12_v2": "references traceability", "status": "TRACEABLE_AUTHORITY_ROWS_HOLD", "test": "event_traceability_count"},
            {"concern": "kaf_record_identity", "canonical": "stable_id/kind/sources/typed_dependencies/status", "sunf_v4": "§9.4 canonical keys", "e12_v2": "v2 schema keeps record_id/asset_type + explicit alias map and adds metadata", "status": "MAPPED_VIA_ALIAS", "test": "test_kaf_missing_envelope_fields_rejected"},
            {"concern": "kaf_state_vs_disposition", "canonical": "fixed state vocabulary; disposition separate", "sunf_v4": "§9.4 + A1", "e12_v2": "8 states + disposition field", "status": "CONSISTENT_CANDIDATE", "test": "test_kaf_invalid_state_support_only_rejected_disposition_ok"},
            {"concern": "hqmcf_namespace", "canonical": "hqmcf-qfc-mcf", "sunf_v4": "uses hqmcf-qfc-mcf", "e12_v2": "schema v2 uses hqmcf-qfc-mcf + alias table", "status": "CONSISTENT_CANDIDATE", "test": "schema profile pattern"},
            {"concern": "handoff_v2", "canonical": "CANONICAL:315 fields", "sunf_v4": "§5 v3 strict", "e12_v2": "HandoffEnvelope v2 matches v3 fields", "status": "CONSISTENT_CANDIDATE", "test": "test_handoff_v2_requires_sunf_v3_fields_and_rejects_legacy"},
            {"concern": "effect_v2", "canonical": "effect/readback/UNKNOWN", "sunf_v4": "§6 + A19", "e12_v2": "EffectIntent/Attempt/Receipt v2 + EffectLedger", "status": "CONSISTENT_CANDIDATE", "test": "test_effect_ledger_idempotency_without_caller_prior"},
            {"concern": "release_gate", "canonical": "CANONICAL:300 + source:14804-14815", "sunf_v4": "§7.5 + A18", "e12_v2": "R-E12-24 + R-RELEASE-CROSSWALK", "status": "STRENGTHENED_LOCAL_EVALUATOR", "test": "test_gate_qualification_release_and_lkg_hard_gates"},
            {"concern": "tool_coverage", "canonical": "named technology selection", "sunf_v4": "A9 + 167-row register", "e12_v2": "R-E12-19 + same register", "status": "NAMED_167_STATUS_CANDIDATE", "test": "validate_tool_matrix"},
            {"concern": "source_counts", "canonical": "historical 64 files", "sunf_v4": "A22 65 files/64 unique", "e12_v2": "R-E12-24 65 files/64 unique; global 82", "status": "CURRENT_SNAPSHOT_CONSISTENT", "test": "numeric_ledger_recompute"},
            {"concern": "toolchain_tree", "canonical": "prior tree digests", "sunf_v4": "A21 official LF 0b37...", "e12_v2": "R-E12-23 official LF 0b37...", "status": "CURRENT_SNAPSHOT_CONSISTENT", "test": "live_toolchain_verifier"},
            {"concern": "eval_maturity", "canonical": "A0-A4 NOT_RUN", "sunf_v4": "A17 adds B0-B4 all NOT_RUN", "e12_v2": "R-E12-25 all NOT_RUN", "status": "NOT_RUN", "test": "claim_ceiling_scan"},
            {"concern": "aat_scope", "canonical": "no false AAT pass", "sunf_v4": "A20 static/gate vs AAT-07/08 NOT_RUN", "e12_v2": "references A20", "status": "LIMITED_STATIC_ONLY", "test": "aat_static_scope"},
            {"concern": "open_holds", "canonical": "HOLD/FAIL-CLOSED", "sunf_v4": "A0/A21/A22 + sections", "e12_v2": "R-E12-25", "status": "OPEN_HOLD_REGISTER", "test": "open_hold_register_present"},
        ],
    },
)

write(
    "deliverables/remediation/OPEN_HOLD_REGISTER.json",
    {
        "schema_version": 1,
        "kind": "OPEN_HOLD_REGISTER",
        "status": "HOLD",
        "claim_scope": "TEST_ENV_ONLY",
        "holds": [
            {"id": "OH-01", "topic": "Owner ACK / K0 / Frozen Oracle / repo baseline / budget", "source_gaps": ["CC-01", "CC-02", "SI-01", "E12-GAP-21", "G-RT-16"], "unlock": "Owner signed scope/ADR/budget/subject+scope digest"},
            {"id": "OH-02", "topic": "RUNTIME_EFFECT authority supersession and AES-EAG/IAG adoption", "source_gaps": ["CC-01", "CC-02", "SI-01"], "unlock": "Owner ADR after independent functional-equivalence review; keep HOLD otherwise"},
            {"id": "OH-03", "topic": "SUNF product Runtime / actual provider effect+readback / RuntimeLKG", "source_gaps": ["G-RT-04", "G-RT-08", "G-RT-16"], "unlock": "new RUNTIME_EFFECT scope + Native Host/Provider enforcement + readback + restore drill"},
            {"id": "OH-04", "topic": "E12-KAF product Registry implementation / SQLite transaction / migrations", "source_gaps": ["G-RT-05", "G-RT-15", "LL-GAP-05", "LL-GAP-12"], "unlock": "approved schema/version + store implementation + stateful tests"},
            {"id": "OH-05", "topic": "Source editions / rights / 11+1 roster / PRIOR namespace", "source_gaps": ["LL-GAP-08", "LL-GAP-09", "SI-05"], "unlock": "Owner rights registry and edition/roster freeze"},
            {"id": "OH-06", "topic": "HY private corpus / trusted issuer / L3-L5 / adapter", "source_gaps": ["G-RT-16", "LL-GAP-04", "E12-GAP-17"], "unlock": "rights/supply-chain audit, independent review, read-only environment"},
            {"id": "OH-07", "topic": "HQMCF gates / IR4 bridge+CP/TP/TNI / QF label conflict", "source_gaps": ["LL-GAP-02", "LL-GAP-03", "LL-GAP-06", "LL-GAP-07", "E12-GAP-07"], "unlock": "math reviewer/Owner adjudication and actual proof receipts"},
            {"id": "OH-08", "topic": "A0-A4 / B0-B4 evaluation and performance claims", "source_gaps": ["G-RT-17", "SI-16"], "unlock": "preregistered protocol, holdout, Owner thresholds, actual runs"},
            {"id": "OH-09", "topic": "AAT-07/08 behavioural validation", "source_gaps": ["G-RT-22"], "unlock": "fresh-AI clean-room generation and migration adapter implementation/run"},
            {"id": "OH-10", "topic": "External tools installation / TRC / Lean / pytest / remote CI", "source_gaps": ["SI-10", "E12-GAP-19", "TOOL-GAP-02", "TOOL-GAP-03"], "unlock": "TRC probe/pin/license/CVE/rollback and installed environment"},
            {"id": "OH-11", "topic": "Cryptographic signatures / principal registry / COI / external trust anchor", "source_gaps": ["G-RT-07"], "unlock": "separate key management and trust anchor scope"},
            {"id": "OH-12", "topic": "Mutable external drift / re-snapshot / tree variant attestation", "source_gaps": ["G-RT-10", "G-RT-25", "LL-GAP-11"], "unlock": "new snapshot run; never overwrite prior receipt bytes"},
        ],
    },
)

print(json.dumps({"events": 12, "cross_document_rows": 16, "open_holds": 12}, ensure_ascii=False))
