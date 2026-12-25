# E12-CRE × E12-KAF 上位契約承接研究報告｜SUNF-VNMCE V2.0-HMGF

> 研究 lane：`sunf_upper`（唯讀來源；僅寫入本 lane）
> 日期：2026-12-25（Asia/Taipei）
> 定位：提供新「E12-CRE × E12-KAF 工程整合藍圖」可直接承接與嵌入的上位契約章節。本報告不是產品 Runtime、正式 qualification、Owner ACK 或 release。

## 0. 來源、方法與判讀邊界

本報告只依三份授權來源做交叉核對，未讀取憑證、未連外、未修改來源或其他檔案。三份來源的角色如下：

| 代號 | 絕對路徑 | 行數／bytes | SHA-256（前 16 碼） | 在本報告的法位 |
|---|---|---:|---|---|
| S | `C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\source\SUNF-VNMCE V2.0-HMGF_討論.md` | 15,118／649,485 | `bc726a01830c97e4` | 最高位研究討論原稿；其 2026-12-23 最終回應（S:13191–15118）是 V2.0-HMGF 主要設計來源。 |
| B | `C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24\deliverables\SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` | 1,062／123,372 | `4e5cd76c89603343` | 現行上位工程整合藍圖 v3；優先承接其責任、Handoff、Effect、准入、LKG 與 claim ceiling。 |
| J | `C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24\deliverables\contracts\sunf-hmgf-contract-v3.schema.json` | 1,314／31,908 | `2352070ae417e8b5` | v3 嚴格候選 schema；13 個 top-level definitions，只作結構驗證。 |

判讀原則：

1. **上位不等於授權。** B:38 明言「六層只用於裁決從屬；不表示 SUNF 可取代 AES 工程域或 Owner 權力。」本報告因此把「文件法位」與「權威域」一直欄位化，不把任何角色排成可以越權指揮的單線權力鏈。
2. **候選不是實作。** B:16 的閱讀契約已界定文中 MUST 是「本候選方案擬議的硬性契約」；未實作即 `NOT_RUN`，缺證即 `MISSING／HOLD`。J:5 也明言「Structural validation only; no authority/qualification/release is granted.」
3. **歷史版本只作 lineage。** S 是歷輪研究討論全文；其末段 S:15009 明列十六契約、四十八 AFC、二十四不變量、十六 WP、九階段與二十 ADR Domain 全屬候選設計，尚未取得 Owner 正式批准。報告引用舊輪時不上溯為現行 primary ontology。
4. **v3 的修正優先。** S:13515–13519 曾使用 `ONE ECP`、`ONE TQAEP`；B:18、B:228–318 已把這些名稱降為 AES Execution Admission／Independent Assurance 的 legacy functional aliases，並禁止第二控制面、第二 effect ledger、第二 acceptance writer。新藍圖必須採 v3 修正。

## 1. 必須遵循的六層上位裁決與權威域分離

### 1.1 E12-CRE × E12-KAF 新藍圖應明文化的權威視圖

「Owner/GENIE > AES／工程控制 > CKRS > E12-EDD/CTFE > KAF > SUNF Runtime」應寫成**責任域與授權邊界**，不是誰可任意命令誰的業務層級。其可嵌入表述如下：

| 序位／權威域 | 唯一主要責任 | 可以產出 | 明確不可做 | 主要證據 |
|---:|---|---|---|---|
| 1. Owner／GENIE | 意圖、範圍、預算、權利、K0、Frozen Oracle、最終升格 | Owner ACK、版本升格、release decision 的人類授權 | 不得被 AI 自評、CI 綠燈、schema PASS、local harness 取代 | B:243、B:269–272；S:14585–14587 |
| 2. AES／工程控制 | 唯一可執行控制與獨立保證核心：Activation、Plan、Grant、Lease、Ticket、RoundGuard、RRR/ABAR/FSAR、verify_accept、final_gate、LKG 與交付 | 執行准入、唯一 effect ledger、唯一 Mission terminal、release gates | 不代替 Owner；不直接執行業務 effect；不因 legacy 名重建第二 ECP/TQAEP | B:24、B:232–238、B:269–296；S:14654–14669 |
| 3. AES-CKRS | 唯一研究與證據服務：Brief、DAG、EvidenceClaim、反證、report audit、manifest | 帶 locator 的研究與證據 | 不授予作用權、不升格 ACTIVE/QUALIFIED、不簽 Terminal | B:24、B:274 |
| 4. 12-EDD／E12-CTFE | 單一領域語義與能力編譯候選：11+1 Profile、D0–D7、IR0–IR4、AFC/Navigator 候選 | 候選解碼、候選能力契約與代碼資產 | 不建第二 compiler/IR/Runtime；候選不直接作用；不簽 qualification | B:24、B:275、B:720–726；S:14311–14371 |
| 5. E12-KAF | 唯一知識與工程資產 Registry：單一 envelope、五 facet、typed lineage、append-only、stale/revoke | Registry 記錄、可重建投影索引、lineage/stale 傳播 | 不簽授權或資格、不成第二研究／控制權威、不成第二 Registry、不覆寫 canonical digest | B:276、B:316、B:645–691、B:1001 |
| 6. SUNF-VNMCE V2.0-HMGF Runtime | 唯一產品域 Runtime 語義／正式狀態責任域：MHC/Cell/Holon、SUNDF/SUNMF、RPDF/QSRF、Semantic Topology JIT、效果承接 | 域狀態、typed projection、實際作用端接合、readback、域 LKG 投影 | 不另立第二 ECP/TQAEP、不繞過 AES、不自行核發 grant/lease/acceptance、不以 legacy Agent/Harness/Loop 為 primary ontology | B:24、B:278–296；S:15039–15047 |

