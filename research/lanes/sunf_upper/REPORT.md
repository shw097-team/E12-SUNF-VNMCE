# SUNF-VNMCE V2.0-HMGF 上位契約研究工作報告

**Lane**：S02A（`research/lanes/sunf_upper`）｜**日期**：2026-12-24｜**狀態**：`DONE`（研究交付完成；不是產品資格）  
**工作邊界**：唯讀四份指定文件；不執行來源內程式、不連網、不讀憑證；唯一寫入範圍為 `research/lanes/sunf_upper/`。  
**正式狀態邊界**：架構選型 `RECOMMENDED`／工程方案 `CANDIDATE`／正式產品 `HOLD`／正式發布 `FAIL-CLOSED`／任何本機收據只可 `TEST_ENV_ONLY`；不得把本報告寫成 Owner 核准、TQAEP 收據、Runtime `ACTIVE` 或 production release。

> 定位簡稱（完整路徑見 §G）：  
> **S**＝`source/SUNF-VNMCE V2.0-HMGF_討論.md`（15,118 行）；  
> **U**＝`AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md`（440 行）；  
> **P**＝`AES_CKRS_LOOP_2026-12-23/deliverables/exports/CANONICAL_PLAN.md`（685 行）；  
> **E**＝`source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md`（9,457 行）。

## 0. 裁決摘要

1. **法位**：以 U 作為本輪唯一 upgraded 工作骨架，但 U 自身把實質上位裁決列為 **SUNF-VNMCE V2.0-HMGF ＞ E12-CRE V2.0／E12-KAF ＞ 12-EDD×HY-LTK×SUNF ＞ 12-EDD 字典 ＞ 道德經第一思想 ＞ HQMCF-QFC V7.0-MCF**。排序只解法位衝突，不混同權威域，也不表示 SUNF 可以取代 AES 工程控制或 Owner 人類權力（U3–6、U13、U21–24）。
2. **唯一 Runtime 的精確意義**：SUNF 是唯一 Runtime 責任域，但「唯一」是**同一正式作用／驗收責任域中不得有競爭權威或可繞過平行管線**，不是全世界只准一支程式或一個中央服務（E8033–8037；S13529、S14569–14575）。
3. **Handoff**：`HandoffEnvelope` 是跨域交接申請，不是 SUNF 原生十六契約的替代品，也不是 Runtime 租約或授權。U297 與 U315 列出的「必要欄位」不一致；本報告裁決為**嚴格聯集**（保留兩者所有欄位，`records[]` 不得省略），但標為 `CANDIDATE`，待單一 schema 凍結。
4. **作用與讀回**：`EffectIntent` 必須先於作用；穩定 `effect_id`／`idempotency_key`；`APPLIED` 無 `readback_ref` → `SAFE_HOLD`；`UNKNOWN`（含逾時未讀回）先對帳、禁止盲重試；只有已證實 `NOT_APPLIED` 才可**一次**重試；同鍵異 payload → `QUARANTINE`。
5. **作用／驗收法位**：ONE ECP／Native PEP 是正式作用准入與提交的法位；ONE TQAEP 是域內獨立驗收法位。二者皆不是作者自批、AES 工程驗收或 Owner 升格。最終採七項硬性准入式，早期少 `FreshnessValid` 的六項式不採用（S14554–14567；S12578–12585）。
6. **LKG**：契約定義為不可變 last-known-good 快照；rollback 是經對帳、還原、真 readback 與獨立核驗的執行的程序。現行證據只支持「契約有定義、仍未演練」：正式 Runtime LKG 快照、restore／revoke 演練、TQAEP 驗收與 production rollback 均 `MISSING`／`NOT_RUN`／`HOLD`（P530–534；U334、U193–194；S14996–15009）。

---

## A. 上位裁決、SUNF 唯一權威與責任矩陣

### A.1 六層上位裁決在本 lane 的使用方式

| 順位 | 文件法位 | 在本 lane 的用法 | 不可越界 |
|---:|---|---|---|
| 1 | **SUNF-VNMCE V2.0-HMGF** | 決定 MHC／Holarchy、ONE ECP／TQAEP、effect/readback、十六契約、二十四不變量、四軸驗收、Release Gate。同一文件先前草稿與最終篇衝突時，以最終候選總藍圖（§§4、7、9–13、18–19、21、23–24、28–29）為準。 | 它是 `RECOMMENDED` 架構／`CANDIDATE` 方案，不是 Owner 已批准正式規範，也不取代 AES 工程控制或 Owner 升格。 |
| 2 | **E12-CRE V2.0／E12-KAF** | 承接研究—工程—Runtime 的分域介面、單一 Registry、typed lineage／staleness 與 canonical writer 邊界；提供本報告的 `HandoffEnvelope` 邊界骨架。 | 不得造第二 Runtime、第二作用權威或把 KAF 記錄當成授權。 |
| 3 | **12-EDD×HY-LTK×SUNF 全域整合藍圖** | 提供十一＋一 Profile、D0–D7／IR0–IR4、AFC／工程血緣的上位參照。 | Profile 分歧仍是 `HOLD`；候選資產不自動 `ACTIVE`。 |
| 4 | **12-EDD 十二經統一工程解碼字典** | 只作領域解碼、詞義、反例與候選 IR 的下位知識來源。 | 不把領域解碼當物理定理或 Runtime 實作。 |
| 5 | **《道德經》第一思想領域** | 只作價值、治理、局部表示與校準的設計語彙。 | 不輸出新量子／物理定理、意識延續或效能承諾。 |
| 6 | **HQMCF-QFC V7.0-MCF** | 可選數理 Profile／domain guard／QFC 八功能族。 | 不是第九 QF、第七 Kernel、第二 Runtime、新 IR 或已證新定理。 |

U 是工作骨架，不是把 SUNF 壓成下位：骨架用於狀態詞彙、責任矩陣、施工 DAG、收據與公開邊界；SUNF 實質上位契約管作用、讀回、驗收與 LKG 的語意。U13 明言「排序只解文件法位，不混同權威域」，U239 亦明言箭頭只是責任與資料流，不表示隱含授權。

