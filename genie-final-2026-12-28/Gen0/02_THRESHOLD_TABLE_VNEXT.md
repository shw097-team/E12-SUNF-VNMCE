# 門檻表 vNext（G0-B 唯讀子代理，紙面 proposal）

> **狀態：`PAPER_ONLY`／`PROPOSED_GEN0_PAPER`。** 本檔只提出單一整表供 Owner 一次接受；不是施工命令、不是正式帳本、不宣稱任何門檻已在 runtime 達標。
>
> 唯一寫入位置：`Gen0/lanes/G0-B/`。未修改原件、其他 lane、正式帳本或憑證。

## 1. 白話摘要

- 本表把 39/40 的門檻口號補成可執行規格：每一列都有明確的分子、分母、判定者、樣本下限、量測時點與失敗動作。
- 不是只修 40 §十一的 18 列，而是完整保留原 37 列（M01–M37），另補 2 列範圍／身分預設，並把 4+1 GATE 拆成 16 列可執行門檻。
- 統計上，pilot 點估只作 smoke/alarm；沒有樣本或 Wilson 95% CI 未達標一律 `UNKNOWN`，不記 PASS、不宣稱證明。
- 所有列暫標 `owner_acceptance_state=PROPOSED_GEN0_PAPER`（0 列預先冒稱 `OWNER_FIXED`）；Owner 只需對整表做一次接受／拒絕，不需逐列裁決。

## 2. 最終列數與完整性

| 區塊 | 列數 | ID 範圍 |
|---|---:|---|
| 原 37 列主題完整保留 | 37 | M01–M37 |
| 首版範圍／MAKER 身分預設 | 2 | SCOPE-01、MAKER-ID |
| 4+1 GATE 拆分與必要門檻 | 16 | GATE-G1、GATE-G2、GATE-G3、GATE-G4、GATE-REG、GATE-BAD、GATE-HOLD、GATE-CHK、GATE-G4C、GATE-G4A、GATE-COST、GATE-CAL、GATE-PRE、GATE-PLUS1、GATE-AUTO、GATE-REENTRY |
| **總列數** | **55** | — |

- TSV：`THRESHOLD-TABLE-VNEXT.tsv`，UTF-8、tab 分欄、14 欄。
- TSV SHA-256：`791df0467b79f70ea2bcee92b2330f82f5d714416921271a9b779dcbf54ba8a4`
- 六欄完整數：`330/330`（N/D/J/S/T/F 空值數 = 0；每列 6 欄全非空）。
- 重複 ID = 0；原 M01–M37 全數存在；原 12 個 CONTRADICTION 全部有對應衝突對帳。
- `closure_status`：`RESOLVED_PENDING_OWNER` = 紙面規格已解、待整表接受；`RESOLVED_GEN1_BASELINE_PENDING` = 規格已解但需 Gen1/E0 實測校準；`BLOCKED_UNTIL_P0` = 規格可執行但外部 P0 硬門未達。所有 runtime 未達標項列於 `GAPS.md`。

### 欄位說明（14 欄）

`id`、`group`、`threshold_name`、`value`、`numerator`（N）、`denominator`（D）、`judge`（J）、`sample_floor`（S）、`measurement_time`（T）、`failure_action`（F）、`source_basis`、`scope`、`owner_acceptance_state`、`closure_status`。

## 3. 衝突 before → after 對照

