# E12-CRE × E12-KAF 工程整合藍圖｜SESSION 交付

**日期**：2026-12-25（Asia/Taipei）  
**Mission**：`e12-cre-kaf-blueprint-20261225`  
**Goal**：`G-E12-CRE-KAF-BLUEPRINT-20261225`  
**本地指定資料夾**：`AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/e12-cre-kaf-blueprint-2026-12-25/`  
**公開 repo 子目錄**：`shw097-team/E12-SUNF-VNMCE` @ `main` → `e12-cre-kaf-blueprint-2026-12-25/`  
**現行狀態**：研究交付與本地結構驗證完成（`COMPLETE_FOR_SCOPE`）；架構方向 `CANDIDATE_RECOMMENDED`；正式產品／Runtime／Owner ACK／production release `HOLD／FAIL-CLOSED`。  
**Claim ceiling**：`TEST_ENV_ONLY`；`host_authenticity_verified=false`。

## 一眼看懂

本 SESSION 以《CANONICAL PLAN｜E12-CRE V2.0 × E12-KAF × SUNF-VNMCE V2.0-HMGF 全域工程整合方案（v2.0-upgraded）》為主契約骨架，以上位《SUNF-VNMCE V2.0-HMGF_工程整合藍圖》v3 的責任、Handoff、Effect、Assurance、LKG 為契約章節，交付：

1. **主藍圖**：[`deliverables/E12-CRE × E12-KAF_工程整合藍圖.md`](deliverables/E12-CRE%20×%20E12-KAF_工程整合藍圖.md)（約 79KB、00–13 章＋附錄）。
2. **Canonical 研究報告**：[`research/research-report.md`](research/research-report.md)（CKRS strict report-audit `ok=true`，11/11 requested dimensions，source coverage 1.0）。
3. **五條並行研究 lane＋HY-LTK_Workspace 專章**：`research/lanes/{canonical_intent,e12_cre_kaf,sunf_upper,lower_lineage,redteam_gap}/`。其中 HY-LTK_Workspace 增加 `HY_WORKSPACE_ADDENDUM.md` 與 25 筆 claims。
4. **機讀交付**：`deliverables/{requirements,goals,work-packages,evaluation-arms,unresolved-crs,intent-traceability,hy-ltk-absorb-map}.json`；strict schema 13 definitions＋13 examples。
5. **可重算 harness**：`harness/e12_gate.py`、`harness/test_e12_gate.py`（86 tests PASS）、`harness/e12_verify.py`（15/15 checks PASS）、bundle builder、main manifest builder、secret scan。
6. **保證收據**：`assurance/`（toolchain、e12-verify、fresh-review、secret-scan、GitHub readback）與 `evidence/`（JIT 節點、命令原始輸出）。

## HY-LTK_Workspace 吸收結論

已依追加提醒正式納入：
`E12-CRE_Workspace/HY-LTK_Workspace/`（v1.1.2-r3 / v114；`LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED`；5,796 檔／770,325,182 bytes；主 manifest `private/delivery/delivery_manifest_main.json` 92 artifacts；public commit `91a1148…` 只 `PUBLIC_CANDIDATE_SYNCED (not L5)`）。

裁決：**只作唯讀候選參考 Profile、隔離證據與方法／欄位供體**。不得執行或 import 工作區程式、不得讀 `.pem`、不得搬私有 ledger／CBETA 原文／holdout、不得訓練／授權／發布／成為第二 Runtime、Registry、Gate 或 second canonical writer。五類資產吸收與退出條件見主藍圖 §07、`deliverables/hy-ltk-absorb-map.json`、`research/lanes/lower_lineage/HY_WORKSPACE_ADDENDUM.md`。

## 目前最重要結論

- **單一 Registry**：E12-KAF 採一套 append-only Registry，五類邏輯資產視圖（Knowledge／Algorithm／Function／Code／Data），不建五套獨立 DB。
- **版本與血緣**：revision 單調、parent_digest 指向前版、同 ID+revision 異 digest → QUARANTINE；REVISED／REVOKED 沿 typed edges 令下游 STALE；索引可刪除重建。
- **候選編譯**：D0–D7 雙階段；IR0–IR4；IR4 缺 bridge／math guard／independent review → `INSUFFICIENT_BRIDGE`；Navigator 六決策；AFC 三元組不壓扁。
- **上位安全**：KAF `authority_granted=false`；Handoff 是 typed request 不是授權；`UNKNOWN→SAFE_HOLD`；`APPLIED` 必 actual readback；硬 gate 為精確布林 AND；四軸證據不可平均抵銷。
- **成熟度**：A0–A4 全 `NOT_RUN`；19 BLOCKER、6 HOLD、12 條 CR-KAF 仍 OPEN；正式產品／release 保持 HOLD／FAIL-CLOSED。

## 快速驗證

```powershell
Set-Location -LiteralPath '<本資料夾>'
$env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'
python -B -m unittest discover -s harness -p 'test_e12_gate.py'
python -B harness\e12_verify.py
python -B harness\secret_scan.py
```

期望：`Ran 86 tests ... OK`；`assurance/e12-verify.json` `ok=true`、`checks_passed=15`；secret scan `findings=[]`（全部 local `TEST_ENV_ONLY`）。

## 閱讀順序

1. 本 README → `PLAN.md` → `CLOSEOUT.md` → `HANDOFF.md`
2. 主藍圖 `deliverables/E12-CRE × E12-KAF_工程整合藍圖.md`
3. `deliverables/hy-ltk-absorb-map.json`、`work-packages.json`、`unresolved-crs.json`
4. `research/research-report.md`、`research/report-audit.json`、`research/jit-state.json`
5. `fresh-review.md` → `assurance/e12-verify.json` → `assurance/github/` 遠端讀回 → `MANIFEST.json`

## 邊界

本交付不是 Owner ACK、formal qualification、J5、host attestation、production Runtime 或 release；不得把 86 tests、strict schema、CKRS audit 或 Git 出版升格為上述資格。

## 升格與主 MANIFEST 狀態（2026-12-25 追加稽核）

- Repo 根層 `MANIFEST.json` 已收錄本 SESSION 子目錄與 `included_sessions`；根層 `README.md` 已加入本 SESSION 入口。
- 本 SESSION 通過稽核的主交付皆在本地指定資料夾並已升格為主用；無主交付置於 `tmp/` 或可棄層；精確重複檔與空 `tmp/` 已清理，詳見 `control/hygiene-ledger.json`、`control/promotion-audit.json`、`control/output-promotion-ledger.json`。
- 未解 CR 與產品成熟度邊界不變：`HOLD／FAIL-CLOSED`、`TEST_ENV_ONLY`。

