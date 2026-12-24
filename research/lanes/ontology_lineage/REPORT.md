# S-V3B｜V5.5 詞彙譜系與跨版本承接（唯讀研究 lane）

- Lane：`S-V3B ontology_lineage`
- 任務：比對 V5.5「上德不德／無形 HARNESS／動力場／勢場／取代性重構」是否被 E10 V1.3、E12-EDD、E12_SWOF、全域藍圖、SUNF V2.0-HMGF 承接、升級、延伸為不同詞彙，並指認前輪 v2 藍圖缺口。
- 方法：離線、唯讀、逐檔行號證據；不執行來源程式、不連網、不讀憑證；只寫入本 lane。
- 狀態：`DONE`（研究交付完成）；正式架構仍為候選／未凍結，無 Runtime 實作或效能證明。

## 0. 裁決摘要

1. **功能承接真實存在，字面承接不完整。** V5.5 的「上德不德 → 無形 HARNESS → VNEH」在 E10 之後轉為 `MGC × VAGF × QSRF`、`BoundaryContract`／hard constraints、`RPDF × RPEP` 與原生邊界強制；字面 `VNEH`、`上德不德`、`無形 HARNESS` 在 E10、E12-EDD、E12_SWOF、全域藍圖、HMGF 討論與 v2 藍圖中皆未見直接沿用。這是**詞面退場、功能改名**，不宜直接判成斷裂。
2. **「取代」是上位中心法位反轉，不是功能全面刪除。** V5.5 已明言 Agent Dynamics 取代 Harness-centric Architecture，但不取消必要作用強制、狀態管理、安全及獨立驗收；E10 正式拒絕「固定 Agent／Harness／Loop 全面消除」，只保留其局部執行實現。後續文件一致延續此「上位重構＋局部保留」。
3. **「動力場／勢場」被正名及收窄為 RPF／RPS／RPD／RPDF。** 正式鏈路為：場域條件 `RPF`、使命相關勢態 `RPS`、勢態動力學 `RPD`、上位形式論 `RPDF`、執行語意 `RPEP`。`動力場` 在 E10 是問題標題，不是新一級型別；`勢場` 也不是可直接加總的純量位能。
4. **Holon／MHC／Cell／Agent 的關係是升級鏈，但仍有一個未凍結本體碰撞。** V5.5 已提出 Cell 基本單元、Holon 自治整體、Agent 為 Holon 原生相容 Profile，並在歷史附錄提出 MHC 命名；E10 改以 Relation-first × Capability-first；HMGF 討論把 MHC 定義為「Cell 基本契約＋HFP＋HMGF 五組件＋局部全域拓撲」。v3 必須明列 `MHC`、`Cell`、`Holon`、`Agent` 的層級與欄位對映，不能按同義詞替換。
5. **`Harness` 至少是四個不同概念，必須做 scope tag。** (a) V5.5 的無形治理／VNEH；(b) Native／Local Harness（局部運行實現，V5.5 已有 `Local Harness & Loop`）；(c) 雙重 Harness（CTFE 語意閘 `G_P` 與數學閘 `G_M`，後擴充為 ONE TQAEP 下四軸）；(d) AES 的 engineering harness（本輪可重算驗證腳本）。四者不可互相推導或全域替換。
6. **v2 的明確缺口是沒有 lineage／alias 層。** v2 只列六份核心來源；E10 V1.3 僅被提及為 lineage 參照，V5.5、E12-EDD、E12_SWOF、V5.6／RPDF×RPEP 及雙重 Harness 沒有完整承接鏈。v2 雖有 `RPDF`、`RPEP`、`MHC` 與 `Local Harness`，但缺 crosswalk、詞義禁用規則、legacy-to-native mapping 及相關 CR；在下游 AI 接手時，容易把「Local Harness」或「HARNESS × LOOP」重新錨定成主要運行架構。

> 證據邊界：本報告的「承接」是由多份文件中的功能、責任、型別及法制位敘述交叉重建；除少數明示「承接／繼承」句外，不宣稱下游文件已正式宣告一對一詞彙等價。凡一對一關係未有明示者，均標成推斷或未定。

## 1. 來源、狀態用語與方法

### 1.1 來源與完整性

| 代號 | 來源 | Bytes | 行數 | SHA-256 |
|---|---|---:|---:|---|
| V5B | `source/12-EDD × HY-LTK × SUNF-VNMCE/道德經_工程解碼字典/道德經&VNMCE_道德經解碼字典V5.5_藍圖.md` | 2,469,144 | 47,965 | `e272d35c9b75be4393a51c12e9785552d42a5d46eafc5ad493270657f9820ef4` |
| V5D | 同目錄 `道德經&VNMCE_道德經解碼字典V5.5_討論.md` | 1,462,329 | 34,088 | `bb580b87bed0ccbfc61cea966dabb6c14e7bd47951f4011eccd1889a3754d67f` |
| E10 | `source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md` | 391,335 | 9,457 | `5e5b03e28a72222c7d23f831bb01e63ce4bb54b0ac82d624581bc18133f1519d` |
| E12D | `source/12-EDD × HY-LTK × SUNF-VNMCE/E12-EDD × HY-LTK × SUNF-VNMCE_討論.md` | 123,110 | 3,203 | `093d9ab25ffdc23fbc322eab02accb1f309fb7b03f9cb6bcb18ef289fa2a241c` |
| SWOF | `source/12-EDD × HY-LTK × SUNF-VNMCE/E12_SWOF升級／算法函數代碼_蒸餾_討論.md` | 355,646 | 9,105 | `8ea34129ef271633723291e011e5cdfd3bcec828a29b87b18455e0f4f5f57f77` |
| G | `source/12-EDD × HY-LTK × SUNF-VNMCE/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md` | 1,413,974 | 28,855 | `3a6beee1fe3c5d0f3ee166a0761265355aae6497a4eb7ff2688a6f2fddc92b25` |
| H | `source/SUNF-VNMCE V2.0-HMGF_討論.md` | 649,485 | 15,118 | `bc726a01830c97e4fbff6182c762f8c8c9148b3326f3e9a5fb0d20ed87aa994a` |
| V2 | `AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` | 83,978 | 836 | `68f7e726b16d56ff1fc78944272f47a3532fbf229e9b64ad8558708ddb21a954` |

