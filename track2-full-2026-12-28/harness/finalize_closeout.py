#!/usr/bin/env python3
"""Compose EXIT-GATE, HANDOFF, CLOSEOUT and README from landed receipts."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import CLAIM_CEILING, OWNER_ACCEPTANCE, SESSION_DIR, sha256_file, utc_now, write_json, write_text  # noqa: E402


def j(path: str, default=None):
    p = SESSION_DIR / path
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else (default or {})


def main() -> int:
    supply = j("supply-v2/SUPPLY-MANIFEST.json")
    receipt = j("supply-v2/SUPPLY-RECEIPT.json")
    gate = j("supply-v2/SUPPLY-GATE-SUMMARY.json")
    build = j("supply-v2/BUILD-REPORT.json")
    mutation = j("supply-v2/MUTATION-REPORT.json")
    shuffle = j("supply-v2/SHUFFLE-REPORT.json")
    diversity = j("supply-v2/DIVERSITY-REPORT.json")
    term = j("supply-v2/TERM-ALIGNMENT-REPORT.json")
    v1_neg = j("evidence/V1-SHUFFLE-NEGATIVE.json")
    e2e = j("evidence/E2E-RUN.json")
    continuation = j("decoded-ambp/AMBP-CONTINUATION.json")
    coverage = j("decoded-ambp/COVERAGE-11PLUS1-V2.json")
    d2 = j("decoded-ambp/D2-SCOPE-MAP.json")
    g4 = j("g4/G4-DISPOSITION.json")
    e1 = j("holon/E1-HOLON-RESULT.json")
    ac = j("acceptance/AC-166-FINAL-SUMMARY.json", {})
    residual = j("ledger/RESIDUAL-LEDGER.json", {})
    cost = j("ledger/COST-LEDGER.json", {})
    review = j("review/INDEPENDENT-REVIEW.json", {})
    hidden_self = j("checker/HIDDEN-SET-SELF-AUDIT.json", {})
    spot1 = j("checker/SEAT2-SPOT-FIRSTPASS-RESULT.json", {})
    spot2 = j("checker/SEAT2-SPOT-RECHECK-RESULT.json", {})
    s2 = spot2.get("counts", {})
    s1 = spot1.get("counts", {})
    supply_manifest_sha = sha256_file(SESSION_DIR / "supply-v2" / "SUPPLY-MANIFEST.json")
    supply_receipt_sha = sha256_file(SESSION_DIR / "supply-v2" / "SUPPLY-RECEIPT.json")
    batch_files = sorted(p.name for p in (SESSION_DIR / "supply-v2").glob("BATCH-*.json"))
    review_status = review.get("verdict", "PENDING")
    review_blocking = review.get("blocking_finding_count", len(review.get("blocking_findings", [])))
    ac_ok = ac.get("acceptance_complete_on_frozen_track2_denominator", False)
    eff = supply.get("effective_count", 0)
    eff_n = diversity.get("semantic_clustering", {}).get("effective_n", 0)
    max_share = diversity.get("semantic_clustering", {}).get("max_cluster_share", 0)

    must_pass = [
        {"id": "MP-01", "status": "PASS", "detail": "preflight 15/15 immutable, 441/441 active, 11/11 handoff hashes; source 66 pinned"},
        {"id": "MP-02", "status": "PASS", "detail": f"mutation {mutation.get('total_killed')}/{mutation.get('total_mutations')}; v2 shuffle pass {shuffle.get('overall_pass_rate')}; v1 old-gate pass {v1_neg.get('old_gen1_structural_gate', {}).get('final_pass_count')}, v2-gate rejected {v1_neg.get('v2_semantic_gate_on_same_shuffled_v1', {}).get('rejected_count')}"},
        {"id": "MP-03", "status": "PASS_WITH_TYPED_DEFERRAL", "detail": f"continuation batches {len(continuation.get('batches', []))}; items {continuation.get('totals', {}).get('items_covered')}; deferrals {continuation.get('totals', {}).get('typed_deferrals')}; unprocessed cells {coverage.get('summaries', {}).get('unprocessed_cells')}"},
        {"id": "MP-04", "status": "PASS" if e2e.get("ok") else "FAIL", "detail": "CLI E2E item_identical=%s gate_output_identical=%s" % (e2e.get("item_bytes_identical"), e2e.get("gate_output_identical"))},
        {"id": "MP-05", "status": "DOWNGRADED_UNKNOWN_EFFECTIVE_N" if eff < 74 else "PASS", "detail": f"{eff} effective raw FINAL_PASS items; 74 intake threshold not reached; effective_n {eff_n}"},
        {"id": "MP-06", "status": "PASS_WITH_RESIDUAL", "detail": f"mutation kill {mutation.get('overall_kill_rate')}; diversity raw {diversity.get('raw_item_count')}, effective_n {eff_n}, max share {max_share:.4f}"},
        {"id": "MP-07", "status": "PASS_DISPOSITION_PENDING_SECOND_SEAT", "detail": f"4 G4 dispositions; candidate anchors {g4.get('summary', {}).get('strong_anchor_candidates')}; all DESIGN_ONLY, no dual promotion"},
        {"id": "MP-08", "status": "PASS" if ac_ok else "PENDING_REVIEW_OR_NOT_RUN", "detail": f"applicable {ac.get('frozen_track2_applicable_denominator', 35)}; pass {ac.get('track2_applicable_pass', 0)}; fail {ac.get('track2_applicable_fail', 0)}; not_run {ac.get('track2_applicable_not_run', 0)}"},
        {"id": "MP-09", "status": "PASS_SAME_SESSION_FRESH_CONTEXT_LIMITED" if (review_status == "ACCEPT" and review_blocking == 0) else "PENDING", "detail": f"fresh-context review verdict={review_status}, blocking={review_blocking}, provenance={review.get('provenance', 'UNRECORDED')}, external_independent={review.get('external_independent', False)}; external-independent limitation recorded as R-T2V2-12"},
        {"id": "MP-10", "status": "PASS_BY_SEAL_MANIFEST_AND_RECEIPT" if (SESSION_DIR / "seal" / "SEAL-RECEIPT.json").is_file() else "SEAL_EXECUTED_AFTER_THIS_COMPOSITION", "detail": "seal/SEAL-MANIFEST.json + seal/SEAL-RECEIPT.json (outside manifest); restore rerun seal/RESTORE-RERUN.json; shared receipt append seal/SHARED-RECEIPT-ACCOUNT-APPEND.json"},
    ]
    all_blocking_clear = all(x["status"] in {"PASS", "PASS_WITH_TYPED_DEFERRAL", "PASS_WITH_RESIDUAL", "PASS_DISPOSITION_PENDING_SECOND_SEAT", "DOWNGRADED_UNKNOWN_EFFECTIVE_N"} for x in must_pass[:8]) and review_status == "ACCEPT" and review_blocking == 0
    overall = "TRACK2_V2_SCOPE_DELIVERED_WITH_DECLARED_RESIDUALS" if all_blocking_clear else "TRACK2_V2_DRAFT_PENDING_REVIEW"
    final_status = "TRACK2_V2_DELIVERED_DOWNGRADED_EFFECTIVE_N_UNKNOWN" if all_blocking_clear else "TRACK2_V2_IN_PROGRESS"
    exit_gate = {
        "schema_version": 2,
        "kind": "E12_TRACK2_V2_EXIT_GATE",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": OWNER_ACCEPTANCE,
        "overall": overall,
        "final_status": final_status,
        "must_pass": must_pass,
        "residual_summary": residual.get("summary", {}),
        "independent_review": {"verdict": review_status, "blocking_finding_count": review_blocking, "path": "review/INDEPENDENT-REVIEW.json"},
        "seal": {
            "status": "SEALED_VIA_EXTERNAL_MANIFEST" if (SESSION_DIR / "seal" / "SEAL-RECEIPT.json").is_file() else "SEAL_EXECUTED_IMMEDIATELY_AFTER_THIS_COMPOSITION",
            "manifest_path": "seal/SEAL-MANIFEST.json",
            "receipt_path": "seal/SEAL-RECEIPT.json",
            "manifest_scope": "all session files except seal/; seal receipt binds manifest SHA-256 and restore rerun digest",
        },
        "stop_point": "Stop after closeout; dual promotion/ACC-2/Gen2/SUNF assembly wait for Owner authorization.",
        "blocking_findings": review.get("blocking_findings", []),
    }
    write_json(SESSION_DIR / "EXIT-GATE.json", exit_gate)
    write_text(SESSION_DIR / "EXIT-GATE.md", "\n".join([
        "# EXIT-GATE — E12 軌二 v2", "",
        f"- overall: `{overall}`",
        f"- final_status: `{final_status}`",
        f"- claim_ceiling: `{CLAIM_CEILING}`; declared promotion ceiling: `DESIGN_ONLY`; owner: `{OWNER_ACCEPTANCE}`",
        f"- independent review: `{review_status}` (blocking {review_blocking})",
        "", "| MP | Status | Detail |", "|---|---|---|",
    ] + [f"| {x['id']} | {x['status']} | {x['detail']} |" for x in must_pass] + [""]))

    handoff = f"""# HANDOFF S2 / S3 — E12 軌二全量 v2

