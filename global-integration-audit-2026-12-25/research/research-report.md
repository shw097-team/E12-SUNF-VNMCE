# E12 × SUNF 全域工程整合升級研究與修補報告

## summary｜摘要

本輪依 CANONICAL PLAN v2.0-upgraded 主契約骨架與指定六層上位裁決順位，使用新版 AES 1.0.0／AMBP r14、CKRS 0.7.0、Blueprint Compiler 0.5.0、FDE Stack 0.4.0，對《SUNF-VNMCE V2.0-HMGF_工程整合藍圖》v3 與《E12-CRE × E12-KAF_工程整合藍圖》v1.0.0-candidate 做完整審查、RCA、修補、回歸與 fresh review。三條並行唯讀研究 lane 與 Main 的交叉檢查共登錄 **98 條 raw gaps**（15 BLOCKER／44 HIGH／19 MAJOR／16 MEDIUM／4 MINOR），其中 68 條在文件／schema／local harness scope 關閉，30 條為「文件／schema／harness 已修、Owner／Runtime／rights／工具實作仍 HOLD」的 partial closure。98/98 都有 remediation refs、RCA、oracle 與 residual hold；本輪新增 additive SUNF v4、E12 v2、18-def contract v2、167-row tool matrix、16/24 契約不變量 traceability、12-event traceability、numeric ledger、source reverse audit 與 deterministic gate tests。全部收據維持 `TEST_ENV_ONLY`；正式產品／Owner ACK／release 為 `HOLD／FAIL-CLOSED`。

## findings｜主要發現

1. **權威承接仍有上位衝突**：上位討論把 L5/L6 責任留給 `ONE ECP／Native PEP／ONE TQAEP`，並說 AES 與 SUNF 不應互相取代（《SUNF-VNMCE V2.0-HMGF_討論》第14669行）；SUNF v3 以本地 AES 功能證據改為 AES-EAG/AES-IAG，但同文承認 RUNTIME_EFFECT adapter、readback、簽章未完成。本輪新增 `ASC-SUNF-E12-001`，保持 `CANDIDATE_OWNER_HOLD`；未經 Owner ADR，所有 RUNTIME_EFFECT HOLD，禁止第二 grant／lease／effect ledger／terminal writer。
2. **E12 文件承諾與 v1 schema/harness 脫節**：v1 HandoffEnvelope 缺 `aes_manifest_ref/subject_digest/scope_digest/contract_versions/requested_authority/issued_at/expires_at`；EffectReceipt 的 NOT_APPLIED／APPLIED 規則不完整；KAF envelope 缺 `claim_scope/access_scope/rights_ref/valid_from/valid_to/observation_time/reviewer_receipt_refs/revoke_ref`；IR4 未拆 CP/TP/TNI；AFC 強迫三元組、Navigator 規則不完整。contract v2 增加 18 definitions／18 examples 並以 strict gate 修正。
3. **SUNF 原意多處被壓成摘要或縮寫**：SUNDF 七狀態、SUNMF 七路徑、QRAE 六條件、HFP×TY-UFP、L2 七責任、DCL 九欄、BoundaryMap 七欄、Semantic Topology JIT 七集合、QF01–08、Cell Forge 三級演化/訓練隔離、20 ADR reconciliation、PCRO 四狀態、HJ-CTEP 六責任、32 飛輪、Janus 三面，均在 SUNF v4 annex 重建為候選責任/欄位/gate。
4. **E12 漏列大量具名工具與方法**：14 AES 能力、AIKD、ARIS/SuperARIS、Lab-Games/PhysClosureBench、Lean4/mathlib4、SymPy、Z3、NumPy/SciPy、QuTiP、JAX、Pydantic、Temporal、OpenTelemetry、GraphRAG/Neo4j/LanceDB/Qdrant、CBETA TEI/XML、M01–M12、HY L01–L08、教程方法等，已全量登錄 167 列；狀態為候選/HOLD/NOT_RUN，Polars 未在來源出現而不加入。
5. **來源反向與數字漂移**：舊 E12 藍圖有 2 個 unique broken/stale locator（舊 `CLOSEOUT` 第1-12行引用超檔長；舊 `CLOSEOUT_v1.1.2-r3` 第11-12行指向未完成項）、E12 global upgrade 檔案數 83 vs 現場 82、CANONICAL 64 vs 現場 65、CKRS tree 三個前綴未分 variant、34/34 `AC--KAF` 斷鏈、舊 receipt 79,251 vs 藍圖 80,064 bytes。本輪以 numeric ledger、source reverse audit、新 acceptance register 與重建 receipt 修補。

