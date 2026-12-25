# PLAN｜AMBP Compilation Admission

**Goal**：`G-E12-SUNF-AMBP-ADMISSION-20261225`  
**Mission**：`ambp-compilation-admission-20261225`  
**Plan**：`P-AMBP-COMPILATION-ADMISSION-R1`  
**Authority**：Owner direct explicit instruction（2026-12-25）

| Task | 內容 | 狀態 |
|---|---|---|
| A01 | 讀取 Owner 授權、鎖定 v4/v2 受審 bytes 與 fresh review v3 | DONE |
| A02 | 執行升格／位置稽核，確認已過審項目是否已在本地指定資料夾、main、root MANIFEST | DONE |
| A03 | 重跑 23 tests／47 mutations／19 checks／secret scan，保存證據 | DONE |
| A04 | 建立 Owner authorization、promotion audit 與 admission verifier | DONE |
| A05 | 以 credential 非 force fast-forward push 至 main 並完成 remote/final readback | DONE |
| A06 | 重構 repo 首頁 README 與建立/升級 AGENTS.md | DONE |
| A07 | 完成本地工程衛生整理（移除空 tmp、確認無 cache/憑證/錯置） | DONE |
| A08 | 產出完整 CLOSEOUT、HANDOFF 與主 MANIFEST 更新 | DONE |

## 範圍邊界

本 Plan 只處理「Owner 授權准入 AMBP 編製」、發布、repo 入口重構、升格稽核、工程衛生與結案移交；不授予正式產品 qualification、production release、RUNTIME_EFFECT 或第二 authority。