V5.5 是含大量附錄及歷史研究回應的藍圖；其關於 VNEH／Agent Dynamics／MHC 的段落有些位於後段附錄，屬**候選設計與歷史 lineage**，不是已凍結 normative schema。V5B:33676 自陳「RESI、VNEH、群體互補模型及 V3.1 名稱均為本次候選設計……沒有直接證明整體 SWNF 的效能」。本報告不將之升格。

### 1.2 狀態用語

| 狀態 | 意義 |
|---|---|
| 承接 | 後續文件保留同一責任或概念，並有可定位敘述。 |
| 升級／延伸 | 同一責任被形式化、拆分、增加型別或新機制，不再只有原詞。 |
| 收窄 | 範圍縮小、明示不包含原候選的全部主張，或降為局部／可選。 |
| 改別名／詞面退場 | 字面不再使用，功能由新名稱承擔；不宣稱一對一型別等價。 |
| 拒絕 | 明文排除某種推論或實作。 |
| 未定 | 文件存在競合定義或未凍結 schema，需 Owner／schema owner 裁決。 |

### 1.3 字面線索盤點（不是語義判決）

以下為指定八檔的**命中行數**（`rg -i -F -c`；同一行多次只計一行；`上德/無形` 顯示 `上德不德`／`無形 HARNESS` 行數）。用途是定位詞面退場，不作為功能是否存在的判準。

| 文件 | VNEH | 上德/無形 | Agent Dynamics | 雙重 Harness | RPDF | RPEP | MHC | Local Harness |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| V5B | 20 | 27/18 | 120 | 0 | 0 | 0 | 5 | 19 |
| V5D | 4 | 23/18 | 78 | 0 | 0 | 0 | 0 | 17 |
| E10 | 0 | 0/0 | 0 | 0 | 94 | 76 | 0 | 0 |
| E12D | 0 | 0/0 | 0 | 0 | 9 | 2 | 0 | 0 |
| SWOF | 0 | 0/0 | 0 | 4 | 26 | 15 | 0 | 0 |
| G | 0 | 0/0 | 1 | 4 | 156 | 109 | 0 | 0 |
| H | 0 | 0/0 | 0 | 0 | 19 | 13 | 141 | 15 |
| V2 | 0 | 0/0 | 0 | 0 | 3 | 4 | 15 | 4 |

讀法：VNEH／上德不德／無形 HARNESS 在 V5.5 後字面大規模退場；`RPDF`／`RPEP` 自 E10 起成為高頻正式詞；`MHC` 由 V5.5 歷史附錄提出、在 H 成為高頻主體，v2 才以小量登錄；`Local Harness` 則由 V5.5 已存在，經 H 至 v2 連續殘留。

## 2. 主 Crosswalk

| ID | 早期原詞／概念（主要 V5.5） | 後續承接／升級的新詞 | 工程法位／機制 | 裁決 | 主要證據 |
|---|---|---|---|---|---|
| L01 | 上德不德／無形 HARNESS／VNEH | `MGC × VAGF × QSRF`、hard constraints、BoundaryContract、`RPEP`、ONE ECP／Native PEP | 把共同價值及治理寫入原生運行／作用條件，不另建全域治理服務 | **承接＋升級＋收窄**；不以無形治理取代全部安全／驗收 | E07–E10、E17、E20–E21、E52 |
| L02 | Harness Dissolution → Invisible Harness → Agent Dynamics | `HQCD-ADS`、`RPDF × RPEP`、`RPD` | 上位動力學／運行形式論與執行語意；不再以 Harness 為主導架構 | **功能承接、詞面改名**；`Agent Dynamics` literal 未進入 v2 | E11–E12、E18–E19、E46 |
| L03 | 場／勢／勢場／動力場 | `RPF`（候選關係勢場）、`RPS`（局部勢態）、`RPD`（動力學）、`RPDF`（整合形式論） | 場是條件／候選空間；勢態是可觀測衍生投影；動力學是變化規律 | **升級＋正名＋收窄**；非物理能量、非資料場、非純量 | E02、E06、E24–E25、E30、E52 |
| L04 | 五勢 | `RPS` 五勢向量：環境／資源／能力／關係／演化 | 異質向量，具不同量綱、觀測方法與作用域；不得直接相加 | **承接＋操作化**；完整枚舉主要見 E10 | E06、E24、E29 |
| L05 | Cell／Holon／Habitat／Manifold Holon Cell | `MHC × Cell × Holon × Habitat` | Cell 基本運算契約；Holon 有界可組合自治整體；MHC 為跨尺度組織／組合契約；Habitat 為原生承載 | **承接＋升級；本體關係未定** | E14–E15、E20–E23、E48–E50、E52 |
| L06 | Agent／Sub-Agent／Swarm；Agent → Holon | Agent＝受委派角色／Holon 原生相容 Profile；Sub-Agent＝有界局部角色；Swarm＝JIT 臨時合作 | 取消「所有運算先建 Agent」之架構前提，不是取消 Agent 角色 | **降位重構；拒絕全面刪除；不等於自動升格** | E03–E04、E14、E20–E22、E38、E48–E49 |
| L07 | JIT、動態 DAG、多 Agent Orchestration | Semantic Topology JIT、動態工作圖、Dynamic Holarchy、Re-charting | 任務級／每次 revision 生成最小充分組合；Dynamic Holarchy 為 H 的延伸詞 | **承接＋延伸**；`Dynamic Holarchy` 字面主要見 H，不是 V5.5 原詞 | E28、E31–E32、E52 |
| L08 | Agent Loop／持續 Think-Act；Local Loop | 事件驅動 RPD／HQCD-ADS、RPEP、六類動力學責任、MHC 生命週期、有界局部修復 | 由使命、事件、合法關係、資源與效果驅動；六類舊 Loop 責任不被刪除 | **上位重構＋局部保留**；六類不是嚴格一對一，也不與五勢混型 | E28–E30、E40、E45、E54 |
| L09 | Harness 集中編排／Supervisor／Workflow Scheduler／Tool Router | Semantic Topology JIT＋Dynamic Holarchy；QSRF、RPEP＋Native Habitat；原生 Runtime | 拆散為關係求解、執行語意、原生承載與作用邊界 | **收窄＋分解**；不新增第二 Scheduler／第二 ECP | E31–E33、E39–E40、E52 |
| L10 | Harness 的 18 項實務責任 | SUNMF／SUNDF、RPF、QSRF、FGCC／BGCC、MGC／VAGF、K0/K1/K2、ONE ECP、ONE TQAEP、FCFM／SREM／MAKER 等 | 18 項責任正式形成 Architecture Responsibility Registry；一責任一權威 | **承接＋責任遷移清單**；多實現可，競爭權威不可 | E26、E32、E43–E44 |
| L11 | Local Harness & Loop（V5.5 在「二」的局部 OS 能力） | Native Habitat 局部實現；H 的 `MHC Local Harness`；v2 的 Local Harness & Loop | 保留局部執行、狀態、邊界、修復；不再是全域主導中心 | **降格保留**；名稱仍是殘留錨點，v3 必須標成 compatibility／local | E05、E21–E23、E27、E40、E44、E46、E50–E52 |
| L12 | 價值協議／共榮飛輪／群體成勢 | VAGF（價值關係治理）、MGC（元價值協議）、QSRF（共同可行求解）、RPS 五勢、RESI、VNEH | 價值須有實際狀態轉移與作用語意；不作 reward 或自評；不保證 100% 共贏 | **承接＋形式化＋限制** | E07–E10、E17、E24、E45 |
| L13 | 太乙生成／皇極時間演化 | `TY-UFP`／`HJ-CTEP`；H 的 MHC Formation／Temporal Topology | 太乙：生成與自治形成；皇極：多尺度時序與演化；不是新增中央 Kernel | **承接＋命名／Profile 化** | E52、E54 |
| L14 | SLF／Lattice／勢場／量子靈感 | `RPDF` 形式論；SLF 為可選運算表示；HQCD-ADS 候選動力視圖 | 經典工程形式優先；物理量子／意識／新物理定理隔離 | **收窄／隔離**；不得把類比當實證 | E06、E30 |
| L15 | 雙重 Harness（HQMCF-QFC V7 分支） | `G_CTFE = G_P ∧ G_M` → AFC 四軸 `G_P ∧ G_M ∧ G_C ∧ G_E` 併入 ONE TQAEP | 語意／數學／代碼／工程效果各為驗收軸；不是四套 Runtime Harness | **獨立承接**；與 VNEH 非同一概念，不可混稱 | E41、E47 |
| L16 | 防重複控制面／反權威膨脹 | RPDF ≠ Engine；RPEP ≠ ECP；QSRF ≠ 中央指揮；JIT ≠ 固定 Scheduler；MHC ≠ 新 OS；RPDF ≠ 中央 Harness | 以唯一權威與責任分工避免新中央控制面 | **拒絕反例／硬邊界** | E19、E22、E32、E46、E52 |

