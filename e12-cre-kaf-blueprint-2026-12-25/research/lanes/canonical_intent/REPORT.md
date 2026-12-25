# CANONICAL INTENT｜E12-CRE × E12-KAF × SUNF-VNMCE 主契約骨架、原始意圖與需求抽取

**Lane**：`canonical_intent`（唯讀來源研究）  
**輸出範圍**：只寫入本 lane 的 `REPORT.md`、`claims.json`、`coverage.json`；未修改來源、交付或其他 lane 檔案。  
**引用基準**：以下相對路徑均以 `E12 & SUNF-VNMCE_Workspace` 為根；行號使用文字檔去 BOM 後之 1-based 行號。

**標示規則**：本報告把證據資格與文件法位分開，並區分：

- **明示**：指定來源行內直接提出的用戶要求、禁令、事實邊界或狀態宣告。
- **推論**：由多份來源或規範化摘要交叉整理出的主線、意涵或成熟度判斷；不是把推論冒充 Owner 簽核。
- **候選**：來源自稱藍圖、設計、建議、profile、schema、工作包或未經 Owner 核准的規劃；即使是上位討論的裁決，只要仍屬設計提案，仍列候選。

---

## 一、讀過的來源、比對方法與核心結論

本輪完整讀過 `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md`（L1-L440）、`AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24/research/research-report.md`（L1-L375），以及 master research 的 `deliverables/00` 至 `deliverables/11` 全部 12 份 Markdown。另以 Python 全量解析 `deliverables/contracts/evidence-ledger.json`（327 筆：lane-blueprints 145、lane-legacy 120、lane-primary 62），抽出並細讀與 CANONICAL PLAN、SUNF 討論、E12 討論直接相關的 62 筆（SUNF-01..24、E12-01..19、CAN-01..19）；同時解析 `deliverables/contracts/intent-goals-requirements.json` 的 `original_intents`、`design_upgrade_intents`、`pain_points`、`goals`、`requirements`。

原始來源方面：

1. `source/SUNF-VNMCE V2.0-HMGF_討論.md`（15,118 行）定向深讀 L1-L150、L13200-L13800、L14050-L14080、L14190-L14230、L14300-L14410、L14515-L14585、L14620-L14825、L14940-L15095，並核對其開頭 Prompt。
2. `source/E12-CRE V2.0 x E12-KAF_討論.md`（3,692 行）定向深讀 L1-L455、L729-L794、L900-L1065、L1139-L1169、L1270-L1335、L1560-L1645、L1850-L1975、L2480-L2605、L2633-L2796、L2857-L2922、L2960-L3060、L3120-L3420、L3470-L3692。
3. 對 `source/` 全部 65 個實體檔作精確關鍵詞掃描：`E12-KAF` 只在 `source/E12-CRE V2.0 x E12-KAF_討論.md` 出現 15 行、`E12-CRE` 同檔 57 行、獨立詞 `KAF` 同檔 27 行；其他來源沒有直接出現 `E12-CRE` 或 `E12-KAF` 名稱。SUNF 討論與全域藍圖提到的是 `E12-CTFE`、`12-EDD`、`AES`，可作為上位責任約束，但不能冒充對 `E12-KAF` 的直接文字規定。

**核對結論**：`claims.json` 共 32 筆。獨立 Python 驗證以 UTF-8-sig 讀取、`splitlines()` 後按指定行範圍重組文字，32/32 quote 均為指定行範圍內逐字子串；另用原始解碼文字及保留 CRLF 的分段重檢，亦 32/32 為真。四個被引用原始檔皆無 BOM；CANONICAL PLAN 為混合行尾（CRLF 56、LF 440），`research-report.md` 為全 CRLF（375），兩份 `source/` 討論為 LF。行尾差異不影響本次單行逐字引文，但已在 `coverage.json` 記錄。

---

## 二、用戶原始意圖：明示問題、演進與規範化綜合

### 2.1 直接來自用戶 Prompt 的明示意圖

`source/E12-CRE V2.0 x E12-KAF_討論.md` L16-L22 是使用者直接提出的任務。L21 明示詢問：「那12-EDD_12經統一工程解碼字典，是否為對「11+1」部典籍進行進行AI工程的轉譯、解碼、重建的工程轉譯引擎?是否是HY-LTK的升級?」L22 接著問：「而SUNF-VNMCE，是否負責承接12-EDD轉譯過後的「AI架構、設計規劃、算法、函數、代碼」，並逐項吸收成為「真正可行、可實作」的全新次世代AI設計架構?」因此，原始意圖不是單純再造字典，而是把經典／數理來源接成可轉譯、可承接、可實作的能力生產鏈，同時追問 12-EDD 與 HY-LTK 的升級關係。

L913 的後續 Prompt 更直接要求把先前全部設計原意與規劃拿來「最大化配合和發揮「AES 全棧」的全部能力」；L1868 追問是否要把 12-EDD 完整重構為能與 AES 全棧連動、處理「11部典籍+1量子/科學研究領域」的「CODEX科研引擎」，並要求評估高可落地性與高價值。L1872 又把判準明示為「設計原意、需求、痛點、目標、要求」，以及「全系統單一單人Owner、Native E2E 自主執行閉環、 適合無人值守高自動化執行」。這說明 Owner 要的不是更多介面，而是單一 Owner 可操作、能長時間受控自主、仍保留工程紀律的科研系統。

