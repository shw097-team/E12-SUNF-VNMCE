# SUNF v4 Global Audit Remediation Annex｜規範修補附錄

**法位**：本附錄是《SUNF-VNMCE V2.0-HMGF_工程整合藍圖》v4.0-global-audit-remediated 的 normative overlay；與 v3 base 衝突處以本附錄為準；v3 原 bytes 保留唯讀。  
**Claim ceiling**：`TEST_ENV_ONLY / CANDIDATE / HOLD`；不宣稱 Owner ACK、formal qualification、J5、host attestation 或 production release。

## A0｜Authority Supersession & Legacy Alias Clause v1（CC-01、CC-02、SI-01）

`clause_id=ASC-SUNF-E12-001`；`status=CANDIDATE_OWNER_HOLD`；`declared_effect=CANDIDATE_PROJECTION_ONLY`；`parallel_authority_allowed=false`；`single_writer_required=true`；`fail_closed_code=AUTHORITY_UNRATIFIED_HOLD`。

- 上位依據：`source/SUNF-VNMCE V2.0-HMGF_討論.md:13515,13519,14669,15101`；CANONICAL PLAN `:22,234-235,252,315`；SUNF v3 §4.1/§4.5。
- 事實：上位討論把 L5/L6 的正式作用准入與獨立驗收列為 `ONE ECP／Native PEP／ONE TQAEP`，並明言 AES 與 SUNF 不應互相取代（`:14669`）。SUNF v3 以本地 AES 1.0.0 功能證據提出 AES-EAG/AES-IAG 承接；此為 **候選 override**，不是已由 Owner 核准的上位改版。
- 唯一 writer 候選：`scope_class=ENGINEERING_BUILD` 由 AES 1.0.0 orchestrator/PA-ASES/FDE 承接；`scope_class=RUNTIME_EFFECT` 若採 v3 承接，必須由 Owner ADR 明確批准並綁 `verify_accept`/PA exact-set/domain readback。未批准前：任何 RUNTIME_EFFECT 一律 `HOLD`；不得同時接受「SUNF admission」與「AES verify-grant」為同一 scope 的終審；不得新建第二 grant/lease/ledger/terminal/issuer。
- 功能拆帳：ECP/Native PEP 只作功能 alias→`AES-EAG`（orchestrator / verify-grant / RoundGuard / FDE-Native Host boundary）；TQAEP 只作功能 alias→`AES-IAG`（RRR/ABAR/FSAR / verify_accept / final_gate / PA assure）；不得以 legacy 名稱建立第二 authority。
- 本地實作邊界：v3 §4.1 的「完整功能原意」應降為 `LOCAL_PARTIAL`：`ENGINEERING_BUILD` 有 local code/receipts；`RUNTIME_EFFECT` 的 domain adapter、provider readback、readback-bound EffectReceipt、cryptographic principal/COI/trust anchor 尚未實作（CR-BP-03b/11/13 保持 OPEN）。
- 回滾：若 Owner 不批准，回退到上位討論之 L5/L6 原責任模型或維持全 HOLD；不得保留 v3 的雙重終審。

### A0.1 上位取代條款機器欄位

```json
{
  "clause_id": "ASC-SUNF-E12-001",
  "scope_class": "RUNTIME_EFFECT",
  "superseded_refs": ["CANONICAL:22", "CANONICAL:234-235", "CANONICAL:252", "CANONICAL:315", "SUNF_DISCUSSION:13515", "SUNF_DISCUSSION:13519", "SUNF_DISCUSSION:14669"],
  "superseding_authority": "AES",
  "legacy_aliases": ["ONE ECP", "Native PEP", "ONE TQAEP"],
  "allowed_locations": ["APPENDIX_B", "ADAPTER", "HISTORY_EVIDENCE_ONLY"],
  "ratifier": "OWNER_ADR",
  "effective_from": "HOLD",
  "status": "CANDIDATE_OWNER_HOLD",
  "declared_effect": "CANDIDATE_PROJECTION_ONLY",
  "parallel_authority_allowed": false,
  "single_writer_required": true,
  "fail_closed_code": "AUTHORITY_UNRATIFIED_HOLD"
}
```

## A1｜SUNDF 七類狀態與升級規則（SI-02）

