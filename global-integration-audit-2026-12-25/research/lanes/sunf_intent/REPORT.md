# REPORT｜SUNF 討論 → SUNF v3 藍圖原意／需求／契約缺口

**Lane**：`lane-contract-sunf`｜**範圍**：`sunf_intent`｜**日期**：2026-12-25  
**模式**：唯讀研究；未執行來源礦／資料庫／HY-LTK_Workspace 程式、未讀憑證、未上網；只有本 lane 目錄之研究檔寫入。  
**Claim ceiling**：`SOURCE_LOCATOR_AUDIT_ONLY`；不宣告 Owner ACK、產品 qualification、J5、host attestation 或正式發布。

---

## 1. 來源與覆蓋方法

| 檔案 | 行數 | Bytes | SHA-256（重算） |
|---|---:|---:|---|
| `source/SUNF-VNMCE V2.0-HMGF_討論.md`（D） | 15,118 | 649,485 | `bc726a01830c97e4fbff6182c762f8c8c9148b3326f3e9a5fb0d20ed87aa994a` |
| `AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md`（S） | 1,062 | 123,372 | `4e5cd76c896033432512110663b8c033be985b64513dbd7720b835142d75c312` |
| `AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` | 1,062 | 123,372 | `4e5cd76c896033432512110663b8c033be985b64513dbd7720b835142d75c312` |
| `source/SUNF-VNMCE V2.0-HMGF_討論.md` 對應主骨架 | 440 | 53,552 | `6a8f309f470de2f52223aca5631b2915286ab01549ea18384b9ca19ed13b3b69` |

### 1.1 全文家族與長文分段覆蓋說明

- 討論檔不是單篇文章，而是 **12 次 Prompt/Response 匯出的研究會話家族**；Prompt 起始行：`9, 814, 1660, 2851, 4135, 5435, 6172, 7326, 8907, 10372, 11890, 13153`。最後一輪整合回應自第 `13167` 行起到 `15118` 行，是最終整合授權文本；更早回應是研究迭代，內含後來被修正的單因恐懼/MCRM 等推測，不能當最終設計意圖。
- **全檔處理**：用 UTF-8 逐行讀取檔頭、全部 Markdown 標題與 `## Prompt/## Response` 邊界，另以 `Select-String` 對全檔檢索權威、契約、狀態、事件、演算法、工具棧與缺口關鍵詞；實際檔案重算 15,118 行，與 v3 自報及 CANONICAL 一致。
- **最終整合家族深讀**：實際逐行檢視 `13153–13284`、`13461–13623`、`13623–13752`、`13752–14034`、`14034–14311`、`14311–14634`、`14635–14728`、`14752–14824`、`14938–15118` 的核心規範/概念/驗收段。`13284–13461`（外部近期研究回顧）與部分 `14728–14752` WP 表列只作標題/關鍵詞檢索，不冒充逐行精讀。
- **推論邊界**：本報告的每一 gap 均以 D/C/S/E 的 exact line locator＋短逐字 quote 支持；未把摘要當原典證據。`AEC` 一詞在 D/S/E/C 四檔皆 0 命中，故不捏造 `AEC` 缺口；已檢查的是原典確實存在的 `AFC` 及共同契約。`五個閉環` 在 D:14962–14966 只有標題與總則，未列五項名稱，因此只列為來源限制，不假造具體「第五閉環」條目。

---

## 2. 上位討論的原始意圖、設計原意、痛點、目標與要求