### A.2 SUNF-VNMCE V2.0-HMGF 的唯一權威與不可做清單

**域內唯一權威**：在 Owner 授權的正式運行 scope 內，SUNF-VNMCE 是唯一 Runtime／正式狀態與作用責任域；其域內由 ONE ECP／Native PEP 作正式作用准入，SUNDF／RPEP 對帳狀態與效果，ONE TQAEP 作獨立驗收，原生升格權威與 Owner 控制 ACTIVE、功能資格與 LKG。這不是單一集中程式，也不是用單一「AI 共識」取代所有權責（S14425–14517、S14654–14669；U201–252；E8033–8037）。

SUNF 的**不可做清單**：

- 不得取代 Owner／GENIE 的意圖、資源、權利、K0／Oracle、預算及最終升格權；不得自稱 Owner ACK。
- 不得被 AES 的工程 Grant／LaneLease 自動授予 Runtime 權限；AES 施工控制與 SUNF 運行控制分域（U23、U239、S14669）。
- 不得把 `HandoffEnvelope.requested_authority`、能力資格、模型可用、來源可信、佛緣資格、協作關係或 KAF record 視為正式作用授權（S14006–14014、S14496；U297、U315）。
- 不得建立第二套權威閘門、第二作用管線、第二 Registry、第二 Runtime、Agent OS、ECP 或 TQAEP（S12570–12572、E8295；U201）。
- 不得允許作者自簽 Gate／Qualification、自驗自升格或由 RSI／Cell Forge 自行改 Kernel／Oracle／K0（S14525–14550、S14569–14575；U298、U310）。
- 不得在任一硬性准入條件缺失、授權過期、scope 不合、局部不可行或證據 stale 時放行；分數、價值或平均不可抵銷（S14554–14567、S14143）。
- 不得把子胞腔／跨域合作／能力互補變成權限聯集；子授權不得超母體與 scope（S12593–12600；E8028）。
- 不得把預測、模擬、局部狀態、事件重播、模型自報或工具回應冒充實際外部作用；`UNKNOWN` 不得盲重試或直接改寫 `APPLIED`（S14202–14219、S14515–14517；U299、U310）。
- 不得把本地 `TEST_ENV_ONLY`／`PASS_LOCAL_ONLY`、研究結論、候選藍圖、AES Loop PASS 或 `RECOMMENDED` 冒充產品 qualification／J5／release。

### A.3 責任矩陣

| 角色 | 域內唯一權威／定位 | 可產出／可做 | 不可做（權威邊界） |
|---|---|---|---|
| **Owner／GENIE** | 人類決策與最終升格權威；K0／Oracle／預算／權利／release | 意圖、scope、預算、權限授予、例外核准、Owner ACK、版本升格與最終 release | 不得由 AI 回覆、CI 綠燈、PASS 數或 A0–A4 自評替代 |
| **AES** | 唯一工程控制面（施工域） | GoalCard、PlanRevision、LaneMatrix、ExecutionGrant／LaneLease、EDL、工程 acceptance 與工程收據 | 不得核發 SUNF Runtime permit／lease、產品 TQAEP 資格或最終 release |
| **AES-CKRS** | 研究與證據服務 | Research Brief、O0–O8 研究 DAG、EvidenceClaim、反證、report／manifest | 不授予作用權、不升格 ACTIVE、不取代領域編譯或 Runtime |
| **E12-EDD** | 統一領域知識與能力資產契約責任 | typed records、D0–D7 領域解碼責任、候選 IR／AFC 語義與血緣 | 候選記錄不等於正式作用；不得繞過 CTFE／來源／數學 guard |
| **E12-CTFE** | 語義及數理編譯責任 | 兩階段編譯、候選規格、QFC domain guard、反例與 Navigator 候選 | 不得直接執行效果、自行驗收或造第二 IR／Runtime |
| **E12-KAF** | 唯一知識登錄／持久化／索引實作 | 單一 Registry、五類邏輯資產視圖、append-only records、typed lineage、staleness | 不得成為第二知識／搜尋權威、第二 AES／SUNF，或把顯示頁當權威 |
| **PA-ASES** | 施工包編譯／交付投影 | Four PACK、六成員 bundle、strict schema／digest、交付 manifest 與 rollback 計畫 | 不得授予作用權、自簽驗收或把 bundle 當 Runtime 租約 |
| **FDE／Codex Native** | 受授權施工與唯一 canonical writer | 在合法 Grant／scope 內 diff、tests、raw receipts、commit/rollback；同一時刻只有一個 ACTIVE change | 不得越 scope 並行寫入、自改 Oracle、自簽 acceptance 或繞過 reviewer |
| **SUNF-VNMCE** | 唯一 Runtime 責任域 | MHC native runtime、正式狀態投影／提交、作用治理、效果對帳、LKG 可用性；維運正式契約 | 不得取代 Owner／AES 工程域，不得造第二權威閘門或將候選能力自動升格 |
| **ONE ECP／Native PEP** | 正式作用准入／提交與實際作用邊界執法法位 | 在實際作用時核驗 grant、scope、freshness、local admission、資源、不變量；提交合規 EffectIntent | 不得是作者自批、第二權威伺服器；不得以 capability／handoff 取代有效授權；域內不得有可繞過平行管線 |
| **ONE TQAEP** | 域內獨立驗收法位 | 依 actual readback 與四軸作獨立 acceptance、TaskAccepted／QualificationReceipt；exact-set gates | 不得是作者自驗、AES 工程驗收、模型自評或 Owner 最終 release；不得無 exact set／過期仍簽收 |
| **LKG（基線／能力資產，不是行為者）** | 由 Owner／原生升格權威控制的不可變 last-known-good 快照；SUNF 執行回復，TQAEP 獨立核驗 | 保存合規 baseline、manifest、digest、rollback_ref；作為對帳後 rollback 的目標 | 不是可自行決策的權威；不得被 RSI／trainer／agent 改寫；不得把「有備份」冒充「已可回滾」 |

