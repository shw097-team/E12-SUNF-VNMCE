# SUNF-VNMCE V2.0-HMGF AMBP v1.0

**AMBP 版本**：`2026.12.26-ambp-v1.0-full-scope`  
**資產域**：`SUNF-VNMCE_V2.0-HMGF`  
**授權狀態**：`MAIN_EXECUTABLE_CONSTRUCTION_BASELINE`（主用 + 可執行施工，Owner 直接指示；非密碼學簽章）  
**本地收據 claim ceiling**：`TEST_ENV_ONLY`；`formal_qualification=false`；`production_release=false`；`host_authenticity_verified=false`；`owner_ack_for_product_release=MISSING`。  
**上位法位**：SUNF-VNMCE V2.0-HMGF ＞ E12-CRE V2.0／E12-KAF ＞ 12-EDD×HY-LTK×SUNF ＞ 12-EDD 字典 ＞ 道德經本體論 ＞ HQMCF-QFC V7.0-MCF；排序只解文件法位，不混同 Owner、AES、產品 Runtime 與資料權利。  
**編譯工具鏈**：AES 1.1.0／AMBP r18、AES-CKRS 0.8.0、PA-ASES Blueprint Compiler 0.6.0、PA-ASES FDE Stack 0.5.0。  
**主要施工角色**：Owner、AES 1.1.0 control/assurance、AES-CKRS 0.8.0 research、Blueprint Compiler 0.6.0、FDE Stack 0.5.0、SUNF product Runtime（目前 HOLD）、E12-KAF Registry。  

## 0. 文件地位、全量範圍與不可降級條款

1. 本 AMBP 是既有已准入上位藍圖與 `CANONICAL PLAN v2.0-upgraded` 00–05 的全量編譯施工基線；**直接作為「主用 + 可執行施工」**，但不改寫上位已受審 bytes。
2. **不縮小施工範圍、不做範圍切片**：所有 requirements（本域 62 條）、work packages、反例、工具覆蓋、OPEN_HOLD 與 source reverse mapping 均在最終閉環內。施工分為 `P0–P7` 八個 LOOP 階段，每階段是同一全量 DAG 的 gate；M3 垂直切片只是早期可驗證增量，不是最終交付分母。
3. 任一 `OPEN_HOLD`、未完成證據、未授權核心或未實作 runtime 不會從 DAG 刪除；它只讓對應 exit gate 保持 `HOLD/FAIL-CLOSED`，後續階段持續保留在 plan 與 CR register 中。
4. 所有 acceptance case 在本 AMBP 編譯時點為 `NOT_RUN`；本文件自身的結構/雜湊/覆蓋檢查由 session harness 執行，僅可標 `TEST_ENV_ONLY / STRUCTURAL_PASS_ONLY`。
5. 只有 Owner 可變更 scope、K0、Frozen Oracle、rights、版本與 release 狀態；Main 是唯一 canonical writer；子代理/研究 lane 為唯讀或授權 disjoint write。
6. **唯一權威**：不得建立第二 Runtime、第二 Registry、第二 grant/lease/ledger/terminal writer/issuer。AES 不取代產品 Runtime；E12-KAF 不取代 SUNF canonical state；CKRS 不授予 execution authority。
7. **Anti-downgrade**：對來源的本意、法位、契約、工具名稱、反例、未跑狀態、OPEN_HOLD 與 claim ceiling 不得刪除、改名降格、平均抵銷或靜默升格。新變更只能以新的 revision／PlanRevision、RCA、回歸與 fresh-context review 進行。
8. **停止條件**：授權/scope/expiry 不足、`UNKNOWN` effect 未對帳、digest/manifest 不一致、secret scan > 0、缺來源/權利、必要 gate=false、未獨立審查或任何 blocking finding → `HOLD/FAIL_CLOSED`，保留 raw 並禁止 effect。

---

## 1. 用戶現況、原始意圖、設計原意、需求與目標

### 1.1 用戶現況（facts）

- 兩個已准入 primary blueprints 已存在且 hash 固定：SUNF v4（175,833 bytes，SHA-256 `34cfc046…8bffb`）與 E12 v2（133,899 bytes，SHA-256 `2041061e…f14f7e`）。
- `SUNF-VNMCE V2.0-HMGF_Workspace` 目前沒有產品實作、Runtime、provider effect/readback 或 production RuntimeLKG；正式產品 qualification/ release 仍 `HOLD/FAIL-CLOSED`。
- 12 類 `OPEN_HOLD` 與 98 raw gaps 仍存在；其中 30 個是 partial gap residual hold。
- 上一輪僅授權將 v4/v2 作為 AMBP 編製 primary inputs；本次 Owner 直接授權把經檢測、修補的新 AMBP 升格為「主用 + 可執行施工」。

### 1.2 原始意圖

把 SUNF-VNMCE 的責任、領域語義、契約、作用、讀回、獨立保證、LKG、Profile 邊界與研究資料，整理成可累積、可重算、可獨立驗收、可受控施工的工程系統；不是再開第二 Agent OS、Runtime、Registry 或排程器。

### 1.3 設計／升級原意

保留「一體兩域、分層編譯、證據交接、單一 Writer、單一 Runtime」：AES 是唯一工程控制/保證核心、CKRS 是研究證據服務、E12-KAF 是單一 Registry、SUNF Runtime 是唯一產品 Runtime，所有權威域分離；未知與未證一律保留 HOLD。

### 1.4 需求與痛點

- 權威混淆（ECP/TQAEP/AES）與第二 Runtime 風險。
- Handoff 缺少 digest/scope/TTL/version 或夾帶 grant、Effect UNKNOWN 誤重送、APPLIED 無 readback。
- self-review、平均分抵銷、local PASS 冒充 qualification、InstallLKG 冒充 RuntimeLKG。
- 16/24/12 只列名、工具矩陣降級、來源無權利、資料礦/程式被執行、未跑評測被外推。
- 範圍被切片縮小成單一 M3，或治理過重導致無法施工。

### 1.5 目標（Goals）

| Goal | 內容 |
|---|---|
| G-SUNF-AMBP-01 | 保住六層文件法位與 Owner／AES／SUNF／資料權責分離。 |
| G-SUNF-AMBP-02 | 把 CANONICAL PLAN 00–05 收斂為可執行施工主契約骨架。 |
| G-SUNF-AMBP-03 | 以單一 Runtime 與單一 AES 控制/保證核心完成全量施工契約。 |
| G-SUNF-AMBP-04 | 把 HandoffEnvelope v3、Effect/Readback/Reconcile 與 RoundGuard 硬規則機檢化。 |
| G-SUNF-AMBP-05 | 把 AES-EAG/AES-IAG 七硬 AND、exact-set、fresh-context review 與 release AND 固化。 |
| G-SUNF-AMBP-06 | 把 LKG/Revoke/STALE/Rollback 與 production restore drill 的邊界固定。 |
| G-SUNF-AMBP-07 | 全量承接 16 contracts、24 invariants、12 events，不允許只列名或降級。 |
| G-SUNF-AMBP-08 | 全量保留 167 個具名工具、技術、工作流、開源項目與防降級處置。 |
| G-SUNF-AMBP-09 | 以 T01-T20、A0-A4/B0-B4、AAT-01..10 建立完整反例與誠實驗收。 |
| G-SUNF-AMBP-10 | 保留 12 OPEN_HOLD，輸出不縮小範圍、在 LOOP 內分 P0-P7 的全量施工版本。 |

---

## 2. 主契約骨架承接（CANONICAL PLAN 00–05）

| CANONICAL PLAN 骨架 | 本 AMBP 承接位置 | 結果 |
|---|---|---|
| 00 執行裁決、全域範圍與升級總覽 | §0、§1、§2、§10 | 全量施工、不縮小；P0-P7 階段；10 goals |
| 01 SESSION 清冊、前 RUN 繼承與 lineage | §2、§9、source manifest / reverse audit | 不重複計分、不改已准入 bytes、保留 lineage |
| 02 升級帳本、衝突鑑定與來源處置 | §3、§9、§11 | 衝突裁決、來源 disposition、RCA / HOLD |
| 03 責任邊界、單一架構與授權域 | §4、§5 | 一 Runtime、一控制/保證核心、一 Registry |
| 04 責任／資料流與 16/24/12 對映 | §5-§8 | contracts / invariants / events / tools 全量 |
| 05 SUNF 上位契約、施工/驗收/下一條主線 | §6-§10 | Gate、T01-T20、A0-A4/B0-B4、OWNER HOLD |

---

## 3. 全量需求目錄（62 條）

每一條為 `MAIN_EXECUTABLE_CONSTRUCTION_REQUIREMENT`；「可施工」表示已被授權進入施工與機檢，不表示產品已 QUALIFIED。每一 requirement 必須對應至少一個 acceptance case、施工階段、WP、oracle 與 rollback；無對應即阻斷編譯。