| 面向 | 原典主張（短引文） | 工程含義 |
|---|---|---|
| 原始意圖／最終方案 | D:13159「最後你必須產出完整可行的『SUNF-VNMCE V2.0-HMGF』全域整合工程方案。」 | 把整篇迭代收斂成一個可工程化的 SUNF-VNMCE V2.0-HMGF 方案，不是維持多套平行研究系統。 |
| 設計定位 | D:13211「以 MHC 為共同運算契約、HMGF 為共同組合架構、VNMCE 為共同元治理的全尺度生成式運算生態」 | VNMCE 元治理 + SUNF 原生運算 + HMGF 跨尺度生成 + MHC 共同運算契約 + QFC 能力候選。 |
| 升級方向 | D:13278「拒絕新增平行控制系統」；D:13257「原生運算生態及 Runtime」 | 架構級重構、保留既有資產、拒絕 Big Bang/平行控制。 |
| 不降格為 Agent | D:13268「Agent、Sub-Agent、Team、Swarm 為角色及組織模式」；D:13573「純函數 Cell 不必具有持久記憶或獨立規劃器」 | 運算單元是 MHC/Cell，Holon 是自治合作整體；Agent 僅角色/組織視圖。 |
| 服務目標 | D:15047「依據任務、語境、世界狀態、資源、價值及正式契約，動態生成最小充分的運算整體」 | 最小充分運算、按需具現、無需每個 Cell 持有全系統狀態或權限。 |
| 核心痛點 | D:13897「不要求八個永久 Agent 或八套中央控制器」；D:14377 反省「不重複累加歷次候選函數」；D:14711「優先重用成熟資產」 | 防角色膨脹、防每個 QF 固定成 Agent、防重造輪子與函數堆疊。 |
| 安全／治理要求 | D:14567「所有條件均為硬性判定，不得透過價值分數補償」；D:14143「權益、同意、權限及硬性資源限制不得變成可以被其他收益抵銷的普通懲罰項」 | 硬 AND、先可行再最佳化、不可拿平均分或價值分抵銷硬約束。 |
| 誠實邊界 | D:15009「均屬候選工程設計，尚未取得 Owner 正式批准」；D:14818「任一必要項目 MISSING、BLOCKED 或 NOT_RUN，正式發布均保持 HOLD」 | 全案是候選設計，Owner 核准與實測證據均缺，不得把文件通過視為產品合格。 |

---

## 3. SUNF v3 已保留的部分

| 原典主題 | v3 承接證據 | 判定 |
|---|---|---|
| L0–L7 與五平面 | S:141–152 保留八層責任與五正交平面，明言不重複建置 | 保留 |
| MHC 十欄與五大責任 | S:159–168 保留 `C_i=(I_i,…,L_i)`、五大責任、正交分類與純函數例外 | 主體保留；Janus 三面/local loop 細節見 SI-17 |
| 三個閉環與三個 DAG | S:173–179 區分研究/工程/Runtime 與三種 DAG，禁合成一分數 | 保留（但原典「五個閉環」未列名稱，屬來源限制） |
| 生命週期、PER、Re-charting | S:183–187 保留 LATENT→…→DISSOLVE、六 PER 狀態、九步 Re-charting 與不遺失 effect history | 大致保留 |
| 16 契約 | S:624–643 有 16 列責任表；原典 D:14429–14446 同名 | 名稱保留；逐契約欄位/schema 未凍結（CR-BP-09、CC-03） |
| 24 不變量 | S:647–662 有 24 列 ID/文字 | 文字保留；只有 15 項明列落地映射（CC-04） |
| 共同事件 | S:666–681 有 12 事件名稱 | 名稱/最小不變量保留；部分 owner 改寫（CC-07） |
| 12 AFC 族／48 入口 | S:778–793 完整列 12 族與 48 候選 API | 保留 |
| 20 反例 T01–T20 | S:920–931 逐項列出 | 名稱/處置保留 |
| 四軸驗收與 owner/release 邊界 | S:514–525、535–554、14 | 保留硬 AND/不可平均抵銷/Owner ACK MISSING |
| 16 WP 與九階段遷移 | S:898–900 列出 WP00–15 並說非 Big Bang | 頂層保留；WP12 owner 被改成 AES-EAG/IAG（SI-01） |

**結論**：v3 不是空泛摘要，已保留多數名稱級與部分機制級契約；但**名稱保留不等於原始意圖的完整承接**。以下 17 gaps 中，1 個是權威層級 BLOCKER，13 個 MAJOR 是核心語義/選型/治理機制被刪減，3 個 MINOR 是操作細節遺漏。

**Gap 統計**：17 個（BLOCKER 1、MAJOR 13、MINOR 3）。完整結構化欄位見 [gaps.json](gaps.json)。

---

## 4. Gaps