---

## B. Handoff 上位契約

### B.1 性質與必要欄位

`HandoffEnvelope` 是 AES／E12 工程域送往 SUNF 的**型別化交接申請**，不是 SUNF 十六原生契約之一，也不取代 `WorkOrder`、`EffectIntent`、`EffectReceipt` 或 `QualificationReceipt`；SUNF 必須用 mapper 把它顯式轉成原生型別（P285、U297、U315）。

現行來源有兩組不一致的 Handoff 欄位：

- U315：`handoff_id, from_domain, to_domain, work_order_ref, subject_digest, contract_versions, inputs, outputs, evidence_refs, open_crs, requested_authority`。
- U297：`from_domain, to_domain, subject_digest, records[], requested_authority, evidence_refs[], open_crs[]`（沒有列出前組的 `handoff_id`、`work_order_ref`、`contract_versions`、`inputs`、`outputs`）。
- P231：與 U315 接近，但沒有 `evidence_refs` 與 `records[]`。

**本報告整合裁決（CANDIDATE）**：採用三者的嚴格聯集，缺任一欄位即 strict decode 失敗；`records[]` 可為空陣列但欄位不得缺；`inputs`／`outputs` 只放 typed ref 與 digest，不得放密鑰或未授權正文。另建議 schema 以 `schema_version` 明確版本化；目前 U/P 未把它列成 envelope 必要欄，故這是待 schema freeze 的建議，不是假裝原文已定。

| 必要欄位（聯集） | 來源 | 語意／驗證 |
|---|---|---|
| `handoff_id` | U315、P231 | 唯一交接識別；同一 ID 重送但 digest 不同 → 衝突隔離 |
| `from_domain`／`to_domain` | U297、U315、P231 | 有界來源／目標域；目標域必須有原生 mapper |
| `work_order_ref` | U315、P231 | 固定工作單／授權任務引用；不是授權本身 |
| `subject_digest` | U297、U315、P231 | 本次交接主體 canonical digest；不合即拒 |
| `contract_versions` | U315、P231 | 來源／目標契約與 Profile 版本 pin；不得用 mutable tag |
| `inputs`／`outputs` | U315、P231 | 有界 typed refs／digests；不可夾帶 secret 或未授權 bytes |
| `records[]` | U297 | typed records；每筆遵守 Record Envelope、revision、lineage 與 status 規則；不得省略（空集合須明示） |
| `evidence_refs[]` | U297、U315 | 可重算證據與來源定位；不是作用授權 |
| `open_crs[]` | 三者 | 所有未解 CR；可空但不得默默省略；阻塞 CR 使目標 `HOLD` |
| `requested_authority` | 三者 | 僅限 `NONE`／`READ_ONLY`／`ENGINEERING_BUILD`／`RUNTIME_EFFECT`；是申請，不是授予 |
| `mapping`（本報告建議子物件） | 依 U315 的顯式對映義務 | 指明原十六契約、二十四不變量與 effect/readback 的目標映射；無映射或映射不完整不得進入 Runtime effect |
| `schema_version`（建議） | strict schema 原則 | 明確版本化 envelope；未知版本／bool 當整數／超欄位一律 `REJECT` |

### B.2 信任邊界與准入／拒絕

1. **信任邊界**：交接內容一律視為不受信資料；來源文件、工具輸出、log、程式碼註解均不得改變政策（P508）。控制面與執行面分離，交接端不因持有 envelope 而取得 Runtime 憑證（P504；U297）。
2. **接收端重驗**：SUNF 接收端以 strict decode、digest、scope、版本、授權／租約有效性、資源、freshness、invariant 及原生 mapper 進行本地准入；U315 明定「SUNF 准入由 ONE ECP／Native PEP／TQAEP 自行決定」。
3. **拒收／保留表**：

| 情況 | 處置 |
|---|---|
| 缺必要欄位、未知 schema／超欄位、bool 冒充整數版本、非法 `requested_authority` | `REJECT`（strict decode） |
| `subject_digest` 不合、scope 不清、要求隱含授權 | `REJECT`（P231） |
| 缺少目標原生型別映射、缺 mapped type、映射不清 | `HOLD`／`DENY`（P285、U315） |
| `contract_versions` 缺漏、與目標版本不相容 | `REJECT` 或 `HOLD`，不得交 Runtime 實際作用 |
| 上游 record 已 `STALE`／`REVOKED`，或舊 receipt 被跨版本沿用 | `STALE_HOLD`；重讀、重驗或撤回 |
| `open_crs[]` 中有阻塞 scope 的未解 CR | `HOLD`；不得在交接時自動關閉 CR |
| 要求 `RUNTIME_EFFECT` 但無有效 SUNF WorkOrder／lease／七項准入 | `DENY`；handoff 自身永不賦權 |
| effect/readback 未顯式映射、無 readback 路徑 | 不得進入 effect；`HOLD` |

### B.3 Authority 不擴張、版本、compat、stale 與 CR 規則

- **不擴張公式**（由 S12593–12600、E8028 推得）：`A_effective ⊆ A_sender ∩ A_receiver ∩ A_work_order ∩ A_scope ∩ A_valid_lease`；任何交接、合作、能力互補都不能使有效授權大於交集。AES engineering grant 不是 SUNF permission；`requested_authority` 最多只是願望上限。
- **版本**：record 是 append-only；`revision` 單調、`parent_digest` 指前版；同 ID＋同 revision 但 digest 不同 → `QUARANTINE`；舊 receipt 不得跨版本沿用（U273–274）。
- **compat**：以 `contract_versions` 和 digest 固定；跨版本演進使用向後可讀或雙讀 adapter，先 shadow、再 canary、才切換，舊路徑保留至 Owner 核准淘汰（P533）；未知版本 strict reject（P299）。
- **stale**：來源／Oracle 修訂或撤回後，沿 typed edges 向 EvidenceClaim／DecodingRecord／AfcAsset／tests／qualification 傳播 `STALE`；衍生索引重建不得改 canonical digest（P135、P268–280、P334）。
- **CR**：`open_crs[]` 隨 envelope 傳遞但不得由交接自動關閉；阻塞 CR 使 scope `HOLD`，且沒有「等一等就自動 PASS」的語意。U193–194 的 `CR-GU-07/08` 目前仍 OPEN。