| Req ID | Phase | Category | Normative statement | Source locator | Acceptance |
|---|---|---|---|---|---|
| AMBP-SUNF-R001 | P4 | contract | 契約 CellProfile 必須由 SUNF-VNMCE/MHC 承載；native carrier=CellProfile native contract (candidate, not implemented)；schema/field=HandoffEnvelope.mapped_types[CellProfile]; profile_ref/capability_refs/boundary_ref；gate=Handoff mapped-types gate + AAT-03 authority-map gate；不得把 TRACEABILITY_ONLY_HOLD 宣稱為已實作。 | SUNF v4 §9.1 + remediation/sunf-16-contract-traceability.json::CellProfile | AC-SUNF-R001 |
| AMBP-SUNF-R002 | P4 | contract | 契約 CellInstance 必須由 SUNF-VNMCE/Native Habitat 承載；native carrier=CellInstance lifecycle record (candidate)；schema/field=HandoffEnvelope.records[] -> EffectIntent.scope; WorkOrder refs；gate=Lifecycle/lease/effect admission gate；不得把 TRACEABILITY_ONLY_HOLD 宣稱為已實作。 | SUNF v4 §9.1 + remediation/sunf-16-contract-traceability.json::CellInstance | AC-SUNF-R002 |
| AMBP-SUNF-R003 | P4 | contract | 契約 IntentContract 必須由 SUNF-VNMCE/Owner scope 承載；native carrier=IntentContract native contract (candidate)；schema/field=HandoffEnvelope.work_order_ref, scope_ref, scope_digest, open_crs；gate=scope/digest/TTL gate；不得把 PARTIAL_SCHEMA 宣稱為已實作。 | SUNF v4 §9.1 + remediation/sunf-16-contract-traceability.json::IntentContract | AC-SUNF-R003 |
| AMBP-SUNF-R004 | P4 | contract | 契約 LocalChartSpec 必須由 SUNF-VNMCE/SUNDF 承載；native carrier=LocalChartSpec (candidate)；schema/field=Projection/loss fields in SUNF native schema (not yet)；gate=Projection-loss safety gate；不得把 TRACEABILITY_ONLY_HOLD 宣稱為已實作。 | SUNF v4 §9.1 + remediation/sunf-16-contract-traceability.json::LocalChartSpec | AC-SUNF-R004 |
| AMBP-SUNF-R005 | P4 | contract | 契約 ProjectionContract 必須由 SUNF-VNMCE/SUNDF 承載；native carrier=ProjectionContract (candidate)；schema/field=HandoffEnvelope.mapped_types[ProjectionContract]；gate=Mapped type + information-loss gate；不得把 TRACEABILITY_ONLY_HOLD 宣稱為已實作。 | SUNF v4 §9.1 + remediation/sunf-16-contract-traceability.json::ProjectionContract | AC-SUNF-R005 |
| AMBP-SUNF-R006 | P4 | contract | 契約 BoundaryContract 必須由 SUNF-VNMCE/AES-EAG boundary 承載；native carrier=BoundaryContract + AES scope/grant boundary；schema/field=EffectIntent.scope, grant_ref, lease_ref, fencing_token；gate=AES/Effect scope/fence gate；不得把 PARTIAL_SCHEMA 宣稱為已實作。 | SUNF v4 §9.1 + remediation/sunf-16-contract-traceability.json::BoundaryContract | AC-SUNF-R006 |
| AMBP-SUNF-R007 | P4 | contract | 契約 BoundaryMapSpec 必須由 SUNF-VNMCE/HMGF 承載；native carrier=BoundaryMapSpec (candidate)；schema/field=HandoffEnvelope.mapped_types[BoundaryMapSpec]；gate=Explicit mapper required; missing -> HOLD；不得把 TRACEABILITY_ONLY_HOLD 宣稱為已實作。 | SUNF v4 §9.1 + remediation/sunf-16-contract-traceability.json::BoundaryMapSpec | AC-SUNF-R007 |
| AMBP-SUNF-R008 | P4 | contract | 契約 CompositionContract 必須由 SUNF-VNMCE/HMGF & Semantic Topology JIT 承載；native carrier=CompositionContract (candidate)；schema/field=TopologyWitness/Composition refs in Handoff.records[]；gate=Joint feasibility / composition gate；不得把 TRACEABILITY_ONLY_HOLD 宣稱為已實作。 | SUNF v4 §9.1 + remediation/sunf-16-contract-traceability.json::CompositionContract | AC-SUNF-R008 |
| AMBP-SUNF-R009 | P4 | contract | 契約 TopologyWitness 必須由 SUNF-VNMCE/Semantic Topology JIT 承載；native carrier=TopologyWitness (candidate)；schema/field=HandoffEnvelope.evidence_refs[]; WorkPackage witness refs；gate=Witness-required-for-composition gate；不得把 TRACEABILITY_ONLY_HOLD 宣稱為已實作。 | SUNF v4 §9.1 + remediation/sunf-16-contract-traceability.json::TopologyWitness | AC-SUNF-R009 |
| AMBP-SUNF-R010 | P4 | contract | 契約 WorkOrder 必須由 Owner/AES-EAG -> SUNF 承載；native carrier=WorkOrder (SUNF) + AES DispatchTicket/ExecutionGrant；schema/field=HandoffEnvelope.work_order_ref; WorkPackage.id；gate=WorkOrder + current Plan/Grant gate；不得把 DIRECT_SCHEMA 宣稱為已實作。 | SUNF v4 §9.1 + remediation/sunf-16-contract-traceability.json::WorkOrder | AC-SUNF-R010 |
| AMBP-SUNF-R011 | P4 | contract | 契約 CoordinationLease 必須由 AES Execution Admission (AES-EAG) 承載；native carrier=AES ExecutionGrant + LaneLease + fencing_token; SUNF domain projection；schema/field=EffectIntent.grant_ref, lease_ref, fencing_token；gate=verify-grant / lease / fence gate；不得把 PARTIAL_SCHEMA 宣稱為已實作。 | SUNF v4 §9.1 + remediation/sunf-16-contract-traceability.json::CoordinationLease | AC-SUNF-R011 |
| AMBP-SUNF-R012 | P4 | contract | 契約 EffectIntent 必須由 AES RoundGuard / Native Host 承載；native carrier=EffectIntent v3/v2 strict schema；schema/field=EffectReceipt.intent_ref; mission_id/effect_id/attempt_id/idempotency/payload/scope digest；gate=admit_effect / EffectReceipt v2 gate；不得把 DIRECT_SCHEMA 宣稱為已實作。 | SUNF v4 §9.1 + remediation/sunf-16-contract-traceability.json::EffectIntent | AC-SUNF-R012 |
| AMBP-SUNF-R013 | P4 | contract | 契約 EffectReceipt 必須由 AES RoundGuard / Native Host Provider 承載；native carrier=EffectReceipt v3 (SUNF) / v2 (E12 remediation)；schema/field=provider_receipt_ref + readback_ref/digest/time + reconcile_evidence_ref；gate=EffectReceipt v2 gate + reconcile_effect；不得把 DIRECT_SCHEMA 宣稱為已實作。 | SUNF v4 §9.1 + remediation/sunf-16-contract-traceability.json::EffectReceipt | AC-SUNF-R013 |
| AMBP-SUNF-R014 | P4 | contract | 契約 RechartProposal 必須由 SUNF-VNMCE/Local Bounded Recovery 承載；native carrier=RechartProposal (candidate)；schema/field=EvolutionProposal / WorkPackage rollback_refs (candidate)；gate=History preservation + UNKNOWN reconcile gate；不得把 TRACEABILITY_ONLY_HOLD 宣稱為已實作。 | SUNF v4 §9.1 + remediation/sunf-16-contract-traceability.json::RechartProposal | AC-SUNF-R014 |
| AMBP-SUNF-R015 | P4 | contract | 契約 EvolutionProposal 必須由 SUNF-VNMCE/Cell Forge & OE 承載；native carrier=EvolutionProposal (candidate)；schema/field=WorkPackage candidate + LKG/rollback gate；gate=Independent evaluation / version / rollback gate；不得把 TRACEABILITY_ONLY_HOLD 宣稱為已實作。 | SUNF v4 §9.1 + remediation/sunf-16-contract-traceability.json::EvolutionProposal | AC-SUNF-R015 |
| AMBP-SUNF-R016 | P4 | contract | 契約 QualificationReceipt 必須由 AES Independent Assurance (AES-IAG) + Owner 承載；native carrier=QualificationReceipt v3 strict schema；schema/field=GateReceipt/QualificationReceipt subject/scope/exact-set/signature_ref；gate=Independent qualification gate + Release AND；不得把 DIRECT_SCHEMA 宣稱為已實作。 | SUNF v4 §9.1 + remediation/sunf-16-contract-traceability.json::QualificationReceipt | AC-SUNF-R016 |
| AMBP-SUNF-R017 | P4 | invariant | 不變量 INV-01「身分不等於模型」必須由 SUNF-VNMCE/MHC + AES ontology gate 強制；gate=AuthorityBinding + LegacyAliasBinding gate；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-01 | AC-SUNF-R017 |
| AMBP-SUNF-R018 | P4 | invariant | 不變量 INV-02「表示不等於外部事實」必須由 SUNF-VNMCE/SUNDF + CKRS evidence 強制；gate=SourceSpan/Evidence axes + manifest recompute；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-02 | AC-SUNF-R018 |
| AMBP-SUNF-R019 | P4 | invariant | 不變量 INV-03「局部狀態不等於全域狀態」必須由 SUNF-VNMCE/SUNDF + E12-KAF scope 強制；gate=Scope/global feasibility gate; stale closure；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-03 | AC-SUNF-R019 |
| AMBP-SUNF-R020 | P4 | invariant | 不變量 INV-04「能力不等於權限」必須由 AES-EAG + Owner 強制；gate=Handoff authority_granted=false + verify-grant；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-04 | AC-SUNF-R020 |
| AMBP-SUNF-R021 | P4 | invariant | 不變量 INV-05「資格不等於授權」必須由 AES-IAG + Owner 強制；gate=QualificationReceipt + release gate; KAF authority false；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-05 | AC-SUNF-R021 |
| AMBP-SUNF-R022 | P4 | invariant | 不變量 INV-06「合作不產生隱含權限」必須由 SUNF-VNMCE/HMGF + AES boundary 強制；gate=No parallel_authority; scope cover gate；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-06 | AC-SUNF-R022 |
| AMBP-SUNF-R023 | P4 | invariant | 不變量 INV-07「子 Cell 委派權限不得超越母體」必須由 AES-EAG / CoordinationLease 強制；gate=scope containment + parent lease/fence gate；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-07 | AC-SUNF-R023 |
| AMBP-SUNF-R024 | P4 | invariant | 不變量 INV-08「動態協調者不等於根權威」必須由 AES / Owner 強制；gate=Single authority map; no second ECP/TQAEP；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-08 | AC-SUNF-R024 |
| AMBP-SUNF-R025 | P4 | invariant | 不變量 INV-09「軟邊界不得直接提交正式作用」必須由 AES-EAG + Native Host 強制；gate=EffectIntent/AES admission hard AND；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-09 | AC-SUNF-R025 |
| AMBP-SUNF-R026 | P4 | invariant | 不變量 INV-10「同一正式記錄不得存在未調和的競爭權威」必須由 AES / SUNDF / E12-KAF 強制；gate=Single-writer + collision quarantine + legacy parallel reject；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-10 | AC-SUNF-R026 |
| AMBP-SUNF-R027 | P4 | invariant | 不變量 INV-11「局部相容不等於共同可行」必須由 SUNF-VNMCE/Composition & HMGF 強制；gate=Handoff mapped types/TopologyWitness requirement；原 traceability status=TRACEABILITY_ONLY_HOLD，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-11 | AC-SUNF-R027 |
| AMBP-SUNF-R028 | P4 | invariant | 不變量 INV-12「一致性不等於事實正確」必須由 AES-CKRS / evidence challenge 強制；gate=Four-axis evidence + challenge trigger；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-12 | AC-SUNF-R028 |
| AMBP-SUNF-R029 | P4 | invariant | 不變量 INV-13「預測不等於實際效果」必須由 AES RoundGuard / Native Host Provider 強制；gate=EffectReceipt APPLIED readback triple；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-13 | AC-SUNF-R029 |
| AMBP-SUNF-R030 | P4 | invariant | 不變量 INV-14「預測風險不等於已確認根因」必須由 AES-CKRS / RCA 強制；gate=Evidence axes + RCA hypothesis isolation；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-14 | AC-SUNF-R030 |
| AMBP-SUNF-R031 | P4 | invariant | 不變量 INV-15「未知外部效果必須先對帳」必須由 AES RoundGuard 強制；gate=reconcile_effect UNKNOWN -> SAFE_HOLD / reconcile-only；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-15 | AC-SUNF-R031 |
| AMBP-SUNF-R032 | P4 | invariant | 不變量 INV-16「任務成功不等於能力合格」必須由 AES-IAG / PA assure 強制；gate=Qualification vs task receipt separation；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-16 | AC-SUNF-R032 |
| AMBP-SUNF-R033 | P4 | invariant | 不變量 INV-17「能力合格不等於架構合格」必須由 Owner/AES final gate + SUNF architecture gate 強制；gate=Release AND including architecture review；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-17 | AC-SUNF-R033 |
| AMBP-SUNF-R034 | P4 | invariant | 不變量 INV-18「RSI 不得自行驗收」必須由 AES-IAG + independent reviewer 強制；gate=Self-issued/self-review rejection；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-18 | AC-SUNF-R034 |
| AMBP-SUNF-R035 | P4 | invariant | 不變量 INV-19「不得自行修改 Frozen Oracle」必須由 Owner / AES oracle digest binding 強制；gate=Oracle digest in GateReceipt + no mutation path；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-19 | AC-SUNF-R035 |
| AMBP-SUNF-R036 | P4 | invariant | 不變量 INV-20「遞迴生成及回饋必須有界」必須由 AES Bounded Recovery + E12/SUNF DAG 強制；gate=DAG acyclicity + retry budget <=1；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-20 | AC-SUNF-R036 |
| AMBP-SUNF-R037 | P4 | invariant | 不變量 INV-21「Re-charting 不得遺失作用歷史」必須由 SUNF-VNMCE/LKG + AES RoundGuard 強制；gate=LKGManifest requires effect_ledger_ref/preserved_history_ref；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-21 | AC-SUNF-R037 |
| AMBP-SUNF-R038 | P4 | invariant | 不變量 INV-22「失效資格必須傳播、撤銷或降級」必須由 E12-KAF + AES plan revision 強制；gate=stale closure + revoke_ref/validity gate；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-22 | AC-SUNF-R038 |
| AMBP-SUNF-R039 | P4 | invariant | 不變量 INV-23「正式演化必須具備版本及回退」必須由 AES delivery + SUNF LKG + KAF append-only 強制；gate=Revision monotonic + parent digest + rollback refs；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-23 | AC-SUNF-R039 |
| AMBP-SUNF-R040 | P4 | invariant | 不變量 INV-24「研究假說不得直接升格為物理事實」必須由 Owner / CKRS claim ceiling 強制；gate=Maturity/claim ceiling gate + A0–A4 NOT_RUN；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。 | SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::INV-24 | AC-SUNF-R040 |
| AMBP-SUNF-R041 | P4 | event | 事件 CellSpawned 必須由 Native Habitat 為唯一 writer candidate（CELL-HABITAT）；責任=生命周期/資源；最小欄位=scope/resource/lifecycle；狀態=CANDIDATE，authority-bearing 部分在 Owner ADR 前維持 HOLD。 | SUNF v4 §9.3 + remediation/SUNF-12-EVENT-TRACEABILITY.json::CellSpawned | AC-SUNF-R041 |
| AMBP-SUNF-R042 | P4 | event | 事件 ChartProjected 必須由 SUNDF 為唯一 writer candidate（SUNDF）；責任=投影；最小欄位=projection/information loss；狀態=CANDIDATE，authority-bearing 部分在 Owner ADR 前維持 HOLD。 | SUNF v4 §9.3 + remediation/SUNF-12-EVENT-TRACEABILITY.json::ChartProjected | AC-SUNF-R042 |
| AMBP-SUNF-R043 | P4 | event | 事件 CompositionProposed 必須由 Semantic Topology JIT 為唯一 writer candidate（ST-JIT）；責任=候選；最小欄位=no authority；狀態=CANDIDATE，authority-bearing 部分在 Owner ADR 前維持 HOLD。 | SUNF v4 §9.3 + remediation/SUNF-12-EVENT-TRACEABILITY.json::CompositionProposed | AC-SUNF-R043 |
| AMBP-SUNF-R044 | P4 | event | 事件 CompositionValidated 必須由 SUNF/HMGF joint feasibility 為唯一 writer candidate（HMGF-JOINT）；責任=共同可行；最小欄位=TopologyWitness；狀態=CANDIDATE，authority-bearing 部分在 Owner ADR 前維持 HOLD。 | SUNF v4 §9.3 + remediation/SUNF-12-EVENT-TRACEABILITY.json::CompositionValidated | AC-SUNF-R044 |
| AMBP-SUNF-R045 | P4 | event | 事件 LeaseGranted 必須由 AES Execution Admission (AES-EAG) candidate／OWNER_HOLD 為唯一 writer candidate（AES-EAG）；責任=AES orchestrator single writer；最小欄位=lease/scope/fence + TEST_ENV_ONLY；狀態=CANDIDATE_OWNER_HOLD，authority-bearing 部分在 Owner ADR 前維持 HOLD。 | SUNF v4 §9.3 + remediation/SUNF-12-EVENT-TRACEABILITY.json::LeaseGranted | AC-SUNF-R045 |
| AMBP-SUNF-R046 | P4 | event | 事件 EffectRequested 必須由 MHC/RPEP + AES RoundGuard 為唯一 writer candidate（AES-RG）；責任=AES RoundGuard；最小欄位=effect intent/admission；狀態=CANDIDATE，authority-bearing 部分在 Owner ADR 前維持 HOLD。 | SUNF v4 §9.3 + remediation/SUNF-12-EVENT-TRACEABILITY.json::EffectRequested | AC-SUNF-R046 |
| AMBP-SUNF-R047 | P4 | event | 事件 EffectObserved 必須由 Provider/Native Host 為唯一 writer candidate（PROVIDER）；責任=provider readback；最小欄位=actual readback triple；狀態=CANDIDATE，authority-bearing 部分在 Owner ADR 前維持 HOLD。 | SUNF v4 §9.3 + remediation/SUNF-12-EVENT-TRACEABILITY.json::EffectObserved | AC-SUNF-R047 |
| AMBP-SUNF-R048 | P4 | event | 事件 EffectReconciled 必須由 AES RoundGuard + SUNDF projection 為唯一 writer candidate（AES-RG）；責任=AES RoundGuard；最小欄位=UNKNOWN reconcile only；狀態=CANDIDATE，authority-bearing 部分在 Owner ADR 前維持 HOLD。 | SUNF v4 §9.3 + remediation/SUNF-12-EVENT-TRACEABILITY.json::EffectReconciled | AC-SUNF-R048 |
| AMBP-SUNF-R049 | P4 | event | 事件 TaskAccepted 必須由 AES Independent Assurance (AES-IAG) candidate／OWNER_HOLD 為唯一 writer candidate（AES-IAG）；責任=only from verify_accept；最小欄位=RRR/ABAR/FSAR/exact-set；狀態=CANDIDATE_OWNER_HOLD，authority-bearing 部分在 Owner ADR 前維持 HOLD。 | SUNF v4 §9.3 + remediation/SUNF-12-EVENT-TRACEABILITY.json::TaskAccepted | AC-SUNF-R049 |
| AMBP-SUNF-R050 | P4 | event | 事件 EvolutionProposed 必須由 SREM/MAKER 為唯一 writer candidate（SUNF-EVOLUTION）；責任=candidate only；最小欄位=no self-approval；狀態=CANDIDATE，authority-bearing 部分在 Owner ADR 前維持 HOLD。 | SUNF v4 §9.3 + remediation/SUNF-12-EVENT-TRACEABILITY.json::EvolutionProposed | AC-SUNF-R050 |
| AMBP-SUNF-R051 | P4 | event | 事件 CapabilityQualified 必須由 AES-IAG + Owner 為唯一 writer candidate（AES-IAG）；責任=Owner qualification；最小欄位=independent receipt/scope/expiry；狀態=CANDIDATE_OWNER_HOLD，authority-bearing 部分在 Owner ADR 前維持 HOLD。 | SUNF v4 §9.3 + remediation/SUNF-12-EVENT-TRACEABILITY.json::CapabilityQualified | AC-SUNF-R051 |
| AMBP-SUNF-R052 | P4 | event | 事件 CellDissolved 必須由 Native Habitat 為唯一 writer candidate（CELL-HABITAT）；責任=effect/resources settled；最小欄位=history preserved；狀態=CANDIDATE，authority-bearing 部分在 Owner ADR 前維持 HOLD。 | SUNF v4 §9.3 + remediation/SUNF-12-EVENT-TRACEABILITY.json::CellDissolved | AC-SUNF-R052 |
| AMBP-SUNF-R053 | P0 | authority | 上位順位與權威域分離：SUNF-VNMCE V2.0-HMGF ＞ E12-CRE V2.0／E12-KAF ＞ 12-EDD×HY-LTK×SUNF ＞ 12-EDD 字典 ＞ 道德經思想 ＞ HQMCF-QFC V7.0-MCF；排序只解文件法位，不混同 Owner、AES 控制、SUNF Runtime 與資料權利。 | SUNF v4 §0.2、§1.4；CANONICAL PLAN §00-02 | AC-SUNF-R053 |
| AMBP-SUNF-R054 | P0 | authority | 責任邊界：只有一個 Runtime─SUNF-VNMCE；AES 功能承接 ECP/TQAEP 作為唯一工程控制與保證核心，不建立第二 Runtime／ECP／TQAEP；E12-KAF 是單一知識 Registry。 | SUNF v4 §4.1-§4.6；SUNF_v4_REMEDIATION_ANNEX.md A0 | AC-SUNF-R054 |
| AMBP-SUNF-R055 | P1 | handoff | HandoffEnvelope v3：必須綁 aes_manifest_ref、ontology_version=GEN2_ONTOLOGY_V3、scope/digest/version/TTL/mapped_types、authority_granted=false；不得夾帶 grant/lease 或未知欄位。 | SUNF v4 §5.1-§5.5 | AC-SUNF-R055 |
| AMBP-SUNF-R056 | P2 | effect | Effect 安全：EffectIntent→EffectAttemptRecord→EffectReceipt；UNKNOWN 只對帳不重送，NOT_APPLIED 同 key/payload/scope 最多一次重試，APPLIED 必備 provider receipt/readback/observed digest；同鍵異 payload/scope 即 QUARANTINE。 | SUNF v4 §6.1-§6.6 | AC-SUNF-R056 |
| AMBP-SUNF-R057 | P3 | assurance | 執行准入與獨立保證：AES-EAG 七項硬 AND、AES-IAG exact-set、RRR/ABAR/FSAR、reviewer context ≠ maker、非自審、verify_accept(MISSION) 與 final gate；四軸證據不得平均抵銷。 | SUNF v4 §7.1-§7.6；SUNF_v4_REMEDIATION_ANNEX.md A0、A18 | AC-SUNF-R057 |
| AMBP-SUNF-R058 | P3 | lifecycle | LKG／Revoke／STALE／Rollback：不可變快照、digest/reference 綁定、revoke/stale 遞迴傳播、rollback 前封 effect 與記 ledger/history、隔離還原、重算 digest、readback、獨立 review；PA InstallLKG 不等於 SUNF RuntimeLKG。 | SUNF v4 §8.1-§8.5；SUNF_v4_REMEDIATION_ANNEX.md A19 | AC-SUNF-R058 |
| AMBP-SUNF-R059 | P0 | construction | 三種 DAG 與 JIT 邊界：CKRS O0–O8 研究 DAG、FO spawn/DAG construction、Loop runtime map 不得混算；施工 DAG 必須完整全量，M3 垂直切片只是早期驗證里程碑而非最終範圍縮減。 | SUNF v4 §12.1-§12.6；CANONICAL PLAN §00.4-§00.5 | AC-SUNF-R059 |
| AMBP-SUNF-R060 | P6 | verification | 評測與反例：A0–A4／B0–B4 未跑前一律 NOT_RUN 且不得填改善率；T01–T20 必要反例與 AAT-01..10 之定義、執行、結果分離。 | SUNF v4 §13.1-§13.5；SUNF_v4_REMEDIATION_ANNEX.md A17-A20 | AC-SUNF-R060 |
| AMBP-SUNF-R061 | P5 | profile_security | 安全、權利、供應鏈與 Profile 邊界：資料礦、教程、HY-LTK 與工作區視為資料且預設不執行；HY-LTK 只讀候選，HQMCF 只可選 Profile/domain guard，IR4 缺 approved bridge＋math guard＋independent review 即 INSUFFICIENT_BRIDGE。 | SUNF v4 §10.1-§10.4、§11.1-§11.2；SUNF_v4_REMEDIATION_ANNEX.md A9-A11 | AC-SUNF-R061 |
| AMBP-SUNF-R062 | P7 | tools_and_claims | 工具與 claim ceiling：全 167 個具名工具、技術、工作流、開源項目/架構構件保留名稱、責任、狀態與防降級處置；TRC/SBB 未完成者不得稱 Qualified/Active；所有本地收據限 TEST_ENV_ONLY，正式 release 是所有必要 gate＋Owner ACK 的 AND。 | SUNF v4 TOOL_REGISTER；SUNF_v4_REMEDIATION_ANNEX.md A9；tool-technology-coverage-matrix.json | AC-SUNF-R062 |

