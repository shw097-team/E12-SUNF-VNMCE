# FRESH REVIEW｜E12 × SUNF 全域工程整合審查與修補

- **Verdict**：`REJECT`
- **Reviewed at**：`2026-12-25T06:24:37Z`（UTC；工作目錄 `...\AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25\global-integration-audit-2026-12-25`）
- **Claim scope**：`TEST_ENV_ONLY / CANDIDATE / HOLD / FAIL-CLOSED`；本審查只驗結構、文件、契約、local harness 與可重算證據，不宣稱 Owner ACK、formal qualification、host attestation 或 production release；本審查未執行來源礦／資料庫／HY-LTK_Workspace 程式、未讀憑證、未上網。
- **Review snapshot**：`harness/global_audit_verify.py` 在審查期間被 Main 併發更新（06:18:22Z 加入 `strict_six_member_bundle`，共 17 checks）；本報告以 06:24Z 磁碟現況與重跑結果為準。

## 1. Blocking findings

### B1｜16 契約／24 不變量 traceability 的 `test` 欄位引用不存在的測試名稱，且 verifier 只檢查非空字串

- **Files / lines**：
  - `deliverables/remediation/sunf-16-contract-traceability.json:8-23`（16 列全部）
    - 例：`:8` `test_handoff_v2_manifest_and_authority; test_traceability_16_24`
    - 例：`:11` `test_traceability_16_24; test_blueprint_cross_document_consistency`
    - 例：`:13` `test_effect_v2_unknown_safe_hold; test_traceability_16_24`
  - `deliverables/remediation/sunf-24-invariant-traceability.json:8-31`（24 列全部）
    - 例：`:8`（INV-01，`status=LOCAL_GATE`）`test_authority_supersession_and_legacy_alias; test_legacy_parallel_authority_rejected`
    - 例：`:15`（INV-08，`status=LOCAL_GATE`）同上兩個不存在的測試
    - 例：`:22`（INV-15，`status=LOCAL_GATE`）`test_effect_v2_unknown_safe_hold; test_registry_stale_closure`
  - `harness/global_audit_gate.py:975-1003`：`validate_traceability` 只檢查 `contract`/`id`、欄位存在，以及 `gate`/`test` 是「非空字串」（`:988-989`、`:1001-1002`），完全不解析測試名稱、不檢查測試是否存在。
  - `harness/global_audit_verify.py:187-191`：只呼叫 `validate_traceability` 並數 `len(contracts)==16`、`len(invariants)==24`，因此不存在的測試引用仍 `ok: true`。
- **Evidence**：
  - 目前 `harness/test_global_audit_gate.py` 只有 17 個測試方法（實跑列出 17 個）；上列 traceability 共出現 18 個不同測試名，**全部 18 個在當前三套測試中都不存在**：
    - 現行 `test_global_audit_gate.py`：0/18 命中。
    - 前 RUN `..\e12-cre-kaf-blueprint-2026-12-25\harness\test_e12_gate.py`（10 個 `def test_*`）：0/18 命中。
    - 上位 `..\harness\test_sunf_gate.py`（103 個 `def test_*`）：0/18 命中。
  - 不存在的名稱包含：`test_handoff_v2_manifest_and_authority`、`test_traceability_16_24`、`test_effect_v2_unknown_safe_hold`、`test_blueprint_cross_document_consistency`、`test_handoff_unmapped_type`、`test_handoff_v2_expired_unknown_field_grant`、`test_effect_v2_idempotency_conflict`、`test_registry_collision_quarantine_revision_parent`、`test_effect_v2_applied_readback_triple`、`test_effect_v2_not_applied_retry_once`、`test_overclaim_guard`、`test_authority_supersession_and_legacy_alias`、`test_legacy_parallel_authority_rejected`、`test_source_reverse_locators`、`test_registry_stale_closure`、`test_kaf_v2_disposition_separates_state`、`test_kaf_v2_missing_envelope_fields_rejected`、`test_tool_matrix`。
  - `sunf-24-invariant-traceability.json` 的 note 明言 `LOCAL_GATE` 是「local gate/test 已真跑或本輪 companion suite 真跑」；但對應列所指的測試未真跑（不存在）。這是把 traceability 宣稱的 `owner→gate→test` 鏈寫成不存在的證據，與 `GLOBAL_INTEGRATION_AUDIT_REPORT.md:50`（R4 行「逐項 traceability JSON（owner/carrier/schema/gate/test/status）」）及 `GLOBAL_INTEGRATION_AUDIT_REPORT.md:62`（「16 REQ-GAUD→8 goals→12 WPs→16 AC→tests track 通過」）的表述不一致；實為只檢查了非空字串。
