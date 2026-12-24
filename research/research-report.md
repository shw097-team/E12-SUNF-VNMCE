# SUNF-VNMCE V2.0-HMGF 工程整合研究報告

**Goal**：`G-SUNF-VNMCE-V2-HMGF-BLUEPRINT-20261224`｜**Plan**：`P-SUNF-VNMCE-V2-HMGF-BLUEPRINT-R1`｜**日期**：2026-12-24（Asia/Taipei）  
**研究模式**：CKRS 0.7.0 adaptive＋OutcomeJIT O0–O8，四條唯讀子代理 lane，Main 單一 canonical writer。  
**狀態**：研究整合 `COMPLETE（LIMITED）`；架構 `RECOMMENDED`；方案 `CANDIDATE`；正式產品 `HOLD`；正式發布 `FAIL-CLOSED`；本機收據 `TEST_ENV_ONLY`。

## Findings 核心發現

1. **責任邊界已可唯一收斂**：Owner 保留意圖／K0／Frozen Oracle／最終升格；AES 是唯一工程控制面；AES-CKRS 是唯一研究／證據服務；12-EDD／E12-CTFE 是單一領域語義／能力編譯候選；E12-KAF 是單一 Registry；PA-ASES／FDE 是受權施工與唯一 canonical writer；SUNF-VNMCE 是唯一 Runtime；ONE ECP／Native PEP 是唯一正式作用准入；ONE TQAEP 是唯一獨立驗收；LKG 是不可變快照，不是行為者。不得新增第二 Runtime、第二 Registry、第二 IR、第二 ECP、第二 TQAEP 或第二排程器。
2. **Handoff 只能是型別化申請**：`HandoffEnvelope` 必要欄位採 strict union：`handoff_id/from_domain/to_domain/work_order_ref/subject_digest/scope_ref/scope_digest/contract_versions/mapped_types/inputs/outputs/evidence_refs/open_crs/requested_authority/authority_granted/issued_at/expires_at`。`authority_granted` 必須為 `false`，禁止夾帶 grant／lease；`requested_authority` 不會因交接而擴張；接收端另有原生 mapper、strict decode、digest/scope/version 重驗與 ONE ECP 准入。
3. **Effect／Readback 必須閉環**：作用前先寫 `EffectIntent`；`EffectReceipt.observed_outcome ∈ {APPLIED,NOT_APPLIED,UNKNOWN}`。`APPLIED` 必須有 actual `readback_ref/readback_digest/readback_observed_at/provider_receipt_ref`；缺任一為 `SAFE_HOLD`。`UNKNOWN` 或 timeout 只對帳、禁止重送。只有經證實 `NOT_APPLIED` 可在同一 `effect_id/idempotency_key/payload_digest/scope_digest` 下做一次有界重試；同鍵異 payload／scope 為 `QUARANTINE`；已 `APPLIED` 同鍵同 payload 為 `IDEMPOTENT_NOOP`。
4. **ONE ECP／Native PEP 與 ONE TQAEP 分開**：正式作用准入公式為七項硬 AND：`IdentityValid ∧ GrantValid ∧ ScopeValid ∧ FreshnessValid ∧ LocalAdmission ∧ ResourceAvailable ∧ InvariantValid`；不得以價值分數或平均抵銷，AES 工程 Grant／LaneLease 不能替代 Runtime permit／lease。TQAEP 須以 canonical principal 分離、簽章、exact case set、無 skipped、有效期限、scope/digest 綁定與四軸 AND 驗收；作者／共同作者／同一 principal 自簽無效。Release 是所有必要 gate、Owner ACK（綁 subject/scope）、無 local-only、無 stale／blocking CR 的 AND。
5. **LKG 是演練出來的，不是宣稱的**：`LKGManifest` 須包含 immutable snapshot、manifest digest、version pointer、effect ledger ref、history ref、`restore_tested`、`restore_readback_ref/digest/observed_at`、rollback ref。Rollback 先停新作用、撤 lease／發新 fencing token、保存 effect ledger、對帳 UNKNOWN、隔離還原、重算 digest、唯讀入口 readback、原子切換版本再獨立 review。未實機演練前不得宣稱 production LKG／可回滾。
6. **下位 Profile 均只能從屬**：12-EDD 是一套 IR0–IR4、雙階段 E12-CTFE、AFC 候選與 Navigator；HY-LTK rc.2 是華嚴參考候選，`FAIL-CLOSED`、`owner_ratification/source_truth/flywheel_net_gain/trusted_receipts=MISSING`、10 stale patterns；HQMCF V7 是 QF01–08 固定功能族／MCF profile／math guard，`FAIL-CLOSED`，MCF 非第九 QF、非第七 Kernel、非第二 IR；道德經只提供局部觀測／表示／譜系等工程語彙，不證明物理或歷史形上主張。
7. **紅隊將 local PASS 風險具體化**：安全 lane 列 R-01–R-20 與 44 待實作 negative cases；Main 已把 scope_digest、issuer principal 分離、Owner ACK subject/scope 綁定、LKG effect ledger 與 skipped cases 硬化進 schema v1.2 與 harness。local harness 60 tests 只證明結構拒絕能力，不是產品測試 PASS。
8. **完整藍圖已交付**：`deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` 共 16 章（§0–§15），包含五個上位契約、16 契約、24 不變量、12 族 AFC、M/N/L/R 與 16 WP 施工 DAG、A0–A4、T01–T20、20 紅隊風險、CR/HOLD 與最小垂直切片。所有正式 Runtime、TQAEP、LKG、Owner ACK 與 A0–A4 仍未成立。

