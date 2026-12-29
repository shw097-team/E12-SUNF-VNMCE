# 卡20｜Track2 Dual-Promotion Amendment（票63 索引）

**宣稱上限**：`TEST_ENV_ONLY`；declared `DESIGN_ONLY`；runtime consumption `false`；Owner acceptance=`AMENDED_ACCEPTANCE_RECORDED`。

## 做了什麼／沒做什麼

- 上推 217/217 manifest-verified 封存檔（labels、guardrails、watermarks、ledger、policy、preflight、acceptance、review、harness）＋ `seal/` metadata。
- 未改任何封存 bytes、未推 restore-drill 重複樹、未複製 Track3 本體、未升格。
- **照實揭露**：原件 `EXIT-GATE` 自列 `EG-09=FAIL`，與其 `18/18 PASS`／`ALL_EXIT_GATES_PASS` 標頭不一致；本包不改字，此矛盾保留待原房／Owner 釐清。

## 證據 manifest 與重跑入口

- 原件 manifest SHA-256：`58a4253a318b932693febafaf90b36cbef4288b516da110a402ce2778831110b`（原檔如在本包內，以原件為準；未改 bytes）。
- 本次上推全樹逐檔 sha256 見 repo 根 `TICKET63-PUSH-MANIFEST.json`；fresh clone 可用同一表逐檔重算。
- 重跑入口：以 `seal/SEAL-MANIFEST.json`、`seal/SEAL-RECEIPT.json` 與 repo 根 manifest 重驗；重跑見 `CLOSEOUT.md`、`EXIT-GATE.json`。

## 原始對照與例外

原始 217 檔與 manifest 全數相符；未上推 `seal/restore-drill` 與 `__pycache__`。
