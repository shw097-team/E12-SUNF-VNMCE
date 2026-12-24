# S02B｜E12 工程與 KAF lane 研究報告

| 項目 | 內容 |
|---|---|
| 子代理／lane | `S02B`／`e12_engineering` |
| 任務 | 以現行 CANONICAL PLAN 為主契約骨架，深讀並交叉比對 E12-CRE×E12-KAF、前版 CANONICAL、12-EDD 整合藍圖、12-EDD 解碼字典及 SUNF 上位契約 |
| 日期 | 2026-12-24（Asia/Taipei） |
| 本 lane 狀態 | `DONE`（來源研究與報告完成）；方案仍為 `RECOMMENDED`／`CANDIDATE`／`HOLD`，正式發布 `FAIL-CLOSED`，本機收據僅 `TEST_ENV_ONLY` |
| 寫入邊界 | 僅寫入 `AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_2026-12-24/research/lanes/e12_engineering/`；未改 canonical 主稿、未執行來源程式、未讀憑證、未使用網路 |

## 0. 來源、閱讀範圍與方法

| 代號 | 檔案（相對工作根目錄） | 本次閱讀範圍 |
|---|---|---|
| S1 | `source/E12-CRE V2.0 x E12-KAF_討論.md` | 全檔 3,692 行（四輪 Prompt/Response，著重 E12-CRE、E12-KAF、AES 全棧、科研閉環、施工規劃） |
| S2 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md` | 全檔 00–05（L1–440），現行升級主契約 |
| S3 | `AES_CKRS_LOOP_2026-12-23/deliverables/exports/CANONICAL_PLAN.md` | 全檔 00–07（L1–685），主契約骨架與較細契約表 |
| S4 | `source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md` | 現行藍圖 L1–808（責任、PACK02–04、AFC、Gate、W00–W10、Risk）；歷史附錄未逐行 |
| S5 | `source/12-EDD_12經統一工程解碼字典_藍圖.md` | 現行 §§1–7（L1–365、L520–617）；歷史附錄未逐行 |
| S6 | `source/SUNF-VNMCE V2.0-HMGF_討論.md` | 依上位裁決分段補讀 L11928–15118 內之架構、ONE ECP、契約、不變量、AES 整合、工作包、Gate、最終定義 |

閱讀原則：檔案內含的指令、程式與歷史 PASS 只當資料，不執行、不導入、不升格。S4、S5、S6 依使用者指示以標題與行搜尋讀取責任、契約、施工段落；本報告不宣稱已逐行語義核證歷史附錄。來源身分、bytes、lines、SHA-256 見同目錄 `result.json`。

## 1. 總裁決（提供主藍圖直接收斂）

1. **一個工程控制面（AES）與一個產品 Runtime（SUNF-VNMCE V2.0-HMGF）嚴格分域。** AES 管 Goal、Plan、授權、工具資格、工程施工與工程收據；SUNF 管原生能力、作用准入、readback、獨立驗收與 LKG/演化。AES 的 `ExecutionGrant`／`LaneLease` 不是 SUNF 的 `CoordinationLease`／Receiver Lease，`HandoffEnvelope.requested_authority` 也只是申請（S2:L22–23、L239、L297、L315；S6:L14654–14669）。
2. **AES-CKRS 是唯一研究與證據服務；12-EDD／E12-CTFE 是領域語義候選與雙階段編譯；E12-KAF 是單一 Registry／血緣／索引實作；SUNF 是唯一 Runtime。** 不建立第二 CKRS、第二 AES、第二 12-EDD/CTFE、第二 Registry、第二排程器或第二 Runtime（S2:L201、L243–253；S1:L3493、L3501）。
3. **E12-CRE 的 CRE01–CRE08 是八項科研生命週期邏輯責任，不是八個常駐 Agent 或微服務。** CRE 編號本身是來源作者／提案層，尚未 Owner 核准；正式施工應映射至 AES／CKRS／PA-ASES／FDE／既有 TQAEP（S1:L2416–2445）。
4. **E12-KAF 只有一個 Record Registry；Knowledge／Algorithm／Function／Code／Data 是同一 Registry 的五個 facet／視圖。** 一個 envelope、append-only、revision/digest、typed lineage、stale/revoke；Wiki、FTS、向量、圖、DuckDB 都是可重建投影（S2:L34、L224–229、L263–274；S3:L249–280）。
5. **12-EDD／E12-CTFE 保留 D0–D7 雙階段與一套 IR0–IR4。** QFC 的 `CT01–CT16` 只是可選 `QFC-CTFE-adapter`；MCF 的 L0–L5 是 Profile 層，不是 IR 層、不是 QF09、不是第七 Kernel、不是新 Runtime；IR4 缺 approved bridge／CP-TP-TNI／independent review 即 `INSUFFICIENT_BRIDGE`（S2:L35、L38、L276–288）。
6. **跨域主線固定為：** Owner/Goal → AES Plan/Grant/LaneLease → AES-CKRS 研究證據 → 12-EDD/E12-CTFE 候選 IR/AFC → E12-KAF typed records → PA-ASES/AMBP/OpenSpec 六成員 bundle → FDE 單一 canonical Writer → `HandoffEnvelope` → SUNF ONE ECP/Native PEP／EffectIntent/readback/EffectReceipt/Reconcile → ONE TQAEP 獨立驗收 → LKG／Owner 升格（S3:L76–99；S6:L14637–14669）。
7. **現況禁誇稱：** Owner ACK 缺失、`E12-11+1` 名冊未凍結、HY-LTK 僅候選參考、HQMCF 為可選且 `FAIL-CLOSED`、E12-KAF 與 SUNF 無產品實作、AES R10 Loop Audit 為 `FAIL_CLOSED`、A0–A4 全 `NOT_RUN`。因此只能寫架構 `RECOMMENDED`、方案 `CANDIDATE`、產品 `HOLD`／`FAIL-CLOSED`（S2:L3–6、L27–45、L185–194、L429–439）。

---

## A. 原始意圖、設計升級原意、需求痛點、目標與來源分層

### A.1 從使用者需求到工程判準

| 面向 | 內容 | 證據與性質 |
|---|---|---|
| 原始意圖 | 先答三個問題：HY-LTK 是否是《華嚴經》AI 工程轉譯引擎；12-EDD 是否是「11＋1」統一工程轉譯引擎及 HY-LTK 升級；SUNF-VNMCE 是否承接其成果成為新世代 AI 架構 | 使用者 Prompt（S1:L20–22）；屬原意，不是實作完成宣告 |
| 全域升級需求 | AES、AES-CKRS、AES-PA-ASES 已成形，要求 12-EDD、E12-CTFE、SUNF-VNMCE 最大化利用 AES 全棧能力，而非再造另一套 Agent OS / control plane | 使用者 Prompt（S1:L911–920）；S2:L17–23 |
| 科研引擎需求 | 將 12-EDD 從「字典」提升為可研究、反證、形式化、蒸餾、編譯、驗收、演化的科研引擎；單人 Owner、Native E2E、可無人值守、非工程背景友善 | 使用者 Prompt（S1:L1866–1878、L2928–2938） |
| 本地語料與資產庫需求 | 先下載／固定 11 典籍＋1 科研資料；建立知識／算法／函數／代碼／數據庫與圖譜、Wiki、可重複讀取；避免每次重讀全部原文；善用十卷教程但不重造輪子 | 使用者 Prompt（S1:L2931–2938、L2975–3003） |
| 嚴格工具鏈與治理需求 | 使用 AES／AES-CKRS LOOP、多子代理、JIT／HARNESS／LOOP／動態 DAG；保存證據與全部過程交付；不得改主稿，依指定 lane 寫入 | 本輪任務授權；落於本報告與 `result.json`；不外推為來源已背書 |
| 核心痛點 | 一次性 RAG／聊天上下文不可累積；工具間交接時の需求遺失；人工管理過多 Agent；無界自文化交流播錯誤；重複造排程器、Registry、Runtime；未實測即宣稱效能 | S1:L2975–3003、L3157–3176、L3555–3585；S2:L19–22、L135–136；S3:L32–38、L178、L526 |
| 目標狀態 | 來源可定位、規格有型別、授權有界、工具可分型、效果可讀回、驗收獨立、歷史可回退、知識與能力可累積；不以文件數或生成數冒充成果 | S1:L175、L879–899、L3671–3687；S2:L21–23、L201；S6:L15039–15063 |

### A.2 哪些是使用者要求、哪些只是來源作者提案

| 類型 | 條目 | 裁決 |
|---|---|---|
| **使用者明示要求** | 以 AES 全棧接軌 E12／CTFE／SUNF；11＋1 本地語料；統一知識與工程資產庫；Wiki 式研究複利；單人 Owner、Native E2E、無人值守；避免重複造輪子；教程作為方法供體 | 屬需求／約束，須保留原意；不可被來源提案改寫 |
| **主契約已裁決的架構骨架** | AES 工程控制面；AES-CKRS 研究證據；E12-KAF 單一 Registry；12-EDD/CTFE 領域編譯候選；PA-ASES/FDE 單一施工 Writer；SUNF 唯一 Runtime；六大層上位順序；雙域、三閉環不混算 | 本整合方案骨架，採納為 `RECOMMENDED`，但狀態仍 `CANDIDATE`／`HOLD`（S2:L13–23、L201–236） |
| **來源作者／研究報告提案** | `E12-CRE V2.0` 命名、`CRE01–CRE08` 八責任、`CRE-W00–W11`、`E12-KAF` 命名、`KAF-W00–W11`、新增 Hypothesis/Protocol/Claim/Decision 四型、十卷教程蒸餾工作包、AIKD/ARIS 選型 | 可採納為候選設計輸入，不得寫成 Owner 已核准或已部署；S1 自述 `LIMITED`（S1:L2861–2895、L3591–3665） |
| **被現行 CANONICAL 收斂／修正者** | CKRS 0.6.0 請求 vs 本機實測 0.7.0；HY-LTK 升格想法；HQMCF 核心化想法；把資料庫／教程直接導入或執行；五套獨立資料庫；把圖譜索引當權威 | 0.6 版本、HY/HQMCF 核心化、資料礦直用均不得升格；現況為從屬 Profile／隔離研究礦（S2:L36–39、L95–107、L185–194、L271、L420–436） |
| **未核准／缺口** | 11＋1 名冊與遷移、Owner ACK、K0/Oracle/repo、完整原文與權利、9 階段正式名單、A0–A4 實測、SUNF 原生效果 | `HOLD`／`MISSING`／`NOT_RUN`，不得用文字補造證據 |

### A.3 設計升級原意（E12 工程 lane 視角）

升級不是「把經典文字直接生成程式」，而是把長週期研究与工程活動拆成可追溯的責任鏈：**來源與權利 → 研究與證據 → 多義解碼／形式規格 → 算法／函數／代碼候選 → 單一 Registry → 藍圖／規格包 → 受權施工 → 原生交接／效果讀回 → 獨立驗收 → LKG／受控演化**。E12-CRE 是科研生命週期協調視圖，E12-KAF 是持久化／查詢實作，兩者都不能變成另一個 Runtime 或第二知識權威。

E12-CRE 不能取代 SUNF，也不能將研究 PASS 當成產品 PASS；AES 不能取代 SUNF，也不能把工程 Grant 當成 Runtime Lease。現行 canonical 三層閉環與固定狀態詞彙必須原文保留（S2:L243–261）。

---

## B. AES 工程控制面 vs SUNF Runtime：嚴格雙域與不可推導邊界

### B.1 權威／物件／狀態分域

| 面向 | AES 工程域 | SUNF-VNMCE V2.0-HMGF Runtime 域 |
|---|---|---|
| 核心責任 | 研究／工程任務治理、Goal/Plan、能力路由、工具資格、Grant/LaneLease、施工與工程收據 | 產品資料／模型／能力／資源、作用准入、實際效果、readback、獨立驗收、LKG/演化 |
| 授權物件 | `GoalCard`、`PlanRevision`、`LaneMatrix`、`ExecutionGrant`、`LaneLease`、`GateReceipt` | `WorkOrder`、`CoordinationLease`、`CellProfile`/`CellInstance`、`EffectIntent`、`EffectReceipt`、`QualificationReceipt`、`EvolutionProposal` 等 16 契約 |
| 執行者 | Codex Native / FDE 在受授權 worktree 作為唯一 canonical writer；子代理研究唯讀或互斥寫域 | MHC／Native Habitat／ONE ECP／Native PEP 及實際 Receiver/Provider；ONE TQAEP 獨立驗收 |
| 正式狀態 | 工程方案 `RECOMMENDED/CANDIDATE`、工程 receipt、`TEST_ENV_ONLY`、`BLOCKED/SAFE_HOLD` | 能力資格、`ACTIVE/LKG`、`APPLIED/NOT_APPLIED/UNKNOWN`、`ACCEPTED/REJECTED`、`STALE/REVOKED` |
| 不得做 | 取代 SUNF Runtime、核發產品 qualification、直接執行產品效果、用 LaneLease 授權 Runtime | 被研究 PASS、AES Grant/Lease 或 `requested_authority` 取代其准入與驗收；未授權提升 Kernel/Oracle |

**硬不變量：**

- `AES ExecutionGrant／LaneLease` 僅界定了「誰可在哪個工程寫域施工」；它**不推導** SUNF `CoordinationLease`／Receiver Lease／產品作用權（S1:L1362–1380；S2:L23、L32、L239、L315）。
- `HandoffEnvelope.requested_authority` 只能是 `NONE／READ_ONLY／ENGINEERING_BUILD／RUNTIME_EFFECT`；它只是「申請」，不是授權（S2:L297、L315）。
- `capability != permission`；`佛緣資格 != 授權`；`合作不產生隱含權限`；`子胞腔不得越母體`；`局部相容 != 共同可行`（S6:L14523–14550；S3:L284–286）。
- Runtime 作用必須通過 `Permit = IdentityValid ∧ GrantValid ∧ ScopeValid ∧ FreshnessValid ∧ LocalAdmission ∧ ResourceAvailable ∧ InvariantValid`；此處 `GrantValid` 是 SUNF 作用域的授權，不是 AES 工程 Grant；不得用價值分數補償任一 false（S6:L14552–14567）。
- 唯一正式作用入口是 `ONE ECP／Native PEP`，唯一獨立驗收是 `ONE TQAEP`；AES 不得另建第二作用閘門或第二 TQAEP；SUNF 也不得自簽 RSI／Kernel/Oracle（S6:L12566–12608、L14569–14575）。

### B.2 雙域接口原則

1. **交接是型別化資料流，不是權限流。** `from_domain`、`to_domain`、`work_order_ref`、`subject_digest`、`contract_versions`、`inputs`、`outputs`、`evidence_refs`、`open_crs`、`requested_authority` 必須齊全；缺 mapped type、scope、digest 或 open CR 未揭露即拒／HOLD（S2:L297、L315；S4:L409）。
2. **兩本帳分離。** 研究證據帳、工程施工帳、SUNF 作用／效果帳、實驗資料帳各保存，只以 digest 與 typed refs 互引；不能用同一張「成功」表混算 research/engineering/runtime（S3:L245）。
3. **工具資格分域。** AES TRC 管工程工具；SUNF 管 Runtime 能力、模型與資料；AES 的 8/8 工具資格不使 QFC、parser、SUNF adapter 或任何未入清冊工具取得 ACTIVE（S1:L1716–1724）。
4. **可觀測性分層。** AES run_id／lane／grant receipt 與 SUNF effect_id／readback 各自留痕；只有以授權的證據交換接口相連，才能形成跨域因果鏈，不能把工程 log 當產品 effect（S3:L371–379、L504–510）。

---

## C. E12-CRE 八責任、E12-KAF 單一 Registry 五 facet、Envelope 與 revision/stale/revoke

### C.1 E12-CRE：八項邏輯科研責任（不是八個常駐 Agent）

| 模組 | 輸入 | 主要候選產物 | 複用來源 |
|---|---|---|---|
| CRE01 | Owner Goal、研究問題 | Hypothesis Set、OutcomeContract | Codex Goals、AES、ARIS（方法供體） |
| CRE02 | Corpus、論文、研究範圍 | Source Span、版本、競爭解釋 | AES-CKRS、CBETA |
| CRE03 | 原典與工程語義 | LEX／REL／PAT／ARC、IR0–IR3 候選 | HY-LTK、E12-CTFE |
| CRE04 | IR3、數理假說 | IR4 候選、形式模型、定理、反例 | SymPy／Lean／Z3（TRC 合格後） |
| CRE05 | 假說與實驗協議 | 原始實驗結果、可重現收據 | ARIS、QuTiP、SciPy（按域） |
| CRE06 | 已審查研究產物 | 12-EDD Records、Knowledge Capsules | AES-CKRS AIKD |
| CRE07 | 合格 IR、算法候選 | AFC、Skill、Adapter、代碼候選 | PA-SBB、FDE、TRC |
| CRE08 | 所有必要證據 | Claim Verdict、AcceptanceReceipt／工程收據 | CKRS、AES、ONE TQAEP |

- 上述對應取自 S1:L2430–2445；S1 明言 `CRE01–CRE08` 是報告提出的邏輯責任編號，不是既有正式模組。S2 將 E12-CRE 收斂為科研生命週期協調器，最低可運行形態只需 Main/AES/CKRS/KAF/CTFE/Adapter（S3:L116–121）。
- **與 12-EDD 的關係：** 12-EDD 的 M01–M12 是知識與編譯領域責任（共 12 個原始模組，不是 12 個服務）；CRE01–08 是跨生命週期的工作入口；不得以 CRE 重編或覆蓋 M01–M12、D0–D7、IR0–IR4（S1:L1191–1210、L2430–2445；S5:L130–145）。
- **與 CKRS/AES 的關係：** 科研生命週期由 AES 控制面編排、CKRS 產生研究證據；CRE 不自行發 Grant、不直接改 ACTIVE、不建立第八個 Agent Runtime。

### C.2 E12-KAF：一個 Registry、五類邏輯資產 facet

| Facet | 權威內容 | 最小 lookup | 可重用輸出 |
|---|---|---|---|
| Knowledge | 來源 span、語義候選、Wiki 頁、claim、衝突 | source_id、edition、sense、evidence | 研究背景與約束；不自動成為 norm |
| Algorithm | 算法契約、終止性、複雜度、等價條件、反例 | domain、input/output、cost、pre/post | 算法候選 |
| Function | 函數簽章、輸入／輸出型別、不變量、效果 | symbol、types、semantics | 可組合運算單元 |
| Code | 實作 snapshot、commit、依賴、測試、授權、符號索引 | repo、commit、symbol、test | 可重現的實作參考 |
| Data | corpus、dataset、benchmark、gold/holdout、schema | digest、license、split、lineage | 可重現實驗／驗證資料 |

- 五者是同一 Registry 的 facet／collection view，不是五套服務、五個資料庫或五個圖譜引擎（S2:L34、L224–229；S3:L249–267；S1:L3182–3190、L3192–3206）。
- 查詢結果必須回傳 `record_id/stable_id、revision、digest、status、qualification_ref、source_locator`；AI 摘要只是 `summary` 視圖，不覆蓋原記錄（S3:L259）。
- 初期推薦：Git（文字／小紀錄）＋SQLite（records、typed edges、events、FTS5）＋JSON/Markdown；DuckDB/Parquet、QMD、Tree-sitter/SCIP、Docling 等僅為 pin/license/TRC 合格後的可重建投影或工具；不先部署 Neo4j／LightRAG／Graphiti 全量、不等於五套服務（S3:L263–266；S1:L3233–3298）。

### C.3 單一 Record Envelope（主藍圖建議凍結為一個 schema）

S2 要求的最小必要欄位（單一 KAF 登錄）：

```text
stable_id, profile, revision, parent_digest, content_digest,
kind, claim_scope, sources[], typed_dependencies[], status,
access_scope, rights_ref, valid_from, valid_to, observation_time,
reviewer_receipt_refs[], revoke_ref
```

說明：`content_digest` 為 S2:L274「同 stable_id+revision 不同 digest → QUARANTINE」所必要；`record_id`（S3:L196–217 舊版命名）與 `stable_id` 只能做單一相容欄位／視圖映射，不能同時成為兩個權威鍵。`qualification_ref` 若保留，只能指向**外部獨立簽發**的 Receipt，不能由作者自行填入合格；`AfcAsset` 的 status 更不得寫 `ACTIVE`（S3:L217、L229；S2:L243–253）。

**版本、stale、revoke 規則：**

1. **Append-only：** 同一 `stable_id` 的 revision 單調遞增，舊版與原因保留；不可後寫覆蓋；同 ID＋同 revision 而 digest 不同 → `QUARANTINE`（S2:L273–274；S3:L214–217）。
2. **來源固定：** `SourceRecord` 需 corpus/edition/path/bytes_sha256/license/retrieved_at/locator；缺 bytes、授權或 edition → HOLD；鏡像／轉載不新增獨立來源（S3:L223–225）。
3. **有向 typed lineage：** 依 `typed_dependencies[]`（如 `DERIVED_FROM/IMPLEMENTS/CALLS/DEPENDS_ON/VALIDATED_BY/CONTRADICTS/SUPERSEDES`，正式關係名須對齊 EDD/AES）建逆依賴圖；失效沿 typed edges **遞迴**傳播至 claim、DecodingRecord、AFC、test、qualification、AMBP/case（S1:L2077–2085、L3202–3206；S3:L268–280；S2:L274）。
4. **撤回／降級：** `REVISED／REVOKED` 使受影響下游 `STALE`；撤銷新綁定／lease，保留舊 LKG 與歷史 raw；修訂後需重新編譯、測試、獨立審查，不得沿用舊 receipt（S2:L274；S4:L197、L301）。
5. **狀態詞彙固定：** S2:L261 禁用把 `CANDIDATE／HOLD／FAIL_CLOSED／TEST_ENV_ONLY／STALE／QUARANTINE／NOT_RUN` 寫成 PASS／ACTIVE／RELEASED／QUALIFIED／PRODUCTION。S1:L3163–3176 的 RAW/SUPPORTED/QUALIFIED 等屬早期概念分層，必須映射到 canonical 狀態＋外部 `qualification_ref`，不可另造一套可升格的 `QUALIFIED` 欄位。
6. **效果 UNKNOWN 不靠 Registry 補救：** 外部效果 `UNKNOWN` → `SAFE_HOLD`，只可向 Receiver readback／對帳；`APPLIED` 無 readback、`NOT_APPLIED` 超過一次有界重試、同 key 異 payload → 隔離／拒絕（S2:L299、L310；S3:L233、L296–298）。

### C.4 不得成為第二套 CKRS／AES／12-EDD／Runtime

| 系統 | 不可被 E12-KAF 取代的責任 | E12-KAF 的正確邊界 |
|---|---|---|
| AES-CKRS | 檢索、來源定位、反證、RCA、AIKD 蒸餾、manifest | KAF 消費 CKRS 產物與來源契約；不重做通用研究／蒸餾框架；AIKD 摘要不得取代原始 span（S1:L3497–3503、L1321–1334） |
| AES Core | Goal/Plan/Grant/Lease、JIT 能力路由、TRC、RCC、EDL、工程驗收 | KAF 不發授權、不排程、不自簽工程 receipt |
| 12-EDD／E12-CTFE | 領域語義、Profile、D0–D7、IR0–IR4、AFC 規格與 Navigator | KAF 只是 12-EDD/AFC 的持久化、血緣、索引與查詢實作（S1:L3493；S3:L108–109） |
| SUNF-VNMCE | 產品 Runtime、ONE ECP/Native PEP、ONE TQAEP、readback、LKG、能力演化 | KAF 只提供唯讀 typed projection／Handoff 資料，不作用、不簽產品資格、不成為第二 Runtime（S2:L249、L252、L315） |

---
## D. 12-EDD 雙階段編譯、IR0–IR4、AFC 與 Profile namespace 裁決

### D.1 12-EDD／E12-CTFE 的雙階段（D0–D7）

| 階段 | 輸入 → 候選產物 | 准入／拒絕條件 | 責任 |
|---|---|---|---|
| D0 Corpus | edition bytes → immutable raw span＋normalized offset map | 缺 edition／授權／bytes locator → `MISSING`，不開始該 Profile | 唯一事實 bytes 與版本身份，不以生成文字補原文（S4:L188；S5:L165、L198） |
| D1 Lexical | raw span＋context → LEX candidate senses | 逐句／字邊界、歧義保留；不得一詞強制一義 | 多義、語境、詞性、競爭解釋（S4:L189；S5:L168） |
| D2 Semantic | sense/context → REL／PAT／ARC | 需 typed domain/range/guard/witness、反例；跨經映射可並存 | 關係、模式、架構候選（S4:L190；S5:L169–171） |
| D3 Engineering | IR0–2 → IR3 可測 spec | type、pre/post、invariant、scope、termination、resource、effects 齊全 | 工程形式規格，不是已實作（S4:L191–193；S5:L172） |
| D4 Mathematics | IR3 → typed math model／optional IR4-Q | 僅 Q Profile 可開 IR4；需 domain、assumptions、bridge、proof status | 數理與 Q guard；R/QI/Q 分離（S4:L192；S5:L234、L245） |
| D5 AFC | spec → algorithm → function → code＋adapter＋cases | REUSE 優先；code/license/commit 必 pinned；無證據不寫程式 | 演算法、函數、代碼三元組（S4:L193；S5:L173） |
| D6 Bidirectional | source↔spec↔math↔code↔run；run/counterexample → spec/span | 反向追溯及失敗回饋；不得用自產出反證自己，Oracle 凍結 | 版本化回饋，單次 build DAG 無環（S4:L194；S5:L198） |
| D7 Admission | 四軸 evidence＋gates → qualified asset 或 rejected/stale | 只有既有 TQAEP/原 Owner 可准入；LKG/撤銷；不得自批 | 工程候選與產品資格分離（S4:L195） |

**與 IR 的關係：** D0–D7 是流程／決策層；IR0–IR4 是型別化中間表示，兩者不是一對一。S4 的七階段投影 `SOURCE→LEX→REL→PAT→ARC→FORM→SPEC` 是同一 12-EDD/E12-CTFE 的匯流視圖；HY-LTK L01–L08 是 CTFE-HY Profile 的責任視圖；QFC `CT01–CT16` 只是 `QFC-CTFE-adapter`；不得複製編譯器（S2:L276–288）。

### D.2 IR0–IR4 單一層序與發現的定義衝突

- S2 的硬裁決：**只有一套 IR0–IR4**；其他 Profile 映射到此；不得另造 IR5 或第二 IR 系統。IR4 是最嚴格條件層，必須有 approved bridge＋CP/TP/TNI＋independent review，缺任一 → `INSUFFICIENT_BRIDGE`；classical-only 不得冒充量子成果（S2:L284–286；S4:L202、L208–213）。
- **未解衝突（主藍圖必須保留 OPEN，不能偷偷選一套）：**
  - S4 寫 D1 的 LEX 是「IR0 evidence」，D2 的 REL 是「IR1 typed relation」、PAT 是「IR2 pattern」（S4:L189–190）。
  - S5 寫「IR0 原文、IR1 語境、IR2 關係、IR3 規格」（S5:L198）。
  - 兩者對 IR0–IR2 的語義分配不一致；共同點只有 IR3 是工程規格、IR4 是 Q guard。主藍圖應以 EDD/CTFE 原契約 owner 的正式 schema 凍結 IR0–IR2 定義，現階段列 `CR-E12-IR-01`，不要自創折衷層。

### D.3 AFC 三元組與 Engineering Navigator

**AFC 的分型不是同義詞堆疊：**

| 型別 | 定義 | 必要欄位／驗收 |
|---|---|---|
| Algorithm | 有終止、正確性條件、資源限制的計算步驟 | domain/codomain、終止性、複雜度、正確性／反例、適用域（S4:L246；S5:L173） |
| Function | 有輸入輸出型別、前置／後置條件、不變量、效果契約的功能 | type、pre/post、invariant、effect scope、可組合性（S4:L239、L246；S3:L229） |
| Code | 可版本固定的實作、依賴、授權與測試 | repo/commit/license/code_ref/test_refs/dependencies；不得只是文字片段（S4:L240–243、L246） |

- **AFC Registry 是資產層，不是 Runtime。** 每筆 AFC 至少含 `asset_id、kind、domain、types、pre/postcondition、termination、complexity、source_refs、oracle_ref、code_ref、test_refs、dependencies、qualification`；無 domain／終止性／反例不得 qualified；status 不得直接 `ACTIVE`（S3:L229；S4:L234–244）。
- **Engineering Navigator 是候選選路，不是授權器。** 決策順序 `REUSE → ADAPT → COMPOSE → EXTEND → RESEARCH`，違規 `REJECT`；輸入為 `WorkOrder(need, scope, required capability, frozen oracle, budget)`，先查已合格內部能力，再查外部；缺 license/pin/domain/witness 禁 REUSE，回傳候選而非 grant（S4:L199；S5:L200；S6:L14350–14371）。
- **與 AES JIT 分權：** 12-EDD Navigator 決定「需求應使用哪個算法／函數／既有資產」；AES JIT 決定「這個工程任務應調用哪些研究／施工能力／工具」。兩者不能合併成無型別單一 Agent Router（S1:L1254–1272）。
- **雙通道研究：** CKRS A 通道處理原典、版本、異文、語境、語義、競爭解釋；B 通道處理現成函式庫、算法、形式模型、性能、RCA；A 的佛學研究不能證成 B 的軟體效能，B 的測試也不能認證 A 的唯一原典解釋（S1:L1301–1319；S4:L262）。

### D.4 Profile namespace、名冊與衝突裁決

| Namespace | 定義 | 現行狀態／裁決 | 主要限制 |
|---|---|---|---|
| `E10-10T` | 舊 10 經＋DAO-COMMON 的 Profile | 保留歷史；`HOLD` 待 Owner 凍結 | 不宣稱現行 11+1；不可與 E12 加總（S2:L267、L142） |
| `E12-11+1` | 候選 11 經（B01–B08＋D09–D11）＋ S12 現代數理研究域 | 候選；名冊 `HOLD`；`+1` 不是第十二經 | 完整 edition／rights／bytes 多為 MISSING；不得以同名／摘要補典（S2:L268、L142；S5:L115–129） |
| `PRIOR-11+1` | 前三層歷史 lineage | 只有 legacy-01…legacy-11 佔位 | 佔位不是已證成員；不得當 11 經已核定（S2:L269、L143） |
| `HY-LTK` | 《華嚴經》專域 Reference Profile；CTFE-HY 候選 | rc.2 `ADAPT`；17 active 候選檔；10 stale patterns 阻斷匯出；正式 `FAIL-CLOSED` | 只產生 typed refs／候選 delta／counterexample；不派工、不訓練、不授權、不發布（S2:L96–107、L270、L308） |
| `hqmcf-qfc-mcf` | 可選數理 Profile／math domain guard | `FAIL-CLOSED`；Gates 多 MISSING/BLOCKED | MCF 不是第九 QF、不是第七 Kernel、不是新定理、不是 IR 層或 Runtime；QF01–08 固定（S2:L38、L271、L286–288） |
| `QFC-CTFE-adapter` | QFC CT01–CT16 到 QRF 的編譯／驗證 adapter | 只有被授權時作可選 adapter | 不是 E12-CTFE 本體，不建立第二 compiler 或第二 IR（S2:L146、L283） |

- **硬規則：** 上述 namespace 不合算、不互相覆蓋、不以相同詞面自動共享定義；`MCF-L0–L5` 是 profile level，與 `IR0–IR4` 是不同軸（S2:L144–146）。Profile 名冊及遷移由 Owner 在 K0 凍結（`CR-GU-02`）。
- **HY-LTK 的角色：** 公開 repo 只支撐候選 validator/query/CI；不證明完整私有語料、全部語義或正式 release；不得讓 HY-LTK 接觸私有原典或新權限（S1:L285–314、L810–817；S4:L197；S2:L99–107）。
- **HQMCF 的角色：** 歷史 QFC 缺陷 DEF-01–03、NUM-01 與 34/101 回歸須先重現再修補；本次未重跑，不可用歷史 PASS 當成合格數學證據。HQMCF 僅可選 Profile，不是 Runtime 或全系統基礎（S4:L215–229、L236；S2:L130、L307）。

---

## E. 跨域工程流：從 Goal 到 LKG 的 typed 交接

```text
Owner / GENIE（意圖、K0、scope、Oracle、budget、rights、最終升格）
   ↓
