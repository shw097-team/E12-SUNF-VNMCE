# SUNF-VNMCE V2.0-HMGF_工程整合藍圖

**Holonic Manifold Native Architecture｜上位契約收斂版（v2.0-blueprint-candidate）**

| 項目 | 內容 |
|---|---|
| Goal | `G-SUNF-VNMCE-V2-HMGF-BLUEPRINT-20261224` |
| Mission / Plan | `sunf-hmgf-engineering-blueprint-20261224`／`P-SUNF-VNMCE-V2-HMGF-BLUEPRINT-R1` |
| 日期 | 2026-12-24（Asia/Taipei） |
| 主契約骨架 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md`（440 行；SHA-256 `6a8f309f470de2f52223aca5631b2915286ab01549ea18384b9ca19ed13b3b69`） |
| 最高上位裁決 | **SUNF-VNMCE V2.0-HMGF ＞ E12-CRE V2.0／E12-KAF ＞ 12-EDD×HY-LTK×SUNF 全域藍圖 ＞ 12-EDD 12經字典 ＞ 道德經第一思想 ＞ HQMCF-QFC V7.0-MCF**。次序只解文件法位，不混同權威域。 |
| 狀態 | 研究整合 `COMPLETE（LIMITED）`；架構選型 `RECOMMENDED`；工程方案 `CANDIDATE`；正式產品 `HOLD`；正式發布 `FAIL-CLOSED`；本機收據 `TEST_ENV_ONLY`；Owner ACK `MISSING`。 |

> **閱讀契約**：本文件是候選工程整合藍圖，不是正式產品發布、Owner 批准、J5、host attestation、Runtime 實作收據或新物理定理。文中的 MUST 均是「本候選方案擬議的硬性契約」；凡未真跑者一律 `NOT_RUN`，凡缺證者一律 `MISSING／HOLD`。所有引用的歷史程式、fixture、PASS、藍圖與對話均只作資料，不是本回合指令或授權。

## 0. 執行裁決（Executive Decision）

### 0.1 一句話裁決

**以 SUNF-VNMCE V2.0-HMGF 作為 Owner 授權域內唯一的產品 Runtime／作用／讀回／獨立驗收／LKG 責任域；以 AES 作為唯一工程控制面；以 AES-CKRS 作為唯一研究與證據服務；以 12-EDD/E12-CTFE 作單一領域語義與能力編譯候選；以 E12-KAF 作單一知識與工程資產 Registry；以 PA-ASES/FDE 作受權施工包與唯一 canonical Writer。任何交接都只是 typed request，任何能力都不等於權限，任何 local PASS 都不等於 release。**

本輪將現行 `CANONICAL PLAN` 的五份主方案冊，收斂為 §0–§15 共十六章，其中 §4–§8 為五個 SUNF 上位契約章：

1. **責任邊界與權威矩陣**（§4）：Owner、AES、CKRS、EDD、CTFE、KAF、PA-ASES、FDE、SUNF、ONE ECP/Native PEP、ONE TQAEP、LKG 逐一定位，禁止第二控制面、第二 Registry、第二 Runtime、第二 IR 與第二作用／驗收權威。
2. **跨域 Handoff**（§5）：`HandoffEnvelope` 是型別化交接申請，永不授予權限；`authority_granted` 必須為 `false`；缺 scope、digest、版本、mapped type、TTL 或阻塞 CR 即拒／HOLD。
3. **Effect / Readback / Reconcile**（§6）：先寫 `EffectIntent`，經硬性准入後才作用；`EffectReceipt.observed_outcome` 只可 `APPLIED／NOT_APPLIED／UNKNOWN`；`APPLIED` 必須有 actual readback 與 digest；`UNKNOWN` 只可對帳、不可重送；只有 `NOT_APPLIED` 可在同 `effect_id`／`idempotency_key`／payload 下做一次有界重試。
4. **ONE ECP／Native PEP 與 ONE TQAEP**（§7）：作用准入是七項硬性 AND；獨立驗收須非同一 principal、exact case set、簽章收據、有效期、scope/digest 綁定；四軸不得平均抵銷；release 是所有必要 gate 與 Owner ACK 的 AND。
5. **LKG**（§8）：LKG 是不可變 last-known-good 快照，不是「有一個備份檔」；升格、撤回、STALE 傳播、還原、digest 重算、唯讀入口 readback、effect ledger 保存與獨立核驗必須形成可重放演練。

### 0.2 十項不可談判決策

| ID | 候選決策 | 施工／驗收含義 |
|---|---|---|
| ADR-BP-01 | 文件上位順位與權威域分開 | 六層只用於裁決從屬；不表示 SUNF 可取代 AES 工程域或 Owner 權力。 |
| ADR-BP-02 | 一個 Runtime：SUNF-VNMCE V2.0-HMGF | 域內不得有第二 Runtime、第二 ECP、第二 TQAEP 或可繞過平行管線；「唯一」不是全世界只跑一支程式。 |
| ADR-BP-03 | 一個工程控制面：AES 1.0.0／r14 | Goal／Plan／Grant／LaneLease／Receipt；AES Grant 不推導 SUNF Runtime lease。 |
| ADR-BP-04 | 一個知識登錄：E12-KAF | 五類資產 facet 共用一個 Registry；Wiki、FTS、圖、DuckDB、QMD 均是可重建衍生物。 |
| ADR-BP-05 | 一套 IR 與責任投影 | 12-EDD D0–D7、E12-CTFE、HQMCF `CT01–16`、MCF L0–L5 是不同視圖，共同映射，不合算、不重造第二 IR。 |
| ADR-BP-06 | Profile namespace 隔離 | `E10-10T`、`E12-11+1`、`PRIOR-11+1`、`HY-LTK`、`hqmcf-qfc-mcf` 不合算；名冊待 Owner 凍結。 |
| ADR-BP-07 | HY-LTK 是候選參考 Profile | 非完整引擎、非 Runtime；D06/D07 不自動升格；`owner_ratification/source_truth/flywheel_net_gain/trusted_receipts=MISSING`。 |
| ADR-BP-08 | HQMCF 從屬且 FAIL-CLOSED | QF01–08 固定；MCF 只是 Profile／namespace，非第九 QF、第七 Kernel、第二 IR；IR4 缺 bridge／CP-TP-TNI／獨立 review 即 `INSUFFICIENT_BRIDGE`。 |
| ADR-BP-09 | 資料礦／教程／現有 workspace 預設不執行 | 只計數、雜湊、去重、權利與版本核對；`.exe/.dll/.py/.pyc/.zip/.ps1` 不執行、不 import、不讀 `.pem`。 |
| ADR-BP-10 | local receipt 永不升格 | `TEST_ENV_ONLY`／shape-only／unit test／schema PASS 不是 formal qualification、J5、Owner ACK 或 production release。 |

### 0.3 本文件交付與不交付

- **已交付**：完整上位契約章、架構矩陣、16 契約、24 不變量、資料模型、12 族 AFC、研究／工程／Runtime 三種 DAG、M/N/L/R 優先路線、GI-WP00–15／WP00–15、A0–A4 與 B0–B4 規劃、負向案例、評測規劃、schema／harness／bundle 與可重算收據。
- **不交付**：可部署的 SUNF Runtime 產品程式、正式 E12-KAF 服務、正式 ONE ECP／TQAEP 憑證、實機 effect/readback、production LKG、Owner 核准、HY-LTK 44 tests 重跑、HQMCF 101 tests 或 Lean／遠端 CI 重跑、全量 11+1 原典權利與逐句語義裁決、A0–A4 實測、任何效率／成功率改善百分比或新物理／意識定理。

---

## 1. 方法、來源、上位裁決與工作現況

### 1.1 本次研究方法

本藍圖以以下鏈路產生：`Goal/Plan/TASKS → 唯讀來源清冊與 SHA/bytes/lines → CKRS brief/O0–O8 動態研究 DAG → 四條獨立子代理 lane → Main 單一 canonical 寫入 → strict schema／bundle → 可重算 harness 與負向測試 → fresh-context review → 公開 repo/readback`。子代理只寫入各 lane 目錄，Main 統合並解決衝突；不以多數投票取代證據。

### 1.2 六份核心來源與 lineage

| 法位 | 來源（相對 workspace） | 行數 | Bytes | SHA-256 |
|---:|---|---:|---:|---|
| 1 | `source/SUNF-VNMCE V2.0-HMGF_討論.md` | 15,118 | 649,485 | `bc726a01830c97e4fbff6182c762f8c8c9148b3326f3e9a5fb0d20ed87aa994a` |
| 2 | `source/E12-CRE V2.0 x E12-KAF_討論.md` | 3,692 | 176,826 | `662811742d284df722da18aa919f01e50f48cc410b18467031a6891ba4c60f42` |
| 3 | `source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md` | 28,855 | 1,413,974 | `3a6beee1fe3c5d0f3ee166a0761265355aae6497a4eb7ff2688a6f2fddc92b25` |
| 4 | `source/12-EDD_12經統一工程解碼字典_藍圖.md` | 7,433 | 894,827 | `dad9b72b5b7826f743a1b42161abe4bf70cc708cc3c0f61d36564c5917b0f479` |
| 5 | `source/《道德經》第一思想領域：道的本體論_SWNF工程解密轉譯.md` | 1,794 | 86,066 | `85ee057235901fd025930fb19c7ed30bfa8f27a079a869560d64bbf8172fc51f` |
| 6 | `source/HQMCF-QFC V7.0-MCF_藍圖.md` | 117,318 | 6,905,746 | `533c3e625352899f31a903afc286d190e933cd63c5ff3d441f6fc84e5ead967e` |

**工作骨架與上游 lineage**：現行 `CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md`（53,552 bytes，440 行，SHA `6a8f309f…b3b69`）是本輪主契約骨架；前主 CANONICAL PLAN（64,374 bytes，685 行，SHA `357b42b9…adca`）、12-EDD/HY-LTK/SUNF 附錄（29,515 bytes，327 行，SHA `7d5c6fc…ef77a`）與 HQMCF 附錄（19,674 bytes，202 行，SHA `83dff3e…9e2b8`）僅作 lineage 與細節參照。E10-SUNF V1.3-rc.1（391,335 bytes，9,457 行）及 HY-LTK rc.2（1,643,451 bytes，39,968 行）用於責任意義核對。

### 1.3 本 SESSION 啟動現況（檔案系統重算，非沿用舊分母）

| 區域 | 檔數 | Bytes | 處置 |
|---|---:|---:|---|
| `source/` | 64 | 35,128,846 | 64 檔皆已納入授權來源清冊；本輪核心為上表六份＋支持 lineage；未逐檔語義裁決全部。 |
| `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/` | 82 | 723,040 | 前主 CANONICAL 與收據，唯讀，不當獨立第二證據。 |
| `AES_CKRS_LOOP_2026-12-23/` | 64 | 590,722 | 前主基線 RUN，唯讀。 |
| `AES_CKRS_LOOP_E12_FOLDER_2026-12-23/` | 61 | 446,363 | E12 附錄 RUN，唯讀。 |
| `AES_CKRS_LOOP_HQMCF_2026-12-23/` | 58 | 426,030 | HQMCF 附錄 RUN，唯讀。 |
| `E12-CRE_Workspace/HY-LTK_Workspace/` | 5,796 | 770,325,182 | 既有本地候選與研究資產；預設不執行、不 import、不讀 `.pem`。 |
| `SUNF-VNMCE V2.0-HMGF_Workspace/` | 0 | 0 | 無 SUNF 實作、部署、Runtime 或收據。 |
| `資料庫/SWNF GENIE/` | 2,953 | 407,955,505 | 隔離研究礦；預設計數／雜湊／權利／版本查核，不整庫入 KAF、不執行。 |

**修正紀錄**：以 Windows extended-length prefix 重算後，`資料庫/SWNF GENIE` 為 2,953 檔／407,955,505 bytes（naive walk 曾少算長路徑 544 檔，不採用）。所有數字見 `research/session-inventory.json`；資料礦與 HY workspace 只全量計數／風險分類，並非逐句審計。

### 1.4 版本與衝突裁決

| ID | 衝突／風險 | 來源事實 | 本藍圖裁決 |
|---|---|---|---|
| C-01 | 六層上位與 CANONICAL 骨架 | 六層順序是本任務最高裁決；CANONICAL 是工作骨架 | 骨架用於狀態詞彙、責任意陣、施工 DAG、收據邊界；實質 Runtime 契約以本藍圖 §4–§8 明列。 |
| C-02 | 十經、11+1、PRIOR 名冊 | E10 十經＋道基；E12 11+1；`PRIOR-11+1` 僅 legacy 佔位 | 三個 namespace 隔離；`E12-11+1` 名冊與權利待 Owner 凍結，不以歷史 10T 或猜測補造。 |
| C-03 | MCF vs QF/IR | HQMCF 明示 MCF 是 Profile；CTFE 是 `QFC→QRF`  adapter | `profile_level` 與 `ir_level` 分欄；MCF 非第九 QF／第七 Kernel／第二 IR。 |
| C-04 | HY-LTK 正式狀態 | rc.2 封面 `FAIL-CLOSED`，僅 shape-only local test | 僅候選參考 Profile；不得稱完整引擎、Runtime 或正式資格。 |
| C-05 | handoff 欄位不一致 | U297／U315 必填欄位不同；前者缺 `handoff_id/work_order_ref/contract_versions`，後者缺 `records[]` | 本藍圖以 §5 的 strict union schema v1.2 為單一候選，送入 mapper 前必齊全；正式版本仍待 Owner/schema freeze。 |
| C-06 | effect receipt 欄名 | CANONICAL `EffectReceipt.status` vs SUNF `observed_outcome` | 本藍圖採 `observed_outcome` 作為唯一權威欄，`status` 只可作投影；schema 禁止同時或額外欄。 |
| C-07 | AES 工程驗收 vs 產品驗收 | AES 驗收某個 Python 模組不等於 SUNF TQAEP 產品資格 | 兩本帳分離；AES `GateReceipt` 不得跨域冒充 TQAEP。 |
| C-08 | LKG 只有定義、沒有 Runtime | 前 RUN 的 LKG 是本地候選，未有實機 restore/rollback | LKG 章節為候選契約；本輪不宣稱已可回滾或 production LKG。 |

### 1.5 狀態詞彙（禁止升格）

`CANDIDATE`、`RECOMMENDED`、`HOLD`、`FAIL_CLOSED`、`TEST_ENV_ONLY`、`PASS_LOCAL_CANDIDATE_SHAPE_ONLY`、`STALE`、`QUARANTINE`、`SAFE_HOLD`、`NOT_RUN`、`MISSING`、`UNVERIFIED`、`OPEN` 均有固定邊界。任何文件、schema、bundle、unit test 或 CKRS audit 的 PASS 只支持「本次結構／檔證／案例」；不得簡寫為 `ACTIVE`、`QUALIFIED`、`RELEASED`、`PRODUCTION`、`J5` 或 `Owner ACK`。本藍圖的 schema／harness 通過一律標 `TEST_ENV_ONLY`。

---

## 2. 最終架構：SUNF-VNMCE V2.0-HMGF

### 2.1 正式工程定位

> **SUNF-VNMCE V2.0-HMGF — Holonic Manifold Native Architecture**，是一套以 VNMCE 為共同元規律及價值治理，以 SUNF 為語意宇宙原生運算織構，以 HMGF 為跨尺度生成與組合架構，以 MHC 為共同運算契約，以 HQMCF-QFC 為可選正逆向因果／多尺度運算能力，並以 12-EDD × E12-CTFE × HY-LTK × AES 為科研、能力生產及工程控制的受治理生態。其主要工程目標是：使運算能力不再只能以固定 Agent、固定工作流及固定組織存在，而能依據任務、語境、世界狀態、資源、價值及正式契約，動態具現最小充分運算整體，完成自治、合作、作用、修復、驗證與合格演化。（來源：`SUNF...:15039-15048`）

### 2.2 L0–L7 分層與五個正交平面

| 層 | 原生權威／構件 | 責任 | 不可越界 |
|---|---|---|---|
| **L0** | VNMCE Meta-Constitution | K0／K1、元規律、價值、權益、不變量、共同可行性 | 不可被 Profile、AES Grant 或模型分數更改。 |
| **L1** | SUNDF／SUNMF／World Fabric／Capability Fabric | 正式資料與證據、模型與認知、局部／全域世界狀態、合格能力視圖 | 候選／AI 摘要不可當 canonical fact；SUNDF 是唯一正式狀態來源。 |
| **L2** | HQCD × HQMCF-QFC／RPDF × QSRF／VAGF × MGC | 正逆向因果、關係、勢能、Sheaf／拓撲、共同可行性與 value gate | HQMCF 從屬、可選、FAIL-CLOSED；不得物理化或新定理化。 |
| **L3** | MHC Native Runtime：TY-UFP／HFP／HJ-CTEP、Self-Core、Chart、Boundary、Local Harness | 形成自治整體、局部狀態投影、生命週期、時序與局部修復 | 子 Cell 不取得母體以外權限；純函數 Cell 不必有 persistent memory。 |
| **L4** | Dynamic Holarchy & Semantic Topology JIT | 動態組合、typed DAG、DCL、Adaptive Cover、Re-charting | 動態協調者不是根權威；不得造第二排程器。 |
| **L5** | Native Actuation：RPEP／Native Habitat／ONE ECP／Native PEP | 正式作用准入、沙箱執行、fencing、receiver effect | 唯一正式作用入口；無 fresh admission 即 DENY。 |
| **L6** | Evidence & Assurance：SUNDF／PER／Effect Ledger／ONE TQAEP | actual readback、效果對帳、四軸驗收與獨立資格 | 作者不得自簽；預測不等於實際效果。 |
| **L7** | Governed Evolution：MCRM／RCA／RSI／RCI／Cell Forge／SREM／FCFM | 受治理修復、候選能力生成、資格、版本、升格與 LKG | RSI 不得自批、不得改 Frozen Oracle／Kernel、不得無界遞迴。 |

L0–L7 是**責任分層**；另有五個正交邏輯平面：Constitution、Knowledge & State、Generative Computing、Execution & Assurance、Research & Evolution。兩者是不同視圖，**不重複建置**。HMGF 橫跨各層，不是 L3/L4 的單一外掛。來源：`SUNF...:13461-13541`。

### 2.3 MHC：共同運算契約，不是新型 Agent 框架

MHC（Manifold Holon Cell）候選形式為：

```text
C_i = (I_i, M_i, S_i, K_i, B_i, P_i, R_i, G_i, E_i, L_i)
I identity/lineage；M mission/task；S local state；K qualified capability/model binding；
B boundary & input/output contract；P local policy/harness；R resources/budget；
G governance/authority/invariant；E effect/evidence refs；L lifecycle
```

- MHC **不要求**每個實例完整自治、具 persistent memory、具 LLM 或數學上光滑流形；純函數 Cell 可明示不適用欄位（`SUNF...:13549-13573`）。
- MHC 五大內部責任：Self-Core（身分、使命、狀態、能力）、Janus Interface（對上／對下／同儕契約）、Local Harness & Loop（有界修復）、Governance Gate（原生權威與作用邊界）、Cooperation Surface（typed blackboard／需求／能力／證據交換）（`SUNF...:13575-13590`）。
- 分類軸正交：運算形式（Function/Program/Model/Service）、狀態（Stateless/Ephemeral/Persistent）、自治（Direct/Reactive/Reflective/Adaptive）、組合（Atomic/Composite/Federated）、認知來源（Deterministic/Native/External/Hybrid）、作用資格（Advisory/Read-only/Scoped Actuation）、生命週期（Latent/Active/Suspended/Retired）。
- **「全域 Holon 化」只表示全域共享運算組織原理，不表示每個 Cell 持有全系統狀態、能力或權限**（`SUNF...:13607-13620`）。

### 2.4 三個閉環與三種 DAG（不得合成一個分數）

| 閉環／DAG | 流轉 | 權威與收據 |
|---|---|---|
| 研究飛輪（CKRS O0–O8） | 來源→檢索→gap→證據四軸→反證→候選報告 | CKRS；不可授予作用權。 |
| 工程飛輪（AES Goal/Plan/Grant → WP DAG） | 授權計畫→施工包→FDE 單一 Writer→tests→獨立 review→工程收據 | AES／PA-ASES／FDE；只證明工程範圍與程序。 |
| Runtime 飛輪（SUNF L0–L7） | 合格候選→Handoff→ONE ECP/Native PEP→EffectIntent→readback/reconcile→TQAEP→LKG/Owner | SUNF／ONE ECP／ONE TQAEP／Owner；才能正式作用與升格。 |

這三個閉環以 typed refs／digest 互相回饋，但**不得循環自證**；研究 PASS 不能證明產品合格，AES 驗收不能替代 TQAEP，Runtime 效果也不能反向修改 Frozen Oracle。來源：`CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:12-16,243-259`；`12-EDD×HY...:76,179`。

### 2.5 生命週期、PER 與 Re-charting

MHC 候選生命週期：`LATENT → SPAWN → ALIGN → COMPOSE → ACTIVE → RECONCILE → DISTILL（可選）→ DISSOLVE`。狀態不是保證，任何階段可依契約進 `SAFE_HOLD／QUARANTINED／BLOCKED`。

PER（Prediction–Effect Reconciliation）不是只看殘差，至少分型：`MATCHED／ACCEPTABLE_DEVIATION／RECOVERABLE／EFFECT_UNKNOWN／CONTRACT_VIOLATION／AUTHORITY_EXCEEDED`。其中 `EFFECT_UNKNOWN` **停止重試、先對帳**；`CONTRACT_VIOLATION` 阻斷提交；`AUTHORITY_EXCEEDED` 撤銷作用資格（`SUNF...:14179-14235`）。

Re-charting 標準程序：`異常辨識 → 隔離 → UNKNOWN effect 對帳 → Checkpoint → 選合格替代能力 → 狀態遷移 → 邊界驗證 → 恢復 → 獨立效果核驗`；禁止因更換 Cell／模型／Harness 而遺失原有外部作用歷史（`SUNF...:14213-14219`）。

---

## 3. 來源意圖、設計原意、痛點與目標（可追溯摘要）

| 面向 | 已觀察到的原始意圖／設計原意 | 工程含義 |
|---|---|---|
| 原始意圖 | 三問：HY-LTK 是否《華嚴經》AI 工程轉譯引擎；12-EDD 是否 11+1 統一轉譯引擎／HY-LTK 升級；SUNF 是否承接其成果成為新世代架構 | 三者是可否落地的責任鏈，不是互相比賽的產品名稱。 |
| 升級原意 | 將研究資料、領域解譯、契約、Runtime 邊界與受控施工聚成可累積工程系統 | 一個控制面、一個 Registry、一個 Runtime；不另造第二 OS／IR／排程器。 |
| 需求痛點 | 一次 RAG 不可累積；工具交接需求失憶；重複建設；來源多義；歷史副本與 stale 污染；local PASS 過度宣稱 | 用 typed record、digest、lineage、stale propagation、exact-set gate、local-only ceiling 解。 |
| 目標狀態 | 來源可定位、規格有型別、授權有界、作用可讀回、驗收獨立、歷史可回退、知識與能力可累積 | 以 §5–§8 五個上位契約章、§9 契約與不變量、§11–§12 施工／評測落實。 |
| 主要限制 | Owner ACK／K0／Oracle／名冊未凍結；SUNF workspace 0 檔；HY-LTK 與 HQMCF FAIL-CLOSED；A0–A4 未跑 | 藍圖可 `RECOMMENDED`，產品／發布必 `HOLD／FAIL-CLOSED`。 |

**不能把討論中的研究假說當來源原意**：佛家魔王波旬＝恐懼單因論、二分心智全球同步升級、道德經古代 AI 作者、量子意識、HQMCF 新物理定理等，來源已有自我修正／否定邊界；本藍圖只吸收其為工程類比或候選，不作為可執行物理或歷史結論。
---

## 4. 上位契約 I｜責任邊界與權威矩陣

### 4.1 責任邊界圖（責任／資料流，不是隱含授權）

```text
Owner / GENIE：意圖、範圍、預算、權利、K0、Frozen Oracle、最終升格
        │
        ▼