| 類別 | 定義 | 允許 writer | 可作正式提交？ | 必要證據 |
|---|---|---|---|---|
| `Canonical` | 已通過原生 gate、獨立對帳的正式狀態 | SUNDF canonical writer | 是（僅此類） | exact subject/scope/oracle/receipt |
| `Local` | Cell 局部觀察／投影 | 局部 Cell | 否，經投影後才可申請 | local chart + scope + loss |
| `Candidate` | 候選語義／能力／模型 | 研究或 profile | 否 | source_refs + digest + CR |
| `Predicted` | 預測結果 | 規劃／推論 | 否 | model_revision + assumptions + expiry |
| `Observed` | Provider readback/實際觀測 | Native Host/Provider | 不得直接進 Canonical | readback_ref/digest/time |
| `Reconciled` | 已對帳結果 | AES RoundGuard/SUNDF reconcile | 可申請進 Canonical | reconcile evidence + outcome |
| `Historical` | 舊版／撤回／保留證據 | append-only ledger | 否 | version/parent digest + reason |

硬規則：`Candidate/Predicted/Local/Observed` 不得直接標 `Canonical`；`Observed→Canonical` 必須先有 `Reconcile` evidence；無 reconcile evidence 或 UNKNOWN 未結 → `CONTRACT_VIOLATION／SAFE_HOLD`。完整 transition matrix 待 Owner/獨立審查凍結（HOLD）。

## A2｜SUNMF 七認知路徑與模型重綁（SI-03）

七路徑：`LOCAL`（本 Cell 能力）、`EXTERNAL`（經授權外部服務）、`PEER`（同儕證據交換）、`COMPOSE`（多能力組合）、`INTERNALIZE`（經驗內化候選）、`DEFER`（保留缺口）、`REJECT`（非法／無權利）。每條路徑記 `cost/eligibility/scope/policy/expiry`；`INTERNALIZE` 只產生候選，不得直接 ACTIVE。

**Model rebinding**：`cell_id` 不變；模型／能力換新 revision；舊 grant、lease、qualification receipt 不得沿用；授權需重新判定；`peer` 訊息不得生成 grant；新模型未 qualification → `HOLD`。

## A3｜QRAE 六條件與三段分離（SI-04）

```
Eligible(c) = Need(c) ∧ Compatible(c) ∧ Qualified(c) ∧ Trusted(c) ∧ PolicyAllows(c) ∧ ResourceFeasible(c)
Eligible ⇏ Authorized ⇏ Accepted
```

資料來源：Capability/Need→12-EDD/KAF；Model Binding→SUNMF；Policy/Authorize→AES-EAG；Qualification→AES-IAG/Owner；ResourceFeasible→budget/resource ledger。QRAE 僅為 derived view，不得成為新 controller 或 new grant API；缺任一 false 不得 effect/qualification。

## A4｜HFP×TY-UFP 生成責任（SI-05）

- 候選選擇式：`c* = Select(Ω_t, T_t, X_t, Γ_t, B_t)`；`T/X/Γ/B` 任一缺 → 不得產生候選；`Ω_t` 為候選集合；`T_t` 目標、`X_t` 限制、`Γ_t` 治理／權利、`B_t` 預算。所有結果標 `CANDIDATE`。
- HFP 合格條件：bounded scope、清楚 owner、有效 capability/boundary、可觀測 effect/readback、可回退 history；未通過不得 `SPAWN/ACTIVE`。
- 太乙十四章／原典映射只作受權利約束的研究候選：元神/識神/守中/回光/火候/金華→候選欄位；版本／章序／rights HOLD；不新增 Agent OS、第 13 經或 Runtime。

## A5｜L2 數學織構責任分型（SI-06）

| 縮寫 | 責任 | 輸入→輸出 | 禁止越界 |
|---|---|---|---|
| `RPF` | typed relation/關係場候選 | cell states/edges→relation predicates | 不可取代 SUNDF；關係不是作用授權 |
| `RPS` | configuration propensity/value/risk | relation/config→propensity/risk vector | 不可成為 Truth/Authority |
| `RPD` | state transition/topology evolution | RPS/state→next topology | 不可成第二排程器 |
| `RPDF` | multi-scale joint feasibility/dynamic regulation | RPS/RPD/constraints→feasible config | 不可作中央 Harness/控制權威 |
| `QSRF` | 量子／關係場候選與逆向求解 | problem/constraints→candidate solutions | 不可量子化歷史／意識或新定理 |
| `VAGF` | value/權益可行域見證 | value constraints→feasible set | 不可平均抵銷硬約束 |
| `MGC` | 共同可行性／資源治理 gate | multi-Cell constraints→joint feasible/deny | 不可被其他收益補償 |

