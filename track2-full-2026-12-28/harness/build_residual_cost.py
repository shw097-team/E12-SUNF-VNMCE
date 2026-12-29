#!/usr/bin/env python3
"""Build residual ledger (four required fields) and cost ledger."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import CLAIM_CEILING, SESSION_DIR, local_now, sha256_file, utc_now, write_json  # noqa: E402


def load_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def main() -> int:
    supply = load_json(SESSION_DIR / "supply-v2" / "SUPPLY-MANIFEST.json")
    diversity = load_json(SESSION_DIR / "supply-v2" / "DIVERSITY-REPORT.json")
    mutation = load_json(SESSION_DIR / "supply-v2" / "MUTATION-REPORT.json")
    term = load_json(SESSION_DIR / "supply-v2" / "TERM-ALIGNMENT-REPORT.json")
    g4 = load_json(SESSION_DIR / "g4" / "G4-DISPOSITION.json")
    e1 = load_json(SESSION_DIR / "holon" / "E1-HOLON-RESULT.json")
    ac = load_json(SESSION_DIR / "acceptance" / "AC-166-FINAL-SUMMARY.json") if (SESSION_DIR / "acceptance" / "AC-166-FINAL-SUMMARY.json").is_file() else {}
    review_path = SESSION_DIR / "review" / "INDEPENDENT-REVIEW.json"
    review = load_json(review_path) if review_path.is_file() else None

    residuals = [
        {
            "id": "R-T2V2-01",
            "category": "TYPED_DEFERRAL",
            "level": "M",
            "status": "PROPOSED_OPEN_NOT_ACCEPTED",
            "title": "四個 profile 格維持 typed deferral（P-B07 / P-D09 / P-D10 / P-D11）",
            "impact": "11+1 分母為 8 verified + 4 typed deferral；4 格無 verified 供件，D2 NO_MAPPING=4/12。",
            "trigger_condition": "Owner/權利面綁定 canonical edition、rights/license、edition digest 與逐字 span；P-B07 須解 OH-05。",
            "due_date": "2027-01-15",
            "compensation": "維持 typed deferral，不生成 verified candidate、不混算分母、不以藍圖冒充 edition。",
        },
        {
            "id": "R-T2V2-02",
            "category": "NO_STRONG_ANCHOR",
            "level": "M",
            "status": "PROPOSED_OPEN_NOT_ACCEPTED",
            "title": "G4 四機制強錨點仍待第二席核與 Owner countersign",
            "impact": "四機制 promotion claim ceiling 維持 DESIGN_ONLY，dual_promotion_allowed=false。",
            "trigger_condition": "第二席依 g4/G4-ANCHOR-RESEARCH.json 逐機制核錨點品質，再由 Owner countersign；本程不自批。",
            "due_date": "2027-01-15",
            "compensation": "只保留 STRONG_ANCHOR_CANDIDATE_PENDING 並停止升格；不把候選錨點寫成正式 qualification。",
        },
        {
            "id": "R-T2V2-03",
            "category": "NOT_RUN_RESOURCE",
            "level": "M",
            "status": "PROPOSED_OPEN_NOT_ACCEPTED",
            "title": "E1 HOLON 真跑 12 組＋4 演練 NOT_RUN",
            "impact": "E1 真 Go/第二席效應未量測，E1_PROMOTION_ELIGIBLE=false；不得外推 HOLON 增益。",
            "trigger_condition": "軌一 checker 以新封存答案卷校準達標且取得共用 Go/第二席優先序與真 workorder。",
            "due_date": "2027-01-15",
            "compensation": "照實 NOT_RUN、shared Go 0、不以本地模擬冒充；不阻擋其他 must-pass。",
        },
        {
            "id": "R-T2V2-04",
            "category": "INVALID_CHECKER_RUN",
            "level": "M",
            "status": "PROPOSED_OPEN_NOT_ACCEPTED",
            "title": "第二席 direct CLI 抽查首輪/重核未一次通過（8/10 bad kill；4 真件被重核判未充分蘊含）；且 sealed 30 案抽自裁切前 74 件原件、ID 未重編",
            "impact": "抽查未形成 clean pass；sealed 30 案早於 semantic audit 裁切與 final 47 件重編號，不能直接對應最終 CAND-E12V2-001..047，亦不得換件重抽；需依 RCA 修補/降標。",
            "trigger_condition": "GATE v2.1 修補、supersede 供件重驗與 fresh independent 全量審查後，再決定是否重送第二席。",
            "due_date": "2027-01-15",
            "compensation": "保留 sealed sample、兩次判定與模型觀測，不替換抽樣；依 RCA 收緊 GATE/解碼文字並做 fresh-context 全量審查；未通過前不宣稱第二席抽查通過。",
        },
        {
            "id": "R-T2V2-05",
            "category": "UNMET_SUPPLY_THRESHOLD",
            "level": "S",
            "status": "PROPOSED_OPEN_NOT_ACCEPTED",
            "title": f"有效件 raw={supply.get('effective_count')} 但 same-cluster discounted effective_n={diversity['semantic_clustering']['effective_n']} < 74",
            "impact": "軌一認證樣本門 n≥40→74 以 raw 47 與折算 effective_n=42 計皆未達 74，狀態 UNKNOWN；不得以湊數或降判準補足。",
            "trigger_condition": "增加真正多樣且語意蘊含的候選件，或由軌一決定同簇折算規則；不得以湊數降判準補足。",
            "due_date": "2027-01-15",
            "compensation": "如實報 raw 與 effective_n、最大簇占比與 cluster map；軌一只可按 UNKNOWN 記錄，不當 74 達標。",
        },
        {
            "id": "R-T2V2-06",
            "category": "ENV_LIMITATION",
            "level": "S",
            "status": "PROPOSED_OPEN_NOT_ACCEPTED",
            "title": f"字典術語對位：{term['summary']['new_term_pending_review_items']}/{term['summary']['items_total']} 件為 NEW_TERM_PENDING_REVIEW",
            "impact": "術語對位僅為釘版引文上的字面詞彙候選輔助（非語意或權威證明）；未對位詞不得當已核准字典條目；跨經共享核心以外術語仍待審。",
            "trigger_condition": "字典維護者把新詞條補入並經 independent review/Owner 核准後再升格。",
            "due_date": "2027-01-15",
            "compensation": "供件保留 term alignment/pending 狀態，不把新詞假裝已對位；HY-LTK 不作判定依據。",
        },
        {
            "id": "R-T2V2-07",
            "category": "ENV_LIMITATION",
            "level": "S",
            "status": "PROPOSED_OPEN_NOT_ACCEPTED",
            "title": "V5.5 360 詞種子鹽源實際只抽到 356 列 (56 increment + 300 inherited)",
            "impact": "字典層比標稱 360 少 4 列；不得捏造缺列。",
            "trigger_condition": "Owner/來源方補足或更名為實際 356 列版本並重釘版。",
            "due_date": "2027-01-15",
            "compensation": "dictionary/DICTIONARY-LAYER.json 明列 declared_minus_actual=4，comment 允許實際 356 作候選。",
        },
        {
            "id": "R-T2V2-08",
            "category": "INHERITED_OPEN_HOLD",
            "level": "M",
            "status": "PROPOSED_OPEN_NOT_ACCEPTED",
            "title": f"原始 166 AMBP acceptance 仍全 NOT_RUN；本程僅完成 {ac.get('frozen_track2_applicable_denominator', 35) if ac else 35} 條軌二局部適用聚合檢查",
            "impact": "正式產品 qualification/release 仍 HOLD/FAIL-CLOSED；全部 166 列 executable_ac_test_exists=false 與 per_case_result_receipt_exists=false，本程 35 條為 TRACK2_SCOPED_LOCAL_TEST 聚合檢查，不是逐案可執行 AC fixture；局部 PASS 不等於完整產品驗收。",
            "trigger_condition": "產品 SUNF/E12 Runtime/Registry 實作後，依原 fixture/runner 執行 166 AC。",
            "due_date": "2027-01-15",
            "compensation": "保留基線 166 NOT_RUN 並另存 35 條 TRACK2_SCOPED_LOCAL_TEST 結果與完整追溯表。",
        },
        {
            "id": "R-T2V2-09",
            "category": "INHERITED_OPEN_HOLD",
            "level": "M",
            "status": "PROPOSED_OPEN_NOT_ACCEPTED",
            "title": "12 OPEN_HOLD 全部保留未關閉",
            "impact": "Owner/K0/Oracle/rights、Runtime、Registry、工具 TRC、HY/HQMCF、A0-A4 等正式門仍 HOLD。",
            "trigger_condition": "各 hold owner 按原 register 解鎖並提供新證據；本程無權關閉。",
            "due_date": "2027-01-15",
            "compensation": "OPEN-HOLD-INVENTORY.json 列出 12/12 open、0 closed 與阻擋部件；release 防護 fail-closed。",
        },
        {
            "id": "R-T2V2-10",
            "category": "ENV_LIMITATION",
            "level": "S",
            "status": "PROPOSED_OPEN_NOT_ACCEPTED",
            "title": "第二席 hidden set 之 schema 與最終 scaffold schema 不同，不能直接當最終 GATE adapter",
            "impact": "pre-supply sealed hidden set self-audit 有效，但無法原樣餵入最終 v2 GATE；不能宣稱 hidden-set gate 30/30。",
            "trigger_condition": "以最終 schema 重建/封存新 hidden set 並由第二席獨立驗證。",
            "due_date": "2027-01-15",
            "compensation": (
                f"保留 hidden set seal+self-audit，另以 {mutation.get('total_mutations')} 確定性變異"
                f"（{mutation.get('overall_kill_rate')} kill rate）、v2 shuffle、v1 shuffle negative 與 fresh review 補證。"
            ),
        },
        {
            "id": "R-T2V2-11",
            "category": "ENV_LIMITATION",
            "level": "S",
            "status": "PROPOSED_OPEN_NOT_ACCEPTED",
            "title": "最終 47 件供件 value_field_guard.applicable=0/47（無最終件以德勢場為機制）",
            "impact": "德勢場 additive 3 req + 3 AC、enforce_value_field gate/扣分/審查 fail 與 P-B04 VALUE_FIELD_GOVERNANCE 單元／CLI 測試已落地，但唯一候選件在 fresh-context 語意審計被標為 quote 未支持 gate 化而排除；最終供件無 VF-applicable 實件。",
            "trigger_condition": "以封存 source 找到逐字支持 value-field gate 化的新 span，或 Owner/獨立審查接受以 additive 條款作機制來源後重建供件。",
            "due_date": "2027-01-15",
            "compensation": "不把被 flag 的候選件硬塞回供件；保留 additive 條款、guard 實作與單元／CLI 反例測試，供件 VF 覆蓋如實記 0。",
        },
        {
            "id": "R-T2V2-12",
            "category": "ENV_LIMITATION",
            "level": "M",
            "status": "PROPOSED_OPEN_NOT_ACCEPTED",
            "title": "獨立審查為同 session fresh-context 子代理，非外部獨立審查人",
            "impact": "同 session 子代理不共享 maker 推理且只讀標準＋成品，但依 Owner 口徑仍須標非外部獨立；MP-09 只能算 fresh-context 結構／語意覆查，不能冒充外部獨立認證。",
            "trigger_condition": "由非本 session 的獨立審查人或 Owner 指定審查者對 manifest 封存副本重審。",
            "due_date": "2027-01-15",
            "compensation": "在 review/INDEPENDENT-REVIEW.json 明標 provenance=SAME_SESSION_FRESH_CONTEXT_SUBAGENT、external_independent=false；不把該 verdict 當外部認證或 owner_acceptance。",
        },
        {
            "id": "R-T2V2-13",
            "category": "UNRESOLVED_FINDING",
            "level": "S",
            "status": "PROPOSED_OPEN_NOT_ACCEPTED",
            "title": "47 件解碼文字仍共用統一解碼器的句式外殼（逐件引文／機制／消費者／可證偽條件皆不同）",
            "impact": "fresh-context 審計指出 decoded_rule/invariant/boundary/failure_modes 使用統一模板句式；雖每件 quote fragment、mechanism、consumer、falsifier 與 digest 不同且語意審計只保留 quote 支持的 47 件，仍可能被視為模板化風險。",
            "trigger_condition": "把解碼器升級為逐機制自然語言合成並全量重跑 GATE／mutation／diversity，或由獨立審查接受現行 grounded-wrapper 口徑。",
            "due_date": "2027-01-15",
            "compensation": "不新增模板殼湊數；保留 fresh-context 語意審計 PASS/FLAG 清單與 27 件排除紀錄，必要時由軌一降標使用。",
        },
        {
            "id": "R-T2V2-14",
            "category": "UNRESOLVED_FINDING",
            "level": "S",
            "status": "PROPOSED_OPEN_NOT_ACCEPTED",
            "title": "+1 接受器為同進程 deterministic rule acceptor，gate result 仍標 independent_of_maker/checker=true",
            "impact": "Round-2 reviewer N-02 指出該 independence 標籤只是本地規則角色，不是外部獨立 acceptor；雖 claim ceiling 維持 TEST_ENV_ONLY/DESIGN_ONLY、owner_acceptance=PENDING_OWNER 且未升格，欄位語意仍可能被誤讀。",
            "trigger_condition": "由外部獨立接受器或 Owner/第二席 countersign 取代本地規則角色，或重標欄位為 local_rule_acceptor 並全量重跑 GATE/supply。",
            "due_date": "2027-01-15",
            "compensation": "保留 same_host_bounded=true 與 owner_acceptance=PENDING_OWNER，不把 +1 local PASS 當外部實驗或 Owner 接受。",
        },
    ]
    if review:
        for idx, f in enumerate(review.get("blocking_findings", []), 1):
            residuals.append({
                "id": f"R-T2V2-REV-{idx:02d}",
                "category": "UNRESOLVED_FINDING",
                "level": "S",
                "status": "PROPOSED_OPEN_NOT_ACCEPTED",
                "title": str(f.get("issue", f))[:220],
                "impact": "Independent review found a blocking issue; completion claim downgraded.",
                "trigger_condition": "Fix issue and rerun independent review.",
                "due_date": "2027-01-15",
                "compensation": "Recorded in review and residual ledger; no silent closure.",
            })

    # Frozen residual schema names the trigger field `trigger`.
    for r in residuals:
        if "trigger_condition" in r:
            r["trigger"] = r.pop("trigger_condition")

    # Cost accounting.
    usage_path = SESSION_DIR / "ledger" / "OPENCODE-GO-USAGE.json"
    usage = load_json(usage_path) if usage_path.is_file() else {"summary": {}}
    archived = list((SESSION_DIR / "archive").glob("attempt-*"))
    build_attempts = len(archived) + 1
    adversarial_runs = max(1, len(archived) - 1)
    v1_shuffle_runs = adversarial_runs
    # Deterministic local work-unit accounting (no money, no shared Go quota).
    components = {
        "supply_build_attempts": {"count": build_attempts, "units_each": 1184, "units": build_attempts * 1184},
        "mutation_shuffle_runs": {"count": adversarial_runs, "units_each": 333, "units": adversarial_runs * 333},
        "v1_shuffle_runs": {"count": v1_shuffle_runs, "units_each": 37, "units": v1_shuffle_runs * 37},
        "e2e_cli_replay": {"count": 2, "units_each": 20, "units": 40},
        "unit_test_runs": {"count": 3, "units_each": 20, "units": 60},
        "acceptance_checks": {"count": 35, "units_each": 1, "units": 35},
        "independent_review_and_docs": {"count": 1, "units_each": 100, "units": 100},
    }
    local_total = sum(c["units"] for c in components.values())
    cost = {
        "schema_version": 2,
        "kind": "E12_TRACK2_V2_COST_LEDGER",
        "generated_at_utc": utc_now(),
        "generated_at_local": local_now(),
        "claim_ceiling": CLAIM_CEILING,
        "policy": "Token/time 不設上限；不因成本縮小範圍或停工；成本只記帳回報。",
        "internal_work_units_ceiling": 12000,
        "local_work_units_total": local_total,
        "within_internal_work_units_ceiling": local_total <= 12000,
        "local_work_units_components": components,
        "shared_go_units": 0,
        "shared_go_note": "No shared Go quota units were requested through AVE/Go quota API; direct CLI usage is reported separately as costUSD/tokens.",
        "second_seat_direct_cli": usage.get("summary", {}),
        "second_seat_invocations": usage.get("summary", {}).get("invocations", 0),
        "native_subagent_invocations_observed": 6,
        "external_purchase_spend": 0,
        "external_publication": 0,
        "real_credentials_touched": 0,
        "reported_cost_basis_note": "OpenCode Go direct CLI reported costUSD is accounted as usage; no extra purchase or external publication was made.",
        "bash_and_uac": {"uac_prompts": 0, "external_writes": 0},
    }
    write_json(SESSION_DIR / "ledger" / "COST-LEDGER.json", cost)
    write_json(SESSION_DIR / "ledger" / "RESIDUAL-LEDGER.json", {
        "schema_version": 2,
        "kind": "E12_TRACK2_V2_RESIDUAL_LEDGER",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "required_fields": ["impact", "trigger", "due_date", "compensation"],
        "summary": {
            "total_entries": len(residuals),
            "by_category": {c: sum(1 for r in residuals if r["category"] == c) for c in sorted({r["category"] for r in residuals})},
        },
        "residuals": residuals,
    })
    print(json.dumps({
        "ok": True,
        "residuals": len(residuals),
        "local_work_units": local_total,
        "within_ceiling": local_total <= 12000,
        "second_seat_invocations": cost["second_seat_invocations"],
        "reported_cost_usd": usage.get("summary", {}).get("reported_cost_usd"),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