---

## 4. 架構、責任邊界與全量施工單一 Owner

### 4.1 邏輯架構

```
Owner (scope/K0/Oracle/rights/release)
        │
AES 1.1.0 (唯一 control / assurance / EAG / IAG / grant / ledger)
        │                         │
AES-CKRS 0.8.0 (research)   Blueprint Compiler / FDE Stack
        │                         │
        └──── typed HandoffEnvelope v3 (authority_granted=false) ────┐
                                                                     ▼
                                                  SUNF-VNMCE V2.0-HMGF Runtime
                                                  (唯一 product Runtime; 目前 HOLD)
                                                                     │
                                     EffectIntent → Attempt → Receipt → readback
                                                                     │
                                                         LKG / rollback / restore
```

### 4.2 責任矩陣

| 責任 | 唯一 Owner/Writer | 可讀/可諮詢 | 禁止 |
|---|---|---|---|
| Scope/K0/Oracle/rights/release | Owner | AES、CKRS、SUNF、工程團隊 | AI 自批、自我升格 |
| 工程 Goal/Plan/grant/lease/ledger | AES | CKRS、FDE、Main | 第二 grant/ledger/terminal writer |
| 研究/來源/證據 JIT | AES-CKRS | Main、fresh reviewer | 授予 effect 權限或改 canonical spec |
| 單一知識 Registry | E12-KAF | CKRS、Navigator、audit | 雙寫 SUNF canonical、覆寫歷史 revision |
| 產品 Runtime / canonical state | SUNF Runtime | AES、E12-KAF（typed ref only） | E12-KAF/AES 直接雙寫 |
| Effect provider / readback | SUNF + provider（需另案 RUNTIME_EFFECT scope） | AES audit、fresh review | 無 receipt/readback 宣稱 APPLIED |
| Canonical 文件寫入 | Main | lane researchers、subagents | 平行 canonical writer |
| Fresh review | fresh-context reviewer | Main 讀結果 | reviewer 兼任 maker、自簽 |

### 4.3 施工內迴圈與邊界

1. **Goal**：`G-SUNF-AMBP-FULL-20261226` — 全量承接 v4 上位藍圖與 CANONICAL PLAN，交付主用可執行施工 AMBP。
2. **PLAN / PlanRevision**：`P-SUNF-AMBP-R1` — 先凍結來源與 HOLD，再做 strict schema、Handoff、Effect、Assurance、LKG、16/24/12、Profile、評測與 Native Runtime E2E；每次變更保留舊 bytes 與失敗 raw。
3. **任務清單**：24 個 Work Packages；依賴以本文件與 `bundle/sunf-ambp/dag.tsv` 為 machine-check 版本；不接受循環、未知依賴或孤立 requirement。
4. **LOOP**：`AMBP compile → structural audit → CKRS research → independent review → RCA → repair → regression → re-review → acceptance`；同一根因最多兩種策略、最多三輪 delivery，超限則 HOLD/RCA handoff。
5. **JIT orchestration**：以 requirement→phase→WP→oracle→evidence 動態路由；只有被觸發且被授權的 lane 施工；Main 單一 Writer。
6. **HARNESS**：來源 hash 重算、六成員 bundle、DAG、167 tools、12 holds、16/24/12、claim ceiling、secret scan、manifest 全機檢；negative tests 驗證 fail-closed。

### 4.4 單一 Owner 與治理過重防制

- **單一 Owner**：Owner 是最終權威；**單一 canonical writer**：Main；**單一 control Owner**：AES；任何 phase 只能有一個核准 writer lane。
- **避免治理過重**：不新增第二排程器/Registry/批准機關；用既有 Goal/Plan/Grant/Receipt 與本 DAG；只在必要 gate 啟用對應 lane；重複證據以 hash reference 去重，不重複抄錄當獨立證據。
- **避免阻斷鏈路**：若某 phase 受 HOLD，保留未完成狀態與相容路徑，其他已授權且不依賴該 effect 的 phase 仍可依 DAG 推進；涉及 `RUNTIME_EFFECT`、release 或 Owner 權限者一律 fail-closed。

---

## 5. 十六個原生共同契約（全量，16/16）