### SI-01｜BLOCKER｜`original_intent_fidelity`｜SUNF 討論把 L5/L6 明列給 ONE ECP／Native PEP／TQAEP，v3 卻以 AES-EAG／AES-IAG 承接且無最高位階明示授權
- **來源證據**：D:13515「RPEP・Native Habitat・ONE ECP・Native PEP」；D:13519「SUNDF・PER・Effect Ledger・ONE TQAEP」；D:13691「…ONE ECP 負責正式作用准入。」；D:14669「AES 是施工控制責任，SUNF 是運行控制責任。兩者透過正式契約連動，不應互相取代。」；D:15101 優先落地核心列「…ONE ECP／TQAEP」；S:148/149 改「AES Execution Admission（AES-EAG；legacy ECP/Native PEP alias）」與「AES Independent Assurance（AES-IAG；legacy TQAEP alias）」。
- **受影響章節**：SUNF v3 §0.1/§1.4 C-09/§2.2 L5,L6/§4.1/§4.4–4.5/§7.1/§9.3/§12.4/App B。
- **為何重要**：這不是名稱統一，而是把最高上位討論明定給運行域的 L5/L6 權威移到施工控制域；沒有 Owner ADR/上位改版，無法判斷哪份文件有效。
- **建議修補**：v3 首頁與 §4.1 加具名版本化的「上位承接／legacy alias」條款：D:13515/13519/14669/15101 是上位；AES-EAG/IAG 承接是 CANDIDATE_OVERRIDE，未批准時 HOLD/回原 L5/L6；條款須列唯一 writer、scope_class、批准者、生效日與 rollback。
- **回歸 oracle**：無簽核 ADR 而把 L5/L6 正式列為 AES 終審即 `UNRATIFIED_AUTHORITY_OVERRIDE`；已核准版本須有 ADR id、受影響行號、alias 與唯一 writer。
- **Residual HOLD**：需 Owner 是否改寫 D:13515/13519/14669 的明確新授權。

### SI-02｜MAJOR｜`destructive_omission`｜SUNDF 七類狀態分型遭壓成單一 canonical state 標籤
- **來源證據**：D:13972「SUNDF 應區分七類狀態：Canonical、Local、Candidate、Predicted、Observed、Reconciled、Historical。」；D:13974 正式來源「不代表系統記錄必然等於外部世界真相」；S:144 只說「SUNDF 是唯一正式狀態來源」。
- **受影響章節**：SUNF v3 §2.2 L1/§2.6 L1/§6.1–6.4/§9.1/§9.4。
- **為何重要**：未分預測/觀測/已對帳/歷史，會把候選或模型自述與 canonical fact 混用，使 INV-02/13 不可落實。
- **建議修補**：加入七狀態 registry（定義、轉移、writer、readback/evidence、負例），明確只有 reconcile 通過才可正式提交。
- **回歸 oracle**：狀態限七值；Predicted/Candidate/Observed 不得直標 Canonical；無 reconcile evidence 的 Observed→Canonical 轉移判 `CONTRACT_VIOLATION`。
- **Residual HOLD**：七狀態 exact schema/transition matrix 待 Owner 凍結。

### SI-03｜MAJOR｜`destructive_omission`｜SUNMF 七種認知路徑與「模型切換不改 Cell 身分、不自動移交授權」規則被省略
- **來源證據**：D:13982「本地模型或符號函數」；D:13986「蒸餾為本地能力候選」；D:13990「模型切換不能改變 Cell 身分，也不能將原有授權自動傳遞給新模型。」；S:144 只列「SUNDF／SUNMF／World Fabric／Capability Fabric」。
- **受影響章節**：SUNF v3 §2.2 L1/§2.6/§4.4/§9.2/§9.3。
- **為何重要**：缺 LOCAL/EXTERNAL/PEER/COMPOSE/INTERNALIZE/DEFER/REJECT 及 rebinding 規則，可能把舊 grant 自動傳給新模型，或使 INTERNALIZE 繞過資格。
- **建議修補**：加入七路徑表與 rebinding gate：Cell ID 不變、capability 綁新 revision、授權重新判定、舊 receipt 不沿用、INTERNALIZE 只產生候選。
- **回歸 oracle**：換模型重用舊 grant→`DENY`；未 qualification 新模型→HOLD；INTERNALIZE 直接 ACTIVE→QUARANTINE；非法路徑字串拒收。
- **Residual HOLD**：SUNMF adapter/路徑 schema 與授權重綁實機介面未實作。

