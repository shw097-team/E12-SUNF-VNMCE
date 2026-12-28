# AMBP-1 紙面草案（第 1 代前：薄 MAKER＋五件薄核介面＋E12 單位契約前置）

> **狀態：`PROPOSED_GEN0_PAPER`｜`PAPER_ONLY`｜`TEST_ENV_ONLY`｜`PENDING_P0_AND_OWNER`**  
> 本檔依 28 號 Gen0 工單 G0-08 產出，**只是草案，不是正式 AMBP-1、不是施工命令、不是條款生效**。  
> 正式 AMBP-1 的前置：① AES P0 真正結案；② Owner 一次接受 Gen0 vNext／4+1 schema／法位表／L1 範圍；③ 完整 Gen0 exit 成立；④ Owner 另一次四段式授權 Gen1。以上目前**均未全部成立**。

## 1. 目的與範圍（紙面）

AMBP-1 是第 1 代（Gen1）施工前的採購／編制包：**MAKER 薄四件＋五件薄核（四新建＋LAFE 第一席）＋E12 單位契約前置＋4+1 GATE 候選前置條款**。本草案只做條款對帳與 trace，不建置、不派工、不寫程式。

| 面向 | 本草案允許寫入的內容 | 明確不包含（留待後續 AMBP 或另授權） |
|---|---|---|
| MAKER | 薄意圖 compiler：A 意圖面＋COMPOSE；`MAKER-ID` 預設非 OS 級 | 不建 OS 級 GENIE ARTIFICIAL runtime；不建第二常駐艦隊 |
| 五件 | PAVE／IOEL／CAME／SPFR 四新建＋LAFE 既有 Codex+AES 第一席；介面依 G0-03 | 不建五套新產品；LAFE 對帳本零擁有；自架服務 0 |
| E12 | `ACC-0` 登記與 4+1 候選前置；不進 `ACC-1` shadow | 不在 Gen1 內開 `ACC-1`；`ACC-2` enforce 留第 2 代且先凍結基線 v1 |
| 帳本 | 只准紙面／隔離 shadow 設計；P0 結案後才可 formal | 不產生正式帳本效果、不寫真收據、不簽章 |
| 自動化 | 逐重分級；不得整體宣稱全自動 | 不宣稱無人值守；宿主三硬測未跑前禁止 |
| 4+1 GATE | 四重全 PASS 只得 +1 進場資格；+1＝A 實驗＋獨立驗收 | 不把 4/4 當最終 PASS；不以 shadow／豁免／Owner 追問繞門 |

## 2. 前置條件（全部成立才可把本草案升為正式 AMBP-1）

| 前置 | 現況（本 Gen0 快照） | 關閉條件 | 證據 |
|---|---|---|---|
| P0 結案（`G0-01`） | **`ACTIVE_NOT_CLOSED`／`BLOCKED_EXTERNAL_P0`** | 雙 signed ACCEPT＋validate `--require-review` exit 0＋封存／推送／readback＋CLOSEOUT | `Gen0/P0-STATUS-READONLY.json`、`.md`；`Gen0/authority/AUTHORITY-STATUS.md` §3 C-11 |
| Owner 一次接受 Gen0 紙面 | **`PENDING_OWNER_ACCEPTANCE`** | 一次接受 55 列 vNext、4+1 schema、法位表、L1 範圍、G0-03 介面、G0-04b 落地前置 | `Gen0/thresholds/THRESHOLD-TABLE-VNEXT.tsv`；`Gen0/authority/GAPS.md` O-01～O-04 |
| 完整 Gen0 exit | **`CONDITIONAL_HOLD_ON_P0`** | 上兩項成立且無未解阻斷 | `Gen0/00_GEN0_EXIT_REPORT.md` |
| Gen1 四段式授權 | **`NO_GO_NOW`** | Owner 另行明示範圍／禁區／驗收／停點 | 本檔第 7 節 |
| 宿主環境硬測（M22） | 未跑 | 無人登入照跑、全鏈零 UAC、Orca 全關照跑 | `THRESHOLD-TABLE-VNEXT.tsv` M22 |

## 3. 條款與可證偽 trace

> 每條格式：條款 → 驗收（可證偽）→ 門檻／來源 → G0 證據。沒有 trace 的條款不得進正式 AMBP-1。