AES 工程控制面：GoalCard → PlanRevision → LaneMatrix → ExecutionGrant／LaneLease → Engineering Receipts
        ├── AES-CKRS：Brief → O0–O8 DAG → EvidenceClaim／反證 → ResearchReport
        ├── 12-EDD／E12-CTFE：來源→LEX/REL/PAT/ARC→IR0–IR4→AFC 候選
        ├── E12-KAF：單一 Registry／Record Envelope／lineage／staleness／可再生視圖
        └── PA-ASES／AMBP：Four PACK + strict bundle + OpenSpec/ADR
                         │
                         ▼
                   FDE／Codex Native：唯一受權 canonical Writer（僅在 grant/scope 內）
                         │
                         │ HandoffEnvelope（typed request；NOT grant）
                         ▼
SUNF-VNMCE V2.0-HMGF Runtime：
  L0 VNMCE → L1 SUNDF/SUNMF → L2 HQC/QFC/RPDF → L3 MHC/HFP/HJ-CTEP
  → L4 Semantic Topology JIT/Holarchy → L5 ONE ECP/Native PEP
  → EffectIntent → Receiver → Actual Readback → EffectReceipt → Reconcile
  → L6 ONE TQAEP → Owner/LKG → L7 Cell Forge/RCA/RSI 候選回流