### SI-04｜MAJOR｜`destructive_omission`｜QRAE 六條件 eligibility 公式及 Eligible≠Authorized≠Accepted 三段分離被遺漏
- **來源證據**：D:14006「能力資格、正式授權及任務結果是三個不同判定。」；D:14014「QRAE 應映射至原有 Capability Discovery、Model Binding、ECP 及資格 Registry。」；D:14016「不另建佛緣控制器或能力授權系統。」；S:678 僅有 event「獨立 receipt、scope、expiry；不是自動 ACTIVE。」
- **受影響章節**：SUNF v3 §2.2 L1/L2/§4.4/§7.3/§9.2 INV-05/§9.3。
- **為何重要**：缺六合取 eligibility（Need、Compatible、Qualified、Trusted、PolicyAllows、ResourceFeasible）與三段分離，易把資格當授權或另造 QRAE 控制器。
- **建議修補**：加入六條件公式與禁則，映射 Discovery/Model Binding/Policy/Qualification 到既有 authority；QRAE 只作 derived view，不新增 writer/API。
- **回歸 oracle**：Eligible=true 但 Authorized=false、Authorized=true 但 Accepted=false、缺 PolicyAllows、缺 ResourceFeasible 均不得 effect/Qualification；新增 QRAE 寫入者判 `DUPLICATE_AUTHORITY`。
- **Residual HOLD**：與 SI-01 authority 裁決綁定。

### SI-05｜MAJOR｜`destructive_omission`｜HFP／TY-UFP 的生成責任、太乙 14 項概念映射與候選 Holon 選擇式只剩名稱/WP 標籤
- **來源證據**：D:13627「既有 E10 藍圖已明確將太乙定位為 HFP（Holon Formation Profile），而非新增 Agent OS」；D:13640「火候｜Staged Qualification／Risk Budget」；D:13648 太乙十三章候選 AFC；D:13691 TY-UFP 形成候選、HFP 定義合格條件、JIT 組合、ONE ECP 准入；S:146 只列名稱、S:900 只列「WP03 HFP/TY-UFP」。
- **受影響章節**：SUNF v3 §2.2 L3/§2.4/§2.5 生命週期/§2.6/§10.1/§12.6 WP03。
- **為何重要**：MHC 生命週期從 LATENT 開始，跳過 Holon 如何形成與何時合格；v3 失去「一體生成，萬相具現」的工程機制。
- **建議修補**：新增 HFP×TY-UFP 子節，列 14 概念→工程欄位、13 章候選函數、`c*=Select(Ω_t,T_t,X_t,Γ_t,B_t)` 輸入與 HFP 合格條件；全部 CANDIDATE、原典版本/權利待定。
- **回歸 oracle**：缺任一輸入不得產生 c*；未過 HFP 條件不得 SPAWN/ACTIVE；把 HFP 當新 OS/Runtime 判 REJECT；同輸入可重算候選與理由。
- **Residual HOLD**：太乙原典版本/章序/權利與 13 章映射待核對。

### SI-06｜MAJOR｜`destructive_omission`｜L2 數學織構 RPDF/RPS/RPD/RPF、QSRF、VAGF、MGC 的責任分型只剩縮寫
- **來源證據**：D:14022「Typed Relation／Incidence」；D:14026「局部相容、能力耦合及聯合求解」；D:14030「其中 RPDF 不應被 HMGF 取代。」；S:145 只列「HQCD × HQMCF-QFC／RPDF × QSRF／VAGF × MGC」；S:837 只列縮寫名單。
- **受影響章節**：SUNF v3 §2.2 L2/§2.6/§11.2/§12.4.2 第 4 項。
- **為何重要**：失去 7 構件的輸入/輸出/邊界，易把關係、狀態、價值、資源與共同求解混算一層。
- **建議修補**：加入 7 列責任表（RPF/RPS/RPD/RPDF/QSRF/VAGF/MGC），列輸入/輸出/禁止越界/最小算法示例；明示 RPDF 不被 HMGF 取代並與 SI-09 對齊。
- **回歸 oracle**：7 縮寫各唯一 role 且非空定義；把不同構件當同一 score 或 HMGF 取代 RPDF 判 `MISLABELED_ROLE`；RPDF 不得成為中央 Harness。
- **Residual HOLD**：演算法與資料型別尚無實作收據。