## Evidence 證據

- **上位裁決與定義**：`SUNF-VNMCE V2.0-HMGF_討論.md:15039-15048` 定義 Holonic Manifold Native Architecture；`:13461-13541` 列 L0–L7；`:14429-14446` 列 16 契約；`:14523-14550` 列 24 不變量；`:14552-14567` 給七項 Permit；`:14654-14669` 區分 AES 施工控制與 SUNF 運行控制。
- **SUNF 驗收與 lifecycle**：`SUNF-VNMCE V2.0-HMGF_討論.md:14202-14219` 列 PER 分型與 Re-charting 程序；`:14754-14763` 列四軸驗收；`:14804-14815` 列 Release AND 公式；`:14515-14517` 警告外部效果不能只靠事件重播。
- **CANONICAL 骨架**：`CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:239,261,263-274,297-315` 明列單一控制面／Runtime、狀態詞彙、append-only／STALE、handoff 不授權、EffectReceipt 無 readback 不結案；`CANONICAL_PLAN.md:328,339-341,487-500,530-534` 為 previous effect/LKG 細則。
- **工程雙域**：`E12-CRE V2.0 x E12-KAF_討論.md:1167-1181`「工程驗收與產品驗收各守其權威」；`:1368-1374` ExecutionGrant／AcceptanceReceipt／Engineering LKG；`:1683` 不能因上游 Agent 評估通過就放行下游作用；`:1738` E12／SUNF 獨立 TQAEP 與正式升格「未完成」。
- **領域藍圖**：`12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:76` 唯一 canonical writer 與 TQAEP；`:197` HY adapter 只讀；`:306-314` effect timeout→UNKNOWN_EFFECT、reconcile、TQAEP 與 LKG。
- **HY-LTK 邊界**：`HY-LTK_藍圖_2026-12-14_rc2.md:7` HIGH-RETENTION／APPEND-ONLY／FAIL-CLOSED；`:10` 最終正式釋出 FAIL-CLOSED；`:136` HY-LTK 不主持派工、不運行模型、不訓練、不授權、不發布；`:146-163` D06／D07；`:369` 本地 shape 可交付但正式發布 FAIL-CLOSED；`:388-389` release FAIL-CLOSED／owner_ratification MISSING；`:431-432` shape-only／44 tests；`:507` flywheel_net_gain MISSING；`:863` 10 stale patterns。
- **HY-LTK lineage**：`HY-LTK_藍圖_2026-12-14_rc1.md:5-6` Blueprint ID／rc.1；`:129` 研究資料庫非第二權威，現行參考程式只是本地候選；`:140` L06 counterexample；`:144` envelope／stable_id／revision／parent_digest；`:150` 六型映射；`HY-LTK_華嚴_討論.md:1402` 全文掃描不等於逐行專家語義審查；`:15767` 全部為工程規劃尚未寫入正式藍圖。
- **HQMCF 邊界**：`HQMCF-QFC V7.0-MCF_藍圖.md:6-13` FAIL-CLOSED／物理歷史 UNVERIFIED；`:77` MCF profile namespace、不創第九 QF、不新增第七 Kernel、IR4 需 CP/TP/TNI；`:235` 缺 domain 即 INSUFFICIENT_BRIDGE；`:1735` prototype level 4 回傳 INSUFFICIENT_BRIDGE；`:426` MCF-G0 缺卷不 PASS；`:709` G4 MISSING_NEW_THEOREM。
- **12-EDD 邊界**：`12-EDD_12經統一工程解碼字典_藍圖.md:7` FAIL-CLOSED／CANDIDATE／HOLD；`:113` 單一邏輯字典、11+1 Profile、一套 E12-CTFE、兩次解碼；`:198` D0–D3／D4–D7 與 IR0–IR4；`:344` E01–E14 exact gate；`:332` EDD-G01 MISSING。
- **四條獨立子代理 lane**：`research/lanes/sunf_upper/REPORT.md` 56 條定位＋result.json；`research/lanes/e12_engineering/REPORT.md` 46 條定位；`research/lanes/lower_profiles/REPORT.md` 50 條定位；`research/lanes/assurance_redteam/REPORT.md` 20 findings／44 negative cases。四者互不重疊寫入，Main 統合。
- **本輪可重算收據**：`research/source-manifest.json`（六核心＋六 lineage 之 bytes/lines/SHA-256）、`research/session-inventory.json`（source 64／35,128,846；資料礦 2,953／407,955,505；HY workspace 5,796／770,325,182；SUNF workspace 0）、`research/jit-state.json`（O0–O8＋動態 O1b/O3b）、`research/report-audit.json`（strict coverage）、`deliverables/contracts/sunf-hmgf-contract-v1.schema.json`（11 strict definitions）、`evidence/unit-tests.txt`（60 tests OK）、`assurance/sunf-verify.json`（`TEST_ENV_ONLY`）。