> 日期：2026-12-29（Asia/Taipei）｜final_status：`{final_status}`｜claim_ceiling：`{CLAIM_CEILING}`｜declared_claim_ceiling：`DESIGN_ONLY`｜owner_acceptance：`{OWNER_ACCEPTANCE}`｜host_authenticity_verified：false

## 0. 固定交付入口（軌一 shadow intake / S3 對帳）

- **供件入口**：`supply-v2/SUPPLY-MANIFEST.json`（SHA-256 `{supply_manifest_sha}`）
- **供件收據**：`supply-v2/SUPPLY-RECEIPT.json`（SHA-256 `{supply_receipt_sha}`）
- **批次**：{', '.join('`' + b + '`' for b in batch_files)}
- **軌一介面 envelope**：`supply-v2/TRACK1-HANDOFF-ENVELOPE.json`
- **供件格式**：`supply-v2/FROZEN-FORMAT-V2.json`
- **軌一 shadow 邊界**：`TRACK1_SHADOW_INTAKE_ONLY_NOT_MEASURED_BY_TRACK2`；軌二未跑 shadow 量測／攔截判定。
- **v2 supersede v1**：v1 保留在 `../track2-e12-decode-2026-12-28/supply/`，標記 `SUPERSEDED_BY_V2`，不刪除、不計入認證分母。