**重要限制（不可過度宣稱）：** B:38 與 B:70–73 的 `AuthorityBinding.rank` 只支撐「六層文件從屬／rank 1–6」的抽象，B 並未把上述六個角色逐字排成同一條 `>` 序列。上表是為了 E12-CRE × E12-KAF 新藍圖而對 B:24、B:267–318 的**權威域正規化**；寫入新藍圖時應註明「工程整理，非法位逐字引文」，並仍然以 B 的第 4–8 章五個上位契約為準。

### 1.2 六層法位的硬規則

- 文件優先序不得改寫為跨域授權；Owner ACK 未綁 `subject_digest+scope_digest` 不得進 release（B:551–553）。
- AES 是工程 Build 控制責任，SUNF 是運行控制責任；兩者透過 typed contract 連動，不互取代（S:14654–14669）。
- `ENGINEERING_BUILD` 與 `RUNTIME_EFFECT` 分帳、分 grant、分 TTL、分 evidence、分 acceptance；工程 FSAR PASS 不得自動升格產品 qualification（B:296）。
- legacy `ONE ECP／Native PEP`、`ONE TQAEP` 只能出現在 Appendix B、adapter 或歷史證據，不得生成第二 grant、effect ledger 或 terminal writer（B:238、B:1048–1060）。

## 2. 唯一 Runtime 與共同運算本體

### 2.1 正式名稱與邊界

唯一產品域 Runtime 的名稱是 **SUNF-VNMCE V2.0-HMGF（Holonic Manifold Native Architecture）**，不是舊 `SWOF/SWNF`、不是獨立的 HMGF 外掛、也不是 HQMCF/HY-LTK 各自 Runtime。S:15043 的定義由五個共同要素構成：VNMCE 元規律與價值治理、SUNF 原生運算織構、HMGF 跨尺度生成與組合架構、MHC 共同運算契約、HQMCF-QFC 可選正逆向因果能力；並由 12-EDD、E12-CTFE、HY-LTK、AES 構成受治理工具鏈。B:24、B:278 進一步把它限定成 Owner 授權域內唯一產品域語義／正式狀態責任域。

L0–L7 與五個正交平面是這種責任分離的表達（S:13469–13541；B:139–154）：L0 VNMCE 不得被 Profile、AES Grant 或模型分數改寫；L1 是 SUNDF/SUNMF/World/Capability state；L2 是 HQCD×HQMCF-QFC、RPDF×QSRF、VAGF×MGC；L3 是 MHC Native Runtime；L4 是 Semantic Topology JIT／Dynamic Holarchy；L5 是 Native Effect Boundary；L6 是 readback 與獨立保證；L7 是受治理演化與不可變 LKG。

### 2.2 MHC／Cell／Holon／HMGF

- **MHC** 是共同運算契約族，不是「所有 Cell 都完整自治」的強制模板；必要時純函數 Cell 可不具持久記憶或獨立規劃器（S:13551–13573）。
- **Cell** 是運算單元；**Holon** 是自治合作整體；Agent、Sub-Agent、Team、Swarm 只是角色／組織視圖，不是 primary authority（S:13267–13268；B:206–209、B:1052）。
- **HMGF** 橫跨 L0–L7，是跨尺度生成與組合架構，不是掛在 L3/L4 的單一外掛（S:13529–13541）。
- Holarchy 的關係必須 typed：`contains` 有界無循環、`delegates` 權限遞減、`depends_on` 為 DAG、`grants` 是權威譜系、`feeds_back` 有界（S:13715–13726）。動態協調租約（DCL）只是暫態 scope 與 fencing，不是永久中央 Agent（S:13728–13749）。