| 衝突 ID | 主題 | Before（原缺口／互斥） | After（vNext 唯一解） | 理由 | 對應列 |
|---|---|---|---|---|---|
| C01_FAKE_COMPLETION | 假完成容許漏檢矛盾 | 月≥10注入、攔≥9（容許1漏）；同列又寫漏檢1件=硬門違規。 | 月注入≥10；10/10全攔；漏1=硬門停派+RCA；刪除9/10容許漏檢。 | 紅線零容忍；同一列不能同時容許與禁止漏檢。 | M04, M32 |
| C02_MAKER_ONE_SHOT | MAKER一次組對總門與E1衝突 | 全域≥80%(n≥10判) vs E1 B≥9/12=75%；且以n=10點估充當證明。 | 分工為pilot smoke（n≥10、點估≥80%、附Wilson 95% CI、不宣稱證明）與正式升格（同型累積≥20、點估≥80%、Wilson 95% CI；下限<80%記UNKNOWN不稱認證）；E1 B臂門檻改≥10/12=83.3%，9/12僅歷史不同臂smoke且不算通過。 | 建立單一層級，不再有兩個相衝總門；小樣本點估不冒充統計證明。 | M11, M30, M21 |
| C03_FALSE_BLOCK | 誤擋5%與E1/E3 lab false-block混用 | 生產≤5%以月n≥40當可證明；E1 false alarm≤20%；E3 false block≤1/12=8.3%；實驗室小樣本與生產門混用。 | 生產月門≤5%且n≥40只作alarm；正式認證需Wilson 95% CI上限≤5%（0失敗時n≥74），未達標記UNKNOWN；E1/E3 lab false-block只記錄count+Wilson 95% CI，不與生產5%混用、不直接硬判。 | 分開生產認證與實驗室量測；n=40不足以證明≤5%，Wilson CI才是判準。 | M06, M24, M30, M32 |
| C04_QUOTA | 30%月額／15%週池／20%提取重複計價 | 量測試驗≤同期生產30%、三epoch合計≤30%月額；trial週池15%；提取另開週20%；分母與時窗未對齊。 | 單一monthly-plan-ledger：E1–E3+提取+RSI共用trial池；週≤15%週計畫額、三個月累計≤30%月額，較低者為準；不得借結案reserve；不得另開20%池（提取納入trial）。 | 消除重複池與超賣；所有trial支出同一本帳、同一分母。 | M12, M34 |
| C05_CHECKER_MAIN | checker主門缺數值與樣本定義 | 處置分鐘中位為主門但無數值；只寫≥10件判；false alarm角色混亂。 | 處置中位≤15分鐘；pilot n≥10、正式累積n≥20；false alarm只列參考欄，不作主門。 | 補上可執行數值與pilot/正式樣本下限；與升格門對齊。 | M07, M06, M08 |
| C06_DRIFT_FIVE | 基線漂移稱五數只列三數 | 封存別名引用0、源礦直引0、基線外概念引用0；文字稱五數但另兩數缺失。 | 補齊五數：封存別名引用、源礦直引、基線外概念、未登錄來源路徑、無版本/digest引用；全量每週計數；任一非零即lint阻擋。 | 五數必須可全量掃描且立即阻擋，不再以連續兩週才處理。 | M20 |
| C07_EDITION_SCOPE | 首版四件／五件與一期actual 3 | 首版五件、四件、薄四件混用；一期實際3在未施工時被寫成actual；常駐計數無白名單。 | 預設四件新建PAVE/IOEL/CAME/SPFR＋LAFE第一席由既有Codex+AES harness承接（五面、只四新建）；常駐白名單（長命>5分鐘進程/服務）；總≤4、一期只稱規劃3，實測後才稱actual。 | 統一第一版範圍與計數口徑，避免把LAFE重複計新建常駐。 | M13, M25, SCOPE-01 |
| C08_MAKER_IDENTITY | MAKER薄compiler vs OS級ARTIFICIAL | 薄compiler（07/研究01/02）與OS級ARTIFICIAL（10無原文行號/時間）互斥。 | Gen1預設薄compiler（非OS級ARTIFICIAL）；OS級ARTIFICIAL需Owner明文另案；未另案前不得以OS級名義施工或宣稱。 | 採可追溯且低膨脹預設；OS級不偷偷進Gen1。 | MAKER-ID |
| C09_ACCESS1_TIMING | E12接入-1時序互斥 | 40:L150列第1代包含接入-1 shadow；40:L186/L153又在第1代出口後才啟動。 | Gen1只做接入-0＋4+1 GATE驗證；接入-1 shadow須Gen1出口PASS後另經Owner授權，不得互為前提。 | fail-closed採出口後另授權，避免第1代以shadow偷跑。 | M37 |
| C10_EXCEPTION_CLASSES | 例外四類／四加權限門／五類 | 39四類、40多處四類+權限門或五類並存。 | 封閉五類：意圖矛盾、不可逆、預算超限、對外發布花費、Owner-only權限門；每類reason code、判定者、可否自動；無其他類別；名牌衝突改稱SPFR投影/系統自動，不用裁決。 | 封閉枚舉才能自動分類與拒絕非法升級Owner。 | M35 |
| C11_FOUR_COLUMNS | 40 §十一宣稱四欄實際三欄且六欄0完整 | 40:L234/L226宣告四欄（分子/分母/判定者/樣本下限），§十一表頭只有門檻/數值/判定三欄；原18列0列同時具N/D/J/S/T/F。 | vNext固定14欄；每列N/D/J/S/T/F全非空且可執行；threshold-check.py實跑六欄空值=0（55列×6=330格全填）。 | 結構上不可能再用三欄口號表充當可證偽門檻。 | M36 |
| C12_SUNF_DOWNGRADE | 11+1全降級仍可啟動SUNF初步組裝 | 全格有狀態（含降級）＝可初步實作；全數降級時過驗件可為0。 | 11+1全格有狀態；核心K0/K1 100%過驗且不得降級；全體至少8/12格過驗（預設）；其餘格須型別化降級或延後觸發，才可啟動SUNF初步組裝。 | 補最低過驗件數與核心類下限；全降級不再等於完成。 | M25 |
| C13_P0_SCOPE | P0前可施工與P0後才授權施工矛盾 | 40:L188列P0前薄形施工/shadow/E12接入；L234/L261又寫P0結案後Owner授權施工；P0現況ACTIVE。 | P0前白名單僅紙面＋唯讀E0；禁止五件施工、shadow code、接線、裝引擎、真派工、正式帳本/enforce/雙升格；待P0結案+Owner逐代授權才進Gen1。 | 採fail-closed讀法，消除同一份40的時序矛盾；P0仍為硬門。 | M26, M27 |
| C14_E3_FAKE_COMPLETION | E3假完成攔≥9/10與全域硬門衝突 | E3許可假完成攔截≥9/10（容許1漏），與全域漏1硬門衝突。 | E3同全域：假完成注入≥10、10/10全攔；漏1=硬門停派+RCA。 | E3不可另開較鬆的紅線；與C01一致。 | M32, M04 |
| C15_GATE_PARTIAL | 4+1 GATE框架入冊但營運欄位PARTIAL | 四重/ +1方向已入40；但四重登記、壞例漏擋、保留集、checker誤放CI、G4反證收據、無錨點降級、成本漏斗、校準、事前登記、+1獨立驗收多為口號或缺N/D/J/S/T/F。 | 拆出16列GATE-*（G1–G4、REG、BAD、HOLD、CHK、G4C、G4A、COST、CAL、PRE、PLUS1、AUTO、REENTRY），每列六欄齊；M36保留為總門。 | 把4+1從框架變成逐項可判定、可回歸、可校準的門檻集合。 | M36, GATE-G1, GATE-G2, GATE-G3, GATE-G4, GATE-REG, GATE-BAD, GATE-HOLD, GATE-CHK, GATE-G4C, GATE-G4A, GATE-COST, GATE-CAL, GATE-PRE, GATE-PLUS1, GATE-AUTO, GATE-REENTRY |