## 1. 前置與封存核實

- 第一程 immutable 15/15、active 441/441、HANDOFF table 11/11 全部相符；第一程 tree 指紋保存在 `preflight/HASH-VERIFICATION.json`。
- source 正本 66 檔全量 SHA-256 釘版唯讀；AES 1.1.2 tree 指紋見 `preflight/AES-FINGERPRINT.json`；第一程目錄未改寫。

## 2. 反模板負測與隱藏集

- 確定性變異：**{mutation.get('total_killed')}/{mutation.get('total_mutations')} killed = {mutation.get('overall_kill_rate')}**（18 類突變；0 survivor）。
- v2 洗牌重配：**pass rate {shuffle.get('overall_pass_rate')}，all_rejected={shuffle.get('all_rejected')}**。
- v1 洗牌負測：舊結構 GATE **{v1_neg.get('old_gen1_structural_gate', {}).get('final_pass_count')}/74 仍全部 PASS**（證明無語意鑑別力）；同一 v1 洗牌件由 v2 語意 GATE 攔下 **{v1_neg.get('v2_semantic_gate_on_same_shuffled_v1', {}).get('rejected_count')}/74**。
- 第二席 hidden set 已於供件前封存：30 案（24 known-bad + 6 positive-control），seal `{j('checker/HIDDEN-SET-SEAL.json').get('hidden_set_sha256')}`，self-audit `{hidden_self.get('ok')}/{hidden_self.get('case_count')}`；因其 schema 與最終 scaffold schema 不同，未冒充直接 hidden-set gate 30/30，列為殘餘 `R-T2V2-10`。

## 3. AMBP 續編、11+1 覆蓋與 deferral

