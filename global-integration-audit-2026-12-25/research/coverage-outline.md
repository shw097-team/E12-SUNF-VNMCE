# Coverage Outline｜E12 × SUNF 全域工程整合審查

## 1. 研究義務

以 CANONICAL PLAN v2.0-upgraded 為主契約骨架，依六層上位裁決順位，對以下兩份現行藍圖做全面審查、RCA、修補、回歸與驗收：

1. `SUNF-VNMCE_V2.0-HMGF_工程整合藍圖` v3（1062 行）
2. `E12-CRE × E12-KAF_工程整合藍圖` v1.0.0-candidate（813 行）

## 2. 指定審查維度（八類）

| 維度 | 檢查問題 | 主要來源 | 產物 |
|---|---|---|---|
| original_intent_fidelity | 原始意圖／升級原意／痛點／目標有否被稀釋、改寫、降格 | 兩份討論、CANONICAL 00–02 | lane 報告、gap ledger |
| destructive_omission | 刪去核心條款或欄位後，哪個 schema／harness／測試會失敗？ | 兩份藍圖、既有 harness | negative_cases、audit |
| source_reverse | 每個 file:line／§ 引用是否真實存在、內容支撐命題、未漂移 | source、canonical、藍圖 | source_reverse_audit、claims |
| integration_upgrade_regression | v3／v1 相對 canonical/v2 是否引入新漂移、丟失舊承諾 | canonical、SUNF v3、E12 v1 | crosswalk、regression suite |
| drift | 數字、版本、狀態、權威、名冊、tree/digest、術語漂移 | 全部 | drift ledger、fix notes |
| requirements_coverage | 需求→目標→WP→契約→gate→test→evidence 是否閉合 | requirements / traceability / harness | coverage matrix |
| tool_selection_coverage | 討論中具名工具、技術、工作流、開源項目是否被具名承接 | 兩份討論＋下位來源 | tool_selection_matrix |
| anti_downgrade | ADOPT/ADAPT/候選/FAIL-CLOSED/NOT_RUN 是否被降格成抽象名詞或升格成已實作 | 全部 | anti-downgrade matrix、gates |

## 3. 來源家族

- 六份核心來源（2 討論＋4 下位藍圖）及 `12-EDD×HY-LTK×SUNF` 子資料夾版本
- CANONICAL PLAN v2.0-upgraded
- SUNF v3 與 E12 v1 目標藍圖、其 schema／harness／prior research
- `source/HY-LTK` 三檔、`source/HQMCF` 30 檔、`source/AI教程_1208` 10 卷
- `AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24`、`GLOBAL_UPGRADE`、`E12_FOLDER`、`HQMCF` 前 RUN
- 新版 AES 1.0.0／CKRS 0.7.0／PA-ASES 0.5.0/0.4.0 工具鏈收據

## 4. 動態 DAG

O0 清冊／義務 → O1 檢索 → O2 本大綱 → O3 三條並行 lane 深讀 → O4 gap check →（若 gap）O1b/O3b 定向補讀 → O5 evidence → O6 challenged fresh review → O7 canonical report → O8 manifest/self-check。

## 5. 邊界

所有本地收據 `TEST_ENV_ONLY`；不得把 schema/unit/harness PASS、GitHub readback、fresh review 寫成 Owner ACK、formal qualification、J5、host attestation 或 production release。來源礦與 HY workspace 程式不執行、不 import；憑證不進 artifact。