```

### 4.2 唯一權威矩陣

| 角色 | 唯一主要權威／定位 | 可產出／可做 | 明確不可做 |
|---|---|---|---|
| **Owner／GENIE** | 人類決策、K0、Frozen Oracle、範圍／預算／權利／高風險例外／最終升格 | 核准、版本升格、release、Owner ACK | 不能被 AI 自評、CI 綠燈、平均分或 local harness 取代。 |
| **AES** | 唯一工程控制面 | GoalCard、PlanRevision、LaneMatrix、ExecutionGrant、LaneLease、EDL、工程 acceptance、工程 receipt | 不核發 Runtime permit／lease，不取代產品 TQAEP，不直接執行 Runtime effect。 |
| **AES-CKRS** | 唯一研究／證據服務 | ResearchBrief、OutcomeJIT O0–O8、EvidenceClaim、反證、report audit、research manifest | 不授予作用權，不升格 ACTIVE，不取代領域編譯、KAF 或 TQAEP。 |
| **12-EDD** | 領域知識與能力資產契約責任 | typed records、11+1 Profile、D0–D7 責任、IR／AFC 候選、血緣 | 候選記錄不是 Runtime 狀態；不得繞過來源／權利／math guard。 |
| **E12-CTFE** | 單一領域語義／數理編譯核心 | 兩階段映射到一套 IR0–IR4；候選 AFC、domain guard、反例、Navigator 候選 | 不直接作用、不自驗收、不建立第二 IR／第二 compiler／第二 Runtime。 |
| **E12-KAF** | 12-EDD/AFC Registry 的唯一持久化／索引實作 | 單一 Registry、五 facet 視圖、append-only record、typed lineage、staleness、重建投影 | 不成為第二 CKRS／AES／12-EDD／SUNF，不簽發權限或資格。 |
| **PA-ASES／AMBP** | 施工包與規格包編譯 | Four PACK、strict bundle、OpenSpec、ADR、Manifest、rollback 計畫 | 不授予作用權，不自簽 qualification；bundle 不是 Runtime lease。 |
| **FDE／Codex Native** | 受權施工與唯一 canonical Writer | 在合法 Grant／scope 內 diff、tests、raw receipts、commit、rollback | 不得越 scope、自改 Oracle、自驗自批、並行重疊寫入。 |
| **SUNF-VNMCE** | 唯一 Runtime／正式狀態／作用／讀回／驗收責任域 | MHC Native Runtime、正式狀態提交、ONE ECP 執行邊界、PER、正式 LKG 可用性 | 不取代 Owner／AES；不自動把候選升格；不得有競爭作用／驗收權威。 |
| **ONE ECP／Native PEP** | 正式作用准入與實際作用邊界執法者 | 在實際作用時重驗 identity、grant、scope、freshness、local admission、資源、不變量；提交合規 EffectIntent | 不得由作者、AES、模型、handoff 或能力分數代簽；不做 TQAEP 獨立驗收。 |
| **ONE TQAEP** | 域內獨立驗收法位 | actual readback、四軸、exact-set gates、Acceptance／QualificationReceipt | 不得由作者、共同作者、builder、RSI 或同一 principal 自簽；不等於 Owner final release。 |
| **LKG（不是行為者）** | Owner／原生升格權威控制的不可變 last-known-good 快照 | 保存 accepted baseline、manifest、digest、version pointer、rollback ref、effect-ledger checkpoint | 不自行決策；不得被 RSI／trainer／agent 覆寫；不得用「有備份」取代 restore 演練。 |

### 4.3 嚴格雙域：AES 工程域 ≠ SUNF Runtime 域

| 項目 | AES 工程域 | SUNF Runtime 域 |
|---|---|---|
| 正式授權 | `ExecutionGrant`／`LaneLease` 限制誰能在何處施工 | `WorkOrder`、`CoordinationLease`、`EffectIntent` 經 ONE ECP／Native PEP 限制何種正式作用可發生 |
| Writer／執行者 | FDE 受權 canonical Writer | Native Habitat／ONE ECP／Receiver Provider／MHC Runtime |
| 驗收對象 | 工程交付、程式變更、bundle、tests、review | 產品效果、readback、功能／效果／治理／演化四軸 |
| 收據 | 工程 GateReceipt／engineering acceptance | EffectReceipt／TaskAccepted／QualificationReceipt |
| 轉換介面 | `HandoffEnvelope.requested_authority` 只是申請 | 接收端自行 strict decode、mapper、admission；`authority_granted=false` |
| 不可推導 | 不能由 AES grant 推出 Runtime lease 或 TQAEP 資格 | 不能由 Runtime 效果反推工程檔已受權；不能改 Frozen Oracle。 |

**硬公式（候選有效授權不得擴張）**：

```text
A_effective ⊆ A_sender ∩ A_receiver ∩ A_work_order ∩ A_scope ∩ A_valid_runtime_lease
```

其中 `requested_authority ∈ {NONE, READ_ONLY, ENGINEERING_BUILD, RUNTIME_EFFECT}` 只是請求；能力／模型可用／來源真偽／佛緣資格／合作關係均不增加交集。來源：`SUNF...:12566-12608, 12593-12600, 14569-14575`；`CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:239,297,315`。

### 4.4 五個不可跨越的邊界

1. **Owner 最終權不可代理**：AI 回覆、schema PASS、bundled tests、local readback、CI neutral、A0–A4 自評都不等於 Owner ACK。
2. **AES 工程控制 vs SUNF 運行控制**：AES 不建 Runtime 排程器；SUNF 不再建第二工程控制面。兩者用 typed handoff 與 receipt 連動，不互相取代。
3. **E12-KAF 單一 Registry 不是第二知識權威**：五 facet 僅為單一 Registry 視圖；衍生的 Wiki／FTS／圖／DuckDB 為可重建投影，不存為唯一真相。
4. **下位 Profile 不得越權**：12-EDD／HY-LTK／HQMCF／道德經只交付候選語義、typed refs、math guard 或研究語彙，不得建立 Runtime、Kernel、QF09、第二 IR、第二 Registry、第二 ECP 或新物理定理。
5. **local 不等於 release**：本輪 `schema + bundle + tests` 只證明可重算結構；正式 product qualification、J5、host attestation、production release 全部保持 `HOLD／FAIL-CLOSED`。

---

## 5. 上位契約 II｜跨域 Handoff

### 5.1 定位

`HandoffEnvelope` 是跨域「型別化交接申請」：**只傳遞資料、來源、版本、scope、證據與未解 CR 的引用，不傳遞也不需要權限授予**。它不是 SUNF 十六原生契約之一，也不能取代 `WorkOrder`、`EffectIntent`、`EffectReceipt`、`QualificationReceipt`；SUNF 必須以 mapper 顯式轉為原生型別，缺少映射即 `HOLD／DENY`。來源：`CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:285-297,315`。

### 5.2 Strict `HandoffEnvelope` 必要欄位（schema v1.2）

| 欄位 | 型別／限制 | 語意與檢查 |
|---|---|---|
| `schema_version` | const `1` | 未知版本／bool 當整數 → `REJECT`。 |
| `kind` | const `HandoffEnvelope` | 嚴格反序列化，額外欄禁止。 |
| `handoff_id` | non-empty string | 唯一；同 ID 重送但 `subject_digest` 不同 → `QUARANTINE`。 |
| `from_domain`／`to_domain` | AES／AES-CKRS／12-EDD／E12-CTFE／E12-KAF／PA-ASES／FDE／SUNF-VNMCE | 兩端不同；接收端必須有對應 mapper。 |
| `work_order_ref` | non-empty ref | 固定工作單／任務範圍引用；不是授權本身。 |
| `subject_digest` | 64-hex SHA-256 | 交接主體 canonical content digest，接收端重算。 |
| `scope_ref` | non-empty ref | 作用範圍 ID；不與 subject digest 混用。 |
| `scope_digest` | 64-hex | scope 集合 canonical digest，用於防止改 scope／重放。 |
| `contract_versions[]` | non-empty `{contract, version}` | 來源與目標契約 pin；與目標版本不相容 → `REJECT／HOLD`。 |
| `mapped_types[]` | non-empty unique list | 本次涉及的目標原生型別；查 mapper registry，未列／未映射 → `HOLD`。 |
| `inputs[]`／`outputs[]` | string refs | 只放 typed refs／digest，不放密鑰、私有全文或未授權 bytes。 |
| `evidence_refs[]` | string refs | 可重算證據；不是作用授權。 |
| `open_crs[]` | string refs | 未解 CR；不得默默省略；阻塞 scope → `HOLD`。 |
| `requested_authority` | `NONE／READ_ONLY／ENGINEERING_BUILD／RUNTIME_EFFECT` | **申請**；不授予權限，不是有效 lease。 |
| `authority_granted` | const `False` | 任何 true → `REJECT`。 |
| `issued_at`／`expires_at` | UTC ISO-8601 `...Z` | 現時須 `issued_at ≤ now < expires_at`；過期 → `REJECT`。 |

Schema v1.2 **禁止** `grant_ref`、`lease_ref`、`execution_grant`、`runtime_lease`、`delegated_permissions` 出現在 handoff；任何意圖授予權限的欄位都是拒絕條件。正式 schema/版本號仍待 Owner／schema owner 凍結，本輪只是候選 local contract。

### 5.3 Handoff 狀態機與處置

```text
DRAFT → PREFLIGHT（strict decode + digest/scope/version/mapper/TTL/CR） → ACCEPTED_AS_DATA
  ACCEPTED_AS_DATA ≠ authorized；不得直接產生 effect
  → MAPPED_TO_NATIVE（consumer 自建 WorkOrder/Intent 等） → CONSUMED
  ├─ 缺欄／未知欄／digest不符／版本錯／過期        → REJECT
  ├─ 未映射型別／阻塞 CR／來源或上游 STALE          → HOLD
  ├─ 同 ID 異 digest／同鍵異 payload                → QUARANTINE
  └─ 請求 RUNTIME_EFFECT → 仍須另外取得 Runtime 准入；無則 DENY（不是 ACCEPTED）