`source/SUNF-VNMCE V2.0-HMGF_討論.md` L20 的直接提問雖從「魔王波旬」的佛學 AI 工程類比重建出發，但 L22 把驗收願景明示為「AI工程結構邏輯和落地可行性的完整自洽、互補、完整閉環、多向飛輪」。這是早期原始動機；到 L15043-L15047，文件才把整體定位與目標寫成受治理自治運算生態，屬後續設計提案（候選），不能當成使用者最初已核定的產品規格。

### 2.2 CANONICAL PLAN 的規範化綜合

`CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md` L20 把上述材料收斂為：「把研究資料、領域解譯、契約、Runtime 邊界與受控施工整理成可累積的工程系統；不是再開第二 Agent OS、第二 Registry、第二 Runtime 或第二排程器。」這是本計劃對用戶原始意圖的**推論性整合表述**：它承接了 12-EDD／HY-LTK／SUNF／AES／CKRS 的長期訴求，但並非單一原始 Prompt 的原句；後續藍圖引用時應保留這項法位區分。

`research-report.md` L31-L38 進一步把意圖演進整理為四步：先釐清 HY-LTK、12-EDD、SUNF 關係；再把靜態字典升級為可持續發現、反證、形式化、實驗、蒸餾的 E12-CRE；再以 E12-KAF 把每次重做變成「優先複用過去已合格資產」；最後以 SUNF-VNMCE V2.0-HMGF 形成受治理自治運算生態。對應的 `intent-goals-requirements.json` 則把它拆為 OI-01 至 OI-06：可累積工程系統、統一工程解碼與 AFC 資產化、單一 Owner 可操作、最小充分自治運算、保存多義／反例／權利、以可重跑證據治理演化。

---

## 三、CANONICAL PLAN 00–05 主契約骨架逐章整理

### 3.1 00｜執行裁決、全域範圍與升級總覽（L9-L53）

**章節骨架**：版本與狀態（L11-L13）→ 最終裁決（L15-L25）→ 十項不可談判決策（L27-L40）→ 本輪交付／不交付（L42-L45）→ 立即施工 M0-M3（L47-L53）。

- **現況與任務範圍**：L19 記錄 `E12-CRE_Workspace` 直接檔為 0、`SUNF-VNMCE V2.0-HMGF_Workspace` 為 0、巢狀 `HY-LTK_Workspace` 有 5,796 檔／770,325,182 bytes、`source/` 64 檔／35,128,846 bytes、`資料庫/SWNF GENIE` 2,953 檔。這些是 12/24 CANONICAL 快照，後續 master research 已更新為 65 實體檔／64 唯一 SHA；引用時必須保留時間與口徑。
- **原始／升級原意**：L20-L21 見上；L21 也把 HY-LTK 收斂為「華嚴參考 Profile／候選工作流」、HQMCF 收斂為「可選數理 Profile／domain guard」、資料庫與教程收斂為隔離研究礦與方法供體。
- **唯一責任鏈**：L22 明列 Owner／GENIE 給意圖、範圍、預算、權利與最終升格；AES 是唯一工程控制面；AES-CKRS 是研究／證據服務；12-EDD／E12-CTFE 是領域語義與編譯候選；E12-KAF 是單一 Registry／血緣／索引實作；PA-ASES／FDE 是受權施工與唯一 canonical writer；SUNF、ONE ECP／Native PEP、TQAEP 是唯一 Runtime、作用、讀回、獨立驗收與 LKG 權威。
- **不可跨越的邊界**：L23 以「能力不等於權限；交接不等於授權；候選不等於 ACTIVE；local PASS 不等於 release」把狀態與權力切開。
- **不可談判決策 U-ADR-01..10**：涵蓋上位與權威域分離、唯一 Runtime、唯一工程控制面、唯一 E12-KAF、單一 IR／投影、Profile namespace 隔離、HY-LTK 永久候選、HQMCF 從屬且 `FAIL-CLOSED`、資料礦／教程／程式碼預設不執行、四軸證據與評測分軸（L31-L40）。這些均是**候選藍圖規範**，不是 Owner 已核章。
- **實際交付 vs 不交付**：L44-L45 明確區分本地研究、receipt、schema、harness 與不交付的產品程式、正式 E12-KAF 部署、完整 11+1 原典、Owner ACK、正式 qualification、production release。L45 的「不交付」清單是後續防誇稱的最重要護欄之一。
- **唯一主線**：M0 基線凍結→M1 收斂索引與 namespace/envelope→M2 來源礦治理與隔離→M3 一個授權片段→claim→IR／AFC 候選→KAF 記錄→本地測試／負例→fresh review→SUNF 唯讀交接（L49-L53）。

### 3.2 01｜SESSION 全域清冊、前 RUN 繼承與 HY-LTK Lineage（L57-L114）

**章節骨架**：全域清冊（L62-L78）→ 三個前 RUN 的繼承與去重（L80-L89）→ HY-LTK 三檔 lineage 與成熟度（L91-L107）→ 可重用／不可用資源判決（L109-L114）。

