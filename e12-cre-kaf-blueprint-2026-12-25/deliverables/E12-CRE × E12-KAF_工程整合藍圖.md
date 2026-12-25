# E12-CRE × E12-KAF_工程整合藍圖

**版本**：`v1.0.0-candidate / session 2026-12-25`  
**Mission**：`e12-cre-kaf-blueprint-20261225`｜**Goal**：`G-E12-CRE-KAF-BLUEPRINT-20261225`｜**Plan**：`P-E12-CRE-KAF-BLUEPRINT`  
**主契約骨架**：`AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md`  
**上位契約章節**：`AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md`  
**知識／證據面**：本地 AES `1.0.0`／AMBP `2026.12.23-r14`、AES-CKRS `0.7.0`；全部本地收據限 `TEST_ENV_ONLY`、`host_authenticity_verified=false`。  
**狀態**：研究方向 `RECOMMENDED_AS_CANDIDATE`；工程方案 `CANDIDATE`；已落機檢規格與可重跑 harness；正式產品／Runtime／Owner 核准／production release 全部 `HOLD／FAIL-CLOSED`。

> **法位聲明**：上位文件順序只用於裁決從屬，不把論述、討論、候選或歷史對話升格成 Owner 簽核事實。下列六層不得反轉：  
> 1. `SUNF-VNMCE V2.0-HMGF_討論`  
> 2. `E12-CRE V2.0 x E12-KAF_討論`  
> 3. `12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖`  
> 4. `12-EDD_12經統一工程解碼字典_藍圖`  
> 5. `《道德經》第一思想領域：道的本體論_SWNF工程解密轉譯`  
> 6. `HQMCF-QFC V7.0-MCF_藍圖`  
> 同層衝突才看版本、來源證據、責任邊界與獨立審查；文件排序不等於跨域授權。

---

## 00｜執行裁決、主契約骨架與全域範圍

### 0.1 一句話裁決

**把 E12-CRE 建為可持續累積的科研引擎，把 E12-KAF 建為它唯一的 append-only 科研與工程資產 Registry；以 E12-CTFE 的 D0–D7／IR0–IR4、Engineering Navigator 與 AFC 候選為編譯鏈；以 AES／AES-CKRS 為唯一工程控制與證據面；以 SUNF-VNMCE V2.0-HMGF 為唯一上位 Runtime 域。** 不新增第二 Agent OS、第二 Registry、第二 Runtime、第二排程器、第二 ECP/TQAEP 或第二 canonical writer。

本藍圖的十項不可談判決策（對齊 CANONICAL PLAN U-ADR-01..10 並補入 HY-LTK_Workspace）：

| ID | 決策 | 驗收含義 |
|---|---|---|
| KAF-ADR-01 | 文件上位與權威域分離 | 六層順序只解文件法位；不以 SUNF、AES、KAF、Profile 互相取代權威。 |
| KAF-ADR-02 | 單一工程控制面 AES | 所有施工有 Goal／Plan／Grant／Lease／Receipt；AES grant 不等於 SUNF runtime lease。 |
| KAF-ADR-03 | 單一研究證據面 AES-CKRS | 研究產出 Brief、claim、反證、四軸證據與 manifest；不得簽作用授權。 |
| KAF-ADR-04 | 單一 E12-KAF Registry | 五類邏輯資產共用一個 envelope／lineage；Wiki、FTS、圖、DuckDB、QMD 只是可重建投影。 |
| KAF-ADR-05 | 一套 E12-CTFE／IR | D0–D7 雙階段候選流程、IR0–IR4，不得新增 IR5／第二 compiler；IR4 缺 gate 即 `INSUFFICIENT_BRIDGE`。 |
| KAF-ADR-06 | Profile namespace 隔離 | `E10-10T`、`E12-11+1`、`PRIOR-11+1`、`HY-LTK`、`HQMCF-QFC`、`GENERAL` 不合算；名冊待 Owner 凍結。 |
| KAF-ADR-07 | HY-LTK 只作唯讀候選 Reference Profile | HY-LTK_Workspace v1.1.2-r3 可作隔離證據／方法／欄位來源，不得派工、訓練、授權、發布或成為第二 Runtime。 |
| KAF-ADR-08 | HQMCF 從屬且 FAIL-CLOSED | QF01–08 是功能契約族；MCF 是 Profile／namespace，不是第九 QF、第七 Kernel、第二 IR。 |
| KAF-ADR-09 | 來源、資料礦、教程、工作區預設不執行 | 不執行或 import `.py/.exe/.dll/.pyc/.ps1/.zip`，不讀 `.pem`／憑證，不整庫入 KAF。 |
| KAF-ADR-10 | 硬 AND、四軸證據、成熟度誠實 | 安全／權利／權限不可被平均分抵銷；A0–A4 未跑全 `NOT_RUN`；local PASS 只達 `TEST_ENV_ONLY`。 |

### 0.2 CANONICAL PLAN 00–05 → 本藍圖章節承接表

| CANONICAL 章 | 原始作用 | 本藍圖落點 | 保留方式 |
|---|---|---|---|
| 00 執行裁決、全域範圍與升級總覽 | 主契約入口 | §00、§01、§02 | 保留十決策、交付／不交付、主線順序 |
| 01 SESSION 全域清冊、前 RUN 繼承與 HY-LTK Lineage | 來源與 lineage | §02、§07 | 更新本輪 65 來源、HY Workspace 5,796 檔盤點；前 RUN 唯讀 |
| 02 升級變更帳本、衝突與來源處置 | 衝突裁決 | §03 | 保留衝突矩陣與來源 disposition；新增 HY 吸收處置 |
| 03 責任邊界、架構與契約規格 | 單一架構與 schema | §04、§05、§06 | 直接承接 AES／CKRS／CTFE／KAF／SUNF 邊界、單一 Registry |
| 04 施工優先級 DAG、JIT／HARNESS／LOOP 與評估 | 動態 DAG 與評測 | §08、§09、§10 | 20 個 KAF-WP；CKRS O0–O8；A0–A4 NOT_RUN |
| 05 保證、驗證、獨立審查與殘餘限制 | 保證與 claim ceiling | §11、§12、§13 | 全部本地 receipt 限 `TEST_ENV_ONLY`；CR/HOLD 公開 |

### 0.3 本輪實際交付與不交付

**已交付**：`《E12-CRE × E12-KAF_工程整合藍圖》`、34 條候選需求、8 個目標、20 個機讀工作包、12 條未解 CR、HY-LTK Workspace 吸收矩陣、13 種 strict schema definitions＋examples、86 個 unit tests、deterministic verifier、六成員 bundle、CKRS 動態 DAG 收據、五條研究 lane、fresh review、GitHub 出版與遠端讀回。

**不交付／不宣稱**：E12-KAF 產品程式或已部署 Registry、E12-CRE 可運行引擎、完整 11+1 原典與權利、HY-LTK 的 formal qualification／L3–L5／L4 native use、HQMCF 新定理或 IR4 已證、SUNF 產品 Runtime、actual provider effect/readback、production RuntimeLKG、Owner ACK、J5、密碼學 host attestation、任何效率／成本／成功率改善百分比。

### 0.4 唯一主線

`M0 基線與權利凍結 → M1 單一 Registry / envelope / evidence → M2 Navigator / 五 facets / stale → M3 HY 隔離與可重建索引 → M4 單一垂直切片 / HY 候選映射 / HQMCF guard → M5 harness / 安全 / 評測預註冊 → M6 SUNF 唯讀 Handoff dry-run / Owner CR / LKG 計畫`。  
在 Owner 未凍結 K0／Oracle／名冊／權利前，任何正式施工、部署、訓練、外部作用與 release 一律 `HOLD`。

---

## 01｜原始意圖、設計／升級原意、需求痛點、功能定位與技術選型

### 1.1 用戶原始意圖（original_intent）

1. **原始要求不是再多一套字典**：`source/E12-CRE V2.0 x E12-KAF_討論.md:1917` 明示「字典只能管理已經取得的知識；科研引擎則必須具備持續發現、研究、反證、形式化、實驗、蒸餾、工程實作與知識更新的能力。」這確立 E12-CRE 是科研引擎，12-EDD 是它的領域知識與候選治理層，不是被丟棄的舊版。
2. **要求把經典／數理來源接成可實作能力鏈**：同檔 `:20-22` 直接追問 HY-LTK、12-EDD 與 SUNF-VNMCE 的承接關係；`:1868-1872` 要求以「設計原意、需求、痛點、目標、要求」評估能最大化配合 AES 的「11 部典籍＋1 量子／科學研究域」科研引擎，並以單一 Owner、Native E2E、可無人值守為條件。
3. **CANONICAL 的規範化意圖**：`CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:20` 收斂為「把研究資料、領域解譯、契約、Runtime 邊界與受控施工整理成可累積的工程系統；不是再開第二 Agent OS、第二 Registry、第二 Runtime 或第二排程器。」此為上位整合表述，仍屬候選規範。
4. **原始動機到受治理架構**：`source/SUNF-VNMCE V2.0-HMGF_討論.md:22` 以「完整自洽、互補、完整閉環、多向飛輪」為驗收願景；`:15043-15047` 才把它提升為受治理自治運算生態。這是設計提案的成熟化，不是把早期比喻當事實。

### 1.2 設計原意與升級原意

- **一體兩域、分層編譯、證據交接、單一 Writer、單一 Runtime**：`E12-CRE...:1917-1919` 使 12-EDD 成為 E12-CRE 的持久知識資產層；`:2981-2985` 拒絕五套獨立資料庫，改採「一套統一科研資產織構，五類邏輯資產庫，多種可重建的檢索與圖譜投影」。
- **研究複利，不是文件數量膨脹**：`:3038` 指出若每次都重做搜尋與上下文重建，研究成本無法下降；`:3157-3176` 警告錯誤 AI 生成內容回流會造成污染，故「自成長應是合格知識與能力的增長，而不是文件數量的增長」。
- **先重用、再適配、再擴充，允許拒絕**：`:438-447` 的 Engineering Navigator 先找既有合格能力 `REUSE`，再 `ADAPT`、`COMPOSE`、`EXTEND`、`RESEARCH`、`REJECT`；`:418` 要求無合法映射時可輸出 `NOT_APPLICABLE／AMBIGUOUS／REJECTED`，不可為覆蓋率硬造程式。
- **雙階段候選編譯**：`:374-412` 以 D0–D7 先將典籍轉為工程形式規格，再轉為演算法／函數／程式候選；`:1218-1243` 的 handoff 欄位仍是候選。
- **三態分離**：`:2774` 明示「科研合格、工程交付合格、產品正式升格，是三種不同的狀態。」任何研究 PASS 不等於系統 PASS。
- **受治理的有限自治**：`:2548-2589` 以單一 Owner、單一 Main、按需專家與有界預授權取代無限自主；`SUNF...:14523-14550` 固定 24 不變量，候選預測不得直接升格為事實或權限。

### 1.3 需求與痛點

| 痛點 | 證據定位 | 本藍圖需求回應 |
|---|---|---|
| 研究不複利、每次重做 | `E12-CRE...:3034-3055` | REQ-KAF-004、005、026 |
| 五類資產分五套 DB 造成血緣分裂 | `E12-CRE...:2981-2985`、`:3188-3206` | REQ-KAF-005、006、007、018 |
| 概念多義被硬壓成唯一解或硬造程式 | `E12-CRE...:418-432` | REQ-KAF-012、015、016 |
| 架構完整度被誤判為產品成熟度 | `E12-CRE...:731-794` | REQ-KAF-027、031、032、034 |
| 來源修改後下游仍引用舊資產 | `CANONICAL...:274` | REQ-KAF-006、007、008 |
| 多控制面／多 Runtime／第二 Registry | `CANONICAL...:20-23`、`E12-CRE...:3030-3032` | REQ-KAF-003、019 |
| HY-LTK 私有語料與可執行供應鏈風險 | `E12-CRE_Workspace/HY-LTK_Workspace/control/rights_policy.md:5-9`；`CLOSEOUT_v1.1.2-r3.md:§2` | REQ-KAF-023、027–030 |
| A0–A4 未實測卻被拿來宣稱效率 | `CANONICAL...:360-368` | REQ-KAF-031 |

