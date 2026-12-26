# HANDOFF｜接續 SUNF-VNMCE V2.0-HMGF × E12-CRE × E12-KAF AMBP 施工

## 0. 快速入口

1. 先讀 repo root `README.md` → `AGENTS.md`。
2. 讀本 session [`README.md`](README.md) → [`CLOSEOUT.md`](CLOSEOUT.md) → [`GOAL.md`](GOAL.md) → [`PLAN.md`](PLAN.md) → [`TASKS.md`](TASKS.md)。
3. 讀 `deliverables/SUNF-VNMCE V2.0-HMGF_AMBP_v1.0.md`、`deliverables/E12-CRE × E12-KAF_AMBP_v1.0.md`。
4. 讀 `deliverables/AMBP_SELF_AUDIT.md`、`deliverables/AMBP_INDEPENDENT_REVIEW.md`；v1 REJECT 歷史在 `deliverables/AMBP_INDEPENDENT_REVIEW_v1.md`。
5. 讀 `assurance/ambp-verify.json`、`assurance/independent-review-receipt.json`、`research/jit-state.json`、`research/report-audit.json`、`control/REVIEW_SUBJECT_MANIFEST.json`。
6. 讀 `assurance/github/final-readback.json`（或 `remote-readback.json`）確認已推 / 已讀回的 commit；不要用本文件靜態文字代替 live `git ls-remote`。

## 1. 目前已可依賴的狀態

- **AMBP**：兩份 `MAIN_EXECUTABLE_CONSTRUCTION_BASELINE`；SUNF 62 reqs/62 acc/24 WPs；E12 50 reqs/50 acc/20 WPs；P0–P7 完整；167 tools、12 holds、98 gaps、16/24/12、20 ADR。
- **Toolchain receipts**：AES 1.1.0/r18、CKRS 0.8.0 tree `d793fa13…`、Blueprint Compiler 0.6.0、FDE 0.5.0；`assurance/toolchain/index.json`。
- **Strict bundles**：`bundle/sunf-ambp` `38d3dc15…f4ea72`；`bundle/e12-kaf-ambp` `323ec3e1…01c35`。
- **Verification**：90 tests OK；86/86 negative mutations caught；gate 16/16；CKRS strict audit ok；JIT COMPLETE triggered=true；final `assurance/ambp-verify.json` ok=true；secret scan 0（pattern）。
- **Review**：fresh-context v2 `ACCEPT` 0 blocking on subject `96ee918b…09b1a4`（93 files）；v1 REJECT 保留。
- **Publishing**：root README/AGENTS 已更新；Git push/readback receipts 於 `assurance/github/`。

## 2. 接手第一步（必做）

```powershell
$repo = "<authorized E12-SUNF-VNMCE repo>"
Set-Location $repo
git status --short --branch
git log --oneline -5
git remote -v
git ls-remote origin refs/heads/main
Get-Content MANIFEST.json -TotalCount 30
```

確認工作樹 clean、origin 指向 `https://github.com/shw097-team/E12-SUNF-VNMCE.git`、main 與 readback 的關係。不要借用舊 session 的 ACCEPT 或 PASS 掩蓋新改動。