- **Blocker 理由**：核心修補交付（traceability 16/24）以不存在的測試名充當 gate→test 證據，且 strict gate/verifier 不能拒錯；符合「說謊／過度宣稱／strict gate 未真的拒錯」。

### B2｜GAP_REMEDIATION_LEDGER 中多筆 `CLOSED` gap 的 `regression_oracle` 宣稱的拒收碼／檢查未實作，oracle 與 gate 不一致

- **Files / lines**：
  - `deliverables/GAP_REMEDIATION_LEDGER.json:1955`（`gap_id: G-RT-20`，`severity: HIGH`，`disposition: CLOSED_IN_REMEDIATED_DOCUMENT_SCHEMA_OR_HARNESS_SCOPE`）
    - `regression_oracle` 宣稱：`dummy refs 回 AFC_REF_UNRESOLVED`、`asset identity 與 KAF record 對應可重算`。
    - 實作：`harness/global_audit_gate.py:269-291` `validate_afc_candidate` 只做 `bool(rec.get("algorithm_ref"))`、`bool(function_refs)`、`bool(code_refs)`、`candidate_stage` 分段、`asset_key` 非空、`status`、`evidence_refs`；**沒有 `AFC_REF_UNRESOLVED`、沒有 ref 解析、沒有 asset identity↔KAF record 對應檢查**。`harness/test_global_audit_gate.py:361-368` 只測 D5 algorithm-only 可過與 D7 少 code 被拒，不測 dummy ref；dummy ref 如 `code_refs=["x"]` 仍會被接受。
  - `deliverables/GAP_REMEDIATION_LEDGER.json:1913`（G-RT-18，`CLOSED`）
    - `regression_oracle` 宣稱 `selected_assets 必須經 KAF lookup 與 qualification scope 檢查`，`六決策正反例逐一通過`。
    - 實作：`harness/global_audit_gate.py:208-233` `validate_navigator` 僅檢查欄位是否存在／非空，沒有任何 KAF lookup 或 qualification scope 檢查；`test_compile_ir4_and_navigator_and_afc` 只覆蓋 REUSE、EXTEND 缺 gap、COMPOSE 缺 constraint，不是六決策正反例逐一。
  - `deliverables/GAP_REMEDIATION_LEDGER.json:1700`（G-RT-08，`CLOSED`）
    - `regression_oracle` 宣稱 `fake refs 回 LKG_*`、`LKG revoke 後下游 stale 與 release gate 封鎖可重現`。
    - 實作：`harness/global_audit_gate.py:799-822` `validate_lkg` 只檢查 ref 為非空字串，**不解析 ref、不辨識 fake ref**；`:825-835` `revoke_lkg` 只回傳 dict，未接入 `evaluate_release`（`:734-796`），亦未產生任何 `LKG_*` fake-ref error。
  - `deliverables/GAP_REMEDIATION_LEDGER.json:1574`（G-RT-02，`CLOSED`）oracle 稱 `NC-32/33/34 等 mutation 使 validate_example 回非空 errors`；`harness/global_audit_verify.py:148-150` 只檢查 `negative_cases.json` 有 47 筆，**沒有任何 runner 執行這 47 個 mutation**，`harness/test_global_audit_gate.py` 亦僅覆蓋部分手寫個案。
