# AMBP Compilation Admission｜Owner 授權准入 AMBP 編製

**狀態**：`OWNER_AUTHORIZED_ADMISSION_FOR_AMBP_COMPILATION`（中文：**授權准入 AMBP 編製**）  
**Goal**：`G-E12-SUNF-AMBP-ADMISSION-20261225`  
**Mission**：`ambp-compilation-admission-20261225`  
**Plan**：`P-AMBP-COMPILATION-ADMISSION-R1`  
**Repo**：`shw097-team/E12-SUNF-VNMCE` @ `main`（public）  
**Claim ceiling**：本授權僅准許把已受審藍圖與證據作為下一版 AMBP 編製輸入；`formal_qualification=false`、`production_release=false`、`host_authenticity_verified=false`，12 類 residual HOLD 不因此關閉。

## 這次完成了什麼

1. 依 Owner 明確授權，把兩份新版藍圖從一般 `AUDITED_SESSION_ARTIFACT` 升格為 `ADMITTED_FOR_AMBP_COMPILATION_PRIMARY`：
   - [`SUNF-VNMCE V2.0-HMGF_工程整合藍圖 v4`](../global-integration-audit-2026-12-25/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md) — 175,833 bytes；SHA-256 `34cfc046ba6e929f91c2e5633efbfbaac78c94114573c3b9f87a2a6350e8bffb`
   - [`E12-CRE × E12-KAF_工程整合藍圖 v2`](<../global-integration-audit-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md>) — 133,899 bytes；SHA-256 `2041061eaaa14c9e2591cee386943d68191d8a80fbb475f9e6d9a79f8cf14f7e`
2. 保留已受審 bytes 不變，沒有覆寫 v3、E12 v1 或 fresh review v1/v2 的歷史內容。
3. 重新跑並上推相關測試證據：unit tests 23/23 PASS、redteam 47/47、global verifier 19/19、secret scan 0 findings、strict contract 18 definitions／18 examples、167-row tool matrix、98-gap ledger、12 OPEN_HOLD。
4. 完成升格／位置稽核：已過審交付原本已在 canonical main、本地 run folder 與 root MANIFEST，不是被丟進 `tmp/` 或可棄層；本次修補的是缺少明確的 Owner-authorized AMBP admission 與 lifecycle 標記。
5. 完成 repo 首頁 [`README.md`](../README.md) 與 [`AGENTS.md`](../AGENTS.md) 的升級重構。
6. 完成工程衛生與本 session 結案／移交：[`CLOSEOUT.md`](CLOSEOUT.md)、[`HANDOFF.md`](HANDOFF.md)。

## 主要入口

- Owner 授權：`control/OWNER_AUTHORIZATION.json`、`control/OWNER_AUTHORIZATION.md`
- 升格稽核：`control/PROMOTION_AUDIT.json`
- 見證收據：`assurance/admission-verify.json`
- 衛生紀錄：`control/HYGIENE_LEDGER.json`
- 測試證據：`evidence/TEST_EVIDENCE.md`、`evidence/*.txt`
- 結案與交接：`CLOSEOUT.md`、`HANDOFF.md`
- 本 session 清冊：`MANIFEST.json`；repo 主清冊：`../MANIFEST.json`
- GitHub readback：`assurance/github/remote-readback.json`、`assurance/github/final-readback.json`（post-push dynamic receipts）

## 快速重跑

在 `global-integration-audit-2026-12-25/`：

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'
python -B -m unittest discover -s harness -p 'test_global_audit_gate.py' -q
python -B harness/redteam_negative_runner.py
python -B harness/global_audit_verify.py
python -B harness/secret_scan.py
```

在本 session 目錄：

```powershell
python -B harness/secret_scan.py
python -B harness/admission_verify.py
python -B harness/build_manifest.py
python -B harness/build_repo_main_manifest.py
```

> 重跑 verifier 會重寫相關收據，需重建 session 與 root manifest，並重新執行 `admission_verify.py`。
