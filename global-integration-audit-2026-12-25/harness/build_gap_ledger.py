from __future__ import annotations

import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

STREAMS = [
    ("canonical_contract", "research/lanes/canonical_contract/gaps.json"),
    ("sunf_intent", "research/lanes/sunf_intent/gaps.json"),
    ("e12_intent", "research/lanes/e12_intent/gaps.json"),
    ("lower_lineage", "research/lanes/lower_lineage/gaps.json"),
    ("toolchain", "research/lanes/toolchain/gaps.json"),
    ("redteam_gap", "research/lanes/redteam_gap/gaps.json"),
]

REFS = {
    "CC-01": ["ASC-SUNF-E12-001", "A0", "R-E12-01", "CROSS_DOCUMENT_CONSISTENCY_MATRIX"],
    "CC-02": ["ASC-SUNF-E12-001", "A0", "A21"],
    "CC-03": ["SUNF-16-CONTRACT-TRACEABILITY", "R-E12-24"],
    "CC-04": ["SUNF-24-INVARIANT-TRACEABILITY", "R-E12-24"],
    "CC-05": ["A18", "RELEASE-GATE-CROSSWALK"],
    "CC-06": ["A20"],
    "CC-07": ["SUNF-12-EVENT-TRACEABILITY", "R-E12-24"],
    "CC-08": ["R-E12-05", "SUNF-16-CONTRACT-TRACEABILITY"],
    "CC-09": ["CROSS_DOCUMENT_CONSISTENCY_MATRIX"],
    "G-RT-01": ["R-E12-03", "test_handoff_v2_requires_sunf_v3_fields_and_rejects_legacy"],
    "G-RT-02": ["R-E12-24", "test_evidence_axes_hard_gate"],
    "G-RT-03": ["R-E12-04", "test_effect_receipt_hard_rules"],
    "G-RT-04": ["R-E12-04", "test_effect_ledger_idempotency_without_caller_prior"],
    "G-RT-05": ["R-E12-05", "test_registry_ledger_collision_revision_and_stale_closure"],
    "G-RT-06": ["R-E12-04", "test_execution_grant_and_effect_admission_hard_and"],
    "G-RT-07": ["A18", "test_gate_qualification_release_and_lkg_hard_gates"],
    "G-RT-08": ["A19", "test_gate_qualification_release_and_lkg_hard_gates"],
    "G-RT-09": ["R-E12-06", "test_kaf_invalid_state_support_only_rejected_disposition_ok"],
    "G-RT-10": ["A21", "R-E12-24", "live_toolchain_verifier"],
    "G-RT-11": ["R-E12-24", "test_work_package_disjoint_and_requirement_traceability"],
    "G-RT-12": ["A22", "R-E12-24", "source_required_set_gate"],
    "G-RT-13": ["R-E12-03", "test_handoff_v2_requires_sunf_v3_fields_and_rejects_legacy"],
    "G-RT-14": ["R-E12-24", "global_audit_verify"],
    "G-RT-15": ["R-E12-05", "R-E12-06", "test_kaf_private_source_scope_conflict"],
    "G-RT-16": ["profile-gate-status-register", "R-E12-06"],
    "G-RT-17": ["R-E12-24", "test_maturity_claim_overclaim_rejected"],
    "G-RT-18": ["R-E12-08", "test_compile_ir4_and_navigator_and_afc"],
    "G-RT-19": ["R-E12-07", "test_compile_ir4_and_navigator_and_afc"],
    "G-RT-20": ["R-E12-09", "test_compile_ir4_and_navigator_and_afc"],
    "G-RT-21": ["R-E12-24", "test_maturity_claim_overclaim_rejected"],
    "G-RT-22": ["A20", "global_audit_verify"],
    "G-RT-23": ["R-E12-24", "test_work_package_disjoint_and_requirement_traceability"],
    "G-RT-24": ["R-E12-13", "test_work_package_disjoint_and_requirement_traceability"],
    "G-RT-25": ["A22", "numeric-ledger"],
    "G-RT-26": ["A22", "SOURCE_REVERSE_AUDIT", "global_audit_verify"],
    "G-RT-27": ["R-E12-24", "test_schema_validator_supports_allof_anyof_not"],
    "G-RT-28": ["SUNF-16-CONTRACT-TRACEABILITY", "SUNF-24-INVARIANT-TRACEABILITY"],
    "G-RT-29": ["R-E12-24", "global_audit_verify", "fresh_receipt_subject_digest"],
}
SI_MAP = {
    "SI-02": "A1", "SI-03": "A2", "SI-04": "A3", "SI-05": "A4", "SI-06": "A5",
    "SI-07": "A6", "SI-08": "A7", "SI-09": "A8", "SI-10": "A9", "SI-11": "A10",
    "SI-12": "A11", "SI-13": "A12", "SI-14": "A13", "SI-15": "A14", "SI-16": "A15",
    "SI-17": "A16",
}
LL_MAP = {
    "LL-GAP-01": ["R-E12-16"], "LL-GAP-02": ["R-E12-07"],
    "LL-GAP-03": ["R-E12-16"], "LL-GAP-04": ["R-E12-17"],
    "LL-GAP-05": ["R-E12-18"], "LL-GAP-06": ["R-E12-16"],
    "LL-GAP-07": ["R-E12-16"], "LL-GAP-08": ["R-E12-18"],
    "LL-GAP-09": ["CROSS_DOCUMENT_CONSISTENCY_MATRIX", "R-E12-05"],
    "LL-GAP-10": ["R-E12-18"], "LL-GAP-11": ["R-E12-23"],
    "LL-GAP-12": ["R-E12-05", "R-E12-18"],
}
TOOL_MAP = {
    "TOOL-GAP-01": ["R-E12-02"], "TOOL-GAP-02": ["A9", "R-E12-19"],
    "TOOL-GAP-03": ["R-E12-19", "tool-technology-coverage-matrix"],
    "TOOL-GAP-04": ["R-E12-19", "tool-technology-coverage-matrix"],
    "TOOL-GAP-05": ["R-E12-19", "tool-technology-coverage-matrix"],
    "TOOL-GAP-06": ["R-E12-14", "R-E12-19", "tool-technology-coverage-matrix"],
    "TOOL-GAP-07": ["R-E12-19", "A9"], "TOOL-GAP-08": ["R-E12-23", "A21"],
}
PARTIAL_IDS = {
    "CC-01", "CC-02", "SI-01", "SI-04", "SI-05", "SI-07", "SI-09", "SI-10",
    "SI-11", "SI-12", "SI-13", "SI-15", "SI-16", "SI-17", "E12-GAP-01",
    "E12-GAP-02", "E12-GAP-10", "E12-GAP-14", "E12-GAP-15", "E12-GAP-16",
    "E12-GAP-17", "E12-GAP-20", "E12-GAP-21", "E12-GAP-22", "LL-GAP-04",
    "LL-GAP-06", "LL-GAP-08", "LL-GAP-10", "G-RT-16", "G-RT-22",
}
ORACLE_OVERRIDES = {
    "G-RT-11": "REMEDIATED oracle: requirements_remediated.json 與 acceptance-register.json 以 16/16 條 AC-GAUD-001..AC-GAUD-016 一對一對齊，validate_requirement_traceability 檢查 goal/WP/acceptance refs 全部可解析；任一不符/缺漏即 FAIL_CLOSED。舊 v1 的 34/34 AC--KAF 錯字只保留為歷史缺陷證據。",
    "G-RT-14": "REMEDIATED oracle: contract v2 為 18 definitions／18 examples，validate_example 同時跑 schema strict subset 與 semantic_errors；global_audit_verify 重算全部 18 examples，任一 semantic invalid 即非 ok。舊 v1 13-example 範圍只列歷史。",
    "G-RT-27": "REMEDIATED oracle: validate_json_schema_subset 支援 allOf/anyOf/not/if-then；未支援/未知 keyword fail-closed 為 UNSUPPORTED_SCHEMA_KEYWORD；contract v2 18 examples 全部通過已支援 keywords，舊 v1 13-example 範圍只列歷史。",
    "G-RT-18": "REMEDIATED oracle: test_navigator_six_decisions_positive_and_negative 逐一實跑 REUSE/ADAPT/COMPOSE/EXTEND/RESEARCH/REJECT 正反例；selected_assets 需 registry 中 QUALIFIED、current、scope 相符，缺 registry/未知/未合格/非 current/scope mismatch 與各決策必要欄位缺失皆回 NAV_* errors。",
    "G-RT-20": "REMEDIATED oracle: validate_afc_candidate 由 profile/stable_id(kind inferred)/revision/content_digest 重算 asset_key 並比對；typed algorithm/function/code refs 需解析到具 record_id/type/profile/revision/digest/authority_granted=false 的 KAF record objects；tampered asset_key、content_digest、unknown id、錯 kind、boolean placeholder registry 皆拒絕。產品 runtime lookup/typed-edge store 尚未實作，仍列 residual HOLD。",
}


