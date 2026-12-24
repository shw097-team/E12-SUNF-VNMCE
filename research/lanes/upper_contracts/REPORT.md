# S-V3C｜SUNF 上位契約重寫 lane（`upper_contracts`）

- Lane：`V3-02C / S-V3C upper_contracts`（PLAN `P-SUNF-HMGF-BLUEPRINT-V3-R1`，TASKS `V3-02C`）
- 狀態：`DONE`（僅代表本 lane 研究交付完成）；claim ceiling `TEST_ENV_ONLY`；正式產品／qualification／release 維持 `HOLD`／`FAIL-CLOSED`
- 授權寫入：僅 `research/lanes/upper_contracts/REPORT.md` 與 `result.json`。未修改藍圖、schema、harness、JIT、bundle 或任何其他檔案。
- 操作邊界：全程離線、唯讀來源；未執行或 import 任何來源程式、未跑測試或 verifier、未連網、未讀憑證。
- 本 lane 四項輸入（依任務）：(1) 前版 v2 藍圖 §4–§8 與 §15；(2) 前版 schema v1.2、`sunf_gate.py`、`test_sunf_gate.py`；(3) CANONICAL PLAN、SUNF／E12-CRE 討論的上位契約、不變量與生命週期，以及 AES 1.0.0 active 政策／程式與 PA `assure.py`（僅必要段）；(4) 前輪 fresh review v1–v3 與 red-team R-01～R-20。

---

## 0. Executive summary（本 lane 裁決）

v2 上位契約不是錯在「分域」，而是錯在**把功能角色寫成獨立權威**，且**沒有把已經存在於 AES 1.0.0／AMBP r14／PA-ASES 的具體實作接口寫進契約**。本 lane 的 v3 重寫如下：

| # | v2 現況（含定位） | v3 裁決 |
|---|---|---|
| 0-1 | 權威矩陣把 `ONE ECP／Native PEP`、`ONE TQAEP` 與 AES 並列為「唯一主要權威」（v2 藍圖 §4.2 第 214–215 行）。 | **降為 LegacyAlias（功能角色別名）**；AES 1.0.0 fullstack（orchestrator／RoundGuard／PA-ASES assure／`v1_audit.final_gate`）是唯一工程控制、作用准入、獨立驗收的決策權威。不再有第二套平行 ECP／TQAEP authority。 |
| 0-2 | 雙域表只說「AES 不推導 Runtime lease」；沒有把 AES 的具體機制接入 ECP 功能（v2 §4.3；§7.1）。 | 新增 **功能等價矩陣**：`ECP` ＝ `orchestrator.activate→issue_ticket→issue_grant→verify_grant` ＋ `RoundGuard.effect_*` ＋ Native Host／FDE guard；`TQAEP` ＝ `RRR/ABAR/FSAR` ＋ `orchestrator.verify_accept` ＋ `v1_audit.final_gate` ＋ `pa_ases.assure`。殘餘只保留實際 Provider／OS enforcement 與未簽章主機事實。 |
| 0-3 | `HandoffEnvelope` v1.2 沒有 AES 版本基線、沒有 envelope digest、沒有 domain／subject／scope 綁定（schema `HandoffEnvelope` 79–235）。 | 新增必要 `aes_canonical_binding`（release-pin／ledger-pin／AMBP／PA bundle／bound subject／bound scope）與 `envelope_digest`；`mapped_types` 限縮為 SUNF 十六原生契約；續 ban grant／lease 識別；`requested_authority` 仍只是申請。 |
| 0-4 | `EffectIntent.attempt`／`EffectReceipt.attempt` 是整數 1–2；`EffectReceipt.reconciled_at` 對 `UNKNOWN` 也強制非空；沒有 `mission_id`、`attempt_id`、`retry_count`、`guard_state`、`receipt_digest`（schema 238–437）。 | 直接對接 `RoundGuard` API：`effect_id` 穩定、`attempt_id` 分離、`retry_count∈{0,1}`、guard 狀態 `IN_FLIGHT→APPLIED/UNKNOWN/NOT_APPLIED`；移除整數 `attempt` 欄。**guard `APPLIED` ≠ `APPLIED_VERIFIED`**：仍須 SUNF readback 三件套才可簽有效 receipt。 |
| 0-5 | v2 §7 稱 `ONE ECP`、`ONE TQAEP` 為兩個法位；`ReleaseDecision` 六閘包含 `TQAEP-INDEPENDENT`。 | ECP 與 TQAEP 是**功能名**，不是兩個法位。v3 gate 更名 `AES-ASSURANCE-INDEPENDENT`；`ReleaseDecision` 拒絕 `TQAEP-INDEPENDENT`（legacy alias 不是 gate）；`PRODUCTION` release class 一律 `FAIL_CLOSED`（完整 gate universe 未凍結）。 |
| 0-6 | `LKGManifest` 只有指向式欄位，未綁 AES／PA 交付版本、安裝收據、回滾收據（v2 §8.1；schema 744–840）。 | 新增 `lkg_layer`、`delivery_binding`（release-pin、release zip、ledger-pin、delivery manifest、install receipt、rollback receipt、previous_lkg）、`effect_ledger_checkpoint_digest`、`unresolved_unknown_effects`、`derived_index_build_refs`。保留「effect ledger／history／UNKNOWN 未結不得升格」；PA delivery LKG 只是 artifact LKG，不是 SUNF Runtime LKG。 |
| 0-7 | red-team R-01～R-20 指出多個驗證缺口（治理、owner ack、gate universe、KAF 碰撞、來源 rights 等）。 | 本 lane 僅關閉其中屬於五個上位契約的部分：R-01、R-02、R-03～R-06、R-07～R-09（命名／權威側）、R-10、R-11、R-12（LKG 側）、R-17（宣稱上限）、R-20（唯讀 Oracle 約束在應用側）。其餘缺口保留在 §11 的 OPEN CR，不假裝關閉。 |
| 0-8 | v2 fresh review v3 最終 `ACCEPT_WITH_LIMITATIONS`；F-01～F-05 已修。 | v3 任何 schema／harness 變更都須重跑 strict harness、重綁 `sunf-verify.json` 與 fresh review；本 lane 沒有修改 schema／harness，也不宣稱 v3 已通過 fresh review。 |

**一句話**：v2 說「AES 是唯一工程控制面、SUNF 是唯一 Runtime」；v3 進一步證明並固定「AES fullstack 以具體 API **承接** ECP 與 TQAEP 的**功能**，舊名只作 LegacyAlias；SUNF 域只保留 Runtime 本體、實際 Provider 效果與 readback 事實；兩域以帶 canonical binding 的 typed handoff 對接」。

---

## 1. 方法、已讀範圍與非宣稱

### 1.1 方法

1. **先讀 v2 主藍圖** §4–§8（175–516 行）與 §15（803–836 行），列出五個上位契約在 v2 的欄位、狀態機與拒絕矩陣。
2. **再讀 v2 schema 與 harness**：schema v1.2 全檔 1,010 行；`sunf_gate.py` 301 行；`test_sunf_gate.py` 144 行（查看測試名與結構）。確認 schema 定義的 required 欄位、enum 與 harness 的實際驗證碼。
3. **讀上位來源**：CANONICAL PLAN 的 §03 責任邊界／權威矩陣／`upgrade-contract-v1`／交接契約與 §04（197–330 行）；SUNF 討論 §18 契約／§19 不變量與作用准入／§13.3 PER／§21.2 權威分工／§24 四軸與反例與 release（14429–14818 行必要段）；E12-CRE × E12-KAF 討論的責任分工與映射表（1167–1183、1368–1376 行）；red-team R-01～R-20 與 fresh review v1–v3。
4. **讀 AES 1.0.0 原始碼與政策**：`round_guard.py`（557 行，重點 1–66、171–186、439–530）、`orchestrator.py`（1,339 行，重點 1–32、111–129、316–325、481–497、597–708、831–910、1048–1309）、`stages_v1.py`（338 行，1–30、47–232）、`v1_audit.py`（967 行，1–36、872–967）、`core/policies/{effects,authority,qualification}.md`、`core/release-pin.json`、`core/ledger-pin.json`。
5. **讀 PA-ASES 必要段**：`src/pa_ases/assure.py`（435 行全文）、`src/pa_ases/deliver.py`（重點 95–162、420–470、528–566）、`src/pa_ases/delivery_v1.py`（重點 118–135、211–229、260–283）、`delivery/ROLLBACK.md`、`delivery/RELEASE-2026-12-24-V1.md`、`delivery/BX09-TASKREF-LKG.json`。
6. **比對與設計**：以「功能原意」而非名稱比對（ECP 的功能＝作用准入／租約／effect 狀態守衛；TQAEP 的功能＝獨立 exact-set 驗收），逐一填入 v3 五契約的欄位表、狀態機、拒絕矩陣、v2→v3 diff、schema v3 建議與最小正／負向測試清單。

### 1.2 非宣稱

- 這是**唯讀研究與契約設計**，不是產品測試；所有最小測試是「待 main／schema owner 實作、待執行」的設計，未執行任何一項。
- 本 lane 沒有修改 schema v1.2、`sunf_gate.py` 或藍圖；「schema v3」是建議，不是已存在檔案。
- 未驗證密碼學簽章、principal registry、主機證明、Owner ACK、Production Runtime；AES `authority.md` 明列 `formal release NOT_AUTHORIZED`、`TEST_ENV_ONLY 不得寫成正式資格`（AES `authority.md:9`；`qualification.md:10`）。
- 「AES fullstack 功能承接 ECP／TQAEP」是從程式與政策原文可重算的**功能對應**；AES 自身文件從未使用「取代 ONE ECP／ONE TQAEP」字樣。這是本 lane 的分析裁決，須在主藍圖以「功能承接＋LegacyAlias」措辭表達，不可寫成 AES 文件自稱。

### 1.3 讀取來源清單（bytes／lines／SHA-256 見 `result.json.files_read`）

`files_read` 共 26 檔：v3 run 的 v2 藍圖、schema v1.2、`sunf_gate.py`、`test_sunf_gate.py`；CANONICAL PLAN；SUNF 討論；E12-CRE × E12-KAF 討論；red-team `REPORT.md`；fresh-review v1–v3；AES `round_guard.py`、`orchestrator.py`、`stages_v1.py`、`v1_audit.py`、三份政策、`release-pin.json`、`ledger-pin.json`；PA `assure.py`、`deliver.py`、`delivery_v1.py`、`ROLLBACK.md`、`RELEASE-2026-12-24-V1.md`、`BX09-TASKREF-LKG.json`。

---

## 2. 上位契約重寫主軸（v2 → v3）

### 2.1 三個必須同時成立的命題

1. **SUNF 討論仍是最高上位裁決**：AES 是施工／工程控制責任，SUNF 是運行控制責任，兩者透過正式契約連動、不互相取代（`SUNF...:14669`）。24 不變量中的 INV-04、INV-15、INV-18、INV-19、INV-21、INV-22、INV-23 沒有一條被 v3 取消（`SUNF...:14530,14541,14544,14545,14547,14548,14549`）。
2. **CANONICAL PLAN 的單一架構原則不變**：「一個工程控制面（AES）、一個研究證據面（AES-CKRS）、一個單一登錄（E12-KAF）…一個 Runtime（SUNF-VNMCE）」（`CANONICAL...:201`）。v3 只是把這個原則展開到「ECP／TQAEP 功能由哪個具體模組承接」。
3. **v2 的「嚴格雙域」必須保留且更精確**：AES 的 `ExecutionGrant／LaneLease` 限制誰能在何處施工；SUNF 的 `WorkOrder／EffectIntent／EffectReceipt／QualificationReceipt` 等是 Runtime 域本體。兩者經 typed handoff 對接，但**grant 不跨域變成 lease**、**工程 receipt 不跨域變成產品 readback**。

### 2.2 名詞裁定（v3 固定詞彙）

| v2 用語 | v3 用語 | 定義 |
|---|---|---|
| `ONE ECP／Native PEP`（唯一法位） | **LegacyAlias: `ONE ECP`／`Native PEP`** → 功能 `EFFECT_ADMISSION`／`EFFECT_GUARD` | 作用准入與作用守衛的**功能角色**；實現＝AES 1.0.0 orchestrator＋RoundGuard＋Native Host／FDE guard。不得作為獨立 authority、獨立 domain、獨立 receipt 發行者或 gate id。 |
| `ONE TQAEP`（唯一法位） | **LegacyAlias: `ONE TQAEP`** → 功能 `INDEPENDENT_ASSURANCE` | 獨立 exact-set 驗收的**功能角色**；實現＝AES `stages_v1`（RRR／ABAR／FSAR）＋`orchestrator.verify_accept`＋`v1_audit.final_gate`＋PA-ASES `assure`。 |
| `ONE ECP` + `AES`＝雙權威 | **單一權威堆疊（AES fullstack）＋Native Host enforcement 殘餘** | 決策權威在 AES；執行器（Provider／OS／sandbox）只做 enforcement 與 readback 事實，不是第二決策權威。 |
| 工程驗收 vs 產品驗收（兩條平行權威） | **AES 工程 acceptance（`verify_accept`）＋PA-ASES 獨立 exact-set assurance evidence ＋SUNF readback 語義** | 工程 acceptance 的證據可含 PA 的 assurance record；產品效果是否符合仍以 SUNF 域 readback 為事實，但「獨立驗收」不再有一個叫 TQAEP 的第二權威簽發。 |

> 最重要的一句：**LegacyAlias 是「功能名稱的歷史別名」，不是「第二個可簽發 receipt 的身分」。**

---

## 3. 上位契約 I｜責任邊界與權威矩陣（v3）

### 3.1 v2 的問題

- v2 §4.2 把 `ONE ECP／Native PEP` 與 `ONE TQAEP` 各列一行「唯一主要權威／定位」（v2 藍圖 214–215 行），與 AES 並列。依字面讀，會產生 **AES 工程控制 vs ONE ECP 作用准入 vs ONE TQAEP 獨立驗收** 的三重決策權威。
- v2 §7.1 又寫「不得有繞過它的平行 effect pipeline」、v2 §7.2 又寫 TQAEP 是「域內獨立驗收法位」；這與 AES 已實作的 `orchestrator.verify_accept`、`v1_audit.final_gate`、PA `assure` 形成**同功能、不同名、不同權威**的雙重描述。
- v2 §4.3 只說 AES→SUNF 的 `requested_authority` 只是申請，但沒有說清楚 **AES 的哪個 API 對應 ECP 的哪個功能**，後續接手 AI 無法把「舊名」落在程式上。

### 3.2 功能等價矩陣 A｜ECP（作用准入與作用守衛）→ AES fullstack

| ECP 功能原意（不是名字） | AES 1.0.0 具體實現（可定位） | 功能等價判斷 | 殘餘（不屬 AES 決策權威） |
|---|---|---|---|
| 只有被授權的工程作用可以開始 | `orchestrator.activate`（`orchestrator.py:111-129`）；`issue_ticket`（`:367`）；`issue_grant`（`:481-497`）；`verify_grant`（`:597-708`） | ✔ 有強制 activation、ticket、grant、verification receipt | OS／Provider 的實際放行 |
| 授權在**每次**作用前重驗，不是規劃期一次 | `verify_grant` 回傳 `decision:ALLOW/DENY`＋`reasons[]`＋`digest`；PA strict execute「每次啟動/task/effect 前 `verify-grant`」（`effects.md:6`） | ✔ 執行期重驗 | 無 |
| 授權不可 self-issued、不可篡改 | `verify_grant` 檢查 `kind=="EXECUTION_GRANT"`、digest 重算（`orchestrator.py:605-609`）；AES 僅由 orchestrator `issue_grant` 發行並以 `issuer=actor` 記錄（`:544`），呼叫端無法自簽；harness 結構模型 `sunf_gate.admit_effect` 另擋 `issuer==subject`（`GATE:89`）；`authority.md:3` Single Owner | ✔ | 密碼學簽章／principal registry 未在主機層驗證 |
| 授權有 scope／TTL／task／lane 邊界 | `verify_grant`：`WRONG_TASK`／`WRONG_LANE`／`WRONG_WRITE_SCOPE`、grant `expires_at`、lease `expiry`（`:626-668`）；`_require_active_grant_for_ticket`（`:316-325`） | ✔ | Provider 端 sandbox 的實際 scope 執行 |
| 每個作用有穩定 effect 身分、分離 attempt | `round_guard.RoundGuard.effect_begin(mission_id,effect_id,attempt_id)`（`round_guard.py:447-474`）；`effects.md:4` 的 `effect_id` 公式 | ✔ | — |
| 未知效果不可重試，只能對帳 | `effect_unknown`→`UNKNOWN`（`:494-507`）；再 `effect_begin` 拋 `UNKNOWN_BLOCKS_RECONCILE`（`:464-465`）；`effect_reconcile` 僅 `UNKNOWN` 可呼叫且需非空 `evidence`（`:509-522`） | ✔ | Provider 的實際效果查詢契約（`SUNF:14517`） |
| NOT_APPLIED 只允許一次真正重試 | `effect_begin` 在 `NOT_APPLIED` 且 `retry_count<1` → `retry_count+1`；否則 `RETRY_EXHAUSTED`（`:468-473`）；`effects.md:5` | ✔ | — |
| 同效果重送冪等，異內容隔離 | `effect_begin` 在 `APPLIED` 回 `reused:true`（`:462-463`）；`effect_complete` 冪等回 `reused:true`（`:487-488`）；SUNF 層 `reconcile_effect` 做同 key 異 payload／scope → `QUARANTINE` | ✔（需兩層並用；guard 以 `effect_id` 為鍵，非 `idempotency_key`） | — |
| 作用結果需可核驗的 readback | guard 只記狀態與 `evidence` 字串，**不記 readback digest**；readback 三件套由 SUNF 契約／`EffectReceipt` 層強制 | ⚠ 功能由 **AES 狀態機＋SUNF 契約層** 共同承接；不可說 guard 單獨完成 | Provider 回傳的 readback 事實 |
| 失效授權立即作廢（fencing） | `verify_grant` 比對 `lease.fencing_token==grant.fencing_token`（`:656-662`）；`lane_leases.state=ACTIVE`；MISSION accept 時批次 `REVOKED/RELEASED`（`:1265-1282`） | ✔ | 主機單調時鐘／外部 fencing 邊界（`round_guard.py:3-5` 自承「not a security boundary」） |

**判斷**：ECP 的功能原意——准入、授權、租約、邊界、重驗、effect 狀態、UNKNOWN 對帳、一次重試、fencing、唯一 writer——在 AES fullstack 的 **orchestrator＋RoundGuard** 中都有對應實作。AES 文件自己說「The orchestrator … never executes the user's business effect itself」（`orchestrator.py:1-7`），所以「AES 全棧」必須理解為 **AES 控制面＋Native Host／FDE guard／Provider 實際執行** 的整條鏈；決策權威仍只有 AES。

### 3.3 功能等價矩陣 B｜TQAEP（獨立驗收）→ AES fullstack

