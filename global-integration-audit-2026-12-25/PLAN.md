# PLAN｜E12 × SUNF 全域工程整合審查與修補

**Goal**：`G-E12-SUNF-GLOBAL-AUDIT-REMEDIATION-20261225`  
**Mission**：`e12-sunf-global-audit-20261225`  
**Plan**：`P-E12-SUNF-GLOBAL-AUDIT`（AES portable ExecPlan fallback；PlanRevision 1；M2 local `TEST_ENV_ONLY`）  
**主契約骨架**：`CANONICAL PLAN v2.0-upgraded` 00–05  
**上位裁決**：SUNF 討論 ＞ E12 討論 ＞ 12-EDD×HY-LTK×SUNF 全球藍圖 ＞ 12-EDD 12經字典 ＞ 道德經本體論 ＞ HQMCF V7。排序只解文件法位，不混同權威域。

## 唯一 writer 與 lane

- Main：唯一 canonical writer，寫交付、控制、manifest 與出版。
- Lane `lane-contract-sunf`：唯讀研究 canonical/SUNF，寫 `research/lanes/canonical_contract/`、`sunf_intent/`（9＋17 gaps）。
- Lane `lane-e12-lower`：唯讀研究 E12/lower/tool，寫 `research/lanes/e12_intent/`、`lower_lineage/`、`toolchain/`（23＋12＋8 gaps、167-row tool matrix）。
- Lane `lane-redteam-verification`：唯讀紅隊與來源反向，寫 `research/lanes/redteam_gap/`（29 gaps、47 mutations）；fresh reviews v1/v2/v3 亦寫 `research/lanes/fresh_review/`。

## 任務清單（11 tasks：T01–T10 DONE；T11 BLOCKED 待 GitHub push 明確授權）

| Task | Lane | 狀態 | 輸出 |
|---|---|---|---|
| T01 | main-canonical | DONE | GoalBinding、PlanRevision R1、Activation R1、Toolchain receipts、source inventory、CKRS brief |
| T02 | lane-contract-sunf | DONE | `research/lanes/canonical_contract/`（9 gaps、claims、REPORT）、`sunf_intent/`（17 gaps、claims、REPORT） |
| T03 | lane-e12-lower | DONE | `research/lanes/e12_intent/`（23）、`lower_lineage/`（12）、`toolchain/`（8＋167 rows） |
| T04 | lane-redteam-verification | DONE | `research/lanes/redteam_gap/`（29 gaps、47 negative cases、source reverse audit） |
| T05 | main-canonical | DONE | `deliverables/GAP_REMEDIATION_LEDGER.json`（98 raw gaps）、`GLOBAL_INTEGRATION_AUDIT_REPORT.md`、`RCA.md`、`OPEN_HOLD_REGISTER.json` |
| T06 | main-canonical | DONE | `SUNF v4`／`E12 v2` additive blueprints、A0–A22／R-E12-01–25 annexes、contract v2（18 definitions／18 examples）、167-row tool matrix、16/24/12 traceability、ADR/flywheel/external ledgers |
| T07 | main-canonical | DONE | `harness/global_audit_gate.py`、23-test suite、`redteam_negative_runner.py`（47/47）、`global_audit_verify.py`（19/19）、bundle、secret scan |
| T08 | main-canonical | DONE | `research/research-report.md`、103 claims evidence ledger、report-audit `ok=true`、JIT O0–O8 COMPLETE（gap×1、triggered=true）、56-file delivery manifest verify ok |
| T09 | main-canonical | DONE | `README.md`、`PLAN.md`、`TASKS.md`、`CLOSEOUT.md`、`HANDOFF.md`、`MANIFEST.json`、goal 狀態收據（現為 `PUSH_BLOCKED`） |
| T10 | lane-redteam-verification | DONE | fresh reviews v1 `REJECT`→修補→v2 `REJECT`→修補→v3 **`ACCEPT`、0 blocking**（歷史原樣保留） |
| T11 | main-canonical | BLOCKED | 本地 Git commit、root additive README/MANIFEST 與 closeout 狀態修正 DONE；非 force push、remote readback 尚待確切 repo／`main` 分支明確授權（`assurance/github/PUSH_BLOCKED.json`）；Goal ACTIVE |

## CKRS 動態研究 DAG

O0 清冊 → O1 平行檢索（長字串查詢 0 hit 後改短詞檢索）→ O2 大綱 → O3 lane 深讀 → O4 gap check（真實 gap：authority ratification、SUNF intent omissions、E12 schema/harness gaps、tool coverage omissions、source drift/citation）→ 動態 O1b/O3b → O4 recheck → O5 evidence axes（103 claims／101 quote verified／2 no-locator／0 failed）→ O6 triggered challenge（fresh review v3 ACCEPT）→ O7 single canonical report → O8 strict audit/manifest → `COMPLETE`。

## 邊界

所有本地收據 `TEST_ENV_ONLY`；`host_authenticity_verified=false`；Owner ACK、formal qualification、J5、product Runtime、production release 全 `HOLD／FAIL-CLOSED`。`ASC-SUNF-E12-001` 為 `CANDIDATE_OWNER_HOLD`，不得自我宣告取代上位討論。