- **Evidence**：以上 gap 在 ledger 的 disposition 為 `CLOSED_IN_REMEDIATED_DOCUMENT_SCHEMA_OR_HARNESS_SCOPE`，且 `GLOBAL_INTEGRATION_AUDIT_REPORT.md:12` 宣稱「98/98 raw gaps 均有 disposition、RCA、remediation_refs、regression_oracle 與 residual hold」、§5/§6 宣稱 harness 已覆蓋；但 oracle 所列拒收碼在 `harness/global_audit_gate.py` 搜尋不到（`AFC_REF_UNRESOLVED`、LKG fake-ref 檢查、Navigator KAF lookup 均無），47 mutations 也未執行。這屬於把 PARTIAL/尚未實作的 oracle 記成 CLOSED，且摘要說法過度。
- **Blocker 理由**：本輪最高優先的交付之一即是「修補 schema/harness 並真正拒錯」；oracle 是 gap 關閉的驗收條件，現在 ledger 宣稱 CLOSED 的 oracle 在 gate/harness 不存在，等於以文件層宣稱取代實作層驗收。

### B3｜「單一 numeric ledger」與兩份藍圖／實際檔案計數不一致（SWNF GENIE），verifier 未重算該欄位

- **Files / lines**：
  - `research/numeric-ledger.json`：`database_swngenie.files=2409`、`bytes=385552435`（naive walk 值）。
  - `deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md:110`：`資料庫/SWNF GENIE/` 列 `2,953` 檔、`407,955,505` bytes；`:116` 明言「以 Windows extended-length prefix 重算後 2,953 檔／407,955,505 bytes（naive walk 曾少算長路徑 544 檔，不採用）」。
  - `deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md:159`：同樣列 `2,953` 檔、`407,955,505` bytes。
  - `harness/global_audit_verify.py:249-263`（`numeric_ledger_recompute`）：只重算 `source`（65 檔／36,542,820 bytes／64 unique）、`global_upgrade_run`（82 檔）與兩份藍圖自身 bytes/sha/lines；**不重算 `database_swngenie`、`hy_workspace` 或 `session-inventory.json`**，所以本項不一致不會被 verifier 抓到。
- **Evidence**：本審查以 Python 對 workspace 實測：
  - 一般 `rglob`：`資料庫/SWNF GENIE` = **2,409 檔／385,552,435 bytes**（與 numeric-ledger 相同）。
  - 加 extended-length prefix：`資料庫/SWNF GENIE` = **2,953 檔／407,955,505 bytes**（與兩份藍圖相同）。
  - 兩者差 544 檔／22,403,070 bytes，正是藍圖 `:116` 所稱長路徑少算；因此 numeric-ledger 收錄了被藍圖明文「不採用」的 naive 值，且兩份已修補藍圖與 numeric-ledger 互相矛盾，違反 `deliverables/remediation/CROSS_DOCUMENT_CONSISTENCY_MATRIX.json` 的 `source_counts` row（CURRENT_SNAPSHOT_CONSISTENT / numeric_ledger_recompute）與 E12 v2 annex R-E12-24 `數字單一 ledger` 的宣稱。
  - 另：`deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md:116` 稱「所有數字見 `research/session-inventory.json`」，但 current audit 目錄 `research/session-inventory.json` 不存在（僅上層 RUN 目錄有）；本目錄只有 `research/source-inventory.json`，屬路徑參照失效。
- **Blocker 理由**：明文要求修補「來源反向／數字 drift」且 verifier 真要檢查；現在單一 numeric ledger 仍保留舊漂移值，與兩份藍圖矛盾，驗證器無 catch。

## 2. Non-blocking notes