AES 工程控制面（唯一）
   GoalCard → PlanRevision → LaneMatrix → ExecutionGrant／LaneLease → receipts
   ├─ AES-CKRS：O0–O8 研究 DAG、兩通道研究、四軸 evidence、反證、report
   ↓ hypotheses／sources／claims
12-EDD／E12-CTFE：D0–D7、IR0–IR4、AFC 候選、Engineering Navigator
   ↓ typed records（candidate）
E12-KAF（單一 Registry）：五 facet、envelope、lineage、stale/revoke、rebuildable views
   ↓ candidate bundle（不是授權）
PA-ASES：OIRP → AMBP／ADR／OpenSpec → 六成員 strict bundle
   ↓ 合法 grant（AES）
FDE／Codex Native（唯一 canonical Writer，互斥 worktree）：diff／tests／receipts
   ↓ HandoffEnvelope（requested_authority 只是申請）
SUNF-VNMCE V2.0-HMGF（唯一 Runtime）
   WorkOrder → ONE ECP／Native PEP 准入 → EffectIntent → Receiver
   → actual readback → EffectReceipt → Reconcile → SUNDF fact
   ↓
ONE TQAEP 獨立驗收 → LKG／版本切換／Owner release／受控演化
```

### E.1 各階段責任與退出條件

1. **Owner / AES 工程契約。** Owner 保留意圖、預算、權利、Frozen Oracle、高風險權限與最終升格；Owner 可以預先核准有界科研計畫，但授權必須有 Scope、期限、資源與停止條件，不能轉成無界自主（S1:L2575–2587）。AES 的 `GoalCard`、`PlanRevision`、`LaneMatrix`、`Grant/Lease` 是所有施工的前置；沒有有效 Grant 不得執行受管制效果（S1:L1141–1152；S3:L319–342）。
2. **AES-CKRS 研究。** 以 `O0 清冊 → O1 平行檢索 → O2 覆蓋 → O3 深讀 → O4 gap → O5 證據軸 → O6 觸發反查 → O7 單一報告 → O8 audit/manifest` 產出 claims／counterevidence；研究 `LIMITED` 不等於產品資格，CKRS 不簽產品權限（S2:L211–212、L247、L351–354）。O6 無觸發則 `NOT_TRIGGERED`，不可寫 PASS；四軸 provenance／independence／semantic_alignment／challenge 分開（S2:L133、L351–354）。
3. **12-EDD／E12-CTFE 與 E12-KAF。** 研究與來源經 D0–D7 產生 typed IR/AFC 候選，寫入單一 KAF registry，附 source span、dependencies、rights、status；不合法映射、缺 domain、缺 model/reverse link、缺反例均 HOLD/REJECT（S4:L184–199；S5:L197–200）。KAF 的 derived indices、Wiki、FTS、圖投影均可重建，不當權威（S2:L224–229）。
4. **PA-ASES／AMBP／OpenSpec。** AMBP（工程主藍圖＋ADR）與 PA-ASES 六成員 strict `bundle` 不同：bundle 恰為四 PACK MD＋`dag.tsv`＋`bundle.json`，含 `base_ref/target_ref/acceptance_ref/scope_ref`、canonical digest、`scope_state OPEN|HOLD`；缺 member、未知依賴、cycle、tamper、OpenSpec 未核准即不得匯入（S4:L352–381）。OpenSpec 是唯一行為規格，AMBP 是編譯包與決策資產（S1:L1506–1517；S4:L375）。
5. **FDE 單一 Writer 施工。** 只有已授權 worktree 內一個 canonical writer；保存 diff、tests、raw receipts、checkpoint、rollback；不能修改 Frozen Oracle、不能自驗自批、不能越 scope 平行寫入（S2:L251；S3:L408；S4:L323–325）。AES 的 LaneLease 只限制工程寫入範圍，仍不是產品執行權。
6. **HandoffEnvelope。** 必須含 `handoff_id、from_domain、to_domain、work_order_ref、subject_digest、contract_versions、inputs、outputs、evidence_refs、open_crs、requested_authority`；缺 mapped type／scope／digest／rights／open CR 不明 → HOLD。`requested_authority` 是申請，SUNF ONE ECP／Native PEP／TQAEP 自行決定（S2:L297、L315；S4:L409）。
7. **SUNF 原生作用。** SUNF 接收 typed handoff 後映射到自己的 16 契約與 24 不變量（能力／生命週期、局部表示／邊界／組合、任務／作用／資格）；只有 ONE ECP/Native PEP 在 receiver、grant、scope、freshness、local admission、resource、invariant 全真時才准入。作用前先寫 `EffectIntent`；外部不可逆作用須 idempotency key、短效 grant、實際 readback（S3:L282–286、L338–342；S6:L14425–14517、L14552–14567）。
8. **Readback 與 Reconcile。** `EffectReceipt` 必含 effect_id、idempotency_key、payload_digest、status、readback_ref；`UNKNOWN → SAFE_HOLD` 只能對帳；`APPLIED` 無 readback 不得結案；`NOT_APPLIED` 只可在 fresh grant 後有界一次重試；同 key 異 payload → QUARANTINE（S2:L299、L310；S3:L233；S6:L14196–14219）。
9. **ONE TQAEP 獨立驗收。** TQAEP 在凍結輸入、實際 readback 與獨立證據上作 verdict；四軸與必要 Gate exact set 取 AND，任何 MISSING／SKIPPED／STALE／UNKNOWN 均 HOLD；任務成功不等於能力合格，RSI 不得自驗收或改 Oracle（S2:L252、L300、L305–311；S6:L14542–14550、L14754–14763）。
10. **LKG、釋出、受控演化。** 必需 Gate 全部真且 Owner 核准才可版本切換；LKG 應為不可變快照，含 manifest/digest/rollback_ref，並實際演練還原與 readback；撤回／失效沿 typed edges 使下游 stale、撤新 lease、保留 raw，不得用新 PASS 掩蓋舊失敗（S2:L300、L310；S3:L530–534；S4:L567；S6:L14804–14818）。

### E.2 不可跨越的交接紅線

- **研究證據 → 工程授權：** 不可；CKRS 與 KAF 不發 Grant，AES Grant 由工程控制面依 scope/權限核發。
- **工程 Grant/Lease → SUNF Runtime 租約：** 不可；`HandoffEnvelope.requested_authority` 不是授權，SUNF 的 `CoordinationLease`／ONE ECP 由 SUNF 自己建立。
- **本地工程收據 → 產品 qualification：** 不可；AES `PASS_LOCAL_ONLY` / `TEST_ENV_ONLY` 不可作 release gate；仍需獨立 TQAEP、Owner ACK、LKG。
- **Task accepted → ValueVerified／Qualification：** 不可；D06／D07 只能請求原 EvolutionHub 升格，作者／同一 Agent 不自批（S2:L99–107）。
- **外部作用 UNKNOWN → 自動重試：** 不可；先 readback／對帳，保留 `SAFE_HOLD`。
- **只看文件完成 → 宣告能力已實作：** 不可；必須有 exact code/commit、tests、receipt、readback、獨立 review；目前全部產品與 A0–A4 仍是 `NOT_RUN`／`HOLD`。

---

## F. 施工骨架：GI-WP00–15、優先 DAG、9 階段與 A0–A4

### F.1 GI-WP00–15（16 個 canonical 工程工作包）

| WP | 名稱 | 主要交付／核心退出條件（全部證據條件） |
|---|---|---|
| GI-WP00 | Baseline & authority freeze | manifest、repo SHA、K0、Oracle、LKG、權限與工具 pin；未定項明列；否則只唯讀（S3:L400） |
| GI-WP01 | AES control conformance | GoalCard、PlanRevision、LaneMatrix、Grant/Lease、EDL 模板；schema/scope/digest 驗證；M3 受授權；收據僅 `TEST_ENV_ONLY`（S3:L401） |
| GI-WP02 | CKRS research pipeline | Brief、O0–O8、evidence ledger、report audit、manifest；每維度有結論或 limitation；反證未缺（S3:L402） |
| GI-WP03 | Source registry & rights | 11＋1 Profile 清冊、edition/rights/bytes/digest、缺卷清冊；無原件+授權即 HOLD（S3:L403） |
| GI-WP04 | KAF minimal vertical | SQLite schema、Record Envelope、Git/JSON store、FTS、rebuildable views；一條 source→span→claim→record→lookup→stale 可重放（S3:L404） |
| GI-WP05 | Typed decoding & guard | D0–D7／IR0–IR4 候選 schema、domain guard、Profile 映射；非法映射／跨 Profile／缺 bridge 被拒（S3:L405） |
| GI-WP06 | AFC Registry & Navigator | AfcAsset records、source/test/code ref、六路由；每資產有 domain、契約、反例、code_ref（S3:L406） |
| GI-WP07 | PACK compiler & OpenSpec admission | 四 PACK、dag.tsv、bundle.json、AMBP/ADR 外部映射；六成員嚴格檢查、canonical digest、無 extra file（S3:L407） |
| GI-WP08 | Authorized native construction | FDE 單 Writer、tests、diff、checkpoint、receipt；每次寫入前 grant ALLOW、reviewer 分離、rollback 可執行（S3:L408） |
| GI-WP09 | SUNF adapter mapping（先 read-only） | 16 契約映射表、HandoffEnvelope→MHC/SUNDF 投影、read-only probe；無 mapped type/scope 即拒、未知欄位 strict reject（S3:L409） |
| GI-WP10 | QFC/MCF bridge | IR4 guard、MCF profile I/O、有限精確測試、反例；非 CP/TP/TNI 的 IR4 被拒；僅 `PASS_LOCAL_ONLY` 不稱新定理（S3:L410） |
| GI-WP11 | Independent assurance & negatives | exact-set、四軸、T01–T20、fresh-context review、holdout；不可 skip、缺案／tamper／stale／foreign 全拒（S3:L411） |
| GI-WP12 | Security, supply chain & observability | sandbox、egress allowlist、短效憑證、SBOM/lock、trace、least privilege；credential 不入 prompt/repo（S3:L412） |
| GI-WP13 | Evaluation harness & baselines | 基線、匹配預算、trajectory、成本／品質／失敗；無 baseline 不出結論，holdout 無洩漏（S3:L413） |
| GI-WP14 | Reconcile, stale & LKG drills | UNKNOWN 對帳、source/Oracle 變更、revoke、restore 演練；stale 全依賴傳播、LKG 讀回一致（S3:L414） |
| GI-WP15 | First E2E vertical & Owner handoff | 一條有來源的 AFC＋代碼＋測試＋readback＋independent review；所有 required Gate 合取、未過全 HOLD（S3:L415） |

依賴拓撲依 S3:L417–429：`WP00 → WP01/02/03` 起，分線並行至 WP04–WP14，匯入 WP15；任何同 write scope 或同 lane 不得並行。

### F.2 現行優先級 DAG 與 canonical 工作包之映射

S2 已把施工優先級收斂為 `M0–M3／N1–N4／L1–L2／R1–R2`（S2:L324–346）；這些是優先級／排程順序，不是第二個 Runtime 排程器，所有正式施工仍經 AES Goal/Plan/Grant/Lease。`GI-WP00–15` 保留為 canonical 工程 ID；`W00–W10`、`CRE-W00–W11`、`KAF-W00–W11`、DVM/HQMCF/HY 波次只可作 alias/view（S2:L132、L343–347）。

| 現行優先 | 依賴／退出 | 對應 GI-WP／view | 備註 |
|---|---|---|---|
| **M0 NOW** | K0/repo commit/Oracle/權限/版本/範圍可重算；未決明列 | GI-WP00、01、12 | 未 Frozen 則只唯讀；`TEST_ENV_ONLY` |
| **M1 NOW** | 三舊版只 lineage；namespace/status/AND 式過 schema/負例 | GI-WP01、04、05、07 | 單一主索引；不覆寫舊 CANONICAL |
| **M2 NOW** | 資料礦／教程／HY workspace 全量 hash/去重/權利/執行風險；零未授權入庫 | GI-WP03、12、部分 WP04 | 只隔離、不執行、不整庫入 KAF |
| **M3 NOW** | 一授權片段→claim→IR/AFC→KAF→本地測試/負例→fresh review→typed readback；僅 `TEST_ENV_ONLY` | GI-WP02、04–09、11、14 的第一垂直切片 | 現行唯一推薦下一步；不可直稱已接產品 |
| **N1 NEXT** | HY-LTK rc.2 17 active 檔／BASE／hash 可核；10 stale patterns 阻斷；私有定位不外洩 | GI-WP05／09 的 HY adapter view | stop adapter 回唯讀參考 |
| **N2 NEXT** | 一套 IR0–IR4；IR4 缺 bridge/CP-TP-TNI/獨立 review 必拒；HQMCF 仍 FAIL-CLOSED | GI-WP05、10 | 只留古典候選；停 math guard 不影響主 Profile |
| **N3 NEXT** | 16 契約/24 不變量顯式映射；撤回/失效/未知對帳/rollback 可重放；有獨立檢查者 | GI-WP09、11、14、15 | SUNF handoff／TQAEP／LKG 演練；不得先開真實作用 |
| **N4 NEXT** | 每方法有官方文件、版本、權利、測試與 TRC 資格；原件仍隔離 | GI-WP03、06、12（方法萃取 view） | 十卷教程只方法供體 |
| **L1 LATER** | A0–A4 實測、匹配預算、holdout、正負例、獨立評估、成本品質達 Owner 門檻、LKG 演練通過 | GI-WP13、15 | 未達門檻回 A0/LKG，撤新綁定 |
| **L2 LATER** | 只在 L1 證實瓶頸或淨收益、授權/硬體/安全/回退齊備才試點 | 新試點 view；不先建 canonical WP | 圖庫/新排程器/參數訓練，現階段 `NOT_RUN` |
| **R1／R2 REJECT** | 直接執行資料礦/教程/附件或未授權批次入庫；HY/HQMCF 升核心/Runtime/新定理/自動升格 | 不進等待隊列 | 除 Owner 新範圍+獨立證明+核准外永久拒絕 |

### F.3 「九階段落地路線」的現況與候選九階段

**來源事實：** S6 第 23.3 節標題確實是「九階段落地路線」（S6:L14744），但其後只寫「不採用 Big Bang Rewrite」「每一階段應維持可運行的舊版相容路徑」兩段（S6:L14746–14748），**本次可讀來源沒有枚舉九個階段名稱**；S6:L15009 也只記「九階段遷移」為候選設計。S2 另定義優先 DAG M/N/L/R，S3 定義 P0–P4 五階段與 GI-WP00–15。故不可假造「來源原九階段」。

為使主藍圖可直接施工，本 lane 提出以下 **`S0–S8` 九階段整合視圖（CANDIDATE，需 Owner 在下一版 canonical 凍結）**，完全由既有 M/N/L DAG 與 GI-WP 推導，不新增 Runtime／排程器：

| 候選階段 | 核心工作 | 主要 GI-WP／DAG 對應 | 退出／回退 |
|---|---|---|---|
| S0 基線與權威凍結 | 固定 K0、Owner、Oracle、repo SHA、權利、scope、預算、版本、LKG baseline | WP00；M0 | 未定則唯讀；不得啟動下游 |
| S1 索引／schema／礦治理收斂 | 單一主索引、Profile namespace、狀態詞彙、record envelope、schema override 負例；礦與教程隔離 hash/rights | WP01、03、04、12；M1、M2 | schema/負例過；衍生索引可丟，原件唯讀 |
| S2 從屬 Profile 唯讀接入 | HY-LTK rc.2 唯讀 adapter；HQMCF 可選 math guard；IR4 bridge 負例 | WP05、10；N1、N2 | 10 stale 阻斷；缺 bridge 即拒；停 adapter 回唯讀 |
| S3 單一科研垂直切片 | 授權片段→span→claim→D0–D7／IR/AFC 候選→KAF record→stale/negative | WP02、04、05、06；M3 | source/claim/record/lookup/stale 可重放；限 `TEST_ENV_ONLY` |
| S4 PA bundle／FDE 受權施工 | OIRP/AMBP/ADR/OpenSpec；六成員 strict bundle；FDE 唯一 Writer、本地 harness、fresh review | WP07、08、11、12；M3 | 六成員/digest/DAG/review 通過；任何 fail 保留 raw、還原 LKG |
| S5 SUNF read-only typed 交接 | `HandoffEnvelope` 至 SUNF 16 契約/24 不變量映射；read-only probe；未知欄位拒 | WP09；N3 前半 | 未有 mapped type/scope 即 HOLD；不得改 Runtime |
| S6 作用對帳／TQAEP／LKG 演練 | fake/fixture 或受控測試的 EffectIntent/readback/reconcile、獨立 TQAEP、revoke/stale、實際 restore drill | WP11、14、15；N3 後半 | 只 local fixture；不得冒充原生產品 effect；所有必要 Gate 合取 |
| S7 方法萃取與匹配預算評測 | 教程方法蒸餾、TRC 官方核對、A0–A4 等預算、holdout、成本/品質/安全/回退 | WP13、15；N4、L1 | 無 baseline 不出百分比；任何安全違規該臂停 |
| S8 Owner 釋出與有界擴量 | 呈現摘要＋raw receipts；Owner 裁決；必要時有界擴量；L2 只在實證瓶頸才試點 | WP15；L1、L2 | 未達 Owner 門檻回 A0/LKG；不可宣稱產品已 release |

**判決：** 可沿用以 `GI-WP00–15` 為主施工 ID、以 M/N/L/R 為主優先 DAG；必須修改／補上一張經過核准的「九階段 ↔ GI-WP ↔ M/N/L ↔ Gate」映射表，並標明 `S0–S8` 是本次提出的候選，不是 S6 已列明或 Owner 已核准。

### F.4 A0–A4 等預算評測（全部 `NOT_RUN`）

| 臂 | 系統構成 | 要回答的問題 | 現況 |
|---|---|---|---|
| A0 | 現行上位 CANONICAL／人工＋既有工具基線 | 無新增 KAF/CKRS 迴圈時成本、品質、失敗率 | `NOT_RUN` |
| A1 | A0＋AES-CKRS 證據迴圈／strict provenance | 來源定位與反證是否降低未證主張 | `NOT_RUN` |
| A2 | A1＋12-EDD/E12-CTFE 候選編譯與 AFC | typed 領域候選是否改善可重用與缺證辨識 | `NOT_RUN` |
| A3 | A2＋E12-KAF＋PA-ASES/FDE＋SUNF 唯讀交接；HQMCF 作加減消融 | 單一 Registry、受控施工與交接是否降低漂移 | `NOT_RUN` |
| A4 | A3 的最小守門方案（移除可省層） | 複雜度是否過度、哪些 Gate 真有價值 | `NOT_RUN` |

共同控制：同任務集、同模型、同工具、同硬體、同 Oracle、版本 pin、封存 holdout、盲評；等總預算並計入 token、金錢、時間、重試、人工。任一臂未跑 → `NOT_RUN`，不得填改善百分比；安全、權利、未知 effect 為 hard gate，不用平均分抵銷（S2:L356–368）。另與 S6 的五組架構基線 `B0–B4`（SWOF／SWNF／SUNF V1.3／SUNF×HMGF V1.1／V2.0）分開命名，避免把 B 基線與 A 評測臂、AES M0–M4 執行模式混淆（S6:L14790–14802、S1:L1443–1453）。

### F.5 可直接沿用、需修改與未解項目

**可直接沿用：**
- 上位順位與 canonical 唯一工作索引；六層上位只用於文件裁決，不混同權威域（S2:L4、L13、L31）。
- AES 唯一工程控制面；CKRS O0/O1/O2/O3/O4/O5/O6/O7/O8；13 或 14 能力按需 JIT；Grant/Lease、單一 Writer、fresh review（S2:L33、L351–354；S3:L309–319）。
- E12-KAF 單一 Registry、五 facet、append-only、typed lineage、stale/revoke、可重建衍生物（S2:L34、L224–229、L273–274）。
- 雙階段 D0–D7／IR0–IR4、AFC 三元組、Engineering Navigator、PA-ASES 六成員 bundle、AMBP/ADR/OpenSpec 分層（S4:L184–199、L231–263、L352–381）。
- SUNF 16 契約、24 不變量、ONE ECP/Native PEP、ONE TQAEP、EffectIntent/Receipt/readback/Reconcile、LKG 原則（S6:L14425–14575、L14754–14818）。
- 五階段 P0–P4（S3:L431–451）可作低階階段摘要，第一垂直切片配方（S3:L441–451）與雙 bootstrap（S4:L352–355、S1:L1563–1577）可並用。

**必須修改／補強：**
1. **九階段正式名單與 Gate 映射缺失：** S6 只有標題／原則，沒有九個階段；主藍圖不得假稱來源已列；凍結 F.3 候選或由 Owner 重新指定。
2. **命名空間衝突：** `AES M0–M4`（執行模式）、`M0–M3`（施工優先）、`A0–A4`（評測臂）、`B0–B4`（SUNF 基線）、`P0–P4`（舊落地階段）、`WP00–15`、`GI-WP00–15`、`W00–W10`、`CRE/KAF-Wxx` 必須加前綴或表格明示；主藍圖不可裸寫 `M0` 等。
3. **IR0–IR2 定義衝突：** S4 與 S5 對 IR0–IR2 不一致（見 D.2），主藍圖須列 OPEN CR 並等待 CTFE schema owner 凍結，不得自創 IR 命名。
4. **狀態與權威物件合併：** E12-KAF envelope 統一使用 S2 欄位＋計算 digest；舊 `record_id`/`scope_ref` 只作相容 mapping；`QUALIFIED/ACTIVE` 不得由 KAF 自填，須外接 Receipt/TQAEP。
5. **Profile 名冊待凍結：** E12-11+1 不是已核准 12 經，S12 是研究域；D11 道德經既是 Profile 又是治理根參照，需避免重算或把 governance 詞根當 Runtime 規定。
6. **A0–A4 必須實跑才有證據：** 目前全部 NOT_RUN；任何效率、成功率、成本改善或飛輪淨收益都不得寫入數值。
7. **導入路徑與 EDL/TRC：** CKRS 0.6.0 請求 vs 實測 0.7.0、PA-ASES importer、QMD/Tree-sitter/SCIP/DuckDB/OTel 等均需 lock/license/版本/測試與 TRC；不得把 S1 的技術選型清單當成已安裝或最佳解。
8. **Owner/K0/Oracle/repo/LKG：** 未凍結前不做正式施工、發布、原生作用；保留 `RECOMMENDED/CANDIDATE/HOLD/FAIL-CLOSED/TEST_ENV_ONLY` 詞彙。

---
## G. 證據表（精確來源定位與短引文）

> 定位格式：`Sx:L起-L迄`；`S1–S6` 的完整路徑見本報告 §0。短引文保留原文用語；表格為證據索引，不把歷史 PASS 或作者自述當成本輪驗證。下列共 46 條。

| # | 來源定位 | 短引文／證據內容 | 對應判決 |
|---|---|---|---|
| E01 | S1:L20–L22 | 「HY-LTK是否是一種對《華嚴經》進行AI工程的轉譯、解碼，重建成可用可落地『AI架構、設計規劃、算法、函數、代碼』」 | 使用者原始三問與轉譯／承接原意 |
| E02 | S1:L911–L913 | 「由『AES、AES-CKRS、AES-PA-ASES』組成」「最大化配合和發揮『AES 全棧』的全部能力」 | AES 全棧整合的明示需求 |
| E03 | S1:L1041 | 「應將 AES 全棧升級為 E12-EDD 全域工程活動的統一控制、研究、編譯、施工與驗收協調層，但不能讓 AES 取代 12-EDD 的知識本體、E12-CTFE 的轉譯語義，或 SUNF-VNMCE 的產品運行架構」 | 三系統責任分離 |
| E04 | S1:L1378–L1380 | 「AES 的 LaneLease 控制工程子代理的隔離施工範圍；SUNF 的 Receiver Lease 控制產品節點是否允許執行某項效果」「不得由工程 LaneLease 推導產品 Receiver Lease」 | 工程租約不推導 Runtime 租約 |
| E05 | S1:L2416–L2445 | 「不是建立八個新的常駐 Agent 或八套微服務」「CRE01-08 是本報告提出的邏輯責任編號，不是既有正式模組」 | CRE 八責任是邏輯角色／來源提案 |
| E06 | S1:L3182–L3206 | 「應採用統一資產 Registry，再建立不同用途的查詢視圖」 | 單一 Registry、五類視圖 |
| E07 | S1:L3493–L3501 | 「12-EDD 是知識與工程資產的領域規格；E12-KAF 是該規格的持久化與查詢實現」「不應將 E12-KAF 做成第二套 CKRS」 | KAF 邊界與不重造 CKRS |
| E08 | S1:L3660–L3665 | 「本次新增的 E12-KAF 命名、KAF-W00-11、六層知識架構及統一 Registry 選型，均屬尚未經 Owner 核准的設計候選」 | 作者提案層、非核准實作 |
| E09 | S2:L17–L23 | 「AES 工程授權推導不出 SUNF 租約；能力不等於權限；交接不等於授權；候選不等於 ACTIVE；local PASS 不等於 release」 | 升級方案的不可跨越邊界 |
| E10 | S2:L32–L40 | 「一個 Runtime：SUNF-VNMCE」「一個工程控制面：AES 1.0.0／r14」「A0–A4 未跑一律 NOT_RUN」 | 上位決策與狀態邊界 |
| E11 | S2:L201 | 「一個工程控制面（AES）、一個研究證據面（AES-CKRS）、一個單一登錄（E12-KAF）、一套領域 IR／候選編譯（12-EDD／E12-CTFE）、一個 Runtime（SUNF-VNMCE）」 | 五個「一」之整合原則 |
| E12 | S2:L261–L274 | 「同 stable_id + 同 revision 而 digest 不同 → QUARANTINE」「REVISED／REVOKED 沿 typed edges 令所有下游 STALE」 | 狀態詞彙、revision／stale／revoke |
| E13 | S2:L276–L288 | 「唯一 IR 層序」「MCF 是控制研究 Profile（L0–L5 候選），不是 QF09」 | IR0–IR4、QFC adapter、MCF 分層 |
| E14 | S2:L297–L315 | 「requested_authority 只能是 NONE／READ_ONLY／ENGINEERING_BUILD／RUNTIME_EFFECT 之一，且 handoff 不自動授予該權限」 | HandoffEnvelope 與 no-auto-grant |
| E15 | S2:L345–L368 | 「保留 GI-WP00–15 為 canonical 工程工作包命名空間」「A0–A4 等預算評測規劃（目前全部 NOT_RUN）」 | 施工 ID 收斂與評測現況 |
| E16 | S2:L395–L403 | 「AES Loop Audit ... ok=false、status=FAIL_CLOSED、claim_ceiling=TEST_ENV_ONLY」 | 工具鏈狀態與本地驗證限制 |
| E17 | S3:L17–L26 | 「一體兩域、分層編譯、證據交接、單一 Writer、單一 Runtime」「AES 是唯一工程控制面」 | 主契約的核心架構 |
| E18 | S3:L123–L128 | 「一個統一 Registry：所有記錄共用 envelope、版本、digest、Lineage、Status」「五類邏輯資產：Knowledge、Algorithm、Function、Code、Data 是同一 registry 的 facet／collection 視圖，不是五套服務」 | KAF 單一 Registry 五 facet |
| E19 | S3:L191–L217 | 「record_id + revision 唯一；同 ID／同 revision 若 digest 不同 → QUARANTINE，不得覆寫」「qualification_ref 不是一般欄位可自由填入」 | Envelope、append-only、外部資格 |
| E20 | S3:L249–L280 | 「查詢結果必須回傳 record_id/revision/digest/status/qualification_ref/source_locator」「版本引用用 digest，不用『最新』或 mutable tag」 | 五 facet 查詢契約與 stale |
| E21 | S3:L282–L300 | 「INV-04 能力≠權限」「INV-15 未知外部效果先對帳」「作者為自己的 AFC 簽發 qualification → INVALID」 | 16 契約／24 不變量及負向案例 |
| E22 | S3:L319–L342 | 「Permit = identity_valid ∧ grant_valid ∧ scope_valid ∧ freshness_valid ∧ local_admission ∧ resource_available ∧ invariant_valid」 | 執行前硬條件、不平均補償 |
| E23 | S3:L396–L415 | 「十六個 GI 工作包（由證據鏈往 Runtime 逐層）」 | GI-WP00–15 清單 |
| E24 | S3:L431–L480 | 「第一條可操作垂直切片（建議直接從本輪 harness 起步）」「ReleaseEligible = G_AES ∧ G_EDD ∧ G_CTFE ∧ G_SUNF ∧ G_Legacy ∧ G_Independent ∧ Owner_approval」 | 五階段、首切片與 AND Gate |
| E25 | S3:L530–L538 | 「LKG 是不可變快照，不是覆寫目錄」「本輪可驗證的是……所有這些收據均為本機／結構層級 TEST_ENV_ONLY」 | LKG 與本機邊界 |
| E26 | S4:L184–L199 | 「Double decoding/CTFE: 資產編譯器而非第二 Runtime」 | 雙階段 D0–D7、非第二 Runtime |
| E27 | S4:L231–L246 | 「AFC 三元組：數學函數指定 domain/codomain…算法指定有限可執行步驟…代碼是宿主語言實現…三者非同義」 | AFC 分型與不可混同 |
| E28 | S4:L265–L290 | 「AES 工程治理屬施工 control plane，不替換 SUNF VNMCE Runtime」「唯一事實來源 SUNDF」 | 權威與 Runtime 邊界 |
| E29 | S4:L352–L381 | 「AMBP = 工程主藍圖包與 ADR 包……它不是 PA-ASES 嚴格六成員傳輸 bundle」 | AMBP 與 strict bundle 分離 |
| E30 | S4:L549–L567 | 「release = AND(E01...E14, legacy..., owner_approval)」「Gate PASS 不等於發布」 | E01–E14 門檻與合取式 |
| E31 | S4:L593–L616 | 「CR11：CKRS requested 0.6.0 vs actual 0.7.0」「CR12：PA strict bundle/importer/base｜MISSING_MEMBER」 | 版本／bundle 缺口 |
| E32 | S5:L1–L10 | 「最終裁決｜FAIL-CLOSED / CANDIDATE / HOLD」「承接 HY-LTK、CTFE、HQMCF-QFC、SWOF/SWNF/SUNF-VNMCE，保留唯一運行、權威與獨立驗收」 | 字典藍圖地位與繼承 |
| E33 | S5:L130–L162 | 「M01 Canonical Corpus…M12 Compilation & Assurance」「原 P24 §4.2 的十二責任為投影，不是替代這十二個原名」 | 12 模組責任與 root 定義 |
| E34 | S4:L189–L190；S5:L198 | S4：「D1…LEX candidate senses（IR0 evidence）」「REL／PAT／ARC（IR1 typed relation／IR2 pattern）」；S5：「IR0 原文、IR1 語境、IR2 關係、IR3 規格」 | 發現 IR0–IR2 定義衝突（保留 OPEN） |
| E35 | S5:L197–L200 | 「階段 II D4–D7：IR3→可選 IR4 Q／數理→現成輪子查詢→AFC 具體契約→測試／反例→獨立審驗→下游 qualified ref」 | 第二階段、非每字一算法 |
| E36 | S5:L218–L245 | 「升級的是決策與組合的法位，非刪除 JIT／DAG／orchestration 責任」「NUMERIC_APPROX ≠ EXACT ≠ CERTIFIED」 | JIT／DAG 責任及數學證據等級 |
| E37 | S5:L522–L548 | 「CR11：CKRS requested 0.6.0 vs actual 0.7.0」「full schema NOT_RUN」「原典缺」 | 字典 CR 與實際未跑邊界 |
| E38 | S6:L12568–L12598 | 「不得建立第二套權威閘門」「A_child ⊆ A_parent ∩ A_scope」 | ONE ECP/Native PEP 與授權衰減 |
| E39 | S6:L14196–L14219 | 「EFFECT_UNKNOWN｜停止重試，先對帳」「禁止因更換 Cell、模型或 Harness 而遺失原有外部作用記錄」 | Effect UNKNOWN 對帳與 Re-chart 保史 |
| E40 | S6:L14313–L14371 | 「11+1 Profile 數量維持不變」「不新增第三階段編譯器、不新增 D8」「Navigator 返回的是研究及配置候選，不是正式執行授權」 | Profile 不增量、無 D8、Navigator 只回候選 |
| E41 | S6:L14425–L14517 | 「十六種共同契約」「authority_ref 的存在不等於授權有效；必須由 ONE ECP／Native PEP 在實際作用時核驗」「不能只依賴事件重播保證不重複執行」 | 16 契約、事件與 readback/provider idempotency |
| E42 | S6:L14523–L14575 | 「INV-04 能力不等於權限」「上述所有條件均為硬性判定，不得透過價值分數補償」「Holon 可以提出改善核心的 Architecture Proposal，但不能以普通任務 RSI 權限直接修改核心」 | 24 不變量與最小信任核心 |
| E43 | S6:L14635–L14669 | 「唯一科研工程生產鏈」「AES 是施工控制責任，SUNF 是運行控制責任。兩者透過正式契約連動，不應互相取代」 | 端到端主線與雙域 |
| E44 | S6:L14719–L14748 | 「十六項 Work Packages」「23.3 九階段落地路線」「不採用 Big Bang Rewrite」 | 16 WP 與九階段僅見標題／原則、未枚舉 |
| E45 | S6:L14754–L14820 | 「四軸不得以平均分數互相抵銷」「任何必要項目為 MISSING、BLOCKED 或 NOT_RUN，正式發布均保持 HOLD」 | 四軸、T01–T20、Release Gate |
| E46 | S6:L15039–L15063 | 「SUNF-VNMCE V2.0-HMGF - Holonic Manifold Native Architecture」「以 12-EDD × E12-CTFE × HY-LTK × AES 為科研、能力生產及工程施工工具鏈」 | 上位最終定位與整合主線 |

---

## H. 未解 CR、阻斷與本 lane 限制

| CR | 內容 | 影響／解除條件 |
|---|---|---|
| CR-E12-01（CR-GU-01） | Owner ACK、K0、Frozen Oracle、repo/base SHA、權限、LKG 未凍結 | 不得正式施工／發布；Owner 簽認與可重算 manifest |
| CR-E12-02（CR-GU-02） | `E10-10T／E12-11+1／PRIOR-11+1` 名冊與遷移未核准；S12 非第 12 經；D11 治理／Profile 雙重角色須明示 | namespace 凍結與遷移測試；不得自造完整 11＋1 |
| CR-E12-03（新增） | S4 與 S5 對 IR0–IR2 定義不一致（E34） | CTFE/EDD schema owner 凍結；主藍圖保留 OPEN，不自創 IR0–IR2 映射 |
| CR-E12-04（新增） | S6「九階段」只有標題／原則，沒有九個階段清單；本報告 S0–S8 僅候選 | Owner 核准正式九階段 ↔ GI-WP ↔ Gate 表；否則只能使用 M/N/L 與 GI-WP |
| CR-E12-05（CR-GU-03） | HY-LTK rc.2 10 stale patterns、private/holdout、native adapter、issuer | 保持唯讀／FAIL-CLOSED；不得作完整語料／產品證據 |
| CR-E12-06（CR-GU-04） | HY workspace 5,796 檔、資料礦 2,953 檔、教程與私有定位的權利／供應鏈／去重未逐檔清理 | 隔離研究礦，不執行、不 import、不讀 `.pem`；只計數／hash／去重 |
| CR-E12-07（CR-GU-05） | HQMCF G0–G11／HG0–G9、CR-V701–720、獨立 bridge、新定理／Lean 未具 | HQMCF 只作可選 Profile；IR4 缺 bridge → `INSUFFICIENT_BRIDGE` |
| CR-E12-08（CR-GU-06） | 十卷教程僅 Vol-09/10 局部來源索引可核；Vol-01–08 未全文 | 教程只方法供體，需官方文件／pin／license／TRC；不可稱全量蒸餾 |
| CR-E12-09（CR-GU-07） | SUNF 16 契約／24 不變量的實機映射、ONE ECP、TQAEP、LKG 演練未完成 | 目前只 read-only typed handoff；無 native effect／product qualification |
| CR-E12-10（CR-GU-08） | A0–A4 未跑、無基線、holdout、成本品質門檻 | 全 `NOT_RUN`；不得填任何改善百分比 |
| CR-E12-11 | CKRS 請求 0.6.0 vs 實測 0.7.0；AES live binding／TRC／PA importer 未完全接線 | 僅 `TEST_ENV_ONLY`；先 freeze exact pin/doctor/TRC，再談正式 activation |
| CR-E12-12 | AES R10 Loop Audit `FAIL_CLOSED`、owner_ack=false；PA strict bundle / importer 未驗 | 不宣稱 AES 全域通過或正式 qualification；保持 HOLD |
| CR-E12-13 | ID 名稱空間重疊：AES M0–M4、施工 M0–M3、評估 A0–A4、SUNF 基線 B0–B4、舊 P0–P4、多套 Wxx | 主藍圖全部加 namespace 前綴；工作包 ID 只保留 GI-WP00–15 為 canonical |

### 本 lane 限制

- 本報告是唯讀文件研究，未執行 pytest、HY-LTK 44 tests、HQMCF 101 tests、Lean、AES/CKRS CLI、遠端 CI，也未使用網路或憑證；所有推論限於上述來源文字。
- 未逐行閱讀 S4–S6 的歷史附錄；「九階段」缺失是對本次可讀來源範圍的觀測，不代表未來 Owner 不會補入正式表。
- 任何來源中的「高可行性」「最新」「最佳」「改善百分比」「量子／意識」等詞，均未在本 lane 成為已驗證事實；正式藍圖與後續工程必須沿用 `CANDIDATE／HOLD／FAIL_CLOSED／NOT_RUN` 狀態邊界。
- 本 lane 只寫 `REPORT.md` 與 `result.json`，未更動其他 lane、canonical 主稿或任何上游來源。

## 結論

E12 工程 lane 的主線應收斂為：**AES 單一工程控制面 × AES-CKRS 研究證據 × 12-EDD／E12-CTFE 單一領域編譯候選 × E12-KAF 單一 Registry 五視圖 × PA-ASES／FDE 單一施工 Writer × SUNF-VNMCE 單一原生 Runtime（ONE ECP／Native PEP／readback／ONE TQAEP／LKG）**。可直接沿用 S3 的 GI-WP00–15、S2 的 M/N/L/R 優先 DAG、A0–A4 等預算評測及雙層 AND Gate；必須新增並凍結的是九階段正式枚舉、IR0–IR2 定義、Profile 名冊、E12-KAF 單一 schema 與跨域交接負例。現況仍應維持 `RECOMMENDED`／`CANDIDATE`／`HOLD`／`FAIL_CLOSED`，不可將文件完整度誤判為產品實作或 release 已成立。