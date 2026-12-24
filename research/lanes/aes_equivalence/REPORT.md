# S-V3A｜AES 功能承接／ECP↔TQAEP 等價 lane 報告

**Lane**：`aes_equivalence`（唯讀來源比對；未執行來源程式、未連網、未讀憑證）  
**Scope**：AES 1.0.0／AMBP r14 全棧、PA-ASES FDE Stack 0.4.0、v2 藍圖、CANONICAL PLAN 與 E10-SUNF V1.3-rc.1 的 ECP／TQAEP 原意比對  
**Claim ceiling**：`READ_ONLY_SOURCE_COMPARISON`；本報告是 v3 修補建議，不是效能／正式 qualification／production release 證據  
**Status**：`DONE`（lane 研究交付完成；v3 主藍圖仍由 Main 單一寫入者修補）

---

## 1. 結論摘要

**結論：按功能原意而非字面名稱比對，AES 1.0.0／AMBP r14 全棧已經承接、升級並取代舊 ONE ECP／Native PEP 與 ONE TQAEP 的控制面與保證面功能；但實作分散在「AES 控制面＋PA-ASES 保證 runtime＋Native Host 作用邊界」，不是單一 Python 模組，也不是 AES 自己執行業務作用。**

1. **舊 ECP／Native PEP 的功能原意**是：授權生效、資源與 scope、Harness／Loop 範圍內的作用准入、作用記錄、異常對帳與撤權（`WS/source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:3971-3977,4819-4825`）。AES 以 `activate → DispatchTicket → ExecutionGrant／LaneLease → verify_grant → RoundGuard.effect_* → HostEvent／Result → merge／stop` 承接；實際外部作用仍由 Native Host／Provider 執行，符合原意中的作用邊界，而非把控制面誤當執行器。
2. **舊 TQAEP 的功能原意**是：actual effect／independent readback／independent acceptance／delivery（`E10...:2420-2424,4819-4825`）。AES 以 `RRR／ABAR／FSAR` 分離、非自審、唯讀／不得修補／不得寫 terminal、exact-set/oracle、raw digest 綁定、`verify_accept` 唯一終態與 `final_gate` 承接；PA-ASES `assure.py` 再以 readiness、run_exact_set、consume 做嚴格重裁決，`delivery_v1.py` 做 install readback 與 LKG rollback。
3. **v2 藍圖有真實的權威重複風險**：v2 仍把 `ONE ECP／Native PEP` 與 `ONE TQAEP` 寫成獨立的正式作用法位與獨立驗收法位（`WS/AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_2026-12-24/deliverables/SUNF-VNMCE V2.0-HMGF_工程整合藍圖.md:206,214-215,220-227,331-344,380-396`），並說 AES 不取代 TQAEP、不能核發 Runtime permit／lease。這在字面上會製造第二套作用／驗收權威，與 AES 已具備的功能矩陣衝突。
4. **v3 建議**：把 `ONE ECP／Native PEP`、`ONE TQAEP` 降為 **LEGACY FUNCTION ALIAS**，不再作為獨立權威／服務／Registry；正名為同一個 AES 控制權威下的：
   - **AES Execution Admission Gate（AES-EAG，舊稱 ONE ECP／Native PEP）**＝AES activation／ticket／grant／lease／verify-grant／effect guard＋Native Host 作用邊界；
   - **AES Independent Assurance Gate（AES-IAG，舊稱 ONE TQAEP）**＝AES RRR／ABAR／FSAR＋verify_accept＋final_gate＋PA assure exact-set／consume。
5. **避免「假取代」**：AES 並未在現有 `round_guard` 中完整實作 v2 §6 的 readback/idempotency/grant-bound EffectReceipt 欄位；`round_guard` 的 `effects` 表只有 8 個基本欄位，且 review receipt 以 digest 封存而非密碼學簽章。v3 必須把這些列為 additive schema 與正式簽章 CR，不能把「功能已承接」誇稱成「正式產品驗證已完備」。

---

## 2. 證據基線與路徑縮寫

