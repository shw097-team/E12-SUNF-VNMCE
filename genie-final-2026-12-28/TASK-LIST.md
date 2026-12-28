# TASK LIST — GENIE-FINAL-CKRS-2026-12-28-01

> 狀態口徑：`DONE` 仅代表本任務的檔案交付／證據成立；`PENDING` 不代表失敗。任何無法驗證者標 `UNVERIFIED`，不得寫成 PASS。

## P0 啟動與封存
- [x] T-01 Goal／PLAN／TASKS／TASK-LIST 建立
- [x] T-02 研究包 137 檔＋PC 原件起始 SHA-256 快照
- [ ] T-03 CKRS brief／jit-init／version 收據
- [ ] T-04 AES-P0-RCA-2026-12-27-01 結案狀態核實

## P1 獨立複現（先封存）
- [ ] T-05 可重跑／唯讀快照獨立複現
- [ ] T-06 獨立複現封存

## P2 解封逐主張對帳
- [ ] T-07 Lane A：01–06 原始意圖與大型規劃
- [ ] T-08 Lane B：07–10＋PC 原件
- [ ] T-09 Lane C：11–26 五件接口與選型
- [ ] T-10 Lane D：27–38 全域整合／LAFE／反對
- [ ] T-11 Lane E：39–40 現行口徑
- [ ] T-12 Lane F：AES P0／工具鏈／治理紅線
- [ ] T-13 逐主張對帳帳本
- [ ] T-14 O4 缺口動態補核與反證

## P3 外部查證（2026-11-01 後）
- [ ] T-15 外部來源查證 ledger
- [ ] T-16 39／40 外部引用核實

## P4 判定與工單
- [ ] T-17 可證偽門檻總表
- [ ] T-18 雙判定
- [ ] T-19 第 0 代工單包
- [ ] T-20 第 1 代工單包

## P5 收斂、索引、推送
- [ ] T-21 全量覆蓋與 report-audit
- [ ] T-22 ledger-summary／manifest
- [ ] T-23 更新 00_索引.md
- [ ] T-24 GitHub push／readback
- [ ] T-25 原件不變與最終白話交付
- [ ] T-26 停點與待授權
- [x] T-27 Owner 更新版 40：全自動化 4+1 疊合 GATE 對帳（框架入冊、缺口進 M36／CL-51／Gen0／Gen1）

## 動態補核閘（O4）

若第 1 轮對帳發現：01–40 有未覆蓋資料夾、40 內部對自身 supersede 矛盾、門檻缺 denominator／judge／sample floor、外部來源不在窗內或不可讀，則在 `ckrs/jit-state.json` 記錄 gap，加開 O1b／O3b，不得直接報 COMPLETE。