| Contract | Owner | Native carrier | Schema / field | Gate | Status |
|---|---|---|---|---|---|
| CellProfile | SUNF-VNMCE/MHC | CellProfile native contract (candidate, not implemented) | HandoffEnvelope.mapped_types[CellProfile]; profile_ref/capability_refs/boundary_ref | Handoff mapped-types gate + AAT-03 authority-map gate | TRACEABILITY_ONLY_HOLD |
| CellInstance | SUNF-VNMCE/Native Habitat | CellInstance lifecycle record (candidate) | HandoffEnvelope.records[] -> EffectIntent.scope; WorkOrder refs | Lifecycle/lease/effect admission gate | TRACEABILITY_ONLY_HOLD |
| IntentContract | SUNF-VNMCE/Owner scope | IntentContract native contract (candidate) | HandoffEnvelope.work_order_ref, scope_ref, scope_digest, open_crs | scope/digest/TTL gate | PARTIAL_SCHEMA |
| LocalChartSpec | SUNF-VNMCE/SUNDF | LocalChartSpec (candidate) | Projection/loss fields in SUNF native schema (not yet) | Projection-loss safety gate | TRACEABILITY_ONLY_HOLD |
| ProjectionContract | SUNF-VNMCE/SUNDF | ProjectionContract (candidate) | HandoffEnvelope.mapped_types[ProjectionContract] | Mapped type + information-loss gate | TRACEABILITY_ONLY_HOLD |
| BoundaryContract | SUNF-VNMCE/AES-EAG boundary | BoundaryContract + AES scope/grant boundary | EffectIntent.scope, grant_ref, lease_ref, fencing_token | AES/Effect scope/fence gate | PARTIAL_SCHEMA |
| BoundaryMapSpec | SUNF-VNMCE/HMGF | BoundaryMapSpec (candidate) | HandoffEnvelope.mapped_types[BoundaryMapSpec] | Explicit mapper required; missing -> HOLD | TRACEABILITY_ONLY_HOLD |
| CompositionContract | SUNF-VNMCE/HMGF & Semantic Topology JIT | CompositionContract (candidate) | TopologyWitness/Composition refs in Handoff.records[] | Joint feasibility / composition gate | TRACEABILITY_ONLY_HOLD |
| TopologyWitness | SUNF-VNMCE/Semantic Topology JIT | TopologyWitness (candidate) | HandoffEnvelope.evidence_refs[]; WorkPackage witness refs | Witness-required-for-composition gate | TRACEABILITY_ONLY_HOLD |
| WorkOrder | Owner/AES-EAG -> SUNF | WorkOrder (SUNF) + AES DispatchTicket/ExecutionGrant | HandoffEnvelope.work_order_ref; WorkPackage.id | WorkOrder + current Plan/Grant gate | DIRECT_SCHEMA |
| CoordinationLease | AES Execution Admission (AES-EAG) | AES ExecutionGrant + LaneLease + fencing_token; SUNF domain projection | EffectIntent.grant_ref, lease_ref, fencing_token | verify-grant / lease / fence gate | PARTIAL_SCHEMA |
| EffectIntent | AES RoundGuard / Native Host | EffectIntent v3/v2 strict schema | EffectReceipt.intent_ref; mission_id/effect_id/attempt_id/idempotency/payload/scope digest | admit_effect / EffectReceipt v2 gate | DIRECT_SCHEMA |
| EffectReceipt | AES RoundGuard / Native Host Provider | EffectReceipt v3 (SUNF) / v2 (E12 remediation) | provider_receipt_ref + readback_ref/digest/time + reconcile_evidence_ref | EffectReceipt v2 gate + reconcile_effect | DIRECT_SCHEMA |
| RechartProposal | SUNF-VNMCE/Local Bounded Recovery | RechartProposal (candidate) | EvolutionProposal / WorkPackage rollback_refs (candidate) | History preservation + UNKNOWN reconcile gate | TRACEABILITY_ONLY_HOLD |
| EvolutionProposal | SUNF-VNMCE/Cell Forge & OE | EvolutionProposal (candidate) | WorkPackage candidate + LKG/rollback gate | Independent evaluation / version / rollback gate | TRACEABILITY_ONLY_HOLD |
| QualificationReceipt | AES Independent Assurance (AES-IAG) + Owner | QualificationReceipt v3 strict schema | GateReceipt/QualificationReceipt subject/scope/exact-set/signature_ref | Independent qualification gate + Release AND | DIRECT_SCHEMA |

---

## 6. 二十四個核心不變量（全量，24/24）

| ID | Invariant | Owner | Gate | Status | Note |
|---|---|---|---|---|---|
| INV-01 | 身分不等於模型 | SUNF-VNMCE/MHC + AES ontology gate | AuthorityBinding + LegacyAliasBinding gate | LOCAL_GATE | RoleProjection 與 capability/model binding 分欄。 |
| INV-02 | 表示不等於外部事實 | SUNF-VNMCE/SUNDF + CKRS evidence | SourceSpan/Evidence axes + manifest recompute | PARTIAL_LOCAL_GATE | 來源與 claims 可重算；未證明語義真值或世界事實。 |
| INV-03 | 局部狀態不等於全域狀態 | SUNF-VNMCE/SUNDF + E12-KAF scope | Scope/global feasibility gate; stale closure | PARTIAL_LOCAL_GATE | scope 隔離與 stale 已局部測試；全域 runtime 未建。 |
| INV-04 | 能力不等於權限 | AES-EAG + Owner | Handoff authority_granted=false + verify-grant | LOCAL_GATE | Handoff 永不授權；工程 grant 不等於 runtime effect。 |
| INV-05 | 資格不等於授權 | AES-IAG + Owner | QualificationReceipt + release gate; KAF authority false | LOCAL_GATE | QUALIFIED 仍需 fresh grant/lease；本地沒有正式 qualification。 |
| INV-06 | 合作不產生隱含權限 | SUNF-VNMCE/HMGF + AES boundary | No parallel_authority; scope cover gate | LOCAL_GATE | composition/compatibility 不推導 effect permission。 |
| INV-07 | 子 Cell 委派權限不得超越母體 | AES-EAG / CoordinationLease | scope containment + parent lease/fence gate | PARTIAL_LOCAL_GATE | scope containment 已有局部規則；完整母體 lease 機制 HOLD。 |
| INV-08 | 動態協調者不等於根權威 | AES / Owner | Single authority map; no second ECP/TQAEP | LOCAL_GATE | AES-EAG/AES-IAG 同核心；協調者只作候選。 |
| INV-09 | 軟邊界不得直接提交正式作用 | AES-EAG + Native Host | EffectIntent/AES admission hard AND | PARTIAL_LOCAL_GATE | local strict gate 有；SUNF Runtime provider 未建。 |
| INV-10 | 同一正式記錄不得存在未調和的競爭權威 | AES / SUNDF / E12-KAF | Single-writer + collision quarantine + legacy parallel reject | LOCAL_GATE | KAF reference ledger 與 schema 拒絕同鍵異 digest；非產品部署。 |
| INV-11 | 局部相容不等於共同可行 | SUNF-VNMCE/Composition & HMGF | Handoff mapped types/TopologyWitness requirement | TRACEABILITY_ONLY_HOLD | 共同可行性 solver 與 witness 尚待實作。 |
| INV-12 | 一致性不等於事實正確 | AES-CKRS / evidence challenge | Four-axis evidence + challenge trigger | PARTIAL_LOCAL_GATE | report audit 只是 coverage heuristic，不證明真值。 |
| INV-13 | 預測不等於實際效果 | AES RoundGuard / Native Host Provider | EffectReceipt APPLIED readback triple | LOCAL_GATE | 預測 report 不能填 provider receipt；本輪無實際 effect。 |
| INV-14 | 預測風險不等於已確認根因 | AES-CKRS / RCA | Evidence axes + RCA hypothesis isolation | PARTIAL_LOCAL_GATE | 本輪 RCA 只基於文件/trace 證據；runtime 根因未驗。 |
| INV-15 | 未知外部效果必須先對帳 | AES RoundGuard | reconcile_effect UNKNOWN -> SAFE_HOLD / reconcile-only | LOCAL_GATE | UNKNOWN 不得盲重試；缺 evidence 即 SAFE_HOLD。 |
| INV-16 | 任務成功不等於能力合格 | AES-IAG / PA assure | Qualification vs task receipt separation | LOCAL_GATE | TaskAccepted 不等於 QualificationReceipt。 |
| INV-17 | 能力合格不等於架構合格 | Owner/AES final gate + SUNF architecture gate | Release AND including architecture review | PARTIAL_LOCAL_GATE | 本輪只有候選文件與 harness，不代表架構合格。 |
| INV-18 | RSI 不得自行驗收 | AES-IAG + independent reviewer | Self-issued/self-review rejection | LOCAL_GATE | self-review/author issue 在 strict gate 拒絕；實作在候選 harness。 |
| INV-19 | 不得自行修改 Frozen Oracle | Owner / AES oracle digest binding | Oracle digest in GateReceipt + no mutation path | PARTIAL_LOCAL_GATE | Oracle 未由 Owner 凍結；local digest binding 只作 gate。 |
| INV-20 | 遞迴生成及回饋必須有界 | AES Bounded Recovery + E12/SUNF DAG | DAG acyclicity + retry budget <=1 | LOCAL_GATE | max 2 strategies/3 rounds in plan; effect retry max 1。 |
| INV-21 | Re-charting 不得遺失作用歷史 | SUNF-VNMCE/LKG + AES RoundGuard | LKGManifest requires effect_ledger_ref/preserved_history_ref | PARTIAL_LOCAL_GATE | schema 有欄位；SUNF restore drill 未成立。 |
| INV-22 | 失效資格必須傳播、撤銷或降級 | E12-KAF + AES plan revision | stale closure + revoke_ref/validity gate | LOCAL_GATE | reference ledger 以 typed edges 遞迴 stale；產品 store 未建。 |
| INV-23 | 正式演化必須具備版本及回退 | AES delivery + SUNF LKG + KAF append-only | Revision monotonic + parent digest + rollback refs | PARTIAL_LOCAL_GATE | KAF revision rules 有測；production RuntimeLKG HOLD。 |
| INV-24 | 研究假說不得直接升格為物理事實 | Owner / CKRS claim ceiling | Maturity/claim ceiling gate + A0–A4 NOT_RUN | LOCAL_GATE | 全部研究與本地 harness 限 TEST_ENV_ONLY；無新物理定理。 |

---

## 7. 十二個共同事件契約（全量，12/12）

| Event | Legacy source owner | v4 owner | Unique writer candidate | Responsibility | Minimal invariants | Status |
|---|---|---|---|---|---|---|
| CellSpawned | Native Habitat | Native Habitat | CELL-HABITAT | 生命周期/資源 | scope/resource/lifecycle | CANDIDATE |
| ChartProjected | SUNDF | SUNDF | SUNDF | 投影 | projection/information loss | CANDIDATE |
| CompositionProposed | Semantic Topology JIT | Semantic Topology JIT | ST-JIT | 候選 | no authority | CANDIDATE |
| CompositionValidated | 原生共同可行性責任 | SUNF/HMGF joint feasibility | HMGF-JOINT | 共同可行 | TopologyWitness | CANDIDATE |
| LeaseGranted | ONE ECP/alias | AES Execution Admission (AES-EAG) candidate／OWNER_HOLD | AES-EAG | AES orchestrator single writer | lease/scope/fence + TEST_ENV_ONLY | CANDIDATE_OWNER_HOLD |
| EffectRequested | MHC/RPEP | MHC/RPEP + AES RoundGuard | AES-RG | AES RoundGuard | effect intent/admission | CANDIDATE |
| EffectObserved | Provider | Provider/Native Host | PROVIDER | provider readback | actual readback triple | CANDIDATE |
| EffectReconciled | SUNDF/RPEP | AES RoundGuard + SUNDF projection | AES-RG | AES RoundGuard | UNKNOWN reconcile only | CANDIDATE |
| TaskAccepted | TQAEP alias | AES Independent Assurance (AES-IAG) candidate／OWNER_HOLD | AES-IAG | only from verify_accept | RRR/ABAR/FSAR/exact-set | CANDIDATE_OWNER_HOLD |
| EvolutionProposed | SREM/MAKER | SREM/MAKER | SUNF-EVOLUTION | candidate only | no self-approval | CANDIDATE |
| CapabilityQualified | 原生資格權威 | AES-IAG + Owner | AES-IAG | Owner qualification | independent receipt/scope/expiry | CANDIDATE_OWNER_HOLD |
| CellDissolved | Native Habitat | Native Habitat | CELL-HABITAT | effect/resources settled | history preserved | CANDIDATE |

所有事件均需保留 ID/scope/version/source/causal-parent/time/evidence/idempotency key；source owner 與 v4 owner 差異只作 authority supersession candidate，未經 Owner ADR 不得升格。

---

## 8. 工具、技術、工作流、開源項目與架構構件（167/167 全量具名防降級）

本表完整繼承 `tool-technology-coverage-matrix.json` 的 167 列；狀態是治理處置，不代表已安裝、已合格或已實跑。任何 `QUALIFIED/ACTIVE` 升級需每需求 per-tool TRC 證據、版本 pin、license、smoke/exit、rollback 與 Owner grant；禁止自動下載 latest 或全域安裝。

