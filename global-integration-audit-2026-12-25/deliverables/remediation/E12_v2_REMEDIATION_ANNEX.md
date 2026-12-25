# E12 v2 Global Audit Remediation Annex｜規範修補附錄

**法位**：本附錄是《E12-CRE × E12-KAF_工程整合藍圖》v2.0-global-audit-remediated 的 normative overlay；與 v1.0.0-candidate base 衝突處以本附錄為準；v1 原 bytes 保留唯讀。  
**本輪新增**：AES 1.0.0／AMBP r14、CKRS 0.7.0、Blueprint Compiler 0.5.0、FDE Stack 0.4.0；strict contract v2 18 definitions／18 examples（v1 13 definitions 保留為 legacy）；Claim ceiling `TEST_ENV_ONLY / CANDIDATE / HOLD`。

## R-E12-01｜Codex Native Host 綁定（E12-GAP-01）

- 權威承接先決條款：本藍圖接受 `ASC-SUNF-E12-001`（`AUTHORITY_SUPERSESSION_CLAUSE.json`，`CANDIDATE_OWNER_HOLD`）；未經 Owner ADR，RUNTIME_EFFECT 全 HOLD，legacy ECP/TQAEP 只作 alias。
- Codex Goals 只作原生目標/預算/中止控制外殼，必須綁 AES Goal/Plan/Grant/Lease；不建第二 Agent 主迴圈或第二 planner。
- 介面責任：Codex CLI/SDK/app-server 提供執行與讀回；MCP/Skills 提供 tool surface；Native Host 提供實際 effect boundary；所有結果經 AES receipt/manifest，限 `TEST_ENV_ONLY`。
- 綁定狀態：本輪 Codex 0.180.0 可用但 native Goal/Plan tool group 未暴露，`plan_available=false`，採 portable ExecPlan fallback；實際 Native binding 仍 `NOT_RUN`（不得宣稱 host attestation）。

## R-E12-02｜14 項 AES 能力 × PA-ASES 具名工具（E12-GAP-02、TOOL-GAP-01）

| # | 能力（來源 `E12 討論:1416-1439`） | E12／SUNF 落點 | 本輪狀態 |
|---:|---|---|---|
| 1 | `ckrs_knowledge_search` | 11+1／HY／QFC／歷史來源定位 | 本輪 CKRS search 真跑，但長字串 0 hit → 短詞查詢；限 local |
| 2 | `ckrs_research` | 原典／數理／外部工程研究 | 本輪 CKRS brief/JIT/report 候選 |
| 3 | `ckrs_aikd` | 大型語料蒸餾／候選處置 | NOT_RUN（文件方法層） |
| 4 | `ckrs_technical_investigation` | CTFE／算法／依賴／故障調查 | 文件方法層 |
| 5 | `ckrs_evidence_verification` | 四軸／反證／quote 驗證 | 本輪 gate/harness 實跑 |
| 6 | `ckrs_rca_research` | AFC／模型／回歸 RCA | 本輪 gap RCA 文件；runtime RCA 未跑 |
| 7 | `pa_oirp` | Owner 原意／歷史需求保真 | Blueprint Compiler 0.5.0 已掛載；未對全部原意重編譯 |
| 8 | `pa_sbb` | Library／模型／工具／方案最小充分選型 | 本輪工具矩陣（167 列）候選 |
| 9 | `pa_compiler` | AMBP／四 PACK／OpenSpec 編譯 | 本輪 deliverable DAG；not formal compile |
| 10 | `pa_rca_specialist` | 可重現故障工程 RCA／修補交接 | 文件列候選；未跑 specialist |
| 11 | `fde_execute` | 授權 worktree 施工 | 本輪 Main 受權寫作；非 FDE product run |
| 12 | `fde_assure` | 測試／回歸／效果收據 | 本輪 unittest/verifier；非 product qualification |
| 13 | `fde_deliver` | manifest／InstallLKG／交付 | 本輪 manifest/bundle；InstallLKG rollback 另案 |
| 14 | `aes_cee` | 有基線的描述性比較 | `DESCRIPTIVE_ONLY` / NOT_RUN |