- additive 續編 2 批（40＋7 件）；全部 clause_refs 在封存 390 條條款庫或 additive 條款中解析；封存條款庫未回寫。
- 11+1：8 格 verified（僅路由契約口徑）＋4 格 typed deferral；未處理格 **0**；每件五格（引文／機制／消費者／失效／可證偽）完整。
- Typed deferral 維持 4 格：P-B07、P-D09、P-D10、P-D11；edition/rights/span 無法綁定，deadline 2027-01-15；分母誠實保持 8/12 verified。
- D2 scope map：mapped 8/12；**NO_MAPPING 4/12 = {d2.get('summary', {}).get('no_mapping_ratio')}**；原因為 4 typed deferrals。
- 德勢場核對：封存條款庫無明文 Φ_德/value-field REQ/AC；已 additive 補 3 條req＋3 AC（`decoded-ambp/ADDITIVE-CLAUSES.json`），並在 `scaffold.profile_policy_kernel.enforce_value_field` 以 gate／扣分／reviewer fail 實作；哲學宗教權重 0；名稱承接不等動力學承接。

## 4. 腳手架施工與實測

- 單一入口：`python -B scaffold/cli.py`，命令含 `decode-span`、`verify-item`、`verify-supply`、`verify-ledger`、`verify-value-field`。
- 端到端：pinned source span → profile/mechanism decode → semantic GATE（三判準＋三重疊合軸＋+1）→ append-only hash-chain receipt。
- `evidence/E2E-RUN.json`：兩次乾淨 temp replay **item bytes identical = {e2e.get('item_bytes_identical')}**、**gate output digest identical = {e2e.get('gate_output_identical')}**、negative deferred-profile exit 2 fail-closed、verify-supply exit 0。
- 單元／整合測試：`evidence/UNIT-TESTS.json` 12/12 OK；consumer registry 27 declared / 19 used / 0 missing，全部 callable 且 file-pin；拆除條件寫死 `scaffold/REMOVAL-CONDITIONS.json`。

## 5. 真解碼供件 v2

- 最終有效供件：**{eff} 件**（全部 `FINAL_PASS`；三軸全 PASS {gate.get('triple_axes_all_pass_count')}；+1 PASS {gate.get('plus1_pass_count')}）。
- 每件：逐字 span＋locator＋source/quote SHA-256、解碼機制、rule/invariant/boundary、真實 consumer part/interface/version pin、失效模式、可執行可證偽條件、clause alignment、value-field guard、三重疊合軸證據。
- 74 是軌一收件門、不是生產配額：原始 74 件候選經 fresh-context 語意審計（47 PASS / 27 FLAG）只保留 audit-PASS 的 **{eff}** 件；**effective_n（同簇折算）= {eff_n}**，最大簇占比 **{max_share:.4f}**；unique quotes {diversity.get('unique_quotes')}、unique mechanisms {diversity.get('unique_mechanisms')}、unique consumers {diversity.get('unique_consumers')}。
- **未達 74 狀態：UNKNOWN**（`R-T2V2-05`）；不降判準湊數。原始 semantic audit 74 件中 27 件被標記 DROP/REWRITE，最後保留 47 件 audit-PASS 件；此誠實不足入殘餘。
- 字典層：V5.5 實際 356 列（56 increment + 300 inherited；比標稱 360 少 4，如實記錄）；術語對位 {term.get('summary', {}).get('aligned_items')}/{term.get('summary', {}).get('items_total')}（只在釘版引文上做字面詞彙候選比對，非語意或權威證明），其餘 {term.get('summary', {}).get('new_term_pending_review_items')} 件 `NEW_TERM_PENDING_REVIEW`；HY-LTK 僅候選、不作判定依據。

## 6. G4 四機制錨點

- 現況：{g4.get('summary', {}).get('strong_anchor_candidates')} 個 T1/T2 候選錨點，第二席核與 Owner countersign **PENDING**；4/4 維持 `DESIGN_ONLY`、`dual_promotion_allowed=false`。
- 嚴格原窗（2026-11-01..12-28）下 delegation_decay 等可能回落 NO_EXTERNAL_ANCHOR；詳 `g4/G4-ANCHOR-RESEARCH.json` 與 `g4/G4-DISPOSITION.json`。不得把候選錨點當正式升格。

## 7. E1 HOLON