## Limitations 限制

1. **來源覆蓋有限**：六份核心文件與四個前 RUN 為 hash/bytes/lines 清冊與關鍵定位；資料礦 2,953 檔、HY workspace 5,796 檔與 `source/` 其餘 58 檔只計數／分類／重點查核，未逐檔權利、供應鏈或語義審計。CKRS report-audit 的 strict coverage 僅 heuristic，不能證明全文逐句已讀或語義真值。
2. **沒有正式 Owner 核准**：K0、Frozen Oracle、repo commit、版本名冊、預算與 release 未由 Owner 簽署；本輪只是研究與候選工程方案，`Owner ACK=MISSING`。
3. **SUNF 尚未實作**：`SUNF-VNMCE V2.0-HMGF_Workspace` 為 0 檔；無正式 MHC Runtime、ONE ECP／Native PEP、ONE TQAEP、effect ledger、real readback、LKG snapshot 或 restore drill。所有 LKG／Runtime 內容為候選契約。
4. **Profile 正式狀態受限**：HY-LTK rc.2 正式發布 FAIL-CLOSED、僅 44 local shape tests 自述且本輪未重跑；HQMCF V7 FAIL-CLOSED、G4 無新定理且 101 tests 未重跑；12-EDD EDD-G01–12 MISSING；11+1 名冊／edition／rights 未凍結。
5. **A0–A4／B0–B4 全部 NOT_RUN**：沒有 matched-budget、holdout、盲評、rollback 成功率或成本資料，因此不宣稱任何效率、成功率、成本節省或飛輪淨收益百分比。
6. **安全紅隊負向案例尚未全部實作到產品**：本輪僅實作 60 個結構／契約 unit tests，紅隊 44 案為設計清單；R-01–R20 的產品級 enforcement、真正簽章、principal registry、distributed transaction、provider idempotency 與 observability 尚未建立。
7. **不得宣稱**：formal qualification、J5、host attestation、production release、新量子／物理／意識定理、古代作者為 AI、量子實機、Lean 證明、第二 Runtime／Registry／IR，或任何未實測的效能改善。
8. **JIT／HARNESS 邊界**：JIT O4 gap→O1b/O3b→O6 challenge 全屬本機研究與結構 refusal 驗證；CKRS audit、AES doctor、unit tests 與 bundle digest 都不能替代 TQAEP 或 Owner 最終升格。

## 結論

本輪完成了可重算、可審計、可拒絕錯誤的 SUNF 上位契約收斂與工程整合藍圖：從單一 Runtime／單一控制面／單一 Registry／一套 IR 出發，明確定義 Handoff、Effect/Readback、ONE ECP/Native PEP、ONE TQAEP、LKG 與責任邊界，並以 strict schema、60 tests、bundle、JIT 與 red-team controls 保留拒絕能力。**架構方向可採納為下一步工程基線；正式 Runtime、產品資格、Owner 核准與 production release 仍全部 HOLD／FAIL-CLOSED。**