各能力的 input/output/trigger/TRC/拒收責任與 167 項矩陣見 `tool-technology-coverage-matrix.json`；「考慮 14 項」不等於「執行 14 項」；未實跑一律 NOT_RUN/HOLD。

## R-E12-03｜HandoffEnvelope v2（E12-GAP-03、G-RT-01、G-RT-13）

`HandoffEnvelope` v2 與 SUNF v3 strict handoff 對齊，required：`handoff_id/from_domain/to_domain/work_order_ref/aes_manifest_ref/subject_digest/scope_ref/scope_digest/contract_versions/ontology_version/mapped_types/records/inputs/outputs/evidence_refs/open_crs/requested_authority/authority_granted/issued_at/expires_at`。`from_domain/to_domain` 限 canonical 8-domain enum；`authority_granted=false`；`additionalProperties=false` 拒 grant/lease/parallel authority；`ontology_version=GEN2_ONTOLOGY_V3`；時間真 UTC 驗證；mapped types 不可重複/未知；`known_aes_manifests` 必需（非 optional）；缺任一/legacy domain/fake manifest/過期/unknown field → `REJECT/HOLD`。

## R-E12-04｜EffectIntent／EffectAttemptRecord／EffectReceipt v2（E12-GAP-04、G-RT-03、G-RT-04）

- `EffectIntent`：mission/effect/attempt/idempotency/handoff/aes_manifest/grant/lease/fencing/receiver/payload/scope digests + scope{scope_id,targets,may_effect} + attempt 1–2；`may_effect=false` 不得作 effect admission。
- `EffectAttemptRecord`：state ∈ `IN_FLIGHT|APPLIED|NOT_APPLIED|UNKNOWN|RECONCILED|SAFE_HOLD`；retry_count 0–1；UNKNOWN/APPLIED 必備 reconcile/readback evidence。
- `EffectReceipt`：provider_receipt_ref/readback_ref/readback_digest/readback_observed_at/observed_digest/reconcile_evidence_ref/idempotency/payload/scope/grant/aes_effect_ref 全為 required；`APPLIED` 需 actual readback triple 且 `observed_digest==readback_digest`；`UNKNOWN` 僅 `SAFE_HOLD/RECONCILE_REQUIRED` 且 evidence 非空、retry_count=0；`NOT_APPLIED` 需 evidence；attempt 1 可 `ONE_RETRY_ALLOWED`，attempt 2 只 `SAFE_HOLD`。
- `EffectLedger` reference harness 強制 idempotency 查詢：無 caller prior 也拒同 key 異 payload/scope；UNKNOWN 不得重試；UNKNOWN→APPLIED reconcile 才可 `RECONCILED_APPLIED_VERIFIED`；APPLIED 冪等 no-op。AES RoundGuard 部分實作與 RUNTIME_EFFECT adapter 仍 HOLD。

## R-E12-05｜TypedEdge 與 KafRecordEnvelope v2（E12-GAP-05、G-RT-05、G-RT-09、G-RT-15）

- `KafRecordEnvelope` v2 必填 canonical metadata：`claim_scope/access_scope/rights_ref/valid_from/valid_to/observation_time/recorded_at/created_by/reviewer_receipt_refs/revoke_ref/disposition`；保留 `record_id/asset_type` 並文檔映射 `stable_id:=record_id`, `kind:=asset_type`, `sources[]:=source_refs`, `typed_dependencies[]:=typed_edges`, `status:=state`。
- `TypedEdge` strict：`edge_id/edge_type/from_id/from_revision/from_digest/to_id/to_revision/to_digest/scope/required/created_at`；`typed_edges` 接受 string legacy 或 TypedEdge 物件，新例使用 TypedEdge。
- `access_scope`/`disposition` 分離；`SUPPORT_ONLY`、`QUARANTINED_CANDIDATE` 不得作 state；private source 只能 `PRIVATE_ISOLATED`；rights_ref 缺/未知 → 拒；`RegistryLedger` 實作 append-only、同 id+rev 異 digest QUARANTINE、revision gap/monotonic、parent_digest 比對、stale closure（含 structured/string edges）。