| 條款 | 內容（紙面要求） | 驗收／可證偽 | 門檻 | G0 trace |
|---|---|---|---|---|
| AMBP1-C01 | 首版範圍＝四新建（PAVE/IOEL/CAME/SPFR）＋LAFE 既有第一席；五面介面全列 | 交付物／席次清單與本表一致；多建一套即 FAIL | `SCOPE-01`；M25；C-05 | `Gen0/authority/AUTHORITY-STATUS.md` §3 C-05；`Gen0/03_INTERFACE_SCHEMAS.md` §8–§9 |
| AMBP1-C02 | MAKER 預設薄 compiler（A 意圖面＋COMPOSE），非 OS 級 ARTIFICIAL | 設計／程式無 OS 級 runtime；OS 級需另案書面核准 | `MAKER-ID`；C-04 | 同上；`Gen0/authority/GAPS.md` O-01 |
| AMBP1-C03 | 意圖卡、決策記錄、lease、Grant、ERC 四態依 G0-03 欄位與唯一 writer 實作 | 缺欄／多 writer／未 fail-closed 即 FAIL；正負例全過 | G0-03 全部拒絕碼；M04/M05 | `Gen0/03_INTERFACE_SCHEMAS.md` §2–§7 |
| AMBP1-C04 | 三角色分離：Maker ≠ Checker ≠ Acceptor；Checker fresh context、唯讀、先校準 | fixture 與真跑皆檢查 actor_id／role／model_family；同模型只能 `SAME_MODEL_BOUNDED` | `GATE-CHK`、`GATE-AUTO`；M06/M07 | `Gen0/G0-04b_LANDING-PREREQS.md` §2；`Gen0/paper-drill/PAPER-DRILL-RESULTS.json` |
| AMBP1-C05 | 4+1 GATE：G1–G4 全 PASS 只取 +1 進場資格；+1＝A 實驗＋獨立驗收；+1 敗回 RCA 重走 | validator／真 runner 對四重、+1、UNKNOWN、4/4 直接最終 PASS 等分支全拒 | `GATE-G1..G4`、`GATE-PLUS1`、`M36` | `Gen0/gate/4PLUS1_GATE_SPEC.md`；`Gen0/gate/VALIDATION-RESULTS.json`（22 fixtures） |
| AMBP1-C06 | GATE 逐層自動化分級、不得整體全自動宣稱 | automation profile 每層都有 `automation_level`；整體全自動＝FAIL | `GATE-AUTO` | `Gen0/gate/GAPS-AND-CLOSURE.md` §2；`Gen0/gate/fixtures/negative_automation_overclaim.json` |
| AMBP1-C07 | 門事前登記、禁止看結果調門；事後改門需版本更新＋known-bad 全集重跑 | 有 pre_registration 凍結 digest；事後改門＝FAIL | `GATE-PRE`、`GATE-REG` | `Gen0/gate/4PLUS1_GATE_SPEC.md` §11 |
| AMBP1-C08 | 校準回路：未校準 checker 不得單獨放行；誤放 ≤5% 以 Wilson 95% upper 判；校準 floor 草案 74 | checker 校準紀錄齊、CI 計算正確；未達＝UNKNOWN／不得放行 | `GATE-CHK`、`GATE-CAL` | `Gen0/gate/GAPS-AND-CLOSURE.md` §6；`Gen0/gate/4PLUS1_GATE_SPEC.md` §7 |
| AMBP1-C09 | 保留集：known-bad 與 holdout 分離；交集漏擋 0；holdout 只驗版本不供修 | 漏 1 即 GATE 版本不合格；不可用抽樣冒充全量 | `GATE-BAD`、`GATE-HOLD` | `Gen0/gate/4PLUS1_GATE_SPEC.md` §2、§13.5 |
| AMBP1-C10 | 成本漏斗：逐重成本／殺率入帳；總成本入軌二配額；超限自動降級核心冊先行 | 成本超限未降級＝FAIL；殺率異常檢討有 code | `GATE-COST`、`M12`、`M34` | `Gen0/gate/4PLUS1_GATE_SPEC.md` §9；`Gen0/thresholds/THRESHOLD-TABLE-VNEXT.tsv` |
| AMBP1-C11 | G4 外部研究：搜尋窗／查詢詞事前登記；支持／反證／無錨點三分；來源分級；哲學宗教另冊且不作工程支持或反證 | 缺反證搜尋收據即 FAIL；誤用哲學宗教＝FAIL；無錨點須降級標記 | `GATE-G4`、`GATE-G4C`、`GATE-G4A` | `Gen0/gate/4PLUS1_GATE_SPEC.md` §8 |
| AMBP1-C12 | 記憶（CAME）：未驗收不得共享寫入；as-of／TTL；記憶不得派生權限；SPFR 不存真相 | 記憶 stale／未驗收／共享寫入均拒絕；刪 SPFR 0 真相損失 | `M04/M05`；G0-03 拒絕碼 | `Gen0/03_INTERFACE_SCHEMAS.md` §5、§8；`Gen0/paper-drill/` S3/S9 |
| AMBP1-C13 | 帳本三面：PAVE 語意→AES 實體（P0 後唯一 writer）→IOEL journal；P0 前無正式效果 | 任一正式 ledger 寫入或自稱正式＝FAIL；paper event 必標 `PAPER_LEDGER_PROJECTION_ONLY` | `M26`、`M27`、`M24` | `Gen0/G0-04b_LANDING-PREREQS.md` §1、§3；`Gen0/03_INTERFACE_SCHEMAS.md` §8 |
| AMBP1-C14 | E12 接入只做 `ACC-0` 登記＋4+1 驗證；`ACC-1` 等 Gen1 出口後另授權；`ACC-2` 留第 2 代 | 無 `ACC-1` 實跑或 shadow 偷跑；有則 FAIL | C-03.5；`ACC-0..2` | `Gen0/authority/AUTHORITY-STATUS.md` §3.1 C-03.5 |
| AMBP1-C15 | 門檻表 55 列為唯一可執行表：每列 N/D/J/S/T/F 非空；樣本不足記 UNKNOWN 不記 PASS | machine check PASS；缺欄／點估冒充統計＝FAIL | 全表 55 列 | `Gen0/thresholds/THRESHOLD-TABLE-VNEXT.tsv`；`threshold-validation.json` |
| AMBP1-C16 | 修改邊界：不改原件、不繞 GATE、不把工程決策推回 Owner；僅封閉五類例外可升級 Owner | diff 顯示 0 原件改動；例外只五類；其他一律自動拒絕入帳 | `M35`；C-03.3 | `Gen0/G0-04b_LANDING-PREREQS.md` §5；`Gen0/authority/AUTHORITY-STATUS.md` §3.1 |

