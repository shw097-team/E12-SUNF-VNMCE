# E12-CRE × E12-KAF 工程整合藍圖：唯讀研究 lane 核心素材

- **Lane**：`e12_cre_kaf`
- **研究基準日**：2026-12-25
- **主要來源**：`source/E12-CRE V2.0 x E12-KAF_討論.md`（以下簡稱 **E12**，176,826 bytes／3,692 行，已全檔讀取）
- **上位裁決**：`AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24/deliverables/`（以下簡稱 **MR**）與 `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/`（以下簡稱 **GU**）
- **核心結論**：`E12-CRE V2.0` 作為科研引擎與 `E12-KAF` 作為單一知識／科研資產織構，架構方向 **RECOMMENDED／CANDIDATE**；可先做本機垂直切片與結構驗證，但在 Owner、名冊、權利、schema、TRC、SUNF 對接與實測未閉合前，正式部署與產品升格一律 **HOLD／FAIL-CLOSED**。

## 0. 證據標記與不可越過的邊界

本文嚴格區分四種命題狀態：

1. **【原文明示】**：直接出現在 E12 匯出討論檔的用戶文字或研究回應中。這只證明「文件明示此設計／判斷」，**不等於 Owner 已正式核簽或產品已實作**。例如 E12 L2895 自陳：「`E12-CRE 名稱、V2.0 版本線、CRE01-08、CRE-W00-11 及新增科研 Gate 均為本次提出的設計決策，尚未經 Owner 正式核准。`」
2. **【裁決明示】**：直接出現在 MR／GU 的裁決、契約或 CR 清單中；其狀態仍可能是 `ADOPT_CANDIDATE`、`CONTRACT_TO_FREEZE` 或 `HOLD`，不可把「已裁決方向」寫成「已正式發布」。
3. **【研究推論】**：本 lane 為補足施工所需的欄位、演算法或部署細節所提出，尚未凍結；必須以 schema、負向測試與獨立審查驗證。
4. **【HOLD】**：來源明示未決、未跑、未核准或禁止升格的項目。任何平均分、產量或飛輪敘事均不得抵銷 hard gate。

最上位邊界可濃縮為：**AES 是唯一工程控制面，AES-CKRS 是研究證據面，E12-EDD／E12-CTFE 是領域語義與候選編譯，E12-KAF 是單一 Registry／血緣實作，SUNF-VNMCE 是唯一 Runtime**。GU 03 L4 明示：「`核心原則：一個工程控制面（AES）、一個研究證據面（AES-CKRS）、一個單一登錄（E12-KAF）、一套領域 IR／候選編譯（12-EDD／E12-CTFE）、一個 Runtime（SUNF-VNMCE）。任何新增模組只能作視圖、adapter 或候選 Profile。`」

---

## 1. E12-CRE 的原始意圖、設計原意與升級原意

### 1.1 從靜態字典升級為動態科研引擎【原文明示】

E12 的轉折點，是把 12-EDD 由「管理既有知識的工程解碼字典」提升為能持續產生新知識與工程資產的科研引擎。E12 L1917 逐字界定：「`字典只能管理已經取得的知識；科研引擎則必須具備持續發現、研究、反證、形式化、實驗、蒸餾、工程實作與知識更新的能力。`」同時 L1919 明示兩者不是替代：「`原 12-EDD 字典應成為科研引擎的持久知識資產層，而不是繼續承擔整個研究系統的全部責任。`」

因此，E12-CRE 的原始意圖不是再開一個更大的聊天 Prompt，也不是蒐集更多經文摘要，而是把「研究經典與科學問題」接成可累積的生產鏈：**來源 → 競爭語義 → 形式化與反證 → 數理研究／實驗 → 蒸餾 → 工程編譯 → AFC 資產 → 獨立驗收 → 反饋修訂**。名稱 `E12-CRE - E12 Codex Research Engine` 是 E12 L1937 的候選名稱，並在 L1941 明示「`此名稱是本報告提出的候選命名，不是已存在的專案或已核准的正式版本。`」

### 1.2 設計原意：薄整合、按需科研責任、有限自治【原文明示】

E12 L2414 給出四項設計原則：「`建議採用 Native-first、Domain-driven、Thin Integration、Evidence-first 四項原則。`」接下來 L2416 立即限制膨脹：「`不是建立八個新的常駐 Agent 或八套微服務，而是建立八個可由 AES JIT 按需啟動的科研責任模組。`」八個編號 `CRE01–CRE08` 在 L2443 被明確降為邏輯責任編號，不是既有正式模組；L2445 更要求保留「`原 M01-M12 仍應保留為 12-EDD 知識及編譯資產層。CRE 模組只是跨越研究生命週期的工作入口，不能形成另一套重複字典。`」

三向轉譯是升級原意的核心，而非單向「經文寫程式」。E12 L2503–2507 列出「典籍 → 科學假說」「科學 → 工程」「工程 → 原始研究」；其中 L2507 逐字明示：「`工程 → 原始研究： 將實際運行、反例、資源成本與失敗案例反向追溯至原始假說與語義映射，修正研究資產。`」L2509 補充，第三方向使科研引擎能持續累積，而非每次重讀全部資料。

治理上採「一個 Owner、一個 Main、按需專家／讀寫分離 Lane」，L2548 標為「`最佳組織模型：一個 Owner、一個 Main、按需專家`」；L2573 明示角色按任務 JIT 生成、交付後釋放。無人值守仍受預授權邊界約束，E12 L2587 逐字要求：「`但預授權必須具有 Scope、期限、資源限制、允許效果及停止條件。`」不可把它解讀為無限權限或第二套長期自主 Agent 主迴圈。

### 1.3 升級原意：研究、工程、產品三種合格不可混算【原文明示】

E12 L2734–2745 提出 `CRE-G01–G12` 科研 Gate 候選，覆蓋來源、語義、競爭假說、數學、實驗、可重現、主張證據閉合、AIKD 覆蓋、AFC、AES 控制、獨立審查與 SUNF 承接。最關鍵是 E12 L2774 的狀態分離：「`科研合格、工程交付合格、產品正式升格，是三種不同的狀態。`」配套公式以 AND 邏輯表示：研究閉合需來源、語義、形式、證據、審查全真；交付需再加入 AES 與 AFC；生產需再加入 SUNF 與 Authority（E12 L2752–2772）。價值量測也拒絕以 Agent 數量、工時或文件數冒充成果，改用 Source Coverage、Semantic Fidelity、Claim Evidence Closure、Reproduction Rate、Counterexample Detection、AFC Reuse Rate、Regression Rate、Cost per Qualified Asset、Owner Intervention Rate、Native Acceptance Rate（E12 L2782–2791）。