| TQAEP 功能原意 | AES 1.0.0／PA-ASES 具體實現（可定位） | 功能等價判斷 | 殘餘 |
|---|---|---|---|
| 驗收者必須與作者分離（禁止自簽、自驗） | `stages_v1`：`reviewer_context_id == maker_context_id` → `REVIEW_SELF_REVIEW`（`stages_v1.py:76-77`、`:170-171`）；權威旗標強制 `fresh_context/read_only/no_repair/no_terminal`（`:97-108`、`:172-178`）；`authority.md:3`、`stages_v1.py:28` `REVIEW_AUTHORITY="REVIEW_ONLY_NO_REPAIR_NO_TERMINAL"` | ✔ 以 context 分離＋唯讀／不修補／不 terminal 強制 | canonical principal registry／密碼學簽章；context id 由呼叫端提供 |
| 三階段分離（需求→架構→最終） | `RRR / ABAR / FSAR`（`stages_v1.py:12`）→ `RRR_ADMITTED`／`ABAR_ADMITTED`／`FSAR_ACCEPTED`（`:213-217`） | ✔ | — |
| ABAR 必須覆蓋完整 12 軸 | `ABAR_AXES`（`stages_v1.py:13-26`）；少一軸 → `ABAR_AXES_INCOMPLETE`（`:85-86`、`:179-182`） | ✔ | — |
| 收據綁 subject／plan／oracle digest 與 fresh raw | `verify_review_receipt` 重算 `receipt_digest`、`raw_digest`、檢查 subject/plan/oracle digest、stale、expiry（`stages_v1.py:150-199`）；`verify_accept` 檢查 `test_raw_sha256`（`orchestrator.py:1085-1088`） | ✔ | raw 必須是實際存在檔案（`:87-96`） |
| exact-set 驗收（少跑／跳跑／多跑／重複／替換皆拒） | `verify_accept`：`exact_cases` 非空唯一字串（`orchestrator.py:1072-1076`）；TASK/PHASE 必須在凍結 oracle `AMBP/acceptance/cases.tsv`（`:1090-1106`）；MISSION 必須 `set(exact_cases)==set(full_result.required_cases)`（`:1120-1141`）；PA `assure.readiness`／`run_exact_set`／`consume` | ✔ | oracle 內容由 PA-ASES / AMBP 主權決定，AES 只讀（`authority.md:4`） |
| 驗收只有單一寫入者、終態不可重複被別人寫 | `verify_accept` 是 `mission_states=ACCEPTED` 唯一寫入者（`orchestrator.py:1265-1305`）；同 binding 重送 `reused:true`（`:1207-1222`）；`ACCEPTANCE_BINDING` 生成（`:1232-1263`） | ✔ | 正式主機簽章未驗（`host_authenticity_verified: False`，`:1250`） |
| 獨立覆核者（fresh-context）與治理閘 | `v1_audit.final_gate`：13 個 required audits、checker-negative-tests、FSAR fresh review、reviewer≠maker（`v1_audit.py:17-32,895-955`）；有任何 error → `FAIL_CLOSED` 並列 `blocking_findings`（`:958-966`） | ✔（結構層；claim ceiling `TEST_ENV_ONLY`） | 非 host-attested；`v1_audit` 不接受以文件代替真審計 |
| PA-ASES 的 exact-set 獨立覆裁（consumer-side re-adjudication） | `assure.consume`：「consumer-side independent re-adjudication … no self-report trust」（`assure.py:179-188`）；foreign generator／foreign receipt → 拒（`:200-214`）；`SUMMARY_NOT_PASS`、`EXACT_SET_MISMATCH`、`STALE_OR_FOREIGN_SUBJECT`、`SKIP`、`SYNTHETIC_ECHO`、`EXPECTED_TAMPER`、`RECEIPT_TAMPER`、`RAW_MISMATCH`（`:218-349`） | ✔ 這是「驗收者不信任被測者自報」的機制核心 | — |
| 不得以平均分抵銷、不得只信 CI tick | `assure.gate_run`：skipped／cancelled／missing／needs-fail 都 blocking（`assure.py:358-385`）；`check_aggregate` 每 check 要 sha256＋source（`:388-405`）；`verify_producer` 拒絕 `product_claim` 自報（`:409-424`）；SUNF 四軸不得平均（`SUNF:14763`） | ✔ | — |

**判斷**：TQAEP 的功能原意——獨立、非自簽、exact-set、唯讀、不修補、不寫 terminal、證據綁定、fail-closed——在 AES `stages_v1`＋`orchestrator.verify_accept`＋`v1_audit.final_gate`＋PA `assure` 中都有結構化實現。**AES 文件沒有把它命名為「TQAEP」，所以 v3 只能用 LegacyAlias 指向它，不能捏造 AES 自稱取代 TQAEP。**

### 3.4 v3 權威矩陣（取代 v2 §4.2 的第 203–216 行）

| 角色 | 唯一決策權威／定位 | 可產出／可做 | 明確不可做 |
|---|---|---|---|
| **Owner／GENIE** | 人類最終決策、K0、Frozen Oracle、範圍／預算／權利／高風險例外／最終升格 | 核准、升格、release、Owner ACK | 不得被 AI 自評、CI 綠燈、平均分或 local harness 取代 |
| **AES 1.0.0（orchestrator＋RoundGuard＋stages_v1＋v1_audit）** | **唯一工程控制、作用准入、effect 狀態守衛、獨立驗收寫入權威** | GoalCard／PlanRevision／LaneMatrix／activation／ticket／grant／LaneLease／grant verification receipt／effect state／review admission／ACCEPTANCE_BINDING／final gate | 不執行使用者的業務效果；不簽產品 qualification；不修改 PA oracle；不取代 Owner |
| **AES-CKRS** | 唯一研究／證據服務 | ResearchBrief、O0–O8、EvidenceClaim、反證、report audit、manifest | 不授予作用權、不升格 ACTIVE、不簽 TQAEP 功能；但不能被當成 engineering acceptance grant |
| **PA-ASES／AMBP（原始主權）** | 需求／規格／驗收 oracle、exact-set runner、assurance record 的來源主權 | AMBP 藍圖／cases.tsv、readiness、run_exact_set、consume、gate_run、check_aggregate、verify_producer、delivery manifest／install readback／rollback | 不因 AES 改變 expected／Oracle／trust-root（`authority.md:4`）；不自簽 product qualification |
| **12-EDD／E12-CTFE** | 領域語義／數理編譯 | typed records、IR0–IR4、AFC 候選、math guard | 不作用、不自驗收、不建第二 compiler／IR／Runtime |
| **E12-KAF** | 單一知識 Registry | append-only record、五 facet、lineage、staleness、重建投影 | 不成為第二知識權威或簽發權限 |
| **FDE／Codex Native／Provider（Native Host）** | 受權施工與**實際效果／readback 事實來源** | 於 grant/scope 內 diff、tests、raw receipts；提供 Provider receipt 與實際讀回 | 不決策准入、不自簽 acceptance、不成為第二權威；未獲 grant 不得寫 |
| **SUNF-VNMCE（Runtime 域本體）** | 正式 Runtime 的**契約集／狀態語義／效果語義／readback 需求**（非第二決策權威） | MHC 共同契約、十六原生契約的型別、readback 規格、效果 ledger 語義、LKG 需求與 Runtime 狀態機 | 不得另建第二 ECP／TQAEP 權威、第二 grant、第二 acceptance 寫入者 |
| **LKG（不是行為者）** | Owner／原生升格權威控制的不可變 last-known-good 快照 | 保存 accepted baseline、manifest、digest、version pointer、rollback ref、effect-ledger checkpoint | 不自行決策；不得被 RSI／trainer／agent 覆寫；不得以備份代替演練 |
| **LegacyAlias: ONE ECP／Native PEP／ONE TQAEP** | **非權威**（功能角色歷史別名） | 僅可出現在歷史資料、crosswalk 顯示、遷移註記 | 不得在 schema `issuer_authority`／`gate_id`／`from_domain`／`to_domain`／`required_gates` 中出現；不得簽收據；不得作為第二 runtime／第二 pipeline |

**雙權威禁令（必須寫進 v3 §4.4）**：

1. 不建立第二套 `execution_grants`／`lane_leases`／effect ledger／acceptance bindings 資料庫或第二寫入者。
2. 不在 SUNF 域建立 `ecp_grants`／`tqaep_receipts` 之類的第二權威表；SUNF 域只保存 readback 事實與 Runtime 狀態。
3. 不接受 legacy 名作為 `issuer_authority`、`issuer_principal`、`gate_id`、`required_gates[].gate_id`、`from_domain`、`to_domain`、`mapped_types[]`、`authority` 列舉值。
4. 不以 AES `LaneLease`／`requested_authority`／`requested_effect` 代替效果 dispatch 前的 `verify_grant`；不以工程 `GateReceipt`／`verify_accept` 的 PASS 代替 readback。
5. 不由同一 principal／同一 context 自簽（AES 層已以 `reviewer_context_id != maker_context_id` 實作；v3 schema 必須同步）。
6. PA-ASES 的 oracle／expected／trust-root 不被 AES 修改；AES 只讀並用其 assurance record 作證據。

### 3.5 精確接口：SUNF 域與 AES 域（取代 v2 §4.3 的表）

| 項目 | AES 工程域（AES 1.0.0／PA-ASES） | SUNF Runtime 域（本體／事實） | 介面規則（v3） |
|---|---|---|---|
| 決策權威 | 唯一：AES orchestrator／RoundGuard／v1_audit | 無第二決策權：只有契約、狀態語義、readback 需求 | 兩域不得各自解讀同一 effect 的最終狀態；以 `EffectReceipt` receipt 的字面值為唯一跨域投影 |
| 授權物件 | `EXECUTION_GRANT`／`lane_leases`（含 `fencing_token`） | 域內 policy 名詞 `Permit(a)` 的七項 | **AES grant 不是 Runtime permit**；SUNF 七項 Permit 以「AES 檢查結果＋readback 事實」作為輸入；不得只由 grant 推導 |
| 誰執行 | orchestrator 只發票據／記收據；FDE、Native Host、Provider 才實際作用 | Provider／Receiver 回報 `observed_outcome` 與 readback | AES 不直接作用；Provider 則不是決策權威 |
| 驗收 | `verify_accept` 是 `mission_states=ACCEPTED` 的唯一寫入者；`v1_audit.final_gate` fail-closed | Runtime 效果的 `APPLIED_VERIFIED` 需要實際 readback triple | 「工程 ACCEPTED」≠「產品效果已驗證」；`ACCEPTANCE_BINDING` 不得當 `QualificationReceipt` 用 |
| 收據 | `GRANT_VERIFICATION_RECEIPT`、`AES_RESULT_RECEIPT`、`AES_V1_REVIEW_RECEIPT`、`ACCEPTANCE_BINDING`、`AES_V1_FINAL_GATE`、`PAASES_ASSURANCE_RECORD`、`PAASES_INSTALL_RECEIPT`、`PAASES_ROLLBACK_RECEIPT` | `EffectIntent`、`EffectReceipt`、`QualificationReceipt`（SUNF 原生契約型別） | 型別不混用；跨域以 `HandoffEnvelope` 傳 typed refs 與 digest，consumer 自建原生型別 |
| 跨域通道 | AES→SUNF：`HandoffEnvelope`＋`aes_canonical_binding` | SUNF→AES：`EffectReceipt`／readback 證據為新一輪 Research/Plan／RechartProposal 輸入 | 單向 typed request；回饋只能回流為候選，不得直接改 grant／Oracle |
| 不能推導 | `ExecutionGrant`／`LaneLease` 推不出 Runtime permit／lease | `EffectReceipt`／readback 推不出工程 grant／已受權 | 兩域僅以 digest-bound typed refs 相連 |

**有效授權交集公式不變**：`A_effective ⊆ A_sender ∩ A_receiver ∩ A_work_order ∩ A_scope ∩ A_valid_runtime_lease`，但 v3 注明「其中 `A_valid_runtime_lease` 由 AES `lane_leases`（`state=ACTIVE`、`expiry>now`、`fencing_token` 相符）與 Provider 端 enforcement 共同決定」。

---

## 4. 上位契約 II｜跨域 HandoffEnvelope v3

### 4.1 定位（不變）

`HandoffEnvelope` 仍是 **typed adapter／交接申請**，不是 SUNF 十六原生契約之一，也不是權限授予。`requested_authority ∈ {NONE, READ_ONLY, ENGINEERING_BUILD, RUNTIME_EFFECT}` 只是申請；`authority_granted` 必須 `const false`。接收端必須以 mapper 顯式轉成原生型別；缺映射即 `HOLD／DENY`。

### 4.2 v1.2 → v3 必要欄位表

v3 `schema_version` 建議 `const 3`（新檔 `sunf-hmgf-contract-v3.schema.json`；舊 v1.2 檔只作歷史，不得與 v3 混驗）。以下「新增」是 v3 新 required；右欄是對應的 v1.2 欄位狀態。

| 欄位 | v3 型別／限制 | 語意與檢查 | v1.2 狀態 |
|---|---|---|---|
| `schema_version` | const `3` | 非 3（含 `true`）→ `REJECT` | v1.2：const 1 |
| `kind` | const `HandoffEnvelope` | 嚴格解碼 | 不變 |
| `handoff_id` | non-empty string | 唯一；同 ID 同 digest 重送 → idempotent no-op；同 ID 異 digest → `QUARANTINE` | 不變 |
| `from_domain`／`to_domain` | enum 8 域（AES、AES-CKRS、12-EDD、E12-CTFE、E12-KAF、PA-ASES、FDE、SUNF-VNMCE） | 兩端不同；**不新增 ECP／TQAEP 域** | 不變 |
| `work_order_ref` | non-empty ref | 固定工作單；不是授權 | 不變 |
| `subject_digest` | 64-hex SHA-256 | **v3 公式**：`sha256("sunf-hmgf-v3:subject\x00" ‖ canonical_json(subject_payload))`；consumer 由 `inputs`／typed refs 重算並比對；不符 → `REJECT` | v1.2 只驗 hex 形狀；v2 §5.3 才要求重算 |
| `scope_ref` | non-empty ref | 作用範圍 ID | 不變 |
| `scope_digest` | 64-hex | **v3 公式**：`sha256("sunf-hmgf-v3:scope\x00" ‖ canonical_json({scope_ref,from_domain,to_domain,allowed_mapped_types,write_scope,read_set}))`；不得大於來源 work order scope；超集 → `HOLD` | v1.2 只驗 hex 形狀 |
| `contract_versions` | array（minItems 1，unique），元素 `{contract, version}`；`contract` ∈ 十六原生契約 enum；`version` 非空 | 來源與目標契約 pin；不在 enum／版本衝突／mutable tag → `REJECT／HOLD` | v1.2：`contract` 任意字串 |
| `mapped_types` | array（minItems 1，unique），元素 ∈ **SUNF 十六原生契約 enum** | 未列／未映射／legacy 名 → `HANDOFF_UNMAPPED_TYPE`（`HOLD`）；若包含 `EffectIntent` 則 `readback_plan_ref` 必填（見 `readback_plan_ref` 列） | v1.2：任意字串，只靠 harness 比對 registry |
| `readback_plan_ref` | 條件式：`mapped_types` 含 `EffectIntent` 或 `requested_authority=="RUNTIME_EFFECT"` 時必填 non-empty ref；否則可省略 | 缺 → `HOLD`（`READBACK_PLAN_MISSING`）；不得只寫 `requested_effect` 而無 readback 計畫 | v1.2 無 |
| `inputs`／`outputs` | string refs（unique） | 只放 typed refs／digest；不得放密鑰、未授權 bytes | 不變 |
| `evidence_refs` | string refs（unique，minItems 1 建議） | 可重算證據；不是授權 | v1.2 允許空 |
| `open_crs` | string refs（unique） | 任何 blocking CR 在列 → `HOLD` | 不變 |
| `requested_authority` | enum `NONE／READ_ONLY／ENGINEERING_BUILD／RUNTIME_EFFECT` | **只是申請**；不可由它推導有效授權 | 不變 |
| `authority_granted` | const `false` | 任何 true → `REJECT` | 不變 |
| **`aes_canonical_binding`** | object（見 §4.3；`additionalProperties:false`） | **新增必要**；缺任一子欄 → `REJECT`；綁定／pin 不符 → 見 §4.3 | **v1.2 無** |
| **`envelope_digest`** | 64-hex SHA-256 | `sha256("sunf-hmgf-v3:handoff\x00" ‖ canonical_json(envelope 去掉 envelope_digest 後的全部欄位))`；consumer 重算；不符 → `HANDOFF_TAMPER`（`REJECT`） | **v1.2 無** |
| `issued_at`／`expires_at` | UTC ISO-8601 `...Z` | `issued_at ≤ now < expires_at`；過期 → `REJECT`；不得以到達時間自動續期 | 不變 |

**續 ban 的欄位（出現在 handoff 即 `REJECT`／`HANDOFF_CANNOT_CARRY_GRANT`）**：`grant_ref`、`lease_ref`、`execution_grant`、`runtime_lease`、`delegated_permissions`（v1.2）；**v3 新增 ban**：`grant_id`、`lease_id`、`activation_id`、`ecp_ref`、`native_pep_ref`、`tqaep_ref`、`tqaep_gate_ref`、`assurance_receipt`、`ecp_permit`。理由：交接待遞交的只能是版本／內容 digest 與 typed refs；任何 grant／lease／授權識別或 legacy 權威名，都可能被下游誤當授權。若需溯源 activation，只能寫在 `evidence_refs[]` 的 opaque ref 字串裡，且不得被 mapper 當 authority。

### 4.3 `aes_canonical_binding`（v3 新增物件，`additionalProperties:false`）

| 子欄位 | 型別 | 意義與重算方式 | 不符時 |
|---|---|---|---|
| `aes_version` | enum `["1.0.0"]` | 對齊 `AES/core/release-pin.json` 的 `version`（`release-pin.json:4`） | `REJECT` |
| `build_revision` | non-empty string（候選 pin `loop1-20261224`） | 對齊 `release-pin.json` 的 `build_revision`（`:5`） | `REJECT` |
| `release_pin_digest` | 64-hex | **raw bytes** SHA-256 of `AES/core/release-pin.json`；consumer 以本地 pin 檔重算 | 不符 → `AES_RELEASE_PIN_MISMATCH`：本地 baseline 漂移 → `STALE`→`HOLD`（不可默默接受） |
| `release_zip_sha256` | 64-hex | 等於 `release-pin.json.sha256` 的值（`:7`，bundle zip 94116842…）；不是由 consumer 重算 zip，只是 pin 交叉比對 | 不符 → `AES_RELEASE_PIN_MISMATCH` |
| `ledger_pin_digest` | 64-hex | raw bytes SHA-256 of `AES/core/ledger-pin.json` | 不符 → `AES_LEDGER_PIN_MISMATCH` → `STALE`／`HOLD` |
| `ledger_digest` | 64-hex | 等於 `ledger-pin.json.ledger_digest` 的值（`:4`） | 不符 → `AES_LEDGER_PIN_MISMATCH` |
| `ambp_bundle_digest` | 64-hex | AMBP r14 bundle 的 digest（本次執行環境以 `assurance/toolchain`／bundle 收據實測值填入；本 lane 未讀該檔，**不填具體值**） | 不符 → `AMBP_BUNDLE_MISMATCH` → `HOLD` |
| `pa_bundle_revision` | non-empty string（候選 pin `2026.12.23-r14`） | PA-ASES bundle 修訂 | 不符 → `PA_BUNDLE_MISMATCH` → `HOLD` |
| `pa_bundle_digest` | 64-hex | PA-ASES `bundle_digest`（由 `bundle.json` 填；本 lane 未讀具體值，故只定義欄位） | 不符 → `PA_BUNDLE_MISMATCH` → `HOLD` |
| `bound_subject_digest` | 64-hex | **必須等於** envelope 的 `subject_digest` | 不符 → `AES_BINDING_SUBJECT_MISMATCH` → `REJECT` |
| `bound_scope_digest` | 64-hex | **必須等於** envelope 的 `scope_digest` | 不符 → `AES_BINDING_SCOPE_MISMATCH` → `REJECT` |

**規則**：

1. `aes_canonical_binding` 是**版本、內容、基線的證明**，不是權限；不可包含 grant／lease 識別或 activation id。
2. `subject_digest`／`scope_digest` 必須由 canonical payload 重算且與 `aes_canonical_binding` 內的 bound copy 一致；consumer 不接受「只驗 hex 形狀」。
3. 任一 pin 檔在本機不存在或無法讀取 → `HOLD`（`AES_BASELINE_MISSING`），不得以「檔案不存在」判 `ALLOW`。
4. 同一 `handoff_id` 重送且 `envelope_digest` 相同 → `IDEMPOTENT_NOOP`（只記一次）；同 ID 異 digest → `QUARANTINE`。
5. `envelope_digest` 計算時不包含 `envelope_digest` 本身；canonical_json = UTF-8、鍵排序、無多餘空白（與 AES `canonical_digest` 同構）。

### 4.4 Handoff 狀態機（v3）

```text
DRAFT
  └─ strict decode(v3) + digest(subject/scope/envelope/aes_canonical_binding)
       ├─ 缺欄／未知欄／型別錯／schema_version≠3／authority_granted≠false／legacy 欄位
       │        → REJECT
       ├─ envelope_digest 或 bound subject/scope 不符 → REJECT（tamper）
       ├─ 本地 release-pin／ledger-pin／bundle pin 不符或不可讀 → STALE → HOLD
       └─ PREFLIGHT PASS → ACCEPTED_AS_DATA（≠ 授權；不得產生 effect）
            └─ consumer mapper（顯式，只接受 mapped_types ∈ SUNF-16）
                 ├─ 無 mapper／型別未列／缺 readback_plan_ref（EffectIntent 或有 RUNTIME_EFFECT）
                 │        → HOLD
                 ├─ 有 blocking open_crs／上游 STALE／REVOKED → HOLD
                 └─ MAPPED_TO_NATIVE（consumer 自建 WorkOrder／EffectIntent／…）
                      └─ CONSUMED
any state: 同 handoff_id 重送同 envelope_digest → IDEMPOTENT_NOOP
           同 handoff_id 異 digest → QUARANTINE（不得覆寫）
```