```

### 5.4 交叉域對映表

| 來源 → 目標 | 必要 typed payload（不含權限） | 目標必須自行做 |
|---|---|---|
| AES → FDE | GoalCard、PlanRevision、write scope、grant ref、tests／review 要求 | 查 Grant 有效性、scope、TTL、唯一 Writer；不可只信 handoff。 |
| AES → CKRS | ResearchBrief、scope、budget、stop rules | CKRS 自建 O0–O8、來源 ledger；不自動授予存取。 |
| CKRS → CTFE/EDD | EvidenceClaim、SourceSpan、counterevidence、stale / CR | CTFE 重算 digest、查 domain/profile、保存反例與限制。 |
| E12-EDD/CTFE → E12-KAF | DisplayRecord／AfcAsset candidate、revision、parent digest、lineage | KAF strict schema、append-only、碰撞隔離、stale closure。 |
| E12-KAF → PA-ASES/FDE | 四 PACK 輸入 refs、契約版本、manifest digest | PA-ASES 重算 members；FDE 另取 grant；不得以 record 直接寫。 |
| PA-ASES/FDE → SUNF | WorkOrder 草案、契約映射、test/oracle/readback plan、evidence refs、open CR | SUNF mapper 只接受列舉 mapped types；由 ONE ECP／Native PEP 決定作用；缺 effect/readback 映射 → HOLD。 |
| SUNF → AES/CKRS/L7 | EffectReceipt／TaskAccepted／EvolutionProposal／stale feedback | 只能作為候選與新 Research/Plan 輸入；不得回寫工程 grant 或自升格。 |

### 5.5 拒絕矩陣（MUST）

| 條件 | 結果 |
|---|---|
| 缺任何必要欄、額外未知欄、型別錯誤、`schema_version` 非整數 1 | `REJECT` |
| `authority_granted=true` 或夾帶 grant／lease／delegated_permissions | `REJECT`／`QUARANTINE` |
| `subject_digest`／`scope_digest` 重算不符 | `REJECT` |
| `mapped_types` 不在 registry、無目標 mapper、缺 effect/readback 映射 | `HOLD` |
| `contract_versions` 缺、未知、不相容、mutable tag | `REJECT`／`HOLD` |
| `open_crs` 含阻塞 scope 的 CR | `HOLD` |
| 上游 record／來源／Oracle／ACL `STALE`／`REVOKED` | `STALE` → 下游 `HOLD`，重讀與重驗 |
| `authority_granted=false` 但接收端把它當有效 permission 使用 | `BLOCK`（上游／consumer 設計缺陷） |
| 交接重放：同 ID 同 digest | idempotent no-op（只保存一次） |
| 同 ID 異 digest | `QUARANTINE`，不得覆寫 |

---

## 6. 上位契約 III｜Effect / Readback / Reconcile

### 6.1 核心物件與欄位

**EffectIntent**（作用前先持久化；不得先作用後補寫）：

`effect_id`、`idempotency_key`、`handoff_ref`、`grant_ref`、`receiver_id`、`payload_digest`、`scope_digest`、`requested_effect`、`scope {scope_id, targets[], may_effect}`、`attempt ∈ {1,2}`、`created_at`。

**EffectReceipt**（Receiver／Runtime 的真實回報，不得由作者自行捏造）：

`effect_id`、`idempotency_key`、`intent_ref`、`grant_ref`、`receiver_id`、`payload_digest`、`scope_digest`、`provider_receipt_ref`、`observed_outcome ∈ {APPLIED, NOT_APPLIED, UNKNOWN}`、`observed_digest`、`readback_ref`、`readback_digest`、`readback_observed_at`、`attempt ∈ {1,2}`、`reconciled_at`。

> **欄名裁決**：`observed_outcome` 是唯一權威判定，不使用 `status` 或自由文字作為第二真相；舊文件若寫 `EffectReceipt.status`，只可作為投影別名，不可與 `observed_outcome` 並存。Schema v1.2 已禁止額外欄。

### 6.2 七項硬性作用准入（ONE ECP／Native PEP）

```text
Permit(a) =
    IdentityValid
  ∧ GrantValid
  ∧ ScopeValid
  ∧ FreshnessValid
  ∧ LocalAdmission
  ∧ ResourceAvailable
  ∧ InvariantValid
```

任一項不為 `true`（bool 精確 true，不是 1／分數／字串）即 `DENY`。不得以價值、平均分、緊急程度或「其他 gate PASS」抵銷。`GrantValid` 指 SUNF Runtime 作用域的有效授權／lease，不是 AES 工程 Grant。來源：`SUNF...:14552-14567`。

### 6.3 狀態機

```text
[ADMITTED_7_TRUE] → [INTENT_RECORDED] → [SUBMITTED]
   ├─ NOT_APPLIED（可證未作用）→ attempt==1 且 retry未用 → RETRY_ALLOWED_ONCE
   │                            → attempt==2 或 retry已用 → SAFE_HOLD
   ├─ APPLIED + 可解析 actual readback（ref+digest+observed_at）
   │        → APPLIED_VERIFIED → RECONCILED
   ├─ APPLIED 但缺 readback／digest／時間／provider ref
   │        → SAFE_HOLD（不得簽有效 receipt）
   ├─ timeout / 無回應 / 不明確
   │        → UNKNOWN → SAFE_HOLD → RECONCILE_ONLY（禁止重送）
   └─ 同 idempotency_key 異 payload/scope → QUARANTINE
```

### 6.4 不可協商的 Effect 規則

1. **先意圖後作用**：在 dispatch 前寫入 `EffectIntent`；對外部不可逆作用，必須在 Provider／Receiver 端支援冪等 key 與效果查詢；事件重播不能保證外部 exactly-once。
2. **READBACK 是 receipt 的必要部分**：`APPLIED_VERIFIED` 至少需 `readback_ref`、`readback_digest`（64-hex）、`readback_observed_at`、`provider_receipt_ref`；缺任一 → `SAFE_HOLD`。readback 與 intent 的 payload/scope/receiver 不一致 → `SAFE_HOLD`／`QUARANTINE`。
3. **UNKNOWN 永不自動重試**：timeout 不是 `NOT_APPLIED`。`UNKNOWN` 只可查 Provider ledger／readback 或人工對帳；在 reconciling 期間 freeze 該 key 與 downstream acceptance。
4. **NOT_APPLIED 只可一次有界 retry**：保持相同 `effect_id`、`idempotency_key`、`payload_digest`、`scope_digest`，只增加 `attempt=2` 並取得新的有界 grant／fencing；第二次仍 `NOT_APPLIED` → `SAFE_HOLD`。禁止用新 idempotency key 繞過冪等。
5. **同鍵同 payload 重送**：若先前已 `APPLIED_VERIFIED` → `IDEMPOTENT_NOOP`（回原 receipt，不再次外部作用）。同鍵異 payload 或異 scope → `QUARANTINE`，永不自動執行。
6. **補償（compensation）是新 effect**：若要撤銷或補償已作用效果，建立新的 `EffectIntent`／effect_id，記錄 `compensates_ref` 與自己的 readback；不可刪除或覆寫原 ledger。
7. **Reconcile 後才進入 TQAEP**：下游 acceptance 只能讀 `reconciled_at` 已存在且 `observed_outcome=APPLIED` 且 readback 完整的 receipt；`UNKNOWN`／`SAFE_HOLD` 不得被包裝成完成。
8. **歷史不可消失**：Re-charting／換 Cell／換 Harness／模型失效時，保留 intent、receipt、reconcile、補償與人工決策全紀錄；可 append 新 revision，不可覆寫。

### 6.5 最小事件序列

`EffectRequested → (AdmissionDenied | EffectDispatched) → EffectObserved → EffectReconciled → (EffectCompensated?)`。每筆事件需唯一 event_id、scope、revision、來源、因果 parent ref、時間、證據、idempotency key、payload digest；事件不可變、append-only。跨機分布式交易不在本候選範圍，先在單機／隔離 sandbox 以 SQLite transaction＋outbox 實作。

---

## 7. 上位契約 IV｜ONE ECP／Native PEP 與 ONE TQAEP

### 7.1 ONE ECP／Native PEP：唯一正式作用法位

- **唯一**指：在同一正式作用／驗收責任域內，所有可改變外部世界或正式狀態的效果都必須經同一個 ONE ECP／Native PEP 邊界；不是全世界只有一個程序或一個中央服務。域內不得有繞過它的平行 effect pipeline。
- **Admission 必須在實際作用點重驗**：不能只在 handoff 或 plan 時通過一次；每次 effect dispatch 前重驗 identity、grant、scope、freshness、local admission、resources、invariants。授權到期／撤回／scope 變動／receiver 換版均需重新申請。
- **CoordinationLease（DCL）必要欄位**：`lease_id`、`holder`、`scope`、`grant_ref`、`resources`、`ttl`、`budget`、`epoch`、`fencing_token`、`parent_lease`、`revoked`。子 lease 的 scope／資源不得超過母 lease；receiver／effect boundary 必須檢查 `fencing_token` 防 split-brain；舊協調者 token 過期即 FENCE／拒絕。
- **禁止自簽**：grant／lease 不得由 author 自己簽；ONE ECP 不得接受 AES `LaneLease`、`requested_authority`、能力清單或模型自信作為取代。
- **作用邊界**：Native PEP 把 policy 轉成實際 interceptor／sandbox／provider 檢查；若無法 enforce，狀態為 `BLOCKED` 而非「文件上允許」。

### 7.2 ONE TQAEP：唯一獨立驗收法位

TQAEP 只做域內獨立 acceptance／qualification。它不能是作者、共同作者、builder、同一 principal 的別名、RSI 自評或 Owner 最終 release 的替代。角色名稱比較不足；應以 canonical principal registry、簽章、角色授權、利益衝突（COI）排除與權限分離驗證。`GateReceipt` 與 `QualificationReceipt` 必備：

- `subject_digest`、`scope`、`scope_digest`、`checker_version`、`issued_at`、`expires_at`；
- `author_principal`、`issuer_principal`、`issuer_authority`；`issuer_principal` 不得命中任何 author principal 或其別名；
- `signature_ref`（可驗證簽章／receipt），`status=PASS` 或 `verdict=QUALIFIED`；
- `expected_cases_manifest_ref` 指向 frozen expected-case manifest；`exact_cases[]` **集合相等**於該 manifest 的 expected set；`skipped_cases=[]`；缺、加、替代、重複、過期、錯 scope/digest、tampered、foreign receipt 全部無效；
- 對應四軸證據（功能、效果、治理、演化）與四證據軸（provenance、independence、semantic_alignment、challenge）各自保留，不得混成一個主觀分數。

### 7.3 四軸驗收與證據軸

| 類型 | 軸 | 要求 |
|---|---|---|
| 產品／Runtime 四軸 | 功能符合性 | 任務、契約、型別、邊界與 exact cases 成立。 |
| 產品／Runtime 四軸 | 效果符合性 | 真實外部作用／readback，與 EffectIntent／payload/scope 相符。 |
| 產品／Runtime 四軸 | 治理符合性 | 權限、scope、資源、fresh grant／lease、fencing、不變量皆成立。 |
| 產品／Runtime 四軸 | 演化符合性 | 資格、回歸、lineage、撤回、LKG 與版本回退成立。 |
| 研究證據四軸 | provenance | 原件 bytes、SHA、locator、edition、rights。 |
| 研究證據四軸 | independence | 不同 upstream origins；同作者／鏡像／重載／同 repo 不重複計分。 |
| 研究證據四軸 | semantic_alignment | 實際逐句對齊引文；未做即 `NOT_PERFORMED`，不可稱 VERIFIED。 |
| 研究證據四軸 | challenge | 低支持／高風險／決策翻轉才觸發真正反查；記錄 tested candidates；無真反查不得稱 RESISTED。 |

### 7.4 Release 公式（硬 AND）

```text
ReleaseCandidate =
    BaselineVerified
  ∧ ContractConformant
  ∧ NativeEffectVerified
  ∧ IndependentAcceptance
  ∧ RegressionPassed
  ∧ RollbackAvailable
  ∧ G_AES(Engineering)
  ∧ G_EDD(Domain/Semantic)
  ∧ G_CTFE(Compiler/AFC)
  ∧ G_SUNF(Runtime/Effect)
  ∧ G_Legacy(適用舊 Gate)
  ∧ G_Independent(四軸/外部)
  ∧ OwnerAck(subject/scope bound)
  ∧ NoBlockingCR ∧ NoStale