### 2.3 SUNDF／SUNMF／RPDF／QSRF 與 QFC/QF01–08

| 論文／構件 | 必須承接的責任 | 不准越界 | 證據 |
|---|---|---|---|
| SUNDF | 正式狀態、版本、來源、作用歷史與 canonical projection；區分 Canonical/Local/Candidate/Predicted/Observed/Reconciled/Historical | 「唯一事實來源」是唯一邏輯權威與提交契約，不等於單一資料庫或世界真相 | S:13956–13974；B:144 |
| SUNMF | 認知能力聯邦：LOCAL/EXTERNAL/PEER/COMPOSE/INTERNALIZE/DEFER/REJECT；模型切換不改 Cell 身分、不自動移轉授權 | 不是第二 Runtime、不是授權來源 | S:13976–13990；B:144 |
| RPDF／RPF／RPS／RPD | 關係、勢態、狀態轉移與動態調節；HMGF 不得取代 RPDF，只提供組合對象、邊界結構與局部狀態形式 | 不得成為新的物理定理、中央 Harness 或第二 ECP | S:14018–14030；B:185–188、B:747–772 |
| QSRF | 局部相容、能力耦合與聯合求解；與 RPDF/VAGF/MGC 共同支撐共同可行性 | 不得自行授予准入或將局部相容冒充全域可行 | S:14026；B:185–188、B:656、B:788 |
| QFC／QF01–08 | QF01 任務關係解構、QF02 正向效果預測、QF03 耦合與共同組合、QF04 飛輪／資源／能力演化、QF05 候選／Adaptive Cover、QF06 控制／約束／干預、QF07 觀測／重建／效果證據、QF08 逆向目標／前置條件／RCA | 八功能族共用狀態與契約，不是八個永久 Agent、八個中央控制器、第九 QF、第七 Kernel 或第二 IR | S:13884–13897；B:45、B:733 |

補充：`資格外≠授權` 且 `授權≠已接受`（S:13994–14016）。任何能力導航、QFC 求解、探索或 RPDF 共有契約，都只能產生候選或證據，不能自行生成權限。

## 3. 五個上位工程契約章節：Handoff、Effect、Assurance、LKG

### 3.1 Handoff（AES canonical binding adapter）

新藍圖必須把 Handoff 寫成**嚴格 typed request**，不是授權憑證。`HandoffEnvelope` v3 要求 22 個欄位（J:156–331），核心包含 `schema_version=3`、`kind=HandoffEnvelope`、`from_domain/to_domain`、`work_order_ref`、`aes_manifest_ref`、`subject_digest`、`scope_ref/scope_digest`、`contract_versions[]`、`ontology_version=GEN2_ONTOLOGY_V3`、`mapped_types[]`、`records[]`、`inputs[]/outputs[]`、`evidence_refs[]`、`open_crs[]`、`requested_authority∈{NONE,READ_ONLY,ENGINEERING_BUILD,RUNTIME_EFFECT}`、`authority_granted=false` 與 TTL。

硬規則：
- 必帶 `aes_manifest_ref`，缺或 digest 不合為 `MISSING_AES_BINDING→REJECT/HOLD`（B:340、B:387）。
- `authority_granted` schema 固定 `false`；欄位帶 `true` 或夾 grant/lease/parallel authority 旗標即 `REJECT + DUPLICATE_AUTHORITY`（J:319–321；B:351、B:389）。
- 只允許 `GEN2_ONTOLOGY_V3`；以 Agent/Harness/Loop 作 primary/authority 即 `LEGACY_PRIMARY_ONTOLOGY_REJECTED`（J:260–261；B:329、B:563）。
- 接收端必須按 mapper 產生本地 typed projection；缺 mapper、mapped type、effect/readback 映射即 HOLD（B:359–393）。
- body 只是資料；任何 `RUNTIME_EFFECT` 請求仍須另經 AES `verify-grant`／effect admission，無效即 DENY 零效果（B:367、B:390）。

### 3.2 Effect / Readback / Reconcile