### 4.5 Handoff 拒絕矩陣（v3 增補）

| 條件 | 結果 | 代碼 |
|---|---|---|
| 缺任一 v3 required 欄（含 `aes_canonical_binding`、`envelope_digest`） | `REJECT` | `MISSING_<field>` |
| `schema_version` 非整數 3／`kind` 非 `HandoffEnvelope` | `REJECT` | `HANDOFF_KIND_OR_VERSION` |
| 任一 ban 欄位（grant／lease／activation id／legacy 名／assurance receipt） | `REJECT` | `HANDOFF_CANNOT_CARRY_GRANT`／`HANDOFF_LEGACY_ALIAS_AS_AUTHORITY` |
| `authority_granted` 非 `false` | `REJECT` | `HANDOFF_CANNOT_GRANT_AUTHORITY` |
| `subject_digest`／`scope_digest` 重算不符；`envelope_digest` 不符 | `REJECT` | `HANDOFF_SUBJECT_DIGEST`／`HANDOFF_SCOPE_DIGEST`／`HANDOFF_TAMPER` |
| `bound_subject_digest`／`bound_scope_digest` 與 envelope 不一致 | `REJECT` | `AES_BINDING_SUBJECT_MISMATCH`／`AES_BINDING_SCOPE_MISMATCH` |
| `release_pin_digest`／`ledger_pin_digest`／bundle digest 與本機 pin 不符 | `STALE` → `HOLD` | `AES_RELEASE_PIN_MISMATCH`／`AES_LEDGER_PIN_MISMATCH`／`AMBP_BUNDLE_MISMATCH` |
| `mapped_types` 不在 SUNF-16 enum、重複、空 | `REJECT`（schema）／`HOLD`（未映射） | `HANDOFF_MAPPED_TYPES_MISSING`／`HANDOFF_UNMAPPED_TYPE` |
| `mapped_types` 含 `EffectIntent` 或 `requested_authority=="RUNTIME_EFFECT"` 但無 `readback_plan_ref` | `HOLD` | `READBACK_PLAN_MISSING` |
| `contract_versions` 空／重複／未知 contract／版本不相容 | `REJECT`／`HOLD` | `HANDOFF_CONTRACT_VERSIONS`／`CONTRACT_VERSION_MISMATCH` |
| `requested_authority=="RUNTIME_EFFECT"` 而 consumer 未另取 Runtime 准入 | `DENY`（不是 `ACCEPTED`） | `RUNTIME_ADMISSION_REQUIRED` |
| 同 ID 同 digest 重送 | idempotent no-op | `IDEMPOTENT_NOOP` |
| 同 ID 異 digest | `QUARANTINE` | `HANDOFF_ID_DIGEST_CONFLICT` |
| 任何下游把 `authority_granted=false` 的 handoff 當有效 permission | `BLOCK`（設計缺陷） | `HANDOFF_TREATED_AS_AUTHORITY` |

---

## 5. 上位契約 III｜Effect / Readback / Reconcile v3

### 5.1 定位：兩層不可混同

v3 明確拆成兩層，並以 AES 1.0.0 原始碼為第一層的唯一狀態機：

1. **Guard 層（AES `RoundGuard`）**：`effects` 表（欄位 `effect_id, mission_id, attempt_id, state, retry_count, reason, evidence, updated_at`）是 effect attempt 生命週期的唯一決策狀態機。它由 `effect_begin`／`effect_complete`／`effect_unknown`／`effect_reconcile`／`effect_status` 操作（`round_guard.py:439-529`）。
2. **SUNF 語義層（`EffectIntent`／`EffectReceipt`）**：描述「意圖是什麼、Provider 實際回了什麼、readback 是什麼」。`observed_outcome` 是 SUNF 域的效果判定；它必須與 guard 層狀態一致，但**不得由 guard 的 `APPLIED` 直接推得 `APPLIED_VERIFIED`**。

**關鍵句**：`guard_state="APPLIED"` 只代表 AES 本地狀態機認為 attempt 完成；`APPLIED_VERIFIED` 只在 readback 三件套（`readback_ref`、`readback_digest`、`readback_observed_at`）＋`provider_receipt_ref`＋`observed_digest` 全部存在且彼此一致時才成立。`round_guard.py:1-5` 自承「Local SQLite gives atomic reservation on one host. It is not a security boundary」，所以 guard 永遠不是 readback 的替代品。

### 5.2 `EffectIntent` v1.2 → v3 欄位表

| v1.2 欄位（schema 238–330） | AES guard／AES API 對應 | v3 欄位與規則 |
|---|---|---|
| `schema_version` const 1 | — | const **3** |
| `kind` const `EffectIntent` | — | 不變 |
| （無） | `effects.mission_id` | **新增 `mission_id`**（non-empty string）；必須與多數 effect API 的 mission_id 相同；跨 mission 重用 `effect_id` → `EFFECT_MISSION_MISMATCH` |
| `effect_id` | `effects.effect_id`（PK） | 保留；**須符合 `effects.md:4` 的穩定身分**：`effect_id=sha256(scope｜goal_digest｜logical_operation｜target｜semantic_input_digest)`，不含 plan/lane/attempt；retry 不更換 |
| `idempotency_key` | guard **不存**此欄 | 保留；由 SUNF 語義層與 effect ledger 強制；同 key 異 payload／scope → `QUARANTINE`（見 5.6 規則 C6） |
| `handoff_ref` | — | 保留；須指向 v3 `HandoffEnvelope` 且其 `mapped_types` 含 `EffectIntent`、`envelope_digest` 已驗；否則 `HOLD` |
| `grant_ref` | `GRANT_VERIFICATION_RECEIPT.grant_id` | 保留，但 v3 定義為 **AES `EXECUTION_GRANT.grant_id`**；dispatch 前必須有 `verify_grant` 回 `ALLOW` 的 receipt（`decision=="ALLOW"`、`reasons==[]`）；不得接受 runtime lease。`runtime_lease_ref`、`ecp_permit_ref` → `REJECT` |
| `receiver_id` | — | 保留 |
| `payload_digest` 64-hex | — | 保留；retry 必須相同 |
| `scope_digest` 64-hex | — | 保留；必須等於 handoff `scope_digest`／binding；retry 必須相同 |
| `requested_effect` | — | 保留 |
| `scope {scope_id, targets[], may_effect}` | grant 的 `write_scope`／`_scope_covers` | 保留；額外要求 `scope.targets ⊆ grant 範圍`（以 `GRANT_VERIFICATION_RECEIPT` 的 `write_scope`／scope 紀錄為準）；`may_effect:false` 時不得產生 effect |
| `attempt`（integer 1..2） | —（guard 用字串） | **刪除**；改用 **`attempt_id`**（non-empty string）＋ **`retry_count`**（integer 0 或 1）。`attempt` 再出現 → `LEGACY_ATTEMPT_FIELD`（`REJECT`） |
| `created_at` | — | 保留；persist **先於** dispatch |
| （無） | — | **新增 `attempt_id`**：非空字串，每次 attempt 必須新值；retry 不得沿用舊 attempt_id |
| （無） | `effects.retry_count` | **新增 `retry_count`**：integer ∈ {0,1}；首次為 0；只有 `observed_outcome=="NOT_APPLIED"` 且已有 reconcile evidence 才可為 1 |

v3 另 ban：`attempt`、`runtime_lease_ref`、`ecp_ref`、`ecp_permit_ref`、`native_pep_ref`、`tqaep_ref`（`additionalProperties:false` 已擋多數；gate 必須以明確代碼回報，便於負測）。

### 5.3 `EffectReceipt` v1.2 → v3 欄位表

| v1.2 欄位（schema 332–437） | AES guard 欄位 | v3 欄位與規則 |
|---|---|---|
| `schema_version` const 1 | — | const **3** |
| `kind` const `EffectReceipt` | — | 不變 |
| （無） | `effects.mission_id` | **新增 `mission_id`** |
| `effect_id` | `effects.effect_id` | 保留；須與 intent 同 |
| `idempotency_key` | —（guard 不存） | 保留 |
| `intent_ref` | — | 保留；指向已存在 `EffectIntent`（digest 綁定） |
| `grant_ref` | `effects` 無此欄（intent 有） | 保留；＝ AES grant id |
| `receiver_id` | — | 保留 |
| `payload_digest`／`scope_digest` 64-hex | — | 保留；須與 intent 同 |
| `provider_receipt_ref` | — | 保留；`APPLIED` 時必填 |
| `observed_outcome`（enum APPLIED／NOT_APPLIED／UNKNOWN） | `effects.state`（外加 IN_FLIGHT） | 保留作 **SUNF 語義判定**，但增加跨欄規則：必須等於 `guard_state`；不一致 → `GUARD_OUTCOME_CONFLICT`（`QUARANTINE`） |
| （無） | `effects.state` | **新增 `guard_state`** enum `["APPLIED","UNKNOWN","NOT_APPLIED"]`；`IN_FLIGHT` 時**不得**有 receipt；由 `effect_status` 讀出後填 |
| `observed_digest`（string｜null, 64-hex） | — | 保留；`APPLIED` 時必填 64-hex |
| `readback_ref`（string｜null） | — | 保留；`APPLIED` 時必填非空 |
| `readback_digest`（string｜null, 64-hex） | — | 保留；`APPLIED` 時必填 |
| `readback_observed_at`（string｜null） | — | 保留；`APPLIED` 時必填 UTC `...Z` |
| `attempt`（integer 1..2） | `effects.attempt_id` | **刪除**；改 **`attempt_id`**（non-empty string）＋ **`retry_count`**（integer 0 或 1）；`attempt_id` 須等於 guard 列值，不等 → `STALE_ATTEMPT` |
| `reconciled_at`（必填 datetime） | `effects.updated_at` 對應 reconcile 時點 | 改 **nullable**：`observed_outcome ∈ {APPLIED, NOT_APPLIED}` 時必填且非 null；`observed_outcome=="UNKNOWN"` 時必須 null（尚未對帳）；違反 → `RECONCILE_TIME_CONFLICT` → `SAFE_HOLD` |
| （無） | `effects.evidence` | **新增 `reconcile_evidence_ref`**（string｜null）：`NOT_APPLIED` 時必填非空；`APPLIED` 若經 `effect_reconcile` 亦必填；只接受指向可重算 evidence artifact 的 ref，不接受自由文字斷言 |
| （無） | `_receipt_digest` | **新增 `receipt_digest`** 64-hex：對 receipt 去掉 `receipt_digest` 後 canonical_json 的 SHA-256；不符 → `RECEIPT_TAMPER`（`REJECT`） |

### 5.4 AES API 對映表（`round_guard.RoundGuard`）

| AES API（`round_guard.py`） | 前置條件 | 成功回傳 | `GuardError` 代碼 → 契約處置 |
|---|---|---|---|
| `effect_begin(effect_id, mission_id, attempt_id)` `:447-474` | 三個字串非空；mission 存在；有 **exactly one active activation**（`_require_activation`）；effect 不存在，或 `NOT_APPLIED` 且 `retry_count<1`；不得 `IN_FLIGHT`／`UNKNOWN`；同 mission | 新：`{ok:true, state:"IN_FLIGHT", retried:false}`；已 APPLIED：`{ok:true, state:"APPLIED", reused:true}`；retry：`{ok:true, state:"IN_FLIGHT", retried:true}` 且 `retry_count+1` | `INVALID_EFFECT`／`INVALID_SCOPE` → `REJECT`；`EFFECT_MISSION_MISMATCH` → `QUARANTINE`；`UNKNOWN_BLOCKS_RECONCILE` → `SAFE_HOLD`（禁 retry）；`EFFECT_IN_FLIGHT` → `HOLD`（不得並行 attempt）；`RETRY_EXHAUSTED` → `SAFE_HOLD`；`INVALID_STATE` → `HOLD`；無 active activation → `HOLD` |
| `effect_complete(effect_id, attempt_id, mission_id)` `:476-492` | `attempt_id` 必須非空；row 屬同 mission；`row.attempt_id == attempt_id`；state 為 `IN_FLIGHT` 或 `APPLIED`（冪等） | state `APPLIED`；`reused:false` 首次／`true` 重送 | `ATTEMPT_REQUIRED` → `REJECT`；`STALE_ATTEMPT` → `DENY`（並 `HOLD`）；`INVALID_STATE` → `DENY`；`EFFECT_NOT_FOUND` → `HOLD` |
| `effect_unknown(effect_id, attempt_id, reason, mission_id)` `:494-507` | `attempt_id` 相同；state 為 `IN_FLIGHT` | state `UNKNOWN`，記 `reason` | `STALE_ATTEMPT` → `DENY`；`INVALID_STATE` → `HOLD`（不得由 APPLIED 改 UNKNOWN） |
| `effect_reconcile(effect_id, outcome, evidence, mission_id)` `:509-522` | **只** `state=="UNKNOWN"`；`outcome ∈ {"APPLIED","NOT_APPLIED"}`；`evidence` 非空字串 | state ← outcome；記 `evidence` | `NOT_RECONCILABLE` → `HOLD`（非 UNKNOWN 不得 reconcile）；`INVALID_OUTCOME` → `REJECT`；`EVIDENCE_REQUIRED` → `REJECT`；`EFFECT_NOT_FOUND` → `HOLD`。**注意：此 API 不收 attempt_id；evidence 是唯一 reconcile 憑據，v3 強制 `reconcile_evidence_ref` 非空且可重算** |
| `effect_status(effect_id, mission_id)` `:524-529` | row 存在 | `{ok:true, effect_id, mission_id, attempt_id, state, retry_count, reason, evidence, updated_at}` | `EFFECT_NOT_FOUND`／`EFFECT_MISSION_MISMATCH` → `HOLD` |

補充：guard 的 `effect_begin` 對 **已 `APPLIED` 的 effect 不分 payload 一律 `reused:true`**（`:462-463`）；「同 key 異 payload／scope → `QUARANTINE`」與「同 key 同 payload → `IDEMPOTENT_NOOP`」必須在呼叫 guard 之前的 SUNF ledger 層完成比對（v2 harness 的 `reconcile_effect`／`reconcile` 是純函式模型，v3 要求把它接到 ledger）。否則會出現「guard 回 reused，但 payload 已被換掉」的漏洞（R-05）。

### 5.5 狀態機

#### 5.5.1 Guard 層（AES `RoundGuard` 真實轉移）

```text
              effect_begin(mission,effect_id,attempt_id)
   (absent) ───────────────────────────────────────────► IN_FLIGHT (retry_count=0)
   NOT_APPLIED (retry_count=0) ──effect_begin(new attempt_id)──► IN_FLIGHT (retry_count=1, retried=true)
   IN_FLIGHT ──effect_complete(attempt_id)──────────────────────► APPLIED
   IN_FLIGHT ──effect_unknown(attempt_id, reason)───────────────► UNKNOWN
   UNKNOWN   ──effect_reconcile(outcome∈{APPLIED,NOT_APPLIED}, evidence≠"")──► APPLIED │ NOT_APPLIED
   APPLIED   ──effect_begin(any)──► {reused:true}（無新 attempt、無副作用）
   IN_FLIGHT ──effect_begin(duplicate)──► GuardError EFFECT_IN_FLIGHT
   UNKNOWN   ──effect_begin(any)──► GuardError UNKNOWN_BLOCKS_RECONCILE（永不重試）
   NOT_APPLIED (retry_count=1) ──effect_begin──► GuardError RETRY_EXHAUSTED
   any effect_id 屬 other mission ──► GuardError EFFECT_MISSION_MISMATCH
   wrong/missing attempt_id on complete/unknown ──► STALE_ATTEMPT / ATTEMPT_REQUIRED
   reconcile on non-UNKNOWN ──► NOT_RECONCILABLE；outcome 非 APPLIED/NOT_APPLIED ──► INVALID_OUTCOME
```

#### 5.5.2 契約層（SUNF 語義＋guard 綁定）

```text
[INTENT_RECORDED]（先寫 EffectIntent，persist-first）
   │ verify_grant → ALLOW（receipt digest、reasons==[]、state_revision 綁定）
   ▼
guard.effect_begin(effect_id, mission_id, attempt_id) → IN_FLIGHT
   │
   ├─ Provider 回報 APPLIED 且 readback 三件套＋provider_receipt_ref＋observed_digest 全在且一致
   │        → guard.effect_complete(attempt_id) → guard_state=APPLIED
   │        → observed_outcome=APPLIED → APPLIED_VERIFIED → RECONCILED
   │
   ├─ guard.effect_complete 成功但 readback 三件套缺一／digest 不符
   │        → SAFE_HOLD（不得簽 APPLIED_VERIFIED receipt；guard 的 APPLIED 不外洩為成功）
   │
   ├─ timeout／無回應／結果不明
   │        → guard.effect_unknown(attempt_id, reason) → UNKNOWN → SAFE_HOLD
   │        → 只能查 Provider／ledger 後 guard.effect_reconcile(outcome, evidence_ref)
   │        → APPLIED（仍要 readback 三件套才可 APPLIED_VERIFIED）
   │        → NOT_APPLIED（evidence_ref 必填）→ RETRY_ALLOWED_ONCE（retry_count=0）
   │             └─ guard.effect_begin(effect_id, mission_id, new_attempt_id) → IN_FLIGHT（retry_count=1）
   │                   → 第二次 NOT_APPLIED → RETRY_EXHAUSTED → SAFE_HOLD
   │
   └─ 同 idempotency_key + 同 payload_digest + 同 scope_digest 且先前 APPLIED
            → IDEMPOTENT_NOOP（回原 receipt，不再次作用）
        同 key 異 payload／異 scope → QUARANTINE（永不自動執行）
```

### 5.6 不可協商規則（映射到 guard 與 SUNF 語義層）

| 編號 | 規則 | 實作層 |
|---|---|---|
| C1 | 先意圖後作用：`EffectIntent` 持久化後才 `effect_begin`；`IN_FLIGHT` 前不得呼叫 Provider | SUNF adapter |
| C2 | 每個 dispatch 前必須取得 `verify_grant` 的 `ALLOW` receipt（`decision=="ALLOW"`、`reasons==[]`、`grant_id` 對應、狀態 revision 當下） | `orchestrator.verify_grant` `:597-708` |
| C3 | `guard_state=="APPLIED"` 不等於 `APPLIED_VERIFIED`；readback 三件套＋`provider_receipt_ref`＋`observed_digest` 全在才可 `APPLIED_VERIFIED` | SUNF 語義層＋v3 gate |
| C4 | `UNKNOWN` 永不自動重試：guard 以 `UNKNOWN_BLOCKS_RECONCILE` 硬擋任何 `effect_begin`；只能 `effect_reconcile` 或查 Provider | `round_guard.py:464-465` |
| C5 | `NOT_APPLIED` 唯一來源是 `effect_reconcile`（`evidence` 非空）；`retry_count==0` 才有一次新 `attempt_id` 的 retry；第二次 `RETRY_EXHAUSTED` | `round_guard.py:468-473,509-522` |
| C6 | 同 key 同 payload 同 scope 且先前 `APPLIED` → `IDEMPOTENT_NOOP`；異 payload／scope → `QUARANTINE`。**因 guard 以 effect_id 為鍵、不檢查 payload，必須在 ledger 層先比對** | SUNF ledger＋adapter；guard `:462-463` |
| C7 | 補償是新 effect：新 `effect_id`，記 `compensates_ref` 與自己的 readback；不得刪改原 ledger | SUNF ledger |
| C8 | 下游 acceptance／qualification 只可讀：`observed_outcome=="APPLIED"`＋readback 完整＋`reconciled_at` 非 null＋`guard_state=="APPLIED"` 的 receipt；`UNKNOWN`／`SAFE_HOLD` 不得被包裝成完成 | `verify_accept` 下游；v2 §6.4 第 7 條保留 |
| C9 | 歷史不可消失：Re-charting／換 Cell／換 Harness／模型失效時保留 intent、receipt、reconcile、補償、決策全紀錄（INV-21、T13 `BLOCK`） | SUNF ledger＋`preserved_history_ref` |
| C10 | guard SQLite 是單主機原子預留，「It is not a security boundary」；production 仍需 trusted receiver、fencing、trusted monotonic clock | `round_guard.py:3-5` 原文；列 OPEN CR |
| C11 | 時間順序建議：`created_at ≤ readback_observed_at ≤ reconciled_at`；違反（含明顯未來時間）→ `HOLD`（`TIME_ORDER_VIOLATION`） | v3 gate |
| C12 | `reconcile_evidence_ref` 必須指向可重算 artifact；不得以模型自述、對話文字或 `reason` 欄作 evidence | v3 gate |