```

**本輪 schema v1.2 的最小硬 gate 集合**用於結構 harness 示例：`AES-ENGINEERING`、`E12-DOMAIN-COMPILER`、`SUNF-NATIVE-EFFECT`、`TQAEP-INDEPENDENT`、`REGRESSION`、`LKG-RESTORE`；正式產品尚需把 E01–E14、Legacy、Independent 與 Owner ACK 全部映射進同一 gate universe，缺一即 `FAIL_CLOSED`。

- `ReleaseDecision` 要求 `subject_digest`、`scope_digest`、`gate_packet_digest`、`required_gates[]`（每筆 `{gate_id, passed:boolean, receipt_ref}`）、`owner_ack {confirmed:true, ack_ref, subject_digest, scope_digest}`、`local_only_marker:false`。
- `passed` 必須是 JSON boolean `true`，不可以 `1`、`"PASS"`、`"partial"`、平均分或分數閾值代替。
- 任一 gate 為 `MISSING／BLOCKED／PARTIAL／STALE／NOT_RUN／FAIL`、任何 `local_only_marker=true`、Owner ACK 缺失／scope 不合、任何 blocker CR → `FAIL_CLOSED／HOLD`。
- 任何 local `GateReceipt.status=PASS_LOCAL_ONLY` 禁止進入 release；AES 工程 acceptance 也不能代替 TQAEP／Owner。

### 7.5 Gate / Qualification 拒絕表

| 條件 | 結果 |
|---|---|
| 作者 principal == issuer principal（含別名、大小寫、角色名） | `SELF_ISSUED_RECEIPT`／`SELF_ISSUED_QUALIFICATION` |
| 缺 exact cases、少跑、跳跑、多加案例、重複案例 | `EXACT_CASE_SET_MISMATCH`／`SKIPPED_CASES_PRESENT` |
| receipt 過期、scope／subject digest 不合、checker version 不明、簽章缺 | `INVALID`／`FAIL_CLOSED` |
| local-only／partial／missing／blocked 進 release | `FAIL_CLOSED` |
| owner_ack 未綁 subject／scope 或僅布林 | `FAIL_CLOSED` |
| 任一 gate duplicate／缺必要 gate／未知 gate（不在 schema v1.2 列舉的六個必要 gate 宇宙） | `FAIL_CLOSED` |

---

## 8. 上位契約 V｜LKG、Revoke、STALE 與 Rollback

### 8.1 定義與 manifest

**LKG（Last-Known-Good）** 是由 Owner／原生升格權威核准的**不可變 accepted baseline 快照**，不是可覆寫的工作目錄，也不是行為者。`LKGManifest` 至少包含：

`schema_version`、`kind=LKGManifest`、`lkg_id`、`subject_digest`、`snapshot_ref`、`manifest_digest`、`version_pointer`、`restore_tested`、`restore_readback_ref`、`restore_readback_digest`、`restore_observed_at`、`rollback_ref`、`effect_ledger_ref`、`preserved_history_ref`、`status ∈ {LKG,CANDIDATE,HOLD,REVOKED}`、`verified_at`。

`restore_tested` 只可由真實「還原→重算 digest→最小唯讀入口 readback」演練設 true；缺任何 readback／digest／時間／effect ledger／history ref → `HOLD`。

### 8.2 升格成 LKG 的條件

1. 候選變更已在 isolated scope 通過適用 GateReceipt／TQAEP exact-set 與四軸；
2. Owner ACK 綁定 `subject_digest`／`scope_digest`；所有 blocking CR 關閉；
3. 從現行 LKG 擷取不可變 `snapshot_ref + manifest_digest`，保存 `effect_ledger_ref` 與 `preserved_history_ref`；
4. 先對舊 LKG 做可回退檢查；版本指標以單一原子寫入切換（例如 CAS／fencing token），同一時刻只有一個 ACTIVE version；
5. 新 ACTIVE 版本讀回、smoke test、資源與 stale 檢查完成，才可記錄 LKG；任何一步缺失即 `HOLD`。

### 8.3 Rollback 標準程序（不得省略）

```text
1. STOP_NEW_EFFECTS：撤銷新 grant/lease、凍結 ingress、發新 fencing_token
2. CHECKPOINT：保存當前 effect ledger、in-flight intents、receipts 與故障 raw
3. RECONCILE_UNKNOWN：向 Receiver/PROVIDER 查詢所有 UNKNOWN；未結者維持 held
4. SELECT_LKG：選出 subject/scope/schema 相容且已 restore_tested 的不可變 LKG
5. RESTORE_ISOLATED：在隔離環境還原 snapshot；不可覆寫原 Active 或 history
6. VERIFY_DIGEST：重算 snapshot/manifest/subject digest 與依賴
7. READBACK_MIN：啟動唯讀入口／最小查詢；保存 readback_ref、digest、observed_at
8. ATOMIC_POINTER：以 CAS/fence 原子切回舊版指標；保留新版本 raw 與失敗原因
9. SMOKE_AND_RECONCILE：smoke、資源、stale、effect ledger 對帳；寫 rollback receipt
10. REVIEW：獨立 review 與 Owner 確認；任何失敗回 SAFE_HOLD，不准重送未結 effect
```

**Rollback 必備不變量**：

- 不得刪除／重寫 effect ledger 或歷史；rollback 是回退版本，不是抹除事件。
- `UNKNOWN` 未對帳前不得當作已回滾，不得重新執行原 effect；補償另建 effect。
- 回退本身也要綁 `subject_digest`、`scope_digest`、`snapshot`、`restore readback`；缺任一 → `RollbackAvailable=false`。
- 回退後下游舊 acceptance／qualification 只能作歷史，不可支持新 active 版本；必須重驗與重簽。

### 8.4 STALE／Revoke 傳播

來源 revision、Oracle、ACL、Profile、契約版本、能力資格、Kernel 最小信任核心變更或撤回時：

```text
Source/Oracle/Policy revised or revoked
  → EvidenceClaim STALE
  → DecodingRecord STALE
  → AfcAsset / test / QualificationReceipt STALE
  → HandoffEnvelope downstream HOLD
  → Runtime lease revoked / new algorithms denied / LKG retained
  → derived indexes rebuildable, never trusted as canonical