- L64 的來源表記 `source/` 64 檔／35,128,846 bytes；L68-L76 記資料礦 2,953 檔、HY workspace 5,796 檔、SUNF 工作區 0 檔，並把 `.py`、`.pyc`、`.exe`、`.dll`、`.zip`、`.pem` 等列為供應鏈與權限風險，只計數、不開啟或執行。
- L78 保留舊盤點（5,597 檔／770,198,898 bytes）及其 SHA 的修正紀錄；這是不刪證據、不覆蓋歷史的實例。
- L84-L87 把三個前 RUN 定位為本地研究／歷史收據，紀錄 AES Loop 均 `FAIL_CLOSED`、`TEST_ENV_ONLY`，並區分 HY-LTK 本地 closeout 自述與正式 qualification。
- L89 裁決前 RUN 不互相取代、同源鏡像與重複報告不能當獨立證據；L95-L107 區分 HY-LTK 討論、rc1、rc2 的角色，其中 rc2 只是 `ADAPT` 候選 Profile，`local_test_count=44` 只支撐 `PASS_LOCAL_CANDIDATE_SHAPE_ONLY`，不等於正式 release。
- L111-L113 把三檔可重用內容限定為結構輸入、Profile／方法供體、唯讀 lineage，並禁止執行工作區程式、使用未授權原典或自動升格。

### 3.3 02｜升級變更帳本、衝突鑑定與來源處置（L117-L195）

**章節骨架**：前版→v2.0 升級帳本（L122-L135）→ C01-C12 衝突矩陣（L137-L152）→ 來源與交付處置（L154-L170）→ 不可談判十個否定案例（L172-L183）→ CR-GU-01..08（L185-L194）。

- 升級帳本 L126 將三份並存 CANONICAL 收斂為「單一 upgraded canonical export」，舊三版改列歷史收據，不重算 digest；L130-L135 也把 MCF 降為可選數理 Profile、把資料礦與教程隔離、保留 GI-WP 作 canonical 工作包命名、把證據改為四軸分開、把 A0-A4 未跑者固定為 `NOT_RUN`。
- 衝突矩陣 L139-L152 覆蓋 C01-C12：上位順位與 Owner 簽章、`11+1` vs `E10-10T`、MCF vs 第9 QF、MCF level vs IR level、同名 CTFE、HY closeout 污染、public/private corpus、HY 本地 pass vs L3-L5、資料庫重複來源、舊 source 76 vs 現 64 等。這些是**候選裁決**與待解衝突，不是自行關閉原 CR。
- L156-L170 保留三個前 RUN 的唯讀 lineage，對 HY-LTK 討論／rc1／rc2 分別給 `SUPPORT_ONLY`、`SUPERSEDED_BY_RC2`、`ADAPT_AS_CANDIDATE_REFERENCE_PROFILE`；對 HY workspace、資料庫、教程則採隔離、唯讀、去重與方法供體處置。
- L174-L183 十個否定案例可直接當新藍圖負例集：把 `FAIL_CLOSED` 寫成 PASS、AES grant 冒充 SUNF lease、自評冒充 ValueVerified、IR4 缺 bridge、MCF 當第9 QF、HY-LTK 當第二排程器、未授權批次入 KAF、來源修訂不傳 STALE、`UNKNOWN` 盲重試、以未實測飛輪效率宣稱替代 A0-A4。
- L187-L194 保留 CR-GU-01..08：Owner/K0/Oracle、11+1 名冊、HY stale patterns、HY 私有資料與可執行供應鏈、HQMCF G0-G11/Lean、資料庫逐檔權利、SUNF 16 契約／24 不變量、A0-A4 實測。

### 3.4 03｜責任邊界、架構與契約規格（L198-L316）

**章節骨架**：單一架構圖（L203-L239）→ 權威矩陣（L241-L253）→ 三種閉環與固定狀態（L255-L261）→ Profile namespace／record envelope／版本規則（L263-L274）→ IR／編譯 crosswalk（L276-L288）→ 10 種契約 schema（L290-L303）→ Gates 與安全不變量（L305-L311）→ SUNF 交接契約（L313-L315）。

