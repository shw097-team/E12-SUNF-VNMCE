# Ticket 65｜E12-SUNF-VNMCE 殘餘核銷索引（additive-only）

**宣稱上限**：`TEST_ENV_ONLY`；declared `DESIGN_ONLY`；`host_authenticity_verified=false`；`formal_qualification=false`；`production_release=false`；`owner_acceptance=PENDING_OWNER`（照票57原件）。未改既有 repo 檔、未改結案原文、未刪遠端檔、未打 release tag、未 force-push、未重寫歷史。

本索引只新增（additive）兩項 E12 殘餘的處置收據／墓碑；不含任何原樣 email、憑證或個資；未以衍生層摘要冒充正本。

## 1. 票57 去識別衍生版（票63 HOLD 殘餘）

- 新增目錄：`ticket65-e12-ticket57-redacted-derivative-2026-12-30/`（**明標 REDACTED DERIVATIVE／去識別衍生版，非原件位元組**）。
- 原件：`E12-ROUND2-TICKET57-2026-12-29` 封存包（PC 本地，`seal/SEAL-MANIFEST.json` 407 entries，本機 407/407 sha256 核對相符；封存原件唯讀未動）。
- 原件 HOLD 原因：`g4/raw/**` 內含公開 GitHub commit author／聯絡 email（票63 raw regex 記 19 unique；票65 編碼還原重掃另發現 1 個僅 `%40` 形式出現者 → **20 unique／95 處**）。
- 去識別：全部 20 unique email（**noreply／系統 10、Owner 本人 0、他人 6、無法判定 4**）以一致性不透明代號 `REDACTED_EMAIL_NNN` 取代；原件 hash 與 email 對照只留 PC 本地收據，**不上推**；未原樣上推任何 email。
- 分母對平：**407 = 374 未改上推 + 31 已改上推 + 2 扣留**；未改件逐檔與原件 hash 全等；已改件 JSON 解析驗證通過（僅 email→代號）。扣留 2 檔為 `g4/raw/DOI-ACM-MCP-AUTHZ-OA.json`、`g4/raw/DOI-IEEE-DURABLE-OA.json`（`taiwan_national_id` 規則對 OpenAlex concept URI 子字串誤報，判定假命中；審慎扣留不納入公開衍生版，`MANIFEST.json` 列 `WITHHELD`、`derivative_sha256=null`；原件封存未動）。
- 公開 manifest：`ticket65-e12-ticket57-redacted-derivative-2026-12-30/MANIFEST.json`（逐檔路徑、衍生 sha256、bytes、處置 UNCHANGED／MODIFIED／WITHHELD、replacements 數；無原件 hash、無 email 對照）；統計見 `REDACTION-STATS.json`、索引見同目錄 `README.md`。
- 宣稱邊界：**本衍生版不宣稱「407 檔全量」、不宣稱「封存讀回 PASS」**；原件票57 結案面照錄——`PASS 35／FAIL 0／HOLD 117／NOT_RUN 14 = 166`、G4 **2/4**（`all_met=false`、DESIGN_ONLY fallback）、open holds 12/12、second seat blocking 0（same-model bounded）。
- 全量掃描（含壓縮解包／二進位 strings／編碼還原／base64 重掃）：原件真 KEY／憑證命中 0；2 個 `taiwan_national_id` 候選判定假命中（OpenAlex concept URI 子字串，已遮罩）；衍生版 email／憑證／真個資／`taiwan_national_id` 規則候選命中 0（誤報來源 2 檔已扣留）。

## 2. 卡14／卡15 正本定位：UNVERIFIED 墓碑

有界窮舉（2026-12-30，已完成）範圍：`C:\Projects\Agent_Workspace\` 各專案目錄（`E12 & SUNF-VNMCE_Workspace`、`AES_Workspace`、`CMITP_Workspace`；排除 clones／staging／t63／t63-readback／node_modules／.git／restore-drill／sealed-copy 等重複快照面），檔名＋內容檢索 卡14／card14／014／卡十四、卡15／card15／015／卡十五，並檢索 看板／卡面／結案／closeout／2026-12-2x／manifest／acceptance／封存 錨點；`BOARD-STANDING-AUTH-2026-12-29/**` 亦涵蓋。結果：**查無以卡號具名且可對應 manifest 之正本／結案報告／看板卡面錨點**（僅命中票63自身狀態收據 `original-anchor-check.json` 之 `UNVERIFIED_NOT_FOUND` 及無關通用字）。雙錨認證（結案報告或 manifest hash ＋ 卡面檔數／日期／接受紀錄互符）不成立 → 降 **UNVERIFIED**，不重構、不以摘要代原件、不推卡內容。

| 卡 | 判定 | 負責（responsible） | 觸發（trigger） | 墓碑日期 | 檢索範圍摘要 | 消費端 |
|---|---|---|---|---|---|---|
| 卡14 | `UNVERIFIED` | E12-SUNF-VNMCE Owner／卡14 owner（具名者未在已定位證據中） | E12 Owner 提供卡14 具名正本路徑／版本＋相符結案報告或 manifest hash＋看板卡面檔數／日期／接受紀錄，或確認不存在 | 2026-12-30 | 三工作區檔名＋內容有界窮舉（卡14 別名與 closeout/board/manifest 錨點）；無雙錨候選 | 本索引（E12 repo） |
| 卡15 | `UNVERIFIED` | E12-SUNF-VNMCE Owner／卡15 owner（具名者未在已定位證據中） | E12 Owner 提供卡15 具名正本路徑／版本＋相符結案報告或 manifest hash＋看板卡面檔數／日期／接受紀錄，或確認不存在 | 2026-12-30 | 三工作區檔名＋內容有界窮舉（卡15 別名與 closeout/board/manifest 錨點）；無雙錨候選 | 本索引（E12 repo） |

機器可讀墓碑：`TICKET65-TOMBSTONES-2026-12-30.json`。此墓碑不主張卡14/15 內容不存在於世界，只主張在本次有界檢索範圍內未找到可雙錨認證之正本；維持票63 未推結論。