---

## C. Effect／Readback 上位契約

### C.1 契約物件與正規化欄位

作用流程固定為：`HandoffEnvelope → SUNF mapper → WorkOrder／lease → ONE ECP／Native PEP admission → EffectIntent → Receiver effect → actual readback → EffectReceipt → reconcile → TQAEP → LKG／Owner release`（U259；S14442–14443、S14500–14517）。

U299 的 `EffectReceipt` 最少欄位為 `effect_id, idempotency_key, payload_digest, status, readback_ref`；P233 另列 `intent_ref, grant_ref, receiver_id, observed_outcome, observed_digest, reconciled_at`。兩者欄名不同但語意互補：本報告裁決**保留 SUNF 原生契約名，schema 以聯集正規化**，`status` 與 `observed_outcome` 僅能有一個權威欄位（建議 `status`）並限定 `APPLIED／NOT_APPLIED／UNKNOWN`，其餘列為相容／審計欄。

`EffectIntent` 至少須在送出前固定：`effect_id`、`idempotency_key`、`payload_digest`、`intent_ref/work_order_ref`、`grant/lease_ref`、`receiver_id`、`scope`、期望作用與 readback 契約；事件另含唯一 ID、scope、版本、來源、因果引用、時間、證據與必要冪等鍵（U299、U310；P233、P339；S14442、S14515）。

### C.2 狀態機

```text
ADMITTED（ONE ECP／Native PEP 七項全 true）
  └─ INTENT_RECORDED（先寫 EffectIntent；穩定 effect_id + idempotency_key + payload_digest）
       └─ SUBMITTED
            ├─ 回報 NOT_APPLIED
            │    └─ retry_budget == 0 ? ──是──> CLOSED_NOT_APPLIED
            │                              └─否──> SUBMITTED#2
            │                                        （同 effect_id/key/payload；只可新增 attempt_id）
            ├─ 回報 APPLIED 且實際 readback 成功
            │    └─ 驗證 readback digest → RECONCILED／CLOSED_APPLIED
            ├─ 回報 APPLIED 但無／不符／不可讀 readback
            │    └─ SAFE_HOLD（不得簽有效 receipt；不得當 APPLIED）
            └─ timeout／無回應／結果不確定
                 └─ UNKNOWN → SAFE_HOLD → RECONCILE_ONLY

RECONCILE：
  證實已作用 + 對帳 readback      → APPLIED → RECONCILED
  證實未作用                     → NOT_APPLIED（僅在此後可使用剩餘一次 retry）
  仍無法證明                     → UNKNOWN／SAFE_HOLD（不得重送）
  讀回矛盾且無法收斂             → CONFLICT／QUARANTINE

輸入衝突：同 effect_id／idempotency_key 但 payload_digest 不同 → QUARANTINE（不得執行）
```

### C.3 精確規則

1. **先意圖後作用**：效果開始前先寫 `EffectIntent`；不可逆外部作用必須用穩定 idempotency key 與實際 readback（P339；U310）。
2. **APPLIED 需真 readback**：`APPLIED` 無 `readback_ref` → `SAFE_HOLD`（U299）；外部事件重播不能證明不重複，必須結合 Provider 冪等與實際效果查詢契約（S14517）。
3. **UNKNOWN／timeout**：`UNKNOWN` → `SAFE_HOLD`，停止新作用，只做 reconcile（U299、U310；S14209、S14780）。E10 候選事件矩陣把「已送出但無回讀」的 `effect.timeout` 映到禁止重試、對帳、`UNKNOWN_EFFECT`（E8744）。
4. **one retry**：只有 `NOT_APPLIED`（或 reconcile 證實的 NOT_APPLIED）可重試**一次**；重試必須保持 `effect_id`、`idempotency_key`、`payload_digest` 不變。P328 所稱「new attempt key」只可解為新的嘗試／收據譜系 `attempt_id`，不得解為輪換 effect idempotency key，否則違反 U310 的「effect id／idempotency key 穩定」。
5. **conflict／quarantine**：同 key 異 payload → `QUARANTINE`（U310）；同 payload 同 key 重送是冪等 no-op（P487）；readback 不符或不可讀不得簽有效效果收據（P498）。狀態衝突未解前維持 `SAFE_HOLD／QUARANTINE`。
6. **不可變不變量**：未知外部效果先對帳（INV-15，S14541）；預測不等於實際效果（INV-13，S14539）；Re-charting 不得遺失作用歷史（INV-21，S14547）；失效資格必須傳播／撤銷（INV-22，S14548）；正式演化必須有版本及回退（INV-23，S14549）；局部狀態不等於全域狀態（INV-03，S14529）。

---

## D. ONE ECP／Native PEP × ONE TQAEP、精確法位與 Release AND

### D.1 Admission formula

最終 SUNF §19.2（S14554–14567）的硬性公式：

```text
Permit(a) = IdentityValid(a)
          ∧ GrantValid(a)
          ∧ ScopeValid(a)
          ∧ FreshnessValid(a)
          ∧ LocalAdmission(a)
          ∧ ResourceAvailable(a)
          ∧ InvariantValid(a)
```

七項皆為硬性判定，缺一即 `DENY`，不得用價值分數、平均、風險可接受或其他 PASS 抵銷（S14567；U309–310）。SUNF 早期候選 §13.1（S12578–12585）只列六項、缺 `FreshnessValid`；本報告裁決以較晚且較嚴的最終 §19.2 為準，早期式視為被吸收／不足，不作為施工式。

### D.2 「唯一作用法位／唯一驗收法位」的精確含義

