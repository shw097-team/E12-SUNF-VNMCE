# G0-A Gaps and Closure — 全自動化 4+1 疊合 GATE（紙面）

> **狀態：`PROPOSED_GEN0_PAPER`**  
> 本表只宣稱 Gen0 paper schema／validator／fixtures 已補到可機器驗證的程度；**不宣稱** Owner 已接受、真實 checker 已校準、A 實驗已跑、Gen1 可施工、或任何正式帳本效果。

## 1. 實際驗證結果（非手填）

- 執行指令（預設 suite 模式）：
  - `validate_gate.py`（由系統 Python 3.12.16 執行，`-B` 不寫 bytecode）。
- 執行時間（validator 輸出）：**2026-12-28T09:24:44Z**。
- `VALIDATION-RESULTS.json` 結果：
  - 總 fixtures：**22**（1 正例 + 21 負例）。
  - 正例：`positive_case.json` → **PASS**（0 schema error、0 business violation、0 fail code）。
  - 負例：**21/21 FAIL**，且 **21/21** 實際 fail codes 與 `fixtures/MANIFEST.json` 期望完全一致。
  - Suite：`expectations_matched=22`、`unexpected=0`、`suite_exit_code=0`。
- Schema SHA-256：`d8b14d232616f4f8da81edfaf04257494d1b901643d4e8b15b65ae700d93d1a1`。
- Manifest SHA-256：`7ce5191b50acdcb55cf4db79b0ec8c6400623b9981c54b620482be6f5832ba34`。
- 解讀限制：`suite_exit_code=0` 只表示 validator 的自我測試（正例過、負例按預期被擋、code 對上），**不是**任何真實候選件的 Gate PASS，也不是 4+1 GATE 已證明有效。

## 2. 已補到可執行紙面的項目

