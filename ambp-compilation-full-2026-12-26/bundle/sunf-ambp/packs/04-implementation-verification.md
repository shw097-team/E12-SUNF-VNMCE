# PACK04 · 施工、驗收與交付（sunf-vnmce-v2-hmgf-ambp-20261226）

## 切片 DAG（投影原生 tasks.md，不另立清單）

| 任務 | 依賴 | 退出 |
|---|---|---|
| SUNF-AMBP-W00 |  | 鎖定 v4/annex/plan/contract/toolchain hash、Owner scope 與 12 HOLD；未凍結不施工。 |
| SUNF-AMBP-W01 | SUNF-AMBP-W00 | 每筆來源有 edition/license/rights_ref/digest；E10/E12/PRIOR/HY/HQMCF namespace 隔離。 |
| SUNF-AMBP-W02 | SUNF-AMBP-W00 | P0-P7、62 requirements、24 WPs 全部在 DAG；任一 requirement 無 phase/acceptance/rollback 即阻斷。 |
| SUNF-AMBP-W03 | SUNF-AMBP-W01,SUNF-AMBP-W02 | contract v2 18 defs/18 examples、SUNF v3 schema refs 全部校驗；未知欄與 type coercion 拒收。 |
| SUNF-AMBP-W04 | SUNF-AMBP-W03 | aes_manifest_ref、GEN2 ontology、scope/digest/TTL、mapped_types、authority_granted=false；越權欄位全拒。 |
| SUNF-AMBP-W05 | SUNF-AMBP-W04 | UNKNOWN/NOT_APPLIED/APPLIED/REFUSED 狀態機、idempotency 與 provider/readback/digest 全綁定。 |
| SUNF-AMBP-W06 | SUNF-AMBP-W05 | UNKNOWN 只 reconcile；NOT_APPLIED 同 key/payload/scope 最多一次；異 payload/scope 即 QUARANTINE。 |
| SUNF-AMBP-W07 | SUNF-AMBP-W04 | 七硬 AND 全精確 true；exact-set 完全相等；fresh review 與 maker 分離；拒 skip/foreign/stale/tamper。 |
| SUNF-AMBP-W08 | SUNF-AMBP-W05,SUNF-AMBP-W07 | 不可變 snapshot、effect-ledger checkpoint、restore drill、digest readback、revoke/stale 可重算；InstallLKG 不冒充 RuntimeLKG。 |
| SUNF-AMBP-W09 | SUNF-AMBP-W03 | 16/16 契約有 owner、carrier、schema/field、gate、positive/negative cases、status 不被升格。 |
| SUNF-AMBP-W10 | SUNF-AMBP-W09 | 24/24 不變量有正例、反例、oracle 與 failure disposition；local gate 不升級 qualification。 |
| SUNF-AMBP-W11 | SUNF-AMBP-W09 | 12/12 事件唯一 writer candidate、八欄 envelope、重播/碰撞/legacy negative cases。 |
| SUNF-AMBP-W12 | SUNF-AMBP-W03 | L0-L7、五平面、MHC、BoundaryMapSpec、CompositionContract 有 schema/gate；缺 mapper 即 HOLD。 |
| SUNF-AMBP-W13 | SUNF-AMBP-W12 | HY 不派工/不訓練/不自批；HQMCF 無第九 QF/第二 IR；IR4 缺 bridge+math guard+review 即 INSUFFICIENT_BRIDGE。 |
| SUNF-AMBP-W14 | SUNF-AMBP-W12 | 候選 IR/AFC/拓撲型別關係與邊界 guard 全部有 contract/gate；無第二 compiler 或第二 ontology。 |
| SUNF-AMBP-W15 | SUNF-AMBP-W00 | 167/167 具名、狀態、anti_downgrade、owner gate；未 pin/license/smoke/rollback 不升 Qualified/Active。 |
| SUNF-AMBP-W16 | SUNF-AMBP-W05,SUNF-AMBP-W07,SUNF-AMBP-W10 | T01-T20 全部有 expected reject/block/quarantine/revoke；secret scan 0；未授權 executable/.pem 不讀不跑。 |
| SUNF-AMBP-W17 | SUNF-AMBP-W15,SUNF-AMBP-W16 | pre-registered protocol/holdout/Owner threshold；未跑一律 NOT_RUN；AAT 定義與實跑分離。 |
| SUNF-AMBP-W18 | SUNF-AMBP-W05,SUNF-AMBP-W06,SUNF-AMBP-W07 | 需另開 RUNTIME_EFFECT scope/ADR；provider receipt、readback、observed digest、audit log、fence、idempotency 可重算。 |
| SUNF-AMBP-W19 | SUNF-AMBP-W08,SUNF-AMBP-W18 | snapshot/readback/restore/rollback/effect-ledger checkpoint 全套真跑且獨立 review；Owner ACK 分開記錄。 |
| SUNF-AMBP-W20 | SUNF-AMBP-W11,SUNF-AMBP-W13,SUNF-AMBP-W17,SUNF-AMBP-W18 | 全 scope 可重放路徑、16/24/12、Effect/Readback、LKG、Profile 與評測 chain 全部有 raw receipts；未過 Owner scope 保持 HOLD。 |
| SUNF-AMBP-W21 | SUNF-AMBP-W20 | fresh context reviewer 不承接作者結論；exact-set、負例、claim ceiling、未跑項與 12 HOLD 全部獨立核對。 |
| SUNF-AMBP-W22 | SUNF-AMBP-W19,SUNF-AMBP-W21 | 12 HOLD 不關閉；release 是全必要 gate＋Owner ACK 的 AND；local receipt 保持 TEST_ENV_ONLY。 |
| SUNF-AMBP-W23 | SUNF-AMBP-W22 | 所有交付 SHA/bytes/來源、schema、tests、tools、hold register、runbook 與 closeout/handoff 可讀回且 hash 一致。 |

