# AMBP INDEPENDENT REVIEW v1｜Fresh-context Reviewer（Epicurus）

- reviewer_agent_id：`01a2aff9-7807-7852-b055-3ec5ed75e233`
- subject_digest：`399a59283636c11994a0ad9d2c467837fcd4494992867cbb1cd7502fccb7daaf`
- verdict：**REJECT**
- claim_scope：`TEST_ENV_ONLY`（local independent review；非密碼學簽章、非正式 qualification）

## 實際檢查（全部唯讀）

- 核對 `review_subject.compute(ROOT)` 與 90 檔 manifest bytes/SHA：MATCH。
- 實跑 `unittest`：87 tests OK；執行前後樹 hash 不變。
- `ambp_gate.validate_all`: 13/13 OK。
- Blueprint Compiler 0.6.0 strict validation 兩組 bundle PASS（當時 digests `1df4d876…`、`f5045e39…`）。
- 獨立核對 62/50 requirements、62/50 acceptance（全 NOT_RUN）、24/20 WPs、P0–P7 req+WP、DAG acyclic/no overlap、167 tools、12 holds、98 gaps 68/30、16/24/12、source manifest 30/30、intent ledger 8/8。
- 未發現 secret、NOT_RUN 升格、正式 release 宣稱、範圍縮小、第二 Runtime/Registry/authority。

## Blocking findings（REJECT 原因）

1. **E12 KAF-W00 工具鏈與來源數漂移**：`E12_AMBP_WORK_PACKAGES.json`、E12 AMBP 主文、`bundle/e12-kaf-ambp/dag.tsv`、PACK04、`sources_e12_ambp.json` 仍要求 AES 1.0.0／CKRS 0.7.0 收據與 65 來源；與本輪 AES 1.1.0/r18、CKRS 0.8.0、30-entry source manifest 不一致。`AMBP_TOOL_COVERAGE.json` TOOL-001 role/repair 仍稱 1.0.0/r14。
2. **SUNF 主文 §12.2 ADR 表空殼**：20 列僅輸出 `AD-01|AD01` 至 `AD-20|AD20`，來源 20 類 ADR 的 decision/reconciles_to/status/owner（含 AD15/19/20 `OWNER_HOLD_AUTHORITY`）全部遺失。
3. **兩組 bundle 的 U06 意圖原子非 Owner 原文逐字子串**：`U06-ATOM-1` 的 quote 為改寫；`build_ambp.py` 未做 verbatim gate。

## Advisory notes

- 主文 phase summary 的 ID min..max 範圍不等於該 phase 實際成員清單。
- E12 主文「partial residual holds：98 count field」措辭易混淆。
- compiler-v1 stdout 保留舊 bundle digest，與 current receipt 不一致。
- intent ledger 部分 landing_ref 為 forward-looking 或不存在的檔名。
- PLAN.md 與 TASKS.md/control/TASKS.json A12/A13 編號不一致。
- 公開 Owner U07 原文含本地 credential 檔名/絕對路徑（無秘密值）。
- 自審未揭露上述 blocking。

## Axes

原意保真 FAIL｜破壞性缺漏 FAIL｜來源反向 PASS｜整合/升級回歸 FAIL｜飄移 FAIL｜需求覆蓋 PASS｜工具覆蓋與防降級 PASS（除 TOOL-001 metadata）｜落地可行性 NOTE｜單一 Owner/Writer PASS｜Native E2E NOTE｜無人值守 PASS｜內部衝突 FAIL｜阻斷 PASS｜鏈路 FAIL｜治理過重 PASS

> 本檔為歷史 REJECT 紀錄，不覆寫、不刪除；修補後須由新的 fresh-context reviewer 對新 subject digest 重新審查。