| Gap / 工單要求 | 狀態 | 已落盤證據 | 備註 |
|---|---|---|---|
| G0-04a 候選件前置包 schema（ID／冊別／來源 hash+locator／四層證據／+1 目的／checker 簽署／版本取代鏈／衝突／無錨點宣告） | `CLOSED_IN_GEN0_PAPER` | `four_plus_one_gate.schema.json` `$defs.candidate`；`4PLUS1_GATE_SPEC.md` §4 | 缺件 fail-closed → `CANDIDATE_PREREQUISITE_MISSING` |
| G1/G2/G3/G4 逐條 checklist 與 typed fail codes | `CLOSED_IN_GEN0_PAPER` | schema `g1_layer`–`g4_layer`；validator `check_g1_checks`–`check_g4_layer`；spec §5、§12 | 所有檢查欄位與 reason code 對應 |
| +1 進場資格與最終判定介面（四重全過才進 +1；4/4 非最終 PASS；+1 不過 RCA 重走） | `CLOSED_IN_GEN0_PAPER` | schema `plus1`／`verdict`；validator `check_plus1`／`check_verdict`；spec §1、§5.5、§6 | `FOUR_GATES_NOT_ALL_PASS`、`UNKNOWN_BLOCKS_PLUS1`、`FOUR_OF_FOUR_NOT_FINAL_PASS`、`PLUS1_FAILED_RCA` |
| PASS／FAIL／UNKNOWN 與退件／再入場狀態機 | `CLOSED_IN_GEN0_PAPER` | spec §6（九步流程、狀態、轉移、re-entry）；schema `status` enum、`version_chain`、`rca` | UNKNOWN 無超時放行；同因兩輪方法 RCA 寫入規格 |
| 五升級：逐重自動化分級 | `CLOSED_IN_GEN0_PAPER` | schema `automation_profile` + 層級 `automation_level`／`decision_mode`；validator `check_automation`；spec §3 | 只准逐層分級；整體全自動宣稱 → `GATE_AUTOMATION_OVERCLAIM` |
| 五升級：門事前登記 | `CLOSED_IN_GEN0_PAPER` | schema `pre_registration`；validator `check_pre_registration`；spec §11 | 事後改門 → `GATE_POST_HOC_TUNING` |
| 五升級：校準回路（資料模型） | `CLOSED_IN_GEN0_PAPER` | schema `calibration`、`plus1.rca`（含 `calibration_feedback_ref`、`known_bad_entry_ref`）；validator `check_calibration`；spec §7 | 樣本 floor／Wilson CI／未校準不得放行已機器檢查；真實校準數據未得 |
| 五升級：dev/holdout 與保留集 | `CLOSED_IN_GEN0_PAPER` | schema `dev_holdout`；validator `check_dev_holdout`；spec §2、§13.5 | holdout 漏擋 → `GATE_HOLDOUT_MISSED` + `GATE_VERSION_UNQUALIFIED`；known-bad miss 同判不合格 |
| 五升級：成本漏斗（模型＋超限降級） | `CLOSED_IN_GEN0_PAPER` | schema `cost_funnel`；validator `check_cost_funnel`；spec §9、§13.4 | 超配額未降級 → `GATE_COST_OVERFLOW`；殺率異常未檢討有 code |
| 防玩弄三紀律（已知壞例／空洞檢查／異源判定） | `CLOSED_IN_GEN0_PAPER` | schema `known_bad_set`、`emptiness_check_passed`、checker 角色欄；validator 對應規則；spec §2.2 | 壞例漏擋 0、空洞不得 PASS、角色分離 |
| 第四重防挑櫻桃與哲學／宗教另冊 | `CLOSED_IN_GEN0_PAPER` | schema `g4_layer` 的 search window/registration/receipts/sources/grades/philosophy_religion_register；validator G4 規則；spec §8 | 哲學宗教只能是語意溯源；當工程支持或反證 → `G4_PHILO_RELIGION_MISUSED` |
| G4 無錨點降級標記 | `CLOSED_IN_GEN0_PAPER` | schema `anchor_status`、`known_no_anchor_declaration`、mechanism `downgrade`；validator 雙重檢查；spec §2.3、§5.4 | 未宣告／未降級 → `G4_NO_ANCHOR_DOWNGRADE` |
| 抽樣分母／CI 預設草案（誤放 ≤5%） | `PAPER_ONLY_PROPOSED` | spec §7.2–7.3；schema calibration 欄；validator Wilson 95% upper 檢查 | `calibration_n=74`（0 誤放時 Wilson 95% 上界≤5% 的最低樣本）、`checker_audit_n=20`、`known_bad_n=10`、`holdout_n=10`、`cost_kill_anomaly_min_n=20`；fixture 示例用 `n=200,k=2`。均為草案值，**不是 Owner 接受值，也不是實測值** |
| 正負 fixtures | `CLOSED_IN_GEN0_PAPER` | `fixtures/` 22 件 + `MANIFEST.json`；`VALIDATION-RESULTS.json` | 覆蓋 G1/G2/G3/G4 FAIL、缺前置、無錨點、哲學誤用、+1 未跑、+1 FAIL 無 RCA、未校準 checker、holdout/known-bad 漏擋、成本超限、事後改門、全自動宣稱、4/4 直接最終 PASS；另含 unregistered field、UNKNOWN 進 +1、CI／floor、角色分離、自驗收 |
| 可重跑 stdlib validator | `CLOSED_IN_GEN0_PAPER` | `validate_gate.py`（Python 3.12 stdlib；無外部套件） | schema 結構＋業務規則；typed fail codes；fail-closed |

## 3. 仍是 paper-only／尚未真正成立的項目

| Gap ID | 內容 | 狀態 | 為何不能算已證明 | 下一步（需另授權） |
|---|---|---|---|---|
| GAP-A-01 | 真正獨立 checker 與模型家族配置、真實隔離／fresh context 驗證 | `PAPER_ONLY_PROPOSED` | fixtures 只有 synthetic checker IDs／旗標；未部署模型、未驗證隔離 | Gen1 建 checker 名冊、隔離執行、簽署收據、異源模型家族驗收 |
| GAP-A-02 | 真實校準數據與誤放／誤殺地面真值 | `PAPER_ONLY_PROPOSED` | `n=200, k=2` 等全是 synthetic（floor 草案為 `n>=74`）；尚未有 +1 真實結果可校準 | 以首批 +1 結果建立 calibration dataset、重算 Wilson CI、更新 known-bad |
| GAP-A-03 | 真實 known-bad／holdout 題庫與 E0 分母 | `DEFERRED_TO_GEN1`（部分 `BLOCKED_EXTERNAL_P0`） | 10+10 case IDs 是 synthetic；各冊分母待 E0 盤點凍結；實際衝突對未登錄 | G0-D E0 分母凍結（另 lane）＋Gen1 建題庫、版本化、全集回歸 |
| GAP-A-04 | G4 真實外部搜尋、來源分級、反證收據與哲學溯源資料 | `PAPER_ONLY_PROPOSED` | URLs 為 `example.invalid`／synthetic arXiv 字樣；無網路查詢、無真實搜尋收據、無真實來源效度審查 | 需授權的搜尋環境＋事前查詢登記＋真實搜索 receipts／counter disposition |
| GAP-A-05 | 真正 A 實驗場、+1 執行器、獨立 acceptor 與自動降級／re-entry 自動化 | `DEFERRED_TO_GEN1`；Gen1 前置受 `BLOCKED_EXTERNAL_P0` 影響 | 未建 A 實驗場、未跑實驗、未建獨立 acceptor、未接正式帳本或 CEL/lint 執行；P0 未結案 | Gen1 需 Owner 四段式授權＋P0 結案＋宿主三硬測＋4+1 validator 實作 |