施工上，E12 提出 `CRE-W00–W11`（L2703–2718）與 `KAF-W00–W11`（L3595–3606），但這些均是研究建議，不是正式排程器；MR 04 L70–73 明確把 `GI-WP00–15` 保留為 canonical 工作包命名空間，`CRE-W`／`KAF-W` 只作視圖或別名。

---

## 2. E12-KAF 的定位、五類資產與 Registry 契約

### 2.1 定位：不是第五套平台，而是 E12-CRE 的持久資產織構【原文明示】

E12 L2985 的架構裁決是：「`更適合單人 Owner 的方案是：`」接續「`一套統一科研資產織構，五類邏輯資產庫，多種可重建的檢索與圖譜投影。`」L3030–3032 更給出定位：「`本次建議將這套基礎設施暫稱為 E12-KAF（Knowledge & Artifact Fabric，知識與科研資產織構）。`」「`它是 E12-CRE 的內部領域資產層，不是另一套 Agent OS、另一個 AES，也不是另一套 SUNF Runtime。`」

邊界有兩條明確否定句：

- 不成為第二套 12-EDD：E12 L3493 明示「`12-EDD 是知識與工程資產的領域規格；E12-KAF 是該規格的持久化與查詢實現。`」
- 不成為第二套 CKRS：E12 L3501 要求「`E12-KAF 應直接消費 CKRS 產物及其來源契約，而不是另外開發一套通用知識蒸餾框架。`」L3503 界定真正自研處是 E12 專域資產身份、語義映射、算法資格、跨資產依賴與 SUNF 承接契約。

### 2.2 五類邏輯資產【原文明示】

E12 L3196–3200 的表格明定五類邏輯庫的權威內容與建議實體儲存：

| 邏輯資產 | 權威內容（E12 明示） | 建議實體儲存（E12 明示） | 工程解讀 |
|---|---|---|---|
| **Knowledge** | 術語、知識正文、主張、來源（L3196） | Markdown／JSON／TEI | 可閱讀的知識正文與主張，不直接等於可執行能力 |
| **Algorithm** | 數學模型、算法契約、複雜度、適用域（L3197） | Git＋結構化 Metadata | 保存「為何可解、成本多少、在何域有效」 |
| **Function** | 函數簽章、輸入輸出、不變量（L3198） | 原生程式庫＋符號索引 | 保存介面契約與前置／後置／作用 |
| **Code** | 實際代碼、依賴、測試（L3199） | Git Repository | 可重現的具體實作，不自動升格為 ACTIVE |
| **Data** | 原始數據、實驗結果、衍生數據（L3200） | Parquet／JSON／原始檔案 | 支撐或否定算法效益與科學主張的證據資料 |

Algorithm 與 Function 不能以一般程式庫目錄取代：E12 L3218–3228 要求演算法／函數記錄 Input／Output Types、Preconditions、Postconditions、Invariants、Complexity、Domain（R／QI／Q 適用域）、Side Effects 與 Qualification。E12 L3229 明言：「`這是 E12-CTFE 及原 Engineering Navigator 的重要專域價值，不應被一般向量資料庫取代。`」

### 2.3 單一 Registry、append-only、typed lineage、Temporal／Version、staleness 與衍生視圖

**單一 Registry【原文明示＋裁決明示】**：E12 L3188 先說「`統一資產身份及血緣，使五類資產可以互相導航。`」L3190 再收斂：「`因此應採用統一資產 Registry，再建立不同用途的查詢視圖。`」MR 03 L19–21 的架構圖也固定為「`E12-KAF（單一 append-only Registry）`」「`Knowledge / Algorithm / Function / Code / Data 五類邏輯視圖`」「`derived: Wiki / FTS / Graph / DuckDB 可按需要重建`」。

**append-only 與版本規則【裁決明示，尚屬候選契約】**：GU 03 L77 明定：「`append-only、不可後寫覆蓋；同 stable_id 的 revision 單調增加，parent_digest 必須指向前版；同 stable_id + 同 revision 而 digest 不同 → QUARANTINE；REVISED／REVOKED 沿 typed edges 令所有下游 STALE；舊 receipt 不得跨版本沿用。`」這代表一筆歷史 revision 不能被原地改寫；若狀態、資格或撤回改變，必須追加新事件／新 revision，舊版仍保留可審計。

**record envelope【裁決明示】**：GU 03 L76 的最小欄位為 `stable_id / profile / revision / parent_digest / kind / claim_scope / sources[] / typed_dependencies[] / status / access_scope / rights_ref / valid_from / valid_to / observation_time / reviewer_receipt_refs / revoke_ref`。其中 `valid_from`、`valid_to`、`observation_time` 已隱含時間維度：來源或語義的有效期間、觀測時間，不得與 ingest 時間或版本號混為一談。

**【研究推論】雙時間與事件投影**：本 lane 建議把 `valid_from`／`valid_to` 解讀為「內容／語義有效期間」，`observation_time` 為「證據被觀測或來源發布時間」，另在衍生投影保存 `recorded_at`（append ledger 落帳時間）。查詢以 `as_of` 重放事件產生 `effective_status`，而不是原地修改 `status`。原因是 GU 03 L76 同時要求 envelope 有 `status`、`reviewer_receipt_refs`、`revoke_ref`，若它可被原地覆寫就違反 append-only；以「不可變 revision 記錄 ＋ 追加資格／撤回／stale 事件 ＋ 可重建投影」才能同時滿足兩者。此點尚未凍結，列入新增 CR。

**typed lineage 與 staleness 傳播【原文明示＋研究推論】**：E12 L3204 列出候選 typed edges：`DERIVED_FROM`、`IMPLEMENTS`、`CALLS`、`DEPENDS_ON`、`VALIDATED_BY`、`CONTRADICTS`、`SUPERSEDES`，並在 L3206 提醒正式導入前要對照既有 EDD Record 與 AES 契約。E12 L3574–3577 又明列自動處置：新來源更新「保存新版本、標記受影響資產」、算法發現反例「標記資格、傳播下游影響」、代碼依賴更新「重新分析受影響符號及回歸」。本 lane 建議的傳播演算法【研究推論】為：

