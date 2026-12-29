#!/usr/bin/env python3
"""Build the closure residual ledger (with prior-14 reconciliation) and cost ledger."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import (  # noqa: E402
    CLAIM_CEILING,
    OWNER_ACCEPTANCE,
    SESSION_DIR,
    load_json,
    sha256_file,
    utc_now,
    write_json,
    write_text,
)

LEDGER = SESSION_DIR / "ledger"
PRIOR = SESSION_DIR.parent / "track2-full-2026-12-28"
PRIOR_RESIDUAL = PRIOR / "ledger" / "RESIDUAL-LEDGER.json"


def _ref(rel: str) -> dict:
    p = SESSION_DIR / rel
    return {"path": rel, "exists": p.is_file(), "sha256": sha256_file(p) if p.is_file() else None}


def build_residual() -> dict:
    prior_doc = load_json(PRIOR_RESIDUAL) if PRIOR_RESIDUAL.is_file() else {}
    prior_entries = {r["id"]: r for r in prior_doc.get("residuals", [])}
    now = utc_now()
    due = "2027-01-15"

    prior_disposition = {
        "R-T2V2-01": {
            "prior_disposition": "CARRIED_FORWARD_TO_R-T2V3-01",
            "closure_note": "4 格仍無法綁 canonical edition/rights/span；已逐格重查並更新 typed trigger、owner ticket 與補償，不生成 verified item。",
            "evidence_refs": ["decoded-ambp/DEFERRAL-DISPOSITION.json", "decoded-ambp/COVERAGE-11PLUS1-V3.json"],
        },
        "R-T2V2-02": {
            "prior_disposition": "CARRIED_FORWARD_TO_R-T2V3-02",
            "closure_note": "四機制已由第二席逐項核定：3 NO_STRONG_ANCHOR、1 STRONG_ANCHOR_REFERENCE_ONLY；全部 DESIGN_ONLY、dual_promotion_allowed=false，Owner countersign 仍 PENDING_OWNER。",
            "evidence_refs": ["g4/G4-DISPOSITION-V3.json", "g4/G4-SECOND-SEAT-REVIEW.json"],
        },
        "R-T2V2-03": {
            "prior_disposition": "CARRIED_FORWARD_TO_R-T2V3-05",
            "closure_note": "E1 HOLON 已真跑 12 組＋4 演練（非模擬、非 NOT_RUN）；但因無 calibrated cross-family checker 與 token metering UNKNOWN，E1_PROMOTION_ELIGIBLE=false。",
            "evidence_refs": ["holon/E1-HOLON-REAL-RESULT.json", "holon/E1-HOLON-REAL-DRILLS.json"],
        },
        "R-T2V2-04": {
            "prior_disposition": "CLOSED_BY_THIS_CLOSURE",
            "closure_note": "第二席 direct CLI 分層盲抽 v3 clean pass：真件 20/20 PASS、known-bad 12/12 REJECT、模型硬門 deepseek-v4.1-flash 通過；先前連線失敗嘗試保留，未換件重抽。",
            "evidence_refs": ["checker/SEAT2-SPOT-V3-RESULT.json", "checker/SEAT2-SPOT-V3-ATTEMPT-01-FAILED.json"],
        },
        "R-T2V2-05": {
            "prior_disposition": "CLOSED_BY_THIS_CLOSURE",
            "closure_note": "v3 供件 raw=115、effective_n=83，均 ≥ 74；unique quotes=115、覆蓋空格=0、三軸 115/115 PASS、mutation 2760/2760 killed、shuffle 全拒。",
            "evidence_refs": ["supply-v3/SUPPLY-MANIFEST.json", "supply-v3/DIVERSITY-REPORT.json", "supply-v3/MUTATION-REPORT.json"],
        },
        "R-T2V2-06": {
            "prior_disposition": "CLOSED_BY_THIS_CLOSURE",
            "closure_note": "原 39 筆術語待審已逐項裁定，pending_unadjudicated=0；v3 新詞亦逐項入帳。",
            "evidence_refs": ["dictionary/TERM-ADJUDICATION.json"],
        },
        "R-T2V2-07": {
            "prior_disposition": "CARRIED_FORWARD_TO_R-T2V3-03",
            "closure_note": "V5.5 已重新對帳：declared 360、actual 356（56 increment + 300 inherited），delta 4 如實保留不捏造。",
            "evidence_refs": ["dictionary/V55-RECONCILIATION.json"],
        },
        "R-T2V2-08": {
            "prior_disposition": "CARRIED_FORWARD_TO_R-T2V3-04",
            "closure_note": "166 AMBP 產品 AC 基線維持 NOT_RUN；本程 35 條 Track2-scoped 局部檢查全 PASS，但不冒充產品驗收。",
            "evidence_refs": ["acceptance/AC-166-FINAL-SUMMARY.json", "acceptance/AC-166-FINAL-STATUS.tsv"],
        },
        "R-T2V2-09": {
            "prior_disposition": "CARRIED_FORWARD_TO_R-T2V3-04",
            "closure_note": "12 OPEN_HOLD 全部維持 open、0 closed；本程無權關閉。",
            "evidence_refs": ["acceptance/OPEN-HOLD-INVENTORY.json"],
        },
        "R-T2V2-10": {
            "prior_disposition": "CLOSED_BY_THIS_CLOSURE",
            "closure_note": "hidden set 對齊最終 GATE 3.1 schema 後先封存，再直接跑 GATE 並揭曉：30/30 正確（6 positive + 24 known-bad）；舊 hidden set 保留。",
            "evidence_refs": ["checker/HIDDEN-SET-ALIGNED-V31-RUN-REVEAL.json", "checker/HIDDEN-SET-ALIGNED-V31-PRE-REVEAL.json"],
        },
        "R-T2V2-11": {
            "prior_disposition": "CLOSED_BY_THIS_CLOSURE",
            "closure_note": "v3 供件有 4 件 value-field applicable，guard 全部通過、0 violations。",
            "evidence_refs": ["supply-v3/VALUE-FIELD-ITEMS.json"],
        },
        "R-T2V2-12": {
            "prior_disposition": "CARRIED_FORWARD_TO_R-T2V3-07",
            "closure_note": "已改由異 session／異 harness 的第二席 direct CLI 做外部獨立審查；惟模型仍為同一 pinned deepseek-v4.1-flash，屬 same-model bounded，不宣稱跨家族獨立。",
            "evidence_refs": ["review/EXTERNAL-SECOND-SEAT-REVIEW.json", "review/EXTERNAL-REVIEW-PACK.json"],
        },
        "R-T2V2-13": {
            "prior_disposition": "CLOSED_UNDER_DEFINED_ANTI_TEMPLATE_TEST_WITH_DISCLOSED_CONNECTIVE_RESIDUAL",
            "closure_note": "解碼器升級 v3.0.0：每件 decoded_rule 至少含 2 段精確引文片段、invariant/boundary 各至少 1 段，banned v2 shell hits=0、template_shell_residual_count=0；非引文 connective skeleton 之殘餘如實另列 R-T2V3-08。",
            "evidence_refs": ["supply-v3/TEMPLATE-SHELL-REPORT.json", "scaffold/semantic_decoder.py"],
        },
        "R-T2V2-14": {
            "prior_disposition": "CLOSED_BY_THIS_CLOSURE",
            "closure_note": "+1 接受器已重標 LOCAL_DETERMINISTIC_RULE_ACCEPTOR、external_independent=false、completion_authority=false、independent_of_maker/checker=false；115/115 一致。",
            "evidence_refs": ["supply-v3/SUPPLY-MANIFEST.json", "scaffold/semantic_gate.py"],
        },
    }

    prior_items = []
    for pid in sorted(prior_entries):
        src = prior_entries[pid]
        d = prior_disposition[pid]
        row = {
            "id": pid,
            "prior_entry_ref": f"../track2-full-2026-12-28/ledger/RESIDUAL-LEDGER.json#{pid}",
            "prior_category": src.get("category"),
            "prior_title": src.get("title"),
            "prior_status_before_closure": src.get("status"),
            **d,
            "prior_required_fields": {k: src.get(k) for k in ("impact", "trigger", "due_date", "compensation")},
        }
        prior_items.append(row)

    new_residuals = [
        {
            "id": "R-T2V3-01",
            "category": "TYPED_DEFERRAL",
            "level": "M",
            "status": "OPEN_TYPED_DECLARED_NON_BLOCKING",
            "blocks_closure_exit": False,
            "blocks_assembly_or_promotion": True,
            "carried_from_prior": ["R-T2V2-01"],
            "title": "4 個 profile 格維持 typed deferral（P-B07 / P-D09 / P-D10 / P-D11），無 canonical edition/rights/span 可綁",
            "impact": "11+1 分母為 8 verified + 4 typed deferral；4 格無 verified 供件，D2 NO_MAPPING=4/12；不得以藍圖或推測版本冒充 edition。",
            "trigger": "Owner/權利面提供 canonical edition、rights/license、edition digest 與逐字 span；P-B07 須先解 OH-05。收到後逐格重驗可綁性，能綁才轉 verified，否則維持 typed deferral。",
            "due_date": due,
            "compensation": "維持 typed deferral，不生成 verified candidate、不混算分母、不捏造 mapping；D2 與 denominator 一致揭露 4/12 NO_MAPPING。",
            "evidence_refs": [
                "decoded-ambp/DEFERRAL-DISPOSITION.json",
                "decoded-ambp/COVERAGE-11PLUS1-V3.json",
                "decoded-ambp/D2-SCOPE-MAP-V3.json",
            ],
            "owner_acceptance": OWNER_ACCEPTANCE,
        },
        {
            "id": "R-T2V3-02",
            "category": "NO_STRONG_ANCHOR",
            "level": "M",
            "status": "OPEN_TYPED_DECLARED_NON_BLOCKING",
            "blocks_closure_exit": False,
            "blocks_assembly_or_promotion": True,
            "carried_from_prior": ["R-T2V2-02"],
            "title": "G4 四機制第二席核定：3 個無強錨點、1 個僅 reference-only；全部 DESIGN_ONLY、雙升格排除、Owner countersign 待簽",
            "impact": "delegation_decay / permit_interception / effect_reconciliation 為 NO_STRONG_ANCHOR_DESIGN_ONLY；evolution_eligibility 為 STRONG_ANCHOR_REFERENCE_ONLY（MDPI Digital, T1, 2026-11-30），僅供參照非正式 qualification。4/4 dual_promotion_allowed=false；owner_countersigned=0。",
            "trigger": "Owner countersign；或於嚴格窗 2026-11-01..2026-12-28 內補入足以說服第二席的 T1/T2 強錨點後，重跑第二席逐機制核定。不得降低錨點標準或把 reference-only 當正式升格。",
            "due_date": due,
            "compensation": "全數維持 DESIGN_ONLY，明文排除雙升格，不寫入正式 qualification 或 runtime 效果；Owner countersign 前不得使用 promotion authority。",
            "evidence_refs": [
                "g4/G4-DISPOSITION-V3.json",
                "g4/G4-SECOND-SEAT-REVIEW.json",
                "g4/G4-SECOND-SEAT-RUBRIC.md",
            ],
            "owner_acceptance": OWNER_ACCEPTANCE,
        },
        {
            "id": "R-T2V3-03",
            "category": "ENV_LIMITATION",
            "level": "S",
            "status": "OPEN_TYPED_DECLARED_NON_BLOCKING",
            "blocks_closure_exit": False,
            "blocks_assembly_or_promotion": False,
            "carried_from_prior": ["R-T2V2-07"],
            "title": "V5.5 字典種子標稱 360、實際重算 356 列（56 increment + 300 inherited），delta=4",
            "impact": "字典層比標稱少 4 列；不得捏造缺列或以 360 列宣稱完整覆蓋。",
            "trigger": "Owner/來源方補足缺 4 列或正式更名為實際 356 列版本並重釘版；重釘版後再對供件術語對位重驗。",
            "due_date": due,
            "compensation": "dictionary/V55-RECONCILIATION.json 明列 declared 360 / actual 356 / delta 4，所有結論使用實際 356 列，不補造資料。",
            "evidence_refs": ["dictionary/V55-RECONCILIATION.json", "dictionary/DICTIONARY-LAYER.json"],
            "owner_acceptance": OWNER_ACCEPTANCE,
        },
        {
            "id": "R-T2V3-04",
            "category": "INHERITED_OPEN_HOLD",
            "level": "M",
            "status": "OPEN_TYPED_DECLARED_NON_BLOCKING",
            "blocks_closure_exit": False,
            "blocks_assembly_or_promotion": True,
            "carried_from_prior": ["R-T2V2-08", "R-T2V2-09"],
            "title": "正式 166 AMBP AC 基線維持 NOT_RUN、12 OPEN_HOLD 全開；本程僅 35 條 Track2-scoped 局部檢查 PASS",
            "impact": "正式產品 qualification/release 仍 HOLD/FAIL-CLOSED；12/12 OPEN_HOLD closed=0；Track2 局部 PASS 不等於完整產品驗收，也不等於 Owner 接受。",
            "trigger": "產品 SUNF/E12 Runtime/Registry 實作後執行完整 166 AC；各 OPEN_HOLD owner 依原 register 解鎖並提供新證據。",
            "due_date": due,
            "compensation": "保留 166 基線 NOT_RUN 與 12/12 OPEN_HOLD；另存 35 條 Track2-scoped 結果、分母凍結與追溯表，明標 TEST_ENV_ONLY。",
            "evidence_refs": [
                "acceptance/AC-166-FINAL-SUMMARY.json",
                "acceptance/AC-166-FINAL-STATUS.tsv",
                "acceptance/OPEN-HOLD-INVENTORY.json",
            ],
            "owner_acceptance": OWNER_ACCEPTANCE,
        },
        {
            "id": "R-T2V3-05",
            "category": "NOT_RUN_RESOURCE",
            "level": "M",
            "status": "OPEN_TYPED_DECLARED_NON_BLOCKING",
            "blocks_closure_exit": False,
            "blocks_assembly_or_promotion": True,
            "carried_from_prior": ["R-T2V2-03"],
            "title": "E1 HOLON 已真跑 12 組＋4 演練，但 E1_PROMOTION_ELIGIBLE=false：無 calibrated cross-family checker、native token cost UNKNOWN、shared Go=0",
            "impact": "E1 真跑完成且 local_simulation_used=false；A first-pass 9/12、B 12/12、delta synergy median 0.0、local CAR ratio 1.0、receipt completeness 1.0、hard violations 0、drills 4/4；仍不得宣稱 E1 增益、正式校準或升格資格。",
            "trigger": "軌一提供新封存答案卷並完成 cross-family checker 校準、native token metering 可用、取得共用 Go/第二席優先序資源後，重跑正式 E1 評測。",
            "due_date": due,
            "compensation": "照實記 real_run_status=REAL_RUN_COMPLETED_12_GROUPS_4_DRILLS 與 promotion_ineligible 理由；不捏造 token cost、不把 same-model bounded 當獨立 checker、不佔 shared Go。",
            "evidence_refs": [
                "holon/E1-HOLON-REAL-RESULT.json",
                "holon/E1-HOLON-REAL-DRILLS.json",
                "holon/E1-RESOURCE-LOG.json",
            ],
            "owner_acceptance": OWNER_ACCEPTANCE,
        },
        {
            "id": "R-T2V3-06",
            "category": "DEPENDENCY",
            "level": "M",
            "status": "OPEN_TYPED_DECLARED_NON_BLOCKING",
            "blocks_closure_exit": False,
            "blocks_assembly_or_promotion": True,
            "carried_from_prior": [],
            "title": "Track1 shadow 回流報告目前 0 筆；Track2 已交付 envelope、接收器、修補轉譯 SOP 與誤擋判定邊界",
            "impact": "shadow 實驗結果與真實誤擋/漏擋率未由 Track1 回報；Track2 不跑 shadow 量測、不自判誤擋，也不宣稱 shadow 成效。",
            "trigger": "Track1 依 shadow/TRACK1-HANDOFF-ENVELOPE-V3.json 進行 intake 並回傳 schema E12_TRACK1_EXPERIMENT_REPORT/1；掃描器於新 session 重跑時若發現 actual report 即更新。誤擋爭議由 Track1 或獨立審查裁決。",
            "due_date": due,
            "compensation": "backflow scan 如實記 track1_reports_received=0 / NO_TRACK2_TARGET_BACKFLOW_OBSERVED；修補轉譯 SOP 上限 3 輪；false-block 判定權留 Track1/independent；無回報時不造假量測。",
            "evidence_refs": [
                "shadow/TRACK1-HANDOFF-ENVELOPE-V3.json",
                "shadow/BACKFLOW-SCAN-FINAL.json",
                "shadow/REPAIR-TRANSLATION-SOP.json",
                "shadow/FALSE-BLOCK-ADJUDICATION-BOUNDARY.json",
            ],
            "owner_acceptance": OWNER_ACCEPTANCE,
        },
        {
            "id": "R-T2V3-07",
            "category": "ENV_LIMITATION",
            "level": "M",
            "status": "OPEN_TYPED_DECLARED_NON_BLOCKING",
            "blocks_closure_exit": False,
            "blocks_assembly_or_promotion": True,
            "carried_from_prior": ["R-T2V2-12"],
            "title": "第二席盲抽、G4 核定與外部審查皆為 pinned deepseek-v4.1-flash 的異 session direct CLI：same-model bounded，非跨家族獨立",
            "impact": "外部審查之 provenance 為 DIFFERENT_SESSION_DIRECT_CLI_SAME_MODEL，不宣稱 cross-family independent 認證；跨模型偏誤未被量測。",
            "trigger": "Owner 若要求跨家族獨立，需另指定不同模型家族審查者重審封存副本；本程不自行更換模型硬門。",
            "due_date": due,
            "compensation": "所有第二席/外部審查檔明標 same_model_bounded=true、cross_family_independent=false；模型硬門與模型用量照實記錄；不把 second seat 當 Owner acceptance。",
            "evidence_refs": [
                "checker/SEAT2-SPOT-V3-RESULT.json",
                "g4/G4-SECOND-SEAT-REVIEW.json",
                "review/EXTERNAL-REVIEW-RUBRIC.md",
                "ledger/COST-LEDGER.json",
            ],
            "owner_acceptance": OWNER_ACCEPTANCE,
        },
        {
            "id": "R-T2V3-08",
            "category": "ENV_LIMITATION",
            "level": "S",
            "status": "OPEN_TYPED_DECLARED_NON_BLOCKING",
            "blocks_closure_exit": False,
            "blocks_assembly_or_promotion": False,
            "carried_from_prior": ["R-T2V2-13"],
            "title": "v3 解碼文字已消除 v2 禁止外殼且每件至少 2 段原文片段，但仍保留候選局部非引文連接語（36 種 skeleton；最常見者 38/115 件）",
            "impact": "非引文連接語只作局部查核說明，不主張超出引文的義務或效果；惟最常見 connective skeleton 仍重複 38 件，嚴格讀者可能視為殘餘句式相似。",
            "trigger": "若 Owner 或外部審查要求逐機制自然語言合成，則升級解碼器、全量重建 GATE/mutation/diversity，並另抽新盲樣本重驗；不得在未重驗下改寫文字。",
            "due_date": due,
            "compensation": "TEMPLATE-SHELL-REPORT.json 公開 skeleton 分佈與均值片段占比 0.5071；不把連結語當機制規則或新證據；effective_n 以包含解碼表徵之保守口徑計算。",
            "evidence_refs": ["supply-v3/TEMPLATE-SHELL-REPORT.json", "supply-v3/DIVERSITY-REPORT.json"],
            "owner_acceptance": OWNER_ACCEPTANCE,
        },
    ]

    def _check_required(r: dict) -> bool:
        return all(isinstance(r.get(k), str) and r.get(k).strip() for k in ("impact", "trigger", "due_date", "compensation"))

    all_items = new_residuals
    by_cat = {}
    for r in all_items:
        by_cat[r["category"]] = by_cat.get(r["category"], 0) + 1
    closed_prior = [r["id"] for r in prior_items if r["prior_disposition"].startswith("CLOSED")]
    carried_prior = [r["id"] for r in prior_items if r["prior_disposition"].startswith("CARRIED")]
    doc = {
        "schema_version": 3,
        "kind": "E12_TRACK2_V3_RESIDUAL_LEDGER",
        "generated_at_utc": now,
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": OWNER_ACCEPTANCE,
        "required_fields": ["impact", "trigger", "due_date", "compensation"],
        "prior_ledger_ref": "../track2-full-2026-12-28/ledger/RESIDUAL-LEDGER.json",
        "prior_ledger_sha256": sha256_file(PRIOR_RESIDUAL) if PRIOR_RESIDUAL.is_file() else None,
        "summary": {
            "prior_entries_total": len(prior_items),
            "prior_entries_closed_by_this_closure": len(closed_prior),
            "prior_entries_carried_forward": len(carried_prior),
            "current_open_typed_entries": len(new_residuals),
            "total_entries_current_ledger": len(new_residuals),
            "by_category": by_cat,
            "all_current_entries_have_required_fields": all(_check_required(r) for r in all_items),
            "blocking_for_closure_exit_count": sum(1 for r in all_items if r.get("blocks_closure_exit")),
            "declared_typed_or_environmental_limits_count": len(new_residuals),
            "note": "These are declared typed/environmental/upstream limits permitted as non-blocking outcomes by the Owner instruction and prior frozen typed-limits; they are not UNVERIFIED/HOLD exit excuses. owner_acceptance remains PENDING_OWNER.",
        },
        "prior_reconciliation": prior_items,
        "residuals": new_residuals,
        "non_exit_rule": "UNVERIFIED / HOLD / residual listing is not a valid closure exit; every closure must-pass item is evaluated separately in control/MUST-PASS-RESULTS.json.",
    }
    return doc


def build_cost() -> dict:
    usage_path = LEDGER / "OPENCODE-GO-USAGE-V3.json"
    usage = load_json(usage_path) if usage_path.is_file() else {}
    us = usage.get("summary", {})
    inv = usage.get("invocations", [])
    e1_path = SESSION_DIR / "holon" / "E1-HOLON-REAL-RESULT.json"
    e1 = load_json(e1_path) if e1_path.is_file() else {}
    e1_cost = e1.get("cost_basis", {})
    ext_raw = SESSION_DIR / "review" / "EXTERNAL-SECOND-SEAT-RAW.txt"
    esc = []
    for e in inv:
        esc.append({
            "purpose": e.get("purpose"),
            "session_id": e.get("session_id"),
            "model_observed": e.get("model_observed"),
            "model_gate_pass": e.get("model_gate_pass"),
            "is_error": e.get("is_error"),
            "terminal_reason": e.get("terminal_reason"),
            "duration_ms": e.get("duration_ms"),
            "total_cost_usd": e.get("total_cost_usd") or 0,
            "input_tokens": e.get("input_tokens"),
            "output_tokens": e.get("output_tokens"),
            "cache_read_input_tokens": e.get("cache_read_input_tokens"),
            "raw_path": e.get("raw_path"),
            "raw_sha256": e.get("raw_sha256"),
            "retained_failed_attempt": e.get("retained_failed_attempt", False),
        })
    doc = {
        "schema_version": 3,
        "kind": "E12_TRACK2_V3_COST_LEDGER",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": OWNER_ACCEPTANCE,
        "policy": "No LOOP round limit; no token/time/work-unit/cost ceiling (cost ceiling frozen to none); cost recorded only. No purchase, publication, or credential access.",
        "cost_recording_only": True,
        "loop_round_limit": None,
        "internal_work_units_ceiling": None,
        "token_ceiling": None,
        "time_ceiling": None,
        "cost_ceiling_usd": None,
        "actual_cost_billed_or_purchased_by_this_closure_usd": 0,
        "local_work_units_total": None,
        "local_work_units_note": "Not metered as a budget and no ceiling applies; wall time and artifact/invocation counts are recorded instead.",
        "shared_go_units": 0.0,
        "shared_go_note": "No shared Go quota units were requested or consumed; E1 used native subagents only.",
        "second_seat_direct_cli": {
            "invocations_total_including_failed": us.get("total_calls_attempted"),
            "valid_model_gate_calls": us.get("valid_model_gate_calls"),
            "failed_calls_retained": us.get("failed_calls_retained"),
            "models_observed": us.get("models_observed"),
            "all_valid_calls_model_gate_pass": us.get("all_valid_calls_model_gate_pass"),
            "reported_cost_usd_total": us.get("reported_cost_usd_total", 0),
            "reported_cost_usd_valid_calls": us.get("reported_cost_usd_valid_calls", 0),
            "input_tokens_valid_calls": us.get("input_tokens_valid_calls"),
            "output_tokens_valid_calls": us.get("output_tokens_valid_calls"),
            "cache_read_input_tokens_valid_calls": us.get("cache_read_input_tokens_valid_calls"),
            "cost_basis_note": us.get("cost_basis_note"),
            "external_review_raw_present": ext_raw.is_file(),
            "invocations": esc,
        },
        "reported_cost_usd_total": us.get("reported_cost_usd_total", 0),
        "external_purchase_spend_usd": 0,
        "external_publication_count": 0,
        "real_money_purchase_events": 0,
        "real_credentials_read_or_persisted_by_agent": 0,
        "credentials_note": "The seat2 wrapper mapped the pre-existing environment credential into the child Claude Code process only; no credential was read, copied, printed, or stored by this agent or written into the closure session.",
        "uac_prompts": 0,
        "native_subagents": {
            "route": "native multi-subagent collaboration (actual subagents)",
            "reported_cost_usd": None,
            "token_metering": e1_cost.get("token_metering", "UNKNOWN_NOT_INSTRUMENTED_FOR_NATIVE_SUBAGENTS"),
            "e1_native_arm_invocations": e1_cost.get("native_subagent_invocations"),
            "e1_local_work_units_per_arm": e1_cost.get("local_work_units_per_arm"),
            "other_native_subagent_invocations": "recorded in session transcripts; token cost not metered",
            "note": "Native subagent token usage is not instrumented and no dollar cost is fabricated; reported_cost_usd_total covers only direct-CLI model usage.",
        },
        "source_file_refs": {
            "opencode_go_usage": {"path": "ledger/OPENCODE-GO-USAGE-V3.json", "sha256": sha256_file(usage_path) if usage_path.is_file() else None},
            "cost_ceiling_policy": {"path": "control/COST-CEILING.json", "sha256": sha256_file(SESSION_DIR / "control" / "COST-CEILING.json")},
        },
        "basis_note": "Direct-CLI costUSD as reported by Claude Code CLI/OpenCode Go usage accounting; not a new purchase; failed connection call cost 0; native subagent token cost unknown.",
    }
    return doc


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--cost-only", action="store_true")
    args = ap.parse_args()
    LEDGER.mkdir(parents=True, exist_ok=True)
    if args.cost_only:
        residual = load_json(LEDGER / "RESIDUAL-LEDGER.json")
    else:
        residual = build_residual()
        write_json(LEDGER / "RESIDUAL-LEDGER.json", residual)
    cost = build_cost()
    write_json(LEDGER / "COST-LEDGER.json", cost)
    print(json.dumps({
        "ok": residual["summary"]["all_current_entries_have_required_fields"] and residual["summary"]["blocking_for_closure_exit_count"] == 0,
        "residual_summary": residual["summary"],
        "cost_summary": {
            "reported_cost_usd_total": cost["reported_cost_usd_total"],
            "valid_calls": cost["second_seat_direct_cli"]["valid_model_gate_calls"],
            "failed_calls_retained": cost["second_seat_direct_cli"]["failed_calls_retained"],
            "external_review_raw_present": cost["second_seat_direct_cli"]["external_review_raw_present"],
            "cost_ceiling_usd": cost["cost_ceiling_usd"],
        },
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