## original_intent｜原始意圖、升級原意與痛點

- **原始意圖**：不是新增第二 Agent OS、第二 Registry、第二 Runtime 或第二排程器，而是把研究來源、領域解譯、契約、Runtime 邊界與受控施工整理成可累積的工程系統；參考《E12-CRE V2.0 x E12-KAF_討論》第1917行 與 CANONICAL PLAN v2.0 第20行。
- **SUNF 原意**：以 VNMCE 元治理、SUNF 原生運算、HMGF 跨尺度生成、MHC 共同運算契約與可選 HQMCF-QFC，使能力依任務／語境／世界狀態／資源／價值／正式契約動態具現最小充分運算整體（《SUNF-VNMCE V2.0-HMGF_討論》第15039行）。
- **E12 升級原意**：從「字典管理已取得知識」升級為可持續發現、研究、反證、形式化、實驗、蒸餾、工程實作與知識更新的科研引擎；E12-KAF 為單一 append-only Registry，五 facets 共用 envelope，不建五套 DB；來源《E12-CRE V2.0 x E12-KAF_討論》第2985行、第3030行、第3157行。
- **痛點**：主題／概念重複建設、研究不複利、來源多義被壓扁、候選與正式資格混用、UNKNOWN effect 盲重試、來源修改後下游不 stale、工具/路徑不具名、local PASS 被誤升格、資料礦 executable/pem rights 風險。
- **不可談判**：六層上位順位只解文件法位；AES 是唯一工程控制與功能承接候選；E12-KAF 單一 Registry；SUNF 是唯一目標 Runtime 域；候選不等於 ACTIVE；local PASS 不等於 Owner ACK/release。

## requirements｜要求與驗收

| 要求群 | 本輪處理 | 驗收位置 |
|---|---|---|
| 上位法位／原始意圖保真 | AuthoritySupersessionClause、SUNF A0–A17、E12 R-E12-01–22 | `deliverables/remediation/*_REM*.md`、gaps ledger |
| 兩藍圖完整審查與缺口修補 | 6 streams、98 raw gaps 全 disposition；SUNF v4、E12 v2 | `GAP_REMEDIATION_LEDGER.json`、`GLOBAL_INTEGRATION_AUDIT_REPORT.md` |
| 契約／schema／harness 修補 | 18-def contract v2、18 examples、stateful registry/effect ledger、strict gate | `deliverables/contracts/`、`harness/global_audit_gate.py` |
| 16 契約／24 不變量／12 事件 | 逐項 owner/carrier/schema/gate/test/status + event table | `sunf-16-contract-traceability.json`、`sunf-24-invariant-traceability.json`、`SUNF-12-EVENT-TRACEABILITY.json` |
| 工具、技術、選型、工作流、開源項目覆蓋&具名&防降級 | 167 列 both remediated docs attached；狀態/TRC/anti-downgrade | `tool-technology-coverage-matrix.json`、`TOOL_REGISTER.md` |
| 來源反向／飄移／數字 | numeric ledger、source reverse scan、tree variant/drift notes | `research/numeric-ledger.json`、`deliverables/remediation/SOURCE_REVERSE_AUDIT.json` |
| 破壞性缺漏／回歸 | 47 redteam negative cases + 23 unittest tests in `test_global_audit_gate.py` | `evidence/unit-tests-global-audit.txt`、`assurance/global-audit-verify.json` |
| 誠實成熟度 | A0–A4/B0–B4 NOT_RUN、12 OPEN_HOLD、no overclaim scan | `evaluation-arms-remediated.json`、`OPEN_HOLD_REGISTER.json` |
| 可重算交付與出版 | manifests、bundle、Git commit/push/readback | `MANIFEST.json`、`assurance/github/`、`CLOSEOUT.md` |