### SI-07｜MAJOR｜`destructive_omission`｜Dynamic Holarchy 的型別關係約束、DCL 九欄與作用端 fencing 檢查遭省略
- **來源證據**：D:13717「contains｜有界、無循環包含」；D:13718「delegates｜委派權限衰減及循環防護」；D:13734 DCL 候選欄位；D:13748「DCL 必須由原生權威承載，並由實際作用端檢查 fencing token；僅在協調者內部記錄 token 無法防止 split-brain。」；S:147 只列「動態組合、typed DAG、DCL、Adaptive Cover、Re-charting」。
- **受影響章節**：SUNF v3 §2.2 L4/§2.3/§5.2/§6.2/§12.2/§12.3。
- **為何重要**：缺 8 關係規則與 DCL 欄位，授權/證明可能成環，舊協調者可 split-brain。
- **建議修補**：加入 8 關係規則表與 DCL 九欄 strict schema；authority_ref/fencing 綁最終 authority；要求 effect receiver 驗 token；handover 對 effect ledger 對帳。
- **回歸 oracle**：contains/delegates/depends_on/feeds_back 成環即 BLOCK；缺 DCL 欄位即 REJECT；過期/舊 epoch token 被 receiver 接受即 `FENCE_VIOLATION`。
- **Residual HOLD**：DCL 發放者/驗證介面取決於 SI-01。

### SI-08｜MAJOR｜`destructive_omission`｜混合數學剖面、BoundaryMapSpec 七必要欄與 Atlas/Boundary、維度分離被省略
- **來源證據**：D:13758「Graph／Hypergraph」；D:13798 五數學剖面在 RPDF/QSRF/HQCD/QFC 之內且非五 Runtime；D:13854「`source_schema`、`target_schema`、`applicability`、`preserved_invariants`、`loss_class`、`provenance_ref`、`reversibility`」；D:13856 不得把所有 API 轉換稱同胚/無損全像；D:13870 分離拓撲維度、狀態維度、組合元數與 Holarchy 尺度；S:631 只概括「邊界、作用條件、權限與輸入輸出契約」。
- **受影響章節**：SUNF v3 §2.2 L2/§2.6/§9.1 BoundaryContract、BoundaryMapSpec、ProjectionContract/§11.2。
- **為何重要**：缺七欄與維度分離，投影安全與相容性（INV-02/11）不可機檢，且會誤把不可逆投影當無損。
- **建議修補**：新增七欄 strict schema，補混合數學五剖面/不建五 Runtime、Atlas vs 不可逆 Boundary Map、四維度欄分離。
- **回歸 oracle**：缺七欄任一 REJECT；不可逆投影標 lossless 判 `CONTRACT_VIOLATION`；數學剖面 enum 外或新增 Runtime 判 REJECT。
- **Residual HOLD**：欄型與幾何套件版本資格未定。

### SI-09｜MAJOR｜`anti_downgrade`｜Semantic Topology JIT 的七集合硬共同可行交集與「硬約束不可被收益抵銷」被弱化為一般組合/最小充分
- **來源證據**：D:14051「候選配置必須先通過硬性共同可行性，再進行成本、風險及價值比較。」；D:14057 有界求解非全域最優；D:14141 加總項須有授權尺度；D:14143 權益/同意/權限/硬資源限制不得變普通懲罰項；S:198 只列 `VAGF/MGC/QSRF + optional HQMCF-QFC guard`。
- **受影響章節**：SUNF v3 §2.2 L2/L4/§2.6/§10.4/§11.2/§12.2。
- **為何重要**：未保存 spec/capability/boundary/resource/authority/value/risk 七集合先交集，可能讓價值分補償越權/資源不足。
- **建議修補**：加入七集合硬交集與有界求解；J(c) 只在 feasible 集合比較；硬約束排除純量目標。
- **回歸 oracle**：缺任一集合即不得入 J(c)；改權重不得讓 invalid 候選通過；超時/無界回 SAFE_HOLD/BLOCKED，不記成功。
- **Residual HOLD**：具體 predicate/solver 另案；不得以文字替代實測。

