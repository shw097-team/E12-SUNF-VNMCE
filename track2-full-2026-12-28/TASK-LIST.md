# TASK LIST — 軌二全量 v2

> 狀態以落盤檔案為準；`TASKS.tsv` 是機器可讀主表。

| ID | 階段 | 工作 | 狀態 |
|---|---|---|---|
| T00 | P0 | 建 Goal/Plan/TASKS/TASK LIST、DAG、must-pass、殘餘類別並核實第一程雜湊與 HANDOFF | DONE |
| T01 | P0 | 釘版 source 正本、AES/工具鏈/模型指紋並記成本基線 | DONE |
| T02 | P0 | 凍結語意 GATE 三判準、隱藏變異規則與適用 AC 規則 | DONE |
| T03 | P1 | 反模板負測：v1 洗牌、known-bad 植入、語意 GATE 攔截 | DONE |
| T04 | P1 | 第二席預封存隱藏 known-bad／變異答案集 | DONE |
| T05 | P2 | 解碼 AMBP 續編、11+1 覆蓋與 4 格 deferral 綁定檢查 | DONE_WITH_TYPED_DEFERRAL |
| T06 | P3 | 施工解碼腳手架：profile/policy kernel/fabric adapter/pipeline/GATE/ledger | DONE |
| T07 | P3 | 端到端與失敗模式測試、fresh replay | DONE |
| T08 | P4 | 生產真解碼供件 v2 並 supersede v1 | DONE_WITH_RESIDUAL |
| T09 | P4 | 確定性變異與洗牌鑑別力、存活清單 | DONE |
| T10 | P4 | 多樣性聚類、去重計數與 effective n | DONE_WITH_RESIDUAL |
| T11 | P5 | G4 四機制外部錨點補強與 disposition | DONE_WITH_RESIDUAL |
| T12 | P5 | E1 HOLON 真跑 12 組＋4 演練或誠實 NOT_RUN | NOT_RUN_RESIDUAL |
| T13 | P6 | 166 AC 實查、適用分母、追溯表與 12 OPEN_HOLD 處置 | DONE_WITH_RESIDUAL |
| T14 | P6 | 第二席語意抽查 n≥20、盲測與模型硬門 | DONE_WITH_RESIDUAL |
| T15 | P6 | fresh-context 獨立審查與 finding RCA/修補/回歸 | DONE_WITH_RESIDUAL |
| T16 | P6 | 全量測試、封存 manifest、暫存還原重跑、共用收據帳 append 軌二段 | DONE |
| T17 | P6 | 殘餘四欄位、成本、HANDOFF、EXIT-GATE、CLOSEOUT、停點 | DONE |
| T18 | P7 | GATE 三重疊合軸：各冊自洽／E-12 跨冊／SUNF-HMGF 疊合與 +1 實驗門 | DONE |
| T19 | P7 | 德勢場原意保真與 additive 條款／勢場 gate 扣分軸 | DONE_WITH_RESIDUAL |
| T20 | P7 | 知識庫字典層：統一字典／V5.5 360 詞種子釘版、跨經核心與術語對位 | DONE_WITH_RESIDUAL |
| T21 | P7 | 覆蓋完整性：12 格逐格五格覆蓋／D2 逐經全量與 NO_MAPPING 比例 | DONE |
| T22 | P7 | 消費者落點補釘版部件名／接口／版本與存在檢查 | DONE |
| T23 | P7 | 飛輪回流接口與軌三接口清單入 HANDOFF | DONE |
| T24 | P7 | 七項補充併入 goal/plan/TASKS/must-pass 附錄與已產批次回查 | DONE |

## Owner additive 範圍補充（2026-12-28）

| ID | 工作 | 狀態 |
|---|---|---|
| T18 | GATE 三重疊合軸：各冊自洽／E-12 跨冊／SUNF-HMGF 疊合與 +1 實驗門 | DONE |
| T19 | 德勢場原意保真與 additive 條款／勢場 gate 扣分軸 | DONE_WITH_RESIDUAL |
| T20 | 知識庫字典層：統一字典／V5.5 360 詞種子釘版、跨經核心與術語對位 | DONE_WITH_RESIDUAL |
| T21 | 覆蓋完整性：12 格逐格五格覆蓋／D2 逐經全量與 NO_MAPPING 比例 | DONE |
| T22 | 消費者落點補釘版部件名／接口／版本與存在檢查 | DONE |
| T23 | 飛輪回流接口與軌三接口清單入 HANDOFF | DONE |
| T24 | 七項補充併入 goal/plan/TASKS/must-pass 附錄與已產批次回查 | DONE |

## 狀態定義

- `DONE`：驗收檢查全過且無本項殘餘。
- `DONE_WITH_RESIDUAL`：本項已交付並可重跑，但如實列有殘餘（見 `ledger/RESIDUAL-LEDGER.json`）。
- `NOT_RUN_RESIDUAL`：未真跑，不得冒充；已列殘餘與補償。
- `IN_PROGRESS_REVIEW` / `READY_FOR_SEAL`：審查與封存執行前的暫態，完成後更新。