- `EffectIntent` 先持久化再作用，帶穩定 `effect_id`、分離 `attempt_id`、`idempotency_key`、`handoff_ref`、`aes_manifest_ref`、`grant_ref`、`lease_ref`、`fencing_token`、payload/scope digest、`receiver_id`、`requested_effect`、`scope{scope_id,targets,may_effect}`、`attempt∈{1,2}`（J:332–450；B:403–405）。
- `EffectAttemptRecord` 記錄 `IN_FLIGHT/APPLIED/UNKNOWN/NOT_APPLIED/RETRY_EXHAUSTED`、`retry_count≤1`、`evidence_ref`、UTC `updated_at`（J:451–510）。
- `EffectReceipt` 必須帶 mission/effect/attempt 三鍵、idempotency、intent/grant/aes_effect/provider receipt refs、observed outcome/digest、readback ref/digest/time 與 reconcile evidence/time（J:511–640；B:407–411）。
- `APPLIED` 必須有真 readback（綁 provider/intent/payload/scope），缺一即 `SAFE_HOLD`；`UNKNOWN` 只停止重試並先 reconcile；`NOT_APPLIED` 僅一次同 key/同 payload/同 scope 重試；同 key 異 payload 或 scope 即 QUARANTINE；補償是新 `effect_id` 並保留歷史（B:457–464）。

### 3.3 Execution Admission、Independent Assurance、Qualification、Release Decision

AES canonical admission 為硬 AND：`ActivationACTIVE ∧ GoalBindingValid ∧ CurrentPlanRevisionAndDigest ∧ DispatchTicketIssued ∧ ExecutionGrantACTIVE ∧ LeaseACTIVE ∧ FencingTokenMatch ∧ ScopeAndWriteScopeCovered ∧ SubjectGoalOracleMatch ∧ FreshAndUnexpired ∧ ResourceAvailable ∧ InvariantValid ∧ PA/SUNF domain adapter recognized`；任一 false 即 DENY／FAIL_CLOSED（B:417–435）。S:14552–14564 另給原生效用准入七項 AND，兩者在藍圖上應明示為「原生效用公式」與「AES 可執行控制公式」的映射，不得寫成兩套 authority。

獨立保證必須：
- 使用 RRR／ABAR／FSAR 分離 review profile；reviewer context ≠ maker context、`read_only/no_repair/no_terminal`（B:504–510、B:531）。
- 只有 `orchestrator.verify_accept(MISSION)` 可寫唯一 Mission `ACCEPTED`（B:494–501、B:507–510；S:14544）。
- `GateReceipt` 要綁 subject/plan/oracle/scope digest、author/reviewer/maker/issuer、reviewer authority、checker version、signature ref、status、exact cases、expected cases manifest、空 skipped_cases/blocking_findings 與 TTL（J:641–788；B:527–533）。
- `QualificationReceipt` 要另綁 `aes_verify_accept_ref`、`pa_assure_ref`、`expected_cases_manifest_ref`；`QUALIFIED` 仍須獨立 issuer、exact set、未過期、無 skipped、signature（J:789–914；B:533）。
- `ReleaseDecision` 的六必要 gate 全為 `passed=true` 且綁 receipt：`AES-EXECUTION-GRANT`、`AES-EFFECT-RECONCILE`、`AES-FSAR-INDEPENDENT`、`AES-VERIFY-ACCEPT-MISSION`、`PA-ASS-SURE-EXACT-SET`、`AES-LKG-ROLLBACK`；`owner_ack.confirmed=true` 且綁同 `subject_digest+scope_digest`，`local_only_marker` 不得使 local PASS 升格（J:915–1020；B:535–553）。

### 3.4 LKG、Revoke、STALE、Rollback

- `LKGManifest` v3 20 欄位，含 subject/scope digest、snapshot/manifest digest、version pointer、AES release pin/delivery manifest ref、install readback、restore tested/readback/digest/time、rollback receipt、effect ledger、preserved history、status∈{LKG,CANDIDATE,HOLD,REVOKED}（J:1021–1138；B:574）。
- LKG 是 Owner／AES release authority 控制的不可變 accepted baseline，SUNF 只能投影相同 digest，無第二回滾權（B:572）。
- 升格 LKG 必須走完整 verify_accept、Owner ACK、blocking CR 清零、immutable snapshot、PA delivery install→readback→rollback→reinstall，以及 CAS/fencing 原子切換；任一步缺即 HOLD（B:581–585）。
- 撤銷／改版沿 typed edges：`EvidenceClaim→DecodingRecord→AfcAsset→test/qualification→handoff→acceptance` 遞迴 STALE；AES plan 變更同日撤 tickets/grants/leases，舊 applied effects 與 UNKNOWN 保留（B:602–608）。
- 衍生視圖（Wiki/FTS/圖/DuckDB/QMD）輸入 digest 變即 stale；重建不得改變 canonical digest（B:606）。
- 現況：PA `delivery_v1` 有 local install/readback/rollback 收據；**SUNF production RuntimeLKG、restore drill、provider actual readback、Owner ACK 尚未成立**（B:610–616、B:961–983）。

## 4. 16 共同契約、24 不變量與 v3 schema 的真相

### 4.1 十六契約不是十六個服務