### SI-10｜MAJOR｜`tool_selection_coverage`｜原典具名的最小充分技術棧全數在 v3 消失，只剩泛稱演算法
- **來源證據**：D:14692「Pydantic／JSON Schema」；D:14693「NetworkX／既有圖庫」；D:14694「Z3／既有 Solver」；D:14696「TopoNetX／GUDHI」；D:14701「OpenTelemetry」；D:14703「TLA+／TLC」；D:14711 成熟資料庫/工作流/圖算法/模型 SDK/Schema 驗證/觀測設施優先重用；S:797 只說「依問題型別選最小充分算法」。
- **受影響章節**：SUNF v3 §5.2/§11.1–11.2/§13.5/§12.6 WP12,14。
- **為何重要**：原典 12 領域具名工具（另含 NumPy/SciPy、Geomstats、Temporal、LangGraph、Native SDK/MCP、Hypothesis 等）在 v3 多為 0 命中；失去具名覆蓋/版本/授權/TRC/防降級對象，違反工具技術選型覆蓋要求。
- **建議修補**：新增 12 領域最小充分技術棧表，保留全部具名工具與替代，全標 `CANDIDATE_TOOL / UNVERIFIED`，列版本 pin/license/TRC/CVE/rollback；保留自研 vs 重用界線。不得暗示已安裝或已驗。
- **回歸 oracle**：12 領域及所有具名工具（或明示替代+理由）均在表；缺任一或把 candidate 寫 qualified 即 FAIL；無 pin/license/rollback 證據一律 UNVERIFIED。
- **Residual HOLD**：版本、授權、相容性、CVE/TRC 全部未核對，不得捏造最新版。

### SI-11｜MAJOR｜`destructive_omission`｜QFC01–08 八功能族的逐一責任對照被縮成「QF01–08 固定」
- **來源證據**：D:13886「任務、關係、Chart 解構」；D:13890「候選搜尋、Adaptive Cover」；D:13893「逆向目標、前置條件、RCA」；D:13897「八功能族共用狀態及契約，依任務需要調用；不要求八個永久 Agent 或八套中央控制器。」；S:45 只說「QF01–08 固定」；S:733 只說「QF01–08 功能族候選契約」。
- **受影響章節**：SUNF v3 §0.2/§2.2 L2/§10.3/§12.6 WP08。
- **為何重要**：缺八項原始責任與反誤讀句，後續實作可能變八個固定守門者或新增 QF09。
- **建議修補**：新增 QF01–08 八列表（象徵/責任/候選函數/邊界/負例），保留共用狀態/按需調用/非八 Agent，明示無 QF09。
- **回歸 oracle**：八個 QF ID 各恰一次且責任非空；QF09/新增控制器/升 HQMCF 核心判 REJECT；enum 只 01..08。
- **Residual HOLD**：HQMCF V7 仍 FAIL-CLOSED，候選實作/測試資格未成立。

### SI-12｜MAJOR｜`destructive_omission`｜Cell Forge 三級演化閉環、訓練 DatasetManifest 與來源家族隔離規則被省略
- **來源證據**：D:14260「## 14.2 三級演化閉環」；D:14268「架構代際遷移則由 BMAE-ADR 作為跨版本研究剖面支援。」；D:14276 訓練需綁 DatasetManifest/資料來源/授權/程式/基線/超參數/Checkpoint/評估/停止條件；D:14278 訓練/開發/封存驗收按來源家族隔離防洩漏；D:14280「Cell Forge 不能直接將訓練產物切換為 ACTIVE 模型。」；S:150 只列「Governed Evolution：MCRM／RCA／RSI／RCI／Cell Forge／SREM／FCFM」。
- **受影響章節**：SUNF v3 §2.2 L7/§2.6 L7/§11.1 AFC-11/§12.3/§12.6 WP13–14。
- **為何重要**：缺三級演化與訓練資料治理，可能讓訓練/蒸餾直接 ACTIVE或同源洩漏造成虛假能力。
- **建議修補**：新增三級演化表、Cell Forge pipeline（Accepted Experience→Selector→Independent Qualification→Registry→NEXT/ACTIVE/LKG/REVOKE）與 FMF 訓練 gate（DatasetManifest、來源/授權、基線、超參數、checkpoint、eval、stop、來源家族隔離），禁止直接切 ACTIVE。
- **回歸 oracle**：缺訓練欄位 HOLD；同家族 train/eval DENY；Cell Forge 直寫 ACTIVE/無獨立 qualification QUARANTINE；三級 ID 各存在且有 owner。
- **Residual HOLD**：FMF/訓練授權、硬體與資料集權利未取得；本輪不訓練。

