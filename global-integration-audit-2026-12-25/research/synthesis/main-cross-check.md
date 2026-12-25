# Main Cross-Check｜已自行確認的結構性缺口（待與 lane 結果合流）

> 本檔為 Main 直接讀取原檔所得的中繼帳，不是最終 gap ledger；最終 ID／severity 以 `deliverables/GAP_REMEDIATION_LEDGER.json` 為準。

## M-01 權威承接未在 E12 藍圖正式取代 CANONICAL 舊名

- CANONICAL `:22` 把 `ONE ECP／Native PEP、TQAEP` 與 SUNF 並列為 Runtime／作用／驗收權威；`:234-235` 架構圖與 `:252` 權威矩陣重複；`:315` 說 SUNF 准入由 `ONE ECP／Native PEP／TQAEP` 決定。
- SUNF v3 `§4.1/§4.3/§4.5` 已改以 AES 1.0.0 的 AES-EAG／AES-IAG 功能承接，舊名只作 legacy alias；但 E12 藍圖 `§04/§05` 只列 AES 工程控制，未正式記載「本版如何裁決 CANONICAL 舊名條款」，僅在 Appendix B 列 alias；`§05.2` 的 Admission/Assurance 也未直接寫 AES-EAG／AES-IAG。
- 影響：讀者可能把 E12 所承接的 CANONICAL 讀成仍存在第二 ECP/TQAEP authority；與上位 SUNF v3 反漂移要求衝突。
- 修補：在 E12 remediated v2 新增「Authority Supersession & Legacy Alias Clause」，逐條標 CANONICAL `:22/:234-235/:252/:315` 被 SUNF v3 功能承接取代（不是新增 authority）；所有 Runtime 流程圖改 AES-EAG／AES-IAG；Appendix B 保留 alias。

## M-02 E12 §7.3 的 KAF state 值不在自己宣告的 8-state enum

- E12 藍圖 `:373` 定義 `RAW|CANDIDATE|SUPPORTED|QUALIFIED|CONFLICTED|STALE|REJECTED|SUPERSEDED`。
- 同檔 `:472` 寫 `state=SUPPORT_ONLY`、`:473` 寫 `state=QUARANTINED_CANDIDATE`、`:474` 寫 `state=SUPPORT_ONLY`；三者均不在 enum；`e12_gate.py:4` RECORD_STATES 也不含，任何上述 record 會被 `KAF_STATE_INVALID` 拒收。
- 影響：HY 吸收表若按字面建 record 即被自己的 gate 拒收；亦可能鼓勵私自擴充狀態 enum。
- 修補：KAF `state` 只用 8 enum；把 `SUPPORT_ONLY`／`QUARANTINED_CANDIDATE` 改為獨立欄 `disposition` 或 `maturity_tag`（`CANDIDATE` + `disposition=SUPPORT_ONLY|QUARANTINED`），並加 schema/negative tests。

## M-03 KafRecordEnvelope v1 缺少 CANONICAL 必要 envelope 欄位

- CANONICAL `:273` 明列 Record envelope 必要欄：`stable_id/profile/revision/parent_digest/kind/claim_scope/sources[]/typed_dependencies[]/status/access_scope/rights_ref/valid_from/valid_to/observation_time/reviewer_receipt_refs/revoke_ref`。
- E12 藍圖 `:370` 把 `valid_from/valid_to/observation_time/recorded_at` 只列「建議擴充」並丟入 CR-KAF-04；schema `KafRecordEnvelope` required (`e12...schema.json:168-184`) 沒有 `claim_scope/access_scope/rights_ref/valid_from/valid_to/observation_time/reviewer_receipt_refs/revoke_ref`。
- 影響：權利不明、越 scope 或過期 record 可通過 schema；撤回無法以欄位強制；E12 藍圖聲稱承接 canonical 但未落實其必要欄。
- 修補：新增 additive schema v2，列上述欄為 required（可空陣列／null 但欄位不得缺），對 `rights_ref` 非空與 `revoke_ref` 條件做 semantic gate；保留 v1 為 legacy，v2 negative tests。

## M-04 E12 HandoffEnvelope schema 比其 §5.2 上位契約弱