### 5.7 拒絕矩陣（v3 增補）

| 條件 | 結果 | 代碼 |
|---|---|---|
| `EffectIntent` 出現 `attempt`（整數）或缺 `attempt_id`／`retry_count` | `REJECT` | `LEGACY_ATTEMPT_FIELD`／`MISSING_attempt_id` |
| `attempt_id` 非字串、空、布林、整數 | `REJECT` | `EFFECT_ATTEMPT_ID_INVALID` |
| `retry_count` 非 0/1 或為 `true` | `REJECT` | `EFFECT_RETRY_COUNT_INVALID` |
| `effect_begin` on `UNKNOWN` | `SAFE_HOLD`（拒） | `UNKNOWN_BLOCKS_RECONCILE` |
| `effect_begin` while `IN_FLIGHT` | `HOLD`（拒） | `EFFECT_IN_FLIGHT` |
| `effect_begin` on `NOT_APPLIED` with `retry_count==1` | `SAFE_HOLD` | `RETRY_EXHAUSTED` |
| `effect_complete`／`effect_unknown` 的 `attempt_id` 與 row 不符 | `DENY`＋`HOLD` | `STALE_ATTEMPT` |
| `effect_complete` 無 `attempt_id` | `REJECT` | `ATTEMPT_REQUIRED` |
| `effect_reconcile` on 非 `UNKNOWN` | `HOLD` | `NOT_RECONCILABLE` |
| `effect_reconcile` outcome 非 `APPLIED`／`NOT_APPLIED` | `REJECT` | `INVALID_OUTCOME` |
| `effect_reconcile` evidence 空 | `REJECT` | `EVIDENCE_REQUIRED` |
| 跨 mission 重用 `effect_id` | `QUARANTINE` | `EFFECT_MISSION_MISMATCH` |
| `guard_state != observed_outcome` | `QUARANTINE` | `GUARD_OUTCOME_CONFLICT` |
| `observed_outcome=="APPLIED"` 缺 `readback_ref`／`readback_digest`／`readback_observed_at`／`provider_receipt_ref`／`observed_digest` 任一 | `SAFE_HOLD`（不得簽 receipt） | `READBACK_*_MISSING` |
| `observed_outcome=="UNKNOWN"` 而 `reconciled_at` 非 null | `SAFE_HOLD` | `RECONCILE_TIME_CONFLICT` |
| `observed_outcome=="NOT_APPLIED"` 而 `reconcile_evidence_ref` 空或 `reconciled_at` null | `SAFE_HOLD`（不得 retry） | `EVIDENCE_REQUIRED`／`RECONCILE_TIME_CONFLICT` |
| `receipt_digest` 重算不符 | `REJECT` | `RECEIPT_TAMPER` |
| 同 `idempotency_key` 異 `payload_digest`／異 `scope_digest`（先前已 APPLIED） | `QUARANTINE` | `idempotency_key_payload_conflict`／`idempotency_key_scope_conflict` |
| 同 key 同 payload 同 scope 且先前 `APPLIED` | idempotent no-op | `IDEMPOTENT_NOOP` |
| intent 宣告 `retry_count=1` 但無先前 `NOT_APPLIED` reconcile evidence | `DENY` | `RETRY_WITHOUT_NOT_APPLIED_EVIDENCE` |
| dispatch 時 `verify_grant` 非 `ALLOW`／receipt digest 不符／receipt 過期 | `DENY` | `GRANT_VERIFY_NOT_ALLOW` |

---

## 6. 上位契約 IV｜執行准入與獨立驗收 v3（不再有平行的 ECP／TQAEP）

### 6.1 准入：SUNF 七項 Permit 的 AES fullstack 對應

SUNF 討論的 `Permit(a)=IdentityValid∧GrantValid∧ScopeValid∧FreshnessValid∧LocalAdmission∧ResourceAvailable∧InvariantValid` 且「所有條件均為硬性判定，不得透過價值分數補償」（`SUNF...:14556-14567`）保留為 v3 的規範公式。差異只在**每項的實作責任寫清楚**：

| Permit 項 | AES fullstack 主要實作（可定位） | v3 邊界／殘餘 |
|---|---|---|
| `IdentityValid` | `orchestrator.activate` → activation receipt（`orchestrator.py:111-129`）；`verify_grant` 驗 `grant.kind=="EXECUTION_GRANT"`、digest 重算（`:605-609`）；self-issued 防線：grant 僅由 orchestrator `issue_grant` 以 `issuer=actor` 發行（`:544`），harness 結構模型 `sunf_gate.admit_effect` 亦擋 `issuer==subject`（`GATE:89`） | `host_authenticity_verified: False`（`verify_grant` receipt `:698`）；主機身分證明 OPEN |
| `GrantValid` | `verify_grant`：`row.state=="ACTIVE"`、grant digest 與 stored 相符、`expires_at>now`、mission 非 `STOPPED`／`ACCEPTED`、activation 仍 ACTIVE 且同 id（`:620-637`）；`_require_active_grant_for_ticket` 要求 ACTIVE grant＋ACTIVE lease＋未過期（`:316-325`） | — |
| `ScopeValid` | `WRONG_TASK`／`WRONG_LANE`／`WRONG_WRITE_SCOPE`（`:663-668`）；`_scope_covers`（`:79`）；lease lane／grant 對齊（`:656-662`） | v3 增加 adapter 檢查 `EffectIntent.scope.targets ⊆ grant 範圍`；provider 端實際 sandbox |
| `FreshnessValid` | grant `expires_at`、lease `expiry`、ticket 過期、plan revision 必須 current（`:626-655`） | 時鐘來源／單調時鐘外部化（`round_guard.py:3-5`） |
| `LocalAdmission` | 「exactly one active activation before `round begin` or `effect begin`」（`round_guard.py:10-11`；`_require_activation`）；`effect_begin` 的 `IN_FLIGHT` 排他 | SQLite 單主機預留，不是安全邊界 |
| `ResourceAvailable` | mission `deadline`／`max_rounds=3`（`round_guard.py:213`）；`effects.md:7` 每根因最多兩策略；`effects.md:9` 缺 host telemetry 為 `UNKNOWN`/null 不補 0 | 真實資源計量是 host 職責；AES 不假造 telemetry |
| `InvariantValid` | 三輪上限（`effects.md:3`）、self-issued grant 擋（`round_guard.py:89`）、子 lease 不得超過母 lease（`effect_begin`／lease 建立）、`INV-18` 由分離 reviewer 實作 | Frozen Oracle／Kernel 不可自改（`INV-19`）仍 Owner；`v1.2` schema 只覆蓋結構 |

**v3 措辭**（直接放進 §6 開頭）：*作用准入的決策權威是 AES 1.0.0（`orchestrator.verify_grant`＋`RoundGuard` effect 狀態機）；Native Host／Provider 只做 enforcement 與 readback 事實；不再存在第二個叫 ONE ECP／Native PEP 的決策權威。*

`sunf_gate.admit_effect`（`sunf_gate.py:80-99`）保留為「Permit 公式的結構對照負例模型」；它不是第 8 章之外的授權中心，也不得被判為正式 Runtime 的許可。

### 6.2 獨立驗收堆疊（TQAEP 功能的四個實作層）

| 層 | 功能 | 具體模組／API | 輸出 | 不可做 |
|---|---|---|---|---|
| L1 分離審查 | RRR／ABAR（12 軸）／FSAR | `stages_v1.PROFILES`（`:12`）；`ABAR_AXES`（`:13-26`）；`issue_review_receipt`（`:47-136`）；`verify_review_receipt`（`:139-200`）；`stage_admission`（`:203-231`） | `AES_V1_STAGE_ADMISSION`（`RRR_ADMITTED`／`ABAR_ADMITTED`／`FSAR_ACCEPTED`） | 不修補、不寫 terminal、不與 maker 同 context |
| L2 驗收 | 唯一 `MISSION/PHASE/TASK` 驗收寫入者 | `orchestrator.verify_accept`（`:1048-1309`） | `ACCEPTANCE_BINDING`（`terminal:true` 僅 MISSION） | 不自簽、不取代 readback、不跳過 exact cases |
| L3 審計閘 | 13 個 v1 審計＋checker 負測＋FSAR review，fail-closed | `v1_audit.final_gate`（`:872-967`）；`REQUIRED_AUDITS`（`:18-32`） | `AES_V1_FINAL_GATE`（`status=PASS` 或 `FAIL_CLOSED`＋`blocking_findings`） | 不自稱 host-attested；`claim_ceiling=TEST_ENV_ONLY` |
| L4 PA exact-set assurance（外部主權） | readiness／exact-set 執行／consumer 獨立覆裁 | `assure.readiness`（`:23-56`）；`run_exact_set`（`:59-168`）；`consume`（`:171-356`）；`gate_run`（`:358-385`）；`check_aggregate`（`:388-405`）；`verify_producer`（`:409-424`） | `PAASES_ASSURANCE_RECORD`＋`consume` 的 `ACCEPTED/REJECTED` | 不用自報、不忽略 skipped／foreign／tampered |

### 6.3 獨立驗收順序（v3 取代 v2 §7 的序列）

```text
Owner/GENIE Goal
  → AES activate（GoalBinding/PlanRevision/LaneMatrix/activation）
  → issue_ticket → issue_grant → verify_grant ALLOW（每次 task/lane/scope）
  → FDE 在 grant/scope 內施工 → record_result（AES_RESULT_RECEIPT；RESULT_NEEDS_GRANT）
  → L1：RRR → ABAR（12 軸）→ FSAR；reviewer_context_id ≠ maker_context_id；raw digest 重算
  → L2：verify_accept(ACCEPTANCE_RECEIPT)
         - exact_cases 非空唯一；TASK/PHASE ∈ AMBP/acceptance/cases.tsv
         - MISSION：full_scope.evaluate_execution；set(exact_cases)==required_cases；
                    registered runner sha 相符；full_scope_summary digest 綁定
         - reviewer_receipt 與 ACCEPTANCE_RECEIPT／subject/plan/oracle 綁定；
           同一 binding 重送 reused:true；MISSION 終態撤銷 grants/leases/tickets
  → L3：v1_audit.final_gate：13 audits all ok＋checker-negative-tests＋FSAR review
         → PASS 或 FAIL_CLOSED（blocking_findings）
  → L4：PA-ASES：readiness → run_exact_set → consume(ACCEPTED)
         （伴隨 PAASES_ASSURANCE_RECORD；generator 必須 pa_ases.assure.run_exact_set）
  → 【以下才是 SUNF 域】EffectIntent → guard.effect_begin → Provider → readback
         → guard.effect_complete → EffectReceipt(observed_outcome=APPLIED,
           readback 三件套齊) → 才可作為 QualificationReceipt／ReleaseDecision 輸入
  → ReleaseDecision：六閘精確 true ＋ owner_ack(subject/scope 綁定) ＋ local_only_marker=false
         ＋ release_class=="LOCAL_TEST_ONLY" → 僅 CANDIDATE_MATCH_TEST_ENV_ONLY
         ＋ release_class=="PRODUCTION" → 一律 FAIL_CLOSED（gate universe 未凍結）
```

### 6.4 `GateReceipt`／`QualificationReceipt`／`ReleaseDecision` v3 變更

| 定義 | v1.2 狀態 | v3 新增／變更 |
|---|---|---|
| `GateReceipt`（schema 439–538） | required 含 `gate_id, subject_digest, scope, scope_digest, author_principal, issuer_principal, issuer_authority, checker_version, signature_ref, status, exact_cases, skipped_cases, issued_at, expires_at` | 新增 required：`review_profile` ∈ {`RRR`,`ABAR`,`FSAR`}；`reviewer_context_id`、`maker_context_id`（non-empty)；`receipt_digest`（64-hex，對本 receipt 去 digest 後 canonical SHA-256）。`issuer_authority` 由任意字串改 enum：`AES_STAGES_V1`／`AES_V1_AUDIT`／`PA_ASES_ASSURE`／`PROVIDER_READBACK`（`TQAEP`／`ECP`／`Native PEP` 等 legacy 名 → `LEGACY_ALIAS_AS_AUTHORITY`）。跨欄：`reviewer_context_id==maker_context_id` → `SELF_ISSUED_RECEIPT`；`review_profile=="ABAR"` 時 axes 必須 12 軸（gate 強制） |
| `QualificationReceipt`（schema 540–636） | required 含 `verdict, expected_cases_manifest_ref, exact_cases, skipped_cases, ...`；v2 review F-03 修後已有 manifest ref | 新增 required：`acceptance_scope` ∈ {`TASK`,`PHASE`,`MISSION`}（對應 `verify_accept`）；`round_no` integer 1..3（`verify_accept` 也只收 1..3，bool 拒）；`plan_digest` 64-hex；`maker_context_id`、`reviewer_context_id`（≠）；`assurance_authority` ∈ {`AES_ORCHESTRATOR_VERIFY_ACCEPT`,`AES_V1_AUDIT_FINAL_GATE`,`PA_ASES_ASSURE`}；`receipt_digest`。維持 F-03 修正：`exact_cases` minItems 1、unique、`skipped_cases` maxItems 0、manifest ref 非空、`expected_cases_manifest_ref` 的集合與 `exact_cases` 集合相等（gate 檢查） |
| `ReleaseDecision`（schema 638–742） | `required_gates[].gate_id` enum 六個含 `TQAEP-INDEPENDENT`；`owner_ack{confirmed,ack_ref,subject_digest,scope_digest}` | gate enum 改：`AES-ENGINEERING`, `E12-DOMAIN-COMPILER`, `SUNF-NATIVE-EFFECT`, **`AES-ASSURANCE-INDEPENDENT`**, `REGRESSION`, `LKG-RESTORE`（`TQAEP-INDEPENDENT` 自 enum 移除；出現 → `LEGACY_GATE_ID_REJECTED` → `FAIL_CLOSED`）。新增 required `release_class` ∈ {`LOCAL_TEST_ONLY`,`PRODUCTION`}。`release_class=="PRODUCTION"` → `FAIL_CLOSED`／`PRODUCTION_UNIVERSE_INCOMPLETE`（R-09 完整 gate universe 仍 OPEN，不得由 schema 放行）。`LOCAL_TEST_ONLY` 通過 ↔ `CANDIDATE_MATCH_TEST_ENV_ONLY`，**不含 `RELEASE_ELIGIBLE` 字樣**。保留 `passed` 必須 JSON boolean true、unknown/duplicate/missing gate 拒、`owner_ack` 綁 subject/scope digest、`local_only_marker` 必須 false |

### 6.5 拒絕矩陣（准入／驗收／Release）

| 條件 | 結果 | 代碼 |
|---|---|---|
| `issuer_principal`（大小寫／空白／別名正規化後）命中任一 `author_principal` | 拒 | `SELF_ISSUED_RECEIPT`／`SELF_ISSUED_QUALIFICATION` |
| `issuer_authority` ∈ {`TQAEP`,`ONE TQAEP`,`ECP`,`ONE ECP`,`Native PEP`} | `REJECT` | `LEGACY_ALIAS_AS_AUTHORITY` |
| `reviewer_context_id == maker_context_id` | `REJECT` | `REVIEW_SELF_REVIEW`／`SELF_ISSUED_RECEIPT` |
| review authority flags 非全部 true（`fresh_context/read_only/no_repair/no_terminal`）或 `authority!="REVIEW_ONLY_NO_REPAIR_NO_TERMINAL"` | `REJECT` | `REVIEW_AUTHORITY_VIOLATION` |
| `review_profile=="ABAR"` 但 axes ≠ 12 軸 | `REJECT` | `ABAR_AXES_INCOMPLETE` |
| `exact_cases` 少／多／重複／替代；`skipped_cases` 非空 | 拒 | `EXACT_CASE_SET_MISMATCH`／`SKIPPED_CASES_PRESENT`／`QUALIFICATION_SKIPPED_CASES_PRESENT` |
| `expected_cases_manifest_ref` 缺 | 拒 | `EXPECTED_CASES_MANIFEST_REF_MISSING` |
| 收據過期／未來簽發／checker 版本不明／簽章缺 | 拒 | `GATE_EXPIRED`／`QUALIFICATION_EXPIRED`／`REVIEW_EXPIRED`／`INVALID` |
| review raw 檔不存在或 sha 不符 | 拒 | `REVIEW_RAW_MISSING`／`REVIEW_RAW_MISMATCH` |
| `verify_accept`：非 `ACCEPTANCE_RECEIPT`／digest 不符／缺任一必要欄 | 拒 | `ACCEPTANCE_RECEIPT_INVALID` |
| `verify_accept`：`exact_cases` 空／重複／非字串；`verdict!="ACCEPTED"`；`round_no` 非 1..3 整數 | 拒 | `ACCEPTANCE_RECEIPT_INVALID` |
| TASK／PHASE accepted 但 exact case 不在凍結 `AMBP/acceptance/cases.tsv` | 拒 | `ACCEPTANCE_RECEIPT_INVALID`（「TASK/PHASE exact_cases 不在 frozen oracle case registry」） |
| MISSION：full scope 未過的 `full_scope.evaluate_execution` 或 exact set 不等於 required | 拒 | `MISSION_SCOPE_INCOMPLETE`／`MISSION_BINDING_MISMATCH` |
| MISSION：`full_scope_ref` 未由 trusted runner 註冊、runner sha 不符、registered evidence 欄不符 | 拒 | `MISSION_SCOPE_UNTRUSTED`／`MISSION_RUNNER_UNTRUSTED` |
| 同 binding 已 stale／scope 不符 | 拒 | `ACCEPTANCE_BINDING_STALE` |
| 已 ACCEPTED mission 再收 `verify_accept`（非 reuse） | 拒 | `MISSION_ACCEPTED`／binding stale |
| `final_gate`：任一 audit 缺失／`ok!=true`／有 blocking findings／digest 错／binding 不符 | `FAIL_CLOSED` | `MISSING_AUDIT:*`／`AUDIT_FAILED:*`／`AUDIT_STALE_BINDING:*` |
| `final_gate`：fresh review 非 FSAR／非 ACCEPT／有 blocking／reviewer==maker／receipt 驗不過 | `FAIL_CLOSED` | `FRESH_REVIEW_NOT_FSAR`／`REVIEW_NOT_INDEPENDENT`／`REVIEW_RECEIPT_INVALID:*` |
| PA：foreign generator／foreign receipt；verdict≠PASS 或有 failures／problems | 拒 | `FOREIGN_GENERATOR`／`FOREIGN_RECEIPT`／`SUMMARY_NOT_PASS`／`RUN_PROBLEMS` |
| PA：exact set 字面不同／缺漏／重複；`subject_tree_digest` 不符；scope 不符 | 拒 | `EXACT_SET_MISMATCH`／`MISSING_OR_EXTRA_CASE`／`DUPLICATE_CASE`／`STALE_OR_FOREIGN_SUBJECT`／`SCOPE_MISMATCH` |
| PA：case `exit!=0`；observed `skipped`；`expected_echo_only`；expected 被改；raw sha 不符；receipt digest 不符 | 拒 | `RAW_FAIL:*`／`SKIP:*`／`SYNTHETIC_ECHO:*`／`EXPECTED_TAMPER:*`／`RAW_MISMATCH:*`／`RECEIPT_TAMPER` |
| PA：readiness `ORACLE_WRITABLE_BY_SUBJECT`／`RUNNER_INCOMPLETE`／`EXACT_SET_DUPLICATE`／`EXACT_SET_EMPTY` | `HOLD` | 同名 |
| PA：`gate_run` 有 skipped／cancelled／missing required check | `BLOCKED` | `JOB_SKIPPED:*`／`JOB_CANCELLED:*`／`REQUIRED_CHECK_MISSING:*` |
| PA：`verify_producer` `product_claim` 非 None／producer 或 scope 不符 | 拒 | `SELF_CLAIM_PRESENT`／`PRODUCER_MISMATCH`／`SCOPE_MISMATCH` |
| `ReleaseDecision` gate id 出現在 v1.2 舊 enum `TQAEP-INDEPENDENT` | `FAIL_CLOSED` | `LEGACY_GATE_ID_REJECTED` |
| `ReleaseDecision` 缺必要 gate、重複、未知、`passed` 非 bool true | `FAIL_CLOSED` | `required_gate_missing:*`／`duplicate_gate_id`／`unknown_gate:*`／`gate_not_true:*` |
| `ReleaseDecision` `release_class=="PRODUCTION"` | `FAIL_CLOSED` | `PRODUCTION_UNIVERSE_INCOMPLETE` |
| `owner_ack` 缺／`confirmed!=true`／subject 或 scope digest 不符 | `FAIL_CLOSED` | `owner_ack_false`／`owner_ack_subject_mismatch`／`owner_ack_scope_mismatch` |
| `local_only_marker!=false` | `FAIL_CLOSED` | `local_only_marker_present` |
| 把 `ACCEPTANCE_BINDING`／工程 `GateReceipt` 當作 `QualificationReceipt` 或 readback 使用 | `BLOCK` | `ENGINEERING_ACCEPTANCE_AS_PRODUCT_VERIFICATION` |