S:14425–14448 列出 16 種共同契約，要求在既有 Schema Registry 擴充，不新增第二資料權威：`CellProfile`、`CellInstance`、`IntentContract`、`LocalChartSpec`、`ProjectionContract`、`BoundaryContract`、`BoundaryMapSpec`、`CompositionContract`、`TopologyWitness`、`WorkOrder`、`CoordinationLease`、`EffectIntent`、`EffectReceipt`、`RechartProposal`、`EvolutionProposal`、`QualificationReceipt`。B:622–643 原樣承接，並規定所有契約共用 Record Envelope、revision、source、dependency、digest、status 與 append-only 規則（B:685–691）。

### 4.2 二十四不變量

S:14523–14550 與 B:645–662 的 24 項固定為：INV-01 身分≠模型、02 表示≠外部事實、03 局部狀態≠全域、04 能力≠權限、05 佛緣資格≠授權、06 合作不產生隱含權限、07 子胞腔不越母體、08 協調者≠根權威、09 軟邊界不得提交正式作用、10 同一正式記錄不得存未調和競爭權威、11 局部相容≠共同可行、12 一致性≠事實正確、13 預測≠實際效果、14 預測風險≠已確認根因、15 未知外部效果先對帳、16 任務成功≠能力合格、17 能力合格≠架構合格、18 RSI 不得自行驗收、19 不改 Frozen Oracle、20 遞迴生成／回饋有界、21 Re-charting 不遺失歷史、22 失效資格須傳播撤銷降級、23 正式演化有版本與回退、24 研究假說不得直接升格物理事實。全部是硬 gate，不能平均抵銷（B:662）。

### 4.3 13 schema definitions 不是 16 契約已全量落地

J 的頂層 `oneOf` 僅 13 個 definitions：`AuthorityBinding`、`LegacyAliasBinding`、`HandoffEnvelope`、`EffectIntent`、`EffectAttemptRecord`、`EffectReceipt`、`GateReceipt`、`QualificationReceipt`、`ReleaseDecision`、`LKGManifest`、`WorkPackage`、`EvaluationArm`、`SourceDisposition`（J:6–45、J:47–1313）。因此：
- 16 是**共同語義契約清單**；13 是**v3 JSON Schema 已機讀化的物件子集**，不是一對一。`CellProfile` 等領域契約仍需另依 Profile／Registry schema 承接。
- B:979 的 `CR-BP-09` 明言正式 schema／16 契約 exact version 尚未凍結；B:983 的 `CR-BP-13` 也指出 EffectReceipt/readback 與現行 RoundGuard 欄位仍屬 additive migration。
- J:5 明示只做結構驗證；尤其 J 未見跨欄位的 `if/then` 規則，不能把「schema 解碼成功」寫成業務 gate 通過。新藍圖應把 B:455–464、B:531–551 與第 24 篇反例同步寫成獨立 deterministic verifier／AES-IAG 必測條件。

## 5. E12-KAF × SUNF 的介面邊界

### 5.1 單一 Registry，不是第二控制平面

E12-KAF 的唯一責任是知識與工程資產 Registry，提供單一 envelope、五 facet、typed lineage、append-only、stale/revoke；**不簽發權限或資格，不成第二研究／控制權威**（B:276）。五 facet 為 Knowledge、Algorithm、Function、Code、Data；Wiki、FTS、圖、DuckDB、QMD 只是可重建衍生物，輸入 digest 變即 stale，重建不得改 canonical digest（B:685–691）。Record Envelope 至少有 `stable_id`、`kind`、`profile`、`revision`、`parent_digest`、`content_digest`、`scope_ref`、`status`、`source_refs[]`、`typed_dependencies[]`、`rights_ref`、`valid_from/valid_to`、`access_scope`、`qualification_ref`、`revoke_ref`、`created_at`、`created_by`、`observation_time`（B:685）。同一 `stable_id+revision` 不同 digest 即 QUARANTINE（B:687）。

### 5.2 建議正式介面流

```text
Owner / GENIE
  → AES（唯一 grant/control/assurance）
      → AES-CKRS（EvidenceClaim / counterevidence / locator）
          → 12-EDD / E12-CTFE（候選解碼 / IR / AFC candidate；不授予權限）
              → E12-KAF（唯一 Registry：append-only、typed lineage、stale/revoke）
                  → PA-ASES/FDE（exact-set、manifest、受權施工、readback）
                      → AESIntegrationEvidenceManifest + HandoffEnvelope v3（typed projection；authority_granted=false）
                          → SUNF mapper / domain adapter（只投影；RUNTIME_EFFECT 仍須 AES verify-grant）
                              → SUNF Runtime / Native Host / Provider actual effect + readback
                                  → AES RoundGuard reconcile + AES-IAG verify_accept
                                      → LKG / ReleaseDecision（Owner ACK）
```