- E12 藍圖 `:303` 要求 `aes_manifest_ref`、subject/scope digest、contract versions、`GEN2_ONTOLOGY_V3`、mapped types、TTL、open CRs、`authority_granted=false`。
- schema `HandoffEnvelope` required (`e12...schema.json:495-510`) 只有 `handoff_id/from_domain/to_domain/ontology_version/scope_ref/mapped_types/records/ttl_seconds/authority_granted/cr_refs`；缺 `aes_manifest_ref/subject_digest/scope_digest/contract_versions/open_crs/requested_authority/issued_at/expires_at`；`e12_gate.py:validate_handoff` 也未檢查上述欄位與禁止 grant/lease。
- 影響：destructive omission 可直接把 `aes_manifest_ref` 刪掉仍過 v1 schema/gate；與 SUNF v3 `§5.2/§5.5` 不一致。
- 修補：schema v2/Handoff strict gate 全面對齊 SUNF v3 必要欄與拒絕矩陣，加入 negative tests（缺 manifest、digest、scope、class、grant、lease、expired、unknown field）。

## M-05 E12 EffectReceipt schema/gate 過弱且與 SUNF v3 不對齊

- E12 藍圖 `:304` 要求 mission/effect/attempt、idempotency、provider/readback digest/time、reconcile evidence。
- schema `EffectReceipt` required (`e12...schema.json:566-580`) 只有 `effect_id/mission_id/attempt_id/status/disposition/readback_digest/actual_outcome/reconcile_ref/retry_count`；缺 `idempotency_key/payload_digest/scope_digest/provider_receipt_ref/readback_ref/readback_observed_at/reconcile_evidence_ref`；`validate_effect_receipt` 不驗 provider receipt、readback timestamp、idempotency conflict、UNKNOWN just reconcile-only semantics（只檢查 reconcile_ref）。
- 影響：`APPLIED` 無 provider receipt/time 可通過；同 key 異 payload 衝突與 NOT_APPLIED 的 evidence 條件之狀態機缺口未被 v1 gate 拒絕。
- 修補：schema v2/Effect gate 對齊 SUNF v3 `§6.1/§6.3–6.4`；新增 stateful idempotency conflict、UNKNOWN 不可 retry、APPLIED readback triple、NOT_APPLIED evidence 測試。

## M-06 16 契約／24 不變量在 E12 只列名，沒有逐項映射

- E12 藍圖 `:311` 明言 16 契約「本藍圖不宣稱全量機讀落地；16→schema 映射仍列 CR-KAF-06」；`:319-321` 24 不變量只一行摘要；沒有逐項 owner→contract/schema→gate→test→evidence 表。
- SUNF v3 `§9.1/§9.2` 有逐項表，但仍是文件層；`sunf_gate.py` 沒有 16-contract 結構驗證器（只 `CellProfile`? 無）。`16 contracts` 與 `13 definitions` 的差三項亦未明列。
- 影響：E12 藍圖 G-KAF-05 說承接 SUNF，但需求覆蓋矩陣在 16/24 上斷鏈；destructive omission 無法被本輪 harness 抓到。
- 修補：產出 `deliverables/remediation/sunf-16-contract-traceability.json` 與 `sunf-24-invariant-traceability.json`，對每契約/不變量指定 owner、native target、mapped type、schema/field、gate、test、status；E12 v2 插入表；harness 驗證 16+24 完整與無未映射。

## M-07 E12 缺少具名工具／技術／工作流完整矩陣（多個來源具名項目消失）

- E12 討論具名：ARIS、SuperARIS、Lab-Games、PhysClosureBench、CKRS AIKD、AES EDL、NumPy、SciPy、Lean 4/mathlib4、Z3、SymPy、QuTiP、JAX、Pydantic、Temporal、OpenTelemetry、Neo4j、LightRAG、Graphiti、LanceDB/Qdrant、CBETA TEI XML、mise/uv、LangChain/LangGraph/Smith 等（各見來源行號；由 lane 報告補全）。
- E12 藍圖 `§1.6` 只列 Git/Markdown/TEI、SQLite FTS5、CKRS/QMD、Tree-sitter/ctags/SCIP、Parquet/DuckDB、Docling/GROBID、NetworkX/GraphRAG/Python unittest；對上述多數具名工具完全未出現（次數 0），且未區分 ADOPT/ADAPT/SUPPORT_ONLY/EXPERIMENTAL/REJECT_AS_CORE/NOT_RUN。
- 影響：工具選型覆蓋與防降級審查失敗；後續團隊可能重造輪子或誤把實驗性工具升格。
- 修補：新增 `deliverables/remediation/tool-technology-coverage-matrix.json` 與兩藍圖附錄；每項列 source locator、role、target status、anti-downgrade 判定、TRC gate、Owner 解鎖條件。

