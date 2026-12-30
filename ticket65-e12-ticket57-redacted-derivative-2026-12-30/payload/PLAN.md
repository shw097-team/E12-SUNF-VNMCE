# PLAN — 【票57】E12 第二輪定向票全量

**Goal**：`G-E12-ROUND2-TICKET57-2026-12-29`｜**Plan**：`P-E12-ROUND2-TICKET57-R1`｜**模式**：JIT × HARNESS × LOOP × 動態 DAG；無 LOOP 上限。

| 階段 | 任務 | 依賴 | 退出／證據 |
|---|---|---|---|
| P00 | 原生 Goal（無 token budget）、Plan/TASKS/TASK-LIST/DAG/MUST-PASS；真值/衍生對照＋九維簡表 | 無 | `GOAL.md`、`PLAN.md`、`TASKS.tsv`、`definition/RAW-COMPARISON-AND-NINE-DIM.md`、`definition/MUST-PASS-FREEZE.json`、`preflight/` |
| P01 | G4 強錨判準凍結（先於搜尋）；只重評 permit_interception/effect_reconciliation | P00 | `g4/G4-CRITERIA-FREEZE.json` |
| P02 | G4 外部錨點真搜尋：查詢/來源/原始 bytes/hash/核定理由全落盤 | P01 | `g4/G4-SEARCH-LOG.jsonl`、`g4/raw/` |
| P03 | G4 三層核銷＋逐主張五要件；補不到維持 DESIGN_ONLY＋updated typed trigger；第二席 | P02 | `g4/G4-THREE-LAYER-VERIFICATION.json`、`g4/G4-DISPOSITION-V5.json/.md`、`g4/G4-SECOND-SEAT-REVIEW.json` |
| P04 | 正式 166 per-case harness：35 條本地真跑、131 條逐條 HOLD/NOT_RUN 映射；166 收據 | P00 | `acceptance/FORMAL-166-TRACEABILITY.tsv/.json`、`acceptance/receipts/`、`acceptance/FORMAL-166-SUMMARY.json` |
| P05 | 12 OPEN_HOLD 逐條證據/typed trigger；分母不縮；dry-run 分帳 | P04 | `acceptance/OPEN-HOLD-DISPOSITIONS-V2.json/.tsv`、`acceptance/DENOMINATOR-RECONCILIATION.json` |
| P06 | 正式 166 失敗件 RCA/修補/重跑到過或真門 HOLD；LOOP 記錄 | P04–P05 | `acceptance/RCA-LOOP-LOG.json`、`acceptance/FAILURE-REPAIR-LOG.json` |
| P07 | 新 additive 骨架批次：24 件（C01–C11，每格 2 件＋C09 2 件）；五欄語意對位 | P00 | `skeleton/NEW-ADDITIVE-SUPPLY-MANIFEST.json`、`skeleton/items/`、`skeleton/quote-spans/` |
| P08 | 新批次 gate、40 類 mutation（24 件 × 40 = 960）、shuffle 96；effective_n/Shannon/覆蓋/能力問題；v3 不變 | P07 | `skeleton/MUTATION-REPORT.json`、`SHUFFLE-REPORT.json`、`SKELETON-DIVERSITY-REPORT-V2.json`、`CAPABILITY-QUESTION-REPORT.json` |
| P09 | 卡18九門證據欄更新形狀＋watcher 確定性觸發事件清單；不吃門定義 | P03–P08 | `card18/CARD18-NINE-GATE-EVIDENCE-WRITEBACK.json/.md`、`card18/WATCHER-TRIGGER-EVENTS.json/.md`、`card18/DETERMINISTIC-CHECK-RECEIPT.json` |
| P10 | 第二席 whole-delivery fresh-context 複核；假綠/超標專項掃描；blocking RCA 修到 0 | P03–P09 | `second-seat/FINAL-VERDICT.json`、`second-seat/RCA-FIX-LOG.json` |
| P11 | 封存＋readback＋隔離 restore；共用帳 opening/closing append 核銷；HANDOFF/接受卡/EXIT-GATE/成本/殘餘 | P10 | `seal/`、`state/shared-receipt/`、`ledger/`、`HANDOFF.md`、`ACCEPTANCE-CARD.md`、`EXIT-GATE.json` |

## 規則

1. 只寫本 session 目錄與共用收據帳 append；其他全部唯讀。
2. 每個 blocking 用 LOOP：執行→審查/檢查→RCA→修補→回歸→驗收；不得用文件冒充執行。
3. claim ceiling 全程 `TEST_ENV_ONLY`／`DESIGN_ONLY`；任何未過門或未知狀態 fail-closed。
4. G4 以 2/4 起記帳，denominator=4；不得排除式全 MET、不得把 reference-only 寫成 implementation-proven。
5. 166 正式判定與 SUNF 組裝機械切開；不宣稱 SUNF 成立。
6. 新骨架只 additive；不改 v3；骨架下降不宣稱語意品質成立。