1. 每條 dependency edge 固定記錄 `from_id/revision/digest`、`to_id/revision/digest`、`type`、`scope`、`requiredness`、`polarity`；不得只記裸 ID。
2. 上游 `REVISED`、`REVOKED`、`CONTRADICTED` 或來源版本撤回，追加 `INVALIDATION_EVENT`，沿反向 typed edges 找受影響下游。
3. 僅當 `scope` 相交且邊之契約要求該上游時，下游投影為 `STALE`；`CONTRADICTS` 邊需進 `CONFLICTED` 隔離，不以平均分覆蓋。
4. 單一版本內的證據依賴圖必須無循環（E12 L640：「`單一版本內：非循環的證據依賴`」）；跨版本回饋允許另建 `feedback_to_revise` 邊（E12 L646），不與依賴圖混成一個循環圖。
5. 舊 gate receipt 若 `subject_digest` 與新 revision 不符即失效；下游須重跑適用 Gate，不得沿用舊 PASS。

**狀態與自成長【原文明示】**：E12 L3165–3174 區分 `RAW`（原始來源）、`CANDIDATE`（AI 提取／轉譯候選）、`SUPPORTED`（具支持證據）、`QUALIFIED`（通過指定領域驗收）、`CONFLICTED`（未解反證）、`STALE`（上游或依賴已變更）、`REJECTED`（被反證或不符合契約）、`SUPERSEDED`（已有合格後繼版本）。L3157–3160 警告錯誤 AI 內容若保存後被再次引用，會累積成知識污染；L3176 因而明示：「`自成長應是合格知識與能力的增長，而不是文件數量的增長。`」MR 04 L14 再限定：`RAW/CANDIDATE` 非 release，`SUPPORTED` 僅研究支持、不是系統 PASS，`QUALIFIED` 需要 scope、gate、receipt 與期限，`STALE/CONFLICTED` 必須隔離或降級且禁止覆寫 ACTIVE。

**【HOLD／內部不一致】**：E12 L3665 自稱本次新增「`六層知識架構`」，但 E12 L2985、L3182–3200、L3620–3624 均一致採「五類邏輯資產（Knowledge/Algorithm/Function/Code/Data）＋統一 Registry ＋多種衍生視圖」。本 lane 判定正式工程應以五類邏輯資產為分母，並要求 Owner／架構師確認 L3665 是否為筆誤或另有未展開第六層；不得默默把第六層補成事實。

**索引與衍生視圖【原文明示】**：E12 L3517–3546 建議的本地目錄包含 `corpus/`、`knowledge/`、`assets/{algorithms,functions,code,datasets}/`、`research/{hypotheses,protocols,experiments,results}/`、`registry/`、`indexes/`、`evidence/`、`tests/`、`adapters/sunf/`；L3549 明示：「`其中 indexes/ 屬於可重建的衍生索引，不應成為原始資料的唯一副本。`」L3551 又限制大型科研數據不要全塞入 Git 歷史。故 Wiki、FTS／向量、圖投影、DuckDB materialized views 皆屬可刪除重建的查詢加速層，不能反向成為 authority。

---

## 3. E12-CTFE、IR、Engineering Navigator 與 AFC 身份

### 3.1 D0–D7 雙階段編譯【原文明示】

E12 L374–412 把工程編譯拆成兩個階段，且 L412 自陳：「`依全域整合藍圖 §4.3。D0-D7 為候選工程流程，不代表各階段已完成生產實作。`」

| 階段 | 決策點 | E12 明示名稱 | 輸出焦點 |
|---|---|---|---|
| 第一階段：典籍／文獻 → 工程形式規格 | D0 | 來源固定（L376–378） | 原始版本、授權、定位、digest |
|  | D1 | 詞義辨識（L380–382） | 多義、語境、競爭解釋 |
|  | D2 | 關係與模式（L384–386） | REL／PAT／ARC 候選 |
|  | D3 | 工程規格（L388–390） | type、pre/post、invariant、effects |
| 第二階段：工程規格 → 算法／函數／代碼 | D4 | 數理模型（L396–398） | 定義域、形式模型、定理／反例 |
|  | D5 | AFC 生成（L400–402） | Algorithm／Function／Code 候選 |
|  | D6 | 雙向追溯（L404–406） | 實作↔規格↔來源反查 |
|  | D7 | 獨立准入（L408–410） | 資格與獨立收據；不等於 Runtime 權限 |

E12 L418 是防止「為覆蓋率硬造程式」的硬反例：「`而且不是每句經文都必須產生一個函數。 有些句子只是文學敘事、宗教教義、歷史資訊，或對工程沒有合法映射；這些情況必須能輸出 NOT_APPLICABLE、AMBIGUOUS、REJECTED，而不是為了達成覆蓋率強行發明程式。`」

### 3.2 IR0–IR4：原文明示範圍與缺口【原文明示＋研究推論】

E12 直接提到「`CTFE IR0-4、D0-D7、競爭語義與數理分型`」（L1553）以及「`CRE03 ... LEX／REL／PAT／ARC、IR0-3`」「`CRE04 | IR3、數理假說 | IR4、形式模型、定理、反例`」（L2436–2437）。前者把 IR0–IR3 放在語義抽取階段，後者把 IR3 定義為工程契約載體，IR4 放在數理模型／定理／反例階段。GU 03 L87–88 進一步裁決：`IR0–IR4` 是「`共同 typed intermediate representation`」，是不可另造 `IR5` 的唯一層序；`IR4` 是「`量子候選域 guard`」，必須有 approved bridge、CP/TP/TNI 與 independent review，缺任一即 `INSUFFICIENT_BRIDGE`，classical-only 不得冒充量子成果。

然而，**E12 未逐行展開 IR0、IR1、IR2 的正式名稱**。本 lane 不把早先報告的七階段（SOURCE→LEX→REL→PAT→ARC→FORM→SPEC）硬貼成已核准 IR 名稱，而只提出候選映射供 schema 階段凍結：

