# PLAN — 軌二全量 v2

## P0 前置與凍結

- T00 建 goal/plan/tasks/DAG/成本與 must-pass；唯讀核實第一程所有指定雜湊與 HANDOFF。
- T01 釘版 source 正本、AES 版本與 tree 指紋、工具鏈與 OpenCode Go 模型可用性。
- T02 凍結 GATE 語意三判準、known-bad/隱藏變異規則、殘餘類別與適用 AC 判定規則。

## P1 反模板負測

- T03 以 v1 原版及洗牌重配跑舊門與新語意門；植入 known-bad（錯引文／錯機制／無消費者），
  驗證新門全部攔下；判不出即版本更新並重跑全集。
- T04 第二席於供件生產前封存隱藏 known-bad／變異答案集；取不到則記 UNKNOWN，不擋施工。

## P2 解碼 AMBP 續編

- T05 建 additive AMBP 續編：逐批條款引用、8 格路由契約口徑、4 格 deferral（P-B07/P-D09/P-D10/P-D11）
  的 edition／權利／digest／span 綁定檢查；綁不到維持 typed deferral 並更新 trigger。

## P3 腳手架施工

- T06 實作 profile 路由、政策治理 kernel、fabric adapter 接口、解碼管線、語意 GATE、收據與 ledger；
  寫死拆除條件、成熟輪子優先。
- T07 單一 CLI 端到端測試：source span → 候選件 → 語意 GATE → 收據；失敗模式與 fresh replay 可重現。

## P4 真供件 v2 與鑑別力

- T08 以管線從釘版 source 生產真解碼供件 v2；逐件逐字 span／locator／digest／機制／消費者／
  失效模式／可執行可證偽條件；v2 supersede v1。
- T09 確定性變異（引文／機制／消費者／可證偽條件）＋洗牌；計 kill rate、存活清單、洗牌通過率。
- T10 多樣性：引文／機制／消費者去重計數、正規化語意相似度聚類、最大簇占比、effective n。

## P5 外部錨點與 E1

- T11 G4 四機制補強外部錨點；補不到維持 DESIGN_ONLY；不得自批升格。
- T12 E1 HOLON 真跑 12 組＋4 演練（共用資源依優先序），記錄模型身分、量測、成本；
  排不到記 NOT_RUN 殘餘，不以本地模擬冒充。

## P6 驗收、審查、封存

- T13 166 AC 逐條盤點、適用分母凍結、req→AC→test→result 追溯表、12 OPEN_HOLD 處置。
- T14 第二席語意抽查（n≥20，分層盲測，模型硬門）；同 session 審查只算結構檢查。
- T15 fresh-context 獨立審查（只給標準＋成品）與 finding RCA／修補／回歸。
- T16 全量測試、manifest 封存、暫存還原重跑、共用收據帳 append 軌二段。
- T17 殘餘四欄位、成本、HANDOFF（供件入口固定）、EXIT-GATE、CLOSEOUT、停點。

## P7 Owner additive（不重凍結既有判準）

T18 GATE 三重疊合軸＋+1；T19 德勢場；T20 字典層；T21 覆蓋完整性/D2；T22 consumer 元件釘版；T23 飛輪/軌三接口；T24 additive 併入與回查。