## R-E12-06｜HY 狀態與隔離修補（E12-GAP-06、G-RT-09、G-RT-15、G-RT-16）

HY 五 facet 全部使用合法 `state ∈ 8-state enum` + 獨立 `disposition ∈ UNSPECIFIED/SUPPORT_ONLY/QUARANTINED/LIMITED_REFERENCE/PRIVATE_ISOLATED`；Code/Function/Data 建議 `state=CANDIDATE` 或 `SUPPORTED`（僅metadata）+ `disposition=SUPPORT_ONLY/QUARANTINED`；`access_scope=PRIVATE_ISOLATED` for private，private raw 不入庫；HY 仍 `LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED`，非 formal qualification/L5。`HQMCF-QFC` 映射為 canonical `hqmcf-qfc-mcf`（alias table）。

## R-E12-07｜IR4 approved bridge／CP／TP／TNI（E12-GAP-07、LL-GAP-02、G-RT-19）

`CompileStageRecord` v2 增加 `approved_bridge`（bool）、`cp_ref`、`tp_ref`、`tni_ref`、`independent_review_ref`、`math_guard_ref`、`bridge_ref`、`profile_level`；`ir_level=4` 需 approved_bridge=true 且所有 proof refs 非空；stage↔IR coherence：D0-D1→IR0、D2→IR1、D3→IR2、D4-D5→IR3、D4-D7→IR4；D0+IR4 等組合 → `CTFE_STAGE_IR_INCOHERENT`；缺任一 → `CTFE_IR4_INSUFFICIENT_BRIDGE`；IR4/HQMCF 仍 HOLD。

## R-E12-08｜Engineering Navigator 六決策與 span disposition 分欄（E12-GAP-08、G-RT-18）

`decision`（6 值）與 `span_dispositions`（`MAPPED/AMBIGUOUS/NOT_APPLICABLE/REJECTED/UNREVIEWED`）分欄；`REUSE` 需合格 current scope assets；`ADAPT` 需 adapter_version/adapter_scope；`COMPOSE` 需 constraint_ref；`EXTEND` 需 gap_ref+negative_evidence_refs；`RESEARCH` 需 evidence_refs 且 selected_assets 空；`REJECT` 需 reject_reason；`UNREVIEWED` 不得計已覆蓋。Navigator 仍是候選決策，不是授權或自動 coding。

## R-E12-09｜AFC 三元組、多對多與 asset_key（E12-GAP-09、G-RT-20）

`AfcCandidate` v2：`profile/record_id/revision/parent_digest/content_digest/candidate_stage/asset_key` 必填；`algorithm_ref` nullable、`function_refs/code_refs` 可空；D5 至少 algorithm；D6 至少二 facets；D7 需 algorithm+function+code 三元組；`asset_key=(profile,stable_id,kind,revision,record_digest)` 字串可重算；evidence_refs 非空；不以 minItems 強造假關聯；harness 已要求 typed asset refs 解析到 KAF record objects、重算 asset_key 並拒 tampered placeholder registry（見 R-E12-24/G-RT-20）；production typed-edge store／runtime lookup 仍 HOLD。

## R-E12-10｜科研四契約與 Research Decision Ledger（E12-GAP-10）

本輪 v2 新增 `ResearchDecision` definition（channel/stratum/distillation/question/alternatives/chosen_ref/impact/counterevidence/authorization/span_dispositions/status）；HypothesisRecord／ExperimentProtocol／ScientificClaim 仍為文件候選 schema，未在 18 defs 內，列入 CR-KAF-11/HOLD（不得宣稱四契約已全機讀落地）。ResearchDecision 與 KAF/EvidenceClaim/AES receipt 關聯，不建第二治理 DB。

## R-E12-11｜CKRS A/B 雙通道與跨通道不互證（E12-GAP-11）

`EvidenceClaim.research_channel ∈ {A,B,A_AND_B}`：A 通道原典/文本；B 通道數理/工程/開源/RCA；A 證據不得自動證 B 結論，B 代碼/模擬不得自動證原典義；雙通道合併需 `A_AND_B` 且各自 axis/映射/反證齊全；Spec of record 仍四軸；未審查 → HOLD。