## 驗收

- `AC-SUNF-R001`：契約 CellProfile 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；TRACEABILITY_ONLY_HOLD 未被升格為 QUALIFIED。
- `AC-SUNF-R002`：契約 CellInstance 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；TRACEABILITY_ONLY_HOLD 未被升格為 QUALIFIED。
- `AC-SUNF-R003`：契約 IntentContract 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；PARTIAL_SCHEMA 未被升格為 QUALIFIED。
- `AC-SUNF-R004`：契約 LocalChartSpec 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；TRACEABILITY_ONLY_HOLD 未被升格為 QUALIFIED。
- `AC-SUNF-R005`：契約 ProjectionContract 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；TRACEABILITY_ONLY_HOLD 未被升格為 QUALIFIED。
- `AC-SUNF-R006`：契約 BoundaryContract 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；PARTIAL_SCHEMA 未被升格為 QUALIFIED。
- `AC-SUNF-R007`：契約 BoundaryMapSpec 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；TRACEABILITY_ONLY_HOLD 未被升格為 QUALIFIED。
- `AC-SUNF-R008`：契約 CompositionContract 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；TRACEABILITY_ONLY_HOLD 未被升格為 QUALIFIED。
- `AC-SUNF-R009`：契約 TopologyWitness 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；TRACEABILITY_ONLY_HOLD 未被升格為 QUALIFIED。
- `AC-SUNF-R010`：契約 WorkOrder 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；DIRECT_SCHEMA 未被升格為 QUALIFIED。
- `AC-SUNF-R011`：契約 CoordinationLease 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；PARTIAL_SCHEMA 未被升格為 QUALIFIED。
- `AC-SUNF-R012`：契約 EffectIntent 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；DIRECT_SCHEMA 未被升格為 QUALIFIED。
- `AC-SUNF-R013`：契約 EffectReceipt 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；DIRECT_SCHEMA 未被升格為 QUALIFIED。
- `AC-SUNF-R014`：契約 RechartProposal 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；TRACEABILITY_ONLY_HOLD 未被升格為 QUALIFIED。
- `AC-SUNF-R015`：契約 EvolutionProposal 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；TRACEABILITY_ONLY_HOLD 未被升格為 QUALIFIED。
- `AC-SUNF-R016`：契約 QualificationReceipt 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；DIRECT_SCHEMA 未被升格為 QUALIFIED。
- `AC-SUNF-R017`：不變量 INV-01 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R018`：不變量 INV-02 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R019`：不變量 INV-03 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R020`：不變量 INV-04 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R021`：不變量 INV-05 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R022`：不變量 INV-06 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R023`：不變量 INV-07 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R024`：不變量 INV-08 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R025`：不變量 INV-09 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R026`：不變量 INV-10 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R027`：不變量 INV-11 有機檢 gate、正例與反例，且遵守原狀態 TRACEABILITY_ONLY_HOLD 的 claim ceiling。
- `AC-SUNF-R028`：不變量 INV-12 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R029`：不變量 INV-13 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R030`：不變量 INV-14 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R031`：不變量 INV-15 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R032`：不變量 INV-16 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R033`：不變量 INV-17 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R034`：不變量 INV-18 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R035`：不變量 INV-19 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R036`：不變量 INV-20 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R037`：不變量 INV-21 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R038`：不變量 INV-22 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R039`：不變量 INV-23 有機檢 gate、正例與反例，且遵守原狀態 PARTIAL_LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R040`：不變量 INV-24 有機檢 gate、正例與反例，且遵守原狀態 LOCAL_GATE 的 claim ceiling。
- `AC-SUNF-R041`：事件 CellSpawned 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。
- `AC-SUNF-R042`：事件 ChartProjected 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。
- `AC-SUNF-R043`：事件 CompositionProposed 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。
- `AC-SUNF-R044`：事件 CompositionValidated 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。
- `AC-SUNF-R045`：事件 LeaseGranted 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。
- `AC-SUNF-R046`：事件 EffectRequested 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。
- `AC-SUNF-R047`：事件 EffectObserved 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。
- `AC-SUNF-R048`：事件 EffectReconciled 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。
- `AC-SUNF-R049`：事件 TaskAccepted 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。
- `AC-SUNF-R050`：事件 EvolutionProposed 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。
- `AC-SUNF-R051`：事件 CapabilityQualified 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。
- `AC-SUNF-R052`：事件 CellDissolved 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。
- `AC-SUNF-R053`：上位反轉、legacy 升格 primary、跨域權威轉移全部 FAIL_CLOSED。
- `AC-SUNF-R054`：任何第二 grant、lease、ledger、terminal writer、issuer 或 Runtime 都被拒收。
- `AC-SUNF-R055`：缺必要欄、authority_granted=true、legacy 詞、未知欄、過期、未映射型別全部 REJECT/HOLD。
- `AC-SUNF-R056`：UNKNOWN 重送、NOT_APPLIED 二次重試、APPLIED 無 readback、key collision 全部被 gate 拒絕。
- `AC-SUNF-R057`：任一必要 gate=false、self-review、缺案、skip、stale、foreign receipt 或平均分抵銷皆 FAIL_CLOSED。
- `AC-SUNF-R058`：缺 snapshot/restore drill/checkpoint/independent review 或 InstallLKG 冒充 RuntimeLKG 即 HOLD/FAIL_CLOSED。
- `AC-SUNF-R059`：最終 DAG 覆蓋 P0-P7 全量階段；任一 requirement 無 stage/acceptance/rollback 映射即阻斷。
- `AC-SUNF-R060`：未執行或無 preregistered protocol/holdout/Owner threshold 者維持 NOT_RUN，不得外推成功率、成本節省或飛輪收益。
- `AC-SUNF-R061`：HY/HQMCF 越權、executable source 執行、.pem 讀取、IR4 任一 bridge/guard/review 缺失全部 REJECT/HOLD。
- `AC-SUNF-R062`：167/167 名稱全數保留且防降級；缺任一工具、隱性降級、local PASS 冒充 release 皆 FAIL_CLOSED。