### 1.4 目標（Goals）

- **G-KAF-01**：形成可累積、可追溯、可拒絕的科研→工程資產鏈，而不是第五套平台。
- **G-KAF-02**：以單一 append-only Registry 管理五類邏輯視圖，維持穩定身份與版本血緣。
- **G-KAF-03**：把 D0–D7、IR0–IR4、Navigator、AFC 落成可機檢候選契約。
- **G-KAF-04**：對 HY-LTK_Workspace 做隔離、去識別、唯讀 adapter 與五資產映射，不升格其正式狀態。
- **G-KAF-05**：承接 SUNF 上位契約：Handoff、Effect/Readback、Admission/Assurance、LKG、16 契約與 24 不變量。
- **G-KAF-06**：研究／工程／產品三態分離，四軸證據不平均，成熟度與 claim ceiling 誠實。
- **G-KAF-07**：單人 Owner 可維護的 local-first 技術棧與最小垂直切片。
- **G-KAF-08**：把需求、CR、負例、拒收碼與驗收收據全部可重算、可審查。

### 1.5 功能與定位

| 責任域 | 唯一主要責任 | 可產出 | 不可做 |
|---|---|---|---|
| Owner／GENIE | 意圖、範圍、預算、權利、K0/Oracle、最終升格 | Owner ACK、release decision | 被 CI／schema／local PASS 取代 |
| AES | 工程控制與獨立保證 | Goal、Plan、Grant、Lease、Receipt、FSAR | 直接執行或取代 SUNF Runtime |
| AES-CKRS | 研究、來源證據、反證、audit | Brief、claim、四軸證據、manifest | 授予作用權、升格 ACTIVE |
| E12-CRE | 科研生命週期與方法協調 | 研究任務、三向轉譯、反例、蒸餾 | 第二 Runtime／第二 Registry |
| E12-KAF | 單一知識與工程資產 Registry | KafRecord、lineage、stale、可重建投影 | 簽發 grant/qualification、雙寫 SUNDF |
| E12-CTFE／12-EDD | 領域語義、候選 IR/AFC 編譯 | D0–D7／IR0–4、Navigator 候選 | 直接執行、直接作用、第二 compiler |
| HY-LTK | 華嚴參考 Profile 候選 | typed refs、候選語義、delta、反例 | 派工、訓練、授權、發布、第二 Runtime |
| HQMCF-QFC | 可選數理 Profile／domain guard | QF 功能族、數理守門、反例 | 第九 QF、第七 Kernel、新定理 |
| SUNF-VNMCE | 唯一產品 Runtime 域 | runtime canonical state、actual readback、Qualification | 由研究 PASS 或工程 grant 取代 |

### 1.6 技術選型與取捨

| 層 | 選擇 | 理由 | 邊界／替代 |
|---|---|---|---|
| 權威記錄 | Git＋Markdown／JSON／TEI | 可追溯、離線、diffable、單人可維護 | 大檔／科研資料不進 Git 歷史，改 Git-LFS／外部 store + digest |
| 結構查詢 | SQLite＋FTS5 | 零服務、交易一致、可重建 | 不是 canonical，刪除重建 |
| 詞法／混合檢索 | CKRS exact-lexical → QMD（候選） | 已有 ripgrep 收據；QMD 需獨立啟用與量測 | 不宣稱本次啟用 QMD；不得取代 Registry |
| 代碼／符號 | Tree-sitter、ctags、SCIP（候選） | 結構化 index 優於 LLM 猜測 | 跨檔語義索引需工具資格 |
| 科研資料 | Parquet＋DuckDB（按需） | 適合大型分析，不和 Registry 權威混同 | 需資料權利與 retention |
| 文件解析 | Docling／GROBID／TEI（候選） | 保留頁／行／span locator | 未核證版本與權利前只列候選 |
| 檢索圖 | NetworkX／typed graph 先，GraphRAG 後 | 追蹤反向 stale 優先 | GraphRAG 未有量測前不預設導入 |
| 測試／守門 | Python unittest＋strict schema＋negative cases | 零第三方、可重算 | 本地結構 PASS 限 `TEST_ENV_ONLY` |
| 參考 Profile | HY-LTK_Workspace 唯讀 adapter | 已在本地形成 v114 候選與 public projection | 不得執行／訓練／授權；須隔離與 adapter contract |

**明確不選**：五套獨立資料庫／五套圖譜引擎、第二排程器、無界 RSI、把 HQMCF／HY-LTK 升格成 Runtime、把未跑 A0–A4 寫成改善率、直接批次執行資料礦程式。

---

## 02｜SESSION 全域清冊、前 RUN 繼承與來源 lineage

### 2.1 本輪盤點（檔案系統重算）

| 區域 | 檔數 | Bytes | 處置 |
|---|---:|---:|---|
| `source/` | 65 | 36,542,820 | 唯讀主來源；64 唯一 SHA（1 份同內容不同路徑副本），逐檔 bytes/SHA/lines 見 `research/source-inventory.json`。 |
| `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/` | 83 | 723,040 | CANONICAL PLAN v2.0-upgraded 與前輪證據；唯讀骨架。 |
| `AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24/` | — | — | 327 條 inherited evidence ledger 與 00–11 報告；本輪引用為 bounded research input，不重算為新證據。 |
| `AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/` | — | — | 上位 v3 藍圖、strict schema v3、103 tests 與收據；唯讀上位章節。 |
| `E12-CRE_Workspace/HY-LTK_Workspace/` | 5,796 | 770,325,182 | 本地候選／研究資產；`private` 佔 5,468 檔／764,215,824 bytes；預設隔離、不執行、不 import、不讀 `.pem`。 |
| `SUNF-VNMCE V2.0-HMGF_Workspace/` | 0 | 0 | 尚無 SUNF 產品 Runtime 實作或部署。 |
| `資料庫/SWNF GENIE/` | 2,953 | 407,955,505 | 研究礦／教程／歷史設計；只作背景／方法供體，不執行、不整庫入 KAF。 |
| 本輪 `AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/` | 本回合產物 | 本回合產物 | 唯一新交付、控制、證據、收據與出版目錄。 |

### 2.2 核心來源 lineage（六份主來源）

| 法位 | 來源 | 行數 | Bytes | SHA-256 前 16 碼 |
|---:|---|---:|---:|---|
| 1 | `source/SUNF-VNMCE V2.0-HMGF_討論.md` | 15,118 | 649,485 | `bc726a01830c97e4` |
| 2 | `source/E12-CRE V2.0 x E12-KAF_討論.md` | 3,692 | 176,826 | `662811742d284df7` |
| 3 | `source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md` | 28,855 | 1,413,974 | `3a6beee1fe3c5d0f` |
| 4 | `source/12-EDD_12經統一工程解碼字典_藍圖.md` | 7,433 | 894,827 | `dad9b72b5b7826f7` |
| 5 | `source/《道德經》第一思想領域：道的本體論_SWNF工程解密轉譯.md` | 1,794 | 86,066 | `85ee057235901fd0` |
| 6 | `source/HQMCF-QFC V7.0-MCF_藍圖.md` | 117,318 | 6,905,746 | `533c3e625352899f` |

**主契約骨架**：`AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md`（53,552 bytes）；**上位章節**：`AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md`（123,372 bytes，1,062 行）；**上位 strict schema v3**：13 definitions。這些都是候選工程規範，不是 Owner 核簽產品。

### 2.3 前 RUN 繼承與不重複計分

- `AES_CKRS_LOOP_2026-12-23`、`E12_FOLDER_2026-12-23`、`HQMCF_2026-12-23` 三個更早 RUN 是同一 lineage 的歷史工作版本；舊 bundle 與 digest 原樣保留，不互相取代為新的獨立證據。
- `AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24` 的 65 檔 source inventory、327 條 ledger 與 11 份報告是本輪重要輸入；本次以新 brief、新 claims、新 report-audit 與新 manifest 重建，不把 inherited PASS 當本輪 PASS。
- `AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24` 的 13 definitions、103 tests、六成員 bundle 與 remote readback 是唯一上位 v3 參考；本輪新 schema 不覆寫或重新命名 SUNF 的 v3 欄位。

### 2.4 本輪為何以五條 lane 而非單一長文

本輪子代理寫入互斥 lane，Main 是唯一 canonical writer：`canonical_intent`（CANONICAL 骨架與意圖）、`e12_cre_kaf`（E12-CRE／KAF 核心）、`sunf_upper`（上位契約）、`lower_lineage`（下位來源＋HY Workspace 附錄）、`redteam_gap`（反證與 blockers）。各 lane 需附 `claims.json`、逐字 quote、行號範圍；Main 在 `research/research-report.md` 交叉裁決，不採多數投票。

---

## 03｜升級變更帳本、衝突鑑定與來源處置

### 3.1 前版 → 本藍圖升級帳本

| 項目 | 前版狀態 | 本藍圖裁決 | 保留／修改 |
|---|---|---|---|
| 主契約 | CANONICAL v2.0-upgraded 五份方案冊 | 收斂為本藍圖 §00–§13 一個工作入口 | 原 CANONICAL 保留紅線與六層骨架；不改原 bytes |
| 上位架構 | SUNF v3 的五個上位契約 | 以 §05 承接 Handoff、Effect、Admission／Assurance、LKG、16 契約／24 不變量 | 不新增第二作者權威；不把 v3 的 13 definitions 當 16 契約全部落地 |
| E12-KAF | 研究討論中的候選命名 | 正式作為 E12-CRE 內部領域資產層：單一 Registry、五 facets、append-only、stale propagation | 不建第二 Registry；不宣告已部署 |
| E12-CTFE | D0–D7／IR0–IR4 候選 | 納入 schema：`CompileStageRecord`、IR4 三硬條件與 `candidate_only=true` | IR0–IR2 名稱／欄位仍 HOLD 待凍結 |
| Engineering Navigator | 研究提案中的六決策 | 納入 machine contract＋negative tests：無證據可 `REJECT` | 不做強制六階段漏斗或關鍵詞直出程式 |
| HY-LTK_Workspace | 既有本地候選工作區 v1.1.2-r3 / v114 | 新增 §07 專門章、`hy-ltk-absorb-map.json`、五類吸收表與 WPs | 僅唯讀候選來源；不得執行、訓練、授權或成為第二 Runtime |
| HQMCF | 歷史大語料與 FAIL-CLOSED | 降為可選數理 Profile／domain guard；IR4 缺橋即 `INSUFFICIENT_BRIDGE` | 不建第九 QF、第七 Kernel、第二 IR |
| 資料礦／教程 | 隔離研究礦 | 只作背景／方法供體；不執行、不整庫入 KAF | 需 rights / license / TRC 才可成正式來源 |
| 評測 | A0–A4 計畫 | 全部保留 `NOT_RUN`，先預註冊 protocol 與 Owner threshold | 不填改善率／成功率／節省成本 |
| 驗證 | v3 103 tests | 本輪增加 13 schema definitions、13 examples、86 unit tests、20 WP DAG、20+ negative gates | 全部只支撐 `TEST_ENV_ONLY` |