## 3. 承接機制詳解

### 3.1 「上德不德／無形 HARNESS」：不是消失，而是從治理口號被拆進硬契約

V5.5 的原句把「上德不德」解為：「成熟治理不必以獨立控制機制不斷介入」；但它同時加上工程條件：「共同協議必須具有實際狀態轉移與作用強制能力，而不是只存在於 Agent 的 Prompt 或自我理解中」（E07）。V5.5 也明言 VNEH 是「邏輯運算責任，不是要求建立兩個全域中央服務」（E09），且「無形 Harness 取代全部獨立安全與驗收責任」不成立（E10）。

E10 把這個方向轉成三組可辨識機制：

- 價值／治理：`MGC × VAGF × QSRF`、hard constraints、共同可行域（E17、E24）；
- 行動語意：`RPDF` 是上位形式論，`RPEP` 是執行語意契約，不建立獨立引擎或第二 ECP（E19）；
- 實際作用：ONE ECP／Native PEP 與 TQAEP 保有安全、對帳與獨立驗收（E20、E52）。

所以 VNEH 的**功能**有承接，且被再形式化；但「VNEH」作為正式架構名詞在後續文件並未持續，不能說有字面 alias 已被凍結。v3 應將 VNEH 放在「歷史概念／候選術語」欄，並標明其現行功能落點，而不是當成 active Runtime 组件。

### 3.2 「動力場／勢場」：真正承接詞是 RPF／RPS／RPD，不是「動力場」

V5.5 已要求區分「場」與「勢」：場是 scoped affordances／resources／relations／policy／Habitat，勢是五類合法可達優勢，非物理能量（E02）。同一份 V5.5 又提醒：Lattice 不是任意 graph 都自動具備，且不同量綱不得任意加總（E06）。

E10 的關鍵正名是：

- `RPF`＝Relational Propensity Field（使命相關條件及候選空間）；
- `RPS`＝Relational Propensity State（當前可觀測關係勢態）；
- `RPD`＝Relational Propensity Dynamics（狀態、關係、作用及演化規律）；
- 三者均是 SUNDF／SUNMF 及既有關係契約的衍生表示，沒有獨立真值寫入權；`RPD` 也不自行執行外部作用（E24–E25）。

E10 更以整節「關係場不等於動力場」明言：Field 描述運算條件，Dynamics 描述變化規律，Lattice／Graph 描述結構，Runtime 承擔實際作用，不可互相等同（E31）。「動力場」因此不是被後續文件升級成的新正式名詞；它是被拆解後留在標題、解釋性語句或歷史語彙中的舊詞。

五勢則由 V5.5 的「五類」抽象（未在主要辭典列全五名）在 E10 被明確列成 `P_env / P_res / P_cap / P_rel / P_evo`，且明言不可直接相加或稱作宇宙智慧、價值、成功率（E24）。

### 3.3 Harness／Loop：「上位中心被取代、局部功能降格保留」是跨文件一致裁決

這不是單一文件的修辞，而是連續四層的限制：

1. V5.5：Agent Dynamics 取代 Harness-centric Architecture 為最高原則，但不取消 Runtime、持久化、合法性強制、錯誤恢復及正式驗收；只是改變能力的最高法位（E11–E12）。
2. E10：RPDF＋RPEP 是上位運行語意，Harness＋Loop 是局部執行實現；保留 Native Harness 不代表退化，讓 Harness 再次成為中央核心才是退化（E23、E26–E27）。
3. E12-EDD：RPDF 原生運行模式與 Harness／Loop／多向飛輪責任**保全**；在「緣」的映射上，Harness 只是 TypedConditionRelation 的一種實現，不自行授權（E34–E35）。
4. E12_SWOF：明文「不能因為 RPDF／RPEP 成為更高層的統一運算語義，就取消 Harness／Loop 的實際工程責任」；場式運算仍需狀態轉換、事件、重試、讀回、恢復，這些可由 Native Habitat 承載，「不必另造中央 Harness」，但不能從工程契約消失（E37、E39–E40）。