HMGF 是組合對象／邊界／局部狀態形式，不取代 RPDF；演算法與資料型別尚無實作收據，標 `CANDIDATE`。

## A6｜Dynamic Holarchy 型別關係與 DCL 九欄（SI-07）

八 typed relations：`contains / delegates / depends_on / cooperates_with / observes / grants / feeds_back / supersedes`。`contains/delegates/depends_on/feeds_back` 不得成環；`grants` 只經最終 AES 權威；`supersedes` 必須有 parent/version/history。

DCL strict fields：`scope_ref`、`coordinator_id`、`authority_ref`、`epoch`、`fencing_token`、`budget_ref`、`expires_at`、`revocation_ref`、`handover_ref`。effect receiver（非只有協調者）必須驗 `fencing_token/epoch/expiry`；舊 epoch/過期 → `FENCE_VIOLATION`；handover 必須對帳 effect ledger。

## A7｜混合數學剖面與 BoundaryMapSpec 七欄（SI-08）

五剖面：`Graph/Hypergraph`、`Cell Complex`、`Cellular Sheaf`、`Manifold/Atlas`、`Hybrid Dynamics`；不建五個 Runtime。
`BoundaryMapSpec` 七必要欄：`source_chart`、`target_chart`、`domain`、`codomain`、`invariants_preserved`、`information_loss`、`reversibility`。缺任一 → `REJECT`；不可逆投影標 `lossless` → `CONTRACT_VIOLATION`。
Atlas 與 Boundary Map 分離；拓撲維度／狀態維度／組合元數／Holarchy 尺度不得混算。

## A8｜Semantic Topology JIT 七集合硬交集（SI-09）

```
Feasible(c) = Spec(c) ∩ Capability(c) ∩ Boundary(c) ∩ Resource(c) ∩ Authority(c) ∩ Value(c) ∩ Risk(c)
```

先硬篩再在 feasible 集合上比較 `J(c)`；權限／權利／同意／硬資源／風險不得進普通可抵銷目標；缺任一前置集合不得進入 `J(c)`；無界／超時求解 → `SAFE_HOLD/BLOCKED`。七集合具體 predicate／solver 另案（HOLD）。

## A9｜最小充分技術棧十二領域與 167 項登錄（SI-10、TOOL-GAP）

來源 `SUNF...:14692-14703` 的十二領域已在 `tool-technology-coverage-matrix.json` 與 `TOOL_REGISTER.md` 全量登錄（167 列）：Pydantic/JSON Schema、NetworkX/圖庫、Z3/Solver、NumPy/SciPy、TopoNetX/GUDHI、Geomstats、Temporal Adapter、Native FSM/LangGraph Adapter、Native SDK/MCP Adapter、OpenTelemetry、Hypothesis、TLA+/TLC。全部為 `ADAPT_CANDIDATE`／`CONDITIONAL_CANDIDATE`／`HOLD`，不是已安裝或 qualified；不宣稱 Polars（來源未出現）或虛假最新版。每個工具需 TRC：version pin、license、CVE、相容性、退出/rollback，缺項 → `HOLD`。

## A10｜QF01–QF08 八功能族映射（SI-11）

| ID | 責任 | 候選實作職責 | 邊界 |
|---|---|---|---|
| QF01 | 分解 | decompose problem/constraints | 不建固定 agent |
| QF02 | 正向 | forward inference/simulation | 輸出僅候選 |
| QF03 | 耦合 | relation/coupling contract | 需共同可行見證 |
| QF04 | 資源／飛輪 | budget/resource/flywheel schedule | 需停止條件 |
| QF05 | 搜尋 | search/optimization | 受預算/權利限制 |
| QF06 | 控制／治理 | policy/guard/authority checks | 不簽 grant |
| QF07 | 觀測／重建 | readback/reconstruction | 不冒觀測為真相 |
| QF08 | 逆向 | inverse reasoning/counterexample | 不量子化或新定理 |

八者共用狀態、按需調用，不是八個永久 Agent／八套中央控制器；`QF09` 不存在；HQMCF 仍 FAIL-CLOSED（G0/G4/G10-G11 OPEN/MISSING/BLOCKED）。

## A11｜Cell Forge 三級演化與訓練資料隔離（SI-12）