| IR | 【研究推論】暫定語義 | 明示依據 |
|---|---|---|
| IR0 | 固定來源與 span 定位 | L374–378、L1553；需 schema 凍結 |
| IR1 | 詞義／sense 與競爭解釋 | L380–382、L2436；需 schema 凍結 |
| IR2 | 關係／模式候選 | L384–386、L2436；需 schema 凍結 |
| IR3 | 有型別工程契約（type、pre/post、invariant、effects） | L1289、L2437 明示 |
| IR4 | 數理／量子候選域形式模型與 guard | L2437、GU 03 L88 明示 |

所以，IR0–IR2 的命名與欄位、IR3→IR4 的橋接條件、以及 classical-only 與 Q-domain 的分相，均列為 **schema 凍結前的研究推論／HOLD**。

### 3.3 Engineering Navigator：決策樹，不是關鍵詞直出程式碼【原文明示】

E12 L436 先定義目的：「`12-EDD 的 Engineering Navigator 是值得優先保留的核心設計。`」L438 否定錯誤直覺：「`它並不是搜尋到某個名詞就直接產生代碼，而是按照實際需求，在已有資產中尋找最小充分解法。`」L442–447 列出六種決策：

1. `REUSE`：先找已合格且適用相同需求的既有能力。
2. `ADAPT`：既有功能可透過契約適配。
3. `COMPOSE`：多個能力有共同可行解。
4. `EXTEND`：已有能力存在明確可界定缺口。
5. `RESEARCH`：來源、證據或功能仍不充分。
6. `REJECT`：不合法要求。

本 lane 提醒【研究推論】：這是依賴條件的決策程序，不應實作成「每個需求都必須跑完 REUSE→ADAPT→COMPOSE→EXTEND→RESEARCH 五個階段」的強制漏斗；一旦前項成立即停止，無合法映射直接 `REJECT`，避免無謂推理成本。

### 3.4 AFC 三元組與 asset identity【原文明示＋研究推論】

E12 L424–426 對 AFC 分型非常清楚：

- **Algorithm**：有終止條件、資源約束及正確性條件的計算步驟（L424）。
- **Function**：有入參、出參、前置條件、後置條件及作用規格的功能契約（L425）。
- **Code**：函數的具體軟體實作，包含版本、依賴、授權與可執行測試（L426）；L428 舉例可為 Python 模組或既有函式庫 Adapter。

E12 L428 另外否決把三者壓扁：「`同一個算法可由不同語言實作；同一函數契約也可具有多種算法候選。`」L430 又排除其他大型產物：「`而 Agent、模型訓練、Plugin、OS Module、Model Fabric 等更複雜的產物，都不等於單一 AFC。`」

E12 L1218–1241 提供 `E12_ENGINEERING_HANDOFF` 候選 JSON，其中已有 `asset_id`、`asset_revision`、`asset_type`、`source_refs`、`sense_refs`、`ir_refs`、`algorithm_ref`、`function_contract_ref`、`code_ref`、`evidence_refs`、`oracle_ref`、`tool_obligations`、`scope_ref`、`grant_ref`、`acceptance_refs`、`qualification` 與 `product_effect_authority: false`（L1221–1239）。但 L1243 明示：「`上述為本報告提出的增量接口候選，並非 AES 0.9.0 已內建的正式 schema。`」

**【研究推論】asset identity 最小構成式**：本 lane 建議以 `asset_key = (profile, stable_id, kind, revision, record_digest)` 作內容身份，其中：

- `stable_id` 是跨 revision 不變的邏輯資產 ID，不以檔名、函數名或 Git path 代替。
- `kind` 至少區分 `KNOWLEDGE | ALGORITHM | FUNCTION | CODE | DATA`；AFC 三元組必須分開存，不可用單一 `FUNCTION` 記錄承載算法契約與原始碼。
- `revision` 為單調整數，`parent_digest` 指向同 `stable_id` 前版；`record_digest` 由 canonical JSON 計算。
- `Code IMPLEMENTS Function`、`Function REALIZED_BY Algorithm`（或反向 typed edge）允許多對多；避免把「同一演算法多語言實作」或「同一函數契約多演算法候選」壓成 1:1。
- `qualification` 不屬於 identity；同一資產可有不同 scope／gate receipt／expiry 的資格投影。

此身份式與關聯基數尚未凍結，需納入 schema 與負向測試。

---

## 4. 工具鏈／平台選型：Local-first、Thin Integration、按需擴展

### 4.1 版本基線必須分時【裁決明示】

E12 內的研究回應以歷史上位基線撰寫，當時文字出現 `AES 0.9.0／AMBP r10`、`CKRS 0.6.0`（E12 L1037、L1712）。但 MR 00 L16 已記錄本次實跑工具鏈為 `AES 1.0.0 / AMBP 2026.12.23-r14 / CKRS 0.7.0`，MR 04 L22 也明確裁決：「`版本按時間分開；本輪另行執行並留證，不回填歷史，也不把歷史 own receipt 當本輪結果`」。因此：

- **不可**把 E12 裡的 AES 0.9.0／CKRS 0.6.0 直接當成本藍圖現行工具版本。
- **也不可**把 MR 的 AES 1.0.0／CKRS 0.7.0 收據，冒充 E12-CRE 目標宿主已通過相容性驗收；仍需 TRC／Activation 證據。

### 4.2 建議技術棧與角色【原文明示＋裁決明示】

