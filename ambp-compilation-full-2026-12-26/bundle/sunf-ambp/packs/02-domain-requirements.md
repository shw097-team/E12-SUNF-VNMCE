# PACK02 · 領域與需求索引（sunf-vnmce-v2-hmgf-ambp-20261226）

本檔只索引唯一 OpenSpec delta；不另立行為規格。

- AMBP-SUNF-R001 — 契約 CellProfile 必須由 SUNF-VNMCE/MHC 承載；native carrier=CellProfile native contract (candidate, not implemented)；schema/field=HandoffEnvelope.mapped_types[CellProfile]; profile_ref/capability_refs/boundary_ref；gate=Handoff mapped-types gate + AAT-03 authority-map gate；不得把 TRACEABILITY_ONLY_HOLD 宣稱為已實作。
- AMBP-SUNF-R002 — 契約 CellInstance 必須由 SUNF-VNMCE/Native Habitat 承載；native carrier=CellInstance lifecycle record (candidate)；schema/field=HandoffEnvelope.records[] -> EffectIntent.scope; WorkOrder refs；gate=Lifecycle/lease/effect admission gate；不得把 TRACEABILITY_ONLY_HOLD 宣稱為已實作。
- AMBP-SUNF-R003 — 契約 IntentContract 必須由 SUNF-VNMCE/Owner scope 承載；native carrier=IntentContract native contract (candidate)；schema/field=HandoffEnvelope.work_order_ref, scope_ref, scope_digest, open_crs；gate=scope/digest/TTL gate；不得把 PARTIAL_SCHEMA 宣稱為已實作。
- AMBP-SUNF-R004 — 契約 LocalChartSpec 必須由 SUNF-VNMCE/SUNDF 承載；native carrier=LocalChartSpec (candidate)；schema/field=Projection/loss fields in SUNF native schema (not yet)；gate=Projection-loss safety gate；不得把 TRACEABILITY_ONLY_HOLD 宣稱為已實作。
- AMBP-SUNF-R005 — 契約 ProjectionContract 必須由 SUNF-VNMCE/SUNDF 承載；native carrier=ProjectionContract (candidate)；schema/field=HandoffEnvelope.mapped_types[ProjectionContract]；gate=Mapped type + information-loss gate；不得把 TRACEABILITY_ONLY_HOLD 宣稱為已實作。
- AMBP-SUNF-R006 — 契約 BoundaryContract 必須由 SUNF-VNMCE/AES-EAG boundary 承載；native carrier=BoundaryContract + AES scope/grant boundary；schema/field=EffectIntent.scope, grant_ref, lease_ref, fencing_token；gate=AES/Effect scope/fence gate；不得把 PARTIAL_SCHEMA 宣稱為已實作。
- AMBP-SUNF-R007 — 契約 BoundaryMapSpec 必須由 SUNF-VNMCE/HMGF 承載；native carrier=BoundaryMapSpec (candidate)；schema/field=HandoffEnvelope.mapped_types[BoundaryMapSpec]；gate=Explicit mapper required; missing -> HOLD；不得把 TRACEABILITY_ONLY_HOLD 宣稱為已實作。
- AMBP-SUNF-R008 — 契約 CompositionContract 必須由 SUNF-VNMCE/HMGF & Semantic Topology JIT 承載；native carrier=CompositionContract (candidate)；schema/field=TopologyWitness/Composition refs in Handoff.records[]；gate=Joint feasibility / composition gate；不得把 TRACEABILITY_ONLY_HOLD 宣稱為已實作。
- AMBP-SUNF-R009 — 契約 TopologyWitness 必須由 SUNF-VNMCE/Semantic Topology JIT 承載；native carrier=TopologyWitness (candidate)；schema/field=HandoffEnvelope.evidence_refs[]; WorkPackage witness refs；gate=Witness-required-for-composition gate；不得把 TRACEABILITY_ONLY_HOLD 宣稱為已實作。
- AMBP-SUNF-R010 — 契約 WorkOrder 必須由 Owner/AES-EAG -> SUNF 承載；native carrier=WorkOrder (SUNF) + AES DispatchTicket/ExecutionGrant；schema/field=HandoffEnvelope.work_order_ref; WorkPackage.id；gate=WorkOrder + current Plan/Grant gate；不得把 DIRECT_SCHEMA 宣稱為已實作。
- AMBP-SUNF-R011 — 契約 CoordinationLease 必須由 AES Execution Admission (AES-EAG) 承載；native carrier=AES ExecutionGrant + LaneLease + fencing_token; SUNF domain projection；schema/field=EffectIntent.grant_ref, lease_ref, fencing_token；gate=verify-grant / lease / fence gate；不得把 PARTIAL_SCHEMA 宣稱為已實作。
- AMBP-SUNF-R012 — 契約 EffectIntent 必須由 AES RoundGuard / Native Host 承載；native carrier=EffectIntent v3/v2 strict schema；schema/field=EffectReceipt.intent_ref; mission_id/effect_id/attempt_id/idempotency/payload/scope digest；gate=admit_effect / EffectReceipt v2 gate；不得把 DIRECT_SCHEMA 宣稱為已實作。
- AMBP-SUNF-R013 — 契約 EffectReceipt 必須由 AES RoundGuard / Native Host Provider 承載；native carrier=EffectReceipt v3 (SUNF) / v2 (E12 remediation)；schema/field=provider_receipt_ref + readback_ref/digest/time + reconcile_evidence_ref；gate=EffectReceipt v2 gate + reconcile_effect；不得把 DIRECT_SCHEMA 宣稱為已實作。
- AMBP-SUNF-R014 — 契約 RechartProposal 必須由 SUNF-VNMCE/Local Bounded Recovery 承載；native carrier=RechartProposal (candidate)；schema/field=EvolutionProposal / WorkPackage rollback_refs (candidate)；gate=History preservation + UNKNOWN reconcile gate；不得把 TRACEABILITY_ONLY_HOLD 宣稱為已實作。
- AMBP-SUNF-R015 — 契約 EvolutionProposal 必須由 SUNF-VNMCE/Cell Forge & OE 承載；native carrier=EvolutionProposal (candidate)；schema/field=WorkPackage candidate + LKG/rollback gate；gate=Independent evaluation / version / rollback gate；不得把 TRACEABILITY_ONLY_HOLD 宣稱為已實作。
- AMBP-SUNF-R016 — 契約 QualificationReceipt 必須由 AES Independent Assurance (AES-IAG) + Owner 承載；native carrier=QualificationReceipt v3 strict schema；schema/field=GateReceipt/QualificationReceipt subject/scope/exact-set/signature_ref；gate=Independent qualification gate + Release AND；不得把 DIRECT_SCHEMA 宣稱為已實作。
- AMBP-SUNF-R017 — 不變量 INV-01「身分不等於模型」必須由 SUNF-VNMCE/MHC + AES ontology gate 強制；gate=AuthorityBinding + LegacyAliasBinding gate；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R018 — 不變量 INV-02「表示不等於外部事實」必須由 SUNF-VNMCE/SUNDF + CKRS evidence 強制；gate=SourceSpan/Evidence axes + manifest recompute；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R019 — 不變量 INV-03「局部狀態不等於全域狀態」必須由 SUNF-VNMCE/SUNDF + E12-KAF scope 強制；gate=Scope/global feasibility gate; stale closure；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R020 — 不變量 INV-04「能力不等於權限」必須由 AES-EAG + Owner 強制；gate=Handoff authority_granted=false + verify-grant；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R021 — 不變量 INV-05「資格不等於授權」必須由 AES-IAG + Owner 強制；gate=QualificationReceipt + release gate; KAF authority false；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R022 — 不變量 INV-06「合作不產生隱含權限」必須由 SUNF-VNMCE/HMGF + AES boundary 強制；gate=No parallel_authority; scope cover gate；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R023 — 不變量 INV-07「子 Cell 委派權限不得超越母體」必須由 AES-EAG / CoordinationLease 強制；gate=scope containment + parent lease/fence gate；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R024 — 不變量 INV-08「動態協調者不等於根權威」必須由 AES / Owner 強制；gate=Single authority map; no second ECP/TQAEP；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R025 — 不變量 INV-09「軟邊界不得直接提交正式作用」必須由 AES-EAG + Native Host 強制；gate=EffectIntent/AES admission hard AND；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R026 — 不變量 INV-10「同一正式記錄不得存在未調和的競爭權威」必須由 AES / SUNDF / E12-KAF 強制；gate=Single-writer + collision quarantine + legacy parallel reject；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R027 — 不變量 INV-11「局部相容不等於共同可行」必須由 SUNF-VNMCE/Composition & HMGF 強制；gate=Handoff mapped types/TopologyWitness requirement；原 traceability status=TRACEABILITY_ONLY_HOLD，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R028 — 不變量 INV-12「一致性不等於事實正確」必須由 AES-CKRS / evidence challenge 強制；gate=Four-axis evidence + challenge trigger；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R029 — 不變量 INV-13「預測不等於實際效果」必須由 AES RoundGuard / Native Host Provider 強制；gate=EffectReceipt APPLIED readback triple；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R030 — 不變量 INV-14「預測風險不等於已確認根因」必須由 AES-CKRS / RCA 強制；gate=Evidence axes + RCA hypothesis isolation；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R031 — 不變量 INV-15「未知外部效果必須先對帳」必須由 AES RoundGuard 強制；gate=reconcile_effect UNKNOWN -> SAFE_HOLD / reconcile-only；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R032 — 不變量 INV-16「任務成功不等於能力合格」必須由 AES-IAG / PA assure 強制；gate=Qualification vs task receipt separation；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R033 — 不變量 INV-17「能力合格不等於架構合格」必須由 Owner/AES final gate + SUNF architecture gate 強制；gate=Release AND including architecture review；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R034 — 不變量 INV-18「RSI 不得自行驗收」必須由 AES-IAG + independent reviewer 強制；gate=Self-issued/self-review rejection；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R035 — 不變量 INV-19「不得自行修改 Frozen Oracle」必須由 Owner / AES oracle digest binding 強制；gate=Oracle digest in GateReceipt + no mutation path；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R036 — 不變量 INV-20「遞迴生成及回饋必須有界」必須由 AES Bounded Recovery + E12/SUNF DAG 強制；gate=DAG acyclicity + retry budget <=1；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R037 — 不變量 INV-21「Re-charting 不得遺失作用歷史」必須由 SUNF-VNMCE/LKG + AES RoundGuard 強制；gate=LKGManifest requires effect_ledger_ref/preserved_history_ref；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R038 — 不變量 INV-22「失效資格必須傳播、撤銷或降級」必須由 E12-KAF + AES plan revision 強制；gate=stale closure + revoke_ref/validity gate；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R039 — 不變量 INV-23「正式演化必須具備版本及回退」必須由 AES delivery + SUNF LKG + KAF append-only 強制；gate=Revision monotonic + parent digest + rollback refs；原 traceability status=PARTIAL_LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R040 — 不變量 INV-24「研究假說不得直接升格為物理事實」必須由 Owner / CKRS claim ceiling 強制；gate=Maturity/claim ceiling gate + A0–A4 NOT_RUN；原 traceability status=LOCAL_GATE，不得把 local gate 當 runtime qualification。
- AMBP-SUNF-R041 — 事件 CellSpawned 必須由 Native Habitat 為唯一 writer candidate（CELL-HABITAT）；責任=生命周期/資源；最小欄位=scope/resource/lifecycle；狀態=CANDIDATE，authority-bearing 部分在 Owner ADR 前維持 HOLD。
- AMBP-SUNF-R042 — 事件 ChartProjected 必須由 SUNDF 為唯一 writer candidate（SUNDF）；責任=投影；最小欄位=projection/information loss；狀態=CANDIDATE，authority-bearing 部分在 Owner ADR 前維持 HOLD。
- AMBP-SUNF-R043 — 事件 CompositionProposed 必須由 Semantic Topology JIT 為唯一 writer candidate（ST-JIT）；責任=候選；最小欄位=no authority；狀態=CANDIDATE，authority-bearing 部分在 Owner ADR 前維持 HOLD。
- AMBP-SUNF-R044 — 事件 CompositionValidated 必須由 SUNF/HMGF joint feasibility 為唯一 writer candidate（HMGF-JOINT）；責任=共同可行；最小欄位=TopologyWitness；狀態=CANDIDATE，authority-bearing 部分在 Owner ADR 前維持 HOLD。
- AMBP-SUNF-R045 — 事件 LeaseGranted 必須由 AES Execution Admission (AES-EAG) candidate／OWNER_HOLD 為唯一 writer candidate（AES-EAG）；責任=AES orchestrator single writer；最小欄位=lease/scope/fence + TEST_ENV_ONLY；狀態=CANDIDATE_OWNER_HOLD，authority-bearing 部分在 Owner ADR 前維持 HOLD。
- AMBP-SUNF-R046 — 事件 EffectRequested 必須由 MHC/RPEP + AES RoundGuard 為唯一 writer candidate（AES-RG）；責任=AES RoundGuard；最小欄位=effect intent/admission；狀態=CANDIDATE，authority-bearing 部分在 Owner ADR 前維持 HOLD。
- AMBP-SUNF-R047 — 事件 EffectObserved 必須由 Provider/Native Host 為唯一 writer candidate（PROVIDER）；責任=provider readback；最小欄位=actual readback triple；狀態=CANDIDATE，authority-bearing 部分在 Owner ADR 前維持 HOLD。
- AMBP-SUNF-R048 — 事件 EffectReconciled 必須由 AES RoundGuard + SUNDF projection 為唯一 writer candidate（AES-RG）；責任=AES RoundGuard；最小欄位=UNKNOWN reconcile only；狀態=CANDIDATE，authority-bearing 部分在 Owner ADR 前維持 HOLD。
- AMBP-SUNF-R049 — 事件 TaskAccepted 必須由 AES Independent Assurance (AES-IAG) candidate／OWNER_HOLD 為唯一 writer candidate（AES-IAG）；責任=only from verify_accept；最小欄位=RRR/ABAR/FSAR/exact-set；狀態=CANDIDATE_OWNER_HOLD，authority-bearing 部分在 Owner ADR 前維持 HOLD。
- AMBP-SUNF-R050 — 事件 EvolutionProposed 必須由 SREM/MAKER 為唯一 writer candidate（SUNF-EVOLUTION）；責任=candidate only；最小欄位=no self-approval；狀態=CANDIDATE，authority-bearing 部分在 Owner ADR 前維持 HOLD。
- AMBP-SUNF-R051 — 事件 CapabilityQualified 必須由 AES-IAG + Owner 為唯一 writer candidate（AES-IAG）；責任=Owner qualification；最小欄位=independent receipt/scope/expiry；狀態=CANDIDATE_OWNER_HOLD，authority-bearing 部分在 Owner ADR 前維持 HOLD。
- AMBP-SUNF-R052 — 事件 CellDissolved 必須由 Native Habitat 為唯一 writer candidate（CELL-HABITAT）；責任=effect/resources settled；最小欄位=history preserved；狀態=CANDIDATE，authority-bearing 部分在 Owner ADR 前維持 HOLD。
- AMBP-SUNF-R053 — 上位順位與權威域分離：SUNF-VNMCE V2.0-HMGF ＞ E12-CRE V2.0／E12-KAF ＞ 12-EDD×HY-LTK×SUNF ＞ 12-EDD 字典 ＞ 道德經思想 ＞ HQMCF-QFC V7.0-MCF；排序只解文件法位，不混同 Owner、AES 控制、SUNF Runtime 與資料權利。
- AMBP-SUNF-R054 — 責任邊界：只有一個 Runtime─SUNF-VNMCE；AES 功能承接 ECP/TQAEP 作為唯一工程控制與保證核心，不建立第二 Runtime／ECP／TQAEP；E12-KAF 是單一知識 Registry。
- AMBP-SUNF-R055 — HandoffEnvelope v3：必須綁 aes_manifest_ref、ontology_version=GEN2_ONTOLOGY_V3、scope/digest/version/TTL/mapped_types、authority_granted=false；不得夾帶 grant/lease 或未知欄位。
- AMBP-SUNF-R056 — Effect 安全：EffectIntent→EffectAttemptRecord→EffectReceipt；UNKNOWN 只對帳不重送，NOT_APPLIED 同 key/payload/scope 最多一次重試，APPLIED 必備 provider receipt/readback/observed digest；同鍵異 payload/scope 即 QUARANTINE。
- AMBP-SUNF-R057 — 執行准入與獨立保證：AES-EAG 七項硬 AND、AES-IAG exact-set、RRR/ABAR/FSAR、reviewer context ≠ maker、非自審、verify_accept(MISSION) 與 final gate；四軸證據不得平均抵銷。
- AMBP-SUNF-R058 — LKG／Revoke／STALE／Rollback：不可變快照、digest/reference 綁定、revoke/stale 遞迴傳播、rollback 前封 effect 與記 ledger/history、隔離還原、重算 digest、readback、獨立 review；PA InstallLKG 不等於 SUNF RuntimeLKG。
- AMBP-SUNF-R059 — 三種 DAG 與 JIT 邊界：CKRS O0–O8 研究 DAG、FO spawn/DAG construction、Loop runtime map 不得混算；施工 DAG 必須完整全量，M3 垂直切片只是早期驗證里程碑而非最終範圍縮減。
- AMBP-SUNF-R060 — 評測與反例：A0–A4／B0–B4 未跑前一律 NOT_RUN 且不得填改善率；T01–T20 必要反例與 AAT-01..10 之定義、執行、結果分離。
- AMBP-SUNF-R061 — 安全、權利、供應鏈與 Profile 邊界：資料礦、教程、HY-LTK 與工作區視為資料且預設不執行；HY-LTK 只讀候選，HQMCF 只可選 Profile/domain guard，IR4 缺 approved bridge＋math guard＋independent review 即 INSUFFICIENT_BRIDGE。
- AMBP-SUNF-R062 — 工具與 claim ceiling：全 167 個具名工具、技術、工作流、開源項目/架構構件保留名稱、責任、狀態與防降級處置；TRC/SBB 未完成者不得稱 Qualified/Active；所有本地收據限 TEST_ENV_ONLY，正式 release 是所有必要 gate＋Owner ACK 的 AND。

## Requirement projections

- `req-catalog` ← `PRJ-01` [ADOPT] 所有已提取 requirements 全量進入 PACK02 與 PACK04。
- `phase-dag` ← `PRJ-02` [ADOPT] 全量 P0-P7 階段映射進 DAG；M3 只作驗證里程碑。
- `holds-and-claims` ← `PRJ-03` [HOLD] 12 OPEN_HOLD、未跑驗收與產品 release 邊界保留，不自動關閉。

## 領域概念

- **SUNF-VNMCE V2.0-HMGF**：唯一目標產品 Runtime 與領域語義權威
- **AES-EAG / AES-IAG**：唯一工程准入與獨立保證核心；非第二 Runtime
- **RoundGuard**：effect 狀態機、對帳與 readback 邊界，不是 provider 本身
- **HandoffEnvelope v3**：typed read-only request；authority_granted=false
- **LKG**：不可變良好快照；區分 InstallLKG 與 product RuntimeLKG
- **MHC**：共同運算契約集合，不是新角色框架
- **16/24/12**：16 共同契約、24 核心不變量、12 共同事件
- **TEST_ENV_ONLY**：本地結構/測試收據的 claim ceiling