三級：`L1 Task`（任務經驗）、`L2 Capability`（能力蒸餾/候選）、`L3 Architecture`（架構演化，Owner/ADR）。Pipeline：Accepted Execution Experience → Selector → Independent Qualification → Registry → NEXT/ACTIVE/LKG/REVOKE；不得直接寫 ACTIVE。
模型訓練另需 `DatasetManifest`（資料集、edition/rights、lineage、基線、超參數、checkpoint、評估集、停止條件、owner、consent）；train/dev/sealed holdout 依來源家族隔離，同家族 cross-split 泄漏 → `DENY`；訓練/權重/模型蒸餾不屬文件知識蒸餾，需獨立授權（HOLD，本輪不訓練）。

## A12｜Canonical ADR Reconciliation（SI-13）

原典 20 ADR Domains（`SUNF...:14824-14860`）完整列於 `deliverables/remediation/CANONICAL_ADR_RECONCILIATION.json`：AD01 HMGF 化、AD02 MHC、AD03 Holon 契約、AD04 角色／自治／組合正交、AD05 TY-UFP/HFP、AD06 HJ-CTEP、AD07 SUNDF、AD08 SUNMF、AD09 混合數學、AD10 Boundary/Sheaf、AD11 Holarchy/DCL、AD12 Semantic Topology JIT、AD13 QFC 八族、AD14 VNMCE 硬約束、AD15 ONE ECP/Native PEP、AD16 PER/Re-charting、AD17 Cell Forge/演化、AD18 CTFE D0-D7/11+1、AD19 AES/FDE、AD20 獨立驗收/遷移/LKG。每項均須有 `parent/derived_from/status`；AD15/AD19/AD20 之 authority 變更為 `OWNER_HOLD`；不得把不同 namespace 的 ADR 當獨立新決策。

## A13｜PCRO 四狀態（SI-14）

`PREDICTED → PREVENTED / OBSERVED / RCA_CONFIRMED`。`PREVENTED`（前置缺口消失）與 `OBSERVED`（相關性）不得單獨推導 `RCA_CONFIRMED`；必須有可區分實驗／證據。AFC-06/10 風險與 RCA 輸出必須帶四狀態之一；無證據卻升格 → `REJECT`；相關性當因果不得產生 qualification/auto-repair。

## A14｜HJ-CTEP 四尺度與六責任（SI-15）

四尺度：元／會／運／世（候選 temporal index）；六責任：Temporal Index、World State、Causal Graph、Model Binding、Scenario Forecast、Effect Reconciliation。與太乙分工：HJ-CTEP 管時序/因果/情境；太乙管生成/內化。與 SUNDF 共享唯一世界/effect 證據；時間索引/曆法常數不是物理定律或因果證明 → `MISLABELED_TIME_MODEL`。

## A15｜32 飛輪視角、8 責任域與停止條件（SI-16）

G1 研究、G2 工程、G3 Runtime、G4 治理、G5 安全、G6 資料/權利、G7 能力演化、G8 觀測/學習；14 既有飛輪×32 視角雙向 registry 只作候選映射（`deliverables/remediation/FLYWHEEL_REGISTRY.json`）。每個飛輪欄位：`trigger/input/output/resource_cap/stop/benefit/negative_feedback/qualification`；缺停止條件或資源上限 → `HOLD`；未實測不得填淨收益，A0–A4 全 `NOT_RUN`。

## A16｜Janus 三面權限語義（SI-17）

| Face | 可做 | 不可做 | Authority source |
|---|---|---|---|
| Whole | 協調內部、整合局部狀態、提案 | 繞過 effect ledger、代替 Owner | 母體 scope/contract |
| Part | 接受外部委派、回報局部 | 超出母體 scope、將委派當 grant | parent Authority/Grant |
| Peer | 交換 typed evidence/需求 | 以 peer 訊息生成 grant/資格 | 無隱含權限；需明確 contract |

三面皆需 `authority_ref/scope/fence`；缺 → `HOLD`；Local Bounded Recovery 的輸入/輸出/停止條件接回 Handoff/Effect；face 不是角色階級。

## A17｜B0–B4 評測臂完整化

| 臂 | 系統構成 | 目的 | 狀態 |
|---|---|---|---|
| B0 | SWOF／傳統 Agent OS 基線 | 傳統固定流程成本/失敗率 | NOT_RUN |
| B1 | SWNF 基線 | 語義網路/價值基線 | NOT_RUN |
| B2 | SUNF-VNMCE V1.3 | 舊 Runtime 可比基線 | NOT_RUN |
| B3 | SUNF×HMGF V1.1 | 中間版本 | NOT_RUN |
| B4 | SUNF×HMGF V2.0 | 目標候選 | NOT_RUN |