## 4. Top 5 缺口（不得假裝已補）

1. **真實 checker／校準數據不存在**：目前只有 schema 與 synthetic calibration 數字；尚未有真正異源 checker、獨立模型家族、fresh context 證據、真實 `n>=74`（fixture 示例 `n=200`）誤放率與 Wilson CI。未校準 checker 一律被 validator 擋，不能把 paper fixture 的 PASS 當成 checker 已可用。
2. **真正 +1 A 實驗場與獨立驗收未成立**：`plus1` 只是介面；沒有真實 A 實驗、oracle、觀測收據或非產出者 acceptor。四重與 +1 的充分條件目前只有紙面邏輯，沒有實證。
3. **holdout／known-bad 與分母仍未凍結**：case IDs、衝突對、各冊概念分母均是 synthetic 或待 E0；holdout 漏擋／known-bad 漏擋規則已可執行，但沒有真實題庫可支撐「漏擋 0」。
4. **G4 真實外部研究證據與反證資料未取得**：搜尋窗、查詢詞、反證收據、來源分級、哲學／宗教另冊的 schema 已補，但沒有真實網路搜尋、真實來源分級或外部效度審查；不能宣稱外部契合已證。
5. **Gen1 實作與 P0／Owner 接受皆未成立**：schema 尚未接進 CEL/lint、正式 ledger、lease、receipt 或 4+1 runner；Owner 未整表接受本 `PROPOSED_GEN0_PAPER` 草案；P0 未結案、宿主三硬測未跑、獨立 checker 未成立。任何「全自動化」或「Gen1 可施工」宣稱都不成立。

## 5. 對 40:L99 自承缺口的對帳

| 40:L99 自承缺口 | G0-A 已補 | 仍缺 |
|---|---|---|
| 各冊分母待 E0 盤點凍結 | schema 已有 `coverage.denominator` 與 fail-closed 檢查 | 真實分母由 E0 另 lane 凍結；本 lane 未改 E0 原件 |
| 已知壞例集初始內容待首批衝突對登記 | schema 有 `known_bad_set`、全量重跑與漏擋即不合格規則；有 10 件 synthetic case IDs | 真實衝突對清單、初始壞例內容與版本 digest |
| 逐重判定自動化表＋CEL/lint 待第 0 代紙面 | 本 lane 已落表（automation_profile）＋validator 對應判定 | CEL/lint 真正執行器、與 AMBP-1／Gen1 runner 接線 |
| G4 搜尋成本上限待首批實測 | schema 有 `search_cost_units`、成本漏斗與軌二配額欄位；validator 檢查算術／超限降級 | 真實搜尋成本上限、實測值與 owner 接受 |

## 6. 未決／待 Owner 一次整表接受（全部標 `PROPOSED_GEN0_PAPER`）

- sample floors：`checker_audit_n=20`、`calibration_n=74`（0 誤放時 Wilson 95% upper≤5% 的最低樣本；示例 n=200,k=2）、`known_bad_n=10`、`holdout_n=10`、`cost_kill_anomaly_min_n=20`、`plus1_acceptance_n=1`。
- 誤放線：`<=5%` 且以 95% Wilson upper bound 檢查；`known_bad_missed=0`、`holdout_missed=0`、`unregistered_entry=0`。
- 成本：軌二配額、超限自動降級為 `DOWNGRADE_TO_CORE_BOOKS_FIRST_LONG_TAIL_QUEUE`；成本單位先以 generic cost units 表示。
- G4 來源分級順序、外部域名集合、2026-11-01 窗、哲學／宗教零工程權重。
- 以上皆不得在未經 Owner 接受前作為正式門檻或正式帳本依據。

## 7. 禁止事項遵守

- 未修改原件或 28 號其他檔案；所有寫入僅在 `Gen0\lanes\G0-A\`。
- 未寫外部路徑、未讀寫憑證、未執行任何 PC 原件程式。
- 未安裝引擎、未施工五件、未接線、未跑真實 A 實驗、未產生正式帳本效果。
- 未宣稱整體全自動；未把 4/4 當最終 PASS；未把紙面 fixture 當真實通過。