- L201 是整份 plan 最精煉的架構條文：「一個工程控制面（AES）、一個研究證據面（AES-CKRS）、一個單一登錄（E12-KAF）、一套領域 IR／候選編譯（12-EDD／E12-CTFE）、一個 Runtime（SUNF-VNMCE）。」並限定「任何新增模組只能作視圖、adapter 或候選 Profile」。
- L206-L239 以 ASCII 圖串起 `Owner/GENIE → AES/CKRS → 12-EDD/E12-CTFE → E12-KAF → SUNF`；箭頭只表示責任與資料流，不授權。L239 明言 AES 的 LaneLease 推導不出 SUNF 租約。
- L243-L253 權威矩陣逐一界定 Owner、AES、CKRS、12-EDD/CTFE、KAF、HY/HQMCF、PA-ASES/FDE、SUNF/ECP/TQAEP、原典權利之可做與不可做；其中 E12-KAF 只能管版本、血緣、索引、staleness，不能成為第二知識權威或第二 Runtime。
- L257-L259 分開三種閉環：研究閉環（來源→CKRS→證據四軸→反證→候選 IR/AFC）、工程閉環（Owner Goal→Plan→Grant→施工→tests/harness→review→receipt→KAF asset）、Runtime 閉環（typed handoff→SUNF admission→EffectIntent→EffectReceipt→readback→TQAEP→LKG→Owner release）。L261 固定 `CANDIDATE`、`HOLD`、`FAIL_CLOSED`、`TEST_ENV_ONLY`、`SAFE_HOLD`、`NOT_RUN` 等詞，不得簡寫成 PASS／ACTIVE／RELEASED／QUALIFIED／PRODUCTION。
- L267-L271 固定 Profile namespace：`E10-10T`／`E12-11+1`／`PRIOR-11+1` 隔離，HY-LTK 是華嚴候選 Profile，`hqmcf-qfc-mcf` 是可選數理 Profile 且 `FAIL-CLOSED`，非第9 QF／第7 Kernel／新定理。
- L273-L274 是 E12-KAF 最核心的 envelope 與版本規則：`stable_id / profile / revision / parent_digest / kind / claim_scope / sources / typed_dependencies / status / access_scope / rights_ref / valid_from / valid_to / observation_time / reviewer_receipt_refs / revoke_ref`；append-only、revision 單調、同 ID 同 revision 不同 digest → `QUARANTINE`、`REVISED／REVOKED` 沿 typed edges 令下游 `STALE`、舊 receipt 不跨版本沿用。
- L280-L288 區分七階段 `SOURCE→LEX→REL→PAT→ARC→FORM→SPEC`、D0-D7、HY-LTK L01-L08、QFC-CTFE adapter CT01-CT16、唯一 IR0-IR4；IR4 缺 approved bridge／CP-TP-TNI／independent review → `INSUFFICIENT_BRIDGE`。L288 也把 QF01-QF08 固定為功能契約族，不是八條自然定律。
- L294-L303 十種候選型別：`AuthorityBinding`、`SourceSpan`、`UpgradeRecord`、`HandoffEnvelope`、`GateReceipt`、`EffectReceipt`、`ReleaseDecision`、`WorkPackage`、`EvaluationArm`、`SourceDisposition`。L300 的 `ReleaseDecision` 要求所有必要 gates 精確 `true`、`owner_ack=true`、`local_only_marker=false`，否則 `FAIL_CLOSED`；L299 的 `UNKNOWN` 或無 readback 的 `APPLIED` → `SAFE_HOLD`。
- L307-L311 接续 HQMCF／HY 的 gate 狀態，定義 hard admission 為 B 布林 AND，價值分數不得抵銷安全、權利、資格或 LKG；作用安全要求 idempotency、未知先對帳、作者不得自簽、同一時刻只有一個 ACTIVE change。
- L315 的 SUNF 交接契約要求 `handoff_id`、domain、work order、subject digest、contract versions、inputs/outputs、evidence refs、open CRs、requested authority；明示「`requested_authority` 是申請，不是授權」，且必須映射 16 契約／24 不變量與 effect readback。

### 3.5 04｜施工優先級 DAG、JIT／HARNESS／LOOP 與評估規劃（L319-L386）

**章節骨架**：M/N/L/R 優先級 DAG（L324-L341）→ 與 GI-WP00-15 對接（L343-L347）→ JIT orchestration／HARNESS／LOOP／動態 DAG（L349-L354）→ A0-A4 等預算評測（L356-L368）→ 紅隊風險與 reviewer 阻斷條件（L370-L386）。

- L328-L341 定義 M0 基線凍結、M1 單一索引與 namespace/envelope、M2 資料礦隔離治理、M3 單一垂直切片，接著 N1 HY 試點、N2 E12-CTFE＋可選 HQMCF guard、N3 SUNF handoff／LKG 演練、N4 教程方法萃取，最後 L1 A0-A4、L2 圖資料庫／排程器／參數訓練試點；R1/R2 永久拒絕直接執行未授權來源或升格 HQMCF/HY 為核心。L341 的關鍵路徑為 `M0 → M1 → M2 → M3 → N1/N2 → N3/N4 → L1 →（僅必要時）L2`。
- L345 保留 `GI-WP00-15` 為 canonical 工作包命名空間，DVM/HQMCF/HY 波次只是 alias/view；L347 要求每個工作包保留來源定位、digest、grant scope、退出條件、負向測試、回退與獨立 review。
- L351-L354 把 JIT、HARNESS、LOOP、動態 DAG 分開：JIT 只取目前缺口的最小充分節點；HARNESS 只驗可重算事實，上限 `TEST_ENV_ONLY`；LOOP 只在具體 gap/fail 時有界重讀，同根因最多兩種修補策略，超過預算或第三輪未解即 `BLOCKED／SAFE_HOLD`；動態 DAG 必須 typed、無未知依賴、無自依賴、無循環，本方案不另建 Runtime 排程器。
- L360-L368 的 A0-A4 全部 `NOT_RUN`；共同控制要求同任務集、模型、工具、硬體、Oracle、版本 pin、封存 holdout、盲評、等總預算，並量測合格交付率、成本、wall time、人工介入、重工、證據定位、語義衝突、反例、失效傳播、安全違規、未對帳、越權、回退成功率等；任一臂未跑不得報改善百分比。
- L372-L384 是紅隊清單，涵蓋狀態污染、第二 IR、HQMCF 外溢、資料礦未隔離、來源程式被執行、strict coverage 當語義真值、local receipt 過度解讀、評測無 baseline、Owner 超載與無界並行。
- L386 唯一下一步是從 M3 的授權片段、`SourceSpan`、claim、IR/AFC 候選、KAF record、本機測試／負例、fresh review 到 SUNF 唯讀 `HandoffEnvelope`；切片失敗即保留 raw 並回退，不得先擴資料庫、模型訓練或自動飛輪。