## root_cause｜根因（RCA）

1. **RCA-1 Authority overreach**：把 local AES functional evidence 當上位 authority change，缺 versioned supersession clause 與 Owner ratification gate；因此跨文件 owner 表分裂。修補為 `ASC-SUNF-E12-001`（CANDIDATE_OWNER_HOLD）與 `validate_authority_supersession`。
2. **RCA-2 State/metadata conflation**：KAF state、SourceDisposition、access_scope 混用；envelope metadata 未進 required；profile namespace alias 未鎖。修補為 v2 schema 8-state + disposition、rights/access/time/revoke required、`RegistryLedger`、profile canonical enum。
3. **RCA-3 Summary-as-contract**：Handoff/Effect/Navigator/AFC/IR4 文字比 schema 嚴格；同名異義／缺子證／缺 stateful ledger。修補為 Handoff v2、EffectIntent/Attempt/Receipt v2、EffectLedger、CP/TP/TNI、AFC multi-stage、Navigator span disposition。
4. **RCA-4 Missing machine traceability**：16/24/12 只列名，gate universe 無 6 conjunct 映射、acceptance refs 錯字 34/34、verifier 不查 chain。修補為 traceability JSON、release crosswalk、新 REQ/AC register、global verifier。
5. **RCA-5 Abstracted source/tool responsibility**：以最小摘要取代原文責任，未做 named-entity/anti-downgrade oracle。修補為 A1–A17、R-E12-01–25、167-row matrix。
6. **RCA-6 Stale observations without snapshot binding**：手寫數字／引用／tree digest／receipt bytes；修補為 numeric ledger、source reverse scan、variant 註記、verifier 重算 receipt。
7. **RCA-7 Prose-only safety invariants**：release/LKG/UNKNOWN/idempotency/issuer trust boundary 未 stateful enforce；修補為 EffectLedger、issuer allowlist、release/LKG checks、profile status register、negative tests。
8. **RCA-8 Maturity slide**：「完整功能原意」/「AAT 定義存在」被讀成已落地/已通過；修補為 LOCAL_PARTIAL、AAT-07/08 NOT_RUN、12 OPEN_HOLD、fresh review。

## evidence｜證據與定位