硬邊界：
- KAF 記錄可帶 `qualification_ref`／`revoke_ref`／`status`，但欄位只是引流；KAF 自己不得簽發 qualification、grant 或 terminal（B:276、B:685）。
- KAF→PA-ASES 只傳四 PACK refs、契約版本、manifest digest 與 AES canonical binding；PA 重算 members/digest，不簽效果權（B:378）。
- PA-ASES／AES manifest→SUNF 只做 `WorkOrder`／`IntentContract`／grant/effect/review/acceptance refs／readback plan／open CR 的 typed projection；**不建第二 ECP/TQAEP**；runtime 作用仍走 AES canonical grant／effect admission／Native Host 或已授權 adapter（B:379）。
- 不可另建第二排程器、第二 Registry、第二 Runtime、第二 ECP、第二 TQAEP；不可把 AES engineering grant 直接當 RUNTIME_EFFECT permit（B:1001）。
- 跨域唯一允許的 legacy alias 在 Appendix B／adapter／history；不得把 legacy 名做成 gate id、schema definition、issuer authority 或 from/to domain（B:1050–1060）。

## 6. 可直接嵌入新藍圖的章節骨架

建議在 E12-CRE × E12-KAF 新藍圖中新增下列 14 章，並以「MUST／MUST NOT」規範語氣撰寫：

1. **§0 文件法位、權威域與不可跨越邊界**——列六域責任矩陣、Owner ACK、文件從屬≠權力，以及 AES/SUNF 分域（B:24、38、269–318）。
2. **§1 唯一 Runtime 與共同本體**——凍結產品名 SUNF-VNMCE V2.0-HMGF；列 L0–L7、MHC/Cell/Holon、HMGF；禁止第二 Runtime／Kernel／IR（B:137–209、B:1001）。
3. **§2 語意與能力織構**——SUNDF 七狀態／唯一邏輯權威、SUNMF rebinding、RPDF/QSRF/VAGF/MGC、QFC/QF01–08；禁止模型切換移轉授權（S:13952–14030、13876–13897）。
4. **§3 五個上位共同契約**——依序嵌入 HandoffEnvelope、EffectIntent/Attempt/Receipt、Admission/Assurance、GateReceipt/QualificationReceipt/ReleaseDecision、LKGManifest（B:320–616）。
5. **§4 跨域 Handoff 與 KAF barrel**——KAF Record Envelope、五 facet、append-only、stale propagation；Handoff `authority_granted=false`、`aes_manifest_ref`、`GEN2_ONTOLOGY_V3` 必填（B:320–395、620–695）。
6. **§5 Effect / Readback / Reconcile 狀態機**——明列 IN_FLIGHT、APPLIED、UNKNOWN、NOT_APPLIED、RETRY_EXHAUSTED、SAFE_HOLD、QUARANTINE；UNKNOWN 先對帳、APPLIED 真 readback、NOT_APPLIED 一次重試（B:437–470；J:451–640）。
7. **§6 Execution Admission / Independent Assurance / Qualification**——AES 公式、scope_class、RRR/ABAR/FSAR、reviewer≠maker、唯一 verify_accept terminal、exact-set（B:413–553）。
8. **§7 LKG / Revoke / STALE / Rollback**——LKG 升格條件、標準 rollback 十步、撤銷沿 typed edges 遞迴、InstallLKG≠RuntimeLKG（B:568–616）。
9. **§8 16 共同契約與 24 不變量**——16 清單、24 不變量表、與 13 schema definitions 的映射／缺口（S:14425–14550；B:622–662；J:6–1313）。
10. **§9 KAF／SUNF 機器可讀契約與 gate 清單**——§7 欄位、跨欄位語義驗證、definition 映射、拒收碼（B:382–393、B:555–566）。
11. **§10 成熟度、claim ceiling、CR/HOLD 與施工 DAG**——`NOT_RUN/MISSING/HOLD/TEST_ENV_ONLY`、CR-BP-01..16、WP00–15、M/N/L/R 優先與 rollback（B:127–129、B:881–900、B:967–1001）。
12. **§11 驗收、反例與不可做清單**——四軸驗收、T01–T20、A0–A4 NOT_RUN、無改善百分比、資料礦隔離、Owner ACK（B:904–949、B:963–1001）。
13. **Appendix A Legacy→Native Map**——只列 Agent/Harness/Loop/ECP/TQAEP legacy alias，不進 primary schema（B:1048–1060）。
14. **Appendix B Evidence Ledger**——引用本報告 claims.json 與來源 SHA/行號。