### 3.6 05｜保證、驗證收據、獨立審查與殘餘限制（L390-L439）

**章節骨架**：工具鏈實測（L395-L403）→ CKRS strict report audit（L405-L409）→ 本機 harness 與負例（L411-L415）→ bundle／JIT／manifest（L417-L422）→ fresh-context review（L424-L427）→ 殘餘限制與禁止宣告（L429-L437）→ 唯一誠實結論（L439）。

- L399-L402 區分 AES 1.0.0／AMBP r14 的 doctor、CKRS live binding，以及 AES Loop Audit `ok=false`、`status=FAIL_CLOSED`、`claim_ceiling=TEST_ENV_ONLY`；版本讀回不是 host attestation。
- L407-L409 的 CKRS report audit 為 `ok=true`、requested dimensions 7/7、locator_count 41、distinct 37、source coverage 1.0，但明言 strict coverage 只是 deterministic heuristic，不證明語義真值或全文逐句閱讀。
- L413-L415 說明 harness 重算 SHA／bytes／lines／DAG／schema／負例，且 27 個 unittest 覆蓋上位反轉、路徑穿越、self-issued receipt、IR4 缺 bridge、bool 當整數、stale、effect readback、DAG cycle、manifest tamper 等；收據是 `TEST_ENV_ONLY`。
- L419-L422 的 bundle（六成員）、內容 digest、JIT O0-O8、manifest verify 0 missing/0 unlisted/0 mismatch 都只是本地可重算收據；L427 保留 v1-v5 的 review 歷史，不刪除曾被拒的版本。
- L431-L437 的殘餘限制包括 Owner ACK／K0／Oracle 未凍結、HY rc.2 正式 release `FAIL_CLOSED`、HQMCF V7 `FAIL_CLOSED`、資料庫未逐檔權利審計、HY workspace 未執行且 `.pem` 未讀、A0-A4 全 `NOT_RUN`、不得宣告新物理／新定理／意識移轉／量子實機／Lean 證明／正式 qualification／第二 Runtime。
- L439 的結論是：「可重算、可審計、可拒錯的本機研究與候選升級方案」，但正式產品、Owner 核准與 Runtime 作用均未成立；後續只能由 M0 與 M3 開始。

---

## 四、設計／升級原意與目標：抽提出的穩定原則

### 4.1 設計／升級原意

1. **一體多面，而非多系統並列**：SUNF 討論 L13278 的總裁決是採納完整架構級重構，但拒絕全面推倒與平行控制系統；E12 討論 L1041 把 AES 定義為統一工程協調層，但不能取代 EDD 知識本體、CTFE 語義或 SUNF Runtime；E12 L2985 把 KAF 定位為單一資產織構、五類邏輯庫與可重建投影。三句合起來支持「一體兩域、分層編譯、證據交接、單一 Writer、單一 Runtime」。
2. **由靜態字典升級為科研引擎，再由引擎形成持久資產**：E12 L1913 明示將 12-EDD 升級為 Codex 宿主／AES 控制面／E12-CTFE 編譯核心的科研引擎；L2979 再要求它「不應只是一套能夠自主研究、轉譯與生成代碼的科研引擎，更應是一套能夠持續累積、複用、驗證、修正及演化自身研究成果的科研系統」。E12-KAF 因而被放在核心基礎設施，而不是後期選配（L3683）。
3. **保留原典與研究的可反駁性**：E12 L332-L353 先拒絕把 11+1 誤讀為十二部經典，L414-L432 又把 Algorithm／Function／Code 分型，並要求不合法的映射能輸出 `NOT_APPLICABLE`、`AMBIGUOUS`、`REJECTED`（L418），避免逐句硬轉程式。
4. **先重用、再研究、再擴充**：E12 L434-L450 的 Engineering Navigator 以 `REUSE` 為第一優先；E12 L3398-L3404 把它接回 KAF 的科研前、中、後複利閉環；L3610-L3612 更要求先做一條完整可重現、可追溯的垂直閉環，再擴域。
5. **治理與演化分層**：SUNF 討論的 MHC／HMGF／VNMCE／QFC 與 E12-CRE／E12-CTFE／E12-KAF／AES 是不同責任層，不把 profile、Registry、compiler、Runtime 互相代替；候選狀態、local receipt、Owner 最終升格各自分離。
6. **單人 Owner 的 Human-in-the-loop 自動化**：E12 L2540-L2589 主張一個 Owner、一個 Main、按需專家與有界預授權；L2793 同時警告降低 Owner 介入率不能靠取消必要審查。這使「無人值守」是預算／Scope／停止條件下的自動化，而不是無界自治。