| 層 | 優先／候選 | 邊界與理由 |
|---|---|---|
| Agent 宿主 | **Codex Native**：Goals、CLI、SDK、app-server、原生沙箱、skills | 不自造主迴圈；E12 L2052–2060、L2847；但不代表 Goals 可越過 Owner 或無限期背景運行 |
| 工程控制 | **AES 1.0.0 / r14**：Goal、PlanRevision、Lane、Grant、EDD／RCC／TRC／JIT、Receipt | 唯一工程控制面；local receipt 僅 `TEST_ENV_ONLY`；不得簽 SUNF lease |
| 研究證據 | **AES-CKRS 0.7.0**：research、knowledge search、evidence verification、反證、AIKD | 唯一研究證據面；不頒產品權限 |
| 領域編譯 | **E12-CTFE**；Python／JSON Schema／Pydantic | MR 03 L58；只輸出候選 IR／AFC，不建立第二 compiler |
| 資產 Registry | **Git＋Markdown／JSON／TEI＋SQLite／FTS5**；QMD 混合檢索優先接 CKRS | MR 03 L59；單 Owner、可攜、索引可重建；大規模需求前不先 Neo4j |
| 原始語料 | CBETA XML P5、SuttaCentral、ctext、arXiv、OpenAlex、Crossref、Zotero；Docling／GROBID 候選 | E12 L2353–2368、L3240–3246；版本、授權、定位先於下載；JSON/XML 結構優先 |
| 資料與分析 | DuckDB＋Parquet；大型原始檔走外部資料管理（DVC 按需） | MR 03 L60；非 authority store；不把二進位全塞 Git |
| 代碼圖譜 | Tree-sitter、LSP、ctags、SCIP；Semgrep／CodeQL、ripgrep 候選 | E12 L3267–3281；呼叫／符號圖由編譯器、語法樹、語言服務、靜態分析生成，不靠 LLM 猜 |
| 數學／形式 | SymPy、NumPy／SciPy、NetworkX、Z3、Hypothesis；Q 域加 QuTiP／Qiskit／PennyLane；Lean4＋Mathlib4 | E12 L2332–2349；按 domain gate／TRC 選用，非全量部署；Lean 只證形式命題，不證經典原義 |
| 實驗／可重現 | Git、pytest、mise／uv、Jupyter、Papermill、DVC、MLflow、Snakemake、GitHub Actions（按需） | E12 L2372–2386；Snakemake 只管科學計算子 DAG，MLflow 只記實驗，不得接管 AES 或成為語義權威 |
| 科研方法供體 | CKRS AIKD；ARIS selected methods（Citation Audit、Experiment Integrity、Paper／Numeric Claim Audit） | E12 L2140–2155；ARIS full runtime NOT_INSTALLED；不重複導入完整 AI Scientist Framework |
| 排程／觀測 | Codex 宿主 Automations 或 OS 排程或 GitHub Actions「擇一」；Temporal 只在規模證據出現後候選 | E12 L2603；MR 03 L65；不建第二排程器 |

### 4.3 明確不選／延後【原文明示＋裁決明示】

1. **五套獨立資料庫／五套圖譜引擎**：E12 L2981、L3182–3190、L3623–3624 否決；維護成本高且切斷統一身份／血緣。
2. **第二套 Agent OS／Runtime／Scheduler**：MR 03 L73、GU 00 L24；包括直接導入 LangGraph、OpenClaw、Supervisor 作為核心宿主。E12 L3308–3352 把它們降為方法／教程參考，不作核心。
3. **初期完整 GraphRAG＋專用圖資料庫**：E12 L3375–3388 指其索引、模型調用、同步與維護成本高；先 Wiki＋QMD＋SQLite＋代碼索引，圖需求以實測驅動再擴展。
4. **GraphRAG／LightRAG／Graphiti／Neo4j 全量並裝**：E12 L3261–3263 指責任重疊；只能擇一主方案或等需求證明。
5. **未取得規模證據就微服務、K8s、GPU 化**：MR 03 L77 明列拒絕。
6. **把 HQMCF 或 HY-LTK 升格為核心／Runtime／新物理定律**：MR 00 L32–33、GU 02 L62–63；只作從屬 Profile／adapter／domain guard。

---

## 5. 部署架構：四平面、兩類閉環、先本機後服務

### 5.1 邏輯部署【裁決明示】

```text
Owner / GENIE（意圖、Scope、預算、權利、K0/Oracle、最終升格）
        │
        ▼
AES 工程控制面（唯一）
  GoalCard → PlanRevision → LaneMatrix → ExecutionGrant/Lease → Receipt
  ├─ AES-CKRS 研究證據面：Brief / JIT / claims / counterevidence / audit
  ├─ Codex Native / PA-ASES / FDE：唯一 canonical writer（需合法 Grant）
  └─ 12-EDD / E12-CTFE 領域編譯：D0–D7；IR0–IR4；Navigator；AFC 候選
              │ typed records（非授權）
              ▼
E12-KAF（單一 append-only Registry）
  Knowledge | Algorithm | Function | Code | Data
  typed lineage / revision / temporal / staleness
  derived: Wiki / FTS / Graph / DuckDB（可刪除重建）
              │ HandoffEnvelope（grants_authority:false）
              ▼
SUNF-VNMCE V2.0-HMGF（唯一 Runtime）
  ONE ECP / Native PEP → EffectIntent → readback → EffectReceipt
  → ONE TQAEP 獨立驗收 → LKG / Owner release
```

E12 L1169 的核心不變量是：「`AES 的工程閉環和 SUNF 的產品閉環必須分開。`」E12 L1164–1167 把架構分成工程控制平面、知識與轉譯平面、原生產品平面、驗收與演化平面。箭頭只代表資料流，不授予權限；必須保留此語義。

### 5.2 實際部署建議【研究推論】

1. **初期單機／單 repo**：採 E12 L3512–3546 的本地目錄；Main 為唯一 canonical writer，研究 Lane 唯讀，實驗 Lane 用隔離 worktree，Review Lane 不共用作者上下文。
2. **Registry 實體**：`registry/ledger/` 存不可變 envelope JSON（或以內容 digest 命名）；`registry/events/` 追加資格、撤回、stale 事件；SQLite 建 metadata、唯一鍵、查詢索引與 FTS5；`indexes/` 存可重建衍生索引與 build manifest。
3. **防雙寫**：KAF 只為研究候選與工程合格資產之權威登錄；SUNF SUNDF 才持有 Runtime state、EffectIntent、EffectReceipt 與 reconciliation。KAF 只保存對外 digest/ref／已封存 receipt 副本，不雙寫 Runtime 事實（MR 04 L29–34；GU 03 L42）。
4. **可重建索引**：衍生索引必須記 `index_build_id`、`source_snapshot_digest`、`builder_version`、`generated_at`、`as_of`；刪除後可從 ledger＋raw blobs 重建並比對 digest。此為研究推論。
5. **擴展門檻**：先以 SQLite／FTS5／DuckDB／NetworkX 足夠；只有查詢延遲、圖規模、同步成本或成本／品質評測證明瓶頸，才評估 Neo4j、Qdrant／LanceDB、Temporal 等服務。不得先買服務再找問題。

---

## 6. Schema／Envelope 草案（研究推論，非核准規範）

> **警告**：以下只為施工討論草案。正式 schema 必須由 PA-ASES／OpenSpec 編譯、凍結版本，並以 JSON Schema／Pydantic＋正反例測試；不得以此替代既有 `upgrade-contract-v1` 或自行創造權威。