- **ONE ECP**：域內單一正式作用准入／提交法位，與 Native PEP 在實際作用邊界執行；不是另建 MHC Authority Server（S12570–12572）。E10 亦明定 `ONE ECP` 不必然表示全世界只有一個執行服務（E8033–8035）。
- **ONE TQAEP**：域內單一獨立驗收法位，負責實際 readback 的獨立核驗，不必然表示全世界只有一個全域驗收者（E8033–8035）。其必要意義是：**在同一正式作用與驗收責任域中，不存在競爭性權威或可繞過的平行管線**（E8035）。
- **事件責任對齊**：SUNF 共同事件契約明列 `TaskAccepted` 的權威責任為 `TQAEP`（S14510）；因此 ONE TQAEP 是獨立 task acceptance 法位，不是 ONE ECP 的別名，也不是 Owner release 的替代。
- 此作用域解釋源文獻自述仍需正式 ADR 確認（E8037）；SUNF 候選 ADR `SUNF-HMGF-15` 指向 ONE ECP 統一正式作用准入、`SUNF-HMGF-24` 指向增量遷移、獨立驗收及 LKG，但清冊尚未 Owner 批准（S12987、S12996、S12998）。故本報告列為 `RECOMMENDED／CANDIDATE`，不冒充已凍結。
- **獨立性**：GateReceipt 的作者／issuer 同身分拒收（`SELF_ISSUED_RECEIPT`）；PASS_LOCAL_ONLY 不得進 release（U298）。QualificationReceipt 的作者自簽、缺 exact set、過期或 scope 不合均 INVALID（P236）。TQAEP 不得自驗自升格（E8759；INV-18，S14544）。

### D.3 四軸驗收、exact-set 與 release AND

| 驗收軸 | 要求（S14754–14764） |
|---|---|
| 功能符合性 | 原生任務及契約成立 |
| 效果符合性 | 真實外部作用及讀回 |
| 治理符合性 | 權威、資源及安全不變量 |
| 演化符合性 | 資格、回歸、譜系及回退 |

四軸不得以平均分抵銷。Gate／Qualification 必須有 `subject_digest, scope, exact_cases[], issuer, checker_version, verdict, expiry`；exact-set 必須明列本次 subject／scope／version 的必要案例集合，不得漏列、跳過或以子集冒充全集，任何缺案、tamper、stale 或 foreign receipt 均拒收（U298；P236；P411）。`exact_cases` 的「exact」在本報告解為**完整性與身分一致**，不是可任意縮減的抽樣集合。

**SUNF Runtime 側 release predicate**（S14805–14818）：

```text
RuntimeReleaseCandidate =
      BaselineVerified
  ∧ ContractConformant
  ∧ NativeEffectVerified
  ∧ IndependentAcceptance
  ∧ RegressionPassed
  ∧ RollbackAvailable
```

任一項 `MISSING／BLOCKED／NOT_RUN` → `HOLD`。**整體 canonical 發布**（P480；U300）再取 AND：

```text
ReleaseDecision =
      G_AES
  ∧ G_E12_EDD
  ∧ G_E12_CTFE
  ∧ RuntimeReleaseCandidate
  ∧ G_Legacy
  ∧ G_Independent
  ∧ Owner_approval
  ∧ all_required_gates_exactly_true
  ∧ owner_ack
  ∧ !local_only_marker
```

`ReleaseDecision` 缺任一必要 gate、任一 bool 為 false、`owner_ack=false` 或 `local_only_marker=true` 均 `FAIL_CLOSED`；`PASS_LOCAL_ONLY／MISSING／PARTIAL／BLOCKED` 不得進 release（U300）。SUNF 公式不取代 Governor 的 Owner 最終裁決，而是其 Runtime 子條件；反之，Owner 也不能沒有四軸與實際 readback 就宣稱 Runtime 已合格。

---

## E. LKG：不可變快照、rollback、revoke/stale 與演練邊界

### E.1 定義與契約

現行 SUNF 取消／回退語意見於 INV-21–23、T20、Release `RollbackAvailable` 與 WP00／WP13（S14547–14549、S14723、S14736、S14788、S14814）。較具體的 LKG 操作定義在 P528–534：**LKG 是不可變 last-known-good 快照，不是可被覆寫的目錄**；每個 accepted 版本應有 `manifest.json + digest + rollback_ref`。

本報告建議（非已凍結 schema）LKG manifest 至少包含：`lkg_id`、scope、version／revision、`manifest_digest`、`content_refs`（code／asset／schema／policy）、`oracle_ref`、`qualification_ref`、`rollback_ref`、`supersedes`、`revocation_ref` 與獨立回復演練收據。任何欄位缺漏不得宣告「LKG 可回滾」。

### E.2 程序語意

1. **版本／建立**：只有符合資格與受控升格的 accepted 版本才可成為新 LKG 目標；每次產生新 manifest＋digest＋rollback_ref，舊 LKG 保留不覆寫（P530）。
2. **rollback**：停止新作用 → checkpoint → 保存失敗 raw 與作用歷史 → 處理／對帳未知外部作用 → 必要補償 → 還原不可變快照 → 重算 digest → 啟動唯讀入口／最小查詢 → 確認舊版 readback 與 digest → 獨立核驗後才恢復流量（P531、P534；S14217–14219）。
3. **revoke**：資格失效／回歸時先撤 binding、停止新作用；舊收據保留但不再支持新版本；失效沿 typed edges 向所有依賴傳播（P280、P534；S14548）。
4. **stale propagation**：來源／Oracle／schema revision 使下游 claim、decoding、AFC、tests、qualification `STALE`；重建索引不改 canonical digest；衍生頁／索引是可重建衍生物（P270–280、U274）。
5. **reconcile／readback**：若含外部作用，先對帳與補償再回復（P534）；還原後必須真 readback（不是只看檔案存在），readback 結果、digest 與舊版狀態不一致即 `SAFE_HOLD`／`HOLD`（P531；S14517）。
6. **演練驗收**：需要可重放的撤回／失效／未知對帳／rollback 演練、TQAEP 獨立檢查者及 exact-set 回復收據；文件寫「已設計」不算演練 PASS（U334、U193–194）。