### 3.2 衝突與裁決矩陣

| ID | 衝突／風險 | 來源事實 | 本藍圖裁決 |
|---|---|---|---|
| C-01 | 文件法位 vs 權威域 | 六層排序是 task 最高前提；權威域仍分離 | 六層只用來裁決從屬；不把 HQMCF／HY 升格為 Runtime。 |
| C-02 | `E10-10T` vs `E12-11+1` vs `PRIOR-11+1` | E10 為十經＋道基；E12 為 11＋1；PRIOR 只是 legacy 佔位 | 三個 namespace 隔離；名冊與 `+1` 定義待 Owner 凍結。 |
| C-03 | MCF 是否新增 QF／Kernel | HQMCF 自稱 MCF 是 profile namespace，不建第九 QF／第七 Kernel | MCF 只能是 `profile`／math guard；`profile_level` 與 `ir_level` 分欄。 |
| C-04 | HY-LTK 本地 closeout vs formal qualification | HY Workspace v114 自標 `LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED`，L3–L5 未完成 | 最高只列 `LOCAL_CANDIDATE_CLOSURE` / `SUPPORT_ONLY` / `CANDIDATE`，不得 formal qualification。 |
| C-05 | public readback/CI vs L5 release | `public_remote_receipt_v114` 自標 `PUBLIC_CANDIDATE_SYNCED (not L5)` | CI success 只證 public projection 可讀取；不得稱 L5 或 production。 |
| C-06 | HY private corpus vs KAF 知識入庫 | HY private 5,468 檔、764MB，public 僅 109KB | 私有 ledger、CBETA 原文、holdout、`.pem`、憑證全隔離；只可收 metadata／聚合／id 引用。 |
| C-07 | CKRS 32 REQ／64 cases vs HY 分母 | FIT/GAP 明示 0 HY 命中、CKRS 無 HY schema/runtime | 兩套分母並存不合算；只借方法欄位如 `source_refs`、`claim_scope`、`information_loss`。 |
| C-08 | 工程 Grant vs Runtime lease | AES 是工程控制；SUNF 是 Runtime 域 | `ENGINEERING_BUILD` 與 `RUNTIME_EFFECT` 分帳、分 grant、分 TTL、分 acceptance。 |
| C-09 | InstallLKG vs RuntimeLKG | PA 有本地 install readback；SUNF 尚無 production RuntimeLKG | 分開命名；不得把 local fixture 當 production rollback。 |
| C-10 | `UNKNOWN` 外部效果 | 逾時不代表未發生；未對帳重試可能重複 | `UNKNOWN → SAFE_HOLD / reconcile only`；`NOT_APPLIED` 只允許一次同 key/payload/scope 重試。 |
| C-11 | 五類資產是否五套 DB | E12 討論明示不建議五套獨立 DB | 一個 Registry、五 logical facets、多個可重建投影。 |
| C-12 | `source/` 65 vs 歷史 64 | 65 實體檔、64 唯一 SHA；一份同內容副本 | 分母保留實體與唯一分開報；不把副本計為獨立來源。 |

### 3.3 來源 disposition

| 類別 | 處置 |
|---|---|
| 六層核心來源 | `AUTHORITY_READ_ONLY`；用於上位裁決與意圖抽取。 |
| CANONICAL PLAN v2.0-upgraded | `SKELETON_ADOPTED`；保留 00–05 結構與紅線，新增 KAF／HY 章節。 |
| SUNF v3 藍圖＋schema v3 | `UPPER_CONTRACT_ADOPTED`；§05 承接；不覆寫 v3 bytes。 |
| E12-CRE×KAF 討論 | `PRIMARY_DOMAIN_INPUT`；全檔讀取範圍已列 coverage，候選細節不自動升格。 |
| HY-LTK_Workspace | `QUARANTINED_READ_ONLY_CANDIDATE`；可用 metadata／唯讀方法／public projection，不得執行、訓練、授權、發布或全庫入 KAF。 |
| HY-LTK public repo `91a1148` | `BOUNDED_PUBLIC_PROJECTION_ONLY`；不是 L5、不是私有語料、不是第二權威。 |
| HQMCF V7、HY 討論、12-EDD 附錄、道德經本體論 | 依序保留為 lineage／方法／候選 Profile／可反駁語義來源；不得超上位。 |
| 資料礦、教程、未授權語料 | `QUARANTINED_RESEARCH_INPUT`；不執行、不整庫、不外洩。 |

---

## 04｜責任邊界、單一架構與權威矩陣

### 4.1 單一架構圖（責任／資料流，不是隱含授權）

```text
Owner / GENIE：意圖、Scope、預算、權利、K0/Oracle、最終升格
        │ 授權與決策
        ▼
┌──────── AES 工程控制與獨立保證（唯一控制面）────────┐
│ GoalCard → PlanRevision → LaneMatrix → Grant/Lease   │
│ AES-CKRS：Brief → JIT O0–O8 → Claim → 反證 → Audit  │
│ RRR / ABAR / FSAR → verify_accept → Receipt           │
└───────────────┬──────────────────────────────┬───────┘
                │ 候選／證據                    │ 工程施工
                ▼                              ▼
┌──── E12-CRE 科研引擎／12-EDD 領域層 ────┐    PA-ASES／FDE／Native Host
│ D0–D7、IR0–IR4、Navigator、AFC 候選     │    diff / tests / raw products
│ Profile：E10-10T / E12-11+1 / HY-LTK/…  │    rollback / no self-approve
└───────────────┬─────────────────────────┘
                │ typed candidate records
                ▼
┌──── E12-KAF 單一 append-only Registry ───────────────────┐
│ 五 logical facets：Knowledge / Algorithm / Function /    │
│ Code / Data；穩定 ID、revision、parent_digest、typed     │
│ edges、stale/revoke；Wiki/FTS/Graph/DuckDB/QMD 可重建     │
└───────────────┬──────────────────────────────────────────┘
                │ HandoffEnvelope：authority_granted=false
                ▼
┌──── SUNF-VNMCE V2.0-HMGF 唯一 Runtime 域 ────────────────┐
│ MHC/Cell/Holon/HMGF、SUNDF/SUNMF、RPDF/QSRF、QFC01–08   │
│ EffectIntent → EffectReceipt → readback/reconcile → LKG  │
│ 獨立 Qualification → Owner ReleaseDecision               │
└──────────────────────────────────────────────────────────┘
```

箭頭只表示責任與資料流。AES 的 engineering grant／lease 不能推導 SUNF 的 runtime lease；KAF 的 `QUALIFIED` 不等於作用權；`HandoffEnvelope` 是申請，不是授權。

### 4.2 權威矩陣

| 責任 | 唯一權威 | 可決定／產出 | 不可做 |
|---|---|---|---|
| 最終目標、範圍、預算、權利、升格 | Owner／GENIE | Owner ACK、release decision、例外核准 | 被 Agent 自評、local test、CI 或 schema PASS 代替 |
| 工程目標、計畫、授權、EDL、工程驗收 | AES | Goal、Plan、Grant、Lease、FSAR、Receipt | 不直接執行作用；不取代產品資格 |
| 研究證據、反證、四軸 audit | AES-CKRS | Brief、OutcomeContract、Claim、report、manifest | 不授予 ACTIVE/QUALIFIED/作用權 |
| 領域規格、候選 IR/AFC、Profile namespace | 12-EDD／E12-CTFE | 候選 typed records、Navigator 決策、IR0–4 | 不直接作用、不簽 qualification、不建第二 compiler |
| 知識與工程資產 registry、lineage、投影 | E12-KAF | append-only records、typed edges、stale、rebuildable views | 不成第二 Runtime／SSOT；不簽 grant；不雙寫 |
| 華嚴參考 Profile | HY-LTK（adapter only） | 唯讀 refs、候選語義、delta、反例 | 不派工、不訓練、不授權、不發布、不成第二 Gate |
| 可選數理 Profile／domain guard | HQMCF-QFC | QF01–08 視圖、數理 guard、反例 | 不建第九 QF／第七 Kernel／第二 IR／新定理 |
| 施工寫入與 canonical file change | PA-ASES／FDE／Native Host（受權） | diff、tests、receipt、rollback | 自簽、越 scope 平行寫入、改 Oracle |
| Runtime state、actual effect/readback、Qualification | SUNF-VNMCE | SUNDF canonical state、EffectReceipt、RuntimeLKG | 由研究 PASS／工程 grant 取代 |

### 4.3 三種不得混算的閉環

1. **研究閉環**：`授權來源 → SourceSpan → CKRS 檢索／深讀 → EvidenceClaim／反證 → D0–D7 候選 → IR／AFC → 負例 → fresh review`。最高只到研究證據與候選；不等於產品合格。
2. **工程閉環**：`Owner Goal → PlanRevision → Lane/Grant/Lease → 施工 → tests/harness → fresh review → engineering receipt → KAF asset candidate`。本輪本地收據只到 `TEST_ENV_ONLY`。
3. **Runtime 閉環**：`typed Handoff → SUNF admission → EffectIntent → provider effect → EffectReceipt → actual readback／reconcile → independent qualification → LKG／Owner release`。本輪未執行、全部 `HOLD／NOT_RUN`。

---

## 05｜SUNF-VNMCE V2.0-HMGF 上位契約章節（直接承接）

> 本章是 `AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` 的上位摘要與工程化約束；原文仍是上位，本章不新增第二套上位規範。

### 5.1 權威與 ontology 邊界

- 唯一 Runtime 正式名為 **SUNF-VNMCE V2.0-HMGF（Holonic Manifold Native Architecture）**，不是 HY-LTK、HQMCF、E12-KAF 或 12-EDD；其 VNMCE 元治理、SUNF 原生運算織構、HMGF 跨尺度生成、MHC 共同契約、QFC 可選正逆向能力五要素見 `source/SUNF-VNMCE V2.0-HMGF_討論.md:15043`。
- Primary ontology 採 GEN2：MHC／Cell／Holon、SUNDF／SUNMF、RPDF／QSRF、VAGF／MGC、Semantic Topology JIT、Effect／Readback、LKG。`Agent／Harness／Loop／ECP／TQAEP` 只准在 Appendix B、adapter、legacy compatibility mapping 或歷史證據出現，不得成為一級 schema、角色或授權中心（v3 §4、§12.4、Appendix B）。
- `ENGINEERING_BUILD` 與 `RUNTIME_EFFECT` 分帳、分 grant、分 TTL、分 evidence、分 acceptance；工程 FSAR PASS 不會自動升格產品 qualification。
- 16 共同契約是共同語義族，不是 16 個新服務；24 不變量是硬 AND，不是可用平均值補償的價值分。

### 5.2 五個上位工程契約摘要

| 上位契約 | 必要內容 | 對 E12-KAF 的硬要求 |
|---|---|---|
| **Handoff** | `HandoffEnvelope` strict typed request；含 `aes_manifest_ref`、subject/scope digest、contract versions、`GEN2_ONTOLOGY_V3`、mapped types、TTL、open CRs、`authority_granted=false` | KAF→SUNF handoff 必須帶 mapped types；缺欄／錯版本／`authority_granted=true`／夾 grant/lease → `REJECT`／`HOLD`。 |
| **Effect / Readback** | `EffectIntent` 先持久化；`EffectAttemptRecord` 分 attempt；`EffectReceipt` 含 mission/effect/attempt、idempotency、provider/readback digest/time、reconcile evidence | KAF 不得收未 reconcile 的 effect 當合格資產；`UNKNOWN→SAFE_HOLD`；`NOT_APPLIED` 最多一次；`APPLIED` 必 actual readback。 |
| **Admission / Assurance** | AES 執行准入硬 AND；RRR／ABAR／FSAR 分離；唯一 `orchestrator.verify_accept`；exact-set receipt；四軸驗收不平均 | KAF 的 candidate／qualified 狀態須有 scope、gate、receipt、period；無 qualification_ref 的 `QUALIFIED` → 拒收。 |
| **Qualification / Release** | `GateReceipt`、`QualificationReceipt`、`ReleaseDecision` 均綁 subject/plan/oracle/scope digest、非自簽、exact cases、Owner ACK、local_only_marker=false | 本地 harness／CKRS audit 僅支援本次結構；不能產生正式 Qualification 或 Release。 |
| **LKG / Revoke / STALE / Rollback** | `LKGManifest` 綁 snapshot、install readback、restore drill、effect ledger checkpoint、保留歷史；撤銷沿 typed edges 遞迴 stale | KAF 的 `REVISED／REVOKED／CONTRADICTED` 要驅動下游 stale；local InstallLKG ≠ SUNF production RuntimeLKG。 |