### 4.2 目標清單

`research-report.md` L107-L113 與 `deliverables/02_REQUIREMENTS_PAINPOINTS_GOALS.md` L28-L33 抽出七個目標：

- **統一而不失控**：一條權威鏈整合研究、編譯、登錄、施工、Runtime、驗收。
- **來源保真與語義可反駁**：保留多義、異文、競爭假設與反例，不把類比當事實。
- **能力資產可複用**：把合格知識、算法、函數、代碼、數據沉澱到單一 Registry，新任務優先 REUSE／ADAPT／COMPOSE／EXTEND。
- **受治理自治**：以契約、硬 gate、獨立驗收、版本譜系、LKG 使自主研究可回退、可對帳。
- **單人 Owner 可操作**：Native host、薄整合、成熟輪子與最小充分基礎設施；Owner 掌握意圖、預算、權利、升格。
- **可證明地漸進**：先垂直切片與負例，再擴 HY-LTK、HQMCF、TQAEP、LKG、A0-A4。
- **誠實成熟度**：研究完成、方案候選、本地結構通過、正式驗收、production release 嚴格分開。

`intent-goals-requirements.json` 再把目標壓成 G-01 至 G-06（可追溯閉環、可重用資產、三閉環分權、受治理演化、單 Owner local-first、成熟度誠實）。這些是**候選工程目標／推論整合**，不是 Owner 核可的效益保證；SUNF 討論 L14950 也明示「實際效能優勢 | 尚未建立 | 缺少同條件實測」。

---

## 五、需求、痛點、要求與負向邊界

### 5.1 痛點

| 痛點 | 來源與短引文 | 影響 |
|---|---|---|
| 研究不複利、每次重做 | E12 討論 L3038：「每一次科研任務都重新承擔資料搜尋、上下文重建、來源辨識及重複研究成本」 | 成本高、知識無法累積 |
| 五類資產若分五套資料庫 | E12 L2981：「不建議將五種資產庫實作成五套彼此獨立的資料庫與五套圖譜引擎」 | 身份、血緣、依賴、維護分裂 |
| 工具與教程未資格化 | E12 L3308-L3310 把教程限定為 `Support／Method Donor`；L3296-L3298 警告初期不應為看起來先進而部多套資料庫服務 | 供應鏈、版本、CVE、權利風險 |
| 單人 Owner 超載與審查被侵蝕 | E12 L2793：「降低 Owner 介入率不能透過取消必要審查達成」 | 以效率名義犧牲安全 |
| 成熟度混淆 | E12 L731：「不能把架構完整度誤判成產品成熟度」；SUNF L14950-L14951 效能優勢未建立 | 把藍圖／local pass 冒充產品 |
| 來源修訂後舊知識仍被引用 | CANON L274 的 typed-edge STALE 規則 | 下游能力污染 |
| 多控制面、多 Runtime、多排程器 | CANON L20 與 E12 L3032 | 權威競合、重工、越權 |

### 5.2 要求（RQ-01..17 摘要）

`deliverables/02_REQUIREMENTS_PAINPOINTS_GOALS.md` L5-L16 與 `intent-goals-requirements.json` 的 17 條需求可整理為：

1. **RQ-01 No-Source-No-Norm**：來源、版本、權利、定位、digest 缺一即隔離或補證。
2. **RQ-02 namespace 隔離**：`E12-11+1` 為候選現行；`E10-10T`、`PRIOR-11+1` 隔離；S12 非經典。
3. **RQ-03 單一 E12-CTFE Core**：D0-D7 雙階段、IR0-IR4 一套；不得新增第二 compiler、IR5、D8。
4. **RQ-04 Engineering Navigator**：依 `REUSE→ADAPT→COMPOSE→EXTEND→RESEARCH`，不合法即 `REJECT`，且導航只回候選，不是授權。
5. **RQ-05 五類資產分型**：Knowledge／Algorithm／Function／Code／Data；AFC 不得混成一體，須有型別、前置後置、不變量、複雜度、副作用、資格。
6. **RQ-06 單一 E12-KAF**：append-only、parent_digest、typed lineage、同 ID/rev 異內容量 → quarantine、修訂／撤回沿反向依賴傳 STALE。
7. **RQ-07 CKRS 四軸證據**：provenance／independence／semantic_alignment／challenge 分開，研究輸出只候選。
8. **RQ-08 AES 工程治理**：Goal/Plan/Grant/Lease/Receipt，local receipt 只 `TEST_ENV_ONLY`；grant 不能當 Runtime lease。
9. **RQ-09 SUNF 唯一 Runtime**：16 契約、24 不變量、硬性 AND 准入、EffectReceipt/readback；未知效果先對帳。
10. **RQ-10 獨立驗收與回退**：ONE TQAEP、LKG／rollback、Owner release；作者不得自簽。
11. **RQ-11 HQMCF 可選 math guard**：不得新增第9 QF／第7 Kernel；IR4 缺 bridge／CP-TP-TNI／independent review 即拒。
12. **RQ-12 HY-LTK 僅華嚴候選 Profile**：不派工、不運行、不訓練、不授權、不發布；10 stale patterns 保留阻斷。
13. **RQ-13 安全與權利**：來源只讀、不執行來源程式／指令；權利不明 quarantine；憑證不入 prompt、log、report、commit。
14. **RQ-14 狀態詞彙不升格**：`RAW/CANDIDATE/SUPPORTED/QUALIFIED` 屬 KAF 域，不能直接簡寫成系統 PASS／ACTIVE；系統級使用 `TEST_ENV_ONLY/HOLD/FAIL_CLOSED/NOT_RUN`。
15. **RQ-15 A0-A4 評測**：同任務、同預算、holdout、盲評、負例、成本與回退；未跑 `NOT_RUN`。
16. **RQ-16 local-first 最小棧**：成熟工具優先、每工具須版本／License／CVE／TRC 核對；不預設 GraphRAG／Neo4j／多 Agent 框架。
17. **RQ-17 可追溯交付**：每主張有逐字來源與行／span/digest；每交付有 manifest、hash、bytes、audit。