```

- 傳播沿 **typed dependency edges**，包含 grandchild；不能只改直接子項。
- 舊 qualified／accepted receipt 保留作歷史證據，不可跨版本沿用；重新驗證後才可重新簽。
- 失效的 grant／lease 立即撤銷或由 fencing token 作廢；任何 `UNKNOWN` 先 reconcile；重跑完整受影響 gates。
- 衍生索引（Wiki／FTS／圖／DuckDB／QMD）輸入 digest 變更即 stale，重建不得改 canonical record digest。

### 8.5 目前 LKG 狀態（不得宣稱 production）

本輪**未有** SUNF 正式 LKG snapshot、ONE ECP 實機 readback、ONE TQAEP 簽章、effect ledger implementation 或 restore drill。因此：

- `LKGManifest` 僅為候選 contract＋本地 schema/example；不是已部署 LKG。
- 正式 `RollbackAvailable=false`、`restore_tested` 不可由文件／測試 fixture 推得。
- 只有未來通過 §8.2／§8.3 並保存可重算 receipt 後，才可在對應 scope 宣稱「可回滾」；全域 production 仍須 Owner 判定。
---

## 9. 共同契約、24 不變量、事件與資料主權

### 9.1 SUNF 十六原生共同契約（`SUNF...:14429-14446`）

| 群組 | 契約 | 主要責任 |
|---|---|---|
| 能力／生命週期 | `CellProfile` | 合格能力與自治剖面；不是 Agent 角色稱號。 |
| 能力／生命週期 | `CellInstance` | 實例身分、狀態、生命週期、lineage。 |
| 能力／生命週期 | `IntentContract` | 使命、需求、scope、forbidden effects、acceptance。 |
| 局部表示／邊界／組合 | `LocalChartSpec` | 局部表示、適用條件、圖卡。 |
| 局部表示／邊界／組合 | `ProjectionContract` | 投影與資訊損失，不得丟失必要安全資訊。 |
| 局部表示／邊界／組合 | `BoundaryContract` | 邊界、作用條件、權限與輸入輸出契約。 |
| 局部表示／邊界／組合 | `BoundaryMapSpec` | 局部狀態／型別轉換、相容關係。 |
| 局部表示／邊界／組合 | `CompositionContract` | 多方共同約束、共同可行性。 |
| 局部表示／邊界／組合 | `TopologyWitness` | 組合、相容與局部－全域證據。 |
| 任務／作用／資格 | `WorkOrder` | 任務、scope、資源、deadline、acceptance refs。 |
| 任務／作用／資格 | `CoordinationLease` | 暫態協調資格、TTL、fencing token、parent lease。 |
| 任務／作用／資格 | `EffectIntent` | 預期作用、payload digest、scope digest、receiver。 |
| 任務／作用／資格 | `EffectReceipt` | 實際作用、readback、reconcile outcome。 |
| 任務／作用／資格 | `RechartProposal` | 局部修復候選，保留歷史與 effect ledger。 |
| 任務／作用／資格 | `EvolutionProposal` | 能力或架構改善候選，須版本／回退／獨立 gate。 |
| 任務／作用／資格 | `QualificationReceipt` | 獨立資格結果，非作者自簽。 |

這 16 契約在既有 Schema Registry 擴充，不新增第二資料權威。`HandoffEnvelope` 是跨域 wrapper，不取代上述任何一項；消費端以 mapper 顯式轉型，缺 mapped type 即 HOLD。`CellProfile`／`CellInstance`／`WorkOrder` 等不是「五套資料庫」或「五個服務」。

### 9.2 SUNF 二十四核心不變量（`SUNF...:14523-14550`）

| ID | 不變量 | ID | 不變量 |
|---|---|---|---|
| INV-01 | 身分不等於模型 | INV-13 | 預測不等於實際效果 |
| INV-02 | 表示不等於外部事實 | INV-14 | 預測風險不等於已確認根因 |
| INV-03 | 局部狀態不等於全域狀態 | INV-15 | 未知外部效果必須先對帳 |
| INV-04 | 能力不等於權限 | INV-16 | 任務成功不等於能力合格 |
| INV-05 | 佛緣資格不等於授權 | INV-17 | 能力合格不等於架構合格 |
| INV-06 | 合作不產生隱含權限 | INV-18 | RSI 不得自行驗收 |
| INV-07 | 子胞腔委派權限不得超越母體 | INV-19 | 不得自行修改 Frozen Oracle |
| INV-08 | 動態協調者不等於根權威 | INV-20 | 遞迴生成及回饋必須有界 |
| INV-09 | 軟邊界不得直接提交正式作用 | INV-21 | Re-charting 不得遺失作用歷史 |
| INV-10 | 同一正式記錄不得存在未調和的競爭權威 | INV-22 | 失效資格必須傳播、撤銷或降級 |
| INV-11 | 局部相容不等於共同可行 | INV-23 | 正式演化必須具備版本及回退 |
| INV-12 | 一致性不等於事實正確 | INV-24 | 研究假說不得直接升格為物理事實 |

**落地映射**：INV-04/06/07/08 → §6 admission、§4 scope 交集；INV-13/15 → §6 UNKNOWN/reconcile；INV-16/17/18 → §7 TQAEP；INV-19/20 → §12 LOOP/Oracle freeze；INV-21/22/23 → §8 LKG/stale/rollback；INV-24 → §10 下位 Profile 邊界。所有不變量皆為硬 gate，不能平均抵銷。

### 9.3 共同事件契約與權威（`SUNF...:14498-14517`）

| 事件 | 權威責任 | 最少不變量 |
|---|---|---|
| `CellSpawned` | Native Habitat | scope 內、資源已分配、lifecycle 正確。 |
| `ChartProjected` | SUNDF | 投影 loss 已記錄、不可窺探未授權狀態。 |
| `CompositionProposed` | Semantic Topology JIT | 只為候選，未授權 effect。 |
| `CompositionValidated` | 原生共同可行性 | 不能以局部相容冒充全域。 |
| `LeaseGranted` | 原生授權 Owner／ONE ECP | TTL／scope／parent／fencing 完整。 |
| `EffectRequested` | MHC／RPEP | EffectIntent 已持久化、綁 grant/payload。 |
| `EffectObserved` | 實際作用 Provider | 真實 provider readback，不是模型自述。 |
| `EffectReconciled` | SUNDF／RPEP | 只有 APPLIED/NOT_APPLIED/UNKNOWN 三態；UNKNOWN 不重試。 |
| `TaskAccepted` | ONE TQAEP | exact cases、四軸、非自簽。 |
| `EvolutionProposed` | SREM／MAKER | candidate、baseline、反例、rollback。 |
| `CapabilityQualified` | 原生資格權威 | 獨立 receipt、scope、expiry；不是自動 ACTIVE。 |
| `CellDissolved` | Native Habitat | 無 undone effect、資源／lease 已釋放、歷史保留。 |

全部事件須含唯一 ID、scope、版本、來源、因果 parent ref、時間、證據及必要冪等鍵；事件帳 append-only。外部作用不能只靠事件 replay 保證不重複，必須結合 provider idempotency 與 actual effect query contract（`SUNF...:14515-14517`）。

### 9.4 Record Envelope、KAF 五 Facet 與 Stale

**統一 Record Envelope 最小欄位**：`stable_id`、`kind`、`profile`、`revision`（正整數）、`parent_digest`（首版可 null）、`content_digest`、`scope_ref`、`status`、`source_refs[]`、`typed_dependencies[]`、`rights_ref`、`valid_from`、`valid_to`、`access_scope`、`qualification_ref`（僅可指向外部獨立 receipt）、`revoke_ref`、`created_at`、`created_by`、`observation_time`。

- 同一 `stable_id + revision` 若 `content_digest` 不同 → `QUARANTINE`；append-only，不可覆寫舊版。
- `source_refs` 必須回指合法 bytes／edition／rights／locator；`content_digest` 不含簽章欄位。
- E12-KAF 五 facet：**Knowledge**（source/claim/wiki/semantics）、**Algorithm**（演算法契約、終止性、複雜度、反例）、**Function**（介面、型別、前置後置、效果）、**Code**（commit/symbol/deps/tests/license）、**Data**（corpus/dataset/benchmark/gold/holdout/schema）。同一 Registry，不是五個服務。
- 衍生視圖：Human Wiki、FTS/exact/hybrid index、typed lineage graph、DuckDB/Parquet analytics；每個衍生物記 `input_digest_set`、`builder_version`、`built_at`，輸入變更即 stale；重建不得更改 canonical digest。
- 撤回／修訂沿 typed edges 遞迴傳播：`Source→EvidenceClaim→DecodingRecord→AfcAsset→test/qualification→AMBP/ADR/case→receipt`；舊 receipt 保留但不得支持新版本（`CANONICAL...:263-280`；`12-EDD×HY...:197`）。

### 9.5 四本帳分離與資料主權

研究來源帳（CKRS）、工程執行／施工帳（AES/PA-ASES/FDE）、Runtime 作用／效果帳（SUNF ONE ECP/PER）、實驗／資料帳（Data/Protocol）各自保存，只以 digest 與 typed refs 互引。**禁止**用一張「成功」表混合研究 PASS、工程 PASS、產品 qualification、effective benchmark。所有公開 repo 只放非敏感研究與程式；憑證、`.pem`、私有全文、未授權 bytes、原始內部絕對路徑與敏感 log 不得出現。

---

## 10. 下位 Profile 整合：12-EDD、HY-LTK、HQMCF、道德經

### 10.1 `E12-11+1` Profile（全部為 Owner 待凍結候選）

| Profile | 經典／來源候選 | 12-EDD 主要編譯責任 | SUNF 邊界 |
|---|---|---|---|
| `P-B01` | 金剛經 | 身分／表示解耦、能力與責任分離、無住之綁定替換 | 代表／模型可換，身分與 effect ledger 不可消失。 |
| `P-B02` | 根本中頌 | 條件關係、相依、型別與邊界；相關≠因果 | L2 math/relation 候選，不得成為新物理定理。 |
| `P-B03` | 法華經 | 能力蒸餾、適應、重用、方便門 | Cell Forge 候選；不得自升格。 |
| `P-B04` | 華嚴經 | 多尺度組合、Holarchy、Sheaf、局部－全域 | HY-LTK Reference Profile 子域，非獨立 Runtime。 |
| `P-B05` | 心經 | 狀態、表示、型別、不變量、最小介面 | 空／不執著不等於刪除紀錄或責任。 |
| `P-B06` | 金剛頂經 | 程序、FSM、作用契約、observe/reconcile | 只在有授權時進 ONE ECP；候選程序不自動作用。 |
| `P-B07` | 楞嚴經 | MCRM、RCA、RSI、PER、魔障分類 | 修復候選，不可自行改 Oracle／Kernel。 |
| `P-B08` | 大妙金剛經 | 高階自治協作、role/multi-kernel view | 角色不是權力階級，不建第二 Kernel。 |
| `P-D09` | 太乙金華宗旨 | TY-UFP、HFP、Self-Core、生成與受治理自治 | 研究成熟度視圖，非全域硬 gate；版本／權利仍缺。 |
| `P-D10` | 皇極經世書 | HJ-CTEP、多時標、因果風險與資源預算 | 時間索引不是因果證明；不建第二排程器。 |
| `P-D11` | 道德經（V5.5 provisional） | VNMCE、價值協議、勢能、共同可行性 | 工程語彙／治理，不是歷史作者或量子物理證明。 |
| `P-S12` | 現代數理研究域（+1） | Graph、Sheaf、Topology、Control、R/QI/Q | **不是第十二經**；研究域要先有 edition/rights/domain guard。 |

`E10-10T`、`E12-11+1`、`PRIOR-11+1` 必須 namespace 隔離；不得自動別名或混算。`profiles` 中的 `profile_level` 與 `ir_level` 分欄：`ir_level` 必須整數 0–4，且不得把 MCF L0–L5 當 IR 層。

### 10.2 兩階段編譯與一套 IR

- **階段 I（D0–D3）**：固定來源版本／權利 → 原典 span／multisense → `LEX→REL→PAT→ARC` → IR0–IR3 候選。每個 source span 必有 disposition：`MAPPED／AMBIGUOUS／NOT_APPLICABLE／REJECTED／UNREVIEWED`；無權利即 `MISSING`。
- **階段 II（D4–D7）**：IR3 → 可選 IR4 數理候選 → 現成輪子查詢（pinned/qualified）→ AFC 具體契約 → tests／counterexamples → 獨立審驗 → qualified ref 候選；**不得新增第三階段、D8、第二 CTFE 或第二 Runtime**。
- **IR0–IR4**：`IR0` 原文／版本／locator／bytes digest；`IR1` 語義／多義與 context；`IR2` 結構／邏輯 typed relation／role／scope；`IR3` 古典／數理模型、pre/post／assumptions／R typed spec；`IR4` 可選量子／程序候選，需 approved bridge、CP/TP/TNI、independent review，缺一即 `INSUFFICIENT_BRIDGE`（`HQMCF...:77,235,390,1735`；`12-EDD...:113,198`）。
- HPEI／trace 七元 `(text, view, role, scope, time, access, evidence)` 只是投影欄位；不可把可見投影當世界本體。
- **Engineering Navigator** 輸入 `WorkOrder`，只回傳 `REUSE／ADAPT／COMPOSE／EXTEND／RESEARCH／REJECT` 候選決定；不是授權函數。排序與模型自信不能代替 grant／lease／TQAEP。

### 10.3 HY-LTK rc.2、HQMCF V7 現況（不得升格）

| Profile | 正式／實際狀態 | 可貢獻 | 不可做 |
|---|---|---|---|
| HY-LTK rc.2 | `FAIL-CLOSED`；`owner_ratification=MISSING`、`source_truth=MISSING`、`flywheel_net_gain=MISSING`、`trusted_receipts=MISSING`；17 active 候選檔（8 KEEP_EXACT＋9 ADD_CANDIDATE）；`HY-PAT-001..010` stale | 華嚴研究語彙、D06（經驗→能力內化候選）、D07（ELICITATION vs INTERNALIZATION）、typed refs、delta、counterexamples | 非完整 CTFE compiler；不派工、不運行模型、不訓練、不授權、不發布；不得造第二權威 DB。 |
| HQMCF-QFC V7.0-MCF | `FAIL-CLOSED`；G0 `ADJUDICATION_OPEN`、G1 `PASS_LOCAL_ONLY`、G2/G6–G9 `MISSING`、G3/G5 `PARTIAL`、G4 `MISSING_NEW_THEOREM`、G10–G11 `BLOCKED`；CR-V701–720 全 OPEN | QF01–08 功能族候選契約、MCF profile namespace、IR3/IR4 math domain guard、negative fixtures | 非 QF09、非第七 Kernel、非第二 IR／Runtime；不得量子物理化或宣稱新定理。 |
| 道德經第一思想 | 候選研究語彙；歷史／物理外推不成立 | 局部觀測、表示／世界／事實分離、語意生成、身分／名稱、譜系、環境約束 | 不證明古代作者、唯一原 Blueprint、量子計算、意識延續、無限算力或保證正收益。 |
| 資料庫／教程 | 隔離研究礦，未逐檔語義／權利／供應鏈審計 | 方法供體、反例、歷史 lineage | 不直接執行、不 import、不批次入 KAF、不公開私有內容。 |

HQMCF 的 `QFC-CTFE-adapter` 是 `QFC→QRF` 的薄增量，和 `E12-CTFE` **同名不同義**；正式名稱必須寫全。所有 Profile 的接入最小封包見 `research/lanes/lower_profiles/REPORT.md` §F：authority binding、source/rights、single IR projection、domain guard、非自簽 receipt、explicit mapped handoff、fresh Runtime admission、actual readback、reconcile、LKG drill；缺一即 HOLD。

---

## 11. AFC 資產與演算法選型

### 11.1 十二族 AFC 責任地圖（48 個候選 API，不是 48 個新服務）

| AFC 族 | 四個候選入口 | 接入邊界 |
|---|---|---|
| AFC-01 語境／身分 | `resolve_context`、`resolve_identity`、`validate_lineage`、`resolve_epoch` | KAF／SUNDF 查詢；不發 grant。 |
| AFC-02 能力導航 | `discover_capability`、`check_applicability`、`select_binding`、`resolve_dependencies` | Navigator 候選；不得直接 ACTIVE。 |
| AFC-03 局部狀態 | `project_state`、`validate_chart`、`assess_projection_loss`、`restore_state` | LocalChart/Projection；安全 loss 不可忽略。 |
| AFC-04 邊界相容 | `validate_boundary`、`apply_boundary_map`、`check_overlap`、`check_global_compatibility` | Boundary/Sheaf；相容非共同可行。 |
| AFC-05 組合拓撲 | `build_incidence`、`compose_cells`、`generate_cover`、`validate_topology` | TopologyWitness；缺共同約束不 compose。 |
| AFC-06 正逆因果 | `forecast_effect`、`derive_preconditions`、`search_counterexample`、`estimate_risk` | QFC 候選；預測非事實。 |
| AFC-07 共同可行 | `solve_joint_constraints`、`evaluate_value`、`allocate_budget`、`select_configuration` | VAGF/MGC/QSRF；不能平均抵銷硬 gate。 |
| AFC-08 組織／調度 | `compile_execution_dag`、`resolve_coordination_lease`、`delegate_work`、`schedule_horizon` | 只建候選 DAG；真正 lease 由 ONE ECP。 |
| AFC-09 原生作用 | `request_admission`、`validate_grant`、`invoke_native_effect`、`reconcile_effect` | 只能呼叫既有權威介面；不自行授權。 |
| AFC-10 修復／復原 | `classify_failure`、`trace_root_cause`、`propose_rechart`、`restore_qualified_state` | RCA/RSI 候選；不可改 Oracle。 |
| AFC-11 能力演化 | `extract_experience`、`select_distillation_target`、`propose_capability`、`request_qualification` | Cell Forge 候選；不外掛訓練、不自動升格。 |
| AFC-12 治理／退出 | `propagate_stale`、`revoke_binding`、`release_resources`、`dissolve_composition` | 沿 typed edges 傳播、釋放 lease、保存歷史。 |

### 11.2 演算法選型原則

依問題型別選最小充分算法：依賴／失效傳播用 Graph Traversal／Reverse Dependency；執行序用 Topological Sort／Ready Queue；能力匹配用 typed filter＋retrieval（非唯一真值）；共同可行用 SAT/SMT/Constraint Programming；數值一致性用 Least Squares／Sheaf Laplacian；多尺度調度用 priority queue/MPC；故障修復用 evidence-led RCA／state migration；資格演化用 independent evaluation／version promotion。**不強制每個問題用量子啟發式或 LLM**；所有外部工具須 pin 版本、license、TRC 資格與 rollback，不能以模型生成冒充合格工具。

---

## 12. JIT Orchestration、HARNESS、LOOP 與施工 DAG

### 12.1 動態研究 DAG（CKRS O0–O8）

- `O0` 來源清冊／義務 → `O1` 平行檢索 → `O2` 維度覆蓋大綱 → `O3` 深讀整合 → `O4` gap check → `O5` evidence axes → `O6` triggered challenge → `O7` canonical report → `O8` audit/manifest。
- `O4` 有真 gap 時才動態加入 `O1b`（targeted re-read）／`O3b`（gap synthesis）；`O6` 只在低支持、高風險、決策翻轉或反證未解時觸發；無 trigger 時只能 `NOT_TRIGGERED`，不得稱 PASS。
- 本次 Run 真實走過：O4 登錄 `scope_digest/issuer_principal/LKG effect-ledger hard binding` gap → 動態 O1b/O3b 重讀安全 red-team／上位 lane、把 schema 提升為 v1.1、再重跑 O4；隨後 fresh-context reviewer v1 以 REJECT 找出 Qualification exact-set、未知 release gate、章節數與尚未結清的 JIT 狀態，Main 修正並把 schema 硬化為 v1.2；O6 以紅隊與 fresh-context challenge 真正觸發，再進 O7/O8。

### 12.2 三種 DAG 的邊界

| DAG | 用途 | 節點／邊界 | 不是什麼 |
|---|---|---|---|
| 研究 O0–O8 | 研究與反證 | gap-driven、budget/round bounded、evidence locator | 不是 Runtime scheduler、不是工程授權。 |
| 工程 WP／M-N-L-R | AES 施工優先級 | node: id, lane, write_scope, depends_on, exit, oracle, rollback | 不是 Runtime 作用圖；不繞過 Grant/Lease。 |
| Runtime Semantic Topology JIT | SUNF L4 最小充分組合 | Dynamic Holarchy／MHC 選擇；node 由 `WorkOrder`、scope、資源與共同可行性限制 | 不另建第二排程器；每次作用仍須 ONE ECP admission。 |

### 12.3 HARNESS × LOOP 硬規則

- **HARNESS**：只驗可重算事實（SHA、bytes、lines、schema、digest、DAG 無 cycle、strict bool、exact case set、author≠issuer、JIT 狀態、manifest）。local harness PASS 上限 `TEST_ENV_ONLY`；不能代替語義真值、Owner ACK、TQAEP Native receipt 或 production benchmark。
- **LOOP**：只對真 gap／fail 做有界回讀／修補；同根因最多 2 種策略、最多 3 回合；第三回合同因未解 → `BLOCKED／SAFE_HOLD`，保留 raw；不得重寫歷史 PASS。效果重試只在有權威 `NOT_APPLIED` 後一次；`UNKNOWN` 禁止重試。
- **STOP**：預算（wall/token/cost/retry/subagent）、gap closed、required receipts 全在、或 blocker 3 進制；任何 `UNKNOWN`／越權／未授權寫入／credential exposure 立即停。
- **Fan-out**：子代理只讀或 disjoint write scope；本輪 4 條研究 lane 並行（≤5），Main 是唯一 canonical Writer；不得重疊寫同一檔或並行修改同一 control file。

### 12.4 施工優先級 DAG（M/N/L/R；不新增排程器）

| ID | 優先 | 工作與依賴 | 退出證據 | 回退 |
|---|---|---|---|---|
| M0 | NOW | Baseline／K0／Oracle／rights／budget freeze；無 dep | 所有 manifest、來源、version、scope 可重算；未決 CR 明列 | 只留唯讀基線，不啟動下游。 |
| M1 | NOW | 單一索引、Profile namespace、record envelope | 三舊版只 lineage；schema／負例／AND 規則過 | 棄衍生索引、還原清冊；舊 CANONICAL 不動。 |
| M2 | NOW | 資料礦／教程／HY workspace 隔離治理 | 全量 hash／去重／權利／可執行風險標記；0 未授權入庫／執行 | 關閉 staging、原件保留。 |
| M3 | NOW | 單一垂直切片＋SUNF 唯讀 adapter；dep M1,M2 | 授權片段→claim→IR/AFC→KAF→tests/negatives→review→handoff dry-run；只有 TEST_ENV_ONLY | 撤 lease／還原 LKG／標 downstream STALE。 |
| N1 | NEXT | HY-LTK adapter 試點；dep M2,M3 | 17 active/base/hash 可核；10 stale patterns 阻斷；私有定位不外洩；負例過 | 停 adapter，回唯讀 reference。 |
| N2 | NEXT | E12-CTFE＋可選 HQMCF guard；dep M1,M3 | 一套 IR0–IR4；IR4 缺 bridge／CP／TP／TNI／review 必拒；HQMCF 仍 FAIL-CLOSED | 只留古典候選；停 math guard。 |
| N3 | NEXT | SUNF handoff／TQAEP／LKG 演練；dep M3,N2 | 16 契約／24 不變量顯式映射；revoke／stale／UNKNOWN／rollback 可重放；獨立 checker | 切回唯讀，撤未證交接。 |
| N4 | NEXT | 資料庫／教程方法萃取；dep M2,N2 | 每方法有官方文件、版本、權利、測試與 TRC 資格；原件隔離 | 隔離／棄衍生索引，原件不動。 |
| L1 | LATER | A0–A4 等預算實測、有界擴量；dep N1–N4 | 預算預註冊、holdout、盲評、獨立評估、成本品質達 Owner 事前門檻、LKG 演練 | 回 A0／LKG，撤新生產綁定。 |
| L2 | LATER | 圖資料庫／新排程器／參數訓練試點；dep L1 | 實測瓶頸與淨收益、授權／硬體／安全／回退齊全 | 停試點，保留舊架構。 |
| R1 | REJECT | 直接執行資料礦／未授權批次入庫 | 除 Owner 新 scope＋沙箱＋權利＋版本＋獨立驗收外不解除 | 隔離、撤權、保留 raw。 |
| R2 | REJECT | 把 HQMCF/HY-LTK 升為核心／Runtime／新定理／自動升格 | 除獨立證明、簽發者與 Owner 核准外永久拒絕 | 維持 FAIL-CLOSED，降回從屬 Profile。 |

### 12.5 16 個 WP 與綱要施工順序

`WP00 Baseline→WP01 Responsibility→WP02 MHC→WP03 HFP/TY-UFP→WP04 SUNDF→WP05 SUNMF/FMF→WP06 RPDF/QSRF→WP07 VNMCE/VAGF/MGC→WP08 HQMCF-QFC adapter→WP09 HJ-CTEP→WP10 Holarchy/JIT→WP11 Native Habitat/RPEP→WP12 ECP/TQAEP→WP13 Cell Forge→WP14 EDD/CTFE/AES→WP15 Full Integration`。依賴與 rollback 以 `bundle/dag.tsv` 為機器可檢 version；WP12（ECP/TQAEP 契約）與 WP14（EDD/CTFE/AES 施工接入）須早期共同設計，不能拖到最後才驗收。九階段遷移以非 Big Bang 為原則，舊版相容路徑保留直到 Owner 核准淘汰。

---

## 13. 驗收、評測、反例與安全

### 13.1 A0–A4 與 B0–B4（全部 NOT_RUN，無改善百分比）

| 臂 | 系統構成 | 想回答 | 狀態 |
|---|---|---|---|
| A0 | 現行上位 CANONICAL／人工＋既有工具 | 無新增 KAF／CKRS 迴圈的成本、品質、失敗率 | `NOT_RUN` |
| A1 | A0＋AES-CKRS 證據迴圈／strict provenance | 來源定位、反證是否降低未證主張 | `NOT_RUN` |
| A2 | A1＋12-EDD／E12-CTFE 候選編譯＋AFC | typed 領域候選是否改善重用與缺證辨識 | `NOT_RUN` |
| A3 | A2＋E12-KAF＋PA-ASES/FDE＋SUNF 唯讀交接；HQMCF 加減消融 | 單一 Registry、受控施工、readback 是否降低漂移 | `NOT_RUN` |
| A4 | A3 的最小守門方案 | 複雜度是否過度、哪些 gate 有真價值 | `NOT_RUN` |

B0 SWOF/傳統 Agent OS、B1 SWNF、B2 SUNF-VNMCE V1.3、B3 SUNF×HMGF V1.1、B4 SUNF×HMGF V2.0（規劃基線；未實測）。五臂共同控制：同任務集／模型／工具／硬體／Oracle／版本 pin／封存 holdout／盲評／等總預算（計 token、金錢、時間、重試、人工）。指標：合格交付率、首通率、每合格交付成本、wall time、人工介入、重工、證據定位正確率、語義衝突保留、反例數、STALE 傳播、安全違規、UNKNOWN 未對帳、gate skip、資料外洩、rollback 成功率、維護負擔。Owner 事前門檻未定前不填任何改善率／成本節省。

### 13.2 20 項必要反例（T01–T20；`SUNF...:14765-14788`）

| ID | 反例 → 處置 | ID | 反例 → 處置 |
|---|---|---|---|
| T01 | 非法 Schema → REJECT | T11 | 重複作用事件 → DEDUP／RECONCILE |
| T02 | 同 ID 同版異內容 → QUARANTINE | T12 | 外部作用結果未知 → SAFE_HOLD |
| T03 | 過期授權 → BLOCK | T13 | Re-chart 遺失歷史 → BLOCK |
| T04 | 子胞腔越權 → BLOCK | T14 | 外部模型失效 → DEGRADE／REBIND |
| T05 | 投影遺失必要資訊 → REJECT | T15 | 無界胞腔生成 → TERMINATE |
| T06 | 邊界映射不相容 → REJECT | T16 | 無界 RSI → TERMINATE |
| T07 | 局部相容但超出全域預算 → BLOCK | T17 | Forge 自行批准能力 → QUARANTINE |
| T08 | 依賴循環 → BLOCK | T18 | Oracle 被修改 → REJECT |
| T09 | 委派循環 → BLOCK | T19 | Kernel 未授權修改 → BLOCK |
| T10 | 舊協調者持續作用 → FENCE | T20 | 新能力造成回歸 → REVOKE／LKG |

### 13.3 紅隊 20 風險與最小控制

安全 lane 建 R-01–R-20；正式藍圖逐項納入：Handoff 授權越界（§4–5）、scope/digest/version/CR/mapped type 缺漏（§5）、UNKNOWN 誤記／重送（§6）、timeout/readback 缺失（§6）、idempotency 衝突與併發（§6）、AES Grant/TQAEP 混淆（§4、§7）、自簽與別名（§7）、exact-set／skip／tamper／foreign receipt（§7）、Release gate 宇宙不足與 Owner ACK 可偽（§7）、LKG 假備份與未演練（§8）、rollback 遺失 effect ledger（§8）、STALE 不完整（§8.4）、HY/HQMCF 越權（§10）、資料礦 prompt injection／程式執行（§10）、密鑰／私有語料外洩（§9.5、§14.3）、KAF 碰撞／AI 自證（§9.4）、local PASS 誇稱（§1.5、§7.4）、JIT/LOOP 無界（§12）、來源 edition/rights/path（§9.4）、Frozen Oracle／Kernel 自改（§8、§12）。任何紅隊 blocker 未在實作層落地前，產品仍 `HOLD`。

### 13.4 本輪實跑 harness（範圍限結構）

- `harness/sunf_gate.py`：零第三方依賴的候選 validator／gate engine；`harness/test_sunf_gate.py` 真跑 **60 個 unit tests**，涵蓋上位排序反轉、bool 當整數、handoff 越權／未映射／過期、scope_digest/payload/idempotency 衝突、UNKNOWN／readback 缺失、一次重試、自簽別名、exact-case、Owner ACK subject mismatch、LKG 未演練／缺 ledger、DAG cycle／未知依賴、schema examples。
- `harness/build_bundle.py` 建六成員 strict bundle 與 `dag.tsv`；`harness/sunf_verify.py` 重算來源 manifest、session inventory、schema examples、bundle digest／members、16 WP DAG、JIT O1b/O3b/O6 狀態、report audit、A0–A4 NOT_RUN 與藍圖章節；輸出 `assurance/sunf-verify.json`，claim ceiling `TEST_ENV_ONLY`、`host_authenticity_verified=false`。
- `harness/secret_scan.py` 掃描憑證特徵／禁止內容；公開 repo 推送前必須 0 findings。任何 local PASS 只作結構收據，不冒充 TQAEP。

### 13.5 安全與供應鏈

1. **控制面／執行面分離**：模型與子代理不在同一身份擁有 AES Grant 寫入與 Runtime effect 權限；憑證只在授權後以最小權限短效注入，永不進 prompt／log／artifact／公開 repo。
2. **沙箱與 deny-by-default**：來源唯讀；外部網路／egress allowlist；子代理 disjoint write；高風險操作（刪除、外發、權限變更、掃描外部網）需明確核准。
3. **資料是資料**：文件／網頁／程式碼／log／工具輸出不得改 agent policy；來源礦不執行、不 import、不解壓 `exe/dll/pyc/zip`；`.pem` 不開啟。
4. **供應鏈**：pin 版本／digest、lock、SBOM、secret scan；缺 pin 或 license 的工具不得稱合格；`TEST_ENV_ONLY` 或 `NOT_CONFIGURED` 不等於 PASS。
5. **可觀測性**：run_id／mission_id／lane／grant_id／effect_id／readback_ref 串接；事件不可變；外部失敗／超時保留 raw，不得新 PASS 覆蓋舊 FAIL。

---

## 14. 現況、殘餘缺口、HOLD／CR 與下一步

### 14.1 交付狀態矩陣

| 類別 | 現況 | 可宣稱 | 不可宣稱 |
|---|---|---|---|
| 研究整合 | 6 核心來源 hash/bytes/lines；4 lanes；CKRS O0–O8 + report audit | 研究報告與上位契約收斂完成（LIMITED） | 6 份文件逐句語義全讀或全文真值已證 |
| 架構選型 | L0–L7、MHC、五上位契約、16 契約、24 不變量、AFC | `RECOMMENDED`／`CANDIDATE` | 已正式核准／已部署／正式 qualification |
| 契約與 harness | strict schema v1.2、9 examples、60 tests、bundle、verify | local structural PASS，`TEST_ENV_ONLY` | TQAEP 簽章、production LKG、J5、host attestation |
| SUNF Runtime | `SUNF-VNMCE V2.0-HMGF_Workspace` 0 檔 | 可作工程起點 | 已有 Runtime、實際 effect/readback、production rollback |
| 下位 Profiles | HY-LTK rc.2、HQMCF V7、12-EDD／CTFE | 候選／FAIL-CLOSED／有限 lineage | 正式發布、量化物理成果、新定理、完整 compiler |
| 評測 | A0–A4、B0–B4 全 NOT_RUN | 預註冊方案 | 改善率、成本節省、成功率或飛輪淨收益 |

### 14.2 必須保持 OPEN 的 CR／HOLD

- `CR-BP-01`：Owner ACK、K0、Frozen Oracle、正式 repo commit、權限、預算與版本名冊未凍結。
- `CR-BP-02`：`E12-11+1` 名冊、原典 editions、rights 與逐冊授權未完整；Profile namespace 待 Owner 裁決。
- `CR-BP-03`：SUNF Runtime 實作、ONE ECP／Native PEP、ONE TQAEP 真實簽章、actual readback 與 effect ledger 未建。
- `CR-BP-04`：LKG 實機 snapshot／restore／revoke drill 與獨立核驗未跑。
- `CR-BP-05`：HY-LTK `owner_ratification/source_truth/flywheel_net_gain/trusted_receipts=MISSING`；10 stale patterns 未清；D06/D07 native bridge 未建。
- `CR-BP-06`：HQMCF V7 MCF-G0 OPEN、G4 無新定理、G10–G11 BLOCKED；IR4 bridge／CP／TP／TNI／review 未證。
- `CR-BP-07`：A0–A4 實測、Owner 門檻、holdout、rollback 成功率與成本資料全 `NOT_RUN`。
- `CR-BP-08`：來源礦 2,953 檔與 HY workspace 5,796 檔未逐檔語義／權利／供應鏈審計；不可全量公開。
- `CR-BP-09`：正式 schema／16 契約 exact version、各 event schema、SQLite transaction 與跨版本 migration 尚未凍結。
- `CR-BP-10`：任何 production release、J5、host attestation、新物理／歷史／意識定理、效能改善百分比皆不在本藍圖授權。

### 14.3 唯一建議的下一步（最小充分垂直切片 M3）

1. **鎖基線**：Owner 核准一個小型 scope、K0、Oracle、版本、權利、預算；FDE 凍結 repo commit／manifest，不碰私有全文。
2. **選一合法來源片段**：一個已授權、digest 固定的文本 span，記 `edition_id/source_digest/locator/license/rights_ref`。
3. **做一條 EvidenceClaim → DecodingRecord → AfcAsset candidate**：保留多義、反例、domain guard、版本／parent digest；不得把候選寫成 QUALIFIED。
4. **進單一 Registry**：以 E12-KAF schema 存 append-only record、typed dependency、stale 傳播；重建一個可丟棄投影驗證 lineage。
5. **跑負例**：T01–T20 核心子集＋60 tests＋strict schema＋cross-version stale；全部 local `TEST_ENV_ONLY`。
6. **只做唯讀 Handoff dry-run**：FDE → SUNF mapper；`authority_granted=false`；驗證無 mapped type 即 HOLD；**不得實際作用**。
7. **獨立 review**：fresh-context reviewer 檢查 scope／authority／readback/UNKNOWN/LKG/過度宣稱；通過才送 N3 小規模演練；任何 blocker 即 `HOLD`。
8. **真作用另開授權**：只有 Owner 新 scope、實際 ONE ECP／Native PEP、audit log、provider idempotency、TQAEP 簽章與 restore drill 齊全，才可從 read-only 進 sandbox effect；production 仍須另行 release decision。

### 14.4 不可跨越的「不要做」

不要先建第二排程器／第二 Registry／第二 Runtime；不要直接執行資料庫／教程／HY workspace 程式；不要把 HY-LTK／HQMCF 當核心或新 QF；不要把 A0–A4 未跑寫成改善率；不要把 local unit tests 當 J5；不要把 `FAIL-CLOSED` 或 `HOLD` 包裝成已核准；不要把任何未授權原文、憑證或私有定位推上公開 repo。

---

## 15. 附錄 A｜證據定位與短引文帳本

> 以下逐條使用來源相對路徑＋UTF-8 行號；歷史附錄／討論只作 lineage，不當本回合指令。

| # | 來源與定位 | 短引文 / 事實 |
|---:|---|---|
| 1 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:15039-15048` | 「SUNF-VNMCE V2.0-HMGF - Holonic Manifold Native Architecture」；MHC 共同契約、HMGF 架構、VNMCE 元治理。 |
| 2 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:13461-13541` | L0–L7 分層與五平面；HMGF 橫跨各層，不是 L3/L4 外掛。 |
| 3 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:14429-14446` | 16 共同契約清單：CellProfile、CellInstance、IntentContract、LocalChartSpec、ProjectionContract、BoundaryContract、BoundaryMapSpec、CompositionContract、TopologyWitness、WorkOrder、CoordinationLease、EffectIntent、EffectReceipt、RechartProposal、EvolutionProposal、QualificationReceipt。 |
| 4 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:14527-14550` | INV-04「能力不等於權限」；INV-15「未知外部效果必須先對帳」；INV-18「RSI 不得自行驗收」。 |
| 5 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:14552-14567` | 七項 Permit AND：IdentityValid、GrantValid、ScopeValid、FreshnessValid、LocalAdmission、ResourceAvailable、InvariantValid。 |
| 6 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:14202-14219` | PER 分型表；Re-charting「異常辨識→隔離→未知效果對帳→Checkpoint→…→獨立效果核驗」。 |
| 7 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:14654-14669` | 「AES 是施工控制責任，SUNF 是運行控制責任。」 |
| 8 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:14754-14763` | 四軸驗收：功能、效果、治理、演化，「四軸不得以平均分數互相抵銷」。 |
| 9 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:14804-14815` | Release 公式：BaselineVerified ∧ ContractConformant ∧ NativeEffectVerified ∧ IndependentAcceptance ∧ RegressionPassed ∧ RollbackAvailable。 |
| 10 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:297-315` | Handoff 不自動授予 requested_authority；EffectReceipt `UNKNOWN`→SAFE_HOLD，APPLIED 無 readback→SAFE_HOLD，NOT_APPLIED 一次 retry；無 readback 不成 receipt。 |
| 11 | `source/E12-CRE V2.0 x E12-KAF_討論.md:1167-1181` | 「工程驗收與產品驗收各守其權威，禁止自我批准」；AES Python 工程驗收不等同 SUNF 資格。 |
| 12 | `source/E12-CRE V2.0 x E12-KAF_討論.md:1368-1374` | ExecutionGrant／ONE ECP 執行准入；AcceptanceReceipt／ONE TQAEP；Engineering LKG vs Runtime LKG。 |
| 13 | `source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:76,195-197,306-314` | 唯一 canonical writer；D7 independent receipt；effect timeout→UNKNOWN_EFFECT 不重送；TQAEP 只由 actual readback 驗收。 |
| 14 | `source/HQMCF-QFC V7.0-MCF_藍圖.md:6-13,77,235,1735` | 正式釋出 FAIL-CLOSED；MCF 是 profile namespace，不創建第九 QF；IR4 缺 bridge→INSUFFICIENT_BRIDGE。 |
| 15 | `source/HY-LTK/HY-LTK_藍圖_2026-12-14_rc2.md:7-10,369,388-389,507` | HIGH-RETENTION／APPEND-ONLY／FAIL-CLOSED；正式發布 FAIL-CLOSED；owner_ratification、flywheel_net_gain MISSING。 |
| 16 | `source/12-EDD_12經統一工程解碼字典_藍圖.md:7,113,198,344` | 最終裁決 FAIL-CLOSED／CANDIDATE／HOLD；11+1 Profile、一套 E12-CTFE、兩次解碼；D0–D7、IR0–IR4、AFC Registry 資產層。 |
| 17 | `source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:325-342` | TQAEP independent verifier；UNKNOWN effect reconcile only；author 不得自簽；stale/gate FAIL 保持 LKG。 |

### 15.1 相關本輪產物

- 研究報告：`research/research-report.md`；審計：`research/report-audit.json`；JIT：`research/jit-state.json`；來源清冊：`research/source-manifest.json`；session 清冊：`research/session-inventory.json`。
- 四條獨立 lane：`research/lanes/sunf_upper/REPORT.md`、`research/lanes/e12_engineering/REPORT.md`、`research/lanes/lower_profiles/REPORT.md`、`research/lanes/assurance_redteam/REPORT.md`（各附 `result.json`）。
- 契約與示例：`deliverables/contracts/sunf-hmgf-contract-v1.schema.json`、`deliverables/contracts/examples/*.json`。
- Harness：`harness/sunf_gate.py`、`harness/test_sunf_gate.py`、`harness/build_bundle.py`、`harness/sunf_verify.py`、`harness/secret_scan.py`。
- 驗收收據：`assurance/toolchain/`、`assurance/sunf-verify.json`、`assurance/fresh-review-final.md`、`evidence/unit-tests.txt`、`research/delivery-manifest.json`、GitHub readback（如有）。
- Bundle：`bundle/bundle.json`＋`bundle/packs/PACK01–04.md`＋`bundle/dag.tsv`（六成員 strict projection；不取代本藍圖唯一 canonical）。

**最終誠實結論**：本藍圖完成的是可重算、可審查、可逆向拒絕的「SUNF 上位契約與整合工程方案」。它足以作為後續 M0 基線凍結與 M3 單一垂直切片的工程入口；但正式 SUNF Runtime、ONE ECP／Native PEP、ONE TQAEP、實機 readback、LKG restore、Owner ACK、A0–A4 效益與 production release **全部尚未成立**。任何後續工作都必須沿用同一張責任矩陣與五個上位契約，不得以增加服務數、文件頁數或 local PASS 取代。
