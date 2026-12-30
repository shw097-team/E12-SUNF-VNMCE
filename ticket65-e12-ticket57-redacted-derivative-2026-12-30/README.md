# REDACTED DERIVATIVE — E12-ROUND2-TICKET57-2026-12-29（去識別衍生版，非原件位元組）

> **明標：本目錄是 `E12-ROUND2-TICKET57-2026-12-29` 封存包的 redacted-derivative（去識別衍生版）。**
> **不是逐字節原件（NOT ORIGINAL BYTES），也不是封存包本體。** 原始封存原件留在本機、唯讀未動。
> **本衍生版不宣稱「407 檔全量」、不宣稱「封存讀回 PASS」**；原件封存之讀回／還原結果只屬於原件封存收據，不適用於本衍生版。

## 1. 這是什麼

- 票65（票63 上推殘餘核銷）子件 1 產物：把票57 封存包（407 筆 manifest 清單）做成可公開上推的去識別衍生版，放入 `shw097-team/E12-SUNF-VNMCE` 新目錄 `ticket65-e12-ticket57-redacted-derivative-2026-12-30/`。
- 原件（`E12-ROUND2-TICKET57-2026-12-29`，`seal/SEAL-MANIFEST.json` 407 entries）唯讀不動；`g4/raw/**` 內含公開 GitHub commit author／聯絡 email 等字串，依個資規則原本不得原樣上推。
- 本衍生版將偵測到的**全部 20 個 unique email 字串**（含系統／noreply 形式、第三方個人地址、placeholder／無法判定地址）以一致性不透明代號 `REDACTED_EMAIL_NNN` 取代；**對照表（原 email ↔ 代號）與原件 hash 只留 PC 本地收據，不上推**。
- 沒有原樣上推任何 email；沒有重構缺件；未改動任何原件 bytes。
- 另有 2 個檔案出於審慎**扣留**（不上推，見第 3 節），因 `taiwan_national_id` 規則在其內容中對 OpenAlex concept URI 子字串誤報（已判定假命中）；扣留不影響原件封存。

## 2. 去識別統計（不含內容）

| email 分類（原件 407 筆掃描） | unique 位址數 | 出現次數 | 涉及檔數 |
|---|---:|---:|---:|
| noreply／系統非個人（GitHub no-reply/SSH 形式、Sentry DSN 形式、公開共用日曆） | 10 | 65 | 26 |
| Owner 本人 | 0 | 0 | 0 |
| 他人（第三方公開 commit 作者個人地址） | 6 | 21 | 10 |
| 無法判定（placeholder／測試 fixture 地址） | 4 | 9 | 4 |
| **合計** | **20** | **95** | **31**（去重後檔案聯集） |

說明：

- 票63 HOLD 收據以 raw regex 記 19 個 unique；票65 以編碼還原重掃（percent-decoding）另發現 1 個僅以 `%40` 形式出現的 address（2 處），故全量為 **20 unique／95 處**。
- 四個分類桶全部以一致代號取代（他人與無法判定一律去識別；noreply／系統形式亦不原樣上推，避免猜造 noreply ID 形式）。
- 編碼還原層處理：plain、percent-encoded `%40`、double-encoded `%2540`、HTML entity、`\u0040` unicode escape；另有二進位 strings、base64 解碼重掃、壓縮檔解包（原件 407 檔無壓縮檔）。

## 3. 分母對平

原件 manifest 清單 407 筆，逐筆去向如下（詳見 `MANIFEST.json`）：

| 去向 | 檔數 | 說明 |
|---|---:|---|
| 未改上推（`UNCHANGED`） | 374 | 逐檔與原件位元組全等（hash 相同；本地收據已核） |
| 已改上推（`MODIFIED`） | 31 | 僅 email→代號取代（共 95 處）；JSON 解析驗證通過 |
| 扣留（`WITHHELD`） | 2 | `g4/raw/DOI-ACM-MCP-AUTHZ-OA.json`、`g4/raw/DOI-IEEE-DURABLE-OA.json`：`taiwan_national_id` 規則對 OpenAlex concept URI 子字串誤報（判定假命中），審慎扣留不納入公開衍生版；原件封存未動 |
| **合計** | **407** | 374 + 31 + 2 = 407，對平 |

扣留檔於 `MANIFEST.json` 列 disposition=`WITHHELD`、`derivative_sha256=null`、`replacements=0`，不含衍生 bytes；本機收據保有其原件 hash。

## 4. 目錄與 manifest

- `payload/`：對應清單中未扣留的 405 筆衍生檔（路徑與原件相對路徑相同，置於 `payload/` 之下；其中 `payload/README.md` 是原件清單內的原始 README 衍生副本，與本索引 README 不同）。
- `MANIFEST.json`：**公開版 manifest**，逐檔列 `path`、`repo_path`、`disposition`（`UNCHANGED`／`MODIFIED`／`WITHHELD`）、`derivative_sha256`、`derivative_bytes`、`replacements`（該檔取代處數）。共 407 筆。
- `REDACTION-STATS.json`：去識別與掃描統計（不含 email 內容、不含對照）。
- 本地（不上推）：`ticket57-private-mapping.LOCAL-ONLY.json`（原件 hash、email↔代號對照）、`ticket57-email-classification.json`（分類收據）、`t57-original-full-scan.json`（原件掃描候選）、`e12-staging-scan.json`。

## 5. 原始票57 狀態（照原件，不升級）

- 宣稱上限：`TEST_ENV_ONLY`；declared ceiling：`DESIGN_ONLY`；三件套：`qualified-reference`＋`TEST_ENV_ONLY`＋`non-runtime`；`owner_acceptance=PENDING_OWNER`。
- 正式 166 逐件結果（原件 EXIT-GATE 同框）：**PASS 35／FAIL 0／HOLD 117／NOT_RUN 14 = 166**；open holds 12/12 typed triggers、0 closed。
- G4 補錨：**2/4**（denominator 4、`all_met=false`、`implementation_proven_count=0`；兩件重判維持 `NO_STRONG_ANCHOR_DESIGN_ONLY`）。
- 骨架多樣性：new top 1/24 (4.17%) < 38/115 (33.04%)；mutation 960/960 killed；shuffle 96/96 rejected；`semantic_quality=NOT_CLAIMED`。
- 第二席：`blocking_count=0`、`same_model_bounded=true`、`cross_family_independent=false`。
- 上述數字均為原件結案面照錄，本衍生版**未改結論、未升級宣稱**。

## 6. 掃描與邊界

- 原件全量掃描（407 檔）：email 95 處（20 unique）＋ 2 個 `taiwan_national_id` 規則候選 → 判定**假命中**（來源為 OpenAlex concept URI 子字串，已遮罩不重印完整字串，非身分證字號）。
- 衍生版全量重掃（原始 bytes strings／解碼文字／編碼還原／base64 解碼／archive 解包）：email 命中 **0**、真 KEY／憑證命中 **0**、其他真個資命中 **0**、`taiwan_national_id` 候選 **0**（2 個誤報來源檔已扣留，README／STATS 亦不重印完整字串）。
- 未含真 KEY、商業課程原文、casting names、未去識別個人資料；未含憑證檔內容；未打 release tag；未改寫歷史；本包 additive-only（新增檔案，不覆寫既有路徑）。
- 本衍生版**不是**封存原件，不得引用本目錄宣稱原件封存讀回 PASS 或「407 檔全量」；引用原件結論請回到原封存收據（PC 本地）。