### 5.3 16 共同契約清單（不是 16 個服務）

`CellProfile`、`CellInstance`、`IntentContract`、`LocalChartSpec`、`ProjectionContract`、`BoundaryContract`、`BoundaryMapSpec`、`CompositionContract`、`TopologyWitness`、`WorkOrder`、`CoordinationLease`、`EffectIntent`、`EffectReceipt`、`RechartProposal`、`EvolutionProposal`、`QualificationReceipt`（`SUNF...:14425-14448`；v3 §9.1）。本藍圖不宣稱這 16 項已全量機讀落地；現行 v3 JSON Schema 是 13 definitions，16→schema 映射仍列 CR-KAF-06。

### 5.4 24 核心不變量（摘要）

1. 身分≠模型；2. 表示≠外部事實；3. 局部狀態≠全域；4. 能力≠權限；5. 資格≠授權；6. 合作不產生隱含權限；7. 子 Cell 不越母體；8. 協調者≠根權威；9. 軟邊界不得提交正式作用；10. 同一正式記錄不得雙寫競爭權威；11. 局部相容≠共同可行；12. 一致性≠事實正確；13. 預測≠實際效果；14. 預測風險≠確認根因；15. 未知外部效果先對帳；16. 任務成功≠能力合格；17. 能力合格≠架構合格；18. RSI 不得自行驗收；19. 不改 Frozen Oracle；20. 遞迴生成／回饋有界；21. Re-charting 不遺失歷史；22. 失效資格須傳播撤銷／降級；23. 正式演化有版本與回退；24. 研究假說不得直接升格為物理事實（`SUNF...:14523-14550`；v3 §9.2）。

### 5.5 Release 與 claim ceiling

任何 `ReleaseDecision` 必須同時滿足：精確布林硬 gates、Owner ACK 綁 subject/scope、無 blocking CR、無 stale/跳案／外來 receipt、獨立 exact-set、LKG rollback 可用、`local_only_marker=false`。本輪所有本地收據維持 `TEST_ENV_ONLY`、`host_authenticity_verified=false`；正式產品與 release 永久 `HOLD／FAIL-CLOSED`，除非 Owner 另案授權並完成新證據鏈。

---

## 06｜E12-CRE × E12-KAF 核心整合藍圖

### 6.1 E12-CRE 科研引擎的責任邊界

E12-CRE 是科研生命週期與跨域研究工作入口，不是第二個常駐 Agent 群、第二套排程器或第二個 Runtime。其八個候選責任（來源、語義抽取、競爭假設、形式化、實驗、蒸餾、工程編譯、回饋更新）以 AES JIT 按需啟動；研究結果的持久化不在 Prompt 中，而在 E12-KAF。

```text
授權來源／研究問題
  → Brief / Rights / SourceSpan
  → 多義與競爭解釋（保留 conflict）
  → D0–D4 形式化候選（領域契約）
  → D5–D7 AFC 候選與獨立申請
  → KAF append-only record（CANDIDATE / SUPPORTED / CONFLICTED）
  → 負例、測試、fresh review
  → 唯讀 HandoffEnvelope 給 SUNF（authority_granted=false）
  → 實際效果／反例回饋，追加新 revision 或 stale 事件
```

E12-CRE **可做**：提出研究任務、抽取 claim、產出候選、隔離反例、維持 lineage、輸出可重現報告。**不可做**：直接把候選寫成 `QUALIFIED`、簽發作用權限、改寫 Frozen Oracle、或繞過 AES／SUNF 自己啟動外部 effect。

### 6.2 E12-KAF 的唯一 Registry 定位

**定位句**：`E12-KAF` 是 E12-CRE 的持久知識與工程資產層，不是另一個 AES，不是另一個 SUNF Runtime，也不是第二個 12-EDD。它直接消費 CKRS 的來源契約與證據產物，不另建通用研究框架。

**五類邏輯資產（single envelope，five facets）**：

| Facet | 權威內容 | 建議實體 | 不可混淆 |
|---|---|---|---|
| **Knowledge** | 術語、正文、主張、來源、sense／conflict | Markdown／JSON／TEI＋digest | 不直接等於可執行程式；候選不是真值 |
| **Algorithm** | 數學模型、算法契約、複雜度、適用域、反例 | Git metadata＋structured record | 同一算法可多語言、多函式實作，不壓成 1:1 |
| **Function** | 函數簽章、輸入輸出、pre/post、invariant、副作用 | 函式契約＋符號／呼叫 index | 不是一般向量庫搜尋即可複用 |
| **Code** | 具體實作、版本、依賴、授權、可執行測試 | Git repo／commit／tree digest | 有原始碼≠已合格；private code 不入公開 Registry |
| **Data** | 原始數據、實驗結果、衍生數據、資料卡 | Parquet／JSON／digest＋rights | 大資料不進 Git 歷史；私有語料不外流 |

同一 Registry 記錄統一身份、版本、來源、依賴、資格、失效與 rights；Wiki、FTS／向量、圖、DuckDB、QMD 等是**可刪除重建**的索引投影，不能反向成為 canonical digest。

### 6.3 KafRecordEnvelope 最小契約

實作契約以 `deliverables/contracts/e12-cre-kaf-integration-contract-v1.schema.json` 的 `KafRecordEnvelope` 為機檢版本；概念欄位如下：

| 欄位群 | 欄位 | 硬規則 |
|---|---|---|
| 身份 | `record_id`、`asset_type`、`profile` | `record_id` 穩定；`asset_type` 只允許 `knowledge｜algorithm｜function｜code｜data`；profile namespace 隔離 |
| 版本 | `revision`、`parent_digest`、`content_digest` | 首版 `revision=1` 且 `parent_digest=null`；後版 parent 指向前版；revision 單調；同 ID+revision 不同 digest → `QUARANTINE` |
| 狀態 | `state` | 只允許 `RAW｜CANDIDATE｜SUPPORTED｜QUALIFIED｜CONFLICTED｜STALE｜REJECTED｜SUPERSEDED` |
| 證據 | `source_refs`、`typed_edges`、`qualification_ref`、`stale_reason`、`rejection_ref`、`superseded_by` | `QUALIFIED` 必具 qualification_ref；`STALE` 必具 stale_reason；`REJECTED` 必具 rejection_ref；`SUPERSEDED` 必具 superseded_by |
| 權限 | `authority_granted` | 固定 `false`；KAF 永不簽作用權、grant、lease、qualification |
| 時間 | 建議擴充 `valid_from`、`valid_to`、`observation_time`、`recorded_at` | `as_of` 由追加事件投影；不得改寫舊 revision；列入 CR-KAF-04 |

**拒收碼（機檢）**：`KAF_ASSET_TYPE_INVALID`、`KAF_STATE_INVALID`、`KAF_AUTHORITY_GRANTED_FORBIDDEN`、`KAF_QUALIFIED_NEEDS_QUALIFICATION_REF`、`KAF_STALE_NEEDS_REASON`、`KAF_REJECTED_NEEDS_REF`、`KAF_SUPERSEDED_NEEDS_SUCCESSOR`、`KAF_REV1_PARENT_MUST_BE_NULL`、`KAF_REV_N_PARENT_REQUIRED`。

### 6.4 狀態語義與成熟度映射

| 狀態 | 含義 | 可進入何種下游 | 禁止升格 |
|---|---|---|---|
| `RAW` | 原始來源／未加工 | 研究讀取、span 抽取 | 不能當研究結論 |
| `CANDIDATE` | AI 提取／轉譯候選 | 內部導航、負例、review | 不等於 SUPPORTED／QUALIFIED |
| `SUPPORTED` | 有至少一組可定位證據支持 | 研究方案、受限試用 | 不是系統 PASS，不是 Runtime 權限 |
| `QUALIFIED` | 經指定 scope、gate、receipt、期限的獨立資格 | 特定 scope 內導航、可申請作用 | 仍需 independent grant／lease 才能作用 |
| `CONFLICTED` | 存在未解反證 | 隔離、進一步研究 | 不得被平均分或多數投票消音 |
| `STALE` | 上游來源／依賴／版本變更 | 重讀、重建、重跑 gate | 不得用舊 receipt |
| `REJECTED` | 已反證或違反契約 | 留作 negative evidence | 不得重新包裝為 ACTIVE |
| `SUPERSEDED` | 已有正式後繼 revision | 指向 successor，保留歷史 | 不覆寫原 bytes |

### 6.5 append-only、typed lineage、stale 與撤回

1. **append-only**：每一次修訂、資格、撤回、stale、衝突都是新事件／新 revision；舊版保留，禁止原地改寫 digest 與狀態歷史。
2. **typed edges**：`DERIVED_FROM`、`IMPLEMENTS`、`CALLS`、`DEPENDS_ON`、`VALIDATED_BY`、`CONTRADICTS`、`SUPERSEDES`、`REVOKED_BY` 等需帶 `from_id/revision/digest`、`to_id/revision/digest`、scope、requiredness。正式 edge 名稱須對齊 E12-EDD 與 AES 契約，避免第二套 schema。
3. **stale 遞迴傳播**：上游 `REVISED／REVOKED／CONTRADICTED` → 追加 `INVALIDATION_EVENT` → 沿反向 typed edges 找受影響下游 → scope 相交且 required 的節點標 `STALE`；`CONTRADICTS` 進 `CONFLICTED`；舊 gate receipt 若 subject／plan／oracle digest 不符即失效。
4. **索引重建**：Wiki、FTS、向量、圖、DuckDB、QMD 可由 canonical records 重建；重建不得回寫 canonical digest；索引輸入 digest 變更即 stale。
5. **無界循環防護**：同版本證據依賴圖不得有循環；跨版本 feedback 用另立 edge（如 `FEEDBACK_TO_REVISE`）表達，不與同版依賴圖混成 cycle。

### 6.6 E12-CTFE D0–D7 與 IR0–IR4

| 階段 | 名稱 | 輸出焦點 | 機檢候選 |
|---|---|---|---|
| D0 | 來源固定 | edition、rights、locator、digest | SourceSpan |
| D1 | 詞義辨識 | 多義 sense、語境、競爭解釋 | EvidenceClaim／candidate record |
| D2 | 關係與模式 | REL／PAT／ARC 候選 | KafRecordEnvelope（knowledge） |
| D3 | 工程規格 | type、pre/post、invariant、effects | CompileStageRecord |
| D4 | 數理模型 | domain、formal model、定理／反例 | CompileStageRecord（IR3→IR4 申請） |
| D5 | AFC 生成 | Algorithm／Function／Code 候選 | AfcCandidate |
| D6 | 雙向追溯 | 實作↔規格↔來源 | typed edges／lineage |
| D7 | 獨立准入 | qualification／獨立 receipt | gate evidence；不得寫 Runtime 權限 |