### SI-13｜MAJOR｜`drift`｜原典 20 個 ADR Domain 未與 v3 ADR-BP-01..12、CANONICAL U-ADR、E12 KAF-ADR 建立 Canonical ADR Reconciliation
- **來源證據**：D:14830「正式整合應保留原始 ID、來源、修訂及決策歷史，建立 Canonical ADR Reconciliation。」；D:14850「AD15｜ONE ECP／Native PEP」；D:14854「AD19｜AES／FDE 施工權威」；S:40「功能承接 ECP/TQAEP；以 `ENGINEERING_BUILD`／`RUNTIME_EFFECT` scope class 分帳」；E:32「KAF-ADR-02｜單一工程控制面 AES」。
- **受影響章節**：SUNF v3 §0.2/§1.4/§14.2；CANONICAL §00.2；E12 §0.1/§3.2。
- **為何重要**：多個 ADR namespace 無 old→new 對照；AD15/AD19 的權威內容已被改寫，後續 AI 會把不同 namespace 當不同決策。
- **建議修補**：建 Canonical ADR Reconciliation：AD01–20、U-ADR-01..10、ADR-BP-01..12、KAF-ADR-01..10 逐項映射（同/修訂/取代/HOLD），保留原 ID/來源/修訂/歷史；authority 變更標 OWNER_HOLD。
- **回歸 oracle**：20 domains 各恰映射一次；新 ADR 需 parent/derived_from/status；同主題矛盾無 supersedes 鏈判 `ADR_CONFLICT`；authority 變更未簽 Owner 即 HOLD。
- **Residual HOLD**：reconciliation 與 authority 變更需獨立裁決；原 ADR 亦未 Owner 核准。

### SI-14｜MAJOR｜`destructive_omission`｜PCRO 四種預測風險證據狀態與「消除前置缺口不等於證明根因」的防偽因果規則被省略
- **來源證據**：D:14223「預測風險應具有四種不同證據狀態。」；D:14230「根因具有辨別性證據」；D:14232「消除某項前置缺口不代表已證明原本必然發生失敗。」；S:650 只留 INV-14「預測風險不等於已確認根因」。
- **受影響章節**：SUNF v3 §2.5 PER/§9.2 INV-14/§12.3/§11.1 AFC-06,10。
- **為何重要**：缺 PREDICTED/PREVENTED/OBSERVED/RCA_CONFIRMED 狀態機，會把預防成功或相關性升級為確認根因，使 RCA/自演化在錯因迴圈。
- **建議修補**：新增 PCRO 四狀態與證據要求；禁以單一前置缺口消失推導 RCA_CONFIRMED；AFC-06/10 輸出須帶狀態。
- **回歸 oracle**：無辨別性證據而升 RCA_CONFIRMED 判 REJECT；記錄必填四狀態之一；相關性當因果不得產生 qualification/auto-repair。
- **Residual HOLD**：PCRO 實作與 schema 未建。

### SI-15｜MINOR｜`destructive_omission`｜HJ-CTEP 的元/會/運/世四尺度與六大責任、非物理時間警告被省略
- **來源證據**：D:14151「## 12.1 元會運世的工程分型」；D:14160「這四個尺度不是固定的物理時間週期，也不應直接等同古代曆法數字。」；D:14162 HJ-CTEP 六大責任；D:14173 太乙/皇極分工；S:714 只列「HJ-CTEP、多時標、因果風險與資源預算」。
- **受影響章節**：SUNF v3 §2.2 L3/§2.6/§10.1 P-D10/§12.6 WP09。
- **為何重要**：缺四尺度/六責任與警告，時間索引易誤當因果證明或物理週期。
- **建議修補**：新增 HJ-CTEP 輕量子節：四尺度、六責任、與太乙分工、與 SUNDF 共享世界/effect 證據、非物理時間警告、WP09 退出條件。
- **回歸 oracle**：缺六責任欄位任一 HOLD；把時間索引/元會運世常數當物理定律或因果證明判 `MISLABELED_TIME_MODEL`。
- **Residual HOLD**：多時標模型/原典解碼權利未定。