## R-E12-12｜三向轉譯與四種科研閉環（E12-GAP-12）

三向：`典籍↔數理/理論↔AFC工程`；每向需 source→claim→IR/AFC→test/evidence 回鏈，不得把類比升格為物理/歷史證明。四閉環：研究、實驗、工程、Runtime feed-back，均為工作視角；由 AES JIT 按需啟動、完成即停，不建常駐 daemon/第二 Runtime；無實跑全部 NOT_RUN。

## R-E12-13｜工作包命名空間無碰撞（E12-GAP-13、G-RT-24）

| namespace | 範圍 | 用途 |
|---|---|---|
| `CRE-W00..W11` | 12 WPs（來源 `E12 討論:2701-2718`） | 科研引擎工程 |
| `KAF-W00..W19` | 20 WPs（v1 現有候選） | E12-KAF 工程 |
| `HY-WP01..05` | 5 WPs | HY 隔離／adapter／映射／dry-run／CR（原 v1 HY W09–W11/W18/W19 重名 → 本附件改名） |
| `AUD-W00..W11` | 本輪 control T01–T11 | 全域審查治理 |

所有 WP 需唯一 ID、depends_on 無環、exit/rollback/write_scope 非空且同時執行不重疊；Main 唯一 canonical writer。原 `KAF-W09–W11` HY 標籤標為 `LEGACY_LABEL_COLLISION_REPAIRED` 並保留 lineage。

## R-E12-14｜CKRS AIKD 契約化蒸餾方法層（E12-GAP-14）

AIKD 責任：`aikd-preview/evaluate/replacement-check`、批次（來源單批 4 MiB／256/128）、12-slot、三分母（source/intent/body coverage）、NRTV/Replacement Gate；只蒸餾文件知識，不改模型權重、不取代原文、不做 ML 訓練；AIKD 未實跑、語義真值/NRTV 未證，全部候選/HOLD；不新建第二蒸餾引擎。

## R-E12-15｜科學法位 T/R/QI/Q 與三種蒸餾（E12-GAP-15）

`scientific_stratum ∈ {T,R,QI,Q}`：T 文本/原典、R 古典/數理模型、QI 量子資訊候選、Q 量子物理候選；各 stratum 限制可進的 gate/下游，Q/QI不得自動升格物理結論。`distillation_kind ∈ {DOCUMENT_KNOWLEDGE,METHOD_CAPABILITY,MODEL_PARAMETER}`：文件知識（AIKD）、方法能力（Skills/演練）、模型參數（需 consent/rights/weights/訓練 gate，本輪 NOT_RUN/HOLD）。

## R-E12-16｜HQMCF namespace、profile_level、CT/MCF crosswalk（E12-GAP-16、LL-GAP-01/03/06/07）

- canonical namespace：`hqmcf-qfc-mcf`；舊 `HQMCF-QFC` 只作 alias，schema v2 profile regex 已改。
- `profile_level ∈ MCF-L0..L5` 或 `GENERAL`，與 `ir_level ∈ 0..4` 分欄；MCF 非第九 QF／非 IR／非第七 Kernel。
- `CT01–CT16` 是 QFC→QRF adapter 的 16 階段，不屬 E12-CTFE；QF01–08 canonical 責任見 SUNF v4 A10；HQMCF line 171/224 標籤衝突列 CR-KAF-10 由數學 reviewer/Owner 裁決；HQMCF gates 仍 FAIL-CLOSED。
- D0–D7↔IR0–IR4 完整表：D0 原文固定→IR0；D1 詞義→IR1；D2 關係/模式→IR2；D3 工程規格→IR2/3；D4 數理模型→IR3/4 申請；D5 AFC 生成→IR3/4 候選；D6 雙向追溯→IR2/3/4 視圖；D7 獨立准入→不放行新 IR，只產生 gate receipt。正式名稱/欄位 Owner 凍結前 HOLD，但不再假稱無定義。

## R-E12-17｜HY-LTK L01–L08 與候選分母（E12-GAP-17、LL-GAP-04）