`IR0–IR4` 是唯一 typed IR 層序，不建 IR5／第二 IR。本藍圖以 `CompileStageRecord.ir_level` 為整數 0–4 且拒絕 boolean；IR4 必須同時有 `bridge_ref`、`math_guard_ref`、`independent_review_ref`，任一缺即 `INSUFFICIENT_BRIDGE`。IR0–IR2 的正式名稱與欄位在 Owner 凍結前標 `HOLD`，不假裝已核准。

### 6.7 Engineering Navigator（六決策、非強制漏斗）

| 決策 | 適用條件 | 機檢規則 |
|---|---|---|
| `REUSE` | 已有合格且同 scope 能力 | `selected_assets` 必須非空；無資產即拒 |
| `ADAPT` | 已有能力可經由 typed adapter 對接 | `selected_assets` 非空；adapter 版本與 scope 要記 |
| `COMPOSE` | 多個能力有共同可行邊界 | `selected_assets` 非空；需有組合不變量 |
| `EXTEND` | 現有能力存在明確可界定缺口 | 保留 gap 與 negative evidence |
| `RESEARCH` | 來源／證據／功能不足 | `selected_assets` 必須為空，禁假裝已有合格資產 |
| `REJECT` | 不合法、無 mapping、越權或權利不明 | `reject_reason` 必須非空 |

Navigator 的輸出是**決策記錄**，不是作用權限、不是程式碼自動生成；任何 `REUSE`／`ADAPT` 之後仍須工程 grant 與（若涉 runtime effect）獨立 SUNF admission。

### 6.8 AFC 三元組與身份

- **Algorithm**：終止條件、資源約束、正確性條件、複雜度、domain。
- **Function**：入參／出參、前置／後置條件、不變量、副作用、失敗語義。
- **Code**：具體軟體實作、版本、依賴、授權、可執行測試。
- **AFC 不可壓扁**：同一 Algorithm 可由不同 Function contract／多語言 Code 實作；同一 Function contract 可有多個 Algorithm 候選；三者多對多 typed edges 表達。
- **候選身份**：`asset_key = (profile, stable_id, kind, revision, record_digest)`；`qualification` 不屬於身份，而是帶 scope、receipt、期限的獨立投影。

### 6.9 本藍圖 strict schema 的 13 definitions

`SourceSpan`、`EvidenceAxes`、`EvidenceClaim`、`KafRecordEnvelope`、`AfcCandidate`、`EngineeringNavigatorDecision`、`CompileStageRecord`、`HandoffEnvelope`、`EffectReceipt`、`WorkPackage`、`Requirement`、`EvaluationArm`、`MaturityClaim`。每個 example 都必須通過 schema 與 semantic gate；**schema PASS 只證明結構與本地案例，不證明語義真值或 Owner 核准**。

---

## 07｜HY-LTK_Workspace 整合與吸收專章（依追加提醒）

> 本章吸收 `research/lanes/lower_lineage/HY_WORKSPACE_ADDENDUM.md` 及其 25 筆 HY workspace claims。該工作區是**唯讀來源**；本輪未執行、未 import 工作區任何程式、未讀 `.pem` 或憑證。

### 7.1 可確認事實／成熟度

| 項目 | 可確認值 | 法位 |
|---|---|---|
| 工作路面徑 | `E12-CRE_Workspace/HY-LTK_Workspace/` | 本地候選工作區，不是正式 release |
| 版本 | v1.1.2-r3 / v114（2026-12-14） | `CLOSEOUT.md:1-12`；`docs/final-v1.1.2-r3/CLOSEOUT_v1.1.2-r3.md:11-12` |
| 本地結案字樣 | `LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED` | 本地候選工程結案，不是 formal qualification |
| 主 manifest | `private/delivery/delivery_manifest_main.json`（92 artifacts） | `current_handoff_main.json` 指向的主指標 |
| 主 handoff | `private/delivery/current_handoff_main.json` | v114/candidate |
| snapshot digest | `97aae3a3eee0475cb63a03772655dfd9d03af8612807b09f5f9053b9dfc681e4` | 產品候選 snapshot |
| public commit | `91a1148f093ce5afe959b9af3c01a02cff489910` | public bounded projection；`PUBLIC_CANDIDATE_SYNCED (not L5)` |
| 工作區規模 | 5,796 檔／770,325,182 bytes | metadata 盤點；`private` 5,468 檔／764,215,824 bytes |
| 供應鏈風險 | `.py` 2,456、`.pyc` 2,343、`.json` 259、`.md` 248、`.txt` 68、`.zip` 26、`.exe` 21、`.dll` 10、`.pem` 有但未開 | 不可整庫入 KAF／公開 |
| 未完成項目 | `CKRS-RUNTIME-001`、`SWOF-SCOPE-001`、`L3–L5`、formal HC / CT03–05 | `CLOSEOUT.md:11-12`；`current_handoff_main.json:29-33` |
| CKRS FIT/GAP | CKRS 不是 runtime、無 HY 專屬 schema；32 REQ／64 cases 不是 HY 分母 | `CKRS_AMBP_FIT_GAP_v1.1.2.md`；`SWNF_REUSE_ENTRY_CURRENT.md` |

### 7.2 明確不吸收（隔離／禁止）

1. **整庫搬運禁止**：不得把 `E12-CRE_Workspace/HY-LTK_Workspace/` 複製成 E12-KAF Registry，也不得把 working tree 當單一 canonical record。
2. **私有內容禁止**：`private` 內的私有 ledger 原文、CBETA 原典、上游定位、holdout、私有 corpus、憑證與 `.pem` 絕不可公開或整批入 KAF；只可保留 id、digest、聚合數字、受核准 metadata。
3. **程式執行禁止**：`.py/.pyc/.exe/.dll/.ps1/.bat/.zip` 不執行、不 import、不解壓；本輪 `hy_ltk_cli_current.py` 僅以其介面契約文件作規劃，未被執行。
4. **權威禁止**：HY-LTK / CKRS / public CI / readback / local closeout 不得成為第二 Runtime、第二 Gate、第二 Registry、SSOT、派工者、訓練授權者、發布權威。
5. **升格禁止**：不得把 `LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED`、`PUBLIC_CANDIDATE_SYNCED`、CI success 或 readback 14/14 寫成正式 qualification／L3–L5／production release。
6. **歷史入口禁止**：不得使用舊 v112 CLI、`delivery_manifest.json`、`current_handoff.json` 作現行入口；只認 main manifest、main handoff、v114 receipt。

### 7.3 吸收帳本：五類 E12-KAF 邏輯資產

| E12-KAF Facet | 可吸收內容 | 映射方式／狀態 | 退出條件 | 禁止／隔離 |
|---|---|---|---|---|
| **Knowledge** | public README 範圍聲明、v114 closeout／acceptance 摘要、`CKRS_AMBP_FIT_GAP` 方法與邊界、`SWNF_REUSE_ENTRY_CURRENT` 引用契約 | `KafRecordEnvelope(asset_type=knowledge, profile=HY-LTK, state=CANDIDATE)`；保留 `source_refs`、`claim_scope`、`information_loss`；映射為 E12-EDD `SourceRef／Claim／MethodNote／BoundaryNote` | 每條有版本、rights、限制與反例；缺 rights 或私有定位即降為隔離 | 私有 ledger 原文、CBETA 經文、候選語義升格、29 inventory-only 當語義覆蓋 |
| **Algorithm** | 唯讀查詢／版本／stale 分離、impact/revoke/delta 演練程序、CKRS FIT/GAP 欄位方法 | `asset_type=algorithm`、`state=CANDIDATE`；需 domain、假設、複雜度、終止、反例；與 CTFE-HY reference profile 相接但不重定義 | 有 fixed problem、assumptions、negative cases、資源界，且經 E12 端獨立 review | 不把 local closure 數字、CI success、讀取速度當增益；不從 `.py` 直接匯入未審算法 |
| **Function** | `verify/query/show/impact` 唯讀介面語意、candidate/history/revoked/stale 輸出欄位、6 context packs 描述 | `asset_type=function`、`state=SUPPORT_ONLY`；函數契約需 input/output、pre/post、invariant、effects、scope、failure semantics；標「唯讀、不派工、不授權、不訓練、不發布」 | 有 frozen contract、sandbox 測試、負向案例、read-only 認證；未測試前 SUPPORT_ONLY | 不把 `hy_ltk_cli_current.py` 當合格函數；不執行、不 import、不安裝為 E12 工具；不混 product query 與 semantic ledger |
| **Code** | `public/HY-LTK` 之公開 validator／tests／docs 子集；v114 commit pin、tree digest、CI/readback 收據 | `asset_type=code`、`state=QUARANTINED_CANDIDATE`；以 Git commit、license、SBOM、scan、symbol index 記錄 | E12 端 license／security／supply-chain／sandbox／獨立 review 全通過，才可由候選進受限試用 | `private/scripts`、`.exe/.dll/.ps1/.bat`、venv、`.pem`、憑證不入 KAF |
| **Data** | 92-artifact main manifest 的 metadata、snapshot digest、聚合 counts（127 entries／98 with atoms／29 inventory-only／17,155 segments）、public tree digest、readback 結果 | `asset_type=data`、`state=SUPPORT_ONLY`；以 DatasetCard 記錄 rights、classification、time、digest、coverage、限制、retention | 有 rights/classification/export 限制；私有原文或敏感資料另案核准 | 私有 corpus、holdout、CBETA raw、private ledger 全文、憑證一律 `PRIVATE_ISOLATED`；聚合覆蓋率不是語義真值 |

### 7.4 HY-LTK 接入介面（規劃，不是已執行）

唯一建議的未來 adapter 邊界是**唯讀**：

```text
E12-KAF read-only adapter
  → pin: HY-LTK_Workspace v1.1.2-r3 / v114
  → manifest: private/delivery/delivery_manifest_main.json
  → snapshot digest: 97aae3a3…
  → public projection: 91a1148f093c…
  → allowed ops (future): lookup / show / context-pack(dry-run) / impact
  → outputs: typed candidate records + source_refs + claim_scope + information_loss
  → forbidden: write ledger, training, model run, grant, lease, publish, self-qualify
```

此 adapter 目前 **NOT IMPLEMENTED／HOLD**；本次只交付契約、吸收表、WP 與負例。任何真正執行須另開 Owner Scope、獨立環境、版本 pin、SBOM/license/secret scan、sandbox、read-only 測試與 fresh review；不得在本次研究內直接呼叫工作區程式。

### 7.5 HY Workspace 吸收工作包（併入主 DAG）

| WP | 工作 | 退出條件 | 回退 |
|---|---|---|---|
| KAF-W09 | 隔離與清冊 | 5,796 檔／770,325,182 bytes 可重算；extension 風險表；`private` 邊界；`.pem` 未讀 | 撤銷全部 HY 候選匯入，原工作區不變 |
| KAF-W10 | 唯讀 adapter 契約 | 只允許 read-only ops；版本 pin 與 snapshot digest 固定；no-effect 負例通過 | 停用 adapter，資料層不受影響 |
| KAF-W11 | 五類資產映射與候選登錄 | 五 facet 全表有狀態與 gate；private 0 入庫；候選不自動升格 | 保留 lineage，撤銷候選 records |
| KAF-W18 | 唯讀 Handoff dry-run | `authority_granted=false`、無實際 effect；缺 mapped type 即 HOLD | 停止 dry-run，零外部作用 |
| KAF-W19 | Owner／CR 與 LKG 計畫 | CR-KAF-07/08/09 明列未決條件；Owner 未核准前 permanent HOLD | 保留本地 closeout，不發布 |