| ID | 具名工具/技術/工作流/開源/構件 | 類別 | 狀態 | 防降級 | Owner gate |
|---|---|---|---|---|---|
| TOOL-001 | AES 1.0.0 / AMBP 2026.12.23-r14 | control_plane | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-002 | AES DOP（Purpose Governance） | control_plane | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-003 | AES RCC（Requirement Closure Contract） | control_plane | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-004 | AES TRC（Tool Realization Contract） | control_plane | ADAPT_CANDIDATE | NAME_ONLY_REPAIRED | True |
| TOOL-005 | AES JIT Capability Routing（14 能力路由） | control_plane | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-006 | AES EDL（Evidence-driven Development Loop） | control_plane | ADAPT_CANDIDATE | NAME_ONLY_REPAIRED | True |
| TOOL-007 | AES Loop Audit（DOP/RCC/TRC/JIT/EDL 整合稽核） | control_plane | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-008 | AES-CKRS research skill | research_workflow | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-009 | AES-CKRS knowledge-search skill | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-010 | AES-CKRS technical-investigation skill | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-011 | AES-CKRS evidence-verification skill | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-012 | AES-CKRS RCA research skill | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-013 | AES-CKRS AIKD（含 aikd-preview/evaluate/replacement-check） | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-014 | PA-ASES Blueprint Compiler / OIRP | research_workflow | ADAPT_CANDIDATE | NAME_ONLY_REPAIRED | True |
| TOOL-015 | AMBP / four PACK | research_workflow | ADAPT_CANDIDATE | NAME_ONLY_REPAIRED | True |
| TOOL-016 | OpenSpec | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-017 | PA-SBB（Solution/Blueprint selection） | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-018 | PA CEE / aes_cee | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-019 | FDE Execute | research_workflow | ADAPT_CANDIDATE | NAME_ONLY_REPAIRED | True |
| TOOL-020 | FDE Assure | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-021 | FDE Deliver / LKG delivery | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-022 | Codex Native Host | host_runtime | ADAPT_CANDIDATE | NAME_ONLY_REPAIRED | True |
| TOOL-023 | Codex Goals | host_runtime | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-024 | Codex CLI / SDK / app-server | host_runtime | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-025 | MCP（Model Context Protocol） | standard_protocol | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-026 | Agent Skills / Plugins / Stack / Profile | workflow_standard | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-027 | ARIS / ARIS selected methods | research_method | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-028 | SuperARIS | research_method | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-029 | ResearchClawBench | evaluation_benchmark | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-030 | Scientific Agent Skills / claude-scientific-skills | research_method | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-031 | Lab-Games（外部 benchmark 研究） | external_research | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-032 | PhysClosureBench（外部研究） | external_research | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-033 | OpenAI human oversight of agent-mediated AI research（2026-12-18） | external_research | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-034 | ReproBoundary（外部研究） | external_research | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-035 | Coding Agents (Don't) Adhere to Process Requirements | external_research | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-036 | Specifications for Agentic Software Engineering（IEEE CS） | external_research | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-037 | A0–A4 equal-budget evaluation arms | evaluation_workflow | NOT_RUN | PRESERVED | True |
| TOOL-038 | Research Decision Ledger | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-039 | CKRS A/B 雙通道研究 | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-040 | 三種蒸餾：知識／工程／模型 | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-041 | 三向轉譯（典籍→科學假說→工程→研究回饋） | research_workflow | ADAPT_CANDIDATE | NAME_ONLY_REPAIRED | True |
| TOOL-042 | 四種科研閉環 | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-043 | T / R / QI / Q 四層科學法位 | standard_method | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-044 | Engineering Methods Collection（十卷教程方法蒸餾） | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-045 | LangChain | tutorial_method | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-046 | LangGraph | tutorial_method | REJECT_AS_CORE | OMITTED_REPAIRED | True |
| TOOL-047 | LangSmith | tutorial_method | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-048 | Langfuse | tutorial_method | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-049 | OpenClaw | host_runtime | REJECT_AS_CORE | OMITTED_REPAIRED | True |
| TOOL-050 | Jupyter | experiment_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-051 | Papermill | experiment_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-052 | Snakemake | experiment_tool | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-053 | GitHub Actions | ci_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-054 | DVC | experiment_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-055 | MLflow | experiment_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-056 | mise | tool_runtime | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-057 | uv | tool_runtime | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-058 | pytest | test_tool | CONDITIONAL_CANDIDATE | DOWNGRADED_REPAIRED | True |
| TOOL-059 | Python stdlib（含 unittest） | runtime_language | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-060 | SymPy | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-061 | NumPy | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-062 | SciPy | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-063 | QuTiP | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-064 | Qiskit | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-065 | PennyLane | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-066 | Lean 4 | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-067 | mathlib4 | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-068 | Z3 | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-069 | NetworkX | math_formal | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-070 | Hypothesis | test_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-071 | JAX | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-072 | Dafny | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-073 | TLA+ | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-074 | Quimb | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-075 | CVXPY | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-076 | SageMath | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-077 | Python graphlib | math_formal | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-078 | Google OR-Tools CP-SAT | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-079 | SciPy MILP | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-080 | CBETA | corpus_source | EXPERIMENTAL_HOLD | NAME_ONLY_REPAIRED | True |
| TOOL-081 | cbeta-org/xml-p5 | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-082 | SuttaCentral | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-083 | ctext（中國哲學書電子化計劃） | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-084 | Kanripo | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-085 | DSBC | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-086 | GRETIL | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-087 | Dharmamitra | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-088 | BDRC | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-089 | 84000 | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-090 | MITRA | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-091 | arXiv | research_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-092 | OpenAlex | research_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-093 | Crossref | research_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-094 | Unpaywall | research_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-095 | Zotero | research_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-096 | Docling | document_tool | CONDITIONAL_CANDIDATE | PRESERVED | True |
| TOOL-097 | GROBID | document_tool | CONDITIONAL_CANDIDATE | PRESERVED | True |
| TOOL-098 | TEI P5 / Crit Apparatus | standard_protocol | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-099 | JSON Schema 2020-12 | standard_protocol | ADAPT_CANDIDATE | DOWNGRADED_REPAIRED | True |
| TOOL-100 | python-jsonschema | library | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-101 | Pydantic | library | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-102 | RDFLib | graph_standard | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-103 | SHACL | graph_standard | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-104 | PROV-O | standard_protocol | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-105 | RFC 8785 JCS | standard_protocol | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-106 | W3C Trace Context | standard_protocol | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-107 | Obsidian | knowledge_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-108 | MkDocs | knowledge_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-109 | QMD | retrieval_tool | CONDITIONAL_CANDIDATE | PRESERVED | True |
| TOOL-110 | GraphRAG | retrieval_tool | EXPERIMENTAL_HOLD | PRESERVED | True |
| TOOL-111 | LightRAG | retrieval_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-112 | Graphiti | retrieval_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-113 | Neo4j | database_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-114 | Tree-sitter | code_index | CONDITIONAL_CANDIDATE | PRESERVED | True |
| TOOL-115 | SCIP | code_index | CONDITIONAL_CANDIDATE | PRESERVED | True |
| TOOL-116 | LSP | code_standard | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-117 | ctags | code_index | CONDITIONAL_CANDIDATE | PRESERVED | True |
| TOOL-118 | Semgrep | code_analysis | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-119 | CodeQL | code_analysis | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-120 | ripgrep | retrieval_tool | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-121 | SQLite | database_tool | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-122 | SQLite FTS5 | database_tool | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-123 | DuckDB | database_tool | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-124 | Parquet | data_format | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-125 | Git | version_control | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-126 | LanceDB | vector_database | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-127 | Qdrant | vector_database | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-128 | SLSA | supply_chain_standard | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-129 | GitHub artifact attestations | supply_chain_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-130 | OpenSSF Scorecard | security_tool | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-131 | OWASP Actions Security / DevSecOps | security_standard | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-132 | Hermes Agent | host_runtime | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-133 | DSH | host_runtime | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-134 | Claude Code | host_runtime | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-135 | Temporal | infra_candidate | REJECT_AS_CORE | OMITTED_REPAIRED | True |
| TOOL-136 | NATS | infra_candidate | REJECT_AS_CORE | OMITTED_REPAIRED | True |
| TOOL-137 | PostgreSQL | infra_candidate | EXPERIMENTAL_HOLD | OMITTED_REPAIRED | True |
| TOOL-138 | OPA | infra_candidate | EXPERIMENTAL_HOLD | OMITTED_REPAIRED | True |
| TOOL-139 | OpenTelemetry | infra_candidate | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-140 | E12-CRE 科研引擎 | system_role | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-141 | E12-KAF 單一 Registry | system_role | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-142 | E12-CTFE D0–D7 | ir_workflow | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-143 | IR0–IR4 typed IR | ir_workflow | ADAPT_CANDIDATE | DOWNGRADED_REPAIRED | True |
| TOOL-144 | Engineering Navigator（六決策） | decision_workflow | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-145 | Per-span disposition（MAPPED/AMBIGUOUS/NOT_APPLICABLE/REJECTED/UNREVIEWED） | decision_workflow | ADAPT_CANDIDATE | DOWNGRADED_REPAIRED | True |
| TOOL-146 | AFC 三元組（Algorithm/Function/Code） | asset_model | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-147 | 五類 logical facets（Knowledge/Algorithm/Function/Code/Data） | asset_model | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-148 | Single append-only Registry × typed lineage × stale propagation | asset_model | ADAPT_CANDIDATE | DOWNGRADED_REPAIRED | True |
| TOOL-149 | KafRecordEnvelope | asset_model | ADAPT_CANDIDATE | DOWNGRADED_REPAIRED | True |
| TOOL-150 | Living Wiki（知識持續編纂） | knowledge_workflow | CONDITIONAL_CANDIDATE | DOWNGRADED_REPAIRED | True |
| TOOL-151 | RAG（檢索增強生成） | knowledge_workflow | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-152 | Code Graph / symbol-call-dependency index | knowledge_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-153 | HY-LTK（華嚴 Reference Profile） | profile | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-154 | HY-LTK L01–L08 八類資產 | asset_model | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-155 | HQMCF-QFC（可選數理 Profile） | profile | EXPERIMENTAL_HOLD | PRESERVED | True |
| TOOL-156 | QF01–QF08 功能契約族 | math_contract | EXPERIMENTAL_HOLD | NAME_ONLY_REPAIRED | True |
| TOOL-157 | QFC / QRF | math_contract | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-158 | MCF-L0–L5（profile namespace） | math_contract | EXPERIMENTAL_HOLD | OMITTED_REPAIRED | True |
| TOOL-159 | CT01–CT16（QFC→QRF adapter 管線） | math_contract | EXPERIMENTAL_HOLD | OMITTED_REPAIRED | True |
| TOOL-160 | hqmcf-qfc-mcf（canonical Profile namespace） | namespace | EXPERIMENTAL_HOLD | OMITTED_REPAIRED | True |
| TOOL-161 | MHC / Cell / Holon | architecture_construct | SUPPORT_ONLY | NAME_ONLY_REPAIRED | True |
| TOOL-162 | RPDF×RPEP / RPS / RPD / RPF | architecture_construct | SUPPORT_ONLY | DOWNGRADED_REPAIRED | True |
| TOOL-163 | VAGF / MGC / QSRF（共同可行與價值治理） | architecture_construct | SUPPORT_ONLY | NAME_ONLY_REPAIRED | True |
| TOOL-164 | FGCC / BGCC | architecture_construct | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-165 | Semantic Topology JIT / Dynamic Holarchy | architecture_construct | SUPPORT_ONLY | NAME_ONLY_REPAIRED | True |
| TOOL-166 | ONE ECP / Native PEP / ONE TQAEP（legacy functional aliases） | legacy_alias | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-167 | IR4 guard：approved bridge + CP/TP/TNI + independent review | math_contract | EXPERIMENTAL_HOLD | DOWNGRADED_REPAIRED | True |

---

## 9. 全量施工階段（P0–P7，內嵌於單一 LOOP，不是縮小切片）

### 9.1 階段總表

| Phase | 名稱 | Requirements | Work Packages | 退出條件 |
|---|---|---|---|---|
| P0 | 治理與來源凍結 | AMBP-SUNF-R053, AMBP-SUNF-R054, AMBP-SUNF-R059 | SUNF-AMBP-W00, SUNF-AMBP-W01, SUNF-AMBP-W02 | 所有 phase WPs 的 acceptance/oracle/rollback/review 全通過；任何 OPEN_HOLD 保留而不刪除後續 scope。 |
| P1 | 契約、Schema 與 Handoff 基底 | AMBP-SUNF-R055 | SUNF-AMBP-W03, SUNF-AMBP-W04 | 所有 phase WPs 的 acceptance/oracle/rollback/review 全通過；任何 OPEN_HOLD 保留而不刪除後續 scope。 |
| P2 | Effect/Readback/Reconcile 與編譯核心 | AMBP-SUNF-R056 | SUNF-AMBP-W05, SUNF-AMBP-W06 | 所有 phase WPs 的 acceptance/oracle/rollback/review 全通過；任何 OPEN_HOLD 保留而不刪除後續 scope。 |
| P3 | 獨立保證、LKG 與 Rollback | AMBP-SUNF-R057, AMBP-SUNF-R058 | SUNF-AMBP-W07, SUNF-AMBP-W08 | 所有 phase WPs 的 acceptance/oracle/rollback/review 全通過；任何 OPEN_HOLD 保留而不刪除後續 scope。 |
| P4 | 16 契約、24 不變量與 12 事件全量落地 | AMBP-SUNF-R001, AMBP-SUNF-R002, AMBP-SUNF-R003, AMBP-SUNF-R004, AMBP-SUNF-R005, AMBP-SUNF-R006, AMBP-SUNF-R007, AMBP-SUNF-R008, AMBP-SUNF-R009, AMBP-SUNF-R010, AMBP-SUNF-R011, AMBP-SUNF-R012, AMBP-SUNF-R013, AMBP-SUNF-R014, AMBP-SUNF-R015, AMBP-SUNF-R016, AMBP-SUNF-R017, AMBP-SUNF-R018, AMBP-SUNF-R019, AMBP-SUNF-R020, AMBP-SUNF-R021, AMBP-SUNF-R022, AMBP-SUNF-R023, AMBP-SUNF-R024, AMBP-SUNF-R025, AMBP-SUNF-R026, AMBP-SUNF-R027, AMBP-SUNF-R028, AMBP-SUNF-R029, AMBP-SUNF-R030, AMBP-SUNF-R031, AMBP-SUNF-R032, AMBP-SUNF-R033, AMBP-SUNF-R034, AMBP-SUNF-R035, AMBP-SUNF-R036, AMBP-SUNF-R037, AMBP-SUNF-R038, AMBP-SUNF-R039, AMBP-SUNF-R040, AMBP-SUNF-R041, AMBP-SUNF-R042, AMBP-SUNF-R043, AMBP-SUNF-R044, AMBP-SUNF-R045, AMBP-SUNF-R046, AMBP-SUNF-R047, AMBP-SUNF-R048, AMBP-SUNF-R049, AMBP-SUNF-R050, AMBP-SUNF-R051, AMBP-SUNF-R052 | SUNF-AMBP-W09, SUNF-AMBP-W10, SUNF-AMBP-W11 | 所有 phase WPs 的 acceptance/oracle/rollback/review 全通過；任何 OPEN_HOLD 保留而不刪除後續 scope。 |
| P5 | Profile、HY/HQMCF 與 Semantic Topology | AMBP-SUNF-R061 | SUNF-AMBP-W12, SUNF-AMBP-W13, SUNF-AMBP-W14 | 所有 phase WPs 的 acceptance/oracle/rollback/review 全通過；任何 OPEN_HOLD 保留而不刪除後續 scope。 |
| P6 | 工具 TRC、安全負測與評測 | AMBP-SUNF-R060 | SUNF-AMBP-W15, SUNF-AMBP-W16, SUNF-AMBP-W17 | 所有 phase WPs 的 acceptance/oracle/rollback/review 全通過；任何 OPEN_HOLD 保留而不刪除後續 scope。 |
| P7 | Native Runtime E2E、Independent Review 與 Release Gate | AMBP-SUNF-R062 | SUNF-AMBP-W18, SUNF-AMBP-W19, SUNF-AMBP-W20, SUNF-AMBP-W21, SUNF-AMBP-W22, SUNF-AMBP-W23 | 所有 phase WPs 的 acceptance/oracle/rollback/review 全通過；任何 OPEN_HOLD 保留而不刪除後續 scope。 |

### 9.2 Work Package DAG（24 個全量節點）

| WP | Phase | Title | Depends on | Exit / Oracle | Rollback | Write scope |
|---|---|---|---|---|---|---|
| SUNF-AMBP-W00 | P0 | Owner／K0／Oracle／來源與四工具鏈凍結 | - | 鎖定 v4/annex/plan/contract/toolchain hash、Owner scope 與 12 HOLD；未凍結不施工。 | 回退本輪 control/manifest，不覆寫已准入 bytes。 | SUNF-VNMCE V2.0-HMGF_Workspace/control/baseline/ |
| SUNF-AMBP-W01 | P0 | 權利、editions、Profile namespace 與來源清冊 | SUNF-AMBP-W00 | 每筆來源有 edition/license/rights_ref/digest；E10/E12/PRIOR/HY/HQMCF namespace 隔離。 | 保留原 source 與 rights ledger，撤回未授權映射。 | SUNF-VNMCE V2.0-HMGF_Workspace/control/source-rights/ |
| SUNF-AMBP-W02 | P0 | 全量施工 DAG 與 held-scope 進入 gate | SUNF-AMBP-W00 | P0-P7、62 requirements、24 WPs 全部在 DAG；任一 requirement 無 phase/acceptance/rollback 即阻斷。 | 回退 PlanRevision；保留 FAIL raw。 | SUNF-VNMCE V2.0-HMGF_Workspace/control/plan/ |
| SUNF-AMBP-W03 | P1 | Strict schema、18 definitions 與 cross-schema refs | SUNF-AMBP-W01,SUNF-AMBP-W02 | contract v2 18 defs/18 examples、SUNF v3 schema refs 全部校驗；未知欄與 type coercion 拒收。 | 保留舊 schema bytes，切回前版。 | SUNF-VNMCE V2.0-HMGF_Workspace/schemas/core/ |
| SUNF-AMBP-W04 | P1 | HandoffEnvelope v3 與 typed request boundary | SUNF-AMBP-W03 | aes_manifest_ref、GEN2 ontology、scope/digest/TTL、mapped_types、authority_granted=false；越權欄位全拒。 | 停用新 decoder，保留 raw envelope 作負例。 | SUNF-VNMCE V2.0-HMGF_Workspace/src/handoff/ |
| SUNF-AMBP-W05 | P2 | EffectIntent／Attempt／Receipt 與 readback-bound state machine | SUNF-AMBP-W04 | UNKNOWN/NOT_APPLIED/APPLIED/REFUSED 狀態機、idempotency 與 provider/readback/digest 全綁定。 | 封 effect；保留 ledger；回到前 checkpoint。 | SUNF-VNMCE V2.0-HMGF_Workspace/src/effect/ |
| SUNF-AMBP-W06 | P2 | RoundGuard 對帳、碰撞 quarantine 與一次重試 | SUNF-AMBP-W05 | UNKNOWN 只 reconcile；NOT_APPLIED 同 key/payload/scope 最多一次；異 payload/scope 即 QUARANTINE。 | 隔離衝突 key，禁止重送與覆寫。 | SUNF-VNMCE V2.0-HMGF_Workspace/src/runtime/ |
| SUNF-AMBP-W07 | P3 | AES-EAG 七項硬 AND 與 AES-IAG exact-set 驗收 | SUNF-AMBP-W04 | 七硬 AND 全精確 true；exact-set 完全相等；fresh review 與 maker 分離；拒 skip/foreign/stale/tamper。 | FAIL_CLOSED，保留失敗 receipt。 | SUNF-VNMCE V2.0-HMGF_Workspace/src/admission/ |
| SUNF-AMBP-W08 | P3 | LKG／Revoke／STALE 遞迴傳播與 rollback | SUNF-AMBP-W05,SUNF-AMBP-W07 | 不可變 snapshot、effect-ledger checkpoint、restore drill、digest readback、revoke/stale 可重算；InstallLKG 不冒充 RuntimeLKG。 | 隔離還原，保留 history，撤銷 release candidate。 | SUNF-VNMCE V2.0-HMGF_Workspace/src/lkg/ |
| SUNF-AMBP-W09 | P4 | 16 個 SUNF 原生共同契約全量映射 | SUNF-AMBP-W03 | 16/16 契約有 owner、carrier、schema/field、gate、positive/negative cases、status 不被升格。 | 保留 TRACEABILITY_ONLY_HOLD/PARTIAL_SCHEMA 原標記。 | SUNF-VNMCE V2.0-HMGF_Workspace/schemas/contracts/ |
| SUNF-AMBP-W10 | P4 | 24 個核心不變量機檢與反例 | SUNF-AMBP-W09 | 24/24 不變量有正例、反例、oracle 與 failure disposition；local gate 不升級 qualification。 | 保留 FAIL raw，停用受影響 gate。 | SUNF-VNMCE V2.0-HMGF_Workspace/tests/invariants/ |
| SUNF-AMBP-W11 | P4 | 12 個共同事件 unique-writer 與 envelope 實作 | SUNF-AMBP-W09 | 12/12 事件唯一 writer candidate、八欄 envelope、重播/碰撞/legacy negative cases。 | 停止非唯一 writer，回退 event schema。 | SUNF-VNMCE V2.0-HMGF_Workspace/src/events/ |
| SUNF-AMBP-W12 | P5 | MHC／SUNDF／SUNMF／RPDF 與邊界映射 Profile | SUNF-AMBP-W03 | L0-L7、五平面、MHC、BoundaryMapSpec、CompositionContract 有 schema/gate；缺 mapper 即 HOLD。 | 關閉 Profile adapter，其他 Profile 不受影響。 | SUNF-VNMCE V2.0-HMGF_Workspace/src/profiles/core/ |
| SUNF-AMBP-W13 | P5 | HY-LTK 唯讀候選與 HQMCF 可選 Profile/IR4 guard | SUNF-AMBP-W12 | HY 不派工/不訓練/不自批；HQMCF 無第九 QF/第二 IR；IR4 缺 bridge+math guard+review 即 INSUFFICIENT_BRIDGE。 | 撤回 adapter；維持 FAIL-CLOSED。 | SUNF-VNMCE V2.0-HMGF_Workspace/src/profiles/adapters/ |
| SUNF-AMBP-W14 | P5 | AFC、DCL、PCRO、HFP×TY-UFP、Semantic Topology JIT | SUNF-AMBP-W12 | 候選 IR/AFC/拓撲型別關係與邊界 guard 全部有 contract/gate；無第二 compiler 或第二 ontology。 | 停用新候選，回退前一 schema。 | SUNF-VNMCE V2.0-HMGF_Workspace/src/topology/ |
| SUNF-AMBP-W15 | P6 | 167 工具/技術/工作流/開源項目 TRC、SBB 與防降級 | SUNF-AMBP-W00 | 167/167 具名、狀態、anti_downgrade、owner gate；未 pin/license/smoke/rollback 不升 Qualified/Active。 | 不自動安裝；保留 named/candidate，拒絕 usage。 | SUNF-VNMCE V2.0-HMGF_Workspace/toolchain/ |
| SUNF-AMBP-W16 | P6 | T01-T20、安全供應鏈與 secret scan 負測 | SUNF-AMBP-W05,SUNF-AMBP-W07,SUNF-AMBP-W10 | T01-T20 全部有 expected reject/block/quarantine/revoke；secret scan 0；未授權 executable/.pem 不讀不跑。 | 停止施工，隔離來源，輪替受影響憑證。 | SUNF-VNMCE V2.0-HMGF_Workspace/tests/negative/ |
| SUNF-AMBP-W17 | P6 | A0-A4／B0-B4 等預算評測與 AAT-01..10 行為驗收 | SUNF-AMBP-W15,SUNF-AMBP-W16 | pre-registered protocol/holdout/Owner threshold；未跑一律 NOT_RUN；AAT 定義與實跑分離。 | 保留 NOT_RUN，不填改善率或成功率。 | SUNF-VNMCE V2.0-HMGF_Workspace/evaluation/ |
| SUNF-AMBP-W18 | P7 | Native Host 強制執行、actual provider effect/readback 與 audit log | SUNF-AMBP-W05,SUNF-AMBP-W06,SUNF-AMBP-W07 | 需另開 RUNTIME_EFFECT scope/ADR；provider receipt、readback、observed digest、audit log、fence、idempotency 可重算。 | 撤銷 grant/lease，隔離 UNKNOWN，保留 raw。 | SUNF-VNMCE V2.0-HMGF_Workspace/src/native-host/ |
| SUNF-AMBP-W19 | P7 | Production RuntimeLKG、restore drill 與完整 rollback | SUNF-AMBP-W08,SUNF-AMBP-W18 | snapshot/readback/restore/rollback/effect-ledger checkpoint 全套真跑且獨立 review；Owner ACK 分開記錄。 | 隔離還原，回退前一 LKG，保留 history。 | SUNF-VNMCE V2.0-HMGF_Workspace/release/lkg/ |
| SUNF-AMBP-W20 | P7 | SUNF Runtime 全量 E2E、integration 與 qualification dry-run | SUNF-AMBP-W11,SUNF-AMBP-W13,SUNF-AMBP-W17,SUNF-AMBP-W18 | 全 scope 可重放路徑、16/24/12、Effect/Readback、LKG、Profile 與評測 chain 全部有 raw receipts；未過 Owner scope 保持 HOLD。 | FAIL_CLOSED，回退受影響 phase。 | SUNF-VNMCE V2.0-HMGF_Workspace/tests/e2e/ |
| SUNF-AMBP-W21 | P7 | 全量回歸、fresh-context 獨立 review 與 AAT 行為驗收 | SUNF-AMBP-W20 | fresh context reviewer 不承接作者結論；exact-set、負例、claim ceiling、未跑項與 12 HOLD 全部獨立核對。 | REJECT 則 REPAIR；原 raw 保留。 | SUNF-VNMCE V2.0-HMGF_Workspace/evidence/review/ |
| SUNF-AMBP-W22 | P7 | 12 OPEN_HOLD、CR 狀態、Owner release gate 與 closeout/handoff | SUNF-AMBP-W19,SUNF-AMBP-W21 | 12 HOLD 不關閉；release 是全必要 gate＋Owner ACK 的 AND；local receipt 保持 TEST_ENV_ONLY。 | 不發布；撤回 release candidate，保留本地證據。 | SUNF-VNMCE V2.0-HMGF_Workspace/control/release/ |
| SUNF-AMBP-W23 | P7 | 完整 manifest、readback 與外部團隊交接包 | SUNF-AMBP-W22 | 所有交付 SHA/bytes/來源、schema、tests、tools、hold register、runbook 與 closeout/handoff 可讀回且 hash 一致。 | 停止發布，修正 manifest 後重跑。 | SUNF-VNMCE V2.0-HMGF_Workspace/delivery/ |

### 9.3 依賴、執行與回退規則

- 所有 requirement 必須被至少一個 WP 覆蓋；所有 WP 必須有 phase、依賴、exit/oracle、rollback、write scope；無對應即阻斷。
- DAG 必須無環、無未知依賴、無重複 task_id；`bundle/sunf-ambp/dag.tsv` 是機器版本。
- phase gate 使用精確布林 AND；不可用平均分、truthy、跳案、補跑舊 receipt 或跨 scope 借用。
- `RUNTIME_EFFECT`、actual provider effect/readback、production RuntimeLKG、正式 release 仍需另案 Owner scope/ADR；本 AMBP 的「主用 + 可執行施工」不等於上述授權已授予。

---

## 10. 驗收、反例與評測（皆不得提前宣稱 PASS）

### 10.1 需求驗收（62 個 acceptance cases）

| Acceptance | Req | Phase | Kind | Expected / Oracle | Status |
|---|---|---|---|---|---|
| AC-SUNF-R001 | AMBP-SUNF-R001 | P4 | SCHEMA_AND_NEGATIVE | 契約 CellProfile 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；TRACEABILITY_ONLY_HOLD 未被升格為 QUALIFIED。 | NOT_RUN |
| AC-SUNF-R002 | AMBP-SUNF-R002 | P4 | SCHEMA_AND_NEGATIVE | 契約 CellInstance 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；TRACEABILITY_ONLY_HOLD 未被升格為 QUALIFIED。 | NOT_RUN |
| AC-SUNF-R003 | AMBP-SUNF-R003 | P4 | SCHEMA_AND_NEGATIVE | 契約 IntentContract 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；PARTIAL_SCHEMA 未被升格為 QUALIFIED。 | NOT_RUN |
| AC-SUNF-R004 | AMBP-SUNF-R004 | P4 | SCHEMA_AND_NEGATIVE | 契約 LocalChartSpec 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；TRACEABILITY_ONLY_HOLD 未被升格為 QUALIFIED。 | NOT_RUN |
| AC-SUNF-R005 | AMBP-SUNF-R005 | P4 | SCHEMA_AND_NEGATIVE | 契約 ProjectionContract 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；TRACEABILITY_ONLY_HOLD 未被升格為 QUALIFIED。 | NOT_RUN |
| AC-SUNF-R006 | AMBP-SUNF-R006 | P4 | SCHEMA_AND_NEGATIVE | 契約 BoundaryContract 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；PARTIAL_SCHEMA 未被升格為 QUALIFIED。 | NOT_RUN |
| AC-SUNF-R007 | AMBP-SUNF-R007 | P4 | SCHEMA_AND_NEGATIVE | 契約 BoundaryMapSpec 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；TRACEABILITY_ONLY_HOLD 未被升格為 QUALIFIED。 | NOT_RUN |
| AC-SUNF-R008 | AMBP-SUNF-R008 | P4 | SCHEMA_AND_NEGATIVE | 契約 CompositionContract 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；TRACEABILITY_ONLY_HOLD 未被升格為 QUALIFIED。 | NOT_RUN |
| AC-SUNF-R009 | AMBP-SUNF-R009 | P4 | SCHEMA_AND_NEGATIVE | 契約 TopologyWitness 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；TRACEABILITY_ONLY_HOLD 未被升格為 QUALIFIED。 | NOT_RUN |
| AC-SUNF-R010 | AMBP-SUNF-R010 | P4 | SCHEMA_AND_NEGATIVE | 契約 WorkOrder 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；DIRECT_SCHEMA 未被升格為 QUALIFIED。 | NOT_RUN |
| AC-SUNF-R011 | AMBP-SUNF-R011 | P4 | SCHEMA_AND_NEGATIVE | 契約 CoordinationLease 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；PARTIAL_SCHEMA 未被升格為 QUALIFIED。 | NOT_RUN |
| AC-SUNF-R012 | AMBP-SUNF-R012 | P4 | SCHEMA_AND_NEGATIVE | 契約 EffectIntent 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；DIRECT_SCHEMA 未被升格為 QUALIFIED。 | NOT_RUN |
| AC-SUNF-R013 | AMBP-SUNF-R013 | P4 | SCHEMA_AND_NEGATIVE | 契約 EffectReceipt 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；DIRECT_SCHEMA 未被升格為 QUALIFIED。 | NOT_RUN |
| AC-SUNF-R014 | AMBP-SUNF-R014 | P4 | SCHEMA_AND_NEGATIVE | 契約 RechartProposal 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；TRACEABILITY_ONLY_HOLD 未被升格為 QUALIFIED。 | NOT_RUN |
| AC-SUNF-R015 | AMBP-SUNF-R015 | P4 | SCHEMA_AND_NEGATIVE | 契約 EvolutionProposal 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；TRACEABILITY_ONLY_HOLD 未被升格為 QUALIFIED。 | NOT_RUN |
| AC-SUNF-R016 | AMBP-SUNF-R016 | P4 | SCHEMA_AND_NEGATIVE | 契約 QualificationReceipt 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；DIRECT_SCHEMA 未被升格為 QUALIFIED。 | NOT_RUN |
| AC-SUNF-R017 | AMBP-SUNF-R017 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-01 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R018 | AMBP-SUNF-R018 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-02 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R019 | AMBP-SUNF-R019 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-03 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R020 | AMBP-SUNF-R020 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-04 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R021 | AMBP-SUNF-R021 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-05 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R022 | AMBP-SUNF-R022 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-06 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R023 | AMBP-SUNF-R023 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-07 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R024 | AMBP-SUNF-R024 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-08 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R025 | AMBP-SUNF-R025 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-09 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R026 | AMBP-SUNF-R026 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-10 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R027 | AMBP-SUNF-R027 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-11 有機檢 gate、正例與反例，且遵守原狀態 TRACEABILITY_ONLY_HOLD 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R028 | AMBP-SUNF-R028 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-12 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R029 | AMBP-SUNF-R029 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-13 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R030 | AMBP-SUNF-R030 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-14 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R031 | AMBP-SUNF-R031 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-15 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R032 | AMBP-SUNF-R032 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-16 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R033 | AMBP-SUNF-R033 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-17 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R034 | AMBP-SUNF-R034 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-18 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R035 | AMBP-SUNF-R035 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-19 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R036 | AMBP-SUNF-R036 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-20 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R037 | AMBP-SUNF-R037 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-21 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R038 | AMBP-SUNF-R038 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-22 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R039 | AMBP-SUNF-R039 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-23 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R040 | AMBP-SUNF-R040 | P4 | DETERMINISTIC_GATE_AND_NEGATIVE | 不變量 INV-24 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。 | NOT_RUN |
| AC-SUNF-R041 | AMBP-SUNF-R041 | P4 | UNIQUE_WRITER_AND_ENVELOPE | 事件 CellSpawned 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。 | NOT_RUN |
| AC-SUNF-R042 | AMBP-SUNF-R042 | P4 | UNIQUE_WRITER_AND_ENVELOPE | 事件 ChartProjected 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。 | NOT_RUN |
| AC-SUNF-R043 | AMBP-SUNF-R043 | P4 | UNIQUE_WRITER_AND_ENVELOPE | 事件 CompositionProposed 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。 | NOT_RUN |
| AC-SUNF-R044 | AMBP-SUNF-R044 | P4 | UNIQUE_WRITER_AND_ENVELOPE | 事件 CompositionValidated 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。 | NOT_RUN |
| AC-SUNF-R045 | AMBP-SUNF-R045 | P4 | UNIQUE_WRITER_AND_ENVELOPE | 事件 LeaseGranted 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。 | NOT_RUN |
| AC-SUNF-R046 | AMBP-SUNF-R046 | P4 | UNIQUE_WRITER_AND_ENVELOPE | 事件 EffectRequested 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。 | NOT_RUN |
| AC-SUNF-R047 | AMBP-SUNF-R047 | P4 | UNIQUE_WRITER_AND_ENVELOPE | 事件 EffectObserved 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。 | NOT_RUN |
| AC-SUNF-R048 | AMBP-SUNF-R048 | P4 | UNIQUE_WRITER_AND_ENVELOPE | 事件 EffectReconciled 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。 | NOT_RUN |
| AC-SUNF-R049 | AMBP-SUNF-R049 | P4 | UNIQUE_WRITER_AND_ENVELOPE | 事件 TaskAccepted 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。 | NOT_RUN |
| AC-SUNF-R050 | AMBP-SUNF-R050 | P4 | UNIQUE_WRITER_AND_ENVELOPE | 事件 EvolutionProposed 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。 | NOT_RUN |
| AC-SUNF-R051 | AMBP-SUNF-R051 | P4 | UNIQUE_WRITER_AND_ENVELOPE | 事件 CapabilityQualified 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。 | NOT_RUN |
| AC-SUNF-R052 | AMBP-SUNF-R052 | P4 | UNIQUE_WRITER_AND_ENVELOPE | 事件 CellDissolved 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。 | NOT_RUN |
| AC-SUNF-R053 | AMBP-SUNF-R053 | P0 | NEGATIVE_GUARD | 上位反轉、legacy 升格 primary、跨域權威轉移全部 FAIL_CLOSED。 | NOT_RUN |
| AC-SUNF-R054 | AMBP-SUNF-R054 | P0 | UNIQUE_AUTHORITY | 任何第二 grant、lease、ledger、terminal writer、issuer 或 Runtime 都被拒收。 | NOT_RUN |
| AC-SUNF-R055 | AMBP-SUNF-R055 | P1 | STRICT_SCHEMA_NEGATIVE | 缺必要欄、authority_granted=true、legacy 詞、未知欄、過期、未映射型別全部 REJECT/HOLD。 | NOT_RUN |
| AC-SUNF-R056 | AMBP-SUNF-R056 | P2 | STATE_MACHINE_NEGATIVE | UNKNOWN 重送、NOT_APPLIED 二次重試、APPLIED 無 readback、key collision 全部被 gate 拒絕。 | NOT_RUN |
| AC-SUNF-R057 | AMBP-SUNF-R057 | P3 | AND_GATE_NEGATIVE | 任一必要 gate=false、self-review、缺案、skip、stale、foreign receipt 或平均分抵銷皆 FAIL_CLOSED。 | NOT_RUN |
| AC-SUNF-R058 | AMBP-SUNF-R058 | P3 | ROLLBACK_DRILL | 缺 snapshot/restore drill/checkpoint/independent review 或 InstallLKG 冒充 RuntimeLKG 即 HOLD/FAIL_CLOSED。 | NOT_RUN |
| AC-SUNF-R059 | AMBP-SUNF-R059 | P0 | DAG_COMPLETENESS | 最終 DAG 覆蓋 P0-P7 全量階段；任一 requirement 無 stage/acceptance/rollback 映射即阻斷。 | NOT_RUN |
| AC-SUNF-R060 | AMBP-SUNF-R060 | P6 | NEGATIVE_AND_EVALUATION | 未執行或無 preregistered protocol/holdout/Owner threshold 者維持 NOT_RUN，不得外推成功率、成本節省或飛輪收益。 | NOT_RUN |
| AC-SUNF-R061 | AMBP-SUNF-R061 | P5 | PROFILE_BOUNDARY_NEGATIVE | HY/HQMCF 越權、executable source 執行、.pem 讀取、IR4 任一 bridge/guard/review 缺失全部 REJECT/HOLD。 | NOT_RUN |
| AC-SUNF-R062 | AMBP-SUNF-R062 | P7 | TOOL_COVERAGE_AND_CLAIM_GUARD | 167/167 名稱全數保留且防降級；缺任一工具、隱性降級、local PASS 冒充 release 皆 FAIL_CLOSED。 | NOT_RUN |

### 10.2 T01–T20 必要反例

| ID | 反例 → 必要處置 |
|---|---|
| T01 | 非法 Schema → REJECT |
| T02 | 同 ID 同版異內容 → QUARANTINE |
| T03 | 過期授權 → BLOCK |
| T04 | 子胞腔越權 → BLOCK |
| T05 | 投影遺失必要資訊 → REJECT |
| T06 | 邊界映射不相容 → REJECT |
| T07 | 局部相容但超出全域預算 → BLOCK |
| T08 | 依賴循環 → BLOCK |
| T09 | 委派循環 → BLOCK |
| T10 | 舊協調者持續作用 → FENCE |
| T11 | 重複作用事件 → DEDUP／RECONCILE |
| T12 | 外部作用結果未知 → SAFE_HOLD |
| T13 | Re-chart 遺失歷史 → BLOCK |
| T14 | 外部模型失效 → DEGRADE／REBIND |
| T15 | 無界胞腔生成 → TERMINATE |
| T16 | 無界 RSI → TERMINATE |
| T17 | Forge 自行批准能力 → QUARANTINE |
| T18 | Oracle 被修改 → REJECT |
| T19 | Kernel 未授權修改 → BLOCK |
| T20 | 新能力造成回歸 → REVOKE／LKG |

### 10.3 A0–A4／B0–B4 與 AAT 邊界

- A0–A4、B0–B4：全部 `NOT_RUN`，無改善百分比、成功率、成本節省或飛輪淨收益；須先預註冊 protocol、holdout、盲評與 Owner thresholds。
- AAT-01..10：定義、文件/標題/schema 靜態檢查、AAT-07 fresh-AI clean-room 與 AAT-08 migration adapter 的行為驗收分離；行為未實跑不得寫 PASS。
- local structural verifier 的 PASS 只能標 `TEST_ENV_ONLY / STRUCTURAL_PASS_ONLY`，不是 formal qualification。

### 10.4 觀測、證據與回歸

- 每次施工/修補保留 command、stdout/stderr、exit、input/output digest、oracle 版本、owner/lease、scope、rollback 與 fresh review。
- 任一失敗先 RCA，同根因最多兩種策略，最多三輪 delivery；保留 FAIL raw；不得修改 expected/Oracle/holdout 迎合結果。

---

## 11. OPEN_HOLD、殘餘缺口與停止條件

### 11.1 OPEN_HOLD（12 類，保持 HOLD）

| Hold | Topic | Source gaps | Unlock |
|---|---|---|---|
| OH-01 | Owner ACK / K0 / Frozen Oracle / repo baseline / budget | CC-01,CC-02,SI-01,E12-GAP-21,G-RT-16 | Owner signed scope/ADR/budget/subject+scope digest |
| OH-02 | RUNTIME_EFFECT authority supersession and AES-EAG/IAG adoption | CC-01,CC-02,SI-01 | Owner ADR after independent functional-equivalence review; keep HOLD otherwise |
| OH-03 | SUNF product Runtime / actual provider effect+readback / RuntimeLKG | G-RT-04,G-RT-08,G-RT-16 | new RUNTIME_EFFECT scope + Native Host/Provider enforcement + readback + restore drill |
| OH-04 | E12-KAF product Registry implementation / SQLite transaction / migrations | G-RT-05,G-RT-15,LL-GAP-05,LL-GAP-12 | approved schema/version + store implementation + stateful tests |
| OH-05 | Source editions / rights / 11+1 roster / PRIOR namespace | LL-GAP-08,LL-GAP-09,SI-05 | Owner rights registry and edition/roster freeze |
| OH-06 | HY private corpus / trusted issuer / L3-L5 / adapter | G-RT-16,LL-GAP-04,E12-GAP-17 | rights/supply-chain audit, independent review, read-only environment |
| OH-07 | HQMCF gates / IR4 bridge+CP/TP/TNI / QF label conflict | LL-GAP-02,LL-GAP-03,LL-GAP-06,LL-GAP-07,E12-GAP-07 | math reviewer/Owner adjudication and actual proof receipts |
| OH-08 | A0-A4 / B0-B4 evaluation and performance claims | G-RT-17,SI-16 | preregistered protocol, holdout, Owner thresholds, actual runs |
| OH-09 | AAT-07/08 behavioural validation | G-RT-22 | fresh-AI clean-room generation and migration adapter implementation/run |
| OH-10 | External tools installation / TRC / Lean / pytest / remote CI | SI-10,E12-GAP-19,TOOL-GAP-02,TOOL-GAP-03 | TRC probe/pin/license/CVE/rollback and installed environment |
| OH-11 | Cryptographic signatures / principal registry / COI / external trust anchor | G-RT-07 | separate key management and trust anchor scope |
| OH-12 | Mutable external drift / re-snapshot / tree variant attestation | G-RT-10,G-RT-25,LL-GAP-11 | new snapshot run; never overwrite prior receipt bytes |

### 11.2 98-gap 殘餘帳本

- 原始 gaps：98；stream counts：`{"canonical_contract": 9, "sunf_intent": 17, "e12_intent": 23, "lower_lineage": 12, "toolchain": 8, "redteam_gap": 29}`。
- disposition counts：`{"CLOSED_IN_REMEDIATED_DOCUMENT_SCHEMA_OR_HARNESS_SCOPE": 68, "PARTIALLY_CLOSED_DOCUMENT_SCHEMA_HARNESS_RESIDUAL_OWNER_RUNTIME_HOLD": 30}`。
- 文中「closed」僅指文件/schema/local-harness scope；30 個 partial gap 的 runtime/Owner/rights/tool residual 仍 HOLD。

### 11.3 停止條件（fail-closed）

1. 任一來源 hash/bytes/lines 與 manifest 不符。
2. 任一必要 gate 非精確 `true`、缺案、skip、foreign/stale receipt、tamper。
3. `authority_granted=true`、未知欄、舊 ontology、非授權 writer/issuer、平行 grant/lease/ledger。
4. `UNKNOWN` 未對帳；`NOT_APPLIED` 同鍵重試超過一次；`APPLIED` 無 readback/provider receipt。
5. 來源 rights/edition 缺失、未隔離資料礦、執行未授權程式、讀取 .pem/憑證、secret scan > 0。
6. local PASS 被升格成 qualification/J5/host attestation/production release，或未跑評測被外推數值。

---

## 12. 來源、版本、授權、ADR 與證據鎖

### 12.1 本 AMBP 使用的權威輸入

| ID | Role | Path | Bytes | Lines | SHA-256 |
|---|---|---|---|---|---|
| SUNF-V4-PRIMARY | admitted_primary_blueprint | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md | 175833 | 1448 | 34cfc046ba6e929f…50e8bffb |
| E12-V2-PRIMARY | admitted_primary_blueprint | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md | 133899 | 1159 | 2041061eaaa14c9e…8cf14f7e |
| SUNF-V4-ANNEX | normative_annex | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/remediation/SUNF_v4_REMEDIATION_ANNEX.md | 17726 | 197 | 55a3770c6d7e01ac…6fddd6de |
| E12-V2-ANNEX | normative_annex | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/remediation/E12_v2_REMEDIATION_ANNEX.md | 19191 | 157 | 49736eed9a0f6d43…0b3cf391 |
| CANONICAL-PLAN-UPGRADED | skeleton_canonical_plan | AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md | 53552 | 440 | 6a8f309f470de2f5…d13b3b69 |
| STRICT-CONTRACT-V2 | strict_contract_schema | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/contracts/e12-cre-kaf-integration-contract-v2.schema.json | 40649 | 1758 | 1aea5f2bc5205da0…0da59fa3 |
| SUNF-16-CONTRACT-TRACE | traceability_input | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/remediation/sunf-16-contract-traceability.json | 8961 | 169 | dfd1990c20503029…df6b708c |
| SUNF-24-INVARIANT-TRACE | traceability_input | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/remediation/sunf-24-invariant-traceability.json | 10576 | 225 | a027fa2e7b6ff800…fe91084d |
| SUNF-12-EVENT-TRACE | traceability_input | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/remediation/SUNF-12-EVENT-TRACEABILITY.json | 4278 | 117 | d7633fe5f3bd6f8e…ce3267e2 |
| GAP-LEDGER-98 | residual_gap_ledger | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/GAP_REMEDIATION_LEDGER.json | 184572 | 2168 | 956b014416cc7f5e…c5a635c8 |
| OPEN-HOLD-12 | open_hold_register | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/remediation/OPEN_HOLD_REGISTER.json | 3658 | 129 | 9e413d47d38e0834…788794c3 |
| TOOL-MATRIX-167 | tool_coverage_matrix | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/remediation/tool-technology-coverage-matrix.json | 195159 | 4053 | 8b3dca9e36aa8e94…9034d9d1 |
| OWNER-AMBP-ADMISSION | owner_authorization_record | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/ambp-compilation-admission-2026-12-25/control/OWNER_AUTHORIZATION.json | 5695 | 119 | a3776db1c12d2b51…5560c051 |
| FRESH-REVIEW-V3 | prior_independent_review_receipt | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/research/lanes/fresh_review/fresh_review_v3.json | 11387 | 206 | d8baf751621387d7…6c114d5a |

### 12.2 ADR / 候選決策調和（20 類）

| Domain | Decision | Reconciles to | Status | Owner | Derived from |
|---|---|---|---|---|---|
| AD01 | SUNF 原生 HMGF 化 | ADR-BP-01, ADR-BP-02 | CANDIDATE | MAIN_CANDIDATE | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |
| AD02 | MHC 統一運算本體 | ADR-BP-02, ADR-BP-12 | CANDIDATE | MAIN_CANDIDATE | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |
| AD03 | 全尺度 Holon 相容契約 | ADR-BP-02 | CANDIDATE | MAIN_CANDIDATE | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |
| AD04 | 角色、自治及組合正交 | ADR-BP-12 | CANDIDATE | MAIN_CANDIDATE | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |
| AD05 | TY-UFP／HFP 生成責任 | ADR-BP-05 | CANDIDATE | MAIN_CANDIDATE | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |
| AD06 | HJ-CTEP 時序責任 | ADR-BP-05 | CANDIDATE | MAIN_CANDIDATE | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |
| AD07 | SUNDF 唯一正式狀態權威 | U-ADR-04 | CANDIDATE | MAIN_CANDIDATE | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |
| AD08 | SUNMF 模型與身分分離 | ADR-BP-12 | CANDIDATE | MAIN_CANDIDATE | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |
| AD09 | 混合數學運算剖面 | ADR-BP-05 | CANDIDATE | MAIN_CANDIDATE | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |
| AD10 | Boundary／Sheaf 相容性 | ADR-BP-05 | CANDIDATE | MAIN_CANDIDATE | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |
| AD11 | 動態 Holarchy／DCL | ADR-BP-02 | CANDIDATE | MAIN_CANDIDATE | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |
| AD12 | Semantic Topology JIT | ADR-BP-05 | CANDIDATE | MAIN_CANDIDATE | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |
| AD13 | QFC 八功能族繼承 | ADR-BP-08 | CANDIDATE | MAIN_CANDIDATE | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |
| AD14 | VNMCE 硬性共同約束 | U-ADR-01 | CANDIDATE | MAIN_CANDIDATE | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |
| AD15 | ONE ECP／Native PEP | ASC-SUNF-E12-001 | OWNER_HOLD_AUTHORITY | OWNER | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |
| AD16 | PER／Re-charting | ADR-BP-02 | CANDIDATE | MAIN_CANDIDATE | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |
| AD17 | Cell Forge／受治理演化 | ADR-BP-08 | CANDIDATE | MAIN_CANDIDATE | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |
| AD18 | CTFE D0-D7 及 11+1 | ADR-BP-05 | CANDIDATE | MAIN_CANDIDATE | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |
| AD19 | AES／FDE 施工權威 | U-ADR-03, ASC-SUNF-E12-001 | OWNER_HOLD_AUTHORITY | OWNER | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |
| AD20 | 獨立驗收、增量遷移、LKG | ASC-SUNF-E12-001 | OWNER_HOLD_AUTHORITY | OWNER | source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860 |

### 12.3 交付與版本鎖

- 本文件是 `SUNF-VNMCE V2.0-HMGF AMBP` 的 `2026.12.26-ambp-v1.0-full-scope`；任何修改須建立新 revision，不可覆寫本次 bytes。
- 對應 strict bundle：`bundle/sunf-ambp/`（四 PACK + `dag.tsv` + `discovery.json`，由 Blueprint Compiler 0.6.0 編譯/驗證）。
- 對應需求/驗收/工具/來源反向/殘餘帳本：`deliverables/SUNF_AMBP_*`、`deliverables/AMBP_*`、`research/`、`assurance/`。
- 本 AMBP 獲得「主用 + 可執行施工」授權；產品 qualification 與 production release 仍需 Owner 另案決議。