### SI-16｜MINOR｜`destructive_omission`｜32 項飛輪視角統整為八大責任域、14×32 雙向 Registry 與每個飛輪停止/負回饋條件被省略
- **來源證據**：D:14284「32項 HMGF 飛輪的全域整合」；D:14288「本方案將其統一為八大飛輪責任域。」；D:14301 須保留 SUNF 14 項與 HMGF 32 視角雙向對照 Registry；D:14305 每個飛輪需觸發/輸入/輸出/資源上限/停止/收益/負回饋/資格；S:175 只列三種閉環之一「研究飛輪（CKRS O0–O8）」。
- **受影響章節**：SUNF v3 §2.4 三個閉環/§7.3/§12.3/§13.1。
- **為何重要**：缺 8×32/14 對照與停止/資源上限，易使飛輪成無界資源迴圈或把未測收益當真。
- **建議修補**：新增 G1–G8 與 32/14 雙向 mapping 附表；每飛輪加 trigger/input/output/resource_cap/stop/benefit/negative_feedback/qualification；接 bounded recovery/A0–A4，收益保持 NOT_RUN。
- **回歸 oracle**：8 域、32 視角、14 飛輪各恰映射；缺停止/資源上限 HOLD；無實測而填淨收益百分比 REJECT_REPORT。
- **Residual HOLD**：飛輪淨收益/A0–A4 全未實測，需另案預算與 Owner 門檻。

### SI-17｜MINOR｜`original_intent_fidelity`｜Janus 的 Whole/Part/Peer 三面權限語義與 MHC 局部 Harness/Loop 有界修復責任被壓縮
- **來源證據**：D:13701「每個自治 Holon 同時具有 Whole-Face 與 Part-Face，並可透過 Peer-Face 與其他 Holon 直接合作。」；D:13703「Whole-Face 可以協調內部組合；Part-Face 可以接受外部委派；Peer-Face 可以交換能力及證據。」；D:13587「有界自主運算及修復」；S:166 只概括「Janus Interface（對上／對下／同儕契約）」；S:146 改名「Local Bounded Recovery & Admission Guard」。
- **受影響章節**：SUNF v3 §2.2 L3/§2.3 MHC 五大責任/§2.6。
- **為何重要**：缺三面權限來源與「三者皆受原生權限及作用域約束」，可能把 peer 合作當隱含授予或 part-face 委派超出母體。
- **建議修補**：§2.3 加 Janus 三面表（可做/不可做/authority source/scope/fence），local bounded recovery 接回 Handoff/Effect；避免把 face 當角色階級。
- **回歸 oracle**：peer 訊息不得產生 grant；part-face 委派不得超出母體 scope；whole-face 協調不得繞 effect ledger；三面缺 authority_ref/scope 即 HOLD。
- **Residual HOLD**：MHC schema/lease 介面未實作；authority 依 SI-01。

---

## 5. 建議的修補順序與回歸閘門

1. **先解 SI-01 與 CC-01（同一權威裁決）**：由 Owner 決定是否准許 AES 施工核心承接 SUNF 討論的 L5/L6；未決前所有 RUNTIME_EFFECT、DCL、QRAE、admission/acceptance 修補只能標 CANDIDATE/HOLD。
2. **再補契約骨架（CC-03/04/07/08、SI-02/07/08）**：16 契約、24 invariant、12 event、record key、SUNDF 七態、DCL 九欄、BoundaryMap 七欄以同一 schema registry 機檢化。
3. **再補生成與演化機制（SI-05/06/09/12/14/15/16/17）**：HFP/TY-UFP、RPDF 七構件、七集合可行域、三級演化/訓練隔離、PCRO、HJ-CTEP、飛輪、Janus。
4. **最後補技術選型與治理文本（SI-10/11/13、CC-05/06）**：具名 12 領域技術棧、QF 八族、ADR reconciliation、release 六合取映射、legacy 詞可執行語法。
5. 每項修補後重跑：`gaps.json` schema/欄位檢查、原典 quote 對行號、16/24/events 集合覆蓋、authority 表單一 owner、AAT-01/02/07 獨立 reviewer；任何未過項目保持 HOLD，不得寫成 qualification。

## 6. 殘餘限制

- 討論原文有 12 個會話回合，許多早期段落含實驗性命題與後來自修正；本報告只把最後整合回合的規範段落當意圖主體，並以全檔檢索確認概念譜系，沒有把外部研究引用（13284–13461）當工程契約證據。
- 未執行任何所述工具或測試、未核對外部工具版本/授權、未取得 Owner ACK；原始討論 D:15009 已自承全數候選工程設計。
- 所有建議是給 remediated 版主代理的修補輸入，不是 canonical 修改；本 lane 沒有修改兩份目標藍圖，也沒有推送 GitHub。