---

## 7. 上位契約 V｜LKG、Revoke、STALE 與 Rollback v3

### 7.1 兩層 LKG 先分開，再綁定

| 層 | 是什麼 | AES／PA 可重算證據 | 不能證明什麼 |
|---|---|---|---|
| **交付物件 LKG（DELIVERY_ARTIFACT_LKG）** | 可安裝／可回復的成品樹上一版 | AES `core/release-pin.json`（version、release_zip sha256、bytes、file_count、claim_ceiling `TEST_ENV_ONLY`）；PA `deliver.install` 保留 `<dest>.lkg`、`verify_install_receipt`（readback 全 `ok:true`、路徑集合等於 manifest 檔、file_count 相符）、`deliver.rollback`（先 `verify_install(previous)`，失敗 `LKG_INVALID`；成功寫 `PAASES_ROLLBACK_RECEIPT` 含 `restored_version`、`dist_digest`、`readback_ok:true`、`kept_failed`）；`delivery_v1.rollback_install`（`AES_V1_ROLLBACK_RECEIPT`，`verify_install(..., run_entrypoint=True)`） | 不證明 SUNF Runtime 可用、不證明 external effect 已對帳、不證明 production 合格 |
| **Runtime 基線 LKG（RUNTIME_BASELINE_LKG）** | Owner／原生升格核准的不可變 accepted baseline 快照 | v2 §8.1 既有欄位＋v3 `delivery_binding`＋`effect_ledger_checkpoint_digest`＋`unresolved_unknown_effects=0`＋獨立 restore drill receipt | 本輪根本沒有任何 SUNF Runtime LKG；不得以交付物件 LKG 冒充 |

PA `ROLLBACK.md` 的兩條路徑不要混：文件資料是「驗 manifest digest → 開新庫 → integrity_check → 比對文件／關聯／版本 → 才建新檔」；產品版本是 `deliver rollback`，安裝時保留 `上一版.lkg`，回復後讀回版本與檔頭 digest。`delivery_v1` 另有插件版 `installed.lkg`。三者都是**交付物件** LKG。

### 7.2 `LKGManifest` v1.2 → v3 欄位表

| v1.2 欄位（schema 744–840） | v3 狀態 | v3 規則 |
|---|---|---|
| `schema_version` 1；`kind=LKGManifest`；`lkg_id`；`subject_digest`；`snapshot_ref`；`manifest_digest`；`version_pointer`；`rollback_ref`；`effect_ledger_ref`；`preserved_history_ref`；`status∈{LKG,CANDIDATE,HOLD,REVOKED}`；`verified_at` | 保留 | `schema_version` 改 const 3；digest 皆 64-hex |
| `restore_tested`；`restore_readback_ref`；`restore_readback_digest`；`restore_observed_at` | 保留（型別維持 nullable） | `restore_tested=true` 時三者必須非 null 且可重算；且見下列 drill receipt |
| （無） | **新增 `lkg_layer`** | enum `["DELIVERY_ARTIFACT_LKG","RUNTIME_BASELINE_LKG"]`；required |
| （無） | **新增 `delivery_binding`**（object，additionalProperties:false，全部 required） | 見 §7.3；required |
| （無） | **新增 `effect_ledger_checkpoint_digest`** 64-hex | required；對 effect ledger checkpoint canonical bytes 重算；與 `effect_ledger_ref` 分開（ref 是位置，digest 是內容） |
| （無） | **新增 `unresolved_unknown_effects`** integer ≥ 0 | required；`status=="LKG"` 時必須 `== 0`；非 0 → `HOLD`（`LKG_UNRESOLVED_UNKNOWN_EFFECTS`）；不得靜默丟棄 |
| （無） | **新增 `rollback_drill_receipt_ref`／`rollback_drill_receipt_digest`**（string｜null／64-hex｜null） | `restore_tested=true` 時必須非 null；指向可重算的 `PAASES_ROLLBACK_RECEIPT`／`AES_V1_ROLLBACK_RECEIPT` 或 SUNF restore readback 收據；digest 對其 canonical bytes 重算 |
| （無） | **新增 `owner_ack_ref`／`owner_ack_digest`**（string｜null／64-hex｜null） | `status=="LKG"` 時必須非 null；Owner ACK 必須綁 `subject_digest`／`scope_digest`（對應 v2 §8.2 第 2 條） |
| （無） | **新增 `derived_index_build_refs`**（string 陣列，可空） | Wiki／FTS／圖／DuckDB 等衍生索引版本；可重建，不得改 canonical digest |
| （無） | **新增 `kept_failed_ref`**（string｜null） | 可選；對應 PA rollback 的 `kept_failed` 路徑或失敗樹保存 ref |

### 7.3 `delivery_binding`（required，`additionalProperties:false`）

| 子欄位 | 型別 | 對應證據 |
|---|---|---|
| `release_pin_digest` | 64-hex | `AES/core/release-pin.json` raw bytes SHA-256 |
| `release_zip_sha256` | 64-hex | `release-pin.json.sha256`（94116842…；bundle zip） |
| `ledger_pin_digest` | 64-hex | `AES/core/ledger-pin.json` raw bytes SHA-256 |
| `ledger_digest` | 64-hex | `ledger-pin.json.ledger_digest`（0ed93c7a…） |
| `delivery_manifest_digest` | 64-hex | PA delivery manifest `dist_digest`（安裝前 `install` 以 digest 自檢，不符 `DIGEST_MISMATCH`） |
| `install_receipt_ref` | non-empty string | `install-receipt.json`（`PAASES_INSTALL_RECEIPT`）或 v1 `AES_V1_INSTALL_RECEIPT` |
| `install_receipt_digest` | 64-hex | `verify_install_receipt` 的 `receipt_digest` 重算相符 |
| `install_readback_root` | 64-hex | 安裝 readback 集合的 canonical digest（readback 全部 `ok:true`、路徑集合 == manifest paths、`file_count` == 兩者） |
| `rollback_receipt_ref` | non-empty string | `PAASES_ROLLBACK_RECEIPT` 或 `AES_V1_ROLLBACK_RECEIPT` |
| `rollback_receipt_digest` | 64-hex | 對 rollback receipt（去 digest）canonical 重算 |
| `previous_lkg_ref` | non-empty string | `<dest>.lkg`／`installed.lkg` 的不可變副本 ref（不得為空、不得指向可變工作目錄） |

### 7.4 升格與回滾（v3 規則；補足 v2 §8.2–§8.3）

**升格 `status=LKG` 的必要條件（缺一 → `HOLD`；不得只靠「有備份」）**：

1. `restore_tested is True`，`rollback_drill_receipt_ref/digest` 非空且 digest 重算相符；`restore_readback_ref`／`restore_readback_digest`／`restore_observed_at` 非 null 且 `restore_readback_digest` 與實際 readback 重算一致（PA `verify_install` 以 readback 逐檔 sha 重算；`ROLLBACK.md`：「回復後讀回版本與檔頭 digest」）。
2. `delivery_binding` 全部 digest 重算相符：`release_pin_digest`、`ledger_pin_digest` 與本地 pin 檔一致；`delivery_manifest_digest` 與 manifest 自洽；`install_receipt_digest`／`rollback_receipt_digest` 重算相符；`install_receipt` 的 readback 全部 `ok:true`、路徑集合等於 manifest files、file_count 相符（`verify_install_receipt` 規則）；安裝前 `install` 以 `dist_digest` 重算 manifest，異常 `DIGEST_MISMATCH`。
3. `unresolved_unknown_effects == 0`；`effect_ledger_checkpoint_digest` 與 ledger checkpoint 一致；`preserved_history_ref` 非空。
4. `owner_ack_ref`／`owner_ack_digest` 非 null 且綁 subject／scope；`verified_at` 可解析。
5. 同一時刻只有一個 ACTIVE `version_pointer`（`version_pointer` 必填非空）；舊 LKG 不可覆寫，只能新增 revision。
6. **DELIVERY_ARTIFACT_LKG 的 claim ceiling 仍只是 local／candidate**：`BX09-TASKREF-LKG.json` 的 `PASS_LOCAL_LKG`、`RELEASE-2026-12-24-V1.md` 的「Rollback LKG: Blueprint Compiler `0.4.0`, FDE Stack `0.2.0`」與「Local evidence is `TEST_ENV_ONLY`; `host_authenticity_verified=false`」是交付物件等級，不是 Runtime 基線。
7. `RUNTIME_BASELINE_LKG`：目前**零**可合格。本藍圖與本 run 的 `RollbackAvailable` 維持 `false`、`restore_tested` 不可由 fixture 推得；任何會把 `RUNTIME_BASELINE_LKG` fixture 說成已部署的宣稱 → `BLOCK`。

**回滾程序對接（v2 §8.3 十步不變，只補工具與 guard 對應）**：

| v2 步驟 | v3 對應 |
|---|---|
| 1 STOP_NEW_EFFECTS：撤 grant/lease、凍結 ingress、新 fencing_token | AES `lane_leases.state` 改非 ACTIVE／`fencing_token` 失效；`verify_grant` 下次必 `DENY`（`:626-662`） |
| 2 CHECKPOINT：保存 effect ledger、in-flight intents、receipts、raw | SUNF `effect_ledger_ref`＋`effect_ledger_checkpoint_digest`；AES `RoundGuard` 的 effects 表保持原樣 append-only（不刪） |
| 3 RECONCILE_UNKNOWN：查所有 UNKNOWN；未結者 held | guard 只允許 `effect_reconcile(outcome∈{APPLIED,NOT_APPLIED}, evidence≠"")` 離開 `UNKNOWN`（`:509-522`）；`UNKNOWN_BLOCKS_RECONCILE` 阻擋任何重送（`:464-465`）；未結 UNKNOWN 記在 `unresolved_unknown_effects`（不可為 0 則不得升格 LKG） |
| 4 SELECT_LKG | `status=="LKG"`、`restore_tested==true`、`subject`／`scope`／`schema` 相容的不可變快照 |
| 5 RESTORE_ISOLATED | PA `deliver.rollback`：只在 `<dest>.lkg` 已通過 `verify_install(previous)` 後才 rename；`LKG_INVALID` 即停；不覆寫原 Active 以外的歷史（`kept_failed` 保留失敗樹） |
| 6 VERIFY_DIGEST | PA `verify_install(previous)` 重算樹內檔 sha；v3 另要求 manifest、install receipt、subject digest 與依賴全部重算 |
| 7 READBACK_MIN | PA `deliver.rollback` 後 `verify_install(dest)`；`delivery_v1.verify_install(..., run_entrypoint=True)`；寫 `rollback-receipt.json`（`restored_version`、`dist_digest`、`readback_ok`）；失敗則把原失敗樹與 lkg 交換回去並 `STORAGE_FAILED` |
| 8 ATOMIC_POINTER | PA rename＋receipt；v3 仍要求 `version_pointer` 單一原子切換、保留新版本 raw 與失敗原因（`kept_failed`） |
| 9 SMOKE_AND_RECONCILE | smoke、資源、stale、effect ledger 對帳；寫 rollback receipt（PA `PAASES_ROLLBACK_RECEIPT`／`AES_V1_ROLLBACK_RECEIPT`＋SUNF rollback receipt） |
| 10 REVIEW | 獨立 review＋Owner 確認；任何失敗回 `SAFE_HOLD`，不重送未結 effect |

### 7.5 STALE／REVOKE 傳播（v3 增補）

- v2 §8.4 的 typed-edge closure 保留；v1.2 harness `stale_closure`（`sunf_gate.py:233-244`）是純函式，可作 closure 參考實作。
- v3 新增 **baseline pin 變更即 STALE**：`release-pin.json`／`ledger-pin.json`／AMBP bundle／PA bundle 任一變更，所有帶 `aes_canonical_binding` 的 `HandoffEnvelope` 變成 `STALE → HOLD`；下游 `AFCAsset`／`GateReceipt`／`QualificationReceipt` 沿 typed edges 全部 stale；舊 receipt 只可作歷史，不可跨版本沿用（INV-22）。
- 衍生索引（Wiki／FTS／圖／DuckDB）輸入 digest 變更即 stale；重建不得改 canonical record digest（v2 規則保留）。
- `verified_at`／`reconciled_at`／`readback_observed_at` 不得由「到達時間」自動刷新。

### 7.6 LKG／Rollback 拒絕矩陣

| 條件 | 結果 | 代碼 |
|---|---|---|
| `status=="LKG"` 但 `restore_tested!=true` | 拒 | `LKG_RESTORE_NOT_TESTED` |
| `restore_tested==true` 但 `rollback_drill_receipt_ref`／`digest` 空或不符 | 拒 | `LKG_DRILL_RECEIPT_MISSING`／`LKG_DRILL_RECEIPT_MISMATCH` |
| `restore_readback_ref`／`digest`／`observed_at` 在 `restore_tested==true` 時為 null | 拒 | `LKG_RESTORE_READBACK_MISSING` |
| `status=="LKG"` 但 `unresolved_unknown_effects != 0` | `HOLD` | `LKG_UNRESOLVED_UNKNOWN_EFFECTS` |
| 缺 `effect_ledger_checkpoint_digest`／`preserved_history_ref`／`effect_ledger_ref` | 拒 | `LKG_EFFECT_LEDGER_MISSING` |
| `delivery_binding` 缺欄／`release_pin_digest` 不符／`ledger_pin_digest` 不符 | 拒 | `LKG_DELIVERY_BINDING_MISSING`／`LKG_RELEASE_PIN_MISMATCH`／`LKG_LEDGER_PIN_MISMATCH` |
| `delivery_manifest_digest` 不符（PA `DIGEST_MISMATCH`） | 拒 | `LKG_DELIVERY_MANIFEST_MISMATCH` |
| `install_receipt`：readback 非全部 `ok:true`／路徑集合 != manifest files／file_count 不符／receipt digest 不符 | 拒 | `LKG_INSTALL_READBACK_INVALID`／`LKG_INSTALL_READBACK_SET_MISMATCH`／`LKG_INSTALL_RECEIPT_DIGEST_MISMATCH` |
| `rollback_receipt` digest 不符／`readback_ok!=true` | 拒 | `LKG_ROLLBACK_RECEIPT_MISMATCH`／`LKG_ROLLBACK_READBACK_FAILED` |
| `status=="LKG"` 但 `owner_ack_ref`／`owner_ack_digest` 空或不符 | 拒 | `LKG_OWNER_ACK_MISSING` |
| `lkg_layer=="RUNTIME_BASELINE_LKG"` 而本 run 無真實 SUNF Runtime 收據 | `HOLD` | `RUNTIME_LKG_NOT_DEPLOYED` |
| 以 `PASS_LOCAL_LKG`／PA 交付 rollback drill 宣稱 production `RollbackAvailable=true` | `BLOCK` | `DELIVERY_LKG_AS_PRODUCTION_LKG` |
| 以新 Cell／模型／Harness 清空原 effect 紀錄 | `BLOCK` | `RECHART_HISTORY_LOSS`（INV-21、T13） |
| 倉儲索引重建改到 canonical record digest | `QUARANTINE` | `DERIVED_INDEX_MUTATED_CANONICAL` |

---

## 8. Schema v3 建議（delta、enum、拒絕條件、最小正／負向測試）

> 本節是**建議規格**，不是已存在檔案。主程序若採用，應新增 `deliverables/contracts/sunf-hmgf-contract-v3.schema.json`（與 v1.2 並存作歷史），並同步 `harness/sunf_gate.py`、`harness/test_sunf_gate.py`、examples 與 `assess/sunf-verify` 收據。所有 `schema_version` 候選 const **3**；v3 gate 拒絕 v1.2 混驗（`SCHEMA_VERSION_MISMATCH`）。

### 8.1 定義總表（`$defs`）

| 定義 | v3 動作 | 必要變更（relative to v1.2） | 主要 enum |
|---|---|---|---|
| `LegacyAlias` | **新增** | required：`schema_version`,`kind`,`legacy_name`,`canonical_function`,`canonical_authority`,`runtime_authority`,`allowed_use`,`forbidden_use`,`deprecated`,`replaced_by_ref`；`additionalProperties:false` | `legacy_name∈{ONE ECP,Native PEP,ONE TQAEP}`；`canonical_function∈{EFFECT_ADMISSION,EFFECT_GUARD,INDEPENDENT_ASSURANCE}`；`canonical_authority∈{AES_1_0_0,AES_1_0_0+PA_ASES_R14}`；`runtime_authority` const false；`allowed_use` items ∈ {`HISTORY`,`CROSSWALK_DISPLAY`,`MIGRATION_NOTE`}；`deprecated` const true |
| `AesCanonicalBinding` | **新增子定義**（只被 `HandoffEnvelope.aes_canonical_binding` 引用） | required：`aes_version`,`build_revision`,`release_pin_digest`,`release_zip_sha256`,`ledger_pin_digest`,`ledger_digest`,`ambp_bundle_digest`,`pa_bundle_revision`,`pa_bundle_digest`,`bound_subject_digest`,`bound_scope_digest`；全 digest 64-hex；`additionalProperties:false` | `aes_version` enum `["1.0.0"]` |
| `HandoffEnvelope` | **改** | 新增 required：`aes_canonical_binding`、`envelope_digest`；條件式 `readback_plan_ref`；`mapped_types[]` items 改 enum（SUNF-16）；`contract_versions[].contract` enum（SUNF-16）；ban 欄位擴充 | `mapped_types` ∈ {CellProfile, CellInstance, IntentContract, LocalChartSpec, ProjectionContract, BoundaryContract, BoundaryMapSpec, CompositionContract, TopologyWitness, WorkOrder, CoordinationLease, EffectIntent, EffectReceipt, RechartProposal, EvolutionProposal, QualificationReceipt} |
| `EffectIntent` | **改** | `mission_id` 新 required；`attempt` 刪除；`attempt_id`（string）＋`retry_count`（integer 0/1）required；ban `runtime_lease_ref`,`ecp_permit_ref` | `retry_count∈{0,1}`；`requested_authority` 不變 |
| `EffectReceipt` | **改** | `mission_id` 新 required；新增 `guard_state`,`attempt_id`,`retry_count`,`reconcile_evidence_ref`,`receipt_digest` required；`reconciled_at` 改 nullable；`observed_outcome` 保留；`observed_digest`/readback 欄位 nullable 保留 | `guard_state∈{APPLIED,UNKNOWN,NOT_APPLIED}`；`observed_outcome∈{APPLIED,NOT_APPLIED,UNKNOWN}`；`retry_count∈{0,1}` |
| `GateReceipt` | **改** | 新增 required：`review_profile`,`reviewer_context_id`,`maker_context_id`,`receipt_digest`；`issuer_authority` 改 enum | `review_profile∈{RRR,ABAR,FSAR}`；`issuer_authority∈{AES_STAGES_V1,AES_V1_AUDIT,PA_ASES_ASSURE,PROVIDER_READBACK}` |
| `QualificationReceipt` | **改** | 新增 required：`acceptance_scope`,`round_no`,`plan_digest`,`maker_context_id`,`reviewer_context_id`,`assurance_authority`,`receipt_digest`；保留 F-03 的 manifest／exact-set／skipped 約束 | `acceptance_scope∈{TASK,PHASE,MISSION}`；`assurance_authority∈{AES_ORCHESTRATOR_VERIFY_ACCEPT,AES_V1_AUDIT_FINAL_GATE,PA_ASES_ASSURE}`；`verdict∈{QUALIFIED,REJECTED,INSUFFICIENT}` |
| `ReleaseDecision` | **改** | `gate_id` enum 更名：`TQAEP-INDEPENDENT`→`AES-ASSURANCE-INDEPENDENT`；新增 required `release_class` | `gate_id∈{AES-ENGINEERING,E12-DOMAIN-COMPILER,SUNF-NATIVE-EFFECT,AES-ASSURANCE-INDEPENDENT,REGRESSION,LKG-RESTORE}`；`release_class∈{LOCAL_TEST_ONLY,PRODUCTION}` |
| `LKGManifest` | **改** | 新增 required：`lkg_layer`,`delivery_binding`,`effect_ledger_checkpoint_digest`,`unresolved_unknown_effects`,`rollback_drill_receipt_ref`,`rollback_drill_receipt_digest`,`owner_ack_ref`,`owner_ack_digest`,`derived_index_build_refs`；選配 `kept_failed_ref` | `lkg_layer∈{DELIVERY_ARTIFACT_LKG,RUNTIME_BASELINE_LKG}`；`status∈{LKG,CANDIDATE,HOLD,REVOKED}` |
| `AuthorityBinding`／`WorkPackage`／`EvaluationArm`／`SourceDisposition` | 僅版本升級 | `schema_version` const 3；其餘欄位不變（回歸檢查） | 不變 |
| `oneOf` | 改 | 加入 `LegacyAlias`；`AesCanonicalBinding` 不進頂層 `oneOf`（只作子定義）；其餘成員不變 | — |

