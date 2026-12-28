# PLAN — GEN1-SWNF-GENIE-MAKER-2026-12-28

## 控制面

- 單一 canonical writer：Main（本 session）；子代理僅寫各自 disjoint 檔案，Main 整合、驗證、封存。
- 編排：JIT＋HARNESS＋LOOP＋動態 DAG；每任務有 acceptance 與 machine check；未收斂先 RCA 再續跑（無輪次上限）。
- 原生多子代理：PAVE、IOEL+CAME、SPFR+LAFE、4+1 GATE、E12+Extraction 並行；MAKER 獨立落
  `GENIE MAKER_Workspace\gen1`。Checker 用 fresh-context 原生子代理，未達校準前標
  `SAME_MODEL_BOUNDED`，不得單獨放行高風險。
- 所有外部效果限本地；不呼叫 UAC；不改 AES_Workspace／原件；推送只推本地 bare remote，不外部發布。

## 分階段

### P0 開工核實與釘版
1. 建立 GOAL／PLAN／TASKS／TASK-LIST、DAG、LOOP state。
2. 唯讀核實 P0 封存（66acb5a、tag v1.1.2-r23-20261227、CLOSEOUT、R-01..R-14、validate 紅照實）。
3. 記錄 installed AES 指紋、P1 起始樹指紋；重跑 Gen0 四收據（gate 22、threshold、authority、E0）。
4. 記錄 Owner 2026-12-28 20:42 一次接受 Gen0 紙面，將接受面映射 `OWNER_FIXED` 入本票帳（不改原件）。

### P1 建置（並行 DAG）
- T1 AMBP-1 正式化與分母凍結。
- T2 宿主門 M22（headless/no-UAC/Orca-off），失敗先 RCA。
- T3 MAKER 薄四件＋10 件 pilot＋SBB 複用。
- T4 PAVE 薄核（意圖卡、見證、ERC 四態、lease 三維、Grant 五路、typed refusal、表格+CEL shadow）。
- T5 IOEL 薄核（journal、attempt/retry/resume、冷啟、HANDOFF）。
- T6 CAME 薄核（manifest、寫入閘、as-of/TTL、FTS5、未驗收不共享、不派生權限）。
- T7 SPFR 薄核（唯讀投影、名牌零權限、刪層零真相損失）。
- T8 LAFE 第一席（名冊、四數、typed 429/熔斷、週池四分、常駐預算）。
- T9 4+1 GATE 真實驗（校準 floor 74、known-bad/holdout、G4 真收據、成本漏斗、+1 執行與獨立驗收）。
- T10 軌二 E12 ACC-0（候選四契約齊、4+1 收據完整、只登記不攔截）。
- T11 軌三基線 v1 候選（6,918 IN_SCOPE 全量登記 schema／處置／完整性門）。
- T12 真實工單生產線全鏈＋假完成注入 ≥10。
- T13 全域殘餘帳、LOOP/RCA、成本（token/牆鐘/work-unit）。

### P2 出口對帳與封存
1. 55 列門檻逐列判定（PASS/FAIL/UNKNOWN，N/D/J/S/T/F 全引）。
2. 60 列缺口銷帳（19 DEFERRED_TO_GEN1 逐項更新）。
3. 五條件對帳＋殘餘四欄位＋到期事件。
4. 封存 manifest → 本地 bare remote push → clone/readback → 還原演練 → P1 delta 重驗。
5. 最終白話報告；停點後不啟動 ACC-1/Gen2。
