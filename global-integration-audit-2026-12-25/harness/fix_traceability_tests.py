from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CONTRACT_TESTS = {
    "CellProfile": "test_authority_stack_and_legacy_alias; test_handoff_v2_requires_sunf_v3_fields_and_rejects_legacy",
    "CellInstance": "test_effect_receipt_hard_rules; test_schema_has_18_defs_and_18_valid_examples",
    "IntentContract": "test_handoff_v2_requires_sunf_v3_fields_and_rejects_legacy",
    "LocalChartSpec": "test_schema_has_18_defs_and_18_valid_examples",
    "ProjectionContract": "test_schema_has_18_defs_and_18_valid_examples; test_handoff_v2_requires_sunf_v3_fields_and_rejects_legacy",
    "BoundaryContract": "test_execution_grant_and_effect_admission_hard_and",
    "BoundaryMapSpec": "test_handoff_v2_requires_sunf_v3_fields_and_rejects_legacy",
    "CompositionContract": "test_compile_ir4_and_navigator_and_afc",
    "TopologyWitness": "test_authority_stack_and_legacy_alias; test_compile_ir4_and_navigator_and_afc",
    "WorkOrder": "test_handoff_v2_requires_sunf_v3_fields_and_rejects_legacy; test_work_package_disjoint_and_requirement_traceability",
    "CoordinationLease": "test_execution_grant_and_effect_admission_hard_and",
    "EffectIntent": "test_effect_receipt_hard_rules; test_execution_grant_and_effect_admission_hard_and",
    "EffectReceipt": "test_effect_receipt_hard_rules; test_effect_ledger_idempotency_without_caller_prior",
    "RechartProposal": "test_effect_ledger_idempotency_without_caller_prior",
    "EvolutionProposal": "test_work_package_disjoint_and_requirement_traceability; test_maturity_claim_overclaim_rejected",
    "QualificationReceipt": "test_gate_qualification_release_and_lkg_hard_gates; test_maturity_claim_overclaim_rejected",
}
INV_TESTS = {
    "INV-01": "test_authority_stack_and_legacy_alias",
    "INV-02": "test_evidence_axes_hard_gate; test_handoff_v2_requires_sunf_v3_fields_and_rejects_legacy",
    "INV-03": "test_registry_ledger_collision_revision_and_stale_closure",
    "INV-04": "test_handoff_v2_requires_sunf_v3_fields_and_rejects_legacy; test_handoff_rejects_embedded_grant_by_schema",
    "INV-05": "test_kaf_invalid_state_support_only_rejected_disposition_ok; test_gate_qualification_release_and_lkg_hard_gates",
    "INV-06": "test_authority_stack_and_legacy_alias; test_handoff_rejects_embedded_grant_by_schema",
    "INV-07": "test_execution_grant_and_effect_admission_hard_and",
    "INV-08": "test_authority_supersession_requires_hold_until_ratified",
    "INV-09": "test_effect_receipt_hard_rules; test_execution_grant_and_effect_admission_hard_and",
    "INV-10": "test_registry_ledger_collision_revision_and_stale_closure",
    "INV-11": "test_navigator_six_decisions_positive_and_negative; test_compile_ir4_and_navigator_and_afc",
    "INV-12": "test_evidence_axes_hard_gate",
    "INV-13": "test_effect_receipt_hard_rules",
    "INV-14": "test_evidence_axes_hard_gate; test_all_47_redteam_mutations_detected",
    "INV-15": "test_effect_ledger_idempotency_without_caller_prior",
    "INV-16": "test_gate_qualification_release_and_lkg_hard_gates",
    "INV-17": "test_maturity_claim_overclaim_rejected; test_gate_qualification_release_and_lkg_hard_gates",
    "INV-18": "test_authority_supersession_requires_hold_until_ratified; test_gate_qualification_release_and_lkg_hard_gates; test_execution_grant_and_effect_admission_hard_and",
    "INV-19": "test_maturity_claim_overclaim_rejected; test_profile_register_source_required_and_claim_scan",
    "INV-20": "test_registry_ledger_collision_revision_and_stale_closure; test_work_package_disjoint_and_requirement_traceability",
    "INV-21": "test_gate_qualification_release_and_lkg_hard_gates",
    "INV-22": "test_registry_ledger_collision_revision_and_stale_closure; test_kaf_missing_envelope_fields_rejected",
    "INV-23": "test_registry_ledger_collision_revision_and_stale_closure; test_gate_qualification_release_and_lkg_hard_gates",
    "INV-24": "test_maturity_claim_overclaim_rejected; test_profile_register_source_required_and_claim_scan; test_evidence_axes_hard_gate",
}


def main() -> int:
    p16 = ROOT / "deliverables/remediation/sunf-16-contract-traceability.json"
    p24 = ROOT / "deliverables/remediation/sunf-24-invariant-traceability.json"
    d16 = json.loads(p16.read_text(encoding="utf-8"))
    d24 = json.loads(p24.read_text(encoding="utf-8"))
    for r in d16["contracts"]:
        r["test"] = CONTRACT_TESTS[r["contract"]]
    for r in d24["invariants"]:
        r["test"] = INV_TESTS[r["id"]]
    p16.write_text(json.dumps(d16, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    p24.write_text(json.dumps(d24, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"contracts": len(d16["contracts"]), "invariants": len(d24["invariants"])}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