**跨欄規則（schema 表達不到的，gate 必須做）**：

- Handoff：`subject_digest`／`scope_digest`／`envelope_digest` 重算；binding 的 bound copy 相等；本地 pin 檔重算；`mapped_types` 含 `EffectIntent` 或 `requested_authority=="RUNTIME_EFFECT"` ⇒ `readback_plan_ref` 非空；`from_domain!=to_domain`；`issued_at<=now<expires_at`；ban 欄位與 legacy 名。
- Effect：`guard_state==observed_outcome`；APPLIED 的 readback 三件套＋provider_receipt_ref＋observed_digest 全在；UNKNOWN ⇒ `reconciled_at==null`；NOT_APPLIED ⇒ `reconcile_evidence_ref` 非空且 `reconciled_at` 非 null；`retry_count==1` 必須有先前 NOT_APPLIED 的、有 evidence 的 reconcile；`receipt_digest` 重算；時間順序。
- Gate／Qual：issuer／author 正規化後不相等；`reviewer_context_id!=maker_context_id`；ABAR 12 軸；exact set 與 frozen manifest 集合相等；`skipped_cases==[]`；`receipt_digest` 重算；`issuer_authority`／`assurance_authority` 不在 legacy 名單；`round_no∈{1,2,3}` 且非 bool；`acceptance_scope=="MISSION"` 時 `verdict=="QUALIFIED"` 需對 MISSION required cases 相等。
- Release：required gates 的精確集合（6 個全在、無重複、無未知）；`passed` 必須 `isinstance(bool) and True`；owner_ack confirmed true、digest 相符；`local_only_marker` false；`release_class=="PRODUCTION"` → `FAIL_CLOSED`；`LOCAL_TEST_ONLY` 通過只回 `CANDIDATE_MATCH_TEST_ENV_ONLY`。
- LKG：`status=="LKG"` ⇒ `restore_tested is True`、drill/readback/ledger/owner_ack 全非空且 digest 重算、`unresolved_unknown_effects==0`、`delivery_binding` 全部重算相符；`lkg_layer=="RUNTIME_BASELINE_LKG"` 在現行 run 一律 HOLD（無真實 Runtime 收據）。

### 8.2 最小正向測試（12 項；全部 `NOT_RUN`，待 main／schema owner 實作後執行）

| ID | 案例 | 期望 |
|---|---|---|
| P-01 | `LegacyAlias` legacy_name=`ONE ECP`、canonical_function=`EFFECT_ADMISSION`、canonical_authority=`AES_1_0_0`、runtime_authority=false、deprecated=true | schema 通過；gate `validate_legacy_alias` 回 `[]` |
| P-02 | `HandoffEnvelope` v3：`from_domain=AES`→`to_domain=SUNF-VNMCE`，`mapped_types=["WorkOrder","EffectIntent"]`、有 `readback_plan_ref`、`aes_canonical_binding` 全部正確、`envelope_digest` 重算一致、`requested_authority="RUNTIME_EFFECT"`、`authority_granted=false` | 通過（`ACCEPTED_AS_DATA`，非授權） |
| P-03 | 同 P-02 的同一 `handoff_id`、同一 `envelope_digest` 重送 | `IDEMPOTENT_NOOP`，不重複入帳 |
| P-04 | `EffectIntent` v3：有 `mission_id`、`effect_id` 符穩定公式、`attempt_id="att-1"`、`retry_count=0`、`grant_ref` 對應的 `verify_grant` 為 ALLOW | gate 回 `ok` |
| P-05 | `EffectReceipt` v3：`guard_state="APPLIED"`、`observed_outcome="APPLIED"`，`readback_ref/digest/observed_at`＋`provider_receipt_ref`＋`observed_digest` 全在，`receipt_digest` 重算一致 | `APPLIED_VERIFIED`（可進下游 acceptance 輸入） |
| P-06 | `EffectReceipt` v3：`guard_state="NOT_APPLIED"`、`observed_outcome="NOT_APPLIED"`、`retry_count=0`、`reconcile_evidence_ref` 非空、`reconciled_at` 非 null | `RETRY_ALLOWED_ONCE` |
| P-07 | `EffectReceipt` v3：`guard_state="UNKNOWN"`、`observed_outcome="UNKNOWN"`、`reconciled_at=null` | `SAFE_HOLD`（`reconcile_only_no_retry`） |
| P-08 | `GateReceipt` v3：`review_profile="ABAR"`、`reviewer_context_id != maker_context_id`、axes 恰 12 軸、`exact_cases` == frozen set、`status="PASS"`、`receipt_digest` 一致 | gate 回 `[]` |
| P-09 | `QualificationReceipt` v3：`acceptance_scope="MISSION"`、`round_no=3`、`verdict="QUALIFIED"`、`expected_cases_manifest_ref` 非空、`exact_cases` 集合等於 manifest、`skipped_cases=[]`、context 分離、`receipt_digest` 一致 | gate 回 `[]` |
| P-10 | `ReleaseDecision` v3：`release_class="LOCAL_TEST_ONLY"`，六個 v3 gate id 全部 `passed:true`（bool）、`owner_ack` 綁 subject／scope digest、`local_only_marker=false` | `CANDIDATE_MATCH_TEST_ENV_ONLY`（**不是** release） |
| P-11 | `LKGManifest` v3：`lkg_layer="DELIVERY_ARTIFACT_LKG"`、`status="LKG"`、`restore_tested=true`、drill receipt＋readback 三件套＋owner_ack 全在、`unresolved_unknown_effects=0`、`delivery_binding` 全部重算相符 | 結構驗證通過；claim 仍 `LOCAL/CANDIDATE` |
| P-12 | v1.2 其餘四個定義（`AuthorityBinding`／`WorkPackage`／`EvaluationArm`／`SourceDisposition`）只把 `schema_version` 改 3 | 仍通過 v3 schema 及原 gate 對應函式（無回歸） |

### 8.3 最小負向測試（48 項；全部 `NOT_RUN`，為設計案例）

| ID | 案例 | 期望結果／代碼 |
|---|---|---|
| N-01 | Handoff 夾帶 `grant_ref`／`lease_ref`／`grant_id`／`activation_id` | `REJECT`／`HANDOFF_CANNOT_CARRY_GRANT` |
| N-02 | Handoff 夾帶 `ecp_ref`／`tqaep_ref`／`tqaep_gate_ref`／`assurance_receipt` | `REJECT`／`HANDOFF_LEGACY_ALIAS_AS_AUTHORITY` |
| N-03 | `authority_granted=true` | `REJECT`／`HANDOFF_CANNOT_GRANT_AUTHORITY` |
| N-04 | 缺 `aes_canonical_binding` 或任一子欄 | `REJECT`（required） |
| N-05 | `aes_canonical_binding.bound_subject_digest != subject_digest` | `REJECT`／`AES_BINDING_SUBJECT_MISMATCH` |
| N-06 | `aes_canonical_binding.bound_scope_digest != scope_digest` | `REJECT`／`AES_BINDING_SCOPE_MISMATCH` |
| N-07 | `aes_canonical_binding.release_pin_digest` 與本地 `release-pin.json` 重算不符 | `STALE`→`HOLD`／`AES_RELEASE_PIN_MISMATCH` |
| N-08 | `ledger_pin_digest` 與本地 `ledger-pin.json` 重算不符 | `STALE`→`HOLD`／`AES_LEDGER_PIN_MISMATCH` |
| N-09 | `envelope_digest` 被改一位（tamper） | `REJECT`／`HANDOFF_TAMPER` |
| N-10 | `mapped_types=["EffectIntent","ECP"]` 或 `["TQAEP"]` | `REJECT`（enum）／`HANDOFF_UNMAPPED_TYPE` |
| N-11 | `mapped_types` 含 `EffectIntent` 但無 `readback_plan_ref` | `HOLD`／`READBACK_PLAN_MISSING` |
| N-12 | 同 `handoff_id`，不同 `envelope_digest` | `QUARANTINE`／`HANDOFF_ID_DIGEST_CONFLICT` |
| N-13 | `schema_version=1`（v1.2）送進 v3 gate | `REJECT`／`SCHEMA_VERSION_MISMATCH` |
| N-14 | `requested_authority="RUNTIME_EFFECT"`，下游直接當授權 dispatch 而無 verify_grant ALLOW | `DENY`／`RUNTIME_ADMISSION_REQUIRED` |
| N-15 | `EffectIntent` 出現舊 `attempt:1` 而無 `attempt_id` | `REJECT`／`LEGACY_ATTEMPT_FIELD` |
| N-16 | `attempt_id` 為 bool／數字／空字串 | `REJECT`／`EFFECT_ATTEMPT_ID_INVALID` |
| N-17 | `EffectReceipt` 舊 `attempt` 整數或 `reconciled_at` 對 UNKNOWN 仍填時間 | `REJECT`／`SAFE_HOLD`（`RECONCILE_TIME_CONFLICT`） |
| N-18 | guard `effect_begin` on `UNKNOWN` | `SAFE_HOLD`／`UNKNOWN_BLOCKS_RECONCILE`（AES 真實 `GuardError`） |
| N-19 | guard `effect_begin` while `IN_FLIGHT` | `HOLD`／`EFFECT_IN_FLIGHT` |
| N-20 | guard `effect_begin` on `NOT_APPLIED` when `retry_count==1` | `SAFE_HOLD`／`RETRY_EXHAUSTED` |
| N-21 | `effect_complete` 帶錯 `attempt_id` | `DENY`＋`HOLD`／`STALE_ATTEMPT` |
| N-22 | `effect_complete` 缺 `attempt_id` | `REJECT`／`ATTEMPT_REQUIRED` |
| N-23 | `effect_reconcile` on 非 `UNKNOWN` | `HOLD`／`NOT_RECONCILABLE` |
| N-24 | `effect_reconcile(outcome="UNKNOWN")` 或 `"SUCCESS"` | `REJECT`／`INVALID_OUTCOME` |
| N-25 | `effect_reconcile` evidence 空字串 | `REJECT`／`EVIDENCE_REQUIRED` |
| N-26 | 以另一 mission 重用已存在 `effect_id` | `QUARANTINE`／`EFFECT_MISSION_MISMATCH` |
| N-27 | `guard_state="UNKNOWN"`、`observed_outcome="APPLIED"` | `QUARANTINE`／`GUARD_OUTCOME_CONFLICT` |
| N-28 | `observed_outcome="APPLIED"` 缺 `readback_digest`（或 ref／時間／provider ref／observed_digest） | `SAFE_HOLD`／`READBACK_DIGEST_MISSING` |
| N-29 | `observed_outcome="NOT_APPLIED"` 但 `reconcile_evidence_ref` 空 | `SAFE_HOLD`／`EVIDENCE_REQUIRED` |
| N-30 | `receipt_digest` 與重算不符 | `REJECT`／`RECEIPT_TAMPER` |
| N-31 | 同 `idempotency_key` 異 `payload_digest`（先前已 APPLIED） | `QUARANTINE`／`idempotency_key_payload_conflict` |
| N-32 | 同 key 同 payload 同 scope、先前 APPLIED | `IDEMPOTENT_NOOP`（不再次作用） |
| N-33 | `GateReceipt` 缺 `review_profile` 或缺 context id | `REJECT`（required） |
| N-34 | `review_profile="ABAR"` 但 axes 少一軸 | `REJECT`／`ABAR_AXES_INCOMPLETE` |
| N-35 | `reviewer_context_id == maker_context_id` | `REJECT`／`SELF_ISSUED_RECEIPT`／`REVIEW_SELF_REVIEW` |
| N-36 | `issuer_authority="TQAEP"`／`"ONE ECP"`／`"Native PEP"`（含大小寫變形） | `REJECT`／`LEGACY_ALIAS_AS_AUTHORITY` |
| N-37 | `GateReceipt` exact cases 少／多／重複／`skipped_cases` 非空 | `REJECT`／`EXACT_CASE_SET_MISMATCH`／`SKIPPED_CASES_PRESENT` |
| N-38 | `QualificationReceipt` `round_no=0` 或 `true`；`skipped_cases` 非空 | `REJECT`（integer/min）／`QUALIFICATION_SKIPPED_CASES_PRESENT` |
| N-39 | `ReleaseDecision` 使用舊 gate id `TQAEP-INDEPENDENT` | `FAIL_CLOSED`／`LEGACY_GATE_ID_REJECTED` |
| N-40 | `ReleaseDecision` 缺 `AES-ASSURANCE-INDEPENDENT`／`passed=1`／`passed="PASS"` | `FAIL_CLOSED`／`required_gate_missing`／`gate_not_true` |
| N-41 | `ReleaseDecision.release_class="PRODUCTION"` | `FAIL_CLOSED`／`PRODUCTION_UNIVERSE_INCOMPLETE` |
| N-42 | `owner_ack.scope_digest != decision.scope_digest` | `FAIL_CLOSED`／`owner_ack_scope_mismatch` |
| N-43 | `LKGManifest` `status="LKG"` 但 `restore_tested=false` | `REJECT`／`LKG_RESTORE_NOT_TESTED` |
| N-44 | `LKGManifest` `status="LKG"` 但 `unresolved_unknown_effects=1` | `HOLD`／`LKG_UNRESOLVED_UNKNOWN_EFFECTS` |
| N-45 | `LKGManifest` 有 readback 欄但無 `delivery_binding`／`owner_ack` | `REJECT`（required） |
| N-46 | `delivery_binding.rollback_receipt_digest` 與實際 rollback receipt 重算不符 | `REJECT`／`LKG_ROLLBACK_RECEIPT_MISMATCH` |
| N-47 | `LegacyAlias.runtime_authority=true` 或 `deprecated=false` | `REJECT`（const） |
| N-48 | 以 PA `PASS_LOCAL_LKG`／交付 rollback drill 宣稱 production `RollbackAvailable=true` | `BLOCK`／`DELIVERY_LKG_AS_PRODUCTION_LKG` |

（N-01～N-48：設計案例；不在本 lane 執行。主程序可挑最小必要子集實作，但不可少於涵蓋五契約各自的「授權不擴張、狀態機守衛、exact-set／independence、release fail-closed、LKG 未演練不得升格」五類。）

---

## 9. v2 藍圖 §4–§8 逐節 v2 → v3 diff（給 main 的改稿清單）

| v2 位置 | v2 原文要點 | v3 替換／新增 | 依據 |
|---|---|---|---|
| §4.2（v2 藍圖 203–216 行） | 把 `ONE ECP／Native PEP`（214）與 `ONE TQAEP`（215）列為「唯一主要權威」 | 刪除這兩列為 authority；新增一行「LegacyAlias（非權威：功能角色歷史別名）」；把 ECP／TQAEP 功能併入 **AES 1.0.0（orchestrator＋RoundGuard＋stages_v1＋v1_audit）** 的「作用准入／effect 守衛／獨立驗收」與 PA-ASES 的「oracle／exact-set assurance」 | §3.2、§3.3、§3.4 |
| §4.3（218–235 行） | 兩域對照，未列實作接口 | 加入「實作對照（orchestrator／RoundGuard／PA assure）」、「殘餘 Provider/OS enforcement」，在公式註明 `A_valid_runtime_lease` 由 AES `lane_leases`（ACTIVE／expiry／fencing_token）決定 | §3.5 |
| §4.4（237–243 行） | 五個不可跨越邊界 | 保留五項並新增六條「雙權威禁令」；明言 SUNF 域不再宣稱自己是第二作用准入／驗收權威 | §3.4 |
| §5.2（253–274 行） | HandoffEnvelope v1.2 表 19 欄 | 用 §4.2 的 v3 表；新增 `aes_canonical_binding`、`envelope_digest`、條件式 `readback_plan_ref`；`contract_versions[].contract`／`mapped_types[]` 改 SUNF-16 enum；ban 清單擴充；`schema_version=3` | SCH:79-235、GATE:53-78、本報告 §4.2–4.3 |
| §5.3（276–286 行） | Handoff 狀態機 | 加入 binding pin 不符 → `STALE`→`HOLD`；tamper → `REJECT`；legacy 欄位／名 → `REJECT`；條件式 `READBACK_PLAN_MISSING` | §4.4 |
| §5.4（288–298 行） | 交叉域對映表；列有「由 ONE ECP／Native PEP 決定作用」 | 改為「由 AES orchestrator `verify_grant`＋RoundGuard 決定；Provider 只提供 enforcement／readback 事實」；PA→SUNF 列加 `aes_canonical_binding` 與 `readback_plan_ref` | §3.4、§4.2 |
| §5.5（300–313 行） | Handoff 拒絕矩陣 | 用 §4.5（新增 binding 不符、legacy 欄位、envelope tamper、readback_plan 缺） | §4.5 |
| §6.1（319–329 行） | EffectIntent／EffectReceipt v1.2 欄位；含 `attempt ∈ {1,2}` | 用 §5.2／§5.3 的 v3 欄位表；`attempt` 刪除→`attempt_id`＋`retry_count`；新增 `mission_id`、`guard_state`、`reconcile_evidence_ref`、`receipt_digest`；`reconciled_at` 對 UNKNOWN 必為 null；`observed_outcome` 只在 APPLIED 且 readback 齊時才 `APPLIED_VERIFIED` | SCH:238-437、RG:447-529 |
| §6.2（331–344 行） | 七項 Permit 抽象式 | 保留式；新增每項的 AES 實作欄與殘餘（§6.1） | §6.1、ORCH:597-708 |
| §6.3（346–359 行） | 狀態機 | 用 §5.5.1（guard 真轉移）＋§5.5.2（契約層）；區分 guard 層與 readback 層 | RG:447-529 |
| §6.4（361–370 行） | 8 條不可協商規則 | 保留 C1–C9（其中第 4 條明寫 `NOT_APPLIED` 唯一來源是 `effect_reconcile`；第 2 條保留 readback 三件套）＋新增 C10–C12（guard 非安全邊界、時間順序、evidence 必須可重算 ref） | §5.6 |
| §6.5（372–374 行） | 最小事件序列 | 保留；註明 guard 層 `effect_begin/complete/unknown/reconcile` 與事件 `EffectRequested/Dispatched/Observed/Reconciled/Compensated` 的對應 | SUNF:14500-14517 |
| §7.1（380–386 行） | `ONE ECP／Native PEP` 是「唯一正式作用法位」；「ONE ECP 不得接受 AES LaneLease」 | 改寫為：作用准入決策權威＝AES 1.0.0（orchestrator＋RoundGuard）；准入點只接受 **AES guard 驗證過的 active grant／lane_lease 列與 fencing_token**（不接受呼叫端自帶的 LaneLease 物件、requested_authority、能力清單或模型自信）；不可繞過的平行 effect pipeline 不存在；CoordinationLease 功能欄位對映 `lane_leases`（holder、scope、grant_ref、ttl、budget、fencing_token、revoked…） | ORCH:316-325,597-708；RG:447-529；§3.2 |
| §7.2（388–396 行） | `ONE TQAEP` 是「域內獨立驗收法位」；GateReceipt／QualificationReceipt 必備 | 改寫為「獨立驗收堆疊」（§6.2 四層）；`GateReceipt`／`QualificationReceipt` 欄位用 §6.4 v3；獨立性以 `reviewer_context_id != maker_context_id`＋authority flags 強制（AES stages_v1），`issuer_principal` 正規化不等於 author；canonical principal registry／簽章仍 OPEN | STAGES:76-77,97-108,170-182；§6.2–6.4 |
| §7.3（398–409 行） | 四軸＋四證據軸 | 保留不變；只把「TQAEP」稱呼改成「獨立驗收堆疊」 | SUNF:14758-14763 |
| §7.4（411–436 行） | Release AND 公式＋ `TQAEP-INDEPENDENT` gate；「本輪 schema v1.2 最小硬 gate 集合」 | 公式不變；gate 名改 `AES-ASSURANCE-INDEPENDENT`；新增 `release_class` 與 `PRODUCTION` → `FAIL_CLOSED`；六 gate 通過只叫 `CANDIDATE_MATCH_TEST_ENV_ONLY` | SCH:684-693；GATE:166-192；§6.4 |
| §7.5（438–447 行） | Gate／Qualification 拒絕表 | 用 §6.5（新增 legacy alias、review context、receipt digest、legacy gate id、release_class PRODUCTION） | §6.5 |
| §8.1（453–459 行） | `LKGManifest` 必要欄位（v1.2） | 用 §7.2／§7.3 v3 表（`lkg_layer`、`delivery_binding`、ledger checkpoint digest、unresolved、drill receipt、owner_ack、derived index） | SCH:744-840；PA deliver / delivery_v1 |
| §8.2（461–467 行） | 升格 LKG 五條件 | 保留五條件；加入 §7.4 的 digest 重算清單與「`unresolved_unknown_effects==0`／drill receipt／owner_ack」；明言 `DELIVERY_ARTIFACT_LKG` 不等於 `RUNTIME_BASELINE_LKG` | §7.4 |
| §8.3（469–500 行） | 十步 rollback；必備不變量 | 十步保留；每步補工具對應（§7.4 表）；補充「guard 只可由 `effect_reconcile(outcome∈{APPLIED,NOT_APPLIED}, evidence≠"")` 離開 UNKNOWN」；失敗路徑以 PA `LKG_INVALID`／`STORAGE_FAILED` 顯示 | RG:509-522；PA deliver:528-566 |
| §8.4（491–508 行） | STALE／Revoke 傳播 | 保留；新增 baseline pin 變更 → 所有帶 `aes_canonical_binding` 的 handoff STALE；`stale_closure` 純函式（`sunf_gate.py:233-244`）作參考；衍生索引不得改 canonical digest | §7.5 |
| §8.5（510–516 行） | 目前 LKG 狀態（不得宣稱 production） | 保留並補充：`PASS_LOCAL_LKG`／PA rollback drill／`RELEASE-2026-12-24-V1.md` 的 rollback LKG 全部只屬交付物件層；`RUNTIME_BASELINE_LKG` 不存在、`RollbackAvailable=false` | PA BX09、RELEASE、ROLLBACK.md |
| §15（803–825 行） | 17 條證據定位帳本 | 加入本報告 §11 的 AES／PA 定位（至少 release-pin、release-pin sha、ledger-pin、round_guard effect API、orchestrator verify_grant／verify_accept、stages_v1、v1_audit、assure、deliver／delivery_v1）與新版 schema 位置 | 本報告 §11 |