## 4. 四重＋1 GATE 前置條款（AMBP-1 內嵌）

1. **候選件前置包**：必須有 candidate_id、冊別／節、來源 sha256＋行號 locator、四層證據、+1 進場目的、衝突清單（未解＝0 或附拒絕碼）、checker 簽署、版本／取代鏈、無錨點宣告（如適用）。缺任一＝`CANDIDATE_PREREQUISITE_MISSING`。
2. **判定者分級**：G1/G2 確定性自動檢查為主＋checker 抽查；G3 結構對位半自動＋異源判定；G4 搜尋／對位自動、判斷半自動；+1 實驗自動執行、獨立驗收判定。逐層標級，不整體宣稱全自動。
3. **四重全過只取 +1 資格**：`FOUR_OF_FOUR_NOT_FINAL_PASS`；UNKNOWN 不得進 +1（`UNKNOWN_BLOCKS_PLUS1`）；+1 未跑（`PLUS1_NOT_RUN`）；+1 失敗無 RCA（`PLUS1_FAILED_RCA`）；自驗收（`PLUS1_SELF_ACCEPT`）全拒。
4. **+1 失敗回解碼軌**：依失敗歸因三類（解碼基礎／實作／外部錨點失效）入帳，回 RCA 修補，重走 4+1 全程；不得只補簽名。
5. **分母**：候選件總數與各冊分母待 E0 凍結（現有 7,190 L0／6,918 L1 IN_SCOPE 候選）；known-bad／holdout 初始集待 Gen1 首次建集；G4 搜尋成本上限待首批實測。

## 5. 五件／角色交付清單（紙面驗收矩陣）