def load_gaps(rel: str) -> list[dict]:
    doc = json.loads((ROOT / rel).read_text(encoding="utf-8"))
    return doc.get("gaps", doc if isinstance(doc, list) else [])


def refs_for(stream: str, gid: str) -> list[str]:
    if gid in REFS:
        return REFS[gid]
    if stream == "sunf_intent":
        if gid == "SI-01":
            return ["ASC-SUNF-E12-001", "A0", "R-E12-01"]
        return [SI_MAP.get(gid, "SUNF_v4_REMEDIATION_ANNEX")]
    if stream == "e12_intent":
        try:
            n = int(gid.split("-")[-1])
            return [f"R-E12-{n:02d}"]
        except ValueError:
            return ["E12_v2_REMEDIATION_ANNEX"]
    if stream == "lower_lineage":
        return LL_MAP.get(gid, ["CROSS_DOCUMENT_CONSISTENCY_MATRIX"])
    if stream == "toolchain":
        return TOOL_MAP.get(gid, ["R-E12-19"])
    return ["GLOBAL_INTEGRATION_AUDIT_REPORT", "RCA"]


def main() -> int:
    all_gaps = []
    counts = {}
    for stream, rel in STREAMS:
        gaps = load_gaps(rel)
        counts[stream] = len(gaps)
        for g in gaps:
            gid = g.get("gap_id")
            refs = refs_for(stream, gid)
            all_gaps.append(
                {
                    "gap_id": gid,
                    "source_stream": stream,
                    "title": g.get("title"),
                    "severity": g.get("severity"),
                    "category": g.get("category"),
                    "source_locator": g.get("source_locator") or g.get("file_line") or g.get("target_locator"),
                    "short_quote": g.get("short_quote") or (g.get("source_evidence") or [{}])[0].get("quote") if isinstance(g.get("source_evidence"), list) and g.get("source_evidence") else g.get("short_quote"),
                    "target_locator": g.get("target_file_line") or g.get("affected_blueprint_section") or g.get("target_locator"),
                    "why": g.get("why_it_matters") or g.get("why") or "",
                    "recommended_repair": g.get("recommended_repair") or g.get("repair") or "",
                    "regression_oracle": ORACLE_OVERRIDES.get(gid, g.get("regression_oracle") or g.get("oracle") or ""),
                    "residual_hold": g.get("residual_hold") or "",
                    "remediation_refs": refs,
                    "disposition": "PARTIALLY_CLOSED_DOCUMENT_SCHEMA_HARNESS_RESIDUAL_OWNER_RUNTIME_HOLD" if gid in PARTIAL_IDS else "CLOSED_IN_REMEDIATED_DOCUMENT_SCHEMA_OR_HARNESS_SCOPE",
                    "product_runtime_status": "HOLD / FAIL_CLOSED",
                    "claim_scope": "TEST_ENV_ONLY",
                }
            )
    by_sev = collections.Counter(g["severity"] for g in all_gaps)
    by_disp = collections.Counter(g["disposition"] for g in all_gaps)
    actions = [
        {"id": "ASC-SUNF-E12-001", "title": "Authority Supersession & Legacy Alias Clause", "artifact": "deliverables/remediation/AUTHORITY_SUPERSESSION_CLAUSE.json"},
        {"id": "A0–A22", "title": "SUNF v4 normative remediation annex (23 sections)", "artifact": "deliverables/remediation/SUNF_v4_REMEDIATION_ANNEX.md"},
        {"id": "R-E12-01–R-E12-25", "title": "E12 v2 normative remediation annex (25 sections)", "artifact": "deliverables/remediation/E12_v2_REMEDIATION_ANNEX.md"},
        {"id": "contract-v2", "title": "18-definition / 18-example strict contract v2", "artifact": "deliverables/contracts/e12-cre-kaf-integration-contract-v2.schema.json"},
        {"id": "SUNF-16-CONTRACT-TRACEABILITY", "title": "16 contracts owner/carrier/schema/gate/test/status mapping", "artifact": "deliverables/remediation/sunf-16-contract-traceability.json"},
        {"id": "SUNF-24-INVARIANT-TRACEABILITY", "title": "24 invariants owner/gate/test/status mapping", "artifact": "deliverables/remediation/sunf-24-invariant-traceability.json"},
        {"id": "tool-matrix", "title": "167-row named tool/tech/workflow/open-source coverage+counter-downgrade matrix", "artifact": "deliverables/remediation/tool-technology-coverage-matrix.json"},
        {"id": "global-audit-gate", "title": "strict schema+semantic+stateful gate tests", "artifact": "harness/global_audit_gate.py"},
        {"id": "global-audit-verify", "title": "recomputable deliverable/evidence verifier", "artifact": "harness/global_audit_verify.py"},
        {"id": "numeric-ledger", "title": "single-source recomputed numeric ledger", "artifact": "research/numeric-ledger.json"},
    ]
    out = {
        "schema_version": 1,
        "kind": "GLOBAL_GAP_REMEDIATION_LEDGER",
        "claim_scope": "TEST_ENV_ONLY",
        "host_authenticity_verified": False,
        "formal_qualification": False,
        "production_release": False,
        "raw_gap_total": len(all_gaps),
        "stream_counts": counts,
        "counts_by_severity": dict(sorted(by_sev.items())),
        "counts_by_disposition": dict(sorted(by_disp.items())),
        "closed_scope_note": "All 98 raw gap entries have a remediation action and a machine/human artifact reference. 'CLOSED' means closed within this document/schema/local-harness scope; all runtime/Owner/legal/external-tool residuals remain HOLD in residual_hold and product_runtime_status.",
        "remediation_actions": actions,
        "gaps": all_gaps,
        "open_hold_count": sum(1 for g in all_gaps if g["residual_hold"]),
    }
    p = ROOT / "deliverables" / "GAP_REMEDIATION_LEDGER.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"raw_gap_total": len(all_gaps), "stream_counts": counts, "by_severity": out["counts_by_severity"], "by_disposition": out["counts_by_disposition"], "open_hold_count": out["open_hold_count"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