**不需要改的 v2 段落**：§0 執行裁決、§1 方法與六層上位裁決、§2 L0–L7（SUNF 本體不變）、§3 意圖摘要、§9 十六契約／24 不變量清單、§10 下位 Profile、§11 AFC、§12 JIT／DAG（本 lane 不涉）、§13 A0–A4 全部 NOT_RUN（不變）、§14 狀態矩陣（v3 仍 HOLD／FAIL-CLOSED）。

---

## 10. 殘餘 OPEN CR 與交給 main 的施工指示

### 10.1 本 lane 未關閉／新增的 OPEN CR

| ID | 內容 | 為何仍 OPEN | 建議 owner |
|---|---|---|---|
| `CR-V3C-01` | schema v3（§8）尚未建立、未改 harness／tests／examples | 本 lane 唯讀，只可寫 `research/lanes/upper_contracts/`；任何 schema 變更須 main 施工＋fresh review | main＋schema owner |
| `CR-V3C-02` | `aes_canonical_binding` 的 `ambp_bundle_digest`／`pa_bundle_digest` 值未填 | 本 lane 未讀 AMBP／PA bundle 檔；必須由 main 以本次實際 toolchain 收據值填入，並在 gate 以重算比對，不得捏造 | main |
| `CR-V3C-03` | canonical bytes 的 domain prefix（`sunf-hmgf-v3:subject`／`scope`／`handoff`）與 pin file digest（raw bytes vs canonical JSON）需凍結 | 本報告提出公式；若 main 採 canonical JSON digest，必須同步改公式與測試，不可兩式混用 | schema owner |
| `CR-V3C-04` | `ReleaseDecision` 的 production 完整 gate universe 與 Owner ACK 簽章 | R-09 未解：`release_class=="PRODUCTION"` 一律 `FAIL_CLOSED`；E01–E14、SUNF-Legacy、SUNF-Independent、獨立 assurance、LKG drill 的完整枚舉仍待 Owner／政策凍結 | Owner／main |
| `CR-V3C-05` | principal registry、密碼學簽章、host 證明 | `stages_v1` 只以 `reviewer_context_id` 字串分離；AES `verify_grant`／`verify_accept`／`v1_audit` 回報 `host_authenticity_verified:False`；`qualification.md` 正式 QUALIFIED＝否 | Owner |
| `CR-V3C-06` | `EffectIntent.scope.targets ⊆ grant 範圍` 的 adapter 檢查尚未實作 | AES `verify_grant` 檢的是 `write_scope`（task/lane/scope 字串）；`EffectIntent.scope.targets` 與 grant 的對應需另寫 mapper／gate | main |
| `CR-V3C-07` | `effect_reconcile` 不收 `attempt_id`，`evidence` 是任意非空字串；guard 不存 readback digest | v3 在契約層強制 `reconcile_evidence_ref` 可重算＋`readback` 三件套，但 AES 原始碼未變；ledger 層（同 key 異 payload）仍需 adapter／SUNF 實作（R-04／R-05） | main＋AES owner |
| `CR-V3C-08` | 無任何 `RUNTIME_BASELINE_LKG`；`PASS_LOCAL_LKG` 僅歷史交付物件 | PA `BX09` 是歷史 `PASS_LOCAL_LKG`；`RELEASE-2026-12-24-V1.md` 的 rollback LKG 是舊插件版本；皆不構成 Runtime LKG 演練 | main |
| `CR-V3C-09` | v3 schema／harness 執行、bundle、JIT、`sunf-verify` 重綁、fresh review v3 | 本 lane 未執行任何測試或 verifier；這些屬於 main 後續步驟，完成前不得宣稱通過 | main |
| `CR-V3C-10` | 「AES 取代 ECP／TQAEP」的來源歸屬 | AES 原文從無「取代 ONE TQAEP」字樣；v3 必須以「**AES 功能承接＋舊名 LegacyAlias（本藍圖分析裁決）**」表述，不得寫成 AES 文件自稱或原文引文 | main 撰稿 |
| `CR-V3C-11` | R-12～R-16、R-18～R-20 等不屬五契約核心的紅隊缺口（stale propagation 全幅、下位 Profile 越權、執行安全、KAF 碰撞、來源 rights、JIT 有界、Frozen Oracle） | 本 lane 只覆蓋 R-01～R-11 的五契約部分、R-17 宣稱上限與 R-20 的應用側；其餘仍需 main／其他 lane 處理 | main＋其他 lane |
| `CR-V3C-12` | `LegacyAlias` 是否進 schema 頂層 `oneOf`、是否要 `validate_legacy_alias`；以及 `ONE ECP`／`ONE TQAEP` 字樣可否保留於藍圖 §15 歷史引文 | 本報告建議進 `$defs` 但不進 `oneOf`（避免歷史 alias 被當有效交件型別）；歷史引文可保留但須標「歷史／上位原文」 | Owner／schema owner |

### 10.2 給 main 的最小施工順序（依賴有序）

1. **讀本報告 §3–§9**；在 `deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` §4–§8 套用 §9 的 diff；§15 加入 §11 的 AES／PA 關鍵定位；§0／§14 狀態仍 `HOLD`／`FAIL-CLOSED`／`TEST_ENV_ONLY`。
2. 新增 `deliverables/contracts/sunf-hmgf-contract-v3.schema.json`（§8.1），更新 `examples/*.json` 至 schema_version 3；若時間不足，至少改 `HandoffEnvelope`、`EffectIntent`、`EffectReceipt`、`ReleaseDecision`、`LKGManifest` 與新增 `LegacyAlias`／`AesCanonicalBinding`。
3. 更新 `harness/sunf_gate.py`：`validate_handoff` 加 binding／envelope digest／SUNF-16 mapped types／conditional readback_plan_ref／extended ban；effect 改 `attempt_id`＋`retry_count`＋`guard_state`＋`receipt_digest`；gate/qual 加 `review_profile`、context 分離、`receipt_digest`、issuer_authority allowlist；`evaluate_release` 改六 gate enum、`release_class`、legacy gate reject；`validate_lkg` 加 `lkg_layer`／`delivery_binding`／drill／owner_ack／unresolved；新增 `validate_legacy_alias`、`validate_aes_canonical_binding`。
4. 更新 `harness/test_sunf_gate.py`：實作 §8.2 P-01～P-12 與 §8.3 中可落地的 N 案例（至少涵蓋 commit 前 smoke：legacy alias、binding mismatch、UNKNOWN／RETRY／APPLIED 無 readback、self-review、legacy gate、PRODUCTION、LKG untested／unresolved）。
5. 重跑 harness、bundle、JIT、`sunf_verify.py`；更新 `assurance/sunf-verify.json`（必綁新藍圖 bytes／SHA-256）與 fresh review；在報告與 README 只寫**實際跑過**的結果。所有「TESTS PASS」若只是局部 smoke，須標明覆蓋範圍。
6. 若 main 決定**不採** schema v3（時間或風險），最低限度也要：在藍圖把 §4.2 的 ECP／TQAEP 由 authority 改為 LegacyAlias、把 §5.2 的 `aes_canonical_binding`／digest 規則文字化、把 §6 換成 guard 對映表、§7 換成獨立驗收堆疊、§8 換成 delivery_binding 表；並在 lab notes 標明 schema 仍是 v1.2 而藍圖已不宣稱 schema 已覆蓋 v3。**不得**文字改為 v3 而 schema／harness／收據仍是 v1.2 卻宣稱 v3 已驗證。

---

## 11. 附錄｜可重算證據定位帳本（AES／PA／上位來源）

> 路徑縮寫：`V3RUN/`＝`AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/`；`V2RUN/`＝`AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_2026-12-24/`；`UPG/`＝`AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/`；`AES/`＝`../AES_Workspace/AES/`；`PA/`＝`../AES_Workspace/AES-PA-ASES/`。`V2`=`V3RUN/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md`（bytes 83,978／SHA-256 `68f7…a954`）；`SCH`=`V3RUN/deliverables/contracts/sunf-hmgf-contract-v1.schema.json`；`GATE`=`V3RUN/harness/sunf_gate.py`；`TEST`=`V3RUN/harness/test_sunf_gate.py`；`CANON`=`UPG/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md`；`SUNF`／`CRE` 在 `source/`；`RT`=`V2RUN/research/lanes/assurance_redteam/REPORT.md`；`FR1/2/3`=`V2RUN/assurance/fresh-review-v{1,2,3}.md`。以下行號皆為 UTF-8 實體行。短引文中若原文含表格分隔符 `|`，以全形 `｜` 或 `/` 呈現以免破壞 Markdown 表格；語意與原文一致。