1. **JIT pending 不算 blocker（依指示）**：重跑 verifier 唯一失敗為 `ckrs_jit_and_strict_report_manifest`（`jit_status=IN_PROGRESS`、`triggered=false`、`gap_rounds=1`、`node_bad=[O6,O7,O8]`、`report_audit_ok=true`、`manifest_ok=false`）。O6/O7/O8 待本 review 完成後收尾，屬 expected pending；不列 blocking。
2. **併發更新與 receipt 陳舊**：首次讀 `harness/global_audit_verify.py` 時為 16 checks（383 行）；06:18:22Z Main 加入第 9b 項 `strict_six_member_bundle` 後為 17 checks。重跑結果 16/17 通過、僅 JIT check 失敗；但磁碟上 `assurance/global-audit-verify.json` 仍是 06:16:54Z 的 **16 checks／15 passed** 版本（`checks_total: 16`、`checks_passed: 15`），與現行 17-check harness 不同步。Main 收尾時必須重跑並刷新 receipt，使 `strict_six_member_bundle` 與最終 counts 落地；此為流程收尾事項，不列 blocker。
3. **權威承接誠實保持 CANDIDATE_OWNER_HOLD**：`deliverables/remediation/AUTHORITY_SUPERSESSION_CLAUSE.json` 為 `status=CANDIDATE_OWNER_HOLD`、`declared_effect=CANDIDATE_PROJECTION_ONLY`、`effective_from=HOLD`、`parallel_authority_allowed=false`、`single_writer_required=true`、`fail_closed_code=AUTHORITY_UNRATIFIED_HOLD`；未自稱取代 SUNF 討論、未建第二 grant/lease/ledger/terminal。`OPEN_HOLD_REGISTER.json` 有 12 筆 OPEN_HOLD；`evaluation-arms-remediated.json` 10 arms 全 NOT_RUN；文件保留 A0–A4/B0–B4、AAT-07/08 NOT_RUN 與 claim ceiling。此部分通過。
4. **Gap 帳完整性**：6 個 lane raw gaps 去重比對，98 筆 ID 與 ledger 完全一致（9+17+23+12+8+29）；無重複、無遺漏、severity/stream 一致；98/98 皆有 `remediation_refs`、`regression_oracle`、`residual_hold`、`disposition`；`product_runtime_status` 保持 HOLD/FAIL-CLOSED。`OPEN_HOLD_REGISTER` 與 gaps 對應存在。雖 disposition 有 68 CLOSED／30 PARTIAL，但多筆 CLOSED 的 residual_hold 仍明確寫 HOLD（文件層 scope），欄位本身沒有把 HOLD 寫成 PASS/QUALIFIED/PRODUCTION；B2 是 oracle 實作落差，不是狀態詞升格。
5. **E12 v2 additive base 內保留未標記的 v1 過時敘述（文件一致性債務）**：`deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md` 的 v1 base 段落仍寫 13 definitions／13 examples／86 tests、34 REQ、20 WPs、`deliverables/requirements.json`、`deliverables/unresolved-crs.json`、`harness/e12_gate.py`、`assurance/e12-verify.json`（見 `:57, :179, :202, :368, :438, :543, :561, :580, :586, :602, :689, :711-713, :722, :736, :745, :818`）。同文 `:69-71`、`:827-828` 已宣告 v2 overlay/annex 優先，故不單獨列 blocker；但 `GLOBAL_INTEGRATION_AUDIT_REPORT.md:60`「v1 `state=SUPPORT_ONLY` 等 inconsistency 已替換」的說法過寬（base 仍引用 v1 schema/檔名/測試數）。建議在 base 段加 superseded 標記或去重，以免讀者誤讀。
6. **工具矩陣**：`tool-technology-coverage-matrix.json` 驗證為 167 列、欄位/狀態/anti_downgrade enum 通過，`Polars` 不在 terms；兩份藍圖都有各 term 子字串。`global_audit_verify.py:199-200` 只做 `term in doc` 子字串比對（非 token/表格列比對），對短名稱（如 `Go`、`R`、`C`、`Z3` 等）可能假陽性；建議 verifier 改為 word-boundary 或逐列引用比對（non-blocking）。
7. **Strict gate 其他可強化點（non-blocking）**：`validate_execution_grant` 不檢查 issuer 是否在 authority allowlist；`validate_authority_supersession` 若被改成 `ACTIVE` 不會檢查 Owner ADR/ratifier 證明；`validate_qualification` 未檢 `blocking_findings`；`validate_lkg` 的 refs 為非空字串即可。因目前全部收據限 local TEST_ENV_ONLY 且 runtime hold 已明確列出，列為後續 hardening。
8. **Handoff/KAF/Disposition/IR4/Navigator/AFC/Maturity/Registry/EffectLedger 正反例**：現有 17 個 unittest 全過，schema/example 18/18 通過；`SUPPORT_ONLY` 作 state 被拒、作 disposition 被接受；Handoff 缺 v3 必填欄位/legacy domain/embedded grant 被拒；EffectReceipt APPLIED/UNKNOWN/NOT_APPLIED、EffectLedger 無 caller prior 的 idempotency、ExecutionGrant may_effect/parallel/engineer grant 等、IR4 缺 bridge/CP/TP/TNI、Navigator/AFC/Maturity、Registry collision/revision/stale closure、Gate/Qualification/Release/LKG 負例有實跑通過；但如 B1/B2，覆蓋宣稱大於實際命名測試與 oracle。