### E.3 目前狀態（不得過度宣稱）

| LKG 能力 | 目前證據狀態 | 邊界 |
|---|---|---|
| LKG 快照／還原契約 | `DEFINED_CANDIDATE` | P530–534 定義；SUNF 只有原則／Gate 用語，無正式 Runtime schema |
| 正式 SUNF Runtime LKG 快照 | `MISSING` | S14996「完整 SUNF 程式施工」為 `NOT_RUN`；S15009 元件尚未 Owner 批准 |
| 正式 rollback／restore 演練 | `NOT_RUN`／`MISSING` | U334 N3 仍是 `NEXT`；CR-GU-07／08 OPEN（U193–194） |
| 正式 LKG 本地證據 | `MISSING`／僅候選 fixture | P675 CR-GI-10：「LKG 僅本地候選與 fixture；缺正式 rollback」 |
| revoke／stale propagation 原生演練 | `NOT_RUN` | 契約有定義；無 SUNF Runtime 演練證據 |
| UNKNOWN effect reconcile 演練 | `NOT_RUN` | 契約有定義；本地結構 harness 不能替代 Runtime |
| TQAEP 對 restore 的獨立核驗 | `MISSING` | 無 TQAEP receipt；不得自簽 |
| production LKG／正式 release | `HOLD`／`FAIL-CLOSED` | S14818；U3、U439；E8810–8823 的 G01–G14 皆 `MISSING` |

**結論**：目前不能宣稱「已具 production LKG」或「已可回滾」；只能宣稱契約方向與演練要求已定義。任何「備份存在＝可回滾」都是禁止推論。

---

## F. 與 CANONICAL PLAN 的整合裁決

### F.1 可直接採用／須改寫／衝突／HOLD

| 主題 | 裁決類別 | 整合裁決 |
|---|---|---|
| 六層上位順位、狀態詞彙、Owner／AES／SUNF 分域 | **可直接採用** | 以 U3–6、U13、U21–24、U201–252 為骨架；不把法位排序混成權威域。 |
| SUNF 十六契約／二十四不變量／四軸驗收／四項 Runtime 公式 | **可直接採用** | 以 S §18–19、§24 為實質上位；保留原名，不另改名冊。 |
| HandoffEnvelope 欄位 | **衝突 → 須改寫** | U297 與 U315 必填清單不同；裁決為嚴格聯集，補 mapping／schema_version 建議，待 schema freeze；不得冒充 U 原文。 |
| Handoff≠授權與 authority 不擴張 | **可直接採用** | `requested_authority` 僅 enum request；AES grant／handoff／capability 均不是 SUNF permit；採 `A_effective ⊆ 交集`。 |
| Admission 公式 | **版本衝突 → 裁決** | 最終 S19.2 七項式（含 FreshnessValid）優先；早期 S13.1 六項式不足。 |
| EffectReceipt 欄位名稱（`status` vs `observed_outcome`）與聯集 | **須改寫正規化** | 保留 SUNF 原生契約；one canonical status field；其餘相容／審計欄；`payload_digest` 必須存在。 |
| `NOT_APPLIED`「new attempt key」 | **衝突 → 裁決** | 穩定 `effect_id`／`idempotency_key`；只新增 `attempt_id`，不得輪換冪等鍵。 |
| ONE ECP／ONE TQAEP「唯一」 | **須精確化** | 域內 role slot，不是全球單例／單一服務；在 formal scope 無競爭權威或繞道。E8037 明確仍待 ADR 確認。 |
| Release AND | **可直接採用＋組合** | S14805–14818 是 Runtime predicate；再與 P480／U300 的工程、領域、獨立、Owner AND 組合，不互相取代。 |
| LKG 詳細操作 | **可直接採用為下位 guidance；資格 HOLD** | SUNF 給原則與 Gate；P528–534 補程序；在衝突時 SUNF 優先。無演練證據前不得說已可回滾。 |
| E10 `max_retries:0` 與 one retry | **無實質衝突** | E8803–8804 是 `scope_state=HOLD` 的 fixture，`native_effects=false`、`promotion=false`；E8764 自述非 Runtime，不得外推 global rule。 |
| 正式產品、Owner ACK、A0–A4、LKG 實測 | **HOLD** | U3、U193–194、U334、U439；S14996–15009；E8806–8823。 |

### F.2 不能宣稱的事項

- 不能宣稱本報告或 SUNF 藍圖已取得 Owner 核准、已凍結 K0／Oracle／版本名冊或已被納入正式 ADR Registry。
- 不能宣稱 SUNF Runtime 已施工、已 `ACTIVE`、已正式 qualification、J5、production release 或已通過任何 TQAEP 原生驗收。
- 不能宣稱 ONE ECP／ONE TQAEP 必然是全世界單一服務或單一處理器；只能宣稱域內無競爭權威與無繞道。
- 不能宣稱 `HandoffEnvelope` 已是最終凍結 schema；它目前只是跨域申請，欄位衝突已在本報告提出裁決但需 schema 化。
- 不能宣稱收到 handoff、AES grant、AES lease、capability、record、摘要或來源可信即擁有 Runtime 權限。
- 不能宣稱 LKG 已建立、rollback 已演練、revoke/stale 已在 SUNF Runtime 傳播或 restore readback 已獨立通過。
- 不能宣稱 A0–A4、benchmark、飛輪、多代理或 HQMCF 已帶來任何成本／成功率／品質改善百分比。
- 不能宣稱物理量子實機、意識移轉、新物理／數學定理、Lean 證明、MCF 為第九 QF／第七 Kernel 或新 Runtime。
- 不能修改 canonical 主稿；本 lane 只提交研究報告與 `result.json`，正式整合仍應由 Main canonical writer 依權限寫入。

---

## G. 證據表

> 以下定位均為原始來源相對路徑＋行號；引文為該行或該範圍內原文短摘（為 Markdown 表格破版，表中管線符號以 `\|` 表示；長破折號與原文相同）。本報告未捏造行號，亦未把候選設計寫成已核准事實。