全域藍圖與 H 再把責任接起來：G 直接承接 18 項責任遷移（E43）並以「RPDF×RPEP」占上位中心法位（E46）；H 則將 `Inner Harness` 對到 `MHC Local Harness`、`Outer Harness` 對到原生治理與作用邊界、`Durable History` 對到 SUNDF／Effect Ledger、`Tool Approval` 對到 ONE ECP／Native PEP（E53）。因此「Local Harness」仍有工作可做，但其合法角色是局部，不是中央主導。

### 3.4 Agent → Holon／MHC：本體有承接，但不是同義替換

V5.5 已用明確的三分：

- **Cell**：最基本具現運算單元；
- **Holon**：有相對自治及合作能力的功能整體；
- **Agent**：Holon 的原生相容 Profile（E14）；

且「不同 Cell 不需要全部具備獨立 LLM、Loop 或永久記憶」（E15）。V5.5 另將全面刪除 Agent 判為反模式，保留 Agent role adapter 與 Cell/Holon 本體（E04）。

E10 進一步說：這不是取消 Agent，而是取消「所有智慧運算都必須先建立 Agent」的架構前提；Agent→Holon、Sub-Agent→Cell、Agent OS→Habitat、Harness＋Loop→RPDF 的箭頭代表上位抽象重構，不是型別等價或底層功能刪除（E21）。H 則把 MHC 定義為「Cell 基本運算契約＋HFP 自治資格＋HMGF 五組件＋局部全域拓撲組合規格」（E48–E50），並保留 Agent 為 Holon 的原生相容 Profile（E49）。

**但這裡有一個結構風險**：V5.5 的 Cell 契約是 7 欄 `(ι,P,B,S,Γ,R,ℓ)`（E15）；v2 的「MHC 候選形式」用 10 欄 `C_i=(I,M,S,K,B,P,R,G,E,L)` 並把 `P local policy/harness` 放在裡面（E57）；H 又把 MHC 說成多項組合（E50）。三者不必然矛盾，但層級、基數、欄位對應未經 schema freeze。v3 不能只把 `MHC` 當成 `Cell` 或 `Holon` 的別名，應明列「MHC 是組合契約／規範視圖或是基本單元」的待裁決問題。

### 3.5 四個 Harness 必須分欄

| 類型 | 來源／落點 | 是否被「取代」 | 正確 v3 寫法 |
|---|---|---|---|
| VNEH／無形 Harness | V5.5；治理嵌入價值協議與原生運行 | 概念功能被 `MGC/VAGF/QSRF + RPEP` 承接；不由單一服務取代 | 宣告為 lineage／候選概念，不作 active runtime |
| Native／Local Harness | V5.5 的 Local Harness & Loop；E10 局部實現；G 的 Native Habitat；H 的 MHC Local Harness | 不取代；降為局部執行／修復能力 | 強制加註 `legacy_runtime_alias`；primary 用 Native Habitat／MHC Local Dynamics 等現行名稱 |
| 雙重 Harness | HQMCF-QFC V7 的 CTFE 分支；SWOF、G 繼承；G、SWOF 擴充為四軸 | 不作 Runtime Harness；被併入 ONE TQAEP 的四軸／證據契約 | 只作驗收 lineage；不要和 VNEH 合併 |
| AES engineering harness | v2 §12.3；本輪可重算 `harness/sunf_*.py` | 與 SUNF Runtime 無關，不在同一權威域 | 用 `engineering_harness` scope；不得被誤讀為 SUNF 遺留 Agent Harness |

## 4. 為何會產生「承接斷裂」的誤解

1. **詞面退場大於概念退場**：`VNEH`、`上德不德`、`無形 HARNESS` 在 V5.5 後幾乎不再出現；但相關功能逐步遷移到 `MGC/VAGF/QSRF`、`RPDF/RPEP`、BoundaryContract、ONE ECP/TQAEP。若只做詞頻比對，會將「改名」誤判為「斷裂」。
2. **「勢場／動力場」被拆分後留下舊詞殘影**：後續文件主要以 `RPF/RPS/RPD/RPDF` 說話，仍然偶爾以「動力場／勢場」作標題或說明；字面不一，易被當作不同發明或源頭消失。
3. **上位法位反轉與局部保留同時存在**：只讀「取代 Harness-centric Architecture」會以為刪除全部 Harness；只讀「Local Harness」又會以為舊架構復辟。正確讀法是「角色降位／功能保留」。
4. **Harness 同形異義**：至少四類（上表）。沒有 scope tag 時，V5.5 的 VNEH、H 的 Local Harness、G 的雙重 Harness、AES 的 verification harness 會被合併成一個假概念。
5. **MHC／Holon／Cell 的三份定義未做統一 schema**：V5.5 7 欄 Cell、v2 10 欄候選 `C_i`、H 的組合式 MHC 並存；沒有 mapping table 時容易被看成互相衝突或同義。
6. **v2 壓縮了 lineage 層**：v2 以六份核心來源收斂 SUNF 上位契約，對 SUNF V2.0-HMGF 討論的引用充分，但未將 V5.5 → E10 V1.3 → E12-EDD／E12_SWOF → 全域藍圖這條詞彙遷移鏈放進正文或附錄；導致讀者直接見 `RPDF`／`MHC`／`Local Harness` 而看不到來源。

## 5. 前輪 v2 藍圖的具體缺口