### 7.6 HY Workspace 關鍵負例

- 把 `LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED` 映射成 `QUALIFIED` → **REJECT**。
- 把 public readback 14/14 或 CI success 映射成 L5 → **REJECT**。
- 把 HY private ledger 原文、CBETA 原文、holdout 公開或整庫入 KAF → **QUARANTINE**。
- 直接執行 `hy_ltk_cli_current.py` 或 import 工作區 Python → **DENY**。
- 取用 v112 CLI 或 `current_handoff.json` 作 current → **STALE_VIOLATION**。
- 以 CKRS 32 REQ／64 cases 當 HY 分母，或以 HY 127 entries 當 E12-11+1 名冊 → **NAMESPACE_MIX_REJECT**。
- 把 HY adapter 當第二 Runtime／Gate／Registry → **FAIL_CLOSED**。

---

## 08｜施工 DAG、JIT orchestration × HARNESS × LOOP

### 8.1 唯一的 20 個工作包（KAF-W00–W19）

| WP | 階段 | 相依 | 主要交付／退出條件 | 回退 |
|---|---|---|---|---|
| KAF-W00 | M0 | — | AES 1.0.0／CKRS 0.7.0 收據；65 來源 inventory；Owner 待決清冊 | 保留控制收據，不改來源 |
| KAF-W01 | M0 | W00 | edition／license／rights_ref 清冊；E10/E12/PRIOR/HY/HQMCF namespace 隔離 | 回退 source manifest 版本 |
| KAF-W02 | M1 | W01 | 單一 Registry envelope、append-only、revision／parent_digest 規則 | schema 回退舊版，保留 bytes |
| KAF-W03 | M1 | W01 | SourceSpan、EvidenceClaim、四軸證據與 quote 驗證 | 證據帳本由原始來源重建 |
| KAF-W04 | M1 | W02、W03 | D0–D7／IR0–IR4 候選契約；IR4 三 gate 硬拒 | 保留前一版 CompileStageRecord |
| KAF-W05 | M2 | W04 | Navigator 六決策引擎與正反例 | 回到唯讀決策日誌 |
| KAF-W06 | M2 | W02 | 五類 facets、AFC 三元組、identity 映射 | 回退 facet 映射，不留改寫 record |
| KAF-W07 | M2 | W02、W06 | typed lineage、stale 遞迴、撤回與重建投影 | 保留 event log，停用受影響投影 |
| KAF-W08 | M3 | W07 | FTS5／QMD／symbol index 可重建投影（不以投影為權威） | 刪除投影重建，不改 canonical |
| KAF-W09 | M3 | W01 | HY Workspace 清冊、extension 風險、private 邊界、排除 `.pem`｜executable | 撤銷 HY 候選匯入，工作區原狀保留 |
| KAF-W10 | M3 | W09 | HY 唯讀 adapter 契約、版本 pin、no-training／no-grant／no-publish | 停用 adapter，資料層不動 |
| KAF-W11 | M4 | W06、W10 | HY 五 facet 映射進 KAF 候選，private 0 入庫 | 撤銷 HY records，保留 lineage 事件 |
| KAF-W12 | M4 | W04 | HQMCF 可選 Profile、IR4 bridge guard、禁止第九 QF／第七 Kernel | 關閉 HQMCF adapter |
| KAF-W13 | M4 | W03、W05、W07 | 單一垂直切片：span→claim→D0–D7→KAF→負例→fresh review→readonly handoff | 保留 raw，回前一 checkpoint |
| KAF-W14 | M4 | W08 | 查詢／審核 workbench 唯讀介面 | 停用 UI，資料不受影響 |
| KAF-W15 | M5 | W05、W06、W07 | schema＋86 tests＋verifier＋manifest 真跑 | 保留 FAIL raw，退回受影響交付 |
| KAF-W16 | M5 | W09 | secret scan 0、不執行工作區程式、不讀 `.pem`、供應鏈與出版邊界 | 停止出版並輪替洩漏憑證 |
| KAF-W17 | M5 | W01、W13 | A0–A4 預註冊、等預算、holdout、成本／品質／rollback 指標 | 保留 NOT_RUN，不填改善率 |
| KAF-W18 | M6 | W11、W16 | 唯讀 Handoff dry-run、Effect mock gate；無真實 Runtime 作用 | 停 dry-run，零外部作用 |
| KAF-W19 | M6 | W15、W17、W18 | CR-KAF-01..12 登錄、Owner 決策、InstallLKG vs RuntimeLKG 分帳 | 保留本地 closeout，不發布 |

詳細 JSON 見 `deliverables/work-packages.json`；bundle DAG 以同一清單產出 `bundle/dag.tsv`。所有工作包皆 `PLANNED`，不宣稱已施工產品。

### 8.2 JIT orchestration（最小充分、非預先全跑）

- **CKRS Brief** 由 adaptive 模式產生 OutcomeContract，要求 11 維（本藍圖另覆蓋 upgrade_intent／technical_selection）；`research/jit-state.json` 追蹤 O0–O8。
- **O0** 清冊與義務 → **O1** 並行檢索（4 個 summary-only 查詢＋1 個 drilldown）→ **O2** 覆蓋大綱 → **O3** 深讀／五 lane → **O4** 缺口判查 → 真實 gap 觸發 **O1b／O3b** 定向重讀（HY-LTK_Workspace 追加提醒、CKRS schema 與 gate 缺口、timestamp／resource 清理）→ **O5** claims 證據軸 → **O6** triggered challenge（redteam／fresh review）→ **O7** canonical report 完成 → **O8** strict audit／manifest／self-check。
- JIT 僅取「目前缺口所需的最小充分節點」；不預先材料化所有 lazy artifact，不把人海流程當品質證明。

### 8.3 HARNESS（可重算、能拒錯）

- **strict schema subset validator**（零第三方）：檢查 `$ref`、type（boolean 不冒充 integer）、const、enum、required、additionalProperties=false、items、minItems、pattern、min/max。
- **semantic gates**：KAF 狀態條件、Navigator 條件、IR4 bridge、Handoff no authority、Effect UNKNOWN/APPLIED/retry、四軸 claim、DAG 循環、Hierarchy 反轉、Maturity overclaim。
- **negative suite**：86 tests（76 negative＋10 positive group）真跑；覆蓋 schema version／extra field／missing required、所有核心拒收碼與 type confusion。
- **bundle**：六成員 strict projection（`bundle.json`＋四 PACK＋`dag.tsv`），重算 member hash、content digest、bundle digest、blueprint hash。
- **secret scan**：公開前 pattern scan 0 findings；pattern scan 不能證明絕對無秘密，僅要求及紀錄。
- **claim ceiling**：所有綠燈只代表本次結構／檔證／案例通過，不等於 Owner ACK、正式 qualification、J5、host attestation 或 production release。

### 8.4 LOOP（有界、可回退、保留反例）

1. **一次一缺口**：O4 或 fresh review 指出 blocker → 建立 targeted task，不改歷史證據。
2. **同根因最多兩種策略、三回合**：超過即 `BLOCKED／SAFE_HOLD`，保留 raw，不在公開報告寫 PASS。
3. **改動後重跑**：schema／example／claims／report 任一變更 → 重跑 strict audit、harness、bundle/manifest 與必要 review。
4. **結果分級**：`DONE` 需收據；`HOLD/NOT_RUN/BLOCKED` 原樣保留；不得把未跑寫成 PASS。
5. **回退原則**：保留 raw 與舊 revision；KAF append-only；工程回退回上一 checkpoint；不重寫歷史 tags、ZIP 或 v3 bytes。

### 8.5 動態 DAG 與 O4 真實 gap closure

本輪執行中實際出現並關閉的 gap：  
(a) 追加提醒要求納入 `E12-CRE_Workspace/HY-LTK_Workspace`，故以 O1b 補讀並產生 `HY_WORKSPACE_ADDENDUM.md`＋25 claims、加入 §07 與 W09–W11／W18；  
(b) CKRS 初次查詢長字串得到 0 findings，依 lexical 介面改為精確短詞查詢取得 63／47／37／129 hits；  
(c) 文件工具鏈版本為 AES 1.0.0／AMBP r14、CKRS 0.7.0（tree `25df2984…`），與歷史討論中的 0.9.0／0.6.0 不同，所有本輪收據以當前工具為準；  
(d) 86 tests 初次發現 1 個 test expectation 用錯字串，修正測試期望後真跑 86/86 PASS，保留修正紀錄於 evidence。

---

## 09｜需求、目標、驗收條件與可施工 gate

### 9.1 34 條需求（機讀全文見 `deliverables/requirements.json`）

| 群組 | 需求 IDs | 核心要求 |
|---|---|---|
| 上位與骨架 | REQ-KAF-001–003 | 六層順序、CANONICAL 骨架、唯一控制／證據／Registry／Runtime |
| 意圖與科研引擎 | REQ-KAF-004–005 | E12-CRE 持續研究；E12-KAF 單一 Registry 五 facets |
| Registry 血緣 | REQ-KAF-006–009、018 | append-only、typed edges、八狀態、時間欄、envelope |
| 來源與權利 | REQ-KAF-010–011 | local-first、edition／rights／span、No-Source-No-Norm |
| 編譯與導航 | REQ-KAF-012–017 | D0–D7、IR0–4、IR4 gate、Navigator、AFC、namespace |
| 跨域安全 | REQ-KAF-019–023 | Handoff strict、Effect 安全、四軸保證、LKG、來源不執行／secret hygiene |
| 技術選型與切法 | REQ-KAF-024–026 | 成熟輪子、GraphRAG 不預設、最小垂直切片 |
| HY Workspace | REQ-KAF-027–030 | 只讀候選、private 隔離、adapter 限制、五 facet 映射 |
| 誠實與交付 | REQ-KAF-031–034 | A0–A4 NOT_RUN、CR HOLD、legacy alias 限制、可重跑交付 |

### 9.2 目標與 Traceability

`deliverables/intent-traceability.json` 將 34 REQ 對應到 G-KAF-01..08、KAF-W00..W19 與 AC-KAF-001..034。驗收以可觀察結果為準，不以文件字數或主觀完整度為準：

- **AC 原則**：每個 AC 必須有 machine-readable receipt（JSON 欄位、測試命中、schema 驗證、manifest digest、claim quote 對行號）；缺 receipt 即 `NOT_RUN`／`HOLD`。
- **G0（Owner gate）**：K0/Oracle/名冊/權利/版本未凍結時，下游只能作候選與本地結構測試。
- **G1（KAF contract）**：strict schema＋append-only／collision／stale／readback 負例通過。
- **G2（HY gate）**：未完成隔離清冊、rights、private boundary、adapter pin 與獨立 review 前，HY 不得進 qualified。
- **G3（SUNF gate）**：無 fresh AES grant、mapped types、readback receipt 與 Owner scope，不得進行 RUNTIME_EFFECT。

### 9.3 機檢拒收碼表

| 類別 | 代表拒收碼 | 觸發例 |
|---|---|---|
| KAF 狀態 | `KAF_*` | 非法 asset_type、QUALIFIED 缺 ref、STALE 缺 reason、REV 非法 |
| Navigator | `NAV_*` | REUSE 無 selected asset、REJECT 無理由、RESEARCH 選合格資產 |
| CTFE | `CTFE_*` | D8、ir_level bool/5、IR4 缺 bridge/guard/review |
| Claim | `CLAIM_*` | 四軸非法、semantic VERIFIED 無 quote、SUPPORTED 無 provenance |
| Handoff | `HANDOFF_*` | ontology 非 GEN2、authority_granted=true、TTL 0、夾帶 grant |
| Effect | `EFFECT_*` | UNKNOWN 未 SAFE_HOLD、缺 reconcile、APPLIED 無 readback、retry>1 |
| DAG | `DAG_*` | duplicate id、unknown dep、cycle、缺 exit/rollback |
| Maturity | `MATURITY_OVERCLAIM` | 把 local candidate 寫成 formal qualification／production release |
| Hierarchy | `HIERARCHY_ORDER_INVALID` | 反轉六層文件順序 |