| HY 類別 | E12-KAF facet/subtype | 邊界 |
|---|---|---|
| L01 Source Corpus | Data/Knowledge（metadata only） | private raw 不入庫 |
| L02 Semantic Lexicon | Knowledge（sense candidate） | 保留多義 |
| L03 Mapping | Knowledge/typed edge | 映射非真值 |
| L04 Relation & Rule | Knowledge/Algorithm | domain/assumptions |
| L05 Hypothesis & ADR | ResearchDecision | 不得直接 ACTIVE |
| L06 Counterexample | Knowledge（negative evidence） | 不得被平均抵銷 |
| L07 Validation | Code/Receipt refs | 不可升格 formal qualification |
| L08 Artifact Index | Function/Code/Data refs | index 不是 semantic truth |

候選分母：HY rc.2 `419 baseline + 161 delta → 533 effective records / 580 revisions`；`44 tests` 只 `PASS_LOCAL_CANDIDATE_SHAPE_ONLY`；10 stale patterns `HY-PAT-001..010` 阻斷匯出；`owner_ratification/source_truth/flywheel_net_gain/trusted_receipts=MISSING`；public commit `91a1148…` 只 `PUBLIC_CANDIDATE_SYNCED (not L5)`；不得與 E12-11+1 或 CKRS 32 REQ/64 cases 混算。

## R-E12-18｜12-EDD M01–M12 與八 record kind（E12-GAP-18、LL-GAP-05/08/10/12）

M01 Canonical Corpus、M02 Lexical Dictionary、M03 Semantic Ontology、M04 Relational Dictionary、M05 HPEI、M06 CTFE、M07 Function Dictionary、M08 Architecture Mapping、M09 Dynamics Dictionary、M10 Evolution Dictionary、M11 Evidence & Conflict、M12 Compilation & Assurance；全部映射至 E12-CRE 八責任與 KAF facet/WP（`deliverables/remediation/M01_M12_MAPPING.json`，no-orphan）。
八 record kind：`LEX`（Knowledge）、`REL`（Knowledge/typed edge）、`PAT`（Knowledge）、`ARC`（Architecture mapping/KAF crosswalk）、`IR`（CompileStageRecord）、`AFC`（AfcCandidate）、`CONFLICT`（Knowledge/conflicted）、`RECEIPT`（external Gate/Receipt ref）；KAF `record_kind` 必須保留，不可把 Conflict/Receipt 壓成普通 Knowledge。

## R-E12-19｜工具矩陣 167 項與狀態 machine contract（E12-GAP-19、TOOL-GAP-02..07）

完整 167 列見 `tool-technology-coverage-matrix.json`；全部名稱亦列於 `TOOL_REGISTER.md` 並附到到 SUNF v4/E12 v2。狀態映射為 `ADAPT_CANDIDATE/CONDITIONAL_CANDIDATE/SUPPORT_ONLY/EXPERIMENTAL_HOLD/NOT_RUN/REJECT_AS_CORE`；每列有 source_locator/role/status/anti_downgrade/repair/residual_hold；未安裝、未 probe 一律不得稱 QUALIFIED；TRC 缺 version/license/CVE/rollback → HOLD；`LightRAG/Graphiti` 不建議同時全量部署，標 REJECT_AS_CORE；Polars 未在來源出現，不加入。

## R-E12-20｜2026 外部研究與反方風險 ledger（E12-GAP-20）

`deliverables/remediation/EXTERNAL_RESEARCH_LEDGER.json` 列 ARIS、SuperARIS、Lab-Games、PhysClosureBench、OpenAI/研究監督風險、Jaynes/歷史研究邊界等；每列 source date/role/can support/cannot support/status=`RESEARCH_EVIDENCE_ONLY`/NOT_RUN；外部資料限方法/反證，不作本專案 benchmark、物理/歷史/意識證明或改善率。

## R-E12-21｜Owner Operating Contract（E12-GAP-21）

三層預授權：L1 唯讀研究（無 effect）、L2 受控工程（bound scope/TTL/budget/forbidden effects/rollback）、L3 Runtime effect（Owner 另簽 RUNTIME_EFFECT + AES/IAG + readback）。Owner 摘要需 goal/status/gaps/risks/next/owner_decisions/evidence refs；無人值守只可自動執行已列 bounded scope、遇不明/UNKNOWN/越權/預算超限/權利缺即停止並升級；UI 不是授權；Owner ACK/K0/Oracle/budget 仍 MISSING/HOLD。