| 缺口 | v2 定位 | 問題 |
|---|---|---|
| V2-G01 來源覆蓋不完整 | V2:58-69, 803-825 | 六核心來源表沒有 V5.5 藍圖／討論、E12_SWOF；E10 V1.3 只在 69 行被列作責任意義核對，不在 lineage 表內；附錄 17 條證據無 V5.5 承接條目。 |
| V2-G02 正式詞出現但缺譜系 | V2:111-124, 128-140 | 有 `RPDF`、`RPEP`、`MHC`、`Local Harness`，但未說它們從 V5.5／E10／E12_SWOF 的哪個責任演化而來；字面 `VNEH/上德不德/無形 Harness/五勢/勢場` 等 0 命中。 |
| V2-G03 仍以 Harness 作為一級標題／構件 | V2:118, 133, 138, 665, 681 | L3 有 `Local Harness`、MHC 五大責任有 `Local Harness & Loop`、§12 標題「HARNESS × LOOP」；未標 compatibility alias 或 scope，容易重新錨定。 |
| V2-G04 Harness 同形異義未拆 | V2:683-684 vs 138 vs 665 | §12.3 的 HARNESS 是可重算工程驗證；L3/§2.3 的 Local Harness 是 Runtime 局部實現；同名不同域，v2 沒區分。 |
| V2-G05 缺 RPDF／RPEP 防誤用硬規則 | V2:118-122 | 將 RPDF×QSRF 放 L2、RPEP 放 L5，但沒有 E10 AR05/AR06 等級的「RPDF 不得成為中央 Harness；RPEP 不得成為第二 ECP；QSRF 不成中央指揮」明列。 |
| V2-G06 缺「上位重構不等於刪功能」承接句 | V2:118-122, 126-140 | 雖保留 Local Harness，仍未敘明這正是 V5.5／E10 的刻意設計（保留局部、反轉中心）；無法阻止後續 AI 把它當遺漏或當主架構。 |
| V2-G07 MHC／Cell／Holon／Agent 對映缺失 | V2:128-140 | v2 直接用 10 欄 C_i 稱 MHC；未對映 V5.5 的 7 欄 Cell、Holon 自治整體、Agent 角色／Profile、HFP，亦未 marking 本體未定。 |
| V2-G08 雙重 Harness 分支未現身 | V2:398-410, 773-784 | 有四軸驗收，但沒有 `G_CTFE = G_P ∧ G_M` 的來源與「不是四套 Harness」的限制；CR 清單亦無相關詞義凍結項。 |
| V2-G09 缺 legacy-to-native／anti-anchoring 規則 | V2 全文；尤見 681-686 | 無舊詞降級表、主詞優先表、禁用搭配、alias 生命週期、scope tag；因此「以新法位取代小詞、卻繼續用舊詞作章名」的錨定風險未被處理。 |
| V2-G10 缺 lineage CR | V2:773-784 | §14.2 的 CR 沒有詞彙 alias／MHC 本體／Agent Dynamics 歷史名分／五勢量測與 schema 統一等項目。 |

補充：本 lane 開始讀取時，v2 藍圖與 v3 工作抄本內容相同（皆 83,978 bytes／836 行／SHA `68f7…a954`），尚未有任何 lineage 修補章。此為檔案快照事實，不預判 Main 後續合併結果。

## 6. v3 建議新增／修補的章節與規則

### 6.1 建議章節

1. **§1.2.1「跨版本來源譜系」**：在六核心來源之外，明列 V5.5 藍圖／討論、E10 V1.3-rc.1、E12-EDD 討論、E12_SWOF、V5.6／RPDF×RPEP lineage，標示它們為 lineage／support 而非新的 canonical authority。以免膨脹六核心，但補齊詞源。
2. **§1.6「詞彙承接、改名與禁用原則」**（或 §2.0）：定義 `承接／升級／收窄／改別名／拒絕／未定`；宣告「功能存在不依賴字面沿用，詞面殘留也不等於法位未變」。
3. **§2.1.1「Ontology-first 命名與 anti-anchoring」**：primary layer 優先使用 `MHC／Cell／Holon、RPF／RPS／RPD／RPDF、RPEP、VAGF／MGC／QSRF、Semantic Topology JIT／Dynamic Holarchy、ONE ECP／ONE TQAEP`；`Agent／Sub-Agent／Swarm／Harness／Loop` 僅在角色視圖、legacy compatibility、歷史對照或工程 assurance 中出現。
4. **§2.2 修訂**：在 L2／L3／L5 加註「RPDF 是形式論，不新增引擎；RPEP 是執行語意，不取代 ECP；Local Harness 是局部 legacy alias；不得由 RPDF×RPEP 建立第二 Scheduler／ECP」。
5. **§2.3 修訂＋新表「MHC／Cell／Holon／Agent」**：並排 V5.5 7 欄 Cell、Holon、Agent Profile、H 五組件、MHC 組合式定義、v2 10 欄候選；明示「10 欄 vs 7 欄」是擴充或不同視圖，待 schema owner 裁決，禁止直接說等價。
6. **§7.3 修訂**：加一段「雙重 Harness（`G_P∧G_M`）屬 CTFE／TQAEP lineage，不是 Runtime Harness；四軸是同一驗收契約的擴充，不是四套 Harness」。
7. **§9.6 或 §10.4「V5.5 → E10 → E12-EDD／E12_SWOF → G → H → v3 Crosswalk」**：嵌入本報告 L01–L16 精簡版，附 30+ locator 或引用本 lane REPORT。
8. **§12.3 修訂**：把現有 HARNESS／LOOP 硬規則明確分成 `engineering_harness`（AES 可重算驗證）、`legacy_runtime_harness`（compat alias）、`local_runtime_mechanism`（現行原生實現）。標題建議改為「JIT 研究／施工 verification 與 legacy runtime compatibility」，不再以 HARNESS × LOOP 當 Runtime 一級名稱。
9. **§14.2 新增 CR**：`CR-LINEAGE-01`（VNEH／RPDF／RPEP 整體 alias 未 freeze）、`CR-LINEAGE-02`（MHC 7／10 欄與 Cell/Holon 分型）、`CR-LINEAGE-03`（Local Harness 是否正式更名／只作 alias）、`CR-LINEAGE-04`（五勢量測、向量與 schema）、`CR-LINEAGE-05`（Agent Dynamics、Dynamic Holarchy、雙重 Harness 之正式命名邊界）。
10. **附錄 B「Glossary & Legacy-to-Native Mapping」**：逐詞列出 `primary term / legacy alias / allowed context / forbidden use / schema status / evidence refs`；任何舊詞回歸必須經 alias lifecycle 及 regression。

### 6.2 建議納入附錄的 Legacy-to-Native Mapping