## M-08 E12 與新工具鏈 tree 表述混用 split-workspace 與官方 LF tree

- E12 藍圖 `:572/:700` 寫 CKRS 0.7.0 tree `25df2984…`（split workspace raw CRLF variant）；本輪從 official mounted cache `aes-current-v100-20261224/ckrs/0.7.0` 讀得 plugin tree `0b37a6eedb6fdf697f80bc5369d35e63719f40d1fb9f109c85b3e81466f32f7c`；AES `AGENTS.md` 亦說明 split-workspace CRLF 與官方 LF 雙變體。
- 影響：讀者以為同一 tree 指紋不一致；若未標 variant，會誤報 drift。
- 修補：SUNF v4/E12 v2 工具鏈條款強制 `tree_variant`（`OFFICIAL_LF`／`SPLIT_WORKSPACE_CRLF`）與 `plugin_identity=name@version`；本輪 receipts pin official LF tree；舊 split tree 保留為 lineage。

## M-09 SUNF v3 的 B0–B4 無逐臂定義、若干縮寫無字典、部分 cited claims 只以摘要概述

- SUNF v3 `:916` 以一行列 B0–B4，無逐臂系統構成、輸入、metric/stop rule（相較 A0–A4 有表）；`:146`–`:150` 及全文使用 `TY-UFP/HFP/HJ-CTEP/DCL/FGCC/BGCC/RCI/SREM/FCFM` 等縮寫但未提供完整詞彙表；`:940` 自述 AAT 只做定義存在檢查。
- 影響：需求覆蓋與驗收無法對 B0–B4 逐項追蹤；接手 AI 易誤解縮寫或把 ontology 名詞當已實作。
- 修補：SUNF v4 新增 B0–B4 驗收臂表、術語字典（concept/owner/field/status）、AAT 行為驗收實作藍圖（AAT-01..10 的 test harness 與仍 NOT_RUN 範圍）。

## M-10 SUNF v3 §12.1 JIT 時序表述需與 persisted events 對齊

- SUNF v3 `:807` 寫 O6 review v1 → Main repairs → review v2 → 「最後才進 O7 與 O8」，但該 session README 的 NB-01 自述 persisted events 是 O7/O8 先 DONE，v2 為後續複核；屬 editorial chronology drift。
- 修補：SUNF v4 改為 O6 v1 → repair → O7/O8 → v2 post-closeout re-review（可重算 persisted events 為準），並在版本帳標記 supersedes v3 chronology note。

## M-11 新工具鏈版本（AES 1.0.0、CKRS 0.7.0、BC 0.5.0、FDE 0.4.0）未被兩藍圖同時完整具名

- E12 藍圖只提 AES 1.0.0/CKRS 0.7.0；SUNF v3 提 AES 1.0.0/AMBP r14 與 CKRS，但未把 Blueprint Compiler 0.5.0、FDE Stack 0.4.0 一併列為完整工具鏈收據。使用者要求「新版 AES、AES-CKRS + 對應工具鏈」。
- 修補：兩份 remediated 版本新增 Toolchain Binding Table：四套件版本、build、official LF tree/manifest、收據路徑、scope (local TEST_ENV_ONLY)、live binding status；本輪 receipts 取 official cache。

## M-12 未把外部 drift／非確定性與重算策略獨立標記

- SUNF v3 自述 `source_inventory` 重算會因外部 AES README 前進而 drift；其 v3 verify 綁定歷史 snapshot。新審計若不區分 immutable repo 檔與 mutable working tree input，重跑會誤報 PASS/FAIL。
- 修補：v4/v2 新增「Snapshot Validity & External Drift」規則：receipt 必須標 `snapshot_id`、`as_of`、`mutable_source_hashes`、re-snapshot 權限；mutable source drift 一律列 `STALE_SOURCE` 不算本次 PASS，保留舊 receipt bytes。