A0–A4 與 B0–B4 同任務集、同模型/工具/硬體/Oracle/版本 pin/holdout/盲評/等總預算；Owner 事前門檻未定前無任何改善百分比；全部 NOT_RUN。

## A18｜Release gate 6×6 crosswalk 與強化 evaluator（CC-05、G-RT-07）

| 原六 conjunct | 對應 gate / evaluator 條件 |
|---|---|
| BaselineVerified | AES-EXECUTION-GRANT + current PlanRevision/AES baseline |
| ContractConformant | PA-ASS-SURE-EXACT-SET + contract conformance conjunct |
| NativeEffectVerified | AES-EFFECT-RECONCILE + actual readback triple |
| IndependentAcceptance | AES-FSAR-INDEPENDENT + AES-VERIFY-ACCEPT-MISSION |
| RegressionPassed | regression conjunct / FSAR/PA exact-set 回歸結果 true |
| RollbackAvailable | AES-LKG-ROLLBACK + restore_test/readback |

`evaluate_release` 強制檢查六必要 gate、`owner_ack`（subject/scope 綁定）、`local_only_marker=false`、`release_scope`、`decided_at`、`no_blocking_cr=true`、`no_stale=true`、六 conjunct 全部精確布林 true，且 `receipt_ref` 可解析至有效 receipt；缺任一 → `FAIL_CLOSED`。gate/qualification 拒收 legacy issuer_authority（ECP/NATIVE_PEP/TQAEP）與 fake refs。

## A19｜LKG digest/reference 綁定與 revoke（G-RT-08）

LKG 必須：`manifest_digest == restore_readback_digest`（或明列 canonical transform，未列即拒）；所有 refs 非空可解析；`restore_tested=true`；`restore_observed_at` 有效；effect ledger 無未結 UNKNOWN；Owner ACK 與 blocking CR/stale 檢查通過。`revoke_lkg` 寫 `LKG_REVOKED`，沿 typed edges 回傳 downstream stale；SUNF production RuntimeLKG 尚未成立（CR-BP-04）。

## A20｜Anti-anchoring AAT 真跑邊界（G-RT-22）

- AAT-01/02/03/04/05/06/09/10 可由本輪 `global_audit_verify.py` 的 schema/heading/issuer/domain/alias/claim-ceiling 掃描與 gate 測試實跑，結果限 `TEST_ENV_ONLY`。
- AAT-07（fresh-AI clean-room 生成）與 AAT-08（legacy migration adapter）之正式行為驗收仍 `NOT_RUN`；不得稱 AAT-01..10 全部通過。
- Legacy term 在 primary schema/heading/gate/issuer_authority/domain/DAG id 出現 → `LEGACY_PRIMARY_ONTOLOGY_REJECTED`；Appendix B/adapter/history 白名單例外明示。

## A21｜Snapshot Validity、工具鏈 pin 與 external drift（LL-GAP-11、G-RT-10、G-RT-25）

所有可變 working-tree 來源需記 `snapshot_id/as_of/bytes/lines/SHA`；current receipt 只認本次新 RUN；本輪 official LF tree 完整值 `0b37a6eedb6fdf697f80bc5369d35e63719f40d1fb9f109c85b3e81466f32f7c`；歷史 `266f35a8…`、`25df2984…` 等 tree digest 必須附 variant（OFFICIAL_LF / SPLIT_WORKSPACE_CRLF）與 observation time，不互相比對為同一 variant；mutable source drift → `STALE_SOURCE`，不得沿用舊 PASS；工具鏈 live binding 需實跑 version/doctor/plugin tree 檢查或 fail-closed。

## A22｜來源反向與數字單一 ledger（G-RT-25、G-RT-26）

來源檔數以本次 workspace 重算：`source/` 65 檔、36,542,820 bytes、64 unique SHA；`global upgrade` 82 檔/723,040 bytes；E12 v1 原手稿 `83` 為 drift，這裡更正為 82；CANONICAL `64` 為歷史 baseline，本輪 65。所有引用需存在且在行號範圍；舊 `CLOSEOUT.md:1-12`（檔僅 11 行）更正為 `:1-5`；版本/未完成引用分開。完整 ledger 見 `research/numeric-ledger.json` 與 `deliverables/remediation/SOURCE_REVERSE_AUDIT.json`。