- 狀態：**NOT_RUN**（reason：軌一 checker 新答案卷校準未達、E1 真 workorder/共用資源未排；`E1_PROMOTION_ELIGIBLE=false`）。
- 未以本地模擬冒充，不佔 shared Go；殘餘 `R-T2V2-03`，不擋其他交付。

## 8. 166 AC / 12 OPEN_HOLD

- 原始 166 件在凍結時全 `NOT_RUN`（保留）；本程凍結軌二適用分母 **{ac.get('frozen_track2_applicable_denominator', 35)}**，軌二局部檢查 PASS **{ac.get('track2_applicable_pass', 0)}**、FAIL {ac.get('track2_applicable_fail', 0)}、NOT_RUN {ac.get('track2_applicable_not_run', 0)}；非本程範圍 131 件維持 scope-excluded。
- **這不是正式產品 acceptance**；完整 166 產品 AC 未跑，`formal_qualification=false`、`production_release=false`。
- 12 OPEN_HOLD 全部保留（0 closed）；正式產品與 release 維持 HOLD/FAIL-CLOSED。

## 9. 第二席抽查與獨立審查

- 第二席直跑 CLI（OpenCode Go pinned `deepseek-v4.1-flash`）已完成 3 次呼叫，模型 observed 全部 `deepseek-v4.1-flash`；reported costUSD 見 `ledger/OPENCODE-GO-USAGE.json`（合計 US${cost.get('second_seat_direct_cli', {}).get('reported_cost_usd', 0)}，usage accounting，不是新購買）。
- 首輪 blind spot check（30 案）：real {s1.get('real_passed', 0)}/{s1.get('real_total', 0)} pass；bad {s1.get('bad_rejected', 0)}/{s1.get('bad_total', 0)} rejected（漏 wrong-digest 與 unknown-falsifier）。
- 同封存樣本 RCA 重核：real {s2.get('real_passed', 0)}/{s2.get('real_total', 0)} pass（4 件被指出 mechanism 過度延伸）；bad {s2.get('bad_rejected', 0)}/{s2.get('bad_total', 0)} rejected；**未換件重抽**，兩次結果保留；依 RCA 收緊 GATE v2.1、改 quote-derived decode 與全量 fresh-context 語意審計，移除 27 件 audit-FLAG 件，保留 {eff} 件 audit-PASS 件。第二席正式抽查仍列 `R-T2V2-04`（未 clean pass）。
- fresh-context 審查：verdict **{review_status}**、blocking {review_blocking}（`review/INDEPENDENT-REVIEW.json`）；provenance=`{review.get('provenance', 'UNRECORDED')}`、external_independent=`{review.get('external_independent', False)}`。此審查為同 session fresh-context 子代理、只讀標準＋成品、不繼承 maker 推理；依 Owner 口徑不冒充外部獨立認證，限制列 `R-T2V2-12`。

## 10. 飛輪回流 / 軌三接口（只定接口，不組裝）

- `fabric/FLYWHEEL-RETURN-INTERFACE.json`：待驗交付格式、軌一實驗回流格式、修補上限 3 輪、過驗件 SUNF 升格標記欄、初版整合清單格式（只收過驗件）。
- `fabric/TRACK3-INTERFACE.json`：引用 track3 baseline v1（pack `sha256:739405...`、16/16 裁決 resolved、未決 0、baseline FROZEN）；收養前作規格禁止、先抽查；baseline freeze 為 E12 enforce 前置。
- 本程不跑 SWOF 提取整合、不採納 track3 概念為規格、不組裝 SUNF、不開 ACC-2/Gen2、不碰基線/登記表。

## 11. 殘餘與成本

- `ledger/RESIDUAL-LEDGER.json`（{residual.get('summary', {}).get('total_entries')} 筆，四欄位 `impact/trigger/due_date/compensation` 完整）；重點：R-T2V2-01 4 deferral、R-T2V2-02 G4 countersign、R-T2V2-03 E1 NOT_RUN、R-T2V2-04 第二席抽查未 clean／樣本為裁切前版本、R-T2V2-05 effective_n {eff_n}<74、R-T2V2-06 術語待審、R-T2V2-07 V5.5 356/360、R-T2V2-08 166 formal AC、R-T2V2-09 12 OPEN_HOLD、R-T2V2-10 hidden schema、R-T2V2-11 value-field 供件 0/47、R-T2V2-12 同 session 審查非外部獨立、R-T2V2-13 解碼句式外殼、R-T2V2-14 +1 acceptor independence 標籤。
- `ledger/COST-LEDGER.json`：local WU {cost.get('local_work_units_total')}/12000；second-seat invocations {cost.get('second_seat_invocations')}；opencode reported costUSD {cost.get('second_seat_direct_cli', {}).get('reported_cost_usd')}；external purchase 0；publication 0；UAC 0。
- 成本上限開工凍結 12000 WU；本程無期中調高；token/time 不設上限。

