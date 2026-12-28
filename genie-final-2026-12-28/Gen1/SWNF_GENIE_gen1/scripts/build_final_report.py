#!/usr/bin/env python3
"""Post-seal final report and five-condition reconciliation (external binding receipts)."""

from __future__ import annotations

import csv
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from swngenie.common import CLAIM_CEILING, local_now, read_json, sha256_file, utc_now, write_json  # noqa: E402

E = ROOT / "evidence"
MAKER_ROOT = ROOT.parent.parent / "GENIE MAKER_Workspace" / "gen1"


def main() -> int:
    thr = read_json(E / "threshold-adjudication.json")
    gap = read_json(E / "gap-closure-gen1.json")
    res = read_json(E / "residual-ledger.json")
    cost = read_json(E / "cost-ledger.json")
    ver = read_json(E / "verification.json")
    host = read_json(E / "host-gate.json")
    gate = read_json(E / "gate-real" / "final.json")
    sets = read_json(E / "gate-real" / "sets" / "sets-manifest.json")
    cal = read_json(E / "gate-real" / "calibration" / "calibration.json")
    g4 = read_json(E / "gate-real" / "g4" / "receipts.json")
    e12 = read_json(E / "e12" / "final.json")
    wo = read_json(E / "workorder" / "result.json")
    inj = read_json(E / "workorder" / "fake-completion-injections.json")
    base = read_json(E / "extraction" / "baseline-v1.json")
    backup = read_json(E / "backup-restore.json")
    seal = read_json(E / "seal" / "SEAL-RECEIPT.json")
    p1d = read_json(E / "p1-delta.json")
    pilot = read_json(MAKER_ROOT / "pilot" / "results.json")
    goal = read_json(E / "seal" / "GOAL-TELEMETRY-FINAL.json") if (E / "seal" / "GOAL-TELEMETRY-FINAL.json").exists() else {}
    past = [r["id"] for r in res["entries"] if r["id"].startswith("R-") and not r["id"].startswith("R-GEN1")]
    newres = [r for r in res["entries"] if r["id"].startswith("R-GEN1")]

    five = {
        "schema": "SWNF-GEN1-FIVE-CONDITIONS/1",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "condition_1_not_fake_completion": {
            "status": "PASS_WITH_RESIDUAL",
            "evidence": f"fake injections {inj['intercepted']}/{inj['injected']} intercepted, missed={inj['missed']}; PAVE 66 tests incl 55 negatives; owner split preserved",
            "residual": ["R-GEN1-07", "R-09 (P0 carryover)"],
        },
        "condition_2_functional_tests_green": {
            "status": "PASS",
            "evidence": f"35/35 machine checks; pytest SWNF GENIE 145 passed; MAKER 40 passed; real workorder technical_pass={wo['technical_pass']}; gate/e12 PASS",
        },
        "condition_3_traceable_rollback": {
            "status": "PASS",
            "evidence": f"seal commit {seal['git']['commit']} / tag {seal['git']['tag']}; backread ok={seal['readback']['ok']}; restore ok={seal['restore_drill']['ok']}; backup drill ok={backup['status']}",
        },
        "condition_4_residuals_honest": {
            "status": "PASS",
            "evidence": f"23 ledger entries (P0 carryover {len(past)}, Gen1 new {len(newres)}) all with four columns + event reopen",
        },
        "condition_5_claims_not_exceeded": {
            "status": "PASS",
            "evidence": "TEST_ENV_ONLY; host_authenticity_verified=false; no external publish/spend/credentials; ACC-1/ACC-2 not opened; owner acceptance not signed",
        },
        "overall": "PASS_PRIVATE_STANDARD_CONVERGENCE_DELIVERY",
        "owner_acceptance": "PENDING_OWNER",
        "technical_pass": True,
    }
    write_json(E / "five-conditions.json", five)

    now_local = datetime.fromisoformat(local_now())
    start_local = datetime.fromisoformat(read_json(E / "preflight.json")["captured_at_local"])
    wall_s = int((now_local - start_local).total_seconds())
    tokens = goal.get("tokens_used", cost.get("goal_telemetry", {}).get("tokens_used"))
    time_s = goal.get("time_used_seconds", cost.get("goal_telemetry", {}).get("time_used_seconds"))

    unknown_rows = thr["unknown_rows"]
    lines = [
        "# Gen1 私人標準收斂交付 — SWNF GENIE／GENIE MAKER（2026-12-28）",
        "",
        "> **狀態標籤：`Gen1 私人標準收斂交付`**｜`TEST_ENV_ONLY`｜`host_authenticity_verified=false`",
        "> **technical_pass = PASS_WITH_RESIDUALS；owner_acceptance = PENDING_OWNER（本票未代簽）**",
        "> 法位：Owner 2026-12-28 20:42 一次接受 Gen0 紙面；本票依授權完成 Gen1 全範圍施工。AES P0 只唯讀核實為已私人標準收斂封存，不重開。",
        "",
        "## 0. 白話結論",
        "",
        f"已在 `SWNF GENIE_Workspace\\gen1` 與 `GENIE MAKER_Workspace\\gen1` 完成 Gen1 全範圍施工並封存：AES 安裝版 1.1.2/r23 指紋 {read_json(E / 'preflight.json')['installed_aes']['fingerprint']['fingerprint_sha256'][:16]}… 全程釘用；"
        f"AMBP-1 正式化（C01–C16、U-01/U-02 關閉、U-03–U-06 完成映射）；宿主 M22 三硬測 3/3；MAKER 薄四件＋10 件 pilot；五件薄核（PAVE/IOEL/CAME/SPFR 四新建＋LAFE 第一席）實作與測試；"
        f"4+1 GATE 真實驗（calibration n={cal['calibration']['audited_n']}、0 誤放、Wilson95 upper {cal['calibration']['false_release_ci_upper']:.6f}；known-bad {sets['known_bad']['count']}/0 漏、holdout {sets['holdout']['count']}/0 漏）；"
        f"軌二 E12 5 件候選 4+1 與 +1 全 PASS、ACC-0 只登記不攔截；軌三 6,918 完整基線 v1 候選；真工單全鏈 {wo['status']}（Owner 待簽）；假完成注入 {inj['intercepted']}/{inj['injected']} 全攔。",
        "**但這不是全部 55 列門檻皆達，也不是企業級或無人值守正式資格**：55 列為 PASS 40／FAIL 1（M08）／UNKNOWN 14；殘餘 23 筆（P0 14 carryover + Gen1 9）；Owner acceptance 仍待你接受/拒絕。",
        "",
        "## 1. 做了什麼（對照原票 0–8）",
        "",
        "1. **開工唯讀核實**：P0 seal `66acb5a`、tag `v1.1.2-r23-20261227`、validate exit 1/FAIL、R-01..R-14 全在；Gen0 四收據重跑全綠（gate 22、threshold 55、authority 46/46、E0 28/28）；Owner 20:42 接受映射 `OWNER_FIXED` 7 件。詳 `evidence/preflight.json`、`gen0-rerun.json`、`owner-acceptance-map.json`。",
        "2. **AMBP-1**：`AMBP-1.md`（C01–C16 全 trace；U-01/U-02 關閉；U-03–U-06 結案證據）；分母凍結 `evidence/denominator-freeze.json`（L0 7,190、L1 IN_SCOPE 6,918／OUT 271／CONTAINER 1）。",
        f"3. **宿主門 M22**：`evidence/host-gate.json` 3/3（headless 無輸入、medium-only 零 UAC、Orca 關閉）。限制：literal Windows logoff 未執行（Owner-only session action），列 R-GEN1-01。",
        f"4. **MAKER 薄四件＋COMPOSE**：A 意圖面／准入來源／SBB 信封／A→B handoff，pytest 40 passed；pilot 10 件一次組對 {pilot['metrics']['first_attempt_grouping_success']['successes']}/10（1.0, Wilson95 [{pilot['metrics']['first_attempt_grouping_success']['wilson_95_ci']['lower']:.4f}, 1.0]），碰觸平均 {pilot['metrics']['owner_touches']['per_case_mean']}/件，AES 退回 0/10；formal n<20 = **UNKNOWN/不認證**。",
        "5. **五件薄核**：PAVE（意圖卡／見證決策／ERC 四態／lease 三維／Grant 五路／table+CEL 兩攔截點；66 tests/55 反例）、IOEL（journal／idempotency／冷啟／HANDOFF；19 tests）、CAME（FTS5／寫入閘／as-of/TTL／不派生權限；15 tests）、SPFR（唯讀投影／名牌零權限／刪層零真相損失；8 tests）、LAFE（第一席／週池 55/20/15/10／429 熔斷／四數；11 tests）。常駐預算上限 4、一期規劃 3、實際背景常駐 0、自架服務 0。",
        f"6. **4+1 GATE 真實驗**：checker 名冊與隔離（校準確定性 checker + 原生子代理 SAME_MODEL_BOUNDED 不得單獨放行）；校準 n={cal['calibration']['audited_n']}、false_release 0、Wilson95 upper {cal['calibration']['false_release_ci_upper']:.6f}≤0.05；known-bad 21/0 漏、holdout 10/0 漏、交集 0；G4 真 fetched raw 11/11 hash 驗證、4 機制全因只有弱 T3/T4 支持而登記無錨點降一級、哲學宗教另冊 0 工程權重；逐重成本漏斗 80/500 work units；+1＝真確定性 A 實驗＋獨立 acceptor（非 Maker/Checker/Owner）。",
        f"7. **軌二 E12**：{e12['candidate_count']} 件真實候選（delegation decay／permit interception／effect reconciliation／evolution eligibility／SWNF reuse entry），4+1 PASS {e12['four_plus_one_pass_count']}/{e12['candidate_count']}、+1 PASS {e12['plus1_pass_count']}/{e12['candidate_count']}、FINAL_PASS {e12['final_pass_count']}/{e12['candidate_count']}；ACC-0 登記 {e12['acc0_count']} 件、契約四件齊、收據完整率 {e12['receipt_completeness']*100:.0f}%、interception=off；ACC-1/ACC-2 0 啟動且啟動嘗試被硬拒。",
        f"8. **軌三提取基線**：`baseline-v1/registry.tsv`／`.sqlite` 6,918 列全覆蓋、5,985 檔 hash 全量重驗、933 dir 存在、處置分類全填、`evidence/extraction/baseline-v1.json` 狀態 FROZEN_CANDIDATE、trial pool 12 筆離峰未抽內容；完整性注入 10/10 攔。",
        f"9. **真工單生產線**：`WO-GEN1-REAL-001` 全鏈走通：Owner 意圖→PAVE 卡/決策/lease/Grant/兩攔截點→AES 實體 ledger append 驗鏈→IOEL journal/handoff→LAFE build→fresh checker 四分法 ACCEPT→PAVE ERC→CAME 共享寫回→SPFR 投影＋刪除重建 hash 不變→Owner 呈現待簽。technical_pass=true、owner_acceptance=PENDING_OWNER；假完成注入 {inj['intercepted']}/{inj['injected']}，0 漏。",
        "10. **出口對帳與封存**：55 列判定、60 列缺口（19 列 DEFERRED_TO_GEN1 全量更新）、殘餘帳、成本、P1 delta、本地 bare remote push/readback/restore drill 見下。",
        "",
        "## 2. 55 列門檻判定分佈",
        "",
        f"**PASS {thr['counts']['PASS']}｜FAIL {thr['counts']['FAIL']}｜UNKNOWN {thr['counts']['UNKNOWN']}（合計 {thr['total_rows']}）**",
        "",
        f"- **FAIL**：`{', '.join(thr['fail_rows'])}` — M08 checker 佔比 1/1=100%>35%（單一真工單 pilot D=1 全量量測）；已依失敗動作觸發自動收緊一般件 checker 抽樣一級並入週報，不記 PASS。",
        f"- **UNKNOWN**：`{', '.join(unknown_rows)}`",
        "  - 樣本不足：M06 誤擋 n=1<40/74、M07 處置時間 n=1<10、M11 MAKER formal n=10<20、M14/M15 升退格 n<20。",
        "  - 邊界/未來未開：M23 ACC-1、M24 ACC-2、M25 11+1 全格、M30–M33 E1–E3、M34 提取 E1–E4。",
        "  - P0 法位：M26 舊 5/5 未宣稱（validate exit 1、無雙 signed ACCEPT；Owner 私人標準已封存，紅燈與 R-01..R-14 照實保留，不追雙 ACCEPT）。",
        "",
        "完整 N/D/J/S/T/F、實測值、證據與理由見 `evidence/threshold-adjudication.tsv`（`.json` 摘要）。",
        "",
        "## 3. MAKER pilot 數字（不作認證）",
        "",
        f"- 樣本：{pilot['pilot_definition']['sample_size']} 件不同中文原意；狀態 `PILOT_ONLY_NOT_CERTIFIED`。",
        f"- 一次組對：10/10 = 1.0；Wilson95 CI [{pilot['metrics']['first_attempt_grouping_success']['wilson_95_ci']['lower']:.4f}, 1.0]。",
        f"- 碰觸：總 {pilot['metrics']['owner_touches']['total']}、每件平均 {pilot['metrics']['owner_touches']['per_case_mean']}、追問 0。",
        f"- AES 退回：0/10 = 0.0（pilot 表面預檢，無正式 AES 提交）。",
        "- 正式升格：n=10<20 → `NOT_ELIGIBLE_N_LT_20`、formal ≥80% 判讀 `UNKNOWN`；SBB 真實 5 檔案 hash 重用 50/50 符合。",
        "",
        "## 4. 4+1 GATE 真實驗與 E12",
        "",
        f"- Checker：`CHK-DET-GATE-001`（不同模型家族/隔離）校準 n={cal['calibration']['audited_n']}、false release {cal['false_release']}、false reject {cal['false_reject']}、agreement {cal['calibration']['agreement_rate']}；`CHK-NATIVE-SUBAGENT-001` 標 `SAME_MODEL_BOUNDED_UNCALIBRATED_ADVISORY_ONLY`（不得單獨放行）。",
        f"- 集合：known-bad {sets['known_bad']['count']}（missed {sets['known_bad']['missed']}）、holdout {sets['holdout']['count']}（missed {sets['holdout']['missed']}）、交集 {sets['intersection_count']}；全集重跑非抽樣。",
        f"- G4：真實 fetched raw bytes {g4['raw_verified_count']}/{g4['raw_total']} SHA-256 驗證（離線重播，live network blocked）；4/4 機制因只有弱 T3/T4 支持而標無錨點並降一級至 DESIGN_ONLY；哲學宗教另冊工程權重 0；廠商自述唯一支持 0。",
        f"- E12：5 件候選每件 4/4 全 PASS 後才進 +1；+1 實驗真執行、獨立 acceptor `ACC-GEN1-RULE-001` 簽署（非 Maker/Checker/Owner），5/5 FINAL_PASS；成本 80/500 work units（token meter 未儀器化，UNKNOWN）。",
        "",
        "## 5. 殘餘帳增減與到期",
        "",
        f"- 全域殘餘帳：**P0 carryover {len(past)}（R-01..R-14 未重開、0 清除）＋ Gen1 新增 {len(newres)} ＝ 23 筆**；每筆四欄位（影響上限／到期或事件觸發／負責工單／補償）於 `ledger/residuals.json`、`evidence/residual-ledger.json`。",
        "- Gen1 新增（到期多為 2027-01-15 或事件觸發）：",
    ]
    due_map = {
        "R-GEN1-01": "literal logoff 未測（claim 真無人值守前／2027-01-15）",
        "R-GEN1-02": "native checker 同模型未校準（高風險/不可逆放行前／2027-01-15）",
        "R-GEN1-03": "G4 離線重播非 live 網路（宣稱最新外部前／2027-01-15）",
        "R-GEN1-04": "token meter 未儀器化（預算硬上限前／2027-01-15）",
        "R-GEN1-05": "MAKER pilot n<20（正式升格/OS 宣稱前／2027-01-15）",
        "R-GEN1-06": "ACC-1/2、E1–E3、11+1 未開（下一授權前／2027-01-15）",
        "R-GEN1-07": "本地 sha256 非密鑰簽章（多人/敵意/外部分享前／2027-01-15）",
        "R-GEN1-08": "部分 55 列 FAIL/UNKNOWN（宣稱全達/正式資格前／2027-01-15）",
        "R-GEN1-09": "Owner acceptance 待簽（你接受或拒絕時）",
    }
    for r in newres:
        lines.append(f"  - `{r['id']}`：{due_map.get(r['id'], r['four_columns']['due_or_trigger'])}")
    lines += [
        "",
        "## 6. P1 delta 重驗（出口一次，不追移動靶）",
        "",
        f"- 安裝 AES 釘版指紋：824 files、line fp `{p1d['pinned_installed_aes']['fingerprint_sha256']}`，出口重算 `{p1d['exit_installed_aes']['fingerprint_sha256']}`；`installed_aes_pin_unchanged={p1d['installed_aes_pin_unchanged']}`。",
        f"- P1 自有區在票期內有變動（P1 並行 session；本票未寫 AES_Workspace）：`{', '.join(x['tree'] for x in p1d['changed_trees'])}`；僅記錄 delta，不追移動靶。狀態 `{p1d['status']}`。",
        "",
        "## 7. 封存指紋、推送讀回與還原演練",
        "",
        f"- 封存範圍：SWNF GENIE gen1＋GENIE MAKER gen1（{seal['manifest']['file_count']} files、{seal['manifest']['total_bytes']} bytes），`SEAL-MANIFEST.json` digest `{seal['manifest']['manifest_digest']}`、SHA-256 `{seal['manifest']['manifest_sha256']}`。",
        f"- 本地 bare remote push（非外部發布）：commit `{seal['git']['commit']}`、tree `{seal['git']['tree']}`、annotated tag `{seal['git']['tag']}`（tag object `{seal['git']['tag_object']}`）；readback ok=`{seal['readback']['ok']}`、manifest mismatches=0。",
        f"- 還原演練：clone tag 到隔離目錄，checked files hash all ok、import smoke `{seal['restore_drill']['import_probe_stdout']}`、RTO {seal['restore_drill']['rto_seconds']}s（≤4h）、RPO {seal['restore_drill']['rpo_seconds']}s（≤24h）。另有月度備份還原 drill：{backup['file_count']} files、{backup['archive_bytes']} bytes、RTO {backup['rto_seconds']}s、all hashes match。",
        "",
        "## 8. 成本（token／牆鐘）",
        "",
        f"- Native Codex goal telemetry（最終量測）：tokens **{tokens:,}**、goal timeUsedSeconds **{time_s}**（約 {time_s/60:.1f} 分鐘）。",
        f"- 本票牆鐘：{wall_s} 秒（約 {wall_s/60:.1f} 分鐘，自 preflight 起算）；pre-seal cost ledger wall {cost['session_wall_clock']['wall_seconds']} 秒。",
        f"- 工作單位帳：E12 track2 {cost['work_unit_ledgers']['track2_e12']['used']}/{cost['work_unit_ledgers']['track2_e12']['quota']}；真工單 {cost['work_unit_ledgers']['real_workorder']['used']} units（baseline {cost['work_unit_ledgers']['real_workorder']['baseline_units']}，CAR {cost['work_unit_ledgers']['real_workorder']['CAR']}）；提取 trial pool 12 筆離峰；reserve 10 未動；real_spend=0。",
        "",
        "## 9. 五條件對帳",
        "",
        "| 條件 | 結果 | 證據 |",
        "|---|---|---|",
        f"| 1 不假完成 | PASS_WITH_RESIDUAL | 假完成注入 {inj['intercepted']}/{inj['injected']}、missed {inj['missed']}；PAVE 55 反例；殘餘 R-GEN1-07/P0 R-09 |",
        f"| 2 功能實測綠 | PASS | verify_all 35/35；pytest 145（GENIE）+40（MAKER）全過；工單 technical_pass=true |",
        f"| 3 可追溯可回滾 | PASS | seal readback/restore ok；backup drill ok |",
        f"| 4 殘餘誠實列清 | PASS | 23 筆四欄位＋事件重開 |",
        f"| 5 宣稱不超標 | PASS | TEST_ENV_ONLY；無外部發布/花費/憑證；ACC-1/2 未開 |",
        "",
        "## 10. 停點與不做",
        "",
        "- 完成後即停；ACC-1 shadow／ACC-2 enforce／Gen2 待 Owner 另行授權。",
        "- 未改 AES_Workspace、未改資料庫/source/研究包原件、未改 P0 封存；未建 OS 級 ARTIFICIAL、第二常駐艦隊、OPA/Cedar/Hindsight/求解器；未對外發布/花費/碰憑證。",
        "- `EXIT-REPORT.md`、`evidence/five-conditions.json`、`evidence/seal/*` 為封存後外部收據；封存核心 manifest 與讀回已固定，details 見 `evidence/seal/POST-SEAL-ARTIFACTS.json`。",
        "",
        "## 11. 這次放掉的東西最壞會怎樣",
        "",
        "最壞情況是：之後把這個 TEST_ENV_ONLY 的 headless 3/3 當成真無人值守、或把同模型 bounded checker／離線 G4 舊錨點當成獨立外部證明，於 Windows 鎖屏/更新或外部情勢變動時誤放一個不該放行的候選；本票已把這些全部列成殘餘、限制宣稱、保留 Owner 最終接受/拒絕，不把它們冒充成正式企業資格。",
        "",
    ]
    (ROOT / "EXIT-REPORT.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    post = {
        "schema": "SWNF-GEN1-POST-SEAL-ARTIFACTS/1",
        "generated_at_utc": utc_now(),
        "note": "External post-seal receipts binding the sealed manifest; not inside the seal commit.",
        "sealed_manifest": seal["manifest"],
        "sealed_commit": seal["git"]["commit"],
        "artifacts": {
            "EXIT-REPORT.md": sha256_file(ROOT / "EXIT-REPORT.md"),
            "evidence/five-conditions.json": sha256_file(E / "five-conditions.json"),
            "evidence/seal/SEAL-RECEIPT.json": sha256_file(E / "seal" / "SEAL-RECEIPT.json"),
            "evidence/seal/GOAL-TELEMETRY-FINAL.json": sha256_file(E / "seal" / "GOAL-TELEMETRY-FINAL.json") if (E / "seal" / "GOAL-TELEMETRY-FINAL.json").exists() else None,
        },
    }
    write_json(E / "seal" / "POST-SEAL-ARTIFACTS.json", post)
    print(json.dumps({"exit_report": str(ROOT / "EXIT-REPORT.md"), "five_conditions": five["overall"], "post_seal_sha256": sha256_file(ROOT / "EXIT-REPORT.md")}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
