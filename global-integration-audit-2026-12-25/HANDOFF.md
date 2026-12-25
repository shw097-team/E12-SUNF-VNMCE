# HANDOFF｜接續 global-integration-audit-2026-12-25

## 1. 目前可依賴的狀態

- **狀態**：本地研究／文件／schema／local harness `COMPLETE_FOR_SCOPE`；**GitHub 出版 `PUSH_BLOCKED`、Goal `ACTIVE`**（尚待對確切 repo URL 與 `main` 分支之明確授權）；正式產品、Owner ACK、runtime、release 永久 `HOLD／FAIL-CLOSED`（除非 Owner 另開 Scope／ADR）。
- **最終 fresh review**：`research/lanes/fresh_review/FRESH_REVIEW_v3.md`＋`fresh_review_v3.json` = `ACCEPT`、0 blocking；v1/v2 `REJECT` 歷史保留，不得刪改。
- **CKRS JIT**：`COMPLETE`、`triggered=true`、`gap_rounds=1`、`required_missing=[]`；O0–O8＋O1b/O3b DONE。
- **最終驗證**：`assurance/global-audit-verify.json` 19/19 checks ok；`harness/test_global_audit_gate.py` 23 tests；`harness/redteam_negative_runner.py` 47/47 caught；`assurance/secret-scan.json` 0 findings。
- **出版（待完成）**：預定 repo `shw097-team/E12-SUNF-VNMCE` @ `main` → `global-integration-audit-2026-12-25/`；目前尚未 push、無 remote/final readback 收據；本地 commit 已建立，阻擋證據見 `assurance/github/PUSH_BLOCKED.json`。待使用者明確核准後，再以非 force fast-forward push 至確切 repo／`main`，並寫入 `assurance/github/remote-readback.json` 與 `final-readback.json`。

## 2. 接手第一步

1. 讀 `README.md` → `CLOSEOUT.md` → `HANDOFF.md` → `deliverables/GLOBAL_INTEGRATION_AUDIT_REPORT.md` → `deliverables/RCA.md`。
2. 讀 `deliverables/GAP_REMEDIATION_LEDGER.json`、`deliverables/remediation/OPEN_HOLD_REGISTER.json`。
3. 讀兩份 remediated 藍圖：`deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md`、`deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md` 及各自 annex。
4. 查看 `harness/global_audit_verify.py`、`harness/global_audit_gate.py`、`harness/redteam_negative_runner.py`、`harness/test_global_audit_gate.py`。
5. 重新驗證前先確認 `git status` clean、`research/numeric-ledger.json` 與藍圖/來源 snapshot 一致；任何變更後重跑 builders、manifest、verifier 與 fresh review。

## 3. 尚未完成（真 OPEN_HOLD，不阻斷本地候選研究，但阻斷正式升格）

- **Owner／K0／Oracle／rights**：Owner ACK、K0、Frozen Oracle、source editions/rights、E10-10T/E12-11+1/PRIOR 名冊、預算、正式 repo baseline freeze。
- **Authority supersession**：`ASC-SUNF-E12-001` 仍 `CANDIDATE_OWNER_HOLD`；需 Owner ADR 才能決定 AES-EAG/AES-IAG 是否正式承接舊討論 L5/L6；未核准前 RUNTIME_EFFECT HOLD。
- **產品 Runtime**：SUNF-VNMCE product Runtime、actual provider effect/readback、RUNTIME_EFFECT domain adapter、readback-bound EffectReceipt、Native Host enforcement、production RuntimeLKG/restore drill。
- **產品 Registry**：E12-KAF product Registry/store、SQLite transaction、typed edges store、migration、正式 schema/event version。
- **HY/HQMCF**：HY private corpus/rights/L3–L5/adapter；HQMCF gates/IR4 CP/TP/TNI/新定理；保持 FAIL-CLOSED。
- **評測/資格**：A0–A4、B0–B4、AAT-07/08 行為驗收、工具安裝/TRC/Lean/pytest 全量、密碼學簽章/principal registry/COI/trust anchor、任何 production release。
- **外部 drift**：mutable 外部來源／plugin tree／版本隨時可能前進；需新 snapshot 或還原受測 snapshot，不得默默改舊 receipts。

## 4. 關鍵重跑命令

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'
Set-Location '<extracted global-integration-audit-2026-12-25>'

# 重建順序（只有修改對應輸入時）
python -B harness/build_contract_v2.py
python -B harness/build_remediated_blueprints.py
python -B harness/build_remediation_data.py
python -B harness/fix_traceability_tests.py
python -B harness/build_gap_ledger.py
python -B harness/build_tool_matrix.py
python -B harness/build_cross_doc_data.py
python -B harness/build_bundle.py

python -B -m unittest discover -s harness -p 'test_global_audit_gate.py' -v
python -B harness/redteam_negative_runner.py
python -B harness/global_audit_verify.py
python -B harness/secret_scan.py
python -B harness/build_manifest.py
python -B harness/build_repo_main_manifest.py # 僅在 git repo 根有 sibling 結構時
```

CKRS 命令以已掛載 CKRS 0.7.0 為準：`jit-status`、`report-audit --strict-coverage`、`manifest-build`、`manifest-verify`。勿把 report-audit 的 coverage heuristic 當語義真值。

## 5. 邊界紅線

1. 不改寫 v3/E12 v1 原藍圖、歷史 tags/ZIP、前 RUN 或 fresh review v1/v2 歷史 REJECT 檔。
2. 不執行 `source/`、`資料庫`、`E12-CRE_Workspace/HY-LTK_Workspace` 內程式、不讀 `.pem`／憑證；憑證只在 push 時於記憶體或暫存 askpass 使用，不進 log/repo/argv。
3. 任何 local PASS／schema PASS／Git readback／review ACCEPT 不得寫成 Owner ACK、formal qualification、J5、host attestation、production Runtime 或 production release。
4. 所有正式升格需新 Owner Scope／ADR、K0/Oracle 與獨立 review；不得自我 promotion。