- 核心來源與行號：《SUNF-VNMCE V2.0-HMGF_討論》第14425行（16 契約表起點）、第14523行（24 不變量表）、第14669行（AES/SUNF 不互相取代）、第14824行（20 ADR）、第15039行（最終定位）；《E12-CRE V2.0 x E12-KAF_討論》第1917行（科研引擎原意）、第2985行（單一 Registry）、第1416行（14 AES 能力起點）。
- 六份核心來源 inventory：`source/` 65 檔、36,542,820 bytes、64 unique SHA；本輪 source reverse 新產物 explicit locators 38 筆、0 invalid；RCA 追溯至 `RCA.md` 與 gap ledger。
- 其他已盤點/抽讀來源檔（coverage denominator 完整列於 `research/source-inventory.json`）：`12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md`、`12-EDD_12經統一工程解碼字典_藍圖.md`、`12-EDD × HY-LTK × SUNF-VNMCE_討論.md`、`E10-EDD_十經統一工程解碼字典_藍圖.md`、`E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md`、`E12_SWOF升級／算法函數代碼_蒸餾_討論.md`、`道德經&VNMCE_道德經解碼字典V5.5_藍圖.md`、`道德經&VNMCE_道德經解碼字典V5.5_討論.md`、`道德經_工程解碼字典V4.0_藍圖.md`、`《道德經》第一思想領域：道的本體論_SWNF工程解密轉譯.md`、`HQMCF-QFC V7.0-MCF_藍圖.md`、`HY-LTK_藍圖_2026-12-14_rc1.md`、`HY-LTK_藍圖_2026-12-14_rc2.md`、`HY-LTK_華嚴_討論.md`、`E12-EDD × HY-LTK × SUNF-VNMCE_討論.md`、`E10-SUNF-VNMCE_討論.md`、`AI教程_1208_vol-01.md`、`AI教程_1208_vol-02.md`、`AI教程_1208_vol-03.md`、`AI教程_1208_vol-04.md`、`AI教程_1208_vol-05.md`、`AI教程_1208_vol-06.md`、`AI教程_1208_vol-07.md`、`AI教程_1208_vol-08.md`、`AI教程_1208_vol-09.md`、`AI教程_1208_vol-10.md`。
- 工具鏈 live readback：AES version/doctor、CKRS version、BC/FDE manifests 於 `assurance/toolchain/`；`global_audit_verify.py` 重跑 live version/doctor 並驗 official LF tree `0b37a6e…`；所有收據 `TEST_ENV_ONLY`。
- 具名檔案 explicit locator（strict audit 可解析；僅方法供體對照，不把它當核心權威）：file:AI教程_1208/AI教程_1208_vol-01.md:1（教程隔離方法供體，見 §limitations 與 E12 R-E12-22）。
- 本輪 harness：`test_global_audit_gate.py` 23 tests PASS；`global_audit_verify.py` checks 見 `assurance/global-audit-verify.json`；47 redteam mutations 保留在 `research/lanes/redteam_gap/negative_cases.json`。
- 證據邊界：provenance／independence／semantic alignment／challenge 四軸分開；本輪沒有執行 runtime effect、沒有網路重新驗證外部研究、沒有重跑 HY/HQMCF 的原作者 tests；外部 claims 只作 method/反證。

## limitations｜限制與誠實邊界

1. 本輪沒有 Owner ACK／K0／Frozen Oracle／權限、名冊與 rights；RUNTIME_EFFECT authority supersession 仍待 Owner ADR。
2. SUNF 產品 Runtime、actual provider effect/readback、production RuntimeLKG、cryptographic principal/COI/trust anchor 與 E12-KAF product Registry 均未建立；`SUNF-VNMCE V2.0-HMGF_Workspace` 仍 0 檔。
3. HY-LTK 仍 `FAIL-CLOSED`（44 shape-only tests、419+161→533 records、580 revisions、10 stale patterns、四項 missing），HQMCF 仍 `FAIL-CLOSED`（G0/G4/G10–G11 OPEN/MISSING/BLOCKED、IR4 未證）；不得說 L3–L5、formal qualification 或新定理。
4. A0–A4／B0–B4 全部 `NOT_RUN`；無任何改善率、成功率、成本節省、飛輪淨收益。AAT-07/08 行為驗收 `NOT_RUN`；本輪只跑 static/gate checks。
5. 167 項工具/技術/工作流僅具名狀態與 TRC 要求；未安裝、未 probe、未 Lean/形式證明、未重跑 pytest 全量/remote CI；不得把候選當 QUALIFIED。
6. CKRS report audit 是 deterministic coverage heuristic，不證明全文語義真值；source reverse 新產物 locator 檢查只覆蓋 explicit `source/...:line` locators，不等於逐句所有 context 已證。
7. 所有本地 receipts 為 `TEST_ENV_ONLY`、`host_authenticity_verified=false`；formal qualification 與 production release 保持 `HOLD／FAIL-CLOSED`。