## R-E12-22｜Engineering Methods Collection 與教程方法（E12-GAP-22）

新增 `EMC-WP01`：將 `source/AI教程_1208` 十卷分離為 Engineering Methods Collection（方法供體），需官方文件/版本/license/TRC/反例/退出條件；Vol-01..08 全部 NOT_RUN，逐項蒸餾未完成；不得直接搬 LangChain/LangGraph 完整 Agent 架構，不得把教程輸出作 canonical。

## R-E12-23｜CKRS tree digest 與 receipt 一致性（E12-GAP-23、LL-GAP-11、TOOL-GAP-08）

本輪 official mounted cache CKRS 0.7.0 tree = `0b37a6eedb6fdf697f80bc5369d35e63719f40d1fb9f109c85b3e81466f32f7c`（`OFFICIAL_LF`，`plugin_identity=ckrs@0.7.0`）；split workspace raw CRLF 歷史 `25df2984…` 與 v3 記錄 `266f35a8…` 只列 prior observation/drift note，不互比同一 variant；AES doctor `ckrs_live_binding.status=VERIFIED_READBACK`，AES `1.0.0`/AMBP `2026.12.23-r14`；工具收據在 `assurance/toolchain/`；不得把 digest 當簽章或 host attestation。

## R-E12-24｜跨文件 schema/verifier/acceptance/numeric 修補（G-RT-02/07/11/14/17/21/22/23/25/26/27/28/29）

- 四軸證據 hard AND：SUPPORTED 需 provenance=VERIFIED、semantic=VERIFIED、independence≠CONFLICTED/NOT_PERFORMED、challenge_required=true 時 challenge=RESISTED；MISMATCH/NOT_PERFORMED/PARTIAL 不得 SUPPORTED；v2 example 已改合法正例。
- 驗收鏈：新 `requirements_remediated.json` / `acceptance-register.json` / `intent-traceability-remediated.json` 全部 acceptance refs 以 `AC-GAUD-...` 存在且一致；舊 `AC--KAF-*` 雙 hyphen 錯誤不沿用。
- 來源反向：`SOURCE_REVERSE_AUDIT.json` 逐 locator 檢查存在/行號/quote；舊 `CLOSEOUT.md:1-12` 更正為 `:1-5`，版本引用與未完成引用分開；unresolved/broken 不得 ok。
- 數字單一 ledger：`research/numeric-ledger.json` 由 workspace 重算；source 65 檔/36,542,820 B/64 unique，global upgrade 82 檔/723,040 B（v1 83 為 drift 已修）；不把歷史 64/76 當現況。
- Schema subset validator 對 `allOf/anyOf/not/if-then` 實作並對未知 keyword fail-closed `UNSUPPORTED_SCHEMA_KEYWORD`。
- verifier 重算/檢查 live toolchain、manifest、tool matrix、traceability 16/24、requirements/acceptance、negative cases、source reverse、measured counts；舊 receipt 與新藍圖 bytes 不同步為 `STALE_RECEIPT`，本輪在最終 build 後重跑。
- Release 防護：gate/qualification 拒 legacy issuer_authority/fake refs；ReleaseDecision 需 `no_blocking_cr=true`、`no_stale=true`、六 conjunct evidence true、Owner ACK 綁 subject/scope、local_only_marker=false。

## R-E12-25｜真 OPEN_HOLD（非靜默降級）

Owner ACK/K0/Frozen Oracle/名冊 rights、E12-KAF 實際 Registry 實作、E12-CRE runtime、SUNF Runtime/product LKG、actual provider effect/readback、cryptographic signatures/principal registry/COI、HY private corpus/L3–L5、HQMCF gates/IR4、A0–A4/B0–B4 實測、工具安裝/TRC/Lean/pytest 全量、12-EDD 11+1 原典全量 rights；全部保持 `OPEN_HOLD`。本輪只修可由文件/schema/harness/真正 local test 修補的缺口，不把 local PASS 寫成產品 qualification/release。