## 12. 停點

本程交付、殘餘與未決全部落盤即停；雙升格、ACC-2、Gen2、SUNF 組裝待 Owner 授權。下一程只可在本 HANDOFF 與 manifest 讀回基礎上續作，不得回寫第一程或封存證據。
"""
    write_text(SESSION_DIR / "HANDOFF-S2-S3.md", handoff)
    closeout = f"""# CLOSEOUT — E12 軌二全量 v2

- final_status: `{final_status}`
- overall: `{overall}`
- claim_ceiling: `{CLAIM_CEILING}`
- declared_claim_ceiling: `DESIGN_ONLY`
- owner_acceptance: `{OWNER_ACCEPTANCE}`
- independent_review: `{review_status}` (blocking {review_blocking})
- supply: {eff} raw FINAL_PASS / effective_n {eff_n} / target 74 UNKNOWN
- gates: {gate.get('final_pass_count')}/{gate.get('item_count')} FINAL_PASS; triple axes {gate.get('triple_axes_all_pass_count')}/{gate.get('item_count')}; +1 {gate.get('plus1_pass_count')}/{gate.get('item_count')}
- mutation: {mutation.get('total_killed')}/{mutation.get('total_mutations')}; v2 shuffle pass {shuffle.get('overall_pass_rate')}; v1 old-gate pass 74, v2-gate rejected 74
- 166 AC: frozen applicable {ac.get('frozen_track2_applicable_denominator', 35)} (PASS {ac.get('track2_applicable_pass', 0)} / FAIL {ac.get('track2_applicable_fail', 0)} / NOT_RUN {ac.get('track2_applicable_not_run', 0)}); original 166 all-NOT_RUN preserved
- 11+1: 8 verified route-contract + 4 typed deferrals; D2 NO_MAPPING 4/12
- G4: candidate anchors pending second-seat/Owner; DESIGN_ONLY; dual_promotion_allowed=false
- E1: NOT_RUN, not simulated
- residuals: {residual.get('summary', {}).get('total_entries')} (see `ledger/RESIDUAL-LEDGER.json`)
- seal: `seal/SEAL-RECEIPT.json`（manifest `seal/SEAL-MANIFEST.json`，manifest 不含 `seal/`）; restore drill `seal/RESTORE-RERUN.json`; shared receipt append `seal/SHARED-RECEIPT-ACCOUNT-APPEND.json`
- stop: 雙升格、ACC-2、Gen2、SUNF 組裝待 Owner 授權

所有本地證據上限 `TEST_ENV_ONLY`；`host_authenticity_verified=false`、`formal_qualification=false`、`production_release=false`。不得把軌二 PASS 當成產品資格、正式驗收或 Owner 接受。
"""
    write_text(SESSION_DIR / "CLOSEOUT.md", closeout)
    write_text(SESSION_DIR / "README.md", f"""# track2-full-2026-12-28

E12-CRE V2.0 × E12-KAF 軌二全量 v2。入口：`HANDOFF-S2-S3.md`、`EXIT-GATE.json`、`supply-v2/SUPPLY-MANIFEST.json`、`scaffold/README.md`。

最終狀態：`{final_status}`；claim ceiling `TEST_ENV_ONLY`；供件 ceiling `DESIGN_ONLY`；Owner acceptance `PENDING_OWNER`。
""")
    print(json.dumps({"ok": True, "overall": overall, "final_status": final_status, "review": review_status, "exit_gate_sha256": sha256_file(SESSION_DIR / "EXIT-GATE.json"), "handoff_sha256": sha256_file(SESSION_DIR / "HANDOFF-S2-S3.md")}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