| 件／角色 | Gen1 要交什麼（若之後授權） | 不可做 | 對應條款 |
|---|---|---|---|
| PAVE | INTENT_CARD／DECISION_RECORD／ERC／lease／Grant 判定與 typed refusal 實作 | 不寫實體 ledger、不改記憶 | C03、C04、C13 |
| IOEL | execution journal、attempt／retry／resume、監控備份事件 | 不建第二完成判定、不寫正式 ledger | C03、C13 |
| CAME | 記憶 manifest、寫入閘、as-of／TTL、封存 | 記憶不派生權限、不共享未驗收寫入 | C12 |
| SPFR | 唯讀投影、名牌、Owner 接受／拒絕事件 | 不存真相、不存 token、不簽收 | C12、C16 |
| LAFE | 執行事件、單 Maker＋按需 Checker＋紙面備援 | 對帳本零擁有、自架服務 0 | C01、C04 |
| MAKER | 薄意圖 compiler（A 意圖面＋COMPOSE） | 不建 OS 級 ARTIFICIAL runtime | C02 |
| Acceptor | 非 Maker／Checker 簽收最終判定 | 不自驗收、不冒充 Owner | C04、C05 |

## 6. 未解項（typed；不擋本紙面草案，但全部擋正式 AMBP-1／Gen1）

| ID | 未解項 | 型別 | 現況 | 關閉條件 |
|---|---|---|---|---|
| U-01 | AES P0 未結案 | `BLOCKED_EXTERNAL_P0` | ACTIVE_NOT_CLOSED；UAC 已於 17:14 解除（RESOLVED_OWNER_UAC_APPLIED）；Round7B L2 預審尚未補、R23-SELF-CHECK FAIL／INDEPENDENT_REVIEW_MISSING、無雙 signed ACCEPT／closeout | P0 既有工單完成雙 signed ACCEPT／validate 全綠／封存推送 readback／closeout |
| U-02 | Owner 一次接受 Gen0 紙面 | `PENDING_OWNER_ACCEPTANCE` | 55 列 vNext、4+1 schema、法位表、L1 範圍、G0-03、G0-04b | Owner 整表接受／拒絕；拒絕則 fail-closed |
| U-03 | 宿主三硬測（M22） | `DEFERRED_TO_GEN1` | 未跑 | 提供可重播 log／hash／時間戳 |
| U-04 | 真實 checker 校準／異源模型家族 | `DEFERRED_TO_GEN1` | 無真實樣本；紙面 floor 74 | 建名冊、隔離、校準資料、Wilson CI 達標 |
| U-05 | known-bad／holdout 初始集與各冊分母 | `DEFERRED_TO_GEN1` | 規則已寫死；集合未建 | Gen1 建集、版本化、全集重跑 |
| U-06 | G4 外部搜尋真實收據／成本上限 | `DEFERRED_TO_GEN1` | schema 有；無真實查詢收據 | 事前登記窗與查詢詞；實測成本入軌二配額 |
| U-07 | 正式帳本／enforce／無人值守宣稱 | `NO_GO_NOW` | P0 未結案 | P0 結案＋Gen1 通過＋Owner 另授權 |
| U-08 | Gen1 本身授權 | `NOT_AUTHORIZED` | 本次只授權 Gen0 紙面＋唯讀 E0 | Owner 另行四段式授權 |

## 7. 停點與簽核欄（紙面空白，不代簽）

- 本草案在 Gen0 完成後**立即停止**；不送正式 AMBP-1、不開 Gen1、不產生任何正式效果。
- 正式化需：Owner 書面接受（日期／範圍）＋P0 CLOSEOUT 收據 digest＋Gen0 exit 收據 digest＋Gen1 四段式授權書。
- 未簽核前，本檔只能作紙面 trace 與 Gen1 準備清單，不得被引用為施工或採購依據。

## 8. 來源

- `28_最終研究AES-CKRS_GENIE五件全域整合/workorders/GEN0_施工工單包.md` G0-08、§4、§7。
- `40_升級新版總規劃CKRS/CKRS_E12-SUNF-VNMCE_SWNF-GENIE-MAKER_升級新版總規劃_2026-12-28.md`（57,812B，Owner 2026-12-28 15:00 最終版）§三 4+1 GATE、AMBP 分代段。
- `28_最終研究AES-CKRS_GENIE五件全域整合/Gen0/03_INTERFACE_SCHEMAS.md`、`04_PAPER_FULLCHAIN_DRILL.md`、`G0-04b_LANDING-PREREQS.md`、`02_THRESHOLD_TABLE_VNEXT.tsv`、`01_4PLUS1_GATE_SPEC.md`、`P0-STATUS-READONLY.md`。
- 狀態：`PROPOSED_GEN0_PAPER / PENDING_P0_AND_OWNER`；宣稱上限 `TEST_ENV_ONLY`。