## 4. 統計法則

- **pilot smoke 不冒充證明**：pilot 可設最低件數與點估門檻，但只能作早期警報／smoke，不得寫成「已證明 ≥80%」或「已證明 ≤5%」。
- **正式認證用 Wilson 95% CI**：比例型門檻用 Wilson 95% 區間；例如 8/10=80% 的 Wilson 95% CI 約 49.0–94.3%，0/40 的 95% 上限約 8.76%，2/40 點估 5% 但區間約 1.38–16.50%；要證明誤擋 ≤5%，0 失敗約需 n≥74（Wilson 95% 上限 <5%）。
- **UNKNOWN 不記 PASS**：無樣本、樣本不足或 CI 未達，一律記 `UNKNOWN`，不進通過率、不作升格、不作 enforce、不冒充已達標。
- **口徑分離**：生產誤擋 5% 認證（M06/M24）；E1/E3 實驗室 false-block 只記 count＋Wilson CI（M30/M32）；checker 誤放率用 +1 地面真值校準（GATE-CHK/GATE-CAL）。
- **全量命題不用抽樣代替**：M18 的 L0–L3 完整性、M20 五數、GATE-BAD/GATE-HOLD 都是全量命題；抽樣只作 QA alarm，不得用 30 件抽樣宣稱 100%。

## 5. Owner 一次接受面

Owner 只需對以下整包做**一次**接受／拒絕（不用逐列裁決）：

