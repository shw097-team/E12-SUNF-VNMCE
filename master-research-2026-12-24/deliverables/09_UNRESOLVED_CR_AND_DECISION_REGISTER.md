# 09｜未決 CR、決策登錄與 HOLD 清單

> 本清單是研究整合後的 issue register，不自行關閉原 CR。原 CR 保持其原 owner/gate；下表把跨來源待決集中，便於 Owner 與後續工程團隊接班。

## 1. P0（施工前必須有 Owner/架構決策）

| CR-ID | 議題 | 目前狀態 | 所需決策／證據 | 建議 Owner |
|---|---|---|---|---|
| INT-CR-01 | Owner/K0/Oracle/repo baseline 正式凍結 | OPEN | 簽核 source manifest、authority stack、版本、範圍與 Oracle | Owner |
| INT-CR-02 | `E12-11+1` 名冊與 namespace | OPEN | 凍結 B01–B08/D09–D11/S12；處理 E10-10T/PRIOR aliases | Owner + 領域 owner |
| INT-CR-03 | KAF ↔ SUNDF 權威交界 | OPEN | 欄位級 handoff schema、canonical state 邊界、stale/revoke 事件 | 架構師 + Runtime owner |
| INT-CR-04 | KAF 狀態 vs 系統狀態 mapping | OPEN | 建立雙向但不升格的 enum map 與負例 | 架構師 |
| INT-CR-05 | QF01–08 功能分類 vs HQMCF Profile qualification | OPEN | 分離描述性 taxonomy 與 FAIL-CLOSED Profile；補 schema 邊界 | 架構師 + 數理 owner |
| INT-CR-06 | 來源 rights／原典 editions／private corpus | OPEN | 逐檔權利、版本、校勘、存取範圍與保留期限 | Owner + rights owner |
| INT-CR-07 | 工具 TRC 資格 | OPEN | 對 QMD、Docling、Tree-sitter、SCIP、SQLite/FTS5、DuckDB、GraphRAG 等候選逐一查證版本、License、CVE、相容與測試 | 工程 owner |
| INT-CR-08 | SUNF 16 契約／24 不變量欄位映射 | OPEN | contract map、JSON Schema/Pydantic、negative cases、獨立 review | Runtime owner |
| INT-CR-09 | 工程施工 grant 與 Runtime lease 分離測試 | OPEN | e2e 負例：AES grant 不能觸發 Runtime；TQAEP 自簽拒收；LKG rollback | Runtime + AES owner |

## 2. P1（試點與試作前）

| CR-ID | 議題 | 狀態 | 下一步 |
|---|---|---|---|
| INT-CR-10 | HY-LTK 10 stale patterns、H1-15/KT/Gold holdout、trusted receipt issuer | OPEN | rc.2 重審、read-only adapter、反向依賴與 private/public 分離 |
| INT-CR-11 | HQMCF G0–G11/HG0–G9、CR-V701–720、bridge/CP-TP-TNI | OPEN | 不關原 gate；IR4 需獨立 bridge；Lean/exact 只按 domain 另證 |
| INT-CR-12 | SUNF 14 模型 lineage 與 canonical schema | OPEN | 建立視圖清單與 owner，不建 14 套服務 |
| INT-CR-13 | WP/ADR 命名對照 | OPEN | 保留 GI-WP canonical；CRE/KAF/SUNF 只 alias；避免第二排程器 |
| INT-CR-14 | AI 教程 10 卷方法蒸餾 | OPEN | 全卷主題盤點已完成；逐條工具/版本/權利/源碼核對另案，僅 Method Donor |
| INT-CR-15 | A0–A4 評測任務集、holdout、預算、成本與品質門檻 | OPEN | W3–W7 後才跑；不得先填改善百分比 |
| INT-CR-16 | 歷史／物理／意識主張的公開表述 | OPEN | 一律標 hypothesis / not scientific proof；審查任何超譯 |
| INT-CR-17 | SUNF 48 AFC 入口／16 WP／9 階段／20 ADR Domain 採納層級 | OPEN | 明確分「文獻級保留」與「schema 級納入」，不假裝核准 |
| INT-CR-18 | 來源清冊演進（physical vs unique） | PARTIAL | 已記錄 65 physical/64 unique；後續以 manifest diff 管理版本 |

## 3. 現有來源中明示的歷史 CR（不關閉）

- CANONICAL PLAN：`CR-GU-01`～`CR-GU-08` 涵蓋 Owner/K0、11+1 名冊、HY-LTK、HQMCF、資料礦、SUNF 16/24 交接、A0–A4。它們保留為上位歷史 issue，本表只映射整理。
- 12-EDD 字典：`CR01`–`CR19` 及 `EDD-D-CR01`–`06` 涵蓋 repo/ACL、原典 editions/rights、private corpus、QFC、雙來源、CI、semantic closure 等。
- HQMCF V7：`MCF-G0=ADJUDICATION_OPEN`，多數 gates 為 MISSING/PARTIAL/BLOCKED；不得自行關閉。
- HY-LTK rc.2：`HY-G0–G10`、`E01–E09`、`CR-HY-01–18`、`CR-HY-E01–12` 為 OPEN/MISSING；`owner_ratification=MISSING`。
- HY closeout：750 CR 中 0 closed（該歷史交付口徑），L3–L5 外部軸仍 MISSING/FAIL-CLOSED。

## 4. HOLD 決策

在上述 P0 未解前，以下均 HOLD：

- 任何正式 E12-KAF/E12-CTFE/SUNF 程式部署；
- 任何 production qualification、J5、host attestation、Owner ACK；
- 將 HY-LTK/HQMCF 升為核心或將流程接進 production；
- 大規模匯入資料礦、訓練模型、外部釋出、商業化；
- 宣稱研究/工程效率提升百分比或其他未實測收益。