## 3. Commands actually run & results

1. `python -B -m unittest discover -s harness -p 'test_global_audit_gate.py' -v`
   - 結果：`Ran 17 tests in 0.019s`、`OK`、exit code `0`。
   - `-B` 不寫 bytecode。
2. `python -B harness/global_audit_verify.py`（因 lane 外唯讀，以 redirect wrapper 把 script 內兩個寫入點 `assurance/global-audit-verify.json`、`deliverables/remediation/SOURCE_REVERSE_AUDIT.json` 改寫到 `research/lanes/fresh_review/` 臨時檔，邏輯與原 script 相同；臨時檔已刪除，原檔 SHA-256 前後一致：`assurance/global-audit-verify.json` = `35A7B908…D878522`、`deliverables/remediation/SOURCE_REVERSE_AUDIT.json` = `B4329DEB…C7F91`）
   - 結果 JSON：`{"ok": false, "passed": 16, "total": 17, "failed": ["ckrs_jit_and_strict_report_manifest"], "receipt": "assurance/global-audit-verify.json"}`；`SYSTEM_EXIT_CODE: 1`。
   - 除 expected pending 的 `ckrs_jit_and_strict_report_manifest` 外，其餘 16 checks 全 `ok: true`（包含 `strict_six_member_bundle`、`toolchain_receipts_and_live_binding`、`source_inventory_recompute_and_required_set`、`gap_remediation_ledger_complete`、`contract_v2_schema_examples_and_cross_refs`、`traceability_16_contracts_24_invariants_12_events`、`tool_matrix_167_named_and_anti_downgrade`、`requirements_goals_wp_acceptance_chain`、`remediated_blueprints_integrity`、`authority_clause_adr_flywheel_profile_ledgers`、`numeric_ledger_recompute`、`source_reverse_explicit_locators_valid`、`evaluation_not_run_and_claim_ceiling`、`unit_tests_global_audit_gate_pass`）。
3. 唯讀 Python 重算／交叉核對（`python -B -`，不寫檔）：
   - source lane gaps 98 筆 vs ledger 98 筆：ID 集合一致、無重複、severity/stream 一致。
   - traceability 18 個 test 名稱 vs 三套測試：0 命中。
   - workspace 計數：source 65/36,542,820、global upgrade 82/723,040、HY-LTK_Workspace 5,796/770,325,182、SUNF Workspace 0；SWNF GENIE 一般 walk 2,409/385,552,435、extended prefix 2,953/407,955,505；numeric-ledger 取前者、藍圖取後者。