### 6.1 KAFRecordEnvelope 0.1-candidate

對齊 GU 03 L76 明示欄位，另加最小 payload digest 與 record_type（標記為推論擴充）：

```json
{
  "schema_version": "0.1-candidate",
  "stable_id": "E12-AFC-FN-000001",
  "profile": "E12-11+1",
  "kind": "FUNCTION",
  "record_type": "FUNCTION_CONTRACT_CANDIDATE",
  "revision": 1,
  "parent_digest": null,
  "claim_scope": "TEST_ENV_ONLY",
  "status": "CANDIDATE",
  "sources": [
    {
      "source_id": "B07-AUTHORIZED-SPAN-0001",
      "relative_path": "corpus/classics/...",
      "sha256": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
      "bytes": 1234,
      "lines": 20,
      "locator": "line:10-15",
      "rights_ref": "RIGHTS-0001"
    }
  ],
  "typed_dependencies": [
    {"type": "DERIVED_FROM", "target_id": "E12-IR3-000001", "target_revision": 1, "target_digest": "<sha256>"},
    {"type": "IMPLEMENTS", "target_id": "E12-AFC-ALG-000001", "target_revision": 1, "target_digest": "<sha256>"}
  ],
  "access_scope": "LOCAL_RESEARCH_ONLY",
  "rights_ref": "RIGHTS-0001",
  "valid_from": null,
  "valid_to": null,
  "observation_time": "2026-12-25T00:00:00Z",
  "reviewer_receipt_refs": [],
  "revoke_ref": null,
  "payload_digest": "<sha256(canonical_json(content))>",
  "content": {
    "input_types": ["Graph", "FailureNode", "Scope"],
    "output_types": ["NodeSet"],
    "preconditions": ["FailureNode is a node of Graph"],
    "postconditions": ["returned nodes lie on dependency ancestry within Scope"],
    "invariants": ["read_only", "deterministic"],
    "effects": []
  }
}
```

**必要規則（研究推論＋裁決明示）**：

- envelope 必填欄位至少覆蓋 GU 03 L76；`kind` 限五類之一，`record_type` 可分亞型。
- `stable_id` 同一邏輯資產不變；`revision` 為正整數；`parent_digest` 首版為 `null`、其後指向前版 digest。
- `payload_digest`／`record_digest` 以 UTF-8 canonical JSON 計算；同 `(stable_id, revision)` 而 digest 不同時拒絕寫入並隔離（對齊 GU 03 L77）。
- `status` 不原地改寫；資格、撤回、stale、supersede 以追加事件記錄，再由可重建視圖投影。
- `sources[]` 不得為空；未授權來源不得入庫；`rights_ref` 空缺即 `QUARANTINE`。
- `qualification` 不寫死在 identity 中；需 scope、gate receipt refs、expires_at 與獨立 reviewer id。

**已發現的 schema 缺口【HOLD】**：`GU deliverables/contracts/upgrade-contract-v1.schema.json` L161–170 的 `UpgradeRecord.status` enum 只列 `CANDIDATE / HOLD / FAIL_CLOSED / STALE / QUARANTINE / SUPERSEDED / OPEN`，尚未包含 E12 L3167–3174 與 MR 04 L40–49 的 `RAW / SUPPORTED / QUALIFIED / CONFLICTED / REJECTED`。在完整狀態 enum、事件投影與 mapping 凍結前，不得宣稱 schema 已承載完整八態。

### 6.2 HandoffEnvelope 0.1-candidate（KAF → SUNF）

對齊 GU 03 L100、L118 與 E12 L1218–1243：

```json
{
  "handoff_id": "HO-20261225-0001",
  "from_domain": "E12_KAF",
  "to_domain": "SUNF_VNMCE",
  "work_order_ref": "WO-0001",
  "subject_digest": "<sha256 of requested asset set or record digest>",
  "records": ["E12-AFC-FN-000001@1#<record_digest>"],
  "contract_versions": {
    "kaf-record-envelope": "0.1-candidate",
    "sunf-handoff": "CANDIDATE"
  },
  "inputs": ["ir3_fixture"],
  "outputs": ["read_only_candidate_package"],
  "evidence_refs": ["EV-0001", "GATE-RECEIPT-0001"],
  "open_crs": ["INT-CR-03", "INT-CR-04", "INT-CR-08"],
  "requested_authority": "READ_ONLY",
  "grants_authority": false,
  "expires_at": "2026-12-26T00:00:00Z"
}
```

`requested_authority` 只可為 `NONE / READ_ONLY / ENGINEERING_BUILD / RUNTIME_EFFECT` 之一，且 `grants_authority` 必須為 `false`；SUNF 的准入、作用與驗收仍自行透過 ONE ECP／Native PEP／TQAEP 判定。E12 L1239 的 `product_effect_authority:false` 與 GU schema L262–264 `grants_authority:const false` 方向一致。

### 6.3 狀態投影與 stale 事件草案【研究推論】

建議追加三種不可變事件（命名為草案）：

```json
{"event_type":"QUALIFICATION_GRANT","subject_digest":"<...>","scope":"...","gate_receipt_refs":["..."],"expires_at":"...","reviewer_id":"..."}
{"event_type":"REVOCATION","subject_digest":"<...>","reason":"SOURCE_REVOKED","authority_ref":"...","effective_at":"..."}
{"event_type":"STALE_NOTICE","subject_digest":"<...>","cause_digest":"<...>","dependency_path":["..."],"required_action":"REVALIDATE"}
```

`effective_status(as_of)` 由 ledger 重放；`STALE` 只沿已宣告 typed edges 傳播，不跨 Profile 無條件擴散。此設計解耦「不可變歷史」與「當前資格」。

---

## 7. 施工 DAG、退出條件與回退

下表的 `Stage 0–Stage 8` 是本 lane 的整合視圖；其依據為 MR 06 W0–W9、MR 04 L68–73 的別名對照、E12 `CRE-W00–W11` 與 `KAF-W00–W11`。此表**不是第二排程器**，正式施工仍以 AES Goal／Plan／Grant 執行，`GI-WP00–15` 保留 canonical 命名。