| 舊詞／當代詞 | v3 primary term | 合法落點 | 禁止用法 |
|---|---|---|---|
| Agent | 受委派角色；Holon 原生相容 Profile | 任務角色、操作視圖 | 作為第一性本體或所有運算前提 |
| Sub-Agent | 受委派局部角色 | bounded scope 任務 | 當成 Cell 或 Holon 的必然型別 |
| Swarm | JIT 臨時合作關係 | 任務級組織視圖 | 固定權力階層或常駐服務 |
| Agent OS | Habitat／Native Runtime | 承載、能力綁定 | 第二套 OS／Kernel |
| Agent Harness | BoundaryContract＋Native PEP＋局部原生機制 | legacy 說明、局部實現 | 中央主導控制面或全域編排器 |
| Loop | RPD／HQCD-ADS＋事件驅動有界作用；局部 bounded recovery | 動力學責任、MEC 生命週期 | 單一大遞迴 Loop 或持續 Think-Act 預設 |
| Orchestrator／Scheduler | Semantic Topology JIT、Dynamic Holarchy、原生排程 | L4 組合與原生承載 | 第二排程器或全球中央 Orchestrator |
| Tool Router | RPEP＋QSRF＋Native Habitat adapter | 受治理工具選擇／作用 | 繞過 ONE ECP 直接作用 |
| Agent Dynamics | RPDF×RPEP＋HQCD-ADS | lineage 名詞、上位動力視圖 | 獨立 Engine 或新 Runtime 品牌 |
| VNEH／無形 Harness | MGC×VAGF×QSRF＋Boundary／PEP | 歷史概念、治理原則 | 作為已凍結服務、Owned control plane、獨立安全替代 |
| Local Harness | Native Habitat 局部機制／MHC Local Dynamics（建議） | compatibility alias 或 bounded local recovery | 一級主架構名、中央 Harness、AES engineering harness 混稱 |
| Workflow | 每 revision 的 typed DAG 投影 | 計畫視圖 | 固定靜態流程為唯一執行結構 |
| Memory／Context | SUNDF／SUNMF scoped projection | 狀態、證據、認知投影 | 第二事實來源或全域共享記憶 |
| Double Harness | CTFE `G_P∧G_M` → AFC 四軸 under ONE TQAEP | CTFE／TQAEP lineage、驗收 | 與 VNEH 混同、四套 Runtime Harness |

### 6.3 可直接採用的 v3 寫作規則

- **Scope tag 強制**：文中凡出現 `harness` 字串，至少加 `engineering_harness`、`legacy_runtime_harness`、`legacy_alias_local_harness`、`double_harness_gate` 之一 scope；未標者不得作 primary layer。
- **主詞先行**：第一次提到舊詞，用「現行術語（舊詞／compat alias）」格式；例如「MHC Local Dynamics（legacy Local Harness）」。
- **反向閱讀守則**：「RPDF＋RPEP 為上位」不得推論為「Harness＋Loop 無責任」；「保留 Local Harness」不得推論為「Harness 仍是中央架構」。
- **候選標記保留**：VNEH、RESI、MHC 五組件、Dynamic Holarchy、Agent Dynamics 均保留 `CANDIDATE／UNFROZEN`；不得以文件字數或跨文件重複代替實機／Owner 核准。
- **舊詞回歸防線**：新增 schema 欄名、DAG node 名或 CLI 子命令不得未經 crosswalk 就使用 Agent／Harness／Loop／Agent Dynamics 作 primary term；必須先登錄 alias 及對應現行權威。

## 7. 精確證據帳本（58 條；短引文與行號）

### V5.5 藍圖／討論

- **E01｜V5B:995**：「德｜合法局部內生演化價值律｜reward、自評非德」。
- **E02｜V5B:1005-1006**：「場｜scoped affordances、resources、relations、policy/Habitat｜不是物理能量」；「勢｜五類合法可達優勢、協同成勢｜不等數量/控制力」。
- **E03｜V5B:1031-1035**：「Holon｜可自治又可加入全體的運算整體｜不等單一 Agent」；「Agent/Sub-agent｜role/bounded delegated role｜非第一性本體」。
- **E04｜V5B:157**：「R30 全刪 Agent → 命名取代責任……Agent role adapter、Cell/Holon 本體」。
- **E05｜V5B:20364,20377**：「各自的 Local Harness & Loop」；局部控制責任欄「Local Harness」。
- **E06｜V5B:256**：「勢 = 合法可達成果促成優勢；五勢依 V 原定義，非物理能量」；「不能將任意 graph 當 lattice 定理」。
- **E07｜V5B:33516-33529**：「上德不德｜成熟治理不必以獨立控制機制不斷介入」；「共同協議必須具有實際狀態轉移與作用強制能力，而不是只存在於 Agent 的 Prompt 或自我理解中」。
- **E08｜V5B:33574-33589**：「真正成熟的無形 Harness，應直接在資源操作函數內使用原子預約、版本控制、權限及取消語意」；「治理責任不是被刪除，而是被編入共同運算規律之中」。
- **E09｜V5B:33643**：「共同價值模型與無形 Harness 都是邏輯運算責任，不是要求建立兩個全域中央服務」。
- **E10｜V5B:33671-33673**：「共榮價值協議成為無形 Harness｜採納，必須具有實際運行及作用語意」；「無形 Harness 取代全部獨立安全與驗收責任｜不成立」。
- **E11｜V5B:33836-33837**：「Agent Dynamics 取代 Harness 主體控制架構｜採納為架構遷移目標」；「Agent Dynamics 取代 Harness 全部功能責任｜不採納」。
- **E12｜V5B:34847,34866**：「Agent Dynamics 不應以廢除這些能力為目標，而應改變它們在整個架構中的最高法位」；「Agent Dynamics 取代 Harness-centric Architecture，成為最高架構原理」。
- **E13｜V5B:45946-45951**：「Manifold Holon Cell……工程縮寫 MHC」；「舊 1.0／2.0＝AI Agent＋Agent Harness＋Orchestrator；次世代 3.0＝Manifold Holon Cell＋……＋Ψ-ℰ-Υ 飛輪」。
- **E14｜V5D:30453-30455**：「Cell 作為最基本的具現運算單元」；「Holon 作為具有相對自治及合作能力的功能整體」；「Agent 作為 Holon 的原生相容 Profile」。
- **E15｜V5D:30490-30505**：「C_i=(ι_i,P_i,B_i,S_i,Γ_i,R_i,ℓ_i)」；「不同 Cell 不需要全部具備獨立 LLM、Loop 或永久記憶」。
- **E16｜V5D:22641-22650**：「V3.1 Invisible Harness｜共同價值規律成為局部智慧體與群體的內生治理機制」；「Value-Native Emergent Harness（VNEH，價值原生湧現式無形治理）」。
- **E17｜V5D:8055-8061**：「元價值協議……MGC × VAGF × QSRF」；「驅動任務協議的動態生成」。
- **E18｜V5D:24011**：「Agent Dynamics 不應以廢除這些能力為目標，而應改變它們在整個架構中的最高法位」。