## 7. 機器可讀欄位清單與跨欄位硬 gate

### 7.1 v3 schema 的 13 definitions 與必要欄位（J:48–1313）

- `AuthorityBinding`（6）：`schema_version`, `kind`, `authority_id`, `rank`（1–6）, `document`, `precedence_scope`。
- `LegacyAliasBinding`（9）：`schema_version`, `kind`, `legacy_term`, `native_terms`, `canonical_owner`, `allowed_location`, `primary_architecture_allowed=false`, `parallel_authority_allowed=false`, `evidence_refs`。
- `HandoffEnvelope`（22）：`schema_version, kind, handoff_id, from_domain, to_domain, work_order_ref, aes_manifest_ref, subject_digest, scope_ref, scope_digest, contract_versions, ontology_version, mapped_types, records, inputs, outputs, evidence_refs, open_crs, requested_authority, authority_granted, issued_at, expires_at`。
- `EffectIntent`（18）：`schema_version, kind, mission_id, effect_id, attempt_id, idempotency_key, handoff_ref, aes_manifest_ref, grant_ref, lease_ref, fencing_token, receiver_id, payload_digest, scope_digest, requested_effect, scope, attempt, created_at`；`scope` 物件內為 `scope_id, targets, may_effect`。
- `EffectAttemptRecord`（9）：`schema_version, kind, mission_id, effect_id, attempt_id, state, retry_count, evidence_ref, updated_at`。
- `EffectReceipt`（21）：`schema_version, kind, mission_id, effect_id, attempt_id, idempotency_key, intent_ref, aes_effect_ref, grant_ref, receiver_id, payload_digest, scope_digest, provider_receipt_ref, observed_outcome, observed_digest, readback_ref, readback_digest, readback_observed_at, reconcile_evidence_ref, attempt, reconciled_at`。
- `GateReceipt`（24）：`schema_version, kind, gate_id, review_profile, subject_digest, plan_digest, oracle_digest, scope, scope_digest, author_principal, reviewer_context_id, maker_context_id, issuer_principal, issuer_authority, reviewer_authority, checker_version, signature_ref, status, exact_cases, expected_cases_manifest_ref, skipped_cases, blocking_findings, issued_at, expires_at`。
- `QualificationReceipt`（22）：`schema_version, kind, subject_digest, scope, scope_digest, author_principal, issuer_principal, issuer_authority, review_profile, reviewer_context_id, maker_context_id, reviewer_authority, checker_version, signature_ref, verdict, expected_cases_manifest_ref, exact_cases, skipped_cases, aes_verify_accept_ref, pa_assure_ref, issued_at, expires_at`。
- `ReleaseDecision`（10）：`schema_version, kind, subject_digest, scope_digest, gate_packet_digest, required_gates, owner_ack, local_only_marker, release_scope, decided_at`；`required_gates[]` 每筆為 `{gate_id, passed, receipt_ref}`，`gate_id` enum 限六個 gate；`owner_ack` 必含 `{confirmed=true, ack_ref, subject_digest, scope_digest}`。
- `LKGManifest`（20）：`schema_version, kind, lkg_id, subject_digest, scope_digest, snapshot_ref, manifest_digest, version_pointer, aes_release_pin_ref, aes_delivery_manifest_ref, install_readback_ref, restore_tested, restore_readback_ref, restore_readback_digest, restore_observed_at, rollback_receipt_ref, effect_ledger_ref, preserved_history_ref, status, verified_at`。
- `WorkPackage`（8）：`schema_version, kind, id, priority, ontology_phase, depends_on, exit_criteria, rollback`。
- `EvaluationArm`（6）：`schema_version, kind, id, status, budget, metrics`；`budget` 為 `{mode,total_limit}`。
- `SourceDisposition`（7）：`schema_version, kind, source_id, sha256, role, disposition, reason`。

### 7.2 JSON Schema 之外的強制語義 gate（新藍圖必須機讀化）

本次檢查 J 後確認以下條件**不能只靠 v3 JSON Schema 自動通過**，新藍圖要設為 mapper／gate 引擎必要 reject code：