| 階段 | 對應 | 依賴 | 主要產物 | 退出條件（必須全真） | 回退／失敗處置 |
|---|---|---|---|---|---|
| **Stage 0 基線凍結** | MR W0；KAF-W00；CRE-W00 | 無 | GoalCard、Owner atoms、source manifest、權威矩陣、名冊、K0/Oracle、權利與版本鎖 | Owner／K0/Oracle／repo baseline／`E12-11+1` 名冊／授權範圍全部可重算；未決 CR 明列 | 保留唯讀舊基線；不啟動下游 |
| **Stage 1 來源與權利 registry** | MR W1；KAF-W01–W02 | Stage 0 | Source Registry、原件 hash/bytes/lines、版本、授權、重複與可執行風險標記、本地 corpus | 每來源有 SHA／version／rights／locator／duplicate status；零未授權執行；不整庫入 KAF | 丟棄衍生索引；原件不動 |
| **Stage 2 最小 E12-KAF** | MR W2；KAF-W03–W06 | Stage 0、Stage 1 | KAF envelope schema、append ledger、五類視圖、typed edges、staleness 投影、衍生索引重建器 | schema＋負向測試；同 ID 同 rev 異 digest → QUARANTINE；stale 遞迴閉包；索引可由 ledger 重建 | 回舊唯讀索引；保留 ledger raw |
| **Stage 3 第一條垂直切片** | MR W3；KAF-W04–W07；CRE-W03–W05 | Stage 1、Stage 2 | 授權 span → claim → IR0–3 → AFC 候選 → KAF record → fixture／負例 → fresh review → SUNF 唯讀 HandoffEnvelope | 全程 `TEST_ENV_ONLY`、無 native effect；每跳可追 digest；負例（缺來源、同詞強制單義、無映射）全拒 | 移除候選切片，下游標 STALE |
| **Stage 4 CTFE＋Navigator 參考實作** | MR W4；CRE-W03–W06 | Stage 2、Stage 3 | D0–D7、IR0–IR4 fixtures、競爭語義、NOT_APPLICABLE／AMBIGUOUS／REJECT、六種 Navigator 決策、AFC triad identity | 型別完整；拒絕不合法映射；IR4 缺 bridge／CP-TP-TNI／獨立 review 即 `INSUFFICIENT_BRIDGE`；不以單詞直出程式碼 | 回候選規格；關閉未通過 Profile |
| **Stage 5 Handoff／准入 harness** | MR W5；KAF-W11；CRE-W10 | Stage 3、Stage 4 | KAF→SUNF typed handoff、16 契約／24 不變量映射（域）、effect idempotency／readback 演練、TQAEP／LKG 回退演練 | `requested_authority` 不等於授權；`UNKNOWN` 先對帳；`APPLIED` 必 readback；獨立 reviewer；rollback 可重放 | 撤銷候選交接；保留 LKG；必要時隔離 |
| **Stage 6 可選 Profile 接線** | MR W6–W7；KAF-W03；CRE-W04 | Stage 1、Stage 4 | HY-LTK 唯讀 adapter；HQMCF 可選 math guard（僅在被授權時） | HY 只 typed refs／delta／counterexample，不派工／訓練／發布；HQMCF 各 FAIL-CLOSED gate 原樣保留 | 關 adapter／math guard；原件唯讀 |
| **Stage 7 等預算評測** | MR W8、CRE-W09–W11 | Stage 3–Stage 6 | A0–A4 等預算 arm、預註冊 holdout、成本／品質／回歸／安全／回退指標 | 全部先標 `NOT_RUN`；達 Owner 事前門檻才擴大；任何安全違規或未對帳 UNKNOWN 即停 | 回 A0／A1 或 LKG；不得先填改善百分比 |
| **Stage 8 產品化決策** | MR W9（REJECT 自動升格）；SUNF TQAEP | 全部以上＋SUNF 原生證據 | ReleaseDecision、Owner ACK、獨立 TQAEP、LKG、正式版 | 所有必要 Gate 精確 true＋Owner ACK＋無 local-only marker；任何 `HOLD`／`MISSING`／`BLOCKED` 即 `FAIL_CLOSED` | 保持 HOLD／回 LKG；禁止自動升格 |

**Gate 合取**：研究閉合、交付閉合、生產閉合不得平均（E12 L2752–2772）；上位版本亦要求 `ReleaseEligible` 為 `G_AES ∧ G_EDD ∧ G_CTFE ∧ G_SUNF ∧ G_Legacy ∧ G_Owner`（E12 L1621–1627）。MR 06 L60 明示「`所有 A0–A4 未跑即 NOT_RUN，不得填寫節省比例或成功率。`」目前本 lane 也未執行任何 A0–A4，故不得提供效率百分比。

---

## 8. 反例、風險與未解 CR

### 8.1 必須保護的關鍵反例

| 反例 | 正確裁決 | 依據 |
|---|---|---|
| 每句經文都產生函數 | `NOT_APPLICABLE / AMBIGUOUS / REJECTED` 合法；不硬造程式 | E12 L418 |
| 搜尋到名詞即生成代碼 | Navigator 先找最小充分現成能力；不合法 `REJECT` | E12 L438–447 |
| 同一 stable_id＋同 revision＋不同 digest | `QUARANTINE`，不可覆寫 | GU 03 L77 |
| 上游撤銷／修訂但不傳播 stale | `STALE_VIOLATION`，下游不得沿用舊 PASS | MR 06 L40；E12 L3574–3577 |
| 兩份同源鏡像當作兩個獨立證據 | 降為同一來源；不承認獨立性 | E12 L210；MR 06 L36 |
| AIKD 蒸餾摘要升格為原典或 Normative Requirement | 蒸餾只是加速處理，不得取代 source span 或自動升格 | E12 L1332–1334 |
| 代碼測試通過就當成完整語義正確／產品合格 | 只證明特定測試範圍；語義、工程、產品分軸 | E12 L1667、L1135–1137、L1754–1776 |
| LLM 讀碼猜呼叫圖 | 應由編譯器／語法樹／LSP／靜態分析產生 | E12 L3279–3281 |
| 五套獨立 DB／GraphRAG 全棧先行 | 單一 Registry＋可重建投影；按規模與實測再擴 | E12 L2981、L3182–3190、L3375–3388 |
| 把教程／下載程式碼直接當規範或執行 | 只作 Support／Method Donor；隔離、不執行、不整庫入 KAF | E12 L3308–3352；GU 02 L58–64 |
| AES engineering grant 當 SUNF runtime lease | `DENY`；SUNF 須自行准入 | GU 00 L24；MR 04 L33–34；MR 09 L17 |
| `UNKNOWN` 外部效果盲重試 | `SAFE_HOLD` 先對帳；未 readback 不得 APPLIED | GU 02 L66；MR 06 L45 |
| 未跑 A0–A4 就宣稱效率提升 | `NOT_RUN`；不得填比例 | MR 06 L52–60；E12 L3420–3466 的滑桿示意非實測 |
| 把歷史 AES 0.9／CKRS 0.6 當現行 | 版本分時、保留歷史；不使用舊收據冒充本輪 | MR 04 L22；MR 00 L16 |