### 5.3 要求中的硬邊界

- **權力分離**：`CANONICAL_PLAN` L23 的「能力不等於權限；交接不等於授權；候選不等於 ACTIVE；local PASS 不等於 release」；SUNF L14669 的「AES 是施工控制責任，SUNF 是運行控制責任。兩者透過正式契約連動，不應互相取代。」E12 L3032 的 KAF 不是另一套 Agent OS／AES／SUNF Runtime。
- **硬性 AND**：SUNF L14567「上述所有條件均為硬性判定，不得透過價值分數補償。」CANON L300 的 ReleaseDecision 也要求精確布林 `true` 與 `owner_ack=true`。
- **未知效果**：SUNF L14541「未知外部效果必須先對帳」；CANON L299、L315 再要求無 readback 不成 receipt，UNKNOWN 不重試。
- **不硬轉經文**：E12 L418 要求允許不適用、歧義、拒絕，而不是追覆蓋率。
- **版本／失效**：CANON L274 要求同 stable_id 同 revision 不同 digest → `QUARANTINE`，修訂／撤回沿 typed edges 使下游 `STALE`、禁止沿用舊 receipt。
- **迭代有界**：CANON L353 只允許具體 gap/fail 驅動的有界重讀；第三輪同因未解即 `BLOCKED／SAFE_HOLD`；CANON L366 的 A0-A4 未跑不得虛構改善百分比。
- **資料隔離**：CANON U-ADR-09（L39）只做計數、雜湊、去重、隔離、權利與版本查核，無授權片段不入 KAF；L180 禁止未授權批次入庫或執行；L379 將直接執行、import、服從文件內指令、外洩密鑰列為 BLOCK。

---

## 六、衝突、待決 CR 與成熟度限制

1. **Owner 與基線尚未凍結**：`CANONICAL_PLAN` L431 列出未取得 Owner ACK、K0／Oracle／repo commit／版本名冊未凍結；`deliverables/09` L9 的 INT-CR-01 也保持 OPEN。任何把六層上位排序當成 Owner 簽核全部藍圖的說法都不成立（CANON L141 自承六層是任務裁決約束，不宣稱 Owner 已核章全部藍圖）。
2. **名冊與權利**：`E12-11+1` 是候選現行，`E10-10T`／`PRIOR-11+1` 隔離；完整 11+1 原典 edition、rights、異文與逐句語義未取齊（CANON L142、L267-L271；E12 L783-L788；09 L10、L14）。
3. **KAF 與 SUNF 的欄位契約**：`deliverables/04` L29-L36 提出 KAF 保存來源、研究候選與合格資產血緣，SUNF/SUNDF 保存 canonical state、EffectIntent/EffectReceipt/reconciliation，兩者只能 typed handoff；`research-report.md` L13、`deliverables/09` L11-L12 仍把欄位級 schema 與狀態 mapping 列為 OPEN。
4. **Profile／編譯器邊界**：C04/C05/C06、INT-CR-05 要求 MCF 不是第9 QF、`profile_level` 與 `ir_level` 分欄、`QFC-CTFE-adapter` 與 `E12-CTFE` 不得混稱；IR4 的 bridge／CP-TP-TNI／independent review 仍是硬缺口（CANON L144-L146、L284-L288；09 L13、L24）。
5. **歷史上位與測試口徑**：CANON 01 的 64 檔與 master research L191 的 65 實體／64 唯一 SHA 有快照差異；HY rc1/rc2、HQMCF V7 的 101 tests、HY 44 tests、本輪 27 tests 是不同範圍與分母，不得移花接木（CANON L89、L131；research-report L221）。
6. **科學與產品成熟度**：SUNF L14950-L15033 自認效能優勢未建立、研究完整性 `LIMITED`、正式產品 `HOLD`；CANON L432-L437 保留 HY／HQMCF `FAIL-CLOSED`、A0-A4 `NOT_RUN`、無新物理／意識／量子／Lean／正式 qualification 宣稱；`deliverables/09` L45-L49 把所有正式 E12-KAF／E12-CTFE／SUNF 程式部署與 production claim 列 HOLD。

---

## 七、可作為新藍圖骨架的條目

綜合 00–05 與原始討論，下一版藍圖可直接採用以下 12 段骨架，且保留每段的狀態與證據限制：