1. `HandoffEnvelope.from_domain != to_domain`、`issued_at ≤ now < expires_at`、未知欄位拒絕、`requested_authority=RUNTIME_EFFECT` 必驗 AES grant、`mapped_types` 必須有 mapper（B:338–354、B:382–393；J:156–331）。
2. `EffectReceipt.observed_outcome=APPLIED` 時，`readback_ref/readback_digest/readback_observed_at/provider_receipt_ref` 必須非空且 digest 相符；J:602–628 將 readback 欄位允許 `null`，schema 本身不能阻止 `APPLIED+null`（B:411、B:458）。
3. `EffectAttemptRecord.retry_count≤1` 與 `EffectIntent.attempt≤2` 僅界面上限；gate 仍需檢查同 key/payload/scope、UNKNOWN 不得重送、NOT_APPLIED evidence 非空（B:459–461）。
4. `GateReceipt.reviewer_context_id != maker_context_id`、`issuer_principal != author_principal`、`skipped_cases=[]`、`blocking_findings=[]`、fresh/TTL、non-self-review；J:708–778 只檢查非空／空陣列，未編碼不等式（B:531–532、B:559–561）。
5. `ReleaseDecision.required_gates` 在 J:949–980 僅 `minItems: 6` 且 enum，未見 `maxItems:6`／`uniqueItems:true`；gate 必須強制「恰好六個、各一次、全 passed=true、receipt_ref 可重算」，否則依 B:551 判重複／缺漏 FAIL_CLOSED。
6. `QualificationReceipt` 的 `aes_verify_accept_ref`、`pa_assure_ref`、`expected_cases_manifest_ref` 必須實際解析到同 subject/scope digest 的收據；`verdict=QUALIFIED` 時不得有 skipped 或過期（B:533；J:789–914）。
7. `LKGManifest.status=LKG` 時，`restore_tested=true`、restore digest/time/rollback receipt/effect ledger/preserved history 均須有效；J:1089–1136 容許布林與 nullable 欄位，故需外部 gate（B:577–585）。

## 8. 成熟度、claim ceiling 與研究限制

### 8.1 可使用的宣稱上限

- 研究整合：`RECOMMENDED／CANDIDATE`；本報告只做來源擷取與契約整理，狀態為 `VERIFIED_SOURCE_SPAN`（引文與行號可重算），不是正式 `QUALIFIED`。
- 本地 schema／結構可 PASS，但依 B:129、B:940、B:962 必須標 `TEST_ENV_ONLY` 或 `PASS_LOCAL_CANDIDATE_SHAPE_ONLY`；不得寫成 ACTIVE、QUALIFIED、RELEASED、PRODUCTION、J5、host attestation 或 Owner ACK。
- `SUNF Runtime` 的產品實作、`RUNTIME_EFFECT` domain adapter、actual provider readback、production RuntimeLKG、密碼學簽章／principal registry、Owner ACK、A0–A4 實測全部仍是 `NOT_RUN／MISSING／HOLD`（B:962–983、B:1062）。
- 任何效能改善、成功率、成本節省、飛輪淨收益未經 A0–A4 實測不得填數字（B:906–916、B:879）。

### 8.2 本次研究的限制

1. 本報告只覆核指定三份來源；S 共 15,118 行，深入閱讀集中在其最後一輪 V2.0-HMGF 設計（S:13191–15118）及 V3 明確回指之關鍵段落；早期輪次僅在 V3 需要 lineage／修正時引用，未逐字裁決全部歷史對話。
2. S 是討論／研究稿，不是已部署程式或獨立實測。S:15009 明認 16 契約、48 函數、24 不變量、16 WP、九階段、20 ADR Domain 都是候選，尚未 Owner 批准。
3. J 只有 13 definitions，未覆蓋全部 16 契約；且沒有跨欄位 `if/then` 或等價規則，不能單靠 JSON Schema 證明 B:455–553 的業務語義。
4. 本報告未連網重查外部論文、未重算 SHA 以外的來源真實性、未呼叫產品 Runtime、未產生實機讀回、未執行 AAT-01..10、A0–A4 或 T01–T20。
5. 本報告的 quote／行號以 Python 在來源快照上檢查，行號為 1-based，quote 以空白正規化後為引用範圍之子字串；不代表外部世界事實或正式 qualification。

## 附錄：主要證據定位索引

- 六層／權威域：B:24、38、269–318；S:14654–14669。
- 唯一 Runtime 與 L0–L7／MHC：S:13267–13749、15039–15047；B:137–209。
- SUNDF/SUNMF/RPDF/QSRF/QFC：S:13876–14030、14179–14219；B:45、139–154、733。
- Handoff：B:320–395；J:156–331、85–155。
- Effect/Readback：B:397–477；J:332–640。
- Admission/Independent Assurance/Qualification/Release：B:479–566；S:14523–14567、14804–14818；J:641–1020。
- LKG/Stale/Revoke：B:568–616；J:1021–1138。
- 16 契約／24 不變量：S:14375–14550；B:620–695；J:6–1313。
- KAF×SUNF 邊界／禁止第二系統：B:24、276–318、645–695、1001、1048–1060。
- 限制與 claim ceiling：B:16、127–129、906–983、1062；S:15009。