- `AES/` = `@AES_WORKSPACE@\AES\`
- `PA/` = `@AES_WORKSPACE@\AES-PA-ASES\`
- `WS/` = `@WORKSPACE@\`
- `v2` = `WS/AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_2026-12-24/deliverables/SUNF-VNMCE V2.0-HMGF_工程整合藍圖.md`
- `CANONICAL` = `WS/AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md`
- `E10` = `WS/source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md`

**核心前提（程式碼自己陳明）**：`AES/src/aes/orchestrator.py:1-6` 寫明 orchestrator 是 activation／grant／lease／ticket／event／delegation／acceptance 的唯一 writer，但「never executes the user's business effect itself; it issues bounded tickets/grants and records verified receipts」。因此功能等價的正確單位是 **AES 控制面＋Native Host 執行邊界**，不是把 AES 當成會直接產生外部效果的 Runtime。

---

## 3. 舊 ECP／TQAEP 原意重建

### 3.1 舊 ONE ECP／Native PEP 的功能原意

依 E10 V1.3-rc.1：

- `E10:3971-3977`：「**ONE ECP：Harness ＋ Loop**；授權、資源、實際執行及效果記錄」；對照「**SWNDF／TQAEP**；可信證據、獨立回讀、正式驗收及交付」。
- `E10:4819-4825`：「L5｜ONE ECP；授權生效・實際作用・Harness／Loop 責任」；「L6｜SWNDF／TQAEP；效果與歷史・可信證據・獨立驗收・交付」。
- `E10:2418-2424`：Scoped HARNESS＋Governed LOOP → ONE ECP／Native PEP；ONE TQAEP → Actual Effect／Independent Readback／Accepted Delivery。
- `E10:1603-1643`：准入是九項布林 AND（Grant／Scope／Fresh／Witness／Resource／Policy／Receiver／Digest／Unused）；但同檔 `E10:1641-1643` 明言這只是准入規則形式驗證，「不是對 Native PEP 實際是否完整攔截所有作用的證明」。故 v3 不可把文件／模型驗證當成 Native PEP 已實機攔截。

**功能簇**：A. 授權與範圍核發；B. ticket／lease／fencing／TTL；C. 作用前重驗准入；D. scope 內實際執行與 Harness／Loop 邊界；E. effect 狀態／記錄／對帳；F. 撤權／停止。

### 3.2 舊 ONE TQAEP 的功能原意

- `E10:2420-2424`：「ONE TQAEP；Actual Effect／Independent Readback／Accepted Delivery」。
- `E10:3975-3977`：「SWNDF／TQAEP；可信證據、獨立回讀、正式驗收及交付」。
- `E10:4819-4825`：「L6｜SWNDF／TQAEP；效果與歷史・可信證據・獨立驗收・交付」。

**功能簇**：G. actual readback；H. 獨立（非作者）審查；I. exact-set 與 Oracle；J. 證據軸／反證；K. acceptance／qualification receipt 與 scope／digest 綁定；L. 終態與交付證據。

---

## 4. 功能等價矩陣（原功能 → AES 對應 → 證據 → 差異邊界）

> 判定不是「字面有無 ECP／TQAEP 三字」，而是該功能簇是否被現行 AES 控制面、PA-ASES runtime 或 Native Host 邊界承接。`等價` 代表功能原意已具備；`部分／缺欄位` 代表方向已承接但 schema 或實作仍待補。

| # | 原功能／子功能 | AES／PA-ASES 對應模組、指令、欄位或流程 | 直接證據（locator＋短引文） | 差異／邊界 |
|---|---|---|---|---|
| E1 | 任務 activation、唯一 ACTIVE activation | `orchestrator.activate`；`AES_ACTIVATION_RECEIPT_V2`；activation receipt 綁 mission／mode／goal／plan | `orchestrator.py:94-108`：「requires AES_ACTIVATION_RECEIPT_V2…digest 不符…status/ok 不符」；`orchestrator.py:224-264`：同 receipt 冪等重用、不同 receipt 衝突、stale activation 取代 | AES 控制的是工程 mission 的 activation；不是外部作用已發生。 |
| E2 | Dispatch 前的單次 ticket | `issue_ticket`；`DISPATCH_TICKET`；`single_use_nonce`、`expires_at`、`write_scope` | `orchestrator.py:430-465`：ticket 含 plan／task／lane／role／scope／nonce／expiry，狀態 `ISSUED`；`spec.md:101`：「DispatchTicket 單次使用且本身不授權效果」 | ticket 不是 ECP 授權；只是施工／派遣憑證，須再 grant／lease。 |
| E3 | 授權核發、scope、TTL、fencing、lease | `issue_grant`；`EXECUTION_GRANT`＋`LANE_LEASE`；`fencing_token`、`attempt_id`、`write_scope`、`ticket_id` | `orchestrator.py:526-555`：grant 欄位含 activation／mission／goal／plan／task／lane／role／scope／profile／mode／ticket／attempt／issuer／lease／fencing／expires；`569-590`：LANE_LEASE 同期寫入 | AES grant 綁定工程施工範圍；若要把同一機制用於 Runtime effect，需 v3 新增 `scope_class=RUNTIME_EFFECT` 與獨立授權，不能由工程 grant 直接推導。 |
| E4 | 同 lane 單一 active lease、過期清理、active children 上限 | `issue_grant` 檢查既有 active lease；`_reap_expired`；shared_max_active_children | `orchestrator.py:506-520`：「LANE_LEASE_CONFLICT；lane 已有 active lease；不得雙授權」「ACTIVE_CHILDREN_LIMIT」；`329-364`：到期 ticket／grant／lease 事務清理 | 上限與 TTL 為工程並行邊界；不是產品效果的資源配額。 |
| E5 | 作用前 fresh grant 驗證、scope／task／lane 綁定 | `verify_grant` → `ALLOW／DENY`＋`GRANT_VERIFICATION_RECEIPT`；每次綁 current state_revision／activation／plan／lease | `orchestrator.py:635-668`：逐項檢查 activation／plan revision／lease state／expiry／fencing／lane／grant／task／lane／scope；`669-708`：decision＋reasons＋digest receipt | 此為 grant gate；現行 `round_guard.effect_begin` 只檢查使命與 activation（`round_guard.py:447-458`），本身不查 grant／lease，故必須由 execute 在 startup／task／effect phase 呼叫 `verify_grant`（`spec.md:98,359`）。 |
| E6 | 效果前 mission 邊界、effect attempt 身分 | `RoundGuard.effect_begin／effect_complete／effect_status`；`effects` 表 | `round_guard.py:147-156`：effects 欄位為 effect_id／mission_id／attempt_id／state／retry_count／evidence／reason／updated_at；`447-473`：`effect_begin` 驗 mission／activation，需非空 attempt_id | **缺欄位**：未在 effects 表綁 grant／lease／ticket／payload_digest／scope_digest／readback digest；v3 §6 的完整 EffectReceipt 為目標契約，不是現況全實作。 |
| E7 | 作用狀態：APPLIED 冪等，不得重送 | `RoundGuard.effect_begin／effect_complete`；APPLIED 重用 | `round_guard.py:462-463`：「if row['state'] == 'APPLIED'…reused True」；`487-488`：「effect complete…APPLIED reused」 | 現行冪等鍵是 effect_id＋attempt_id；尚缺 idempotency_key＋payload_digest 綁定，且未由 AES 強制同鍵異 payload 隔離（`round_guard.py:447-474` 無 payload 欄位）。 |
| E8 | UNKNOWN 先對帳，禁止自動重送 | `effect_unknown`；`effect_reconcile`；`UNKNOWN_BLOCKS_RECONCILE` | `round_guard.py:464-465`：「effect 為 UNKNOWN，先 reconcile 不得重送」；`494-522`：UNKNOWN 須非空 evidence，只允許 APPLIED／NOT_APPLIED reconcile | AES 已具狀態機；v3 仍須要求 readback 完整才可 APPLIED，目前 RoundGuard 的 reconcile 只寫入 evidence 字串，未驗 readback digest。 |
| E9 | NOT_APPLIED 一次有界 retry，之後耗盡 | `RoundGuard.effect_begin`；`retry_count` | `round_guard.py:468-473`：retry_count>=1 → `RETRY_EXHAUSTED`；否則 state 回 `IN_FLIGHT`、retry_count+1 | 已實作 once-only；但尚未強制同 payload／same idempotency key／new bounded grant，需 v3 schema 補強。 |
| E10 | 撤權、停止、釋放 lease／ticket | `stop`；`verify_accept(MISSION)` 原子撤銷 | `orchestrator.py:1321-1330`：STOPPED 時 grants REVOKED、leases RELEASED、tickets STOPPED；`1265-1282`：MISSION ACCEPTED 同時 revoke grants／release leases／revoke tickets | 對工程 mission 已具原子撤銷；未見 Runtime effect lease 域。 |
| E11 | Native 執行事件、raw／provenance 驗證、result 記錄 | `record_event`、`record_result`；`HostEventEnvelope`、`HostEventVerificationReceipt`、`AES_RESULT_RECEIPT` | `orchestrator.py:735-786`：raw parser 驗 kind／host_family／source_interface／event id／ticket／type／observed_at；`800-812`：evidence_class＋claim ceiling；`870-892`：result 需 active grant／lease | raw 若不在 trusted root 只可 `COOPERATIVE_OBSERVATION`；`host_authenticity_verified=false`。 |
| E12 | 結果冪等與同 ticket 異 result 衝突 | `record_result` | `orchestrator.py:855-869`：同 digest 重用（reused true）、不同 digest `RESULT_DIGEST_CONFLICT`；`870-892`：需 current active grant 才可 record | 此為 ticket 級結果冪等，不等於外部 service provider 對外部效果的 idempotency；外部效果仍需 provider idempotency。 |
| E13 | Merge／完成後的授權消費與釋放 | `merge`；DelegationReceipt | `orchestrator.py:993-1000`：ticket MERGED、grant CONSUMED、lease RELEASED；`spec.md:101`：DelegationReceipt 綁 child session／worktree／output | 工程 merge 邊界；不證明外部效果已完成。 |
| T1 | 獨立審查、非作者自審 | `stages_v1.issue_review_receipt`、`verify_review_receipt` | `stages_v1.py:76-77`：「reviewer_context_id == maker_context_id → REVIEW_SELF_REVIEW」；`170-171`：review receipt 亦拒同 context；`1015-1034`：AES acceptance 端再要求 maker 明確且不同 | 以 context ID 分離，未見密碼學 principal 簽章／COI registry；v3 若要正式 TQAEP 級簽章，需補 trust anchor。 |
| T2 | Reviewer fresh、唯讀、不得修補、不得寫 terminal | `authority` flags；`no_repair`、`no_terminal` | `stages_v1.py:97-108`：必須 fresh_context／read_only／no_repair／no_terminal；`172-178`：驗 authority 並拒 repaired／terminal_written；`spec.md:347`：RRR／ABAR／FSAR 分離且不得自補 | 程式以 receipt flag 與結構驗證；真正宿主行為隔離仍需 host attestation。 |
| T3 | RRR／ABAR／FSAR 分層，禁止冒用 profile | `stages_v1.PROFILES`、`stage_admission`、`verify_review_receipt` | `stages_v1.py:12-26,214-216`：RRR／ABAR／FSAR 分開；`157-159`：不得以其他 profile 冒充 expected；`v1_audit.py:937-938`：final gate 必 FSAR | 這正是 TQAEP 功能簇的工程化承接，但 staged receipt 本身不是產品 qualification。 |
| T4 | ABAR 12 軸、不得少軸 | `ABAR_AXES`；`issue_review_receipt`／verify | `stages_v1.py:13-26` 列 12 軸；`85-86`：ABAR 集合不等即 `ABAR_AXES_INCOMPLETE`；`179-182`：verify 再驗 | 軸集合完整不等於每軸質量已證；v3 仍要注意「結構 PASS ≠ 語義真值」。 |
| T5 | Reviewer receipt 綁 subject／plan／oracle／raw／revision，過期與 stale 拒 | `stages_v1.verify_review_receipt`；`persist_invalidation` | `stages_v1.py:160-169`：拒 stale、非 ACCEPT、digest 不符；`183-199`：expiry、raw digest；`233-259`：persist stale flag | 有 digest 與 stale 狀態；缺密碼學簽章／外部桃證。 |
| T6 | Oracle 完整、exact-set 不可空／重複／跳過 | `PA assure.readiness`、`run_exact_set`、`consume`；AES `verify_accept.exact_cases` | `assure.py:23-56`：bundle validate、oracle missing／incomplete、oracle 不可由 subject 寫入、runner 缺件；`59-140`：逐 case 一次、拒 duplicate／missing／Name collision；`171-240`：foreign generator／fail verdict 拒 | `consume` 有 skip／synthetic echo／expected tamper 拒（`assure.py:295-300`）；AES `verify_accept` 的 exact_cases 為非空唯一集合並與 required set 比對（`orchestrator.py:1072-1076,1140-1141`）。 |
| T7 | 測試 raw 與 receipt digest 重算 | `assure.run_exact_set` raw record＋sha；`consume` raw digest 重驗；AES acceptance raw hash | `assure.py:113-164`：每 case raw 檔、raw_sha256、receipt_digest；`315-349`：重讀 raw bytes、拒 RAW_MISMATCH／RAW_OBSERVED_MISMATCH／receipt tamper；`orchestrator.py:1085-1088`：acceptance test_raw_sha256 重驗 | 是 digest 封存，不是密碼學簽章；正式 issuer／signature 仍 OPEN。 |
| T8 | AcceptanceReceipt 完整欄位與 scope | `verify_accept`；`ACCEPTANCE_RECEIPT`；TASK／PHASE／MISSION | `orchestrator.py:1057-1084`：必填 mission／activation／plan／goal／subject／oracle／raw／review／maker／revision／exact_cases／scope／verdict／round；`1120-1141`：MISSION full_scope＋required cases 相等；`1147-1161`：current activation／plan／goal 綁定 | 這是舊 TQAEP「獨立驗收 receipt」功能主要承接點；但 `maker_context_id` 是 context 字串而非正式 principal。 |
| T9 | 唯一 terminal writer、原子關帳 | `orchestrator.verify_accept`；Mission ACCEPTED | `orchestrator.py:1265-1305`：MISSION ACCEPTED 原子 revoke／release／set state；`spec.md:353`：只有 `orchestrator.verify_accept(MISSION)` 可寫 Mission ACCEPTED；`MASTER-BLUEPRINT.md:90`：RoundGuard 不得成為第二 terminal | 已承接 TQAEP 的「非作者／唯一 terminal」功能核心；`final_gate` 仍只是工程 gate，不是正式 product release。 |
| T10 | 全部審計收據、負例、fresh FSAR 的 final gate | `v1_audit.final_gate`；`checker_negative_tests` | `v1_audit.py:895-924`：summary／所有 REQUIRED_AUDITS／checker negative 的 ok、binding、digest；`929-953`：review ACCEPT／non-same context／FSAR／digest 綁定／sealed verify；`956-967`：PASS 或 FAIL_CLOSED，claim TEST_ENV_ONLY | 這對應獨立驗收 gate；但 `final_gate` 回傳 `claim_ceiling=TEST_ENV_ONLY` 與 `host_authenticity_verified=false`，不得當產品正式 qualification。 |
| T11 | 安裝 readback、套件 LKG、rollback | `PA delivery_v1.install_plugin／verify_install／rollback_install` | `delivery_v1.py:118-208`：保留舊 installed 為 installed.lkg、readback 逐檔 sha+digest、install receipt；`211-257`：verify_install 再驗 receipt digest／全檔 sha／entrypoint version；`260-287`：rollback 還原 LKG、再 verify、寫 rollback receipt | **重要邊界**：這是局部 install LKG（套件目錄），不是 v2 §8 的 SUNF Runtime effect-ledger LKG；不保存 effect ledger，也無 restore drill 的 production 證據。 |
| T12 | 工程驗收後 token／lease 清理與釋放 | `verify_accept` 原子關帳；`stop`；`_reap_expired` | `orchestrator.py:1265-1288`；`1311-1333`；`329-364` | 舊 TQAEP 所指「交付後撤權」由 AES 控制面完成；產品域仍需顯式 scope_class 映射。 |

**矩陣判決**：

- **ECP 功能等價**：以 `AES orchestrator／RoundGuard` 提供控制、准入、lease、effect 狀態與記錄；`Native Host／Provider` 提供實際作用；整體覆蓋舊 ECP 的原意。單獨看 `round_guard` 不等於完整 Native PEP，且目前 ledger schema 仍缺 v2 §6 的 readback 欄位。
- **TQAEP 功能等價**：以 `AES RRR／ABAR／FSAR＋verify_accept＋final_gate` 與 `PA assure exact-set／consume` 提供獨立審查、證據、驗收；`PA delivery_v1` 提供局部 install readback／LKG rollback。故不應再另建第二個 `ONE TQAEP` 權威／DB／簽發器。

---

## 5. 與 v2 藍圖的衝突清單（v3 必須修補）

| ID | v2 位置與原文主張 | 衝突／問題 | v3 修補建議 |
|---|---|---|---|
| C1 | `v2:20,24,27`：AES 是唯一工程控制面；另列 `ONE ECP／Native PEP`、`ONE TQAEP` 為責任角色與 §7 獨立契約 | 把已由 AES 功能承接的 ECP／TQAEP 再立為獨立角色，形成第二作用／驗收權威 | §0／§4／§7 改為「同一個 AES 控制權威下的兩個功能視圖＋legacy alias」；移除獨立 actor 列。 |
| C2 | `v2:148-150`：Runtime 飛輪 `ONE ECP/Native PEP → TQAEP`；「AES 驗收不能替代 TQAEP」 | 功能上 AES `verify_accept`／FSAR／PA assure 已承接 TQAEP 的控制與保證；再稱不能替代會造成雙重驗收 | 改寫為「AES Engineering Acceptance 不替代 Owner 最終 release；產品域 acceptance 是 AES Assurance 的 `domain=runtime` 實例，非第二 TQAEP」。 |
| C3 | `v2:206`：AES「不核發 Runtime permit／lease，不取代產品 TQAEP」 | 與「AES 已包含／升級／取代 ECP 全部功能」直接衝突 | 改為單一 AES 控制面可核發不同 `scope_class` 的授權；`ENGINEERING_BUILD` grant 仍不得推導 `RUNTIME_EFFECT` grant，但由同一 AES 權威分域核發並記錄。 |
| C4 | `v2:214-215`：ONE ECP／Native PEP 是「正式作用准入與實際作用邊界執法者」；ONE TQAEP 是「域內獨立驗收法位」 | 若再加 AES，即有兩套作用准入與兩套驗收法位 | 降級為 `LEGACY_ALIAS(ECP) = AES Execution Admission Gate + Native Host Boundary`；`LEGACY_ALIAS(TQAEP) = AES Independent Assurance Gate`；alias 不持有授權、不收據、不寫 state。 |
| C5 | `v2:220-227`：嚴格雙域，AES Grant 不能推導 Runtime lease；ONE ECP 決定作用 | 屬安全邊界應保留，但「雙域」被寫成「雙控制權威」；會導致重複狀態機 | 保留「不得跨 scope 推導」；把權威模型改成 **單一 AES 控制權威、兩個 scope class**（`ENGINEERING_BUILD`／`RUNTIME_EFFECT`），兩者分帳、分 grant、分 TTL，但同一 SQLite 控制帳與主寫入者。 |
| C6 | `v2:242`：下位 Profile 不得建立「第二 ECP」 | 這句話預設 ECP 是仍需被保護的唯一法位，與 AES 已涵蓋衝突 | 改為「不得建立第二 AES 控制權威、第二 effect ledger、第二 acceptance writer；不得新增獨立 ECP／TQAEP 服務或 DB」。 |
| C7 | `v2:297-298`：PA/FDE → SUNF 由 `ONE ECP／Native PEP` 決定作用；SUNF → AES receipt 不得回寫 grant | 交接終點仍指向舊權威；SUNF receipt 被寫成 AI 域外回流 | 改為 `AES Execution Admission Gate` 受理；SUNF Runtime 的 EffectReceipt 經 AES ingest 為 `EffectAttempt` 證據，不可回寫已 accepted 的歷史，只能形成新 revision／reconcile。 |
| C8 | `v2:331-344`：七項硬性作用准入列在 `ONE ECP／Native PEP` 下；`GrantValid` 指 SUNF Runtime lease，不是 AES grant | 等於要求保留第二 lease 系統；與 AES 功能承接重複 | 七項 AND 保留，但改命名為 `AES_EAG_ADMISSION`（AES Execution Admission Gate）；`GrantValid` 指 AES 同 authority 下 `scope_class=RUNTIME_EFFECT` 的有效 grant／lease；`LocalAdmission`／`ResourceAvailable`／`InvariantValid` 可由 Native Host 提供 raw/readback 後由 AES receipt 保存。 |
| C9 | `v2:380-396`：ONE ECP 是唯一正式作用法位；ONE TQAEP 是唯一獨立驗收法位；要求 `signature_ref`、issuer authority、COI 排除 | 功能重複＋把尚未實作的密碼學簽章寫成獨立權威必要條件，與 AES digest-based receipt 現況不一致 | 改為 AES-EAG／AES-IAG；保留非自簽、exact-set、有效期、scope/digest 綁定；把 `signature_ref`／principal registry／COI 列為 **additive CR**，現行 digest-sealed receipt 只能宣稱 local structural，不宣稱正式簽章。 |
| C10 | `v2:421-436`：Release 公式有 `IndependentAcceptance`、`G_AES`、`TQAEP-INDEPENDENT`；AES acceptance 不能替代 TQAEP | 把同一驗收功能拆成 G_AES 與 TQAEP 兩個必要 gate，形成重複 gate 與矛盾 | Release 公式保留 Owner ACK 與產品必要 gate，但把 `TQAEP-INDEPENDENT` 改為 `AES-IAG-PRODUCT-ASSURANCE`（由 AES assurance 提供，domain scope 綁定）；`G_AES` 是工程交付 gate，兩者同屬 AES 控制面、不同 scope_class。 |
| C11 | `v2:455-489`：LKG 是不可變 accepted baseline、須 `effect_ledger_ref`／`restore_tested`／獨立 review；本輪尚無 LKG | 方向正確，但未承認 PA `delivery_v1` 已有局部 install LKG 實作，容易把「安裝備份」誤當 Runtime LKG 或完全忽略既有能力 | 分兩型：`InstallLKG`（PA delivery_v1，已有 readback、逐檔 sha、install receipt、rollback receipt，限套件目錄）；`RuntimeLKG`（SUNF 目標，尚無實作，`restore_tested=false`）。不得以 InstallLKG 冒充 Runtime LKG。 |
| C12 | `v2:571-575`：`LeaseGranted` 權威為 Owner／ONE ECP；`TaskAccepted` 權威為 ONE TQAEP | event 權威仍指向舊法位，造成第二寫入者 | §9.3 event 權威改為 AES-EAG（授權／lease／effect）與 AES-IAG（acceptance）；Native Host 只發 raw 作用事件（如 Provider readback），經 AES ingest。 |
| C13 | `v2:594`：四本帳分離，Runtime 作用／效果帳另立 | 資料域分離合理，但若另立「Runtime 作用／效果帳」會變第二 admission ledger | 保留四域資料分離；明確三個 canonical state 中只有 AES 控制／effect ledger 對 admission 唯一權威；Runtime effect ledger 可為 AES ledger 的 domain-partition projection 或只讀鏡像，不可獨立發 grant／accept。 |
| C14 | `v2:707`：WP12（ECP／TQAEP 契約）與 WP14（EDD／CTFE／AES）須早期共同設計 | 把舊 ECP/TQAEP 當新契約工作包建置，會重複施工 | WP12 改名為「Legacy alias mapping／AES effect-readback schema extension／AES assurance adapter」；不再建第二 ECP/TQAEP service。 |
| C15 | `v2:777`：CR-BP-03 寫「SUNF Runtime 實作、ONE ECP／Native PEP、ONE TQAEP 真實簽章、actual readback 與 effect ledger 未建」 | 把已存在的 AES 控制／驗收功能與真正未建的 Runtime effect 域混在一起；會誤導施工新增第二套 | 拆為：`CR-BP-03a` AES 既有 grant／lease／effect guard 已存在；`CR-BP-03b` RUNTIME_EFFECT scope_class、readback schema、Native Host enforcement 與密碼學簽章未建；`CR-BP-03c` SUNF Runtime 本體未建。 |
| C16 | `v2:795`：下一步「真作用另開授權…實際 ONE ECP／Native PEP、TQAEP 簽章」 | 會讓後續 AI 從第一步就按「重建第二 ECP／TQAEP」開工 | 改為「在 AES 控制面新增 `RUNTIME_EFFECT` scope_class；以 AES-EAG 產出 grant／lease；Native Host 提供 enforcement raw；以 AES-IAG 產出 acceptance；無新 ECP/TQAEP 服務」。 |
| C17 | `v2:836`：結論仍列「ONE ECP／Native PEP、ONE TQAEP」為尚未成立 | 用詞會讓讀者以為必須等待第二套權威建立 | 結論改為「AES 控制／保證功能已承接；尚未成立的是 SUNF Runtime 本體、RUNTIME_EFFECT scope、actual readback 對接、密碼學簽章與 production LKG」。 |

---

## 6. v3 五個上位契約的責任、欄位與 stage 命名建議

### 6.1 §4 責任邊界與權威矩陣

建議核心句：

> **Owner 是最終升格權；AES 1.0.0／r14 是唯一工程與 effect 控制權威。AES 控制權威下分兩個不可互推的 scope class：`ENGINEERING_BUILD`（FDE 施工、write scope、工程交付）與 `RUNTIME_EFFECT`（SUNF Runtime 正式作用、provider readback、產品效果）。`ONE ECP／Native PEP` 與 `ONE TQAEP` 僅為 legacy function alias，不是獨立控制面、Registry、簽發者或第二 terminal writer。**

- `AES Execution Admission Gate（AES-EAG，舊 ONE ECP／Native PEP）`
  - 責任：activation、DispatchTicket、ExecutionGrant／LaneLease、fresh `verify_grant`、effect state guard、HostEvent／HostResult ingest、reconcile、stop／revoke。
  - 實際作用邊界：Native Host／Provider 必須執行 `EffectIntent` 並回傳 provider raw；AES 不自己執行外部 effect。
- `AES Independent Assurance Gate（AES-IAG，舊 ONE TQAEP）`
  - 責任：RRR／ABAR／FSAR、非自審、exact-set／Oracle、raw digest、`verify_accept`、`final_gate`、PA `assure` consume、install readback／rollback evidence。
  - `final_gate`、`acceptance` 與 Owner release 分層：AES-IAG 只出可在 scope 內宣稱的 acceptance／gate receipt；Owner final release 不可代理。
- `SUNF-VNMCE V2.0-HMGF`：唯一 Runtime／產品狀態與外部作用域；其 effect 必須取得 AES 的 `RUNTIME_EFFECT` grant，且 executor 提供 readback，不得自行簽 acceptance。
- `LKG` 不是行為者：分 `InstallLKG` 與 `RuntimeLKG`；只有 Owner／升格權威可切換 active pointer。

### 6.2 §5 Handoff

- 保持 `HandoffEnvelope` 是 typed request，`authority_granted=false`。
- `mapped_types` 的 canonical 名建議以 AES 物件為主：
  - `AESExecutionGrant`、`AESLaneLease`、`AESDispatchTicket`、`AESEffectIntent`、`AESEffectReceipt`、`AESReviewerReceipt`、`AESAcceptanceReceipt`、`AESInstallLKGReceipt`、`AESRuntimeLKGManifestCandidate`。
- `ONE_ECP_NATIVE_PEP`／`ONE_TQAEP` 只可出現在 legacy mapper registry，且 mapper 必須輸出上面 canonical type；不可成為獨立 `to_domain` 或 authority。
- `requested_authority ∈ {NONE, READ_ONLY, ENGINEERING_BUILD, RUNTIME_EFFECT}` 只是申請；接收端必須另取 AES grant 或獨立 Owner 授權；`HandoffEnvelope` 不帶 `grant_ref`／`lease_ref`／`delegated_permissions`。

### 6.3 §6 Effect／Readback／Reconcile

建議把「現況」與「目標」分兩欄：

- **現況（AES `round_guard.effects`）**：`effect_id, mission_id, attempt_id, state, retry_count, evidence, reason, updated_at`（`round_guard.py:147-156`）。
- **v3 canonical EffectReceipt（目標，additive schema）**：
  - 身分／冪等：`effect_id`、`idempotency_key`、`attempt_id`、`attempt`、`payload_digest`、`scope_digest`；
  - 控制綁定：`mission_id`、`grant_id`、`lease_id`、`ticket_id`、`scope_class`、`receiver_id`；
  - 作用結果：`observed_outcome ∈ {APPLIED, NOT_APPLIED, UNKNOWN}`、`provider_receipt_ref`、`observed_digest`；
  - readback：`readback_ref`、`readback_digest`、`readback_observed_at`；
  - 對帳：`reconcile_evidence`、`reconciled_at`；
  - 封存：`receipt_digest`、`claim_ceiling`。
- **狀態機**：`IN_FLIGHT → APPLIED｜NOT_APPLIED｜UNKNOWN`；`APPLIED` 必帶完整 readback 才可轉 `APPLIED_VERIFIED`；`UNKNOWN` 只能 reconcile，不得重送；`NOT_APPLIED` 只可同一 `effect_id／idempotency_key／payload_digest` 重試一次；同鍵異 payload／scope → `QUARANTINE`。
- **實作建議**：以 additive migration 擴充 `effects` 表／receipt schema；`round_guard.effect_begin` 增驗 active `RUNTIME_EFFECT` grant／lease 與 payload digest（或由 execute 傳入已驗證 lease 並寫入 attempt）；不得用新 effect_id 或新 idempotency key 繞過重試上限。

### 6.4 §7 Assurance／Acceptance（AES-IAG）

- 以既有 `stages_v1.py`、`orchestrator.verify_accept`、`v1_audit.final_gate`、`pa_ases.assure` 為 canonical 流程：
  `RRR → ABAR → FSAR → PA assurance exact-set → orchestrator.verify_accept → Owner / release decision`。
- `AcceptanceReceipt` 欄位維持現有綁定，另新增 `scope_class`／`acceptance_domain`（例如 `ENGINEERING_BUILD`／`RUNTIME_EFFECT`），但不可另建 `TQAEP` 第二 acceptance 表。
- 保留非自簽、exact-set 不可空／重複、oracle 完整、subject／plan／oracle／raw／reviewer digest 綁定、stale 失效、唯一 `verify_accept` terminal writer。
- **簽章缺口**：AES `ReviewerReceipt`／`AcceptanceReceipt` 現為 canonical digest 封存（`stages_v1.py:135`；`orchestrator.py:1059-1061`），不是密碼學簽章。v3 若要對接產品 TQAEP 級「簽章收據」，必須列 `signature_ref`、trust anchor、principal registry、issuer authority、COI 排除為 additive CR；未完成前只能宣稱 `TEST_ENV_ONLY`／digest-sealed local structural。

### 6.5 §8 LKG、Revoke、STALE 與 Rollback

- **InstallLKG（已有）**：PA `delivery_v1.install_plugin` 保留 `installed.lkg`，產生 install receipt／readback digest／file list；`verify_install` 重驗所有檔案 sha 與 entrypoint version；`rollback_install` 還原 LKG、再 verify、寫 rollback receipt（`delivery_v1.py:118-287`）。這是套件安裝／工程交付域。
- **RuntimeLKG（尚無）**：v2 §8 的 `LKGManifest`（`effect_ledger_ref`、`restore_tested`、`restore_readback_ref/digest`、`preserved_history_ref`、獨立 review）保留為候選目標，但目前沒有 SUNF Runtime snapshot／effect-ledger checkpoint／實機 restore drill。`restore_tested` 一律 false，直到有真實 readback＋獨立核驗。
- v3 禁止把 `installed.lkg` 稱為 RuntimeLKG；若 `RollbackAvailable` 指 Runtime 域，必須是 false/HOLD。install rollback 成功不能證明外部 effect 已回滾。

---

## 7. 如何避免常見失效模式

| 風險 | 現行正確控制 | v3 必須補／不可放鬆 |
|---|---|---|
| 第二 authority／第二控制面 | `orchestrator.py:3-6` 唯一 writer；`AGENTS.md:21` 只有 `verify_accept` 可寫 Mission ACCEPTED；`MASTER-BLUEPRINT.md:64` 唯一權威關係 | v3 把 ECP／TQAEP 改成 alias，禁止新增第二 ECP/TQAEP DB／service／register；`scope_class` 不同仍共用同一 AES 控制權威。 |
| 自簽／自審 | `stages_v1.py:76-77` 同 context 拒；`1015-1034` verify acceptance 再拒；`v1_audit.py:934-936` final gate 拒同 context | 保留 maker／reviewer context 分離；正式 product 需補 principal registry／簽章／COI。 |
| skip／exact-set 缺件 | `assure.py:64-79` 拒空／重複／缺 runner／缺 oracle；`295-300` 拒 skip／expected echo；`gate_run:365-385` skip／cancel／missing 全阻塞 | v3 acceptance 必綁 exact required set；`skipped_cases` 必為空；無 final full-scope 不得寫 ACCEPTED。 |
| UNKNOWN 重送 | `round_guard.py:464-465` `UNKNOWN_BLOCKS_RECONCILE`；`494-522` 只可 reconcile | v3 EffectReceipt 必須有 readback 欄位；reconcile 只可設定 APPLIED／NOT_APPLIED 並留 evidence；外部 effect 不得因 timeout 誤判 NOT_APPLIED。 |
| 同鍵異 payload／第二次 retry | `round_guard.py:468-473` retry_count 上限 1；`orchestrator.py:855-869` result digest conflict | v3 增加 idempotency_key＋payload_digest＋scope_digest；同鍵異 payload → QUARANTINE；不得用新 id／新 key 繞過；retry 必須同 mission／scope／payload 且 bounded grant 有效。 |
| 假備份 LKG | `delivery_v1.py:211-257` verify_install 重驗檔案 sha＋entrypoint；`260-287` rollback 後再 verify | 區分 InstallLKG 與 RuntimeLKG；RuntimeLKG 無 effect-ledger、restore readback、獨立核驗不得標 `restore_tested=true`。 |
| local PASS 誇稱 | `MASTER-BLUEPRINT.md:90`／`v1_audit.py:956-967` claim TEST_ENV_ONLY；`assure.py` local exact-set | 本報告亦僅來源比對；production qualification／Owner ACK／J5 全部不可由此推論。 |

---

## 8. 不可誇稱事項

1. **AES 不直接執行外部業務作用**：`orchestrator.py:3-6` 明言 never executes business effect；功能等價需把 Native Host／Provider 執行邊界計入。
2. **AES fullstack 不等於 SUNF Runtime 本體**：SUNF Runtime 仍未實作；本報告只比較控制／保證功能。
3. **`RoundGuard` 目前不是完整 v2 §6 EffectReceipt 實作**：缺 `grant_id`、`lease_id`、`ticket_id`、`idempotency_key`、`payload_digest`、`scope_digest`、`receiver_id`、`provider_receipt_ref`、`readback_ref`、`readback_digest`、`readback_observed_at`、`reconciled_at` 等欄位。
4. **digest≠密碼學簽章**：AES reviewer／acceptance receipt 是 canonical digest 封存；未見獨立 PKI／簽章／issuer trust anchor 的實作。不得把 `one TQAEP 簽章` 說成已經完成。
5. **LKG 只有局部 install 版本**：`delivery_v1.py` 的 `installed.lkg` 是套件目錄回滾，未含 effect ledger checkpoint、Runtime restore drill 或獨立驗核。
6. **本 lane 未執行任何來源程式或測試**：所有結論來自唯讀原始碼／文件定位與功能比對；`v2` 的 60 tests 也未由本 lane 重跑。

---

## 9. 精確證據定位帳本（30 條）

| # | Locator | 短引文／事實 |
|---|---|---|
| 1 | `AES/README.md:11` | 「AES 是唯一 Native Codex 引擎下的 thin control plane…mission／activation／grant／lease／effect／terminal」 |
| 2 | `AES/AGENTS.md:19` | 「AES 是薄控制面：OIRP/compiler/SBB/knowledge/FDE/delivery 的 canonical 實作在 PA-ASES／CKRS」 |
| 3 | `AES/AGENTS.md:21` | 「只有 orchestrator.verify_accept(MISSION) 可寫 Mission ACCEPTED」 |
| 4 | `AES/AGENTS.md:22` | 「Plan revision 必須 CAS；撤銷 tickets/grants/leases…UNKNOWN 先 reconcile」 |
| 5 | `AES/AMBP/MASTER-BLUEPRINT.md:57` | 「AES 1.0 thin control plane（唯一 mission/activation/grant/lease/effect/acceptance）」 |
| 6 | `AES/AMBP/MASTER-BLUEPRINT.md:64` | 「Main 是唯一 canonical writer 與 effect 授權決策者」 |
| 7 | `AES/AMBP/MASTER-BLUEPRINT.md:90` | 「只有 orchestrator.verify_accept(MISSION) 可寫 Mission ACCEPTED…RoundGuard…不得成為第二條」 |
| 8 | `AES/AMBP/openspec/changes/build-aes/specs/aes/spec.md:89` | 「AES RoundGuard/SQLite 為 mission/activation/grant/lease/effect/acceptance 唯一 mutable owner」 |
| 9 | `spec.md:98` | REQ-AES-030：「AES 是 activation/grant/lease/effect/acceptance 唯一權威…verify-grant 每 phase…UNKNOWN 先 reconcile」 |
| 10 | `spec.md:101` | REQ-AES-031：「DispatchTicket 單次使用且本身不授權效果…native task 必須走 grant/lease grant」 |
| 11 | `spec.md:104` | REQ-AES-032：「ACCEPTED 必須綁完整 AcceptanceReceipt…effect_id 穩定…UNKNOWN 封鎖…NOT_APPLIED 至多一次 retry」 |
| 12 | `spec.md:110` | REQ-AES-034：「PA assure/deliver/doctor 消費 AES…ReviewerReceipt 必須 fresh context、唯讀、未修補」 |
| 13 | `spec.md:230` | REQ-AES-074：「AES_ORACLE_LOCK bound scope_digest…case exact-set」 |
| 14 | `spec.md:233` | REQ-AES-075：「verify_accept 支援 TASK/PHASE/MISSION…MISSION 必須 full_scope_ref、exact required cases…全量失敗不得寫 ACCEPTED」 |
| 15 | `spec.md:236` | REQ-AES-076：「FSAR 必須 distinct context…scope/candidate/build/oracle/plan binding」 |
| 16 | `spec.md:347` | REQ-AES-113：「RRR／ABAR／FSAR 必須獨立角色、獨立收據、獨立 gate…不得自補…不得持有終態權」 |
| 17 | `spec.md:353` | REQ-AES-115：「Mission 終態唯一…RoundGuard.finish(ACCEPTED) 不得成為第二條」 |
| 18 | `spec.md:359` | REQ-AES-117：「所有 effect 前必須檢查 current plan revision、current subject/tree、task scope、lane lease、fence/expiry、grant allow」 |
| 19 | `AES/src/aes/orchestrator.py:3-6` | 「only writer for activation/grant/lease/ticket/event/delegation/acceptance…never executes the user's business effect itself」 |
| 20 | `orchestrator.py:316-325` | 「需要有效未過期 execution grant 與 active lane lease」 |
| 21 | `orchestrator.py:526-555` | ExecutionGrant 欄位清單（activation／mission／goal／plan／task／lane／role／scope／profile／mode／ticket／attempt／issuer／lease／fencing／expiry／state／digest） |
| 22 | `orchestrator.py:635-668` | `verify_grant` 逐項檢查 activation／plan revision／lease expiry／fencing／task／lane／grant／scope，不符即加入 reasons |
| 23 | `orchestrator.py:1048-1076` | `verify_accept` 驗 ACCEPTANCE_RECEIPT digest、身分欄位、exact_cases 非空唯一、scope 限 TASK/PHASE/MISSION |
| 24 | `orchestrator.py:1265-1288` | MISSION ACCEPTED 原子撤銷 grants、release leases、revoke tickets |
| 25 | `AES/src/aes/round_guard.py:1-11` | 「Single-authority SQLite…production still needs trusted receiver, fencing and trusted monotonic clock」 |
| 26 | `round_guard.py:147-156` | `effects` 表欄位：effect_id／mission_id／attempt_id／state／retry_count／evidence／reason／updated_at |
| 27 | `round_guard.py:447-474` | effect begin：需 activation；APPLIED 重用；UNKNOWN→`UNKNOWN_BLOCKS_RECONCILE`；NOT_APPLIED 僅一次 retry |
| 28 | `round_guard.py:494-522` | `effect_unknown`、`effect_reconcile`：UNKNOWN 需非空 evidence，只可 reconcile 成 APPLIED／NOT_APPLIED |
| 29 | `AES/src/aes/stages_v1.py:76-77` | 「reviewer_context_id == maker_context_id → REVIEW_SELF_REVIEW」 |
| 30 | `stages_v1.py:97-108` | reviewer 必須 fresh_context／read_only／no_repair／no_terminal，否則 `REVIEW_AUTHORITY_VIOLATION` |
| 31 | `stages_v1.py:139-199` | verify review receipt：profile、ACCEPT、stale、subject/plan/oracle digest、非自審、authority、raw digest |
| 32 | `stages_v1.py:214-216` | RRR→`RRR_ADMITTED`、ABAR→`ABAR_ADMITTED`、FSAR→`FSAR_ACCEPTED` |
| 33 | `AES/src/aes/v1_audit.py:929-967` | final_gate：FSAR ACCEPT、非同一 context、subject/plan/oracle 綁定、verify receipt；失敗 `FAIL_CLOSED`，claim `TEST_ENV_ONLY` |
| 34 | `PA/README.md:35-37` | 「fde-execute…DAG/checkpoint 接縫」「fde-assure…exact-set」「fde-deliver…LKG／rollback」 |
| 35 | `PA/README.md:39-45` | 「v1.0.0 起 canonical 能力由 PA-ASES runtime 擁有，AES 只留薄介面…assure_v1／delivery_v1」 |
| 36 | `PA/src/pa_ases/assure.py:23-56` | readiness：bundle validate、oracle missing/incomplete、oracle 不可由 subject 寫入、runner missing |
| 37 | `assure.py:59-140` | run_exact_set：「Execute every required case once; refuse missing, duplicate or foreign IDs」；每 case raw 與 receipt digest |
| 38 | `assure.py:171-240` | consume：foreign generator、verdict PASS、exact_set 相等、subject digest、scope、grant/lease/attempt binding |
| 39 | `assure.py:295-300` | skip／synthetic echo／expected tamper 皆列 problems |
| 40 | `assure.py:315-349` | raw bytes sha 重驗；raw observed／expected／subject／scope／exit 不一致與 receipt tamper 皆拒 |
| 41 | `PA/src/pa_ases/delivery_v1.py:118-208` | install_plugin：保留 `installed.lkg`、逐檔 readback sha、`readback_digest`、install receipt |
| 42 | `delivery_v1.py:211-257` | verify_install：驗 install receipt digest、全部 readback 檔 sha、entrypoint version |
| 43 | `delivery_v1.py:260-287` | rollback_install：還原 `installed.lkg`、再 `verify_install`、寫 rollback receipt |
| 44 | `E10...:3971-3977` | 「ONE ECP：Harness ＋ Loop；授權、資源、實際執行及效果記錄」「SWNDF／TQAEP；可信證據、獨立回讀、正式驗收及交付」 |
| 45 | `E10...:2420-2424` | 「ONE ECP / Native PEP」「ONE TQAEP」「Actual Effect / Independent Readback / Accepted Delivery」 |
| 46 | `E10...:4819-4825` | 「L5｜ONE ECP；授權生效・實際作用・Harness／Loop 責任」「L6｜SWNDF／TQAEP；效果與歷史・可信證據・獨立驗收・交付」 |
| 47 | `E10...:1603-1643` | 准入九條件 AND；「不是對 Native PEP 實際是否完整攔截所有作用的證明」 |
| 48 | `CANONICAL:22-23` | 「SUNF-VNMCE、ONE ECP／Native PEP、TQAEP 是唯一 Runtime…」；「AES 工程授權推導不出 SUNF 租約」 |
| 49 | `CANONICAL:246-252` | 權威矩陣把工程／Runtime／作用／驗收分列 AES 與 SUNF／ECP／TQAEP |
| 50 | `CANONICAL:297-300` | Handoff `requested_authority` 只是申請；GateReceipt／EffectReceipt 各自要求 |
| 51 | `v2:20,24,27` | v2 將 ECP／TQAEP 另列責任角色與 §7 獨立契約 |
| 52 | `v2:206,214-215,220-227` | AES 不核發 Runtime permit／lease／不取代 TQAEP；ECP／TQAEP 列獨立權威；嚴格雙域 |
| 53 | `v2:331-344` | 七項硬性作用准入列於 ONE ECP／Native PEP；GrantValid 指 SUNF Runtime lease |
| 54 | `v2:380-396` | ONE ECP／Native PEP 是唯一正式作用法位；ONE TQAEP 是唯一獨立驗收法位；要求 signature／issuer／COI |
| 55 | `v2:431-436` | release gate 有 `TQAEP-INDEPENDENT` 與 `G_AES`；AES acceptance 不能代替 TQAEP |
| 56 | `v2:455-489` | LKG 為不可變 accepted baseline、`effect_ledger_ref`、`restore_tested`、獨立 review；本輪尚無 Runtime LKG |
| 57 | `v2:571-575` | `LeaseGranted` 權威列 Owner／ONE ECP；`TaskAccepted` 權威列 ONE TQAEP |
| 58 | `v2:594` | 四本帳分離，Runtime effect ledger 另列 |
| 59 | `v2:707,777,795,836` | WP12（ECP／TQAEP）與 WP14（EDD／CTFE／AES）共同設計；CR-BP-03 與結論仍把 ECP／TQAEP 當未建獨立權威 |

---

## 10. 對 Main 的交付建議（不修改主藍圖）

1. 在 v3 §4／§7 建立 **單一 AES 控制權威＋兩個 scope_class** 的權威矩陣；將 `ONE ECP／Native PEP`、`ONE TQAEP` 固定標為 `LEGACY_ALIAS_ONLY`，不列入獨立 actor／owner 表。
2. 在 §6 將 `RoundGuard.effects` 現況表與 v3 目標 `EffectReceipt` 分開；新增 additive schema 欄位及 negative cases（同鍵異 payload、UNKNOWN 重送、readback 缺失、grant 過期）。
3. 在 §7 將 TQAEP 的簽章級要求降為 properly scoped CR：保留非自審／exact-set／digest／stale 的既有承接；`signature_ref`、principal registry、COI 明列未完成，不得說已具密碼學簽章。
4. 在 §8 分離 `InstallLKG`（PA delivery_v1 已有）與 `RuntimeLKG`（尚無）；禁止 install rollback 冒充 runtime effect rollback。
5. 更新 §9.3 event 權威、§9.5 帳本分離、§12.5 WP12、§14.2 CR-BP-03、§14.3 下一步與 §15 結論之舊 ECP/TQAEP 用語。

**最終 lane 結論**：AES fullstack／AMBP 的功能矩陣已覆蓋舊 ECP／TQAEP 的控制與保證原意；v2 藍圖若繼續把它們寫成獨立作用／驗收權威，才會製造真正的重複權威衝突。v3 應把舊名降為 alias，把真正缺口收斂為 `RUNTIME_EFFECT` scope、readback-bound EffectReceipt、密碼學簽章與 RuntimeLKG 演練，而不是重造第二個 ECP／TQAEP。