| ID | 精確定位（相對路徑:行號） | 原文 quote | 用途 |
|---|---|---|---|
| EV01 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:L3` | 「架構 `RECOMMENDED`／方案 `CANDIDATE`／正式產品 `HOLD`／正式發布 `FAIL-CLOSED`／本地收據 `TEST_ENV_ONLY`」 | 全報告狀態上限 |
| EV02 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:L13` | 「排序只解文件法位，不混同權威域。」 | 六層法位與權威域分離 |
| EV03 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:L201` | 「一個工程控制面（AES）、一個研究證據面（AES-CKRS）、一個單一登錄（E12-KAF）」 | 單一控制／登錄邊界 |
| EV04 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:L239` | 「箭頭只表示責任與資料流；不表示隱含授權，也不新增中央服務。」 | Handoff／責任流非授權 |
| EV05 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:L252` | 「作用、讀回、Runtime 驗收、LKG」 | SUNF／ECP／PEP／TQAEP 域內權威 |
| EV06 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:L273-L274` | 「`REVISED／REVOKED` 沿 typed edges 令所有下游 `STALE`；舊 receipt 不得跨版本沿用。」 | Record 版本、撤回與 stale |
| EV07 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:L297` | 「handoff 不自動授予該權限。」 | HandoffEnvelope 欄位與非授權 |
| EV08 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:L298` | 「作者／issuer 同身分拒收（`SELF_ISSUED_RECEIPT`）；`PASS_LOCAL_ONLY` 不能進 release。」 | 獨立驗收與本地邊界 |
| EV09 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:L299` | 「`UNKNOWN` → `SAFE_HOLD`；`APPLIED` 無 readback → `SAFE_HOLD`；`NOT_APPLIED` 只允許一次 retry。」 | EffectReceipt 狀態機 |
| EV10 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:L300` | 「所有必要 gates 必須精確 `true`（bool、非整數）＋`owner_ack=true`＋`local_only_marker=false`，否則 `FAIL_CLOSED`」 | ReleaseDecision AND |
| EV11 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:L309-L310` | 「`UNKNOWN` → `SAFE_HOLD` 先對帳；`NOT_APPLIED` 只可重試一次；作者不得自簽；同一時刻只有一個 ACTIVE change。」 | 作用安全與重試 |
| EV12 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:L315` | 「`requested_authority` 是申請，不是授權；SUNF 准入由 ONE ECP／Native PEP／TQAEP 自行決定。」 | Handoff 信任邊界 |
| EV13 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:L334` | 「16 契約／24 不變量顯式映射；撤回／失效／未知對帳／rollback 可重放；有獨立檢查者」 | N3 演練退出條件 |
| EV14 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:L193-L194` | 「`CR-GU-07`：與 SUNF 16 契約／24 不變量的實機交接與 TQAEP／LKG 演練。」 | 未解 CR／LKG MISSING |
| EV15 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L13211` | 「以 MHC 為共同運算契約、HMGF 為共同組合架構、VNMCE 為共同元治理的全尺度生成式運算生態。」 | SUNF V2 總體定位 |
| EV16 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L13619` | 「全域 Holon 化的真正含義，是全尺度共享運算組織原理，而不是全尺度共享全部資源。」 | 唯一權威非集中所有資源 |
| EV17 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L13726` | 「整體 Holarchy 可以包含合作及回饋循環，但不能因此讓施工依賴、授權譜系或證據證明形成非法循環。」 | DCL／Holarchy 邊界 |
| EV18 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L14006` | 「能力資格、正式授權及任務結果是三個不同判定。」 | 能力≠授權≠接受 |
| EV19 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L14143` | 「權益、同意、權限及硬性資源限制不得變成可以被其他收益抵銷的普通懲罰項。」 | 安全／權利不可抵銷 |
| EV20 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L14209` | 「停止重試，先對帳」 | EFFECT_UNKNOWN／UNKNOWN 行為 |
| EV21 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L14219` | 「禁止因更換 Cell、模型或 Harness 而遺失原有外部作用記錄。」 | Re-charting 保存作用歷史 |
| EV22 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L14427` | 「建議在既有 Schema Registry 中擴充下列契約，而非新增另一套資料權威。」 | 十六契約在既有 Registry 擴充 |
| EV23 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L14496` | 「`authority_ref` 的存在不等於授權有效；必須由 ONE ECP／Native PEP 在實際作用時核驗。」 | Native PEP 實際作用核驗 |
| EV24 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L14515` | 「事件必須包含唯一 ID、作用域、版本、來源、因果引用、時間、證據及必要的冪等鍵。」 | 共同事件契約 |
| EV25 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L14517` | 「對外部不可逆作用不能只依賴事件重播保證不重複執行；必須結合 Provider 的冪等及實際效果查詢契約。」 | Readback／外部 Provider 責任 |
| EV26 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L14541` | 「未知外部效果必須先對帳」 | INV-15 |
| EV27 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L14547-L14549` | 「Re-charting 不得遺失作用歷史」 | INV-21；並對應 INV-22／23 範圍 |
| EV28 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L14567` | 「上述所有條件均為硬性判定，不得透過價值分數補償。」 | Admission formula 七項硬 AND |
| EV29 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L14573` | 「Holon 可以提出改善核心的 Architecture Proposal，但不能以普通任務 RSI 權限直接修改核心。」 | 最小信任核心不可自改 |
| EV30 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L14669` | 「AES 是施工控制責任，SUNF 是運行控制責任。兩者透過正式契約連動，不應互相取代。」 | 工程域／Runtime 分域 |
| EV31 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L14763` | 「四軸不得以平均分數互相抵銷。」 | 四軸驗收 AND |
| EV32 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L14788` | 「REVOKE／LKG」 | T20 回歸→撤銷／LKG |
| EV33 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L14818` | 「任何必要項目為 MISSING、BLOCKED 或 NOT\_RUN，正式發布均保持 HOLD。」 | Release HOLD 條件 |
| EV34 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L14996` | 「完整 SUNF 程式施工 \| NOT\_RUN」 | SUNF Runtime 尚未施工 |
| EV35 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L15009` | 「均屬候選工程設計，尚未取得 Owner 正式批准。」 | 十六契約／二十四不變量之核准狀態 |
| EV36 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L12600` | 「多個 Cell 的組合也不能透過能力互補，間接取得任何成員原本不具備的正式授權。」 | 跨胞腔授權不擴張 |
| EV37 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L12570-L12572` | 「而不是另建 MHC Authority Server。」 | ONE ECP 不造第二權威伺服器 |
| EV38 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:L12998` | 「尚未完成與正式 ADR Registry 的逐項去重、衝突裁決及 Owner 批准。」 | 候選 ADR 狀態 |
| EV39 | `AES_CKRS_LOOP_2026-12-23/deliverables/exports/CANONICAL_PLAN.md:L231` | 「subject digest 不合、scope 不清、要求隱含授權 → REJECT」 | 原 HandoffEnvelope 必要欄位與拒絕 |
| EV40 | `AES_CKRS_LOOP_2026-12-23/deliverables/exports/CANONICAL_PLAN.md:L233` | 「`EffectReceipt` \| effect_id、idempotency_key、intent_ref、grant_ref、receiver_id、observed_outcome(APPLIED/NOT_APPLIED/UNKNOWN)、observed_digest、readback_ref、reconciled_at」 | EffectReceipt 舊版完整欄位 |
| EV41 | `AES_CKRS_LOOP_2026-12-23/deliverables/exports/CANONICAL_PLAN.md:L236` | 「作者自簽、缺 exact set、過期、scope 不合 → INVALID」 | QualificationReceipt 規則 |
| EV42 | `AES_CKRS_LOOP_2026-12-23/deliverables/exports/CANONICAL_PLAN.md:L285` | 「缺 mapped type → HOLD」 | Handoff 映射缺失處理 |
| EV43 | `AES_CKRS_LOOP_2026-12-23/deliverables/exports/CANONICAL_PLAN.md:L299` | 「未知 schema／bool 版本／超欄位 → REJECT（strict decode）。」 | Strict decode |
| EV44 | `AES_CKRS_LOOP_2026-12-23/deliverables/exports/CANONICAL_PLAN.md:L340` | 「一輪失敗後僅在 `NOT_APPLIED` 可做一次真正 retry；UNKNOWN 必須先對帳。」 | One retry／UNKNOWN |
| EV45 | `AES_CKRS_LOOP_2026-12-23/deliverables/exports/CANONICAL_PLAN.md:L480` | 「任何必要項 `MISSING/BLOCKED/UNKNOWN` → `HOLD`；不以平均分、CI neutral、skipped、50% 完成度或 AI 共識取代。」 | 四層 Gate 發布 AND |
| EV46 | `AES_CKRS_LOOP_2026-12-23/deliverables/exports/CANONICAL_PLAN.md:L487` | 「同一 effect key 同 payload 重送 → 冪等 no-op；同 key 異 payload → QUARANTINE。」 | 冪等與衝突 |
| EV47 | `AES_CKRS_LOOP_2026-12-23/deliverables/exports/CANONICAL_PLAN.md:L531` | 「回退驗證須實際執行：還原 → 重算 digest → 啟動唯讀入口／最小查詢 → 確認舊版狀態；不是只看備份存在。」 | LKG rollback 真演練 |
| EV48 | `AES_CKRS_LOOP_2026-12-23/deliverables/exports/CANONICAL_PLAN.md:L534` | 「版本撤回 → 下游 stale 傳播 → 重建索引 → 更新交付清單；若含外部作用，先對帳與補償，再回復。」 | Revoke／stale／reconcile 回復 |
| EV49 | `AES_CKRS_LOOP_2026-12-23/deliverables/exports/CANONICAL_PLAN.md:L675` | 「LKG 僅本地候選與 fixture；缺正式 rollback」 | CR-GI-10 缺口 |
| EV50 | `source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:L8035` | 「在同一正式作用及驗收責任域中，不存在競爭性權威或可繞過的平行管線。」 | 唯一作用／驗收法位精義 |
| EV51 | `source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:L8028` | 「跨域合作不得擴張任何一方的原始授權」 | DC03／跨域授權不擴張 |
| EV52 | `source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:L8744` | 「禁止重試，對帳」 | effect.timeout → UNKNOWN_EFFECT |
| EV53 | `source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:L8764` | 「以下 fixture 只驗證有限布林准入，非 Runtime」 | E10 fixture 邊界 |
| EV54 | `source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:L8803` | 「unknown_effect":"RECONCILE_ONLY","max_retries":0」 | 有限 HOLD fixture 不可外推 global rule |
| EV55 | `source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:L8677` | 「本次完成的是文件及架構責任鑑定，不是實際 Runtime 的施工或驗收。」 | E10 成熟度限制 |
| EV56 | `source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:L8808-L8823` | 「所有前置 PASS 且正式批准」 | G01–G14 皆 MISSING 的門檻 |

---

## H. 剩餘未解項與交接

- **CR-GU-07**：SUNF 十六契約／二十四不變量的實機交接、TQAEP／LKG 演練仍 OPEN（U193、U334）。
- **CR-GU-08**：A0–A4 等預算實驗、成本品質門檻、rollback 實測仍 OPEN（U194）。
- **CR-GU-01**：Owner ACK、K0、Oracle、repo commit、版本名冊凍結仍 OPEN（U187）。
- **CR-GI-10**：LKG 僅本地候選／fixture，缺正式 rollback（P675）。
- **Schema 未凍結**：HandoffEnvelope 嚴格聯集、mapping 子結構、EffectReceipt 單一 status 欄與 `attempt_id` 需由正式 schema revision 收斂；本報告僅提出 `CANDIDATE` 裁決。
- **狀態**：本 lane 研究交付 `DONE`；正式 Runtime、handoff 實機、TQAEP、LKG、release 全部仍 `HOLD／MISSING／NOT_RUN`，不得由本報告對外升格。