### E10 V1.3-rc.1

- **E19｜E10:6713**：「RPDF 是上位運行形式論，RPEP 是可執行語意契約。兩者均不應建立獨立中央引擎或第二套 ECP」。
- **E20｜E10:6731-6732**：「固定 Agent 全面消除｜不成立｜拒絕」；「Harness／Loop 全面消除｜不成立｜拒絕」。
- **E21｜E10:6768**：「這並不是取消 Agent，而是取消『所有智慧運算都必須先建立一個 Agent』的架構前提」。
- **E22｜E10:6785**：「Agent → Holon、Sub-Agent → Cell、Agent OS → Habitat、Harness＋Loop → RPDF 的箭頭代表上位抽象重構，而非型別等價或底層功能刪除」。
- **E23｜E10:6795**：「RPDF＋RPEP 是上位運行語意，Harness＋Loop 是局部執行實現」。
- **E24｜E10:6907,6920-6930**：「RPS 五勢向量」；「五勢是具有不同量綱、觀測方法及作用域的工程向量」；「不能直接將五勢相加」。
- **E25｜E10:6997-7005**：「RPF……使命相關的條件及候選空間」；「RPS……當前可觀測關係勢態」；「RPD……狀態、關係、作用及演化規律」；三者「不具有獨立真值寫入權」／「不具有自行執行外部作用的權限」。
- **E26｜E10:7860-7864**：「不再需要全域中央 Harness 控制所有運算體」；「保留已合格的原生 Harness 作為局部執行能力」；「不刪除安全、授權、作用、恢復及驗收責任」。
- **E27｜E10:7905**：「保留 Native Harness 不代表架構退化；讓 Harness 重新成為整體系統的中央運行核心，才是架構退化」。
- **E28｜E10:7919-7934**：「Event → Scoped State Projection → Relational Propensity Formation → Joint Feasibility → Minimal Native Activation……」，且「前者由 Agent 的持續運行驅動；後者由使命、環境事件、合法關係、資源及實際效果共同驅動」。
- **E29｜E10:7965-7967**：「五勢描述系統當前具備甚麼成果促成條件；動力學描述這些條件如何改變」；「不能將五勢、六類動力學、六類 Loop 及十四項飛輪混成同一組型別」。
- **E30｜E10:8080-8106**：「關係場不等於動力場」；「Field 描述運算條件，Dynamics 描述變化規律，Lattice／Graph 描述結構，Runtime 承擔實際作用」；「經典工程形式論優先」。
- **E31｜E10:8363-8377**：「關係勢場・勢態・動力學・執行語意」；「取代 Harness＋Loop 的上位中心法位」；「Agent Role／Native Harness／Loop／DAG／FSM 為局部實現」。
- **E32｜E10:8461-8462**：「AR05｜RPDF 成為中央 Harness｜RPDF 僅承擔形式論」；「AR06｜RPEP 成為第二 ECP｜復用正式作用管線」。

### E12-EDD × HY-LTK × SUNF-VNMCE 討論

- **E33｜E12D:817-818**：「RPDF 原生運行模式」；「Harness、Loop 與多向飛輪責任保全」。
- **E34｜E12D:1006-1010**：「Harness 只是其中一種實現形式」；「Harness 負責合法條件的運行綁定，不等於全部條件關係，也不自行授予權限」。
- **E35｜E12D:2860**：「雙向因果｜RPDF、HQCD｜繼承」。

### E12_SWOF 升級／算法函數代碼蒸餾討論

- **E36｜SWOF:79**：「Harness／Loop 工程責任的重新定位」。
- **E37｜SWOF:301**：「不能因為 RPDF／RPEP 成為更高層的統一運算語義，就取消 Harness／Loop 的實際工程責任」。
- **E38｜SWOF:419-425**：「先辨識目標、關係、價值及能力需求，再具現最小充分的運算組織」；「普通函數、工具、模型、Agent 或多 Agent 組織使用共同的能力介面」。
- **E39｜SWOF:452,470**：「把原本散落在 Agent Harness、Loop、Workflow、Scheduler、Tool Router 的決策及執行責任，放進共同的關係與作用語義中」；「RPDF 負責表示及求解關係勢態；RPEP 負責將合格候選轉換為合法的執行作用」。
- **E40｜SWOF:748-754**：「即使 SUNF-VNMCE 在上位採用關係勢態及場式運算，實際執行仍然需要：狀態轉換、事件、排程、重試、終止、權限檢查、作用回讀、錯誤恢復及資源回收」；「可以由 Native Habitat 承載，不必另造中央 Harness」；「但不能從工程契約中消失」。
- **E41｜SWOF:6994-7017**：「G_CTFE = G_P ∧ G_M」；「正確轉譯不保證數學成立；數學成立也不保證原典轉譯正確」；「不是新增四套 Harness，而是在既有雙軌設計及 ONE TQAEP 中增加工程驗收維度」。

### 全域工程整合藍圖