### 重新驗證（本 session）

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'
Set-Location ambp-compilation-full-2026-12-26
python -B -m unittest discover -s harness -p "test_ambp_gate.py" -v
python -B harness/redteam_negative_runner.py
python -B harness/collect_toolchain.py
python -B harness/ambp_verify.py --stage final
python -B harness/secret_scan.py
```

注意：`redteam_negative_runner.py` / `collect_toolchain.py` / `ambp_verify.py` 會重寫 exclusion/dynamic receipts；若改動任何 review subject 內檔案，必須重建 `control/REVIEW_SUBJECT_MANIFEST.json` 並重新取得 fresh-context review。

## 3. 立即施工入口（在已授權主用＋可執行施工基線之下）

1. 先依 P0/W00–W02（E12）與 SUNF P0/W00–W02：核對 Owner scope/K0/Oracle/rights/名冊與 12 OPEN_HOLD；未授權欄位寫 HOLD，不猜測。
2. 施工順序按各 AMBP 的 P0–P7 與 `bundle/*/dag.tsv`；無 cycle/unknown；每次施工一個 active writer/lease，Main canonical writer。
3. 先做 E12/SUNF 早期共同介面（Handoff v3、Effect intent/attempt/receipt、Schema v2/v3、append-only Registry）的對齊測試，再擴至 16/24/12、HY/HQMCF、Native Runtime。不得把 M3 垂直切片當最終縮小範圍。
4. 正式產品 Runtime/actual provider effect/readback/RuntimeLKG/release 需另開 Owner scope/ADR 與 `RUNTIME_EFFECT` grant；未批前保持 `HOLD/FAIL-CLOSED`。

## 4. 不可跨越紅線

- 唯一 Runtime：SUNF-VNMCE；唯一工程控制/保證核心：AES；唯一研究證據：CKRS；單一 Registry：E12-KAF；不得建第二 ECP/TQAEP/Registry/grant/lease/ledger/terminal writer/issuer/排程器。
- 不執行/import `source/`、`資料庫/`、`E12-CRE/HY-LTK_Workspace` 程式；不讀 `.pem` 或憑證；不公開原始私有語料；公開 repo 不放 credential 值或路徑。
- 不把 `CANDIDATE/HOLD/FAIL-CLOSED/NOT_RUN/TEST_ENV_ONLY` 升格為 PASS/ACTIVE/RELEASED/QUALIFIED/J5/Owner ACK。
- 不改寫已受審 bytes；任何變更需新 revision + 新 fresh-context review + 新 manifest/readback。
- 12 OPEN_HOLD、98 gaps 殘餘、A0–A4/B0–B4 NOT_RUN、AAT 未跑與 HY/HQMCF FAIL-CLOSED 必須保留。

## 5. 檔案索引

- AMBP 主文：`deliverables/SUNF-VNMCE V2.0-HMGF_AMBP_v1.0.md`、`deliverables/E12-CRE × E12-KAF_AMBP_v1.0.md`
- 需求/驗收：`deliverables/*AMBP_REQUIREMENTS.json`、`deliverables/*AMBP_ACCEPTANCE*`、`acceptance/*.tsv`
- 施工 DAG/WP：`deliverables/*AMBP_WORK_PACKAGES.json`、`bundle/*/dag.tsv`
- 工具/ADR/trace：`deliverables/AMBP_TOOL_COVERAGE.json`、`AMBP_ADR_RECONCILIATION.json`、`AMBP_TRACEABILITY_*.json`
- 來源/manifest：`sources/ambp_source_manifest.json`、`deliverables/AMBP_SOURCE_REVERSE_TRACEABILITY.tsv`、`control/AMBP_INTENT_LEDGER.json`
- Review：`deliverables/AMBP_INDEPENDENT_REVIEW.md`、`deliverables/AMBP_INDEPENDENT_REVIEW_v1.md`、`assurance/independent-review-receipt*.json`
- Harness：`harness/ambp_gate.py`、`test_ambp_gate.py`、`redteam_negative_runner.py`、`ambp_verify.py`
- Research：`research/research-report.md`、`research/jit-state.json`、`research/report-audit.json`、`research/delivery-manifest.json`
- Publishing：`assurance/github/*`、root `MANIFEST.json`、root `README.md`、root `AGENTS.md`

## 6. 最新升格／位置／遠端 readback 稽核（新 SESSION 接手前必讀）

- 過審的兩份新版 AMBP 已在 canonical session、session `MANIFEST.json` 與 root `MANIFEST.json` 中標記 `PRIMARY_EXECUTABLE_CONSTRUCTION_AMBP`；不在 `tmp`／`candidate`／`discard`／`archive`。
- root manifest 706 entries、session manifest 112 entries；`review_subject.compute(ROOT)` 仍為 `96ee918b7eff8d233af4b217b3331aba6b0bb65e0fdf94bf801629b57f09b1a4`，v2 review ACCEPT 仍綁定同一 subject。
- 在本次查核時間點：local `HEAD` = `origin/main` = live `7fbbe6f`；AMBP content commit 為 `956f005`；root README/AGENTS 與 GitHub main 均已同步。
- 工程衛生：repo/session 無 `__pycache__`/`.pyc`/`.pytest_cache`/`.pem`/`.key`，無未追蹤或忽略殘留；本 session 無 `tmp/`；workspace 頂層既有的 `tmp/ckrs-light-*` 屬前 RUN 保留不動。
- 新 SESSION 第一步仍應重新執行 read-only `git status --short --branch`、`git log -5 --oneline`、`git ls-remote origin refs/heads/main`、root/session manifest hash 檢核；不要依賴本 HANDOFF 的靜態 commit 字串取代 live readback。
- 尚未完成項目一律維持 `HOLD／NOT_RUN／FAIL-CLOSED`：12 OPEN_HOLD、Owner K0/Oracle/rights、`RUNTIME_EFFECT`、SUNF product Runtime/actual readback/RuntimeLKG、E12-KAF product Registry/store/migration、HY/HQMCF、AAT/評測/TRC、密碼學簽章、formal qualification/release。
