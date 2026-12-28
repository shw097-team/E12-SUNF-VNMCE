# E0 GAPS／限制與待處理（G0-D）

> 本檔只記錄 E0（L0 全量盤點＋L1 範圍凍結提案）的已知限制、待 Owner 接受事項與 delta。不是 E1/E2/E3/E4，也不是 Gen0 exit 宣告。

## 1. 基準對帳

- Owner 起點基準：7,190 items（6,227 files + 963 dirs）。
- 本次 L0 實測：7,190 items（6,227 files + 963 dirs）；file bytes = 761,815,691。
- Delta：items +0、files +0、dirs +0。`matches_baseline=true`。
- **根計數慣例（需 Owner 知悉）**：`資料庫` 是掃描根，本快照不把根自身列入 L0 item，因此 descendant = 7,190 與基準一致。若 Owner 的 7,190 口徑其實含根，則本快照會是 7,191（+1，dirs 963→964）。本交付如實記於 manifest 的 `root_metadata` 與 `totals.items_including_scan_root`，沒有硬套。

## 2. Owner 接受狀態（OPEN）

- L1 `scope_decision/reason_code` 為 **`PROPOSED_GEN0_PAPER` / `SCOPE_FREEZE_CANDIDATE`**，**`PENDING_OWNER_ACCEPTANCE`**；尚未取得 Owner 一次接受，不能當正式門檻或 G0-02/G0-07 已驗收。
- 排除根 `AI教程_1208`（教程／訓練）與納入根 `SWNF資料庫/SWNF`、`SWNF資料庫/SWOF` 是否完全符合 Owner 意圖，仍待 Owner 確認；本次僅按工單指示與路徑凍結提案。
- Gen0 其他出口（G0-01 P0 結案、G0-03..08 等）不在 G0-D/E0 這份交付內，未在此宣稱 PASS。

## 3. 範圍限制（BY DESIGN）

- 沒有做 E1、E2、E3、E4；沒有做 L2 de-dup、概念抽取、衝突裁決、語意分類、向量化或任何正式帳本效果。
- `L1-SCOPE.tsv` 的 `subreason` 只是**結構桶**（partition 的第一層路徑/根），不是 vendor/generated/cache 等更深分類；也未做任何內容語意判定。
- `.py`、`.pyc`、`.whl`、`.zip`、`.json` 等檔案在 L0 只被讀 raw bytes 做 SHA-256，**沒有被執行、import、解壓、parse 或做語意閱讀**；DB 內程式執行次數 0。
- 沒有修改任何原件；唯一寫入是本 lane 目錄。沒有網路、沒有安裝、沒有派工。

## 4. 完整性與長路徑

- 使用 `os.scandir` + Win32 extended path `\\?\`（`\\?\C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\資料庫`），沒有 follow symlink/reparse point。
- 最長相對路徑：367 chars；>240 chars：278 項；>260 chars：89 項；>300 chars：9 項；>320 chars：6 項；全部有 L0 記錄。
- OSError / hash / integrity error：0。所有檔案 SHA-256 皆由 stdlib hashlib 對 raw bytes 以 1048576 bytes buffer 計算；若檔案在雜湊前後 size/mtime 變動會 fail-closed 記 ERROR（本次 0）。
- 快照是「本次掃描時的 metadata + bytes hash」，不是檔案系統 VSS 快照；掃描完成後原件仍可能被其他程序改動。若之後重跑，請以新 manifest 為準。`--validate-only` 只重讀已寫出的交付檔，不會重新 hash 原件。
- Reparse point / symlink：本次 0 個（若未來出現，腳本會 fail-closed 標 ERROR 且不跟隨）。

## 5. 憑證／敏感資料保護

- 檔案名稱先經過 credential-like 名稱防護（`.env`、私鑰、keystore、credential/secret/password/token.json/auth.json 等模式）；本次命中 0 個。
- 沒有列印、儲存或開啟任何憑證路徑；若未來命中，腳本不開檔、不 hash、路徑會以 redacted 佔位並記 ERROR。
- 此防護僅為**檔名啟發式**，非內容掃描（本任務禁止讀內容語意）。所有 6,227 個一般檔案仍依要求在 raw bytes 層計算完整性 SHA-256。

## 6. 伴隨根（不計入 7,190 分母）

- `source`：66 files / 11 dirs / 43,448,566 bytes（期望 66 files；delta +0）。
- `GENIE MAKER_Workspace`：28 files / 5 dirs / 2,283,239 bytes（期望 28 files；delta +0）。
- 合計 94 files / 16 dirs / 45,731,805 bytes；errors 0；**不納入** DB L0 的 7,190 分母。
- **路徑別名**：工作根下沒有名為 `E12` 的子目錄（實測 `literal_E12_directory_exists=false`）。工單 G0-02 硬門與工單第 27 行所稱 `E12 & SUNF-VNMCE_Workspace\SWNF_Workspace\GENIE MAKER_Workspace` 指向 workspace root 直下的 `SWNF_Workspace\GENIE MAKER_Workspace`；`E12\source` 同理解析為 workspace root 直下的 `source`。本交付的 `COMPANION-ROOTS.json` 明確記錄 requested alias 與 actual resolved path；若 Owner 意指另一個字面 `E12` 目錄，需另行提供路徑。

## 7. 驗證與未決

- `E0-VALIDATION.json` 為本腳本對已寫出交付檔的實際重讀檢查（L0 行數=manifest totals、L1 行數=L0、每列 decision/reason 非空、無 error、伴隨根檔數與 hash 格式檢查等）；這不是獨立第三方 checker 簽核。
- 尚未有獨立 checker / Owner 接受簽收；若要求獨立驗收，需 Owner 另行授權在另一 lane 重跑 `scan_e0.py --validate-only` 或重新掃描。
- 本交付只到 L1 範圍凍結候選；任何 L2 去重、E1–E4、內容抽樣、hash collision 更深分析均未執行。