| # | 來源與定位 | 短引文／事實 | 用於 |
|---:|---|---|---|
| E-01 | `V2:214` | 權威矩陣列「**ONE ECP／Native PEP**」為「正式作用准入與實際作用邊界執法者」 | §3.1 問題 |
| E-02 | `V2:215` | 權威矩陣列「**ONE TQAEP**」為「域內獨立驗收法位」 | §3.1 問題 |
| E-03 | `V2:232` | `A_effective ⊆ A_sender ∩ A_receiver ∩ A_work_order ∩ A_scope ∩ A_valid_runtime_lease` | §3.5 保留交集式 |
| E-04 | `V2:253-273` | v1.2 `HandoffEnvelope` 必要欄位表；`requested_authority` 表列為「**申請**；不授予權限」 | §4.2 diff |
| E-05 | `V2:323` | v1.2 EffectIntent 含「`attempt ∈ {1,2}`」 | §5.2 需拆成 `attempt_id`＋`retry_count` |
| E-06 | `V2:344` | 「`GrantValid` 指 SUNF Runtime 作用域的有效授權／lease，不是 AES 工程 Grant」 | §3.5 授權不可跨域 |
| E-07 | `V2:366` | 「`NOT_APPLIED` 只可一次有界 retry」 | §5.6 規則 C5 |
| E-08 | `V2:385` | 「ONE ECP 不得接受 AES `LaneLease`、`requested_authority`、能力清單或模型自信作為取代」 | §9 §7.1 diff（v3 改為只接受 guard 驗證列與 fencing） |
| E-09 | `V2:390` | 「TQAEP 只做域內獨立 acceptance／qualification」 | §6.2 對照 |
| E-10 | `V2:431` | 「本輪 schema v1.2 的最小硬 gate 集合…`TQAEP-INDEPENDENT`…」 | §6.4 gate 更名 |
| E-11 | `V2:457` | `LKGManifest` 必要欄位列舉 | §7.2 基準 |
| E-12 | `V2:472-482` | 回滾十步（`STOP_NEW_EFFECTS`→…→`REVIEW`） | §7.4 保留步驟 |
| E-13 | `SCH:4` | `"title": "SUNF-VNMCE V2.0-HMGF Candidate Contract Set v1.2 (fresh-review hardened)"` | v3 新檔理由 |
| E-14 | `SCH:79-235` | `HandoffEnvelope` 定義（required 19 欄；`additionalProperties:false`）；無 `aes_canonical_binding`／`envelope_digest` | §4.2 新增 |
| E-15 | `SCH:238-330`（`:253`、`:321`） | `EffectIntent` required 含 `"attempt"`（integer 1..2） | §5.2 `attempt` 刪除 |
| E-16 | `SCH:332-437`（`:351`、`:428`） | `EffectReceipt` required 含 `"attempt"`；`reconciled_at` required 非 nullable | §5.3／§7.2 改 nullable |
| E-17 | `SCH:540-636`（`:555`） | `QualificationReceipt` required 含 `"expected_cases_manifest_ref"`；`exact_cases` minItems 1；`skipped_cases` maxItems 0 | §6.4 保留 F-03 修正 |
| E-18 | `SCH:684-693`（`:689`） | `ReleaseDecision.required_gates[].gate_id` enum 含 `"TQAEP-INDEPENDENT"` | §6.4 gate 更名 |
| E-19 | `SCH:744-840` | `LKGManifest` 定義（`restore_tested`、`effect_ledger_ref`、`preserved_history_ref`、`status` 等） | §7.2 增量基礎 |
| E-20 | `GATE:53-78`（`:55`,`:59-60`,`:68-72`,`:74`） | `validate_handoff` required 清單、ban 欄位（`grant_ref`／`lease_ref`／…）、mapped types registry 迴圈、`expires_at<=now` 過期 | §4.2／§4.5 擴充 |
| E-21 | `GATE:101-124`（`:112`,`:113-116`,`:117-123`） | `reconcile_effect`：`UNKNOWN`→`SAFE_HOLD`；`NOT_APPLIED`→`RETRY_ALLOWED_ONCE`；`APPLIED` 無 readback→`SAFE_HOLD` | §5.4／§5.7 對照 |
| E-22 | `GATE:126-164`（`:130-132`,`:137`,`:140`；`:150-152`,`:156`,`:158`） | `validate_gate_receipt`／`validate_qualification` 的 issuer 與 author 比對（casefold）、`status!='PASS'`、exact set 比對、manifest ref 必要 | §6.5 保留並擴充 |
| E-23 | `GATE:166-192`（`:178`,`:182-183`,`:184-189`,`:190`） | `evaluate_release`：未知 gate `unknown_gate`、必要六 gate、owner_ack 綁 subject／scope digest、`local_only_marker` 必須 false | §6.4／§6.5 |
| E-24 | `GATE:194-205`（`:199`,`:200`,`:203-204`） | `validate_lkg`：`restore_tested` 必須 true、必要 ref、`manifest_digest`／`restore_readback_digest` 64-hex | §7.2 保留並加嚴 |
| E-25 | `GATE:233-244` | `stale_closure`：typed dependency graph 反向可達 closure | §7.5 |
| E-26 | `TEST:26-137` | `test_sunf_gate.py` 已定義 authority／handoff／admit／reconcile／gate／qualification／release／LKG／work package 等 unittest（本 lane 未重跑） | §9、§12 非宣稱 |
| E-27 | `CANON:201` | 「一個工程控制面（AES）、一個研究證據面（AES-CKRS）、一個單一登錄（E12-KAF）…一個 Runtime（SUNF-VNMCE）」 | §2.1 |
| E-28 | `CANON:297` | `HandoffEnvelope`「`requested_authority` 只能是 `NONE／READ_ONLY／ENGINEERING_BUILD／RUNTIME_EFFECT` 之一，且 handoff 不自動授予該權限」 | §4.1 |
| E-29 | `CANON:299` | `EffectReceipt`：「`UNKNOWN` → `SAFE_HOLD`；`APPLIED` 無 readback → `SAFE_HOLD`；`NOT_APPLIED` 只允許一次 retry」 | §5.6 |
| E-30 | `CANON:310` | 「effect id／idempotency key 穩定；同 key 異 payload → `QUARANTINE`；`UNKNOWN` → `SAFE_HOLD` 先對帳；`NOT_APPLIED` 只可重試一次；作者不得自簽；同一時刻只有一個 ACTIVE change」 | §5.6 C4–C6 |
| E-31 | `CANON:315` | 「`requested_authority` 是申請，不是授權；SUNF 准入由 ONE ECP／Native PEP／TQAEP 自行決定」 | §4.1、§9（v3 將「SUNF 准入」改為 AES 決策） |
| E-32 | `SUNF:14431-14446` | 十六原生契約表；`CoordinationLease`「暫態協調資格」、`EffectIntent`「預期作用」、`EffectReceipt`「實際作用及對帳」、`QualificationReceipt`「獨立資格結果」 | §3.4、§8.1 SUNF-16 enum |
| E-33 | `SUNF:14507-14510` | 事件權威：`EffectRequested` MHC／RPEP、`EffectObserved` 實際作用 Provider、`EffectReconciled` SUNDF／RPEP、`TaskAccepted` TQAEP | §5.5／§9（v3 事件權威改名 AES 堆疊） |
| E-34 | `SUNF:14515` | 「事件必須包含唯一 ID、作用域、版本、來源、因果引用、時間、證據及必要的冪等鍵」 | §5.6 C6、§7.5 |
| E-35 | `SUNF:14517` | 「對外部不可逆作用不能只依賴事件重播保證不重複執行；必須結合 Provider 的冪等及實際效果查詢契約」 | §5.1、§5.4 |
| E-36 | `SUNF:14530` | `INV-04`「能力不等於權限」 | §2.1 |
| E-37 | `SUNF:14541` | `INV-15`「未知外部效果必須先對帳」 | §5.6 C4 |
| E-38 | `SUNF:14544-14545` | `INV-18`「RSI 不得自行驗收」；`INV-19`「不得自行修改 Frozen Oracle」 | §2.1、§6.2 |
| E-39 | `SUNF:14547-14549` | `INV-21`「Re-charting 不得遺失作用歷史」；`INV-22`「失效資格必須傳播、撤銷或降級」；`INV-23`「正式演化必須具備版本及回退」 | §5.6 C9、§7.5 |
| E-40 | `SUNF:14556-14567` | `Permit(a)=IdentityValid∧GrantValid∧ScopeValid∧FreshnessValid∧LocalAdmission∧ResourceAvailable∧InvariantValid`；「上述所有條件均為硬性判定，不得透過價值分數補償」 | §6.1 |
| E-41 | `SUNF:14209`／`14217`／`14219` | 「`EFFECT_UNKNOWN` 停止重試，先對帳」；Re-charting 程序「異常辨識 → 隔離 → 未知效果對帳 → Checkpoint → 選擇合格替代能力 → 狀態遷移 → 邊界驗證 → 恢復 → 獨立效果核驗」；「禁止因更換 Cell、模型或 Harness 而遺失原有外部作用記錄」 | §5.6 C4／C9、§7.4 |
| E-42 | `SUNF:14669` | 「AES 是施工控制責任，SUNF 是運行控制責任。兩者透過正式契約連動，不應互相取代」 | §2.1 |
| E-43 | `SUNF:14758-14763`／`14781`／`14818` | 四軸驗收表；「四軸不得以平均分數互相抵銷」；`T13` Re-chart 遺失歷史→`BLOCK`；「任何必要項目為 MISSING、BLOCKED 或 NOT_RUN，正式發布均保持 HOLD」 | §6.4、§7.4 |
| E-44 | `CRE:1169` | 「AES 的工程閉環和 SUNF 的產品閉環必須分開」 | §3.5 |
| E-45 | `CRE:1179` | 「兩者可經授權交換證據，但不是同一個狀態機，也不能共用一個未定義的『最終批准』欄位」 | §3.4 驗收不可混用 |
| E-46 | `CRE:1181` | 「SUNF 的 ONE TQAEP 仍需確認該功能是否具有使用資格、作用權限與實際效果」 | 產品效果不能由工程 PASS 推得 |
| E-47 | `CRE:1368-1376` | 概念映射表列 `ExecutionGrant`↔ONE ECP、`AcceptanceReceipt`↔ONE TQAEP、`Engineering LKG`↔Runtime LKG；「這些概念可以相互綁定，但不是相同物件」 | §3.5、§7.1 |
| E-48 | `RT:169-175`（R-06） | Blocking：以 AES 工程 Grant／LaneLease 代替 Runtime 授權、建立第二 ECP/TQAEP | §3.4 雙權威禁令 |
| E-49 | `RT:189-195`（R-09） | Blocking：ReleaseDecision gate 宇宙不完整、`owner_ack` 僅布林 | §6.4 `release_class PRODUCTION` fail-closed、CR-V3C-04 |
| E-50 | `RT:196-207`（R-10/R-11） | 備份不當作已演練可回滾；回滾須保留 effect ledger 與未結 UNKNOWN | §7.1、§7.4 |
| E-51 | `RT:239-244`（R-17） | `TEST_ENV_ONLY` 不得誇稱 formal qualification／J5／release | §1.2、§7.4、§12 |
| E-52 | `RT:278-356` | 紅隊候選 invariants（Handoff strict、EffectReceipt stateful、GateReceipt independence、Release exact gate set、LKG／Rollback） | §4–§8 設計輸入 |
| E-53 | `FR3:5`；`FR1:5`／`FR2:5` | v3 fresh review final verdict `ACCEPT_WITH_LIMITATIONS`；v1／v2 final verdict `REJECT` | §0-8 非宣稱 |
| E-54 | `AES/src/aes/round_guard.py:1-11` | 「Single-authority SQLite round, strategy, activation and effect guard for AES. Local SQLite gives atomic reservation on one host. It is not a security boundary」；「exactly one active activation before `round begin` or `effect begin`」 | §5.1、§5.6 C10 |
| E-55 | `round_guard.py:447-474`（`:462-465`,`:468-473`） | `effect_begin`：已 APPLIED 回 `reused:true`；UNKNOWN 拋 `UNKNOWN_BLOCKS_RECONCILE`；`IN_FLIGHT` 拋 `EFFECT_IN_FLIGHT`；NOT_APPLIED 且 `retry_count>=1` 拋 `RETRY_EXHAUSTED`；retry 更新 `retry_count+1` | §5.4、§5.5 |
| E-56 | `round_guard.py:476-492`（`:480`,`:485-486`,`:487-488`） | `effect_complete` 缺 attempt 拋 `ATTEMPT_REQUIRED`；不符 `STALE_ATTEMPT`；APPLIED 回 `reused:true`；非 IN_FLIGHT 拋 `INVALID_STATE` | §5.4 |
| E-57 | `round_guard.py:494-507` | `effect_unknown` 只接受 `IN_FLIGHT`；`attempt_id` 不符 `STALE_ATTEMPT`；記 `reason`、`state='UNKNOWN'` | §5.4 |
| E-58 | `round_guard.py:509-522`（`:512`,`:514`,`:519`） | `effect_reconcile`：outcome 必須 `APPLIED`／`NOT_APPLIED`；`evidence` 非空（`EVIDENCE_REQUIRED`）；非 `UNKNOWN` 拋 `NOT_RECONCILABLE`；`state ← outcome` | §5.4、§7.4 |
| E-59 | `round_guard.py:524-529`／`:213` | `effect_status` 回列；`init(..., max_rounds: int = 3, ...)` | §5.4 Resource／round 上限 |
| E-60 | `AES/src/aes/orchestrator.py:1-7` | 「The orchestrator is the only writer for activation/grant/lease/ticket/event/delegation/acceptance transitions in the AES SQLite state. It never executes the user's business effect itself」 | §3.2、§5.1 |
| E-61 | `orchestrator.py:316-325` | `_require_active_grant_for_ticket` 取 `g.state='ACTIVE' AND g.expires_at>? AND l.state='ACTIVE' AND l.expiry>? AND l.grant_id=g.grant_id`，否則 `ACTIVE_GRANT_REQUIRED`「需要有效未過期 execution grant 與 active lane lease」 | §6.1 GrantValid／LocalAdmission |
| E-62 | `orchestrator.py:597-708`（`:605-609`,`:626-634`,`:638-655`,`:656-662`,`:663-668`,`:698`） | `verify_grant`：`kind=='EXECUTION_GRANT'`、digest 重算 `GRANT_TAMPERED`、ACTIVE／未過期、mission STOPPED／ACCEPTED、`ACTIVATION_STALE`、`PLAN_REVISION_STALE`／`INVALID`、`LEASE_INVALID_OR_EXPIRED`、`WRONG_TASK`／`WRONG_LANE`／`WRONG_WRITE_SCOPE`；receipt `decision`、`reasons`、`host_authenticity_verified:False` | §3.2、§6.1 |
| E-63 | `orchestrator.py:870-879` | `record_result`：ticket 狀態非 GRANTED → `RESULT_NEEDS_GRANT`；需 active grant 否則 `GRANT_REQUIRED` | §3.2 |
| E-64 | `orchestrator.py:1048-1106`（`:1062-1068`,`:1072-1076`,`:1080-1084`,`:1085-1088`） | `verify_accept`：required（mission/activation/plan/goal/subject/oracle/test_raw_ref/fresh_review_ref/maker_context_id）；digest 64-hex；exact_cases 非空唯一字串；`verdict=='ACCEPTED'`；`round_no` 1..3；`test_raw_sha256` 重算＝檔案 hash | §6.2 |
| E-65 | `orchestrator.py:1090-1106`／`:1120-1141` | TASK/PHASE exact cases 須在 `AMBP/acceptance/cases.tsv`（否則 `ACCEPTANCE_RECEIPT_INVALID`「不在 frozen oracle case registry」）；MISSION `set(cases)==set(full_result.required_cases)` 否則 `MISSION_SCOPE_INCOMPLETE` | §6.2、§6.5 |
| E-66 | `orchestrator.py:1162-1190` | MISSION：未註冊 `MISSION_SCOPE_UNTRUSTED`；runner sha 不符 `MISSION_RUNNER_UNTRUSTED`；registered evidence 各 digest 欄逐一比對 | §6.5 |
| E-67 | `orchestrator.py:1207-1222`／`:1265-1305` | 既有 binding：`ACCEPTANCE_BINDING_STALE` 或回 `reused:True`；MISSION 終態把 ACTIVE grants 改 `REVOKED`、leases `RELEASED`、tickets `REVOKED`，`mission_states='ACCEPTED'` | §6.2、§6.3 |
| E-68 | `AES/src/aes/stages_v1.py:12-28` | `PROFILES=("RRR","ABAR","FSAR")`；`ABAR_AXES` 12 軸；`CLAIM_CEILING="TEST_ENV_ONLY"`；`REVIEW_AUTHORITY="REVIEW_ONLY_NO_REPAIR_NO_TERMINAL"` | §6.2 |
| E-69 | `stages_v1.py:76-77`／`:97-108`／`:170-182` | `reviewer_context_id==maker_context_id` → `REVIEW_SELF_REVIEW`「reviewer context 不得等於 maker context」；flags 須 fresh_context／read_only／no_repair／no_terminal；verify 檢 `receipt.terminal_written`／`repaired` 並 `REVIEW_AUTHORITY_VIOLATION`；ABAR axes 不足 `ABAR_AXES_INCOMPLETE` | §6.2、§6.5 |
| E-70 | `stages_v1.py:203-231` | `stage_admission`：`RRR`→`RRR_ADMITTED`；`ABAR`→`ABAR_ADMITTED`；`FSAR`→`FSAR_ACCEPTED`（next MISSION_TERMINAL_EVIDENCE） | §6.2 |
| E-71 | `AES/src/aes/v1_audit.py:1-32` | 「Thirteen required v1 audits and fail-closed final gate (REQ-AES-130)」；`REQUIRED_AUDITS` 13 項；`CLAIM_CEILING="TEST_ENV_ONLY"` | §6.2 |
| E-72 | `v1_audit.py:872-967`（`:895-912`,`:913-924`,`:926-955`,`:958-966`） | `final_gate`：summary `ok`／binding／digest；13 audit 各 `ok`＋binding＋receipt_digest；checker-negative-tests；review 必須 `verdict=='ACCEPT'`、無 blocking、`reviewer_context_id!=maker_context_id`、`profile=='FSAR'`、subject/plan/oracle digest 一致；輸出 `status = "PASS" if not errors else "FAIL_CLOSED"`、`claim_ceiling`、`host_authenticity_verified:False` | §6.2、§6.5 |
| E-73 | `AES/core/policies/effects.md:3-9`（`:4`,`:5`,`:6`,`:9`） | 「穩定 effect identity：現行 `effect_id` 綁穩定邏輯操作與語意輸入、不含易變 plan/lane/attempt；`attempt_id` 分離」；「`NEW/IN_FLIGHT → APPLIED ｜ UNKNOWN ｜ NOT_APPLIED`；APPLIED 冪等；UNKNOWN 阻塞並要求 reconcile（非空 evidence）；`NOT_APPLIED` 最多一次真正重試，第二次 `RETRY_EXHAUSTED`」；「AES 是唯一決策權威；PA strict execute 每次啟動/task/effect 前 `verify-grant`…」；「缺 host telemetry 為 `UNKNOWN`/null，不補 0」 | §5.2、§5.6、§6.1 |
| E-74 | `AES/core/policies/authority.md:4,6,7,9` | 「PA-ASES 主權：PA-ASES 的 AMBP、291/226 分母、expected、Oracle、trust-root…不因 AES 而改變；AES 只讀原始 PA-ASES_Workspace」；「AES 是 thin execution control plane，不是第四 runtime」；「AES RoundGuard＝mission/activation/round/grant/lease/effect/acceptance 唯一決策權威；PA checkpoint／CKRS JIT＝從屬 run receipts」；「`TEST_ENV_ONLY` 不得寫成正式資格…formal release `NOT_AUTHORIZED`」 | §3.4、§6.1、§12 |
| E-75 | `AES/core/policies/qualification.md:10-11,15` | `QUALIFIED`：**否**（未取得，AES 不自簽）；`DELIVERED`：僅 private candidate wheel／install／rollback drill，非正式交付資格；`formal release NOT_AUTHORIZED` | §7.1、§12 |
| E-76 | `AES/core/release-pin.json:4-10` | `version":"1.0.0"`、`build_revision":"loop1-20261224"`、`sha256":"94116842e5b409cc1fd42503ad9e2f48d220ce6990dbf5342f020acfa7d946fe"`、`bytes":834030`、`file_count":151`、`claim_ceiling":"TEST_ENV_ONLY"` | §4.3、§7.3、§8 |
| E-77 | `AES/core/ledger-pin.json:4-5` | `ledger_digest":"0ed93c7a610001258a69e83ba04ea23a53cf35a69a1862529bd6dac8c0060b2f"`、`raw_digest":"c7c146b2f9d9426f212231802a247b6eca02dbcbe4fde647a05a7c7f913781fa"` | §4.3、§7.3 |
| E-78 | `PA/src/pa_ases/assure.py:1`／`:23-56`（`:38-51`） | 「Assurance: readiness gate, exact-set runner and independent verdict binding (S09)」；`readiness`：bundle validate、`EXACT_SET_DUPLICATE`／`ORACLE_INCOMPLETE`／`EXACT_SET_EMPTY`／`ORACLE_WRITABLE_BY_SUBJECT`／`RUNNER_INCOMPLETE` → verdict `READY`／`HOLD` | §6.2 |
| E-79 | `assure.py:59-168`（`:63`,`:70-79`,`:103-140`,`:139-163`） | `run_exact_set` docstring「Execute every required case once; refuse missing, duplicate or foreign IDs」；duplicate → `EXACT_SET_DUPLICATE`；missing runner → `RUNNER_INCOMPLETE`；missing oracle → `ORACLE_INCOMPLETE`；`verdict = PASS if not failures and not problems and ids==exact_ids`；receipt `kind="PAASES_ASSURANCE_RECORD"`、`receipt_digest`、`product_claim=None` | §6.2 |
| E-80 | `assure.py:171-235`（`:179-187`,`:200-219`,`:228-233`） | `consume` docstring「Consumer-side independent re-adjudication of a receipt (no self-report trust)」；foreign generator → `FOREIGN_GENERATOR`；`FOREIGN_RECEIPT`；`SUMMARY_NOT_PASS`；`EXACT_SET_MISMATCH`；`STALE_OR_FOREIGN_SUBJECT`；`SCOPE_MISMATCH` | §6.2、§6.5 |
| E-81 | `assure.py:269-356`（`:295-300`,`:320-321`,`:341-349`） | `consume`：`DUPLICATE_CASE`／`MISSING_OR_EXTRA_CASE`；observed skipped → `SKIP:{cid}`；`expected_echo_only` → `SYNTHETIC_ECHO:{cid}`；`expected!=oracle` → `EXPECTED_TAMPER:{cid}`；raw sha 不符 → `RAW_MISMATCH:{cid}`；`RECEIPT_TAMPER` | §6.2、§6.5 |
| E-82 | `assure.py:358-424`（`:372-382`,`:395-398`,`:418-423`） | `gate_run`：「skip/cancel/needs-fail/missing required check are all blocking」；`check_aggregate` 每 required check 缺 `sha256`／`source` → HOLD；`verify_producer`：`product_claim` 非 None → `SELF_CLAIM_PRESENT` | §6.2、§6.5 |
| E-83 | `PA/src/pa_ases/deliver.py:95-160`（`:104-115`,`:146-148`） | `verify_install_receipt`：`kind=='PAASES_INSTALL_RECEIPT'`、`receipt_digest` 重算；readback 非空且全部 `ok:true`；`readback_paths` 集合須等於 manifest paths；`file_count` 相符 | §7.1、§7.3 |
| E-84 | `deliver.py:420-470`（`:424-429`,`:458-470`） | `install`：manifest `dist_digest` 不符 `DIGEST_MISMATCH`；`EMPTY_DISTRIBUTION`；`previous = dest.parent / f"{dest.name}.lkg"`；「Re-installing the same digest must not burn the recovery point」 | §7.1、§7.4 |
| E-85 | `deliver.py:528-566`（`:533-536`,`:544-548`,`:553-565`） | `rollback`：先 `verify_install(previous)` 失敗即 `LKG_INVALID`；current rename 為 `<dest>.failed-<ts>`；`verify_install(dest)` 失敗則交換回去並 `STORAGE_FAILED`；`PAASES_ROLLBACK_RECEIPT` 欄位 `restored_version`／`dist_digest`／`kept_failed`／`readback_ok:True` | §7.1、§7.4 |
| E-86 | `PA/src/pa_ases/delivery_v1.py:211-229`／`:260-283` | `verify_install` 檢查 `AES_V1_INSTALL_RECEIPT`、digest 重算、version、逐 readback sha；`rollback_install`：無 `installed.lkg` → `LKG_MISSING`；搬移後 `verify_install(expected_version=..., run_entrypoint=True)`；`AES_V1_ROLLBACK_RECEIPT` 含 `rolled_back_to_version`、`readback` | §7.1、§7.4 |
| E-87 | `PA/delivery/ROLLBACK.md` | 「還原流程：驗 manifest digest → 開新庫 → integrity_check → 比對文件/關聯/版本 → 才建新檔」；「安裝時會保留 `上一版.lkg`；回復後讀回版本與檔頭 digest」 | §7.1 |
| E-88 | `PA/delivery/RELEASE-2026-12-24-V1.md`／`BX09-TASKREF-LKG.json` | 「Rollback LKG: Blueprint Compiler `0.4.0`, FDE Stack `0.2.0` (historical tag/ZIP bytes preserved)」；「Local evidence is `TEST_ENV_ONLY`; `host_authenticity_verified=false`」；BX09 `"verdict": "PASS_LOCAL_LKG"` | §7.1、§7.4（僅交付物件層） |

**小計**：88 條定位（E-01～E-88），其中 66 條來自本輪首次接入的 AES 1.0.0／PA-ASES 原始碼、政策、pin 與交付收據；全部定位與短引文於本輪以 `Get-Content` 唯讀核對。

---

## 12. 最終狀態與非宣稱

- **Lane 狀態**：`DONE`（研究與契約設計完成）。
- **Claim ceiling**：`TEST_ENV_ONLY`／研究候選。本 lane **沒有**執行任何測試、schema 驗證、harness、bundle、JIT、verifier 或 fresh review；§8.2／§8.3 的 P-01～P-12、N-01～N-48 全部 `NOT_RUN`（設計案例）。
- **正式產品狀態**：`HOLD`／`FAIL-CLOSED`。`Owner ACK`、K0、Frozen Oracle、SUNF Runtime、實機 readback、`RUNTIME_BASELINE_LKG`、production release 全部尚未成立。
- **最大風險提醒**：不要把本報告的「AES fullstack 功能承接 ECP／TQAEP」讀成：
  1. AES 文件自稱取代 TQAEP（無此原文）；
  2. AES 單獨完成 Provider/OS enforcement（`orchestrator.py:1-7` 明言不執行業務效果；`round_guard.py:1-5` 明言不是安全邊界）；
  3. guard `APPLIED`＝`APPLIED_VERIFIED`（錯；仍須 readback 三件套）；
  4. v3 schema 已存在或已通過（未；須 main 施工＋fresh review）；
  5. `PASS_LOCAL_LKG`／PA 交付 rollback drill＝SUNF Runtime LKG（錯；只是交付物件層）。
- **下一步唯一入口**：main 依 §10.2 的順序施工；`CR-V3C-01`～`CR-V3C-12` 保留 OPEN，不得以文字改寫冒充已關閉。

**一句話總結**：v3 把 v2 的「ONE ECP／ONE TQAEP 平行法位」重寫為「**AES 1.0.0 fullstack 功能承接＋LegacyAlias 非權威**」，並以 `aes_canonical_binding`、`guard_state`／`attempt_id`／`retry_count`、四層獨立驗收堆疊、`release_class` fail-closed 與 `delivery_binding` 把五個上位契約接到可重算的 AES／PA 實作；所有執行與正式資格驗證仍待 main 後續完成。

---
