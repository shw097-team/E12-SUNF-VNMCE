# TASK LIST — GENIE-FINAL-GEN0-2026-12-28

> 研究／紙面＋唯讀 only。不得施工五件、安裝引擎、接線、真實派工、產生正式帳本效果；不改原件；P0 只核實不修。

## P0 啟動
- [x] G0-00 GOAL／PLAN／TASKS／TASK-LIST
- [x] G0-01 起始快照
- [x] G0-02 CKRS brief／jit-init

## P1 並行
- [x] G0-03 P0 唯讀核實（核實完成；P0 仍 ACTIVE_NOT_CLOSED，不是 P0 結案）
- [x] G0-04 4+1 GATE 可執行 schema＋validator＋正負例
- [x] G0-05 門檻表 vNext（六欄完整＋解互斥）
- [x] G0-06 法位／狀態單一表
- [x] G0-07 E0 唯讀盤點（7,190）＋L1 範圍凍結
- [x] G0-08 紙面全鏈演練（FIXTURE_ONLY 0 effect）

## P2 收斂
- [x] G0-09 缺口逐項對帳銷帳（60 列；處置計數見 TSV）
- [x] G0-10 LOOP／自我 RCA 檢查（2 個實際修正：門檻 checker 路徑 fallback、GATE 校準 floor 200→74；另 canonical/lane 同步與 EXIT 文件補齊）
- [x] G0-15 原工單 G0-03 介面／schema／ownership 紙面定版
- [x] G0-16 原工單 G0-08 AMBP-1 紙面草案（不施工）

## P3 交付
- [x] G0-11 Gen0 出口報告＋sanity＋immutability＋secret scan
- [x] G0-12 CKRS audit／JIT COMPLETE／manifest verify
- [x] G0-13 更新索引與 28 README
- [x] G0-14 GitHub push／readback／原件不變

## 出口判定
- 本次授權範圍：`GEN0_SCOPE_COMPLETE`
- 正式完整 Gen0 出口（原工單 G0）：`CONDITIONAL_HOLD_ON_P0`（P0 未結案＋Owner 一次接受 vNext／4+1 schema／法位表／L1 範圍／G0-03／G0-04b／AMBP-1 未完成）→ 不得報可進 Gen1；Gen1＝`NO_GO_NOW`。