---

## 10｜A0–A4 等預算評測規劃（全部 NOT_RUN）

本藍圖**不做任何效能宣稱**。`deliverables/evaluation-arms.json` 已登錄 A0／A1／A2／A3／A4 五臂，全部 `status=NOT_RUN`、`claim_ceiling=NO_PERFORMANCE_CLAIM`；Owner 事前門檻為 `MISSING`。

### 10.1 評測共同控制

- 同任務集、同模型／工具版本、同硬體、同 Oracle、同版本 pin、同預算（token／wall time／成本）與同 holdout；盲評與反例集預先封存。
- 每臂只量測：合格交付率、首通率、每合格交付成本、wall time、人工介入、重工、證據定位正確率、語義衝突保留、反例數、STALE 傳播、安全違規、UNKNOWN 未對帳、gate skip、rollback 成功率、維護負擔。
- 任何未符合 protocol 的跑次不得算入；任何未跑臂維持 `NOT_RUN`；不得用示意模型、論文外部數據、單次 demo 或飛輪敘事填百分比。

### 10.2 建議評測臂（未來另案核准）

| 臂 | 內容 | 目前 |
|---|---|---|
| A0 | 人工／既有流程 baseline（只定義，未跑） | NOT_RUN |
| A1 | 單一 Registry＋五 facets＋typed lineage，不含 HY adapter | NOT_RUN |
| A2 | A1＋HY-LTK 唯讀參考 Profile adapter（隔離） | NOT_RUN |
| A3 | A2＋Navigation reuse／stale 自動化（不含 runtime effect） | NOT_RUN |
| A4 | 全鏈含唯讀 SUNF Handoff dry-run（仍不執行真實作用） | NOT_RUN |

### 10.3 退出與回退

任一臂出現安全違規、權利不明、UNKNOWN 未對帳、self-review、stale 未傳播或未達 Owner 事前門檻，即停止該臂並回退 LKG／前一 checkpoint；不得用平均分抵消硬失敗。

---

## 11｜反證、紅隊 blocker、風險與未解 CR／HOLD

### 11.1 19 個 BLOCKER（規格／機檢失敗命題）

| ID | 失敗命題 | 機檢 gate／預期 |
|---|---|---|
| B01 | 把 AES 工程 grant／Handoff 申請／KAF `QUALIFIED` 當 Runtime lease／effect 權限，或建第二 ECP/TQAEP | `G-AUTH-01`：scope_class 分開；`authority_granted=true` → `REJECT`；重複權威 → `FAIL_CLOSED` |
| B02 | 把 `HOLD／FAIL-CLOSED／TEST_ENV_ONLY／PASS_LOCAL_ONLY` 升格為 `PASS／ACTIVE／RELEASED／PRODUCTION／J5／Owner ACK` | `G-STATUS-01`：封閉 enum；精確布林 gates；違反 → `FAIL_CLOSED` |
| B03 | E12-KAF 與 SUNF SUNDF 雙寫 canonical state；未 reconcile effect 入合格資產 | `G-KAF-01`：SUNDF single writer；KAF 只存 ref/digest；嘗試雙寫 → `QUARANTINE／REJECT` |
| B04 | `SUPPORTED／QUALIFIED` 自動推導成 execution grant | `G-ASSET-01`：qualification／grant／admission 分欄；缺 lease → `DENY` |
| B05 | 混算 `E10-10T／E12-11+1／PRIOR-11+1`；legacy 佔位當已證成員 | `G-NS-01`：namespace 封閉；缺 Owner 凍結／rights → `HOLD`；混算 → `REJECT` |
| B06 | MCF 當 QF09／第七 Kernel／第二 IR／Runtime；HY-LTK 當完整引擎；同名 CTFE 混用 | `G-PROFILE-01`：profile_level vs ir_level 分欄；未知 profile → `REJECT` |
| B07 | Handoff 缺 `aes_manifest_ref`／digest／scope／TTL／open CR；夾帶 grant／lease／authority true | `G-HANDOFF-01`：strict decode；缺欄／額外欄／錯版本 → `REJECT`；缺 mapper → `HOLD` |
| B08 | UNKNOWN 盲重試；NOT_APPLIED 超過一次；APPLIED 無 actual readback；同 key 異 payload／scope | `G-EFFECT-01`：UNKNOWN 只 reconcile；缺 readback → `SAFE_HOLD`；key 衝突 → `QUARANTINE` |
| B09 | 來源修訂／撤回未沿 typed edges 標 STALE；舊 receipt 跨版本沿用；索引重建改 canonical digest | `G-STALE-01`：可達性 stale 檢查；舊 digest → `STALE_VIOLATION` |
| B10 | 覆寫舊 revision、revision 不單調、parent_digest 缺／錯、同 ID+revision 異 digest | `G-REG-01`：append-only；同鍵異 digest → `QUARANTINE`；刪改 → `REJECT` |
| B11 | 硬 gate 被平均分、truthy、整數 1、缺案、未知 gate 繞過 | `G-AND-01`：必要 gates 全精確 `true`；owner_ack=true；local_only_marker=false；任一 false → `FAIL_CLOSED` |
| B12 | 作者自簽、reviewer_context 相同、過期／外來／跳案 receipt、抽樣驗收 | `G-REVIEW-01`：self-issued／self-review／foreign／skip → `REJECT／FAIL_CLOSED` |
| B13 | RSI 自定範圍／成功標準／自批；改 Frozen Oracle／Kernel；無外部效果回饋仍循環 | `G-RSI-01`：改 Oracle → `REJECT`；超預算／回合 → `TERMINATE`；無 effect → `HOLD` |
| B14 | A0–A4 全 NOT_RUN 仍宣稱改善率／成功率／飛輪收益 | `G-EVAL-01`：無 preregistered protocol／receipt → `REJECT_REPORT` |
| B15 | 四軸證據合併平均；同源鏡像計獨立；覆蓋率當真值；錯誤內容回流再引用 | `G-EVID-01`：四軸分欄；同源去重；NOT_PERFORMED 不寫 VERIFIED |
| B16 | local InstallLKG／fixture 冒充 production RuntimeLKG；rollback 未 checkpoint／reconcile | `G-LKG-01`：缺 snapshot／readback／Owner scope → `HOLD`；冒充 → `FAIL_CLOSED` |
| B17 | 16 契約／24 不變量映射未凍結、readback 僅部分實作、簽章／trust anchor 缺失卻稱完整整合 | `G-CONTRACT-01`：缺映射 → `HOLD`；digest 自稱簽章 → `FAIL_CLOSED` |
| B18 | 未授權批次入資料礦／HY workspace；執行 exe/dll/py/pyc/zip；開 `.pem`；外洩私有路徑 | `G-DATA-01`：缺 rights／未隔離 → `QUARANTINE／DENY`；secret scan >0 禁推送 |
| B19 | 把 Agent／Harness／Loop／ECP／TQAEP 重寫成 primary；把 AAT 定義存在寫成 AAT-01..10 已通過 | `G-ONTO-01`：legacy primary → `LEGACY_PRIMARY_ONTOLOGY_REJECTED`；AAT 行為未跑 → `NOT_RUN` |

### 11.2 六項 HOLD（證據／授權未到位）

| ID | HOLD | 解鎖條件 |
|---|---|---|
| H01 | Owner／K0／Frozen Oracle／repo baseline／版本／rights 未凍結 | Owner 簽核並綁 subject/scope digest |
| H02 | KAF↔SUNDF 欄位 handoff、狀態 mapping、16 契約／24 不變量映射、migration 未凍結 | 正式 schema／負例／migration 演練 |
| H03 | SUNF 產品 Runtime、actual provider effect/readback、Native Host enforcement、production LKG 未建 | 另開 RUNTIME_EFFECT scope 與完整 receipt 鏈 |
| H04 | A0–A4／B0–B4 任務集、holdout、預算、Owner 門檻未定義且未跑 | 先預註冊 protocol 與 thresholds，再實跑 |
| H05 | HY-LTK stale patterns／私有 corpus／trusted issuer；HQMCF G0–G11／IR4 bridge 未關 | 各 Owner／Profile 另案解鎖，不自動升格 |
| H06 | 原典 editions、rights、private corpus 逐檔審計、工具 TRC 資格未完成 | 權利清冊、版本 pin、License/CVE/相容性檢查 |

### 11.3 12 條未解 CR（完整見 `deliverables/unresolved-crs.json`）

`CR-KAF-01` Owner/K0/Oracle/baseline｜`CR-KAF-02` 來源 rights/editions｜`CR-KAF-03` E10/E12/PRIOR 名冊｜`CR-KAF-04` Record Envelope/event/as_of schema｜`CR-KAF-05` stale 演算法與 scope scope intersection｜`CR-KAF-06` SUNF 16 契約欄位映射｜`CR-KAF-07` HY Workspace 5,796 檔供應鏈／private boundary 審計｜`CR-KAF-08` HY CKRS-RUNTIME/SWOF/L3–L5/formal HC｜`CR-KAF-09` HY 唯讀 adapter 版本 pin/API/授權｜`CR-KAF-10` HQMCF IR4 bridge/guard/review｜`CR-KAF-11` A0–A4 protocol/holdout｜`CR-KAF-12` SUNF production Runtime/readback/RuntimeLKG/signature。全部 disposition 為 `OPEN_HOLD_DO_NOT_PROMOTE`。

### 11.4 主要風險與對策

- **錯誤知識複利**：只把有 provenance、反證與資格狀態的資產升格；`CANDIDATE` 永不直接餵給下一次決策為事實。
- **雙寫與 stale 污染**：單一 canonical writer；KAF↔SUNDF 只能 typed refs；索引全部可重建。
- **HY 私有資料外洩**：路徑、rights、visibility 先分類；private 不入 Git/KAF/public；secret scan 0。
- **過度依賴大型工具**：先 local-first minimal stack；GraphRAG／大型 platform 未量測前不預設。
- **合成資料與 benchmark 偏移**：A0–A4 需盲評、holdout、Owner threshold；不得事後調整成功標準。

---

## 12｜保證、驗證收據、研究結果與 claim ceiling

### 12.1 本輪工具鏈與來源保證

- AES CLI：`1.0.0 / AMBP 2026.12.23-r14`；doctor `ok=true`、CKRS live binding `VERIFIED_READBACK`（CKRS `0.7.0` tree `25df2984…`）；收據見 `assurance/toolchain/aes-version.json`、`aes-doctor.json`、`ckrs-version.json`。
- Goal/Plan：`control/G0_GOAL_CARD.json`、`GOAL_BINDING.json`、`PLAN_REVISION_R1.json`、`activation-R1.json`；AES state `control/aes-state.db`；Plan 經 `orchestrate activate` M2 本地收據。
- 來源：65 實體檔／36,542,820 bytes／64 唯一 SHA；`research/source-inventory.json` 可重算。所有 lane claims 的 quote 以 Python 對來源行範圍驗證；主文引用長度保留短引文，不重製原典全文。
- 五條 lane 報告與 claims：`research/lanes/{canonical_intent,e12_cre_kaf,sunf_upper,lower_lineage,redteam_gap}/`；HY 專屬 `HY_WORKSPACE_ADDENDUM.md`、`hy_workspace_claims.json`（25 claims）。
- CKRS JIT：`research/jit-state.json`、`research/report-audit.json`、`research/query-summary.json`、`research/delivery-manifest.json`；O4 真實 gap closure、O6 challenge triggered、O0–O8 全 DONE。
- Harness：`harness/e12_gate.py`、`test_e12_gate.py` 86 tests、`e12_verify.py`、`build_bundle.py`、`build_main_manifest.py`、`secret_scan.py`；`assurance/e12-verify.json` 為本地結構收據。
- Strict schema：`deliverables/contracts/e12-cre-kaf-integration-contract-v1.schema.json`（13 definitions）＋13 examples 全數通過。
- Bundle：`bundle/bundle.json`＋`bundle/packs/PACK01–04.md`＋`bundle/dag.tsv` 六成員 strict projection；bundle/content/blueprint hash 可重算。