### 8.2 主要工程風險

1. **來源與權利風險**：典籍版本、異文、授權與存取範圍未核，可能導致入庫即侵權或引用失真（MR 09 INT-CR-06）。
2. **語義超譯風險**：典籍→科學→工程的類比若無分層，容易把工程投影誤寫成歷史作者原意、物理定理或已驗證機制（E12 L2259–2276、L2536）。
3. **知識污染風險**：AI 候選被蒸餾後再餵回模型，形成自我強化錯誤；必須以狀態機、來源 span、獨立 reviewer、反證保留控制（E12 L3157–3176）。
4. **版本漂移與 stale 漏傳**：typed edge 缺 scope／digest 或繞過 KAF 直接修改下游，會使舊 receipt 被錯用。需 schema 驗證與 negative tests。
5. **安全執行風險**：外部下載語料、教程或資料庫可能含可執行碼、prompt injection、未知二進位；應只讀隔離，不 import、不執行，無授權不入 KAF（GU 02 L58–66）。
6. **schema 漂移風險**：`upgrade-contract-v1` 狀態 enum 子集與 E12 八態不一致；若未先凍結，可能把 `QUALIFIED`／`RAW` 寫錯或丟失。
7. **AI 自主性錯覺**：無人值守、多 Agent、圖庫與飛輪只是機制，不是正確性證明；Owner 對重大決策的追蹤仍會下降（E12 L2066–2096）。
8. **成本與膨脹風險**：多套索引、多個定時器、多套向量／圖資料庫、GraphRAG／微服務化會增加同步與維護負擔，與單人 Owner 目標相反。

### 8.3 Open CR／HOLD 清單

**P0 上位 CR（不得在本藍圖自行關閉）**：

- `INT-CR-01`：Owner／K0／Oracle／repo baseline 正式凍結（MR 09 L9）。
- `INT-CR-02`：`E12-11+1`、`E10-10T`、`PRIOR-11+1` 名冊與命名空間；目前僅候選（MR 09 L10；GU 02 L26；MR 04 L11）。
- `INT-CR-03`：KAF ↔ SUNDF 權威交界、欄位級 handoff、canonical state 與 stale/revoke 事件（MR 09 L11；MR 04 L81）。
- `INT-CR-04`：KAF 八態與系統狀態 mapping（MR 09 L12）。
- `INT-CR-06`：來源權利、原典 editions、private corpus（MR 09 L14）。
- `INT-CR-07`：QMD、Docling、Tree-sitter、SCIP、SQLite/FTS5、DuckDB、GraphRAG 等工具 TRC 資格（MR 09 L15）。
- `INT-CR-08`：SUNF 16 契約／24 不變量欄位映射（MR 09 L16）。
- `INT-CR-09`：AES grant 與 Runtime lease 分離之 e2e 負例與 LKG rollback（MR 09 L17）。
- `INT-CR-15`：A0–A4 任務集、holdout、預算、成本門檻（MR 09 L28）。

**本 lane 新增候選 CR（研究推論，尚未寫入任何既有 CR 系統）**：

- `E12KAF-CR-01`：釐清 E12 L3665「六層知識架構」與 L2985／L3196–3200 五類邏輯資產之文字不一致。
- `E12KAF-CR-02`：凍結完整 KAF 狀態 enum、事件投影與系統狀態 mapping；目前 `upgrade-contract-v1.schema.json` 狀態 enum 不完整。
- `E12KAF-CR-03`：凍結 `valid_from`／`valid_to`／`observation_time`／ledger recorded_at 與 `as_of` 查詢語義。
- `E12KAF-CR-04`：凍結 IR0／IR1／IR2 正式名稱與欄位；目前僅 IR3、IR4 有直接明示。
- `E12KAF-CR-05`：凍結 typed dependency 關係代數、反向 stale closure、scope 交集、循環拒絕與重新認證規則。
- `E12KAF-CR-06`：凍結 AFC 三元組的多對多關係、`stable_id` 命名、record digest 規範與 qualification 投影。
- `E12KAF-CR-07`：凍結衍生索引 build manifest、重建等價測試與過期索引禁用規則。

---

## 9. 最終建議與研究限制

**建議路線**：採納「Codex Native 為宿主、AES 為唯一工程控制面、AES-CKRS 為研究證據面、E12-CTFE 為領域編譯核心、E12-KAF 為單一 append-only 資產 Registry、SUNF-VNMCE 為唯一 Runtime」的候選主線；先完成 Stage 0–Stage 3 的本機可重播垂直切片與負向測試，再驗證 KAF→SUNF 唯讀 typed handoff，最後才談 A0–A4 與產品化。這同時保留 E12 L897 的建議：「`維持現有「HY-LTK 專域參考 → 12-EDD 統一工程編譯 → SUNF-VNMCE 原生承接」的架構主線，不再重建第二套解碼引擎或第二套 Agent OS。`」

**研究限制**：

1. 本 lane 未修改任何來源檔或產品程式；只讀取指定來源、MR、GU 及其 contracts。
2. 未執行 A0–A4、完整 11+1 語料下載、AIKD 蒸餾、工具 TRC probe 或任何 Runtime 效果；不得宣稱效能／成功率改善。
3. 未取得 Owner ACK、K0/Oracle 正式凍結、原典權利清冊或正式 schema 核准；所有 schema／身份／事件草案均為研究推論。
4. E12 討論檔混合用戶 Prompt 與 GPT 回應；「原文明示」僅為文獻證據層級，不可升級為 Owner 核簽。
5. 本 lane 沒有獨立來源驗證經典語義、量子物理正確性、歷史主張或私有大藏經內容；相關主張維持 HOLD 或 hypothesis。