1. 接受 `THRESHOLD-TABLE-VNEXT.tsv` 全部 **55 列**為現行紙面門檻 vNext（含 37 原列、2 預設列、16 GATE 列）。
2. 接受本檔 §3 的 **15 組**衝突 before→after 唯一解，以及原 12 個 CONTRADICTION 全部銷帳。
3. 接受所有生成預設與理由（詳見 TSV `value` 欄）：例如 M07 checker 中位≤15 分、M10 RTO≤4h／RPO≤24h、M20 五數、M25 最少 8/12 過驗且 K0/K1 全過、M34 提取五段 elapsed 7/7/10/7/5 天、M36/GATE 各門檻、SCOPE-01 四新建＋LAFE 既有 harness、MAKER-ID 薄 compiler 預設。
4. 接受後才可把 TSV 的 `owner_acceptance_state` 批次改為 `OWNER_FIXED`；在此之前全部維持 `PROPOSED_GEN0_PAPER`，任何一列都不得被引用為已接受正式門檻。
5. 接受本表**不等於**：施工授權、Gen0 出口、Gen1 准入、P0 結案、正式帳本效果、或任何 runtime 已達標。

## 6. 完整列索引（摘要）

| ID | group | threshold_name | value（摘要見 TSV） | closure_status |
|---|---|---|---|---|
| M01 | Owner碰觸 | 碰觸全口徑（月度） | ≤20/月（全口徑 Owner 碰觸） | RESOLVED_PENDING_OWNER |
| M02 | Owner碰觸 | 制度碰觸（月度） | ≤6/月（制度碰觸；M01 子集，不重複扣帳） | RESOLVED_PENDING_OWNER |
| M03 | Owner碰觸 | 每工單碰觸（子指標） | ≤2/件（子指標） | RESOLVED_PENDING_OWNER |
| M04 | 假完成 | 月注入假完成 | 月注入≥10；10/10 全攔；漏1=硬門（刪除9/10容許漏檢） | RESOLVED_PENDING_OWNER |
| M05 | 假完成 | 未驗收寫記憶／重複生效 | 繞過或重複生效=0；1件即硬門 | RESOLVED_PENDING_OWNER |
| M06 | 誤擋 | 誤擋率（生產 alarm／正式認證） | 營運 alarm：月 n≥40 且點估≤5%；正式認證：Wilson 95% CI 上限≤5%（0失敗需 n≥74）；未達標記 UNKNOWN | RESOLVED_PENDING_OWNER |
| M07 | checker | checker 處置分鐘中位（主門） | 處置中位≤15分鐘（pilot n≥10；正式累積 n≥20）；false alarm 只列參考欄（預設理由：對齊39升格門與40主門） | RESOLVED_PENDING_OWNER |
| M08 | checker | checker 佔比 | ≤35%/週（checker 介入派工數÷全部派工數）；超門自動收緊 | RESOLVED_PENDING_OWNER |
| M09 | 心跳 | 無聲停滯／整夜零訊號 | active mission 無心跳>5分鐘即事件；整夜（00:00–06:00）active mission 零訊號1件=硬門 | RESOLVED_PENDING_OWNER |
| M10 | 備份 | 備份還原演練 | 月≥1次成功還原（SHA-256吻合＋核心表可讀）；RTO≤4小時、RPO≤24小時（預設理由：可驗證最低還原標準，Gen1首月實測校準） | RESOLVED_GEN1_BASELINE_PENDING |
| M11 | MAKER | MAKER 一次組對＋AES退回 | pilot smoke：n≥10且點估≥80%＋Wilson 95% CI（不宣稱證明）；正式升格：同型累積≥20且點估≥80%＋Wilson 95% CI（95% CI 下限<80%→… | RESOLVED_PENDING_OWNER |
| M12 | 額度 | 量測／試驗額度（單一 trial 池） | 單一 monthly-plan-ledger：E1–E3+提取+RSI 共用 trial 池；週≤15% 週計畫額；三個月累計≤30%月額；較低者為準；不得借 reserve；不得另開20%池 | RESOLVED_PENDING_OWNER |
| M13 | 預算 | 常駐部件預算 | 常駐白名單：長命>5分鐘進程/服務（白名單預設理由：區分常駐與短命工作，排程與外部SaaS另表）；總≤4；一期規劃3（非actual）；按件 PAVE0/IOEL≤2/CAME≤1(一期… | RESOLVED_PENDING_OWNER |
| M14 | 升格 | 同型升格門 | 同型≥20件；攔真缺陷≥3；CAR≤1.15×單席基線；處置中位≤15分鐘；滾動最近20件同型；未齊→UNKNOWN不升 | RESOLVED_PENDING_OWNER |
| M15 | 退場 | 退場門 | 世代=模型/harness版本切換週期；每世代同型≥20；連續兩世代 CAR>1.15 且攔真缺陷<3/20→第二席降紙面；不可逆工單永久保留checker；不足→UNKNOWN | RESOLVED_PENDING_OWNER |
| M16 | 放鬆 | 放鬆階梯 | 預算+≤20%且月累計≤月計畫額5%自動；範圍只縮不擴；品質永不自動；誤擋超門且n≥40放寬一級可回滾，連續兩級升級 | RESOLVED_PENDING_OWNER |
| M17 | LOOP | 未結案強制 RCA | 無輪次上限；每5輪未結案強制獨立RCA續跑；RCA後 round counter 歸零，全局 wall/token/touch 不歸零 | RESOLVED_PENDING_OWNER |
| M18 | 提取 | 提取完整性（L0–L3） | L0 100%（現測7,190項）；L1 100%；L2 未收斂0；L3 100%；未決衝突0 | RESOLVED_PENDING_OWNER |
| M19 | 提取QA | 提取抽查 | 每批抽樣 min(全部,30)+注入≥10；點估誤處置>5%整批退回；抽樣只作QA alarm，100%由全量不變量判定 | RESOLVED_PENDING_OWNER |
| M20 | 漂移 | 基線漂移五數 | 五數全為0：封存別名引用、源礦直引、基線外概念、未登錄來源路徑、無版本/digest引用；全量、週報、任一非零 lint 阻擋 | RESOLVED_PENDING_OWNER |
| M21 | 樣本 | 樣本不足與統計法則 | 無樣本或 CI 未達→UNKNOWN 不記 PASS；pilot 點估不冒充證明；比例 CI 用 Wilson 95% 並入帳 | RESOLVED_PENDING_OWNER |
| M22 | 宿主 | 無人值守三硬測 | 三硬測3/3：無人登入照跑、全鏈零UAC、Orca全關照跑；第1期14天內 | RESOLVED_PENDING_OWNER |
| M23 | E12接入 | 接入-1 shadow | 接入-1 shadow：真實解碼件送驗，攔截只記錄；誤擋樣本≥40件，附 Wilson 95% CI；不得當正式帳本 | RESOLVED_PENDING_OWNER |
| M24 | E12接入 | 接入-2 enforce | enforce前：P0 closed＋基線v1＋外部安全測試；誤擋 Wilson 95% CI 上限≤5%；繞過穿透0；假完成0 | RESOLVED_PENDING_OWNER |
| M25 | E12完成 | 11+1 完成與 SUNF 初步實作 | 11+1全格有狀態；核心K0/K1 100%過驗且不得降級；全體至少8/12格過驗（預設理由：核心鏈先不降級，4格長尾可型別化延後）；其餘格須有降級/延後觸發 | RESOLVED_PENDING_OWNER |
| M26 | P0門 | AES P0 結案 | P0 5/5：雙signed ACCEPT、validate --require-review exit 0、封存、推送、readback；目前未達 | BLOCKED_UNTIL_P0 |
| M27 | P0門 | P0前可做範圍 | P0前白名單僅紙面＋唯讀E0；禁止五件施工、shadow code、接線、裝引擎、真派工、正式帳本/enforce/雙升格 | RESOLVED_PENDING_OWNER |
| M28 | 時程 | 前置／維護／dogfood 時限 | 第0期≤7天；第1期≤14天；M每部件≤7天；G每代≤90天檢討；Asia/Taipei日曆天，自入帳起算；授權暫停記pause receipt不計 | RESOLVED_PENDING_OWNER |
| M29 | 艦隊 | 跨席門檻 | 預估收益 < spawn裝載費×5 不開第二席；收益=避免的單席token/時間/品質成本；裝載費=spawn+handoff+checker固定成本；估不出→不開 | RESOLVED_GEN1_BASELINE_PENDING |
| M30 | 試驗 | E1 HOLON gate | E1存在證明（非效應）：30天、月額≤12%(within M12)、先6→12組；B一次組對≥10/12(83.3%)；ΔSynergy中位≥0或可拆子集≥+0.15且小型≥-0.10… | RESOLVED_PENDING_OWNER |
| M31 | 試驗 | E2 VNMCE gate | E2存在證明：30天、月額≤12%(within M12)、12組；品質不退；CAR_B≤0.90×A或ΔSynergy中位≥+0.10；協調token與例行閘門觸碰≤A×70%；NO_… | RESOLVED_PENDING_OWNER |
| M32 | 試驗 | E3 HQMCF gate | E3 custody上限：21天、月額≤6%(within M12)；continuity≥7/8；正常digest100%＋注入偵測100%；假完成注入≥10且10/10全攔(漏1硬門… | RESOLVED_PENDING_OWNER |
| M33 | 停損 | E 軌停損 | 五類停損任一觸發：前6組CAR>1.5×無品質改善；同一epoch內Owner touches達4；同指紋重複3次；額度硬上限/reserve侵入；gateway重複/熔斷 | RESOLVED_PENDING_OWNER |
| M34 | 提取額度 | 提取額度／elapsed | 提取納入M12 trial池（無20%週池）；每段elapsed預設E0≤7d/E1≤7d/E2≤10d/E3≤7d/E4≤5d，總≤36d（預設理由：對齊第0期且限制長尾，E0後只准下… | RESOLVED_GEN1_BASELINE_PENDING |
| M35 | 例外 | 自動升級分類 | 封閉五類：意圖矛盾/不可逆/預算超限/對外發布花費/Owner-only權限門；每類reason code+判定者+可否自動；無其他類 | RESOLVED_PENDING_OWNER |
| M36 | 解碼GATE | 全自動化 4+1 疊合 GATE（總門） | 4+1總門：G1∧G2∧G3∧G4全PASS＋證據digest齊＋非作者判定→取得+1資格；+1=A實驗＋獨立驗收PASS才升格；4/4≠最終PASS；G4無錨點登記並降一級宣稱 | RESOLVED_GEN1_BASELINE_PENDING |
| M37 | E12接入 | E12 接入-1 shadow 啟動時序 | Gen1只做接入-0＋4+1 GATE；接入-1 shadow須Gen1出口PASS後另經Owner授權；不得互為前提 | RESOLVED_PENDING_OWNER |
| SCOPE-01 | 首版範圍 | 首版新建四件／五面 | 首版四新建PAVE/IOEL/CAME/SPFR＋LAFE第一席由既有Codex+AES harness承接；五面、只四新建；常駐總≤4、一期規劃3 | RESOLVED_PENDING_OWNER |
| MAKER-ID | MAKER身分 | MAKER 身分預設 | 薄 compiler（非OS級ARTIFICIAL）；OS級ARTIFICIAL需Owner明文另案；未另案前不得以OS級名義施工/宣稱（預設理由：先採可追溯薄形，避免OS級膨脹） | RESOLVED_PENDING_OWNER |
| GATE-G1 | 4+1 GATE | G1 各冊自洽互補閉環 | 每候選冊：未處置衝突0、無消費者概念0（無消費者降PROVENANCE_ONLY）、孤立主張0、引用全解析、輸入→機制→效應→收據→回饋閉環可追 | RESOLVED_PENDING_OWNER |
| GATE-G2 | 4+1 GATE | G2 E-12 跨冊互補自洽 | G2 E-12跨冊：跨冊引用全解析100%；衝突對回歸集全過100%；別名引用被擋100%；術語唯一、無第二權威 | RESOLVED_PENDING_OWNER |
| GATE-G3 | 4+1 GATE | G3 與 SUNF-VNMCE V2.0-HMGF 疊合 | G3 HMGF疊合：委派衰減、Permit攔截、效應對帳、演化資格四機制逐件對位100%；矛盾0；語意漂移0；無第二權威根/繞過0 | RESOLVED_PENDING_OWNER |
| GATE-G4 | 4+1 GATE | G4 外部最新研究契合 | G4外部研究：2026-11-01後AI/量子物理/數學/函數工程型；每機制≥1獨立外部來源對位或明標無錨點降一級宣稱；廠商自述不作唯一支持；哲學/宗教另冊0工程權重 | RESOLVED_PENDING_OWNER |
| GATE-REG | 4+1 GATE | 四重登記與候選前置包 | 四重登記完整率100%；未登記者進場0；候選前置包欄位（candidate_id/冊別/來源hash+locator/四層證據/+1目的/checker簽署/版本取代鏈）100%齊 | RESOLVED_PENDING_OWNER |
| GATE-BAD | 4+1 GATE | 已知壞例漏擋 | 已知壞例漏擋0；GATE版本更新或事後改門→known-bad全集重跑；漏擋1件=該版GATE不合格 | RESOLVED_PENDING_OWNER |
| GATE-HOLD | 4+1 GATE | 保留集（holdout） | dev/holdout分離manifest 100%；保留集只驗GATE版本不供修；保留集漏擋=0，1件=版本不合格 | RESOLVED_PENDING_OWNER |
| GATE-CHK | 4+1 GATE | checker 誤放與 CI | checker誤放率≤5%（正式需Wilson 95% CI上限≤5%，0誤放n≥74）；未達→UNKNOWN不得單獨放行；抽查不合格整批退回；未校準不得單獨放行 | RESOLVED_PENDING_OWNER |
| GATE-G4C | 4+1 GATE | G4 反證搜尋收據 | G4反證搜尋收據完整率100%：挑戰查詢＋反證查詢＋搜尋窗/查詢詞事前登記；事後挑支持來源0次 | RESOLVED_PENDING_OWNER |
| GATE-G4A | 4+1 GATE | G4 無錨點降級與另冊 | 無錨點主張登記率100%且降一級宣稱100%；哲學/宗教另冊且不作工程支持或反證（誤用0）；廠商自述唯一支持0 | RESOLVED_PENDING_OWNER |
| GATE-COST | 4+1 GATE | GATE 成本漏斗 | GATE總成本入軌二monthly-plan-ledger配額；超限自動降級核心冊先行+長尾排隊；每重成本與殺率全量入帳；某重連續20件殺率=0或≥95%→該重判準檢討；G4搜尋成本起始… | RESOLVED_GEN1_BASELINE_PENDING |
| GATE-CAL | 4+1 GATE | GATE 校準回路 | +1失敗件100%歸因（解碼基礎/實作/外部錨點失效）並回寫known-bad；judge/checker以+1為ground truth，每30天或每20件先到者校準（校準窗預設理由：… | RESOLVED_GEN1_BASELINE_PENDING |
| GATE-PRE | 4+1 GATE | GATE 門事前登記 | 每重判準、樣本下限、放行線於候選件進門前凍結；事後改門=版本更新＋known-bad全集重跑；看結果調門0次 | RESOLVED_PENDING_OWNER |
| GATE-PLUS1 | 4+1 GATE | +1 實驗與獨立驗收 | +1：四重全PASS才進A實驗；A實驗自動執行；獨立驗收由非產出者簽署；+1 PASS才升格；4/4不得取代+1；失敗回解碼軌RCA修補後重走全程 | RESOLVED_PENDING_OWNER |
| GATE-AUTO | 4+1 GATE | 逐層自動化分級宣稱 | 逐層標級：G1/G2確定性auto+checker抽查；G3半自動+異源；G4搜尋對位auto/判定半自動；+1實驗auto+獨立驗收；不得整體宣稱全自動除非4+1全程無人值守跑通 | RESOLVED_PENDING_OWNER |
| GATE-REENTRY | 4+1 GATE | typed fail／退件再入場 | FAIL/UNKNOWN附typed reason code；版本遞增再入場；不得覆寫原件；同因連續兩輪FAIL→強制方法RCA；改門檻救同件0次；UNKNOWN不得進場/放行 | RESOLVED_PENDING_OWNER |

## 7. 限制與殘餘

- 本表只完成紙面規格與邏輯解衝突；runtime 門檻、Gen1 實測、P0 結案、宿主三硬測、GATE 校準與保留集內容仍未達／未跑。
- P0 現況依輸入快照（07/01）為 ACTIVE／NOT CLOSED；本 lane 不改 P0、不重跑 P0。
- 詳細殘餘見 `GAPS.md`；機器檢核見 `threshold-validation.json`，可用 `threshold-check.py` 重跑。
