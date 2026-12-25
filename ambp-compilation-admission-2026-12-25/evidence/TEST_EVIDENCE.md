# TEST_EVIDENCE｜AMBP Compilation Admission

本索引綁定 2026-12-25 重新實跑與 admission 驗證；所有輸出均為本地結構測試／證明收據，claim ceiling 為 `TEST_ENV_ONLY`。

## 原受審 session 的回歸重跑（cwd = `global-integration-audit-2026-12-25/`）

| 指令 | 結果 | 保存位置 |
|---|---|---|
| `python -B -m unittest discover -s harness -p 'test_global_audit_gate.py' -v` | `Ran 23 tests ... OK` | `evidence/unit-tests-global-audit.txt` |
| `python -B harness/redteam_negative_runner.py` | `{"total": 47, "caught": 47, "missed": []}` | `evidence/redteam-negative-runner.txt`；原始收據 `assurance/redteam-negative-runner.json` |
| `python -B harness/global_audit_verify.py` | `{"ok": true, "passed": 19, "total": 19, "failed": []}` | `evidence/global-audit-verify.txt`；原始收據 `assurance/global-audit-verify.json` |
| `python -B harness/secret_scan.py` | `{"ok": true, "scanned": 194, "findings": 0}` | `evidence/secret-scan.txt`；原始收據 `assurance/secret-scan.json` |

## 關鍵受審 hash（未改寫）

- SUNF v4：`34cfc046ba6e929f91c2e5633efbfbaac78c94114573c3b9f87a2a6350e8bffb`
- E12 v2：`2041061eaaa14c9e2591cee386943d68191d8a80fbb475f9e6d9a79f8cf14f7e`
- Contract v2 schema：`1aea5f2bc5205da0ef696c2a851580fd6cb4bd8037c821bbc6b859a50da59fa3`
- Fresh review v3 receipt：`d8baf751621387d770df5f219f347fa793449d8b64ab61e440f6ed016c114d5a`

## 准入驗證

`python -B harness/admission_verify.py` 檢查：

- Owner authorization 的 explicit 狀態與兩份藍圖 hash；
- 兩份藍圖位於預定 session folder、canonical main 與 root MANIFEST；
- root MANIFEST lifecycle 為 `ADMITTED_FOR_AMBP_COMPILATION_PRIMARY`；
- fresh review v3 `ACCEPT`／0 blocking；v1/v2 歷史 REJECT hash 保留；
- 23／47／19／secret scan／CKRS manifest verify／18 definitions & examples／98 gaps & 12 holds／16-24-12 traceability／167 tools；
- admission test evidence 與本 session manifest/root manifest 一致性。

結果寫入 `assurance/admission-verify.json`。