4. 其他唯讀檢查：欄位/狀態詞搜尋（E12 v2 base 過時段落、SUNF v4）、`OPEN_HOLD_REGISTER.json`（12 筆）、`authority clause`、`evaluation-arms-remediated.json`（10 arms NOT_RUN）、`report-audit.json`（`ok: true`、`missing_dimensions: []`、`explicit_file_locators.unresolved: []`、`errors: []`）、`jit-state.json`（O6/O7/O8 未完成）。

## 4. Residual HOLD register（保持 OPEN，不得升格）

| ID | 主題 |
|---|---|
| OH-01 | Owner ACK / K0 / Frozen Oracle / repo baseline / budget |
| OH-02 | RUNTIME_EFFECT 權威承接（ASC-SUNF-E12-001 仍 CANDIDATE_OWNER_HOLD） |
| OH-03 | SUNF 產品 Runtime / actual provider effect+readback / RuntimeLKG |
| OH-04 | E12-KAF 產品 Registry / SQLite transaction / migrations |
| OH-05 | 原典 editions / rights / 11+1 roster / PRIOR namespace |
| OH-06 | HY 私有 corpus / trusted issuer / L3–L5 / adapter |
| OH-07 | HQMCF gates / IR4 bridge+CP/TP/TNI / QF 標籤衝突 |
| OH-08 | A0–A4 / B0–B4 評測與效能宣稱 |
| OH-09 | AAT-07/08 行為驗證 |
| OH-10 | 外部工具安裝 / TRC / Lean / pytest / remote CI |
| OH-11 | 密碼學簽章 / principal registry / COI / external trust anchor |
| OH-12 | Mutable external drift / re-snapshot / tree variant attestation |

以上 12 項為後續 OPEN_HOLD（非本 review 的 blocker）；其中 O6/O7/O8 與 manifest 收尾屬預期 pending。B1–B3 是必須修正後再送審的阻斷項。

## 5. Reviewed files (primary)

- `deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md`
- `deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md`
- `deliverables/remediation/SUNF_v4_REMEDIATION_ANNEX.md`
- `deliverables/remediation/E12_v2_REMEDIATION_ANNEX.md`
- `deliverables/remediation/AUTHORITY_SUPERSESSION_CLAUSE.json`
- `deliverables/GAP_REMEDIATION_LEDGER.json`
- `deliverables/GLOBAL_INTEGRATION_AUDIT_REPORT.md`
- `deliverables/RCA.md`
- `deliverables/remediation/OPEN_HOLD_REGISTER.json`
- `deliverables/remediation/CROSS_DOCUMENT_CONSISTENCY_MATRIX.json`
- `deliverables/contracts/e12-cre-kaf-integration-contract-v2.schema.json`
- `deliverables/contracts/examples-v2/*.json`
- `harness/global_audit_gate.py`、`harness/test_global_audit_gate.py`、`harness/global_audit_verify.py`
- `deliverables/remediation/tool-technology-coverage-matrix.json`、`TOOL_REGISTER.md`
- `deliverables/remediation/sunf-16-contract-traceability.json`、`sunf-24-invariant-traceability.json`
- `research/numeric-ledger.json`、`research/evidence-ledger.json`、`research/report-audit.json`
- `research/lanes/redteam_gap/gaps.json`、`research/lanes/redteam_gap/negative_cases.json`

## 6. Review claim scope

本 FRESH_REVIEW 僅為 fresh-context independent reviewer 的文件／契約／local harness／可重算證據審查；`TEST_ENV_ONLY / CANDIDATE / HOLD / FAIL-CLOSED`。不構成 Owner ACK、formal qualification、J5、host attestation 或 production release；所有原始藍圖 v3、E12 v1、來源與前 RUN 檔案保持唯讀未改動。