- **E42｜G:8664**：「RPDF＋RPEP 是上位運行語意，Harness＋Loop 是局部執行實現」。
- **E43｜G:8678,8703-8705**：「Harness 的18項完整責任遷移」；「這18項責任必須形成正式的 Architecture Responsibility Registry」；「不允許兩個互相競爭的權威」。
- **E44｜G:8717**：「保留 Native Harness 不代表架構退化；讓 Harness 重新成為整體系統的中央運行核心，才是架構退化」。
- **E45｜G:8744-8746,8752-8761**：「前者由 Agent 的持續運行驅動；後者由使命、環境事件、合法關係、資源及實際效果共同驅動」；六類 Loop 映射且「不是嚴格一對一等價」。
- **E46｜G:9173-9197**：「RPDF × RPEP｜關係勢場・勢態・動力學・執行語意｜取代 Harness＋Loop 的上位中心法位」；「Agent Role／Native Harness／Loop／DAG／FSM 為局部實現」；「ONE ECP × Native PEP」「SUNDF × ONE TQAEP」。
- **E47｜G:20478-20524**：「雙重 Harness 是本輪最值得直接繼承的工程設計」；「G_CTFE = G_P ∧ G_M」；「G_AFC = G_P ∧ G_M ∧ G_C ∧ G_E」；併入 ONE TQAEP。

### SUNF-VNMCE V2.0-HMGF 討論

- **E48｜H:10575-10579**：「其中第30輪已將……提出正式名稱 Manifold Holon Cell（MHC）」；「本報告後續統一沿用既有 MHC……不另外建立 HMC 基本物件」。
- **E49｜H:10583-10597**：「Cell：最基本的具現運算單元。Holon：具有相對自治及合作能力的功能整體。Agent：Holon 的原生相容 Profile」；並列七欄 Cell 契約。
- **E50｜H:10607**：「MHC 應當成為：Cell 基本運算契約＋HFP 自治資格＋HMGF 五組件＋局部全域拓撲組合規格」。
- **E51｜H:11040-11046**：「Local Harness｜局部動力學、預測對帳、Re-charting」；五組件全部保留，不是新增五套服務。
- **E52｜H:12020-12035**：「TY-UFP｜生成與自治形成｜MHC Formation」；「HJ-CTEP｜多尺度時間與演化｜Temporal Topology」；「RPDF｜關係勢態動力整合｜多目標約束及動態平衡」；「Semantic Topology JIT｜最小充分能力具現｜Dynamic MHC Composition」；「RPEP／Native Habitat｜原生事件及作用｜Cell Lifecycle」；「ONE ECP／Native PEP｜正式作用准入｜Hard Boundary」；「ONE TQAEP｜獨立驗收」。
- **E53｜H:12160-12168**：「Inner Harness｜MHC Local Harness」；「Outer Harness｜原生治理及作用邊界」；「Durable History｜SUNDF／Effect Ledger」；「Tool Approval｜ONE ECP／Native PEP」。
- **E54｜H:12614-12626**：「RPEP × Native Habitat：從 Agent 生命週期深化為 MHC 生命週期」；Spawn／Align／Compose／Act／Observe／Reconcile／Distill／Dissolve 並列。

### 前輪 v2 藍圖（缺口定位）

- **E55｜V2:58-69**：「六份核心來源與 lineage」表列 1–6；第 69 行只把 E10 V1.3 列作「責任意義核對」，未列 V5.5／E12_SWOF。
- **E56｜V2:118-122**：L3 責任含「Local Harness」；L5 含「RPEP／Native Habitat」；表內無 lineage 或防誤用句。
- **E57｜V2:128-140**：「MHC（Manifold Holon Cell）候選形式」10 欄 `C_i`；五責任含「Local Harness & Loop（有界修復）」。
- **E58｜V2:683-684,803-825**：§12.3「HARNESS：只驗可重算事實……」「LOOP：只對真 gap／fail 做有界回讀／修補……」；附錄 A 17 條證據無 V5.5／E12_SWOF 的承接定位。

## 8. 未解項與不升格邊界

1. **MHC 本體層級未凍結**：H 的 MHC = Cell contract + HFP + HMGF 五組件 + 拓撲；V5.5 Cell contract 7 欄；v2 10 欄同名 `C_i`。須由 schema owner 指定「MHC 是單體契約、組合視圖或複合型別」，並做欄位表。
2. **Local Harness 命名策略未決**：H 保留並深化為 `MHC Local Harness`；v2 也保留。若 v3 目標是最小錨定，建議 primary 改稱 `MHC Local Dynamics／Reconciliation` 並把 Local Harness 僅列 alias；但這是文獻設計裁決，需 Main／Owner 採納。
3. **VNEH 是否保留為正式 active alias 未定**：下游無直接使用；建議只作 historical concept alias，現行落點寫在 MGC×VAGF×QSRF、BoundaryContract、RPEP、ONE ECP。不得稱已有一個 VNEH 服務。
4. **Agent Dynamics 的正式地位未定**：V5.5 支持為最高架構原理之一；E10 以後 literal 幾乎只留在歷史或嵌入標題，實際由 RPDF／RPEP／HQCD-ADS 承接。可保留為 umbrella lineage，不宜另開 Engine。
5. **Dynamic Holarchy 是新名或新機制**：其字面主要在 H；較早文獻以 Semantic Topology JIT、動態 DAG、Re-charting、局部重構表達功能。需在 v3 登記為「新名稱、舊功能族」，不可說 V5.5 已有同一詞。
6. **五勢未量測／未標準化**：五勢向量與量綱在 E10 已列，但正規化、權重、比較方式及證據品質仍待使命定義；A0–A4 皆未跑，不得宣稱效率、成功率或量子優勢。
7. **雙重 Harness 與 VNEH 的合流不成立**：文件只顯示兩條不同 lineage（治理 vs 驗收），未見正式統一。v3 只可寫「共同服務於受治理工程閉環／ONE TQAEP」，不可寫「同一個 Harness 概念」。
8. **Owner 核准與實機證據仍缺**：本 lane 只做文件 lineage；SUNF Runtime、MHC Local Harness、RPDF/RPEP 實機、五勢量測、跨代演化與 effect/readback 均 `NOT_RUN／HOLD`。

## 9. 本 lane 限制

- 全程唯讀來源；不執行來源程式、不 import、不連網、不讀憑證；只有本目錄 `REPORT.md` 與 `result.json` 被寫入。
- 以指定來源為主；未對全部 64 檔 sources 作逐句全量比對。V5.5 的長篇歷史附錄（尤其 >30,000 行後）只作 lineage 證據，不作現行 normative spec。
- 字面命中統計僅辅助定位；真正的「承接」判準是責任、型別、邊界陳述與多份文件交叉一致。
- 本報告不構成產品發布、Owner ACK、J5、Runtime 資格或效能證明。