1. **文件法位與狀態框**：版本、日期、上位排序、`RECOMMENDED/CANDIDATE/HOLD/FAIL-CLOSED/TEST_ENV_ONLY`、Owner ACK 是否取得。
2. **用戶原始意圖與非目標**：11+1 工程轉譯、單一 Owner、可累積科研資產、避免第二 Agent OS／Registry／Runtime／排程器／IR。
3. **責任與權威矩陣**：Owner／GENIE、AES、AES-CKRS、12-EDD／E12-CTFE、E12-KAF、HY-LTK、HQMCF、PA-ASES／FDE、SUNF／ONE ECP／Native PEP／TQAEP；明列可做與不可做。
4. **來源、權利與 lineage**：`source/` manifest、檔數／bytes／SHA／行數／duplicate／rights／隔離狀態；64 vs 65 與前 RUN 歷史口徑分欄。
5. **Profile namespace 與名冊**：`E10-10T`、`E12-11+1`、`PRIOR-11+1`、`HY-LTK`、`hqmcf-qfc-mcf`；S12 不是第12經；Owner 凍結狀態。
6. **E12-CTFE 編譯骨架**：D0-D7 雙階段、七階段投影、IR0-IR4、QF01-08、IR4 bridge 條件、AFC 分型、Navigator 六決策（含 REJECT）。
7. **E12-KAF Registry 骨架**：單一 append-only envelope、五類邏輯資產、typed dependencies、status machine、staleness／revocation、可重建 Wiki/FTS/圖/DuckDB 投影。
8. **三閉環與介面契約**：研究閉環、工程閉環、Runtime 閉環；`AuthorityBinding`、`SourceSpan`、`UpgradeRecord`、`HandoffEnvelope`、`GateReceipt`、`EffectReceipt`、`ReleaseDecision`、`WorkPackage`、`EvaluationArm`、`SourceDisposition`。
9. **安全、權利與硬 gate**：布林 AND、自簽拒收、未知效果對帳、same-ID/rev 異 digest quarantine、local receipt 不進 release、unsafe code／prompt injection／密鑰外洩 BLOCK。
10. **施工優先 DAG**：M0 基線凍結→M1 收斂索引→M2 來源礦治理→M3 垂直切片→N1-N4→L1/L2；R1/R2 reject；保留 GI-WP 為 canonical 命名。
11. **評測與成熟度**：A0-A4 同任務／同預算／holdout／盲評／成本與回退，未跑 `NOT_RUN`；正式產品與 local candidate 分層。
12. **CR、殘餘限制與唯一結論**：CR-GU-01..08／INT-CR-01..18、不交付清單、禁止宣告、下一步 M0+M3；所有新事實必須可由 manifest 重算。

---

## 八、來源支撐與限制（對應 coverage）

- **CANONICAL PLAN**：完整 00–05，直接支撐架構、權威、狀態、version/stale、handoff、DAG、評測、殘餘限制；本 lane 有 11 筆 claim 直接引用它（CI-04、05、13、14、17、18、19、28、29、30、32；另有跨檔 CI 交叉）。
- **research-report.md**：完整讀過；支撐原始意圖演進、痛點、目標、比較裁決與成熟度；CI-31 引用其 L21。它明言不是新 canonical spec，strict coverage 只是 heuristic（L279-L284）。
- **deliverables/00–11**：全部完整讀過。00 是一頁裁決；01 是原始與設計意圖；02 是需求／痛點／目標；03 是架構與技術選型；04 是跨來源裁決與 KAF↔SUNDF 建議；05 是 65 實體覆蓋與 lineage；06 是 W0-W9 路線與 Gate；07 是逐字引文；08 是方法與 AES/CKRS Loop；09 是 CR 與 HOLD；10 是接班人的安全施工指南；11 是模型 lineage 與 WP/Profile crosswalk。
- **evidence-ledger.json**：327 筆（145 blueprint、120 legacy、62 primary）；本輪全量解析 metadata 與關鍵詞，並細讀 62 筆 primary（SUNF 24、E12 19、CANON 19）。`claims.json` 另以原始檔逐筆重算，不直接複製 ledger 作為唯一驗證。
- **原始 source**：SUNF／E12 兩份討論的定向深讀範圍與精確詞掃描見第一節及 coverage；其餘 63 檔只做精確關鍵詞掃描，沒有逐行閱讀或執行來源程式。`資料庫`、`HY-LTK_Workspace` 未在本輪直接讀取；本報告只重述 CANONICAL 與 master research 對它們的計數／風險結論，不宣稱獨立審計。
- **未決／限制**：Owner ACK、K0/Oracle／版本名冊、11+1 原典 rights、HY 10 stale patterns、HQMCF G0-G11 與 bridge、SUNF 16/24 實機交接、A0-A4 實測全部仍待決；本報告不把讀過並抽取擴寫成科學成立、已部署或 production-ready。

**總結**：可從原始材料確認的硬核心是：以可定位來源、明確權威邊界、單一 Registry／Writer／Runtime、嚴格狀態分層與可重算收據，將典籍與數理研究轉為可反駁、可複用、受治理的工程知識生產鏈。其餘架構名稱、DAG、Gate、工具與量化效益，凡未經 Owner 與實測驗證者，均維持候選與 HOLD／NOT_RUN。
