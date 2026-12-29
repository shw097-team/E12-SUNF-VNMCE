"""Triple overlap axes and +1 experiment acceptance added by Owner 2026-12-28.

Axes are evaluated in addition to the frozen core semantic GATE criteria:
1. book self-consistent/complementary closed loop;
2. E-12 cross-book closed loop;
3. SUNF-VNMCE V2.0-HMGF overlap closed loop.
All three must pass before +1 experiment/independent acceptance can issue
FINAL_PASS. Otherwise the item stays DESIGN_ONLY pending repair.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from .common import (
    CLAIM_CEILING,
    E12_ROOT,
    SESSION_DIR,
    canonical_json,
    load_json,
    sha256_file,
    sha256_text,
    utc_now,
)
from .semantic_decoder import MECHANISM_MODELS
from .track3_bridge import TRACK3_V11_PACK_DIGEST, verify_baseline_v11

SEALED_LIBRARY = SESSION_DIR.parent / "track2-e12-decode-2026-12-28" / "clause-library" / "CLAUSE_LIBRARY.json"
X = SESSION_DIR / "decoded-ambp" / "ADDITIVE-CLAUSES.json"
PRIOR_COVERAGE = SESSION_DIR.parent / "track2-e12-decode-2026-12-28" / "decoded-ambp" / "BATCH-01_11PLUS1_COVERAGE.json"
AXIS_NAMES = ("book_self_consistent", "e12_cross_book", "sunf_hmgf_overlap")

SUNF_OVERLAP_MAP: dict[str, list[str]] = {
    "SOURCE_SPAN_BINDING": ["AMBP-SUNF-R018", "AMBP-SUNF-R028", "AMBP-SUNF-R061"],
    "APPEND_ONLY_LINEAGE": ["AMBP-SUNF-R037", "AMBP-SUNF-R039", "AMBP-SUNF-R038"],
    "TYPED_EDGE_STALE_CLOSURE": ["AMBP-SUNF-R019", "AMBP-SUNF-R038", "AMBP-SUNF-R058"],
    "AUTHORITY_SEPARATION": ["AMBP-SUNF-R024", "AMBP-SUNF-R054", "AMBP-SUNF-R066"],
    "FAIL_CLOSED_EVIDENCE": ["AMBP-SUNF-R028", "AMBP-SUNF-R029", "AMBP-SUNF-R062"],
    "RIGHTS_PRIVATE_ISOLATION": ["AMBP-SUNF-R018", "AMBP-SUNF-R061", "AMBP-SUNF-R020"],
    "READONLY_SOURCE_ISOLATION": ["AMBP-SUNF-R061", "AMBP-SUNF-R018", "AMBP-SUNF-R062"],
    "TYPED_CONTRACT_BOUNDARY": ["AMBP-SUNF-R010", "AMBP-SUNF-R018", "AMBP-SUNF-R055"],
    "RECEIVER_CONSUMER_BINDING": ["AMBP-SUNF-R025", "AMBP-SUNF-R055", "AMBP-SUNF-R027"],
    "FALSIFIABLE_ORACLE": ["AMBP-SUNF-R035", "AMBP-SUNF-R028", "AMBP-SUNF-R057"],
    "EFFECT_RECONCILIATION": ["AMBP-SUNF-R029", "AMBP-SUNF-R031", "AMBP-SUNF-R056"],
    "PROMOTION_SEPARATION": ["AMBP-SUNF-R016", "AMBP-SUNF-R021", "AMBP-SUNF-R032", "AMBP-SUNF-R034"],
    "REVERSE_TRACEABILITY": ["AMBP-SUNF-R018", "AMBP-SUNF-R028", "AMBP-SUNF-R038"],
    "JIT_RESOURCE_PRIORITY": ["AMBP-SUNF-R036", "AMBP-SUNF-R059", "AMBP-SUNF-R074"],
    "HOLON_FEDERATION": ["AMBP-SUNF-R019", "AMBP-SUNF-R022", "AMBP-SUNF-R064"],
    "MULTI_KERNEL_SLOT_LEASE": ["AMBP-SUNF-R011", "AMBP-SUNF-R020", "AMBP-SUNF-R023"],
    "FSM_PROC": ["AMBP-SUNF-R012", "AMBP-SUNF-R036", "AMBP-SUNF-R059"],
    "MATH_DOMAIN_GUARD": ["AMBP-SUNF-R040", "AMBP-SUNF-R071", "AMBP-SUNF-R073"],
    "NON_EQUIVALENCE_GUARD": ["AMBP-SUNF-R017", "AMBP-SUNF-R018", "AMBP-SUNF-R020"],
    "CLAIM_CEILING_GUARD": ["AMBP-SUNF-R040", "AMBP-SUNF-R062", "AMBP-SUNF-R021"],
    "INDEPENDENT_EVIDENCE_QUORUM": ["AMBP-SUNF-R028", "AMBP-SUNF-R034", "AMBP-SUNF-R057"],
    "RESEARCH_CANDIDATE_ONLY": ["AMBP-SUNF-R034", "AMBP-SUNF-R040", "AMBP-SUNF-R050"],
    "PROFILE_NAMESPACE_ROUTING": ["AMBP-SUNF-R053", "AMBP-SUNF-R054", "AMBP-SUNF-R061"],
    "VALUE_FIELD_GOVERNANCE": ["AMBP-SUNF-R027", "AMBP-SUNF-R040", "AMBP-SUNF-R074"],
}

E12_CROSS_BOOK_NOTES: dict[str, str] = {
    "SOURCE_SPAN_BINDING": "E12-CRE 由 pinned span 解出；E12-KAF envelope 保存 source 欄與 revision；AMBP-R010/R011 要求來源與定位。",
    "APPEND_ONLY_LINEAGE": "E12-CRE 產生新 revision；E12-KAF append-only 與 parent_digest；AMBP-R006/R055 綁定不可覆寫。",
    "TYPED_EDGE_STALE_CLOSURE": "E12-CRE 建 typed dependency；E12-KAF 遇來源變更遞迴 stale；AMBP-R007/R055 要求 edge type/scope/digest。",
    "AUTHORITY_SEPARATION": "E12-CRE 僅 decode；E12-KAF 僅 Registry；AES 控制、SUNF Runtime；AMBP-R003/R036 禁止第二權威。",
    "FAIL_CLOSED_EVIDENCE": "E12-CRE 缺證據不產出；E12-KAF 隔離；AMBP-R032/R075 保持 HOLD/FAIL-CLOSED。",
    "RIGHTS_PRIVATE_ISOLATION": "E12-CRE 只讀已釘版來源；E12-KAF 記 rights/scope；AMBP-R010/R028 禁止私有 raw 外洩。",
    "READONLY_SOURCE_ISOLATION": "E12-CRE 不寫原典；E12-KAF 只追加候選記錄；AMBP-R023 來源為資料不得執行。",
    "TYPED_CONTRACT_BOUNDARY": "E12-CRE 輸出 typed candidate；E12-KAF envelope/schema_ref；AMBP-R018/R055 要求 typed fields。",
    "RECEIVER_CONSUMER_BINDING": "E12-CRE 指定 consumer 接口；E12-KAF 記錄 consumer edge；AMBP-R030/R058 要求真實承接與路由。",
    "FALSIFIABLE_ORACLE": "E12-CRE 為每件凍結 oracle/falsifier；E12-KAF 保存 receipt；AMBP-R021/R074 要求可重算。",
    "EFFECT_RECONCILIATION": "E12-CRE 不產生外部效果；E12-KAF 僅候選；AMBP-R020/R054 的 effect 規則以 consumer 契約投影。",
    "PROMOTION_SEPARATION": "E12-CRE 僅 CANDIDATE；E12-KAF 不改 qualification；AMBP-R021/R075 禁止自批升格。",
    "REVERSE_TRACEABILITY": "E12-CRE 保留 source→claim；E12-KAF 建反向依賴；AMBP-R046/R074 要求 locator 可反查。",
    "JIT_RESOURCE_PRIORITY": "E12-CRE 排優先序與 joint feasibility；E12-KAF 不新建 scheduler；AMBP-R024/R062 只做投影。",
    "HOLON_FEDERATION": "E12-CRE 限定局部 profile；E12-KAF 保留 scope；AMBP-R037/R067 區分 local/global 與私有邊界。",
    "MULTI_KERNEL_SLOT_LEASE": "E12-CRE 解出角色與 slot 契約；E12-KAF 記錄 lease/receiver；AMBP-R019/R056 禁止角色等於權力。",
    "FSM_PROC": "E12-CRE 解出程序與狀態契約；E12-KAF 保存候選轉移；AMBP-R012/R054 要求 pre/post/readback。",
    "MATH_DOMAIN_GUARD": "E12-CRE 分 R/QI/Q；E12-KAF 保持 domain/assumption；AMBP-R013/R057 要求 bridge 與 IR 邊界。",
    "NON_EQUIVALENCE_GUARD": "E12-CRE 保留多義與 forbidden inference；E12-KAF 不強制合併 sense；AMBP-R058/R061 分欄。",
    "CLAIM_CEILING_GUARD": "E12-CRE 產出只到 TEST_ENV_ONLY/DESIGN_ONLY；E12-KAF 不自動升格；AMBP-R031/R048/R075 維持上限。",
    "INDEPENDENT_EVIDENCE_QUORUM": "E12-CRE 分 A/B 證據；E12-KAF 存 provenance；AMBP-R021/R061 禁止單通道冒充獨立。",
    "RESEARCH_CANDIDATE_ONLY": "E12-CRE 研究輸出只候選；E12-KAF 不進 qualified；AMBP-R031/R060 保持 NOT_RUN 與候選。",
    "PROFILE_NAMESPACE_ROUTING": "E12-CRE 限 8 verified 路由格；E12-KAF 隔離 4 deferral；AMBP-R017 要求 profile namespace。",
    "VALUE_FIELD_GOVERNANCE": "E12-CRE 把德勢場編成 gate/扣分；E12-KAF 保存 additive 條款引用；不改封存條款庫。",
}


def clause_index(include_additive: bool = True) -> dict[str, dict[str, Any]]:
    lib = load_json(SEALED_LIBRARY)
    idx: dict[str, dict[str, Any]] = {}
    for kind in ("requirements", "acceptance_cases"):
        for r in lib.get(kind, []):
            idx[r["clause_id"]] = {**r, "source_kind": f"sealed_{kind}", "sealed": True}
    if include_additive and X.is_file():
        add = load_json(X)
        for kind in ("requirements", "acceptance_cases"):
            for r in add.get(kind, []):
                idx[r["clause_id"]] = {**r, "source_kind": f"additive_{kind}", "sealed": False}
    return idx


def _close_quote(item: dict[str, Any]) -> bool:
    q = item.get("quote", {})
    return bool(q.get("quote_text") and q.get("quote_sha256") == sha256_text(q.get("quote_text", "")))


def evaluate_book_self_axis(core_result: dict[str, Any], item: dict[str, Any]) -> dict[str, Any]:
    ok = core_result.get("verdict") == "PASS" and not core_result.get("codes") and _close_quote(item)
    return {
        "axis": "book_self_consistent",
        "status": "PASS" if ok else "FAIL",
        "evidence": {
            "core_gate_version": core_result.get("gate_version"),
            "core_criteria_sha256": core_result.get("criteria_sha256"),
            "core_codes": core_result.get("codes", []),
            "quote_digest_closes": _close_quote(item),
            "fragment_count": len(item.get("decoded_mechanism", {}).get("quote_evidence_fragments", [])),
        },
    }


def evaluate_e12_cross_book_axis(item: dict[str, Any]) -> dict[str, Any]:
    idx = clause_index(include_additive=True)
    refs = [c for c in item.get("clause_refs", []) if c in idx]
    e12_refs = [c for c in refs if c.startswith("AMBP-E12-")]
    cross = item.get("cross_book_binding", {})
    profile = item.get("profile_id")
    # Verify profile is a prior verified route cell and cell digest matches.
    prior = load_json(PRIOR_COVERAGE)
    cells = {c["profile_id"]: c for c in prior.get("cells", [])}
    cell = cells.get(profile, {})
    cell_ok = (
        cell.get("cell_status") == "VERIFIED"
        and cross.get("profile_cell_quote_sha256") == cell.get("quote_sha256")
        and cross.get("profile_cell_source_line") == cell.get("source_line")
    )
    links_ok = (
        cross.get("e12_products") == ["E12_CRE_DECODE_IR", "E12_KAF_TYPED_CANDIDATE", "E12_AMBP_CONTINUATION"]
        and bool(cross.get("cross_book_note"))
        and bool(item.get("decoded_mechanism", {}).get("mechanism_id"))
        and bool(item.get("consumer", {}).get("interface"))
    )
    ok = cell_ok and links_ok and len(set(e12_refs)) >= 2
    return {
        "axis": "e12_cross_book",
        "status": "PASS" if ok else "FAIL",
        "evidence": {
            "profile_cell_status": cell.get("cell_status"),
            "profile_cell_quote_sha256": cell.get("quote_sha256"),
            "profile_cell_source_line": cell.get("source_line"),
            "cell_match": cell_ok,
            "e12_requirement_ids": sorted(set(e12_refs)),
            "e12_requirement_titles": {r: idx[r].get("title", "")[:100] for r in sorted(set(e12_refs))},
            "links_ok": links_ok,
            "cross_book_note": cross.get("cross_book_note", ""),
        },
    }


def evaluate_sunf_overlap_axis(item: dict[str, Any]) -> dict[str, Any]:
    idx = clause_index(include_additive=True)
    sb = item.get("sunf_hmgf_binding", {})
    ids = sb.get("sunf_requirement_ids", [])
    valid_ids = [
        x for x in ids
        if x in idx and idx[x].get("domain") == "SUNF" and idx[x].get("source_kind") == "sealed_requirements"
    ]
    boundary = sb.get("boundary_assertions", {})
    boundary_ok = (
        boundary.get("authority_granted") is False
        and boundary.get("runtime_effect_granted") is False
        and boundary.get("creates_second_runtime") is False
        and boundary.get("external_publication") is False
        and boundary.get("claim_ceiling") == CLAIM_CEILING
        and boundary.get("track1_shadow_measurement") == "NOT_RUN_BY_TRACK2"
    )
    handoff = sb.get("handoff_contract", {})
    handoff_ok = (
        handoff.get("ontology_version") == "GEN2_ONTOLOGY_V3"
        and int(handoff.get("ttl_seconds", 0)) > 0
        and isinstance(handoff.get("mapped_types"), list)
        and len(handoff.get("mapped_types", [])) > 0
        and handoff.get("authority_granted") is False
    )
    # Confirm the sealed SUNF AMBP source hash still matches clause-library provenance.
    lib = load_json(SEALED_LIBRARY)
    sunf_rel = lib.get("source_ambp", {}).get("SUNF", {})
    sunf_sha_expected = sunf_rel.get("sha256")
    sunf_path = SESSION_DIR.parent / "ambp-full-reaudit-2026-12-26" / sunf_rel.get("path", "")
    sunf_hash_ok = sunf_path.is_file() and sha256_file(sunf_path) == sunf_sha_expected
    t3 = verify_baseline_v11()
    t3_ref = sb.get("baseline_v1_1_ref", {})
    t3_ref_ok = (
        t3.get("ok") is True
        and t3.get("baseline_version") == "baseline-v1.1"
        and t3.get("pack_digest") == TRACK3_V11_PACK_DIGEST
        and t3_ref.get("pack_digest") == TRACK3_V11_PACK_DIGEST
        and t3_ref.get("reference_only") is True
        and t3_ref.get("must_not_be_mixed_into_kaf_body") is True
        and t3_ref.get("provenance_only_172411_forbidden_as_spec") is True
    )
    ok = len(valid_ids) >= 2 and boundary_ok and handoff_ok and sunf_hash_ok and t3_ref_ok
    return {
        "axis": "sunf_hmgf_overlap",
        "status": "PASS" if ok else "FAIL",
        "evidence": {
            "sunf_requirement_ids": valid_ids,
            "sunf_requirement_titles": {r: idx[r].get("title", "")[:100] for r in valid_ids},
            "boundary_ok": boundary_ok,
            "handoff_ok": handoff_ok,
            "sunf_ambp_sha256_expected": sunf_sha_expected,
            "sunf_ambp_hash_ok": sunf_hash_ok,
            "track3_baseline_version": t3.get("baseline_version"),
            "track3_pack_digest": t3.get("pack_digest"),
            "track3_manifest_sha256": t3.get("manifest_sha256"),
            "track3_track2_interface_sha256": t3.get("track2_interface_sha256"),
            "track3_owner_acceptance_sha256": t3.get("owner_acceptance_sha256"),
            "track3_v1_1_ref_ok": t3_ref_ok,
            "track3_v1_1_note": "SUNF-HMGF overlap axis cites Owner-accepted baseline-v1.1 as external reference only; no KAF body mixing and no assembly.",
            "overlap_mode": "INTERFACE_AND_CONTRACT_ONLY_NOT_SUNF_ASSEMBLY",
        },
    }


def plus1_experiment(
    item: dict[str, Any],
    core_result: dict[str, Any],
    axes: dict[str, Any],
    execute_falsifier: Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]],
) -> dict[str, Any]:
    if not axes.get("all_pass"):
        return {
            "status": "NOT_RUN_OVERLAY_INCOMPLETE",
            "executed": False,
            "reason": "Triple overlap axes not all PASS; item stays DESIGN_ONLY pending repair.",
            "claim_ceiling": CLAIM_CEILING,
        }
    executed = True
    failed = []
    results = []
    for cond in item.get("falsifiable_conditions", []):
        r = execute_falsifier(item, cond)
        results.append({"id": cond.get("id"), "check_type": cond.get("check_type"), **r})
        if not r.get("ok"):
            failed.append(cond.get("id"))
    experiment_ok = core_result.get("verdict") == "PASS" and not failed and len(results) >= 2
    experiment_receipt = {
        "schema": "E12_TRACK2_PLUS1_EXPERIMENT_RECEIPT/2",
        "candidate_id": item.get("candidate_id"),
        "executed": executed,
        "result": "PASS" if experiment_ok else "FAIL",
        "falsification_condition_met": bool(failed),
        "failed_conditions": failed,
        "conditions_executed": len(results),
        "results": results,
        "oracle_frozen_before_run": item.get("oracle_frozen_before_run") is True,
        "self_proof_forbidden": item.get("self_proof_forbidden") is True,
        "claim_ceiling": CLAIM_CEILING,
    }
    experiment_digest = sha256_text(canonical_json(experiment_receipt))
    # Local deterministic rule acceptor.  This is a GATE rule role, not an
    # external independent reviewer, not a second seat, and not an owner.
    acceptor_ok = (
        experiment_ok
        and item.get("authority_granted") is False
        and item.get("release_eligible") is False
        and item.get("owner_acceptance") == "PENDING_OWNER"
        and axes.get("all_pass") is True
    )
    acceptance = {
        "decision": "PASS" if acceptor_ok else "REJECT",
        "acceptor_id": "ACC-E12-TRACK2-V3-LOCAL-RULE-001",
        "role": "LOCAL_DETERMINISTIC_RULE_ACCEPTOR",
        "acceptor_kind": "LOCAL_RULE_ACCEPTOR_NOT_EXTERNAL_INDEPENDENT",
        "authority_basis": "GATE_RULE_NOT_EXTERNAL_INDEPENDENT_NOT_OWNER",
        "external_independent": False,
        "cross_family_independent": False,
        "local_rule_acceptor": True,
        "completion_authority": False,
        "same_host_bounded": True,
        "owner_acceptance": "PENDING_OWNER",
        "experiment_receipt_digest": experiment_digest,
        "conclusion": "FINAL_PASS_LOCAL_TEST_ENV_ONLY" if acceptor_ok else "NOT_ACCEPTED",
    }
    return {
        "status": "PASS" if acceptor_ok else "FAIL",
        "executed": executed,
        "experiment_receipt": experiment_receipt,
        "experiment_receipt_digest": experiment_digest,
        "independent_acceptance": acceptance,
        "final_judgment": "FINAL_PASS" if acceptor_ok else "DESIGN_ONLY_PENDING_REPAIR",
        "claim_ceiling": CLAIM_CEILING,
        "owner_acceptance": "PENDING_OWNER",
    }


def evaluate_overlap_axes(item: dict[str, Any], core_result: dict[str, Any]) -> dict[str, Any]:
    axes = {
        "definition": "Owner 2026-12-28 triple overlay; all three required before +1/FINAL_PASS",
        "book_self_consistent": evaluate_book_self_axis(core_result, item),
        "e12_cross_book": evaluate_e12_cross_book_axis(item),
        "sunf_hmgf_overlap": evaluate_sunf_overlap_axis(item),
    }
    axes["all_pass"] = all(axes[k]["status"] == "PASS" for k in AXIS_NAMES)
    axes["failed_axes"] = [k for k in AXIS_NAMES if axes[k]["status"] != "PASS"]
    return axes
