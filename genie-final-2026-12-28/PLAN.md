# PLAN — GENIE-FINAL-CKRS-2026-12-28-01

> 動態 DAG 的原則：O4 對帳若發現缺口，自動加開 targeted retrieval／復現節點，不把靜態清單冒充 DAG；Main 只做唯一寫入與最終裁決，子代理只讀並回傳定位證據。

## P0 — 啟動與不可變封存（IN_PROGRESS）

1. 建立 Goal／Plan／Tasks／Task List。
2. 對研究包現有 137 檔（含 `00_索引.md`）、SWNF `GENIE MAKER_Workspace`、`E12/source`、`E12/資料庫` 做起始快照與 SHA-256（已在 `evidence/`）。
3. 跑 CKRS `version`／`brief`／`jit-init`，保存 plugin identity、OutcomeContract、DAG state。
4. 核實 AES P0 當前檔況（不讀未來狀態、不代為施工）。

## P1 — 獨立複現封存（先於逐主張對帳）

1. 直接從 PC 原件、研究包章節／表格、目前工具版本、檔案清單與可執行檢查提煉 ground facts。
2. 能重跑的才跑（版本、檔案存在、hash、清單計數、schema/TSV 解析、P0 狀態、公開 API 查詢）；不能重跑的明標 `READ_ONLY_SNAPSHOT` 或 `UNVERIFIED`。
3. 產生 `evidence/INDEPENDENT-REPRODUCTION.json` 與 `10_獨立複現報告.md`，封存（hash manifest）。此階段不拿 01–40 的結論分數當事實。

## P2 — 解封逐主張對帳（動態 O4 補核）

1. 以子代理分五條唯讀 lane 覆蓋 01–40，抽取：原始意圖、已定案／待接受／被取代、數值門檻、選型、依賴序、控制面不變量、宣稱分級、風險／反證。
2. 把關鍵主張寫入 `02_逐主張對帳帳本.tsv`：claim_id、來源定位、原句摘要、獨立事實、狀態（CONFIRMED／CONTRADICTED／PARTIAL／UNVERIFIED／SUPERSEDED）、反證、影響、裁決。
3. 以「質疑／不信任」方式主動找反證：查 stale superseded 口徑、來源分母、P0 未結案對施工的影響、宿主層未解、額度物理限制、自建膠水膨脹、零裁決與延遲交付張力、外部來源真偽與日期窗。
4. O4 缺口：對任何未覆蓋維度加開 targeted re-read；不得用單一摘要代替全包覆蓋。

## P3 — 2026-11-01 後外部查證

1. 實查 GitHub／arXiv／官方文件／論壇／教學／專欄／研究；每個 URL 保留檢索日期、HTTP 狀態、日期、可定位引文或摘錄、與本方案交集。
2. 區分 DIRECT_FETCH、SEARCH_SNIPPET_ONLY、UNAVAILABLE、NOT_CONFIGURED；無法驗證者不升格。
3. 檢驗 40／39 所列外部來源是否真實、日期是否落在窗內、是否被過度解讀；列反證與不採納。

## P4 — 雙判定、門檻總表與工單包

1. 判定 A（研究採信）：接受／有條件接受／退回，並列被推翻、待驗、保留與 supersede 清單。
2. 判定 B（施工准入）：GO／CONDITIONAL_GO／NO-GO；依 AES P0 與宿主門、資料分母、驗收可行性分開判定。
3. 產出可證偽門檻總表（分子、分母、判定者、樣本下限、量測時點、失敗動作、資料來源、現況）。
4. 產出第 0 代（P0 結案、E0／提取啟動、紙面定版）與第 1 代（AES 生 MAKER＋首版四件、E12 接入 shadow）施工工單包；研究 only，不含施工授權。

## P5 — 收斂自檢、索引、推送

1. 全量覆蓋檢查：01–40 每個目錄至少一筆來源帳；關鍵檔案直接定位；找不到的明列。
2. CKRS report-audit、ledger-summary、manifest-build／verify；native-plan／subagent 回報入帳。
3. 更新 `00_索引.md` 追加 28 號條目與注意事項（不刪不改 01–40）。
4. 產生交付索引、雜湊 manifest、GitHub commit／push／readback；憑證不落任何產物。
5. 完成後即停，不進入施工。

## 停止條件

- 所有任務 DONE，或任何未達成項有具體 blocker／UNVERIFIED 記錄且不假通過。
- 雙判定與工單包落盤；原 PC 原件與研究包 01–40 hash 未變（索引追加除外）；GitHub 讀回一致。