### 12.2 驗收邊界

| 項目 | 證據狀態 | 可宣稱 | 不可宣稱 |
|---|---|---|---|
| 來源清冊與 coverage | 65/65 檔清冊；本輪長文／多來源引用 | 研究可追溯、可重算 | 原文逐句全語義已證 |
| CKRS audit | strict `ok=true`（以 receipt 為準） | requested dimensions 覆蓋 | 語義真值、Owner 核准 |
| Schema／tests | 13 definitions、13 examples、86 tests PASS | 本地結構與負例通過 | production 實作／安全認證 |
| HY Workspace | metadata 盤點 5,796 檔、addendum claims、隔離表 | 可作唯讀參考來源候選 | formal qualification、L3–L5、L5 |
| A0–A4 | 全部 `NOT_RUN` | 有評測規劃 | 任何改善百分比／成本節省 |
| GitHub publication | commit/tag/push/readback 以 `assurance/github/` 為準 | 遠端版本一致 | 平台認證、production release |

**最終 claim ceiling**：`TEST_ENV_ONLY_NOT_HOST_ATTESTATION`；`host_authenticity_verified=false`；`formal_qualification=false`；`production_release=false`。正式產品、Owner ACK、J5、host attestation 均未取得。

---

## 13｜Quickstart、交接與下一步

### 13.1 外部 AI／工程團隊快速入口

1. 先讀本藍圖 §00、§01、§04、§05、§06、§07。
2. 讀機器可讀：`deliverables/requirements.json`、`work-packages.json`、`hy-ltk-absorb-map.json`、`unresolved-crs.json`、`evaluation-arms.json`、`contracts/e12-cre-kaf-integration-contract-v1.schema.json`。
3. 讀 `research/lanes/` 五條 lane 報告與 `research/research-report.md` canonical report。
4. 重跑本地驗證（working root 為 session root）：
   ```powershell
   $env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'
   python -B -m unittest discover -s harness -p 'test_e12_gate.py'
   python -B harness\e12_verify.py
   python -B harness\secret_scan.py
   ```
   期望：86 tests OK；`assurance/e12-verify.json` `ok=true`；secret scan 0 findings；全部 `TEST_ENV_ONLY`。

### 13.2 第一條可施工路線（Owner 開啟新 Scope 後）

1. **M0**：Owner 凍結 K0、Oracle、名冊、權利、source version；建立 git/manifest baseline。
2. **M1**：凍結 KafRecordEnvelope、SourceSpan、EvidenceClaim、typed edges；實作 append-only store 與撤回事件（先在本地）。
3. **M2**：以 HY-LTK 公開投影作第一個只讀 candidate source（不執行原 CLI）；映射五 facet；跑 stale／collision／private-boundary negative tests。
4. **M3**：只做一條垂直切片：授權 span → claim → D0–D7 候選 → KAF record → 負例 → fresh review → 唯讀 HandoffEnvelope dry-run；全程 `TEST_ENV_ONLY`。
5. **M4–M6**：先完成獨立 review、exact-set、A0–A4 預註冊、InstallLKG 回退演練與 Owner 決策；任何 RUNTIME_EFFECT 另案授權，不得沿用本次研究 grant。

### 13.3 立即停止條件

- Owner／rights／K0／Oracle 未決 → 停止正式施工與升格。
- 來源不明、私有內容可能外流、`.pem`／憑證被讀 → 停止並隔離。
- `UNKNOWN` effect 未對帳、stale 未傳播、重複 writer → 停止並 `SAFE_HOLD`。
- 測試／schema／review 任一 blocker 未關 → 不得寫 PASS／ACTIVE／QUALIFIED／RELEASED。
- 任何「已整合／已合格／已發布」需求 → 先補新證據鏈與獨立審查。

---

## 附錄 A｜主要證據定位與短引文帳本

> 完整 claims 逐筆位於 `research/lanes/*/claims.json` 與 `research/evidence-ledger.json`；本表只列主文關鍵定位，均為候選研究方向，不代表 Owner 核准。

| # | 來源與定位 | 短引文／判決 |
|---:|---|---|
| 1 | `source/E12-CRE V2.0 x E12-KAF_討論.md:1917` | 「字典只能管理已經取得的知識；科研引擎則必須具備持續發現、研究、反證、形式化、實驗、蒸餾、工程實作與知識更新的能力。」 |
| 2 | `source/E12-CRE V2.0 x E12-KAF_討論.md:2985` | 「一套統一科研資產織構，五類邏輯資產庫，多種可重建的檢索與圖譜投影。」 |
| 3 | `source/E12-CRE V2.0 x E12-KAF_討論.md:3030-3032` | E12-KAF 是 E12-CRE 內部領域資產層，不是另一套 Agent OS／AES／SUNF Runtime。 |
| 4 | `source/E12-CRE V2.0 x E12-KAF_討論.md:3157-3176` | 「自成長應是合格知識與能力的增長，而不是文件數量的增長。」 |
| 5 | `source/E12-CRE V2.0 x E12-KAF_討論.md:3188-3190` | 統一資產身份及血緣；採用統一資產 Registry，再建不同查詢視圖。 |
| 6 | `source/E12-CRE V2.0 x E12-KAF_討論.md:418` | 無合法映射應輸出 `NOT_APPLICABLE`、`AMBIGUOUS`、`REJECTED`，不得硬造程式。 |
| 7 | `source/E12-CRE V2.0 x E12-KAF_討論.md:436-447` | Engineering Navigator 的核心決策樹與 REUSE→…→REJECT。 |
| 8 | `source/E12-CRE V2.0 x E12-KAF_討論.md:2774` | 「科研合格、工程交付合格、產品正式升格，是三種不同的狀態。」 |
| 9 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:14425-14448` | 16 共同契約清單（CellProfile…QualificationReceipt）。 |
| 10 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:14523-14550` | 24 不變量：能力≠權限、未知效果先對帳、RSI 不得自行驗收、不改 Frozen Oracle 等。 |
| 11 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:14552-14567` | 硬 AND 作用准入七項；不得以分數抵消。 |
| 12 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:15039-15048` | SUNF-VNMCE 正式定位與依任務／語境／世界狀態／資源／價值／契約生成最小充分運算整體。 |
| 13 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:20` | 原始意圖的規範化：可累積工程系統，不是第二 Agent OS／Registry／Runtime／排程器。 |
| 14 | 同 CANONICAL `:201` | 「一個工程控制面（AES）、一個研究證據面（AES-CKRS）、一個單一登錄（E12-KAF）、一套領域 IR／候選編譯、一個 Runtime。」 |
| 15 | 同 CANONICAL `:274` | envelope、append-only、revision 單調、同鍵異 digest → QUARANTINE、下游 STALE。 |
| 16 | `AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md:24-32` | v3 上位五契約：責任邊界、Handoff、Effect、Admission/Assurance、LKG。 |
| 17 | 同 v3 `:685-691` | KAF record envelope 與 stale／索引可重建規則。 |
| 18 | `E12-CRE_Workspace/HY-LTK_Workspace/CLOSEOUT.md:1-12` | v1.1.2-r3 / v114 `LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED`；非正式 qualification；未完成 CKRS-RUNTIME-001／SWOF-SCOPE-001／L3–L5。 |
| 19 | `E12-CRE_Workspace/HY-LTK_Workspace/private/delivery/current_handoff_main.json:29-33` | open 保留 CKRS-RUNTIME-001、SWOF-SCOPE-001、L3-L5。 |
| 20 | `E12-CRE_Workspace/HY-LTK_Workspace/private/delivery/SWNF_REUSE_ENTRY_CURRENT.md:10-14` | 可唯讀查詢／不得當 qualified/release／不得成為第二 runtime/Gate/SSOT。 |
| 21 | `E12-CRE_Workspace/HY-LTK_Workspace/control/rights_policy.md:5-9` | private 預設不外流；原典／私有 ledger／holdout／credentials 永不公開。 |
| 22 | `E12-CRE_Workspace/HY-LTK_Workspace/private/delivery/public_remote_receipt_v114.json` | `PUBLIC_CANDIDATE_SYNCED (not L5)`；readback 只證公開投影可讀取。 |
| 23 | `source/HQMCF-QFC V7.0-MCF_藍圖.md:6-14` | 正式釋出 `FAIL-CLOSED`；MCF 是 profile namespace，不建第九 QF／新定理。 |
| 24 | `source/12-EDD_12經統一工程解碼字典_藍圖.md:7,113,198,344` | 候選 FAIL-CLOSED；11+1 Profile、D0-D7／IR0-4、AFC registry。 |
| 25 | `source/HY-LTK/HY-LTK_藍圖_2026-12-14_rc2.md:7-10` | `HIGH-RETENTION／APPEND-ONLY／FAIL-CLOSED`；正式發布 FAIL-CLOSED。 |

## 附錄 B｜Legacy → Native Compatibility Map

| Legacy 詞 | 現行 primary 投影 | 唯一允許用途 | 禁止用途 |
|---|---|---|---|
| Agent | Cell／Holon（MHC） | 歷史說明、adapter 名稱、Appendix | 一級 schema、角色框架、授權者 |
| Harness | RPDF／RPEP、Native Habitat、AES 控制功能 | 歷史方法、legacy alias | 第二控制面／Runtime |
| Loop | Bounded Recovery、Effect／Audit 閉環 | 研究歷史、說明 | 新排程器／無限自主迴圈 |
| ONE ECP／Native PEP | AES Execution Admission（AES-EAG） | Appendix B、歷史證據 | 第二 grant／effect ledger |
| ONE TQAEP | AES Independent Assurance（AES-IAG） | Appendix B、歷史證據 | 第二 acceptance writer |
| Skill 自我生成 | 有界 evolution candidate | 歷史研究／反例 | 自批 RSI／改 Oracle |

## 附錄 C｜詞彙與檔名索引

- **E12-CRE**：E12 Codex Research Engine，科研引擎與研究方法入口（候選名）。
- **E12-KAF**：Knowledge & Artifact Fabric，單一科研與工程資產 Registry（候選設計）。
- **E12-CTFE**：E12 領域候選編譯與 typed IR 流程（D0–D7／IR0–IR4）。
- **AFC**：Algorithm／Function／Code 三型資產。
- **KafRecordEnvelope**：本藍圖統一 Registry record schema。
- **A0–A4**：等預算評測臂，全部 `NOT_RUN`。
- **`deliverables/`**：主藍圖、需求、WP、CR、評測、HY 吸收矩陣、schema/examples。
- **`research/`**：brief、JIT state、source inventory、lane 報告、canonical research report、audit、delivery manifest。
- **`harness/`**：zero-dependency gate、86 tests、verifier、bundle builder、main manifest builder、secret scan。
- **`bundle/`**：精確六成員 strict projection。
- **`assurance/`**：工具鏈、verify、fresh review、GitHub readback、secret scan 收據。
