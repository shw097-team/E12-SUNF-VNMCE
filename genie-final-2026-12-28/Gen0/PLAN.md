# PLAN — GENIE-FINAL-GEN0-2026-12-28

## 原則
- Main 唯一 canonical writer；子代理唯讀/隔離寫入各自 `lanes/`；Main 合併、驗證、封存。
- 先 goal／PLAN／TASKS／TASK-LIST，再動態並行。
- CKRS 研究鏈：brief → jit-init → JIT 節點（O0–O8；缺口加 O1b/O3b）→ report audit → manifest。
- HARNESS/LOOP：每個產物需有機器可驗收 + 負例；失敗就回到對應節點修正續跑，不設 LOOP 輪次上限；同一根因兩輪重開即寫 RCA 修機制。
- 零裁決預設：所有未涵蓋以 fail-closed + 預設值寫入 vNext；不以 Owner 逐步裁決推進；有 P0 外部阻斷照實回報。

## P0 啟動
1. 建立 GOAL／PLAN／TASKS／TASK-LIST 與目錄。
2. CKRS brief/jit-init（Gen0 run dir `Gen0/ckrs/`）。
3. 起始快照：28 號現況、Gen0 新目錄、PC 原件(E0 以唯讀為主，不改)。

## P1 並行研究（多子代理）
- Lane G0-A：4+1 GATE 可執行 schema＋validator＋正負 fixtures＋驗證收據。
- Lane G0-B：門檻表 vNext（N/D/J/S/T/F 全列，解互斥，產生 TSV/MD/驗證）。
- Lane G0-C：法位／狀態單一表（含所有衝突與 supersede、實作預設）。
- Lane G0-D：E0 唯讀盤點（7,190 項 L0＋L1 scope freeze；唯讀；全量 hash/理由碼）。
- Lane G0-E：紙面全鏈演練（FIXTURE_ONLY、0 effect、Maker≠Checker≠Acceptor）。

## P2 缺口對帳與銷帳
- 對照 28 號 Gen0 工單 G0-01..G0-08、本任務做清單、28 號 M36/CL-51/各門檻衝突：
  逐項建立 `GAP-CLOSURE.tsv`：Gap ID、來源、處理、證據、狀態（CLOSED_IN_GEN0 / DEFERRED_TO_GEN1 / BLOCKED_EXTERNAL_P0 / OUT_OF_SCOPE）。
- P0 核實（唯讀；DONE 僅表「核實完成」，不代表 P0 結案）。
- 如仍有可解缺口 → 修正、重驗、續跑（LOOP）；P0 外部阻塞明標，不假完成。

## P3 收斂、封存、索引、推送
1. 全量檢查 schema 正負例、門檻表每列六欄、E0 7,190 全覆蓋、紙面演練角色分離。
2. CKRS report-audit（Gen0 出口報告）、JIT O8 COMPLETE、manifest verify。
3. 更新 00 索引（追加 Gen0）；更新 28 號 `00_README` 指向 Gen0。
4. GitHub additive commit/push/readback（憑證不落盤）。
5. 完成後即停；Gen1 待 Owner 另行授權。

## 出口判定口徑
- `GEN0_SCOPE_COMPLETE`：本次授權列出的五項交付＋缺口銷帳＋機器驗證全部成立。
- `GEN0_FULL_EXIT`：需再加 G0-01 P0 真正結案、Owner 同意 vNext／四重+1 schema 整表（依原 G0 工單）。若 P0 未結案 → `CONDITIONAL_HOLD_ON_P0`，不得假報正式出口。

