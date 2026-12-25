# FRESH REVIEW v3｜E12 × SUNF 全域工程整合審查與修補（B2-R1 / B2-R2 複核）

- **Verdict**：`ACCEPT`
- **Reviewed at**：`2026-12-25T12:51:06Z`（UTC）
- **Reviewer**：fresh-context independent reviewer v3（未看主代理對話）
- **Claim scope**：`TEST_ENV_ONLY / CANDIDATE / HOLD / FAIL-CLOSED`；本審查只驗文件、契約、local harness、可重算證據與實際測試執行，不構成 Owner ACK、formal qualification、J5、host attestation 或 production release；未執行來源礦／資料庫／HY-LTK_Workspace 程式，未讀憑證，未上網。
- **唯讀邊界**：本輪只寫 `research/lanes/fresh_review/FRESH_REVIEW_v3.md` 與 `research/lanes/fresh_review/fresh_review_v3.json`。因 `redteam_negative_runner.run_all()`（`harness/redteam_negative_runner.py:247`）會寫 `assurance/redteam-negative-runner.json`，`harness/global_audit_verify.py:452,473` 會寫 `assurance/global-audit-verify.json` 與 `deliverables/remediation/SOURCE_REVERSE_AUDIT.json`，實跑全部指令時以臨時 `sitecustomize.py`（置於系統 temp，不在 repo/workspace）把 audit 目錄內的寫入重導到 temp 並記錄。三次實跑共攔截 5 次寫入（unittest 1 次 redteam receipt、redteam runner 1 次、verifier 3 次），workspace 179 檔在 v3 寫入前的 size+SHA-256 快照前後完全一致（`workspace_changed_files=[]`）。v1/v2 歷史 REJECT 檔全程未改，SHA-256 與開審前相同。

## 1. Verdict

**`ACCEPT`**。v2 的兩個 blocker 均已由實作與實際執行的 regression tests 關閉：

- **B2-R1（G-RT-20）已關閉**：`validate_afc_candidate` 已重算並比對 `asset_key`，typed `algorithm_ref/function_refs/code_refs` 必須解析到真實 KAF record objects（不可為 bool placeholder），`evidence_refs` membership 檢查存在，tamper（asset_key garbage、content_digest mismatch、unknown record_id、錯 kind、revision/profile mismatch、bool registry）全部被拒；合法 example 仍 ok；`test_afc_asset_key_and_ref_resolution` 已真跑。
- **B2-R2（G-RT-18 與 G-RT-11/14/27 oracle）已關閉**：`test_navigator_six_decisions_positive_and_negative` 已逐一實跑六決策正反例與 registry qualified/current/scope mismatch，23 tests 真跑 OK；G-RT-11/14/18/20/27 的 `regression_oracle` 已更新為現行 16/16 AC-GAUD、18 definitions/18 examples、六決策逐項、AFC asset_key/KAF registry，舊 34/34 與 13-example 僅以「舊 v1…只列歷史」字樣保留為歷史註記，不再作為現行宣稱。
- **B1/B3 維持關閉**：traceability 實際 test 名集合 23 個、19 個 distinct refs 全部命中；numeric ledger/session inventory 重算一致。
- **Verifier 實跑**：寫入 v3 前 19 checks 中 **17 passed**，僅 `fresh_review_v3_accept_preserves_v1_v2_reject`（v3 尚未寫入，預期）與 `ckrs_jit_and_strict_report_manifest`（O6/O7/O8 尚未收尾，預期 pending）失敗；其餘 17 項全部 ok。無其他失敗。

## 2. B2-R1 closure evidence（G-RT-20）

### 2.1 實作位置

- `harness/global_audit_gate.py:285-286`：`compute_asset_key(profile, stable_id, kind, revision, record_digest)` 回傳 `profile=…;stable_id=…;kind=…;revision=…;digest=…`。
- `harness/global_audit_gate.py:289-370`：`validate_afc_candidate`：
  - `:315-322`：以 `rec["profile"]`、`rec["record_id"]`、推得之 `own_kind`、`rec["revision"]`、`rec["content_digest"]` 重算 `expected_key`，與 `rec["asset_key"]` 不符即 `AFC_ASSET_KEY_MISMATCH`；缺 key 即 `AFC_ASSET_KEY_MISSING`。
  - `:327-354`：對 typed `algorithm_ref`／`function_refs`／`code_refs` 逐項要求存在於 registry、值為 `dict`（bool placeholder → `AFC_REGISTRY_RECORD_INVALID:<ref>`）、`record_id` 相符、`asset_type` 相符（錯 kind → `AFC_REF_KIND_MISMATCH:<ref>`）、`profile` 合法、`revision` 正整數、`content_digest` 為 64-hex、`authority_granted is False`。
  - `:355-362`：owner record（`record_id`）identity 與 profile/revision/content_digest 必須與 registry 完全一致（`AFC_OWN_RECORD_IDENTITY_MISMATCH`／`AFC_OWN_RECORD_REGISTRY_MISMATCH`／`AFC_OWN_RECORD_NOT_OBJECT`）。
  - `:363-365`：`evidence_refs` 每個 ref 必須存在於 registry，否則 `AFC_EVIDENCE_REF_UNRESOLVED:<ref>`。
  - `:366-369`：無 registry 且非 `allow_example_refs` 時回 `AFC_ASSET_REGISTRY_REQUIRED`。
- `harness/global_audit_gate.py:1106-1128`：`validate_example` 以獨立範例 registry（`example_asset_registry` = KAF-A-001／KAF-F-001／KAF-C-001／SP-001；`example_nav_registry` = KAF-A-001 QUALIFIED/current/scope）分派 `validate_afc_candidate(obj, example_asset_registry)` 與 `validate_navigator(obj, example_nav_registry)`；AfcCandidate 不再走無 registry 的 `semantic_errors`。
- `harness/test_global_audit_gate.py:191-197`：`afc_registry()` 為真實 KAF record object 值；`:529-546` `test_afc_asset_key_and_ref_resolution` 斷言合法通過、無 registry 被拒、dummy ref `AFC_REF_UNRESOLVED`、`asset_key="garbage"` → `AFC_ASSET_KEY_MISMATCH`、`content_digest` tamper → `AFC_OWN_RECORD_REGISTRY_MISMATCH` + `AFC_ASSET_KEY_MISMATCH`、unknown `record_id` → `AFC_RECORD_KIND_UNRESOLVED`、錯 kind → `AFC_REF_KIND_MISMATCH:KAF-A-001`、bool placeholder registry → `AFC_REGISTRY_RECORD_INVALID:`。

### 2.2 獨立探針（實際 `validate_afc_candidate` 與 `validate_example(SCHEMA, …)` 雙路徑）

| 探針 | `validate_afc_candidate(rec, REG)` | `validate_example` |
|---|---|---|
| 合法 `afc-candidate.json` | `[]`（ok） | `ok=True, errors=[]` |
| `asset_key="garbage"` | `['AFC_ASSET_KEY_MISMATCH']` | `ok=False` 同錯 |
| `content_digest="b"*64` | `['AFC_ASSET_KEY_MISMATCH','AFC_OWN_RECORD_REGISTRY_MISMATCH']` | `ok=False` 同錯 |
| `record_id="KAF-Z-999"` | `['AFC_RECORD_KIND_UNRESOLVED']` | `ok=False` 同錯 |
| `function_refs=["KAF-A-001"]`（算法當 function） | `['AFC_REF_KIND_MISMATCH:KAF-A-001']` | `ok=False` 同錯 |
| `code_refs=["KAF-F-001"]`（function 當 code） | `['AFC_REF_KIND_MISMATCH:KAF-F-001']` | `ok=False` 同錯 |
| `revision=2` | `['AFC_ASSET_KEY_MISMATCH','AFC_OWN_RECORD_REGISTRY_MISMATCH']` | `ok=False` 同錯 |
| `profile="GENERAL"` | `['AFC_ASSET_KEY_MISMATCH','AFC_OWN_RECORD_REGISTRY_MISMATCH']` | `ok=False` 同錯 |
| asset_key 以錯 kind 重算（function） | `['AFC_ASSET_KEY_MISMATCH']` | `ok=False` |
| `evidence_refs=["SP-999"]` | `['AFC_EVIDENCE_REF_UNRESOLVED:SP-999']` | `ok=False` |
| `algorithm_ref="KAF-A-404"` | `['AFC_RECORD_KIND_UNRESOLVED','AFC_REF_UNRESOLVED:KAF-A-404','AFC_OWN_RECORD_NOT_OBJECT']` | `ok=False` |
| `record_id="KAF-F-001"`（與 algorithm_ref 脫節） | `['AFC_ASSET_KEY_MISMATCH','AFC_OWN_RECORD_REGISTRY_MISMATCH']` | `ok=False` |
| registry 全為 bool placeholder `{id: True}` | `['AFC_REGISTRY_RECORD_INVALID:KAF-A-001','AFC_REGISTRY_RECORD_INVALID:KAF-F-001','AFC_REGISTRY_RECORD_INVALID:KAF-C-001','AFC_OWN_RECORD_NOT_OBJECT']` | （`validate_example` 固定用範例物件 registry） |
| registry `authority_granted=True` | `['AFC_REGISTRY_AUTHORITY_FORBIDDEN:KAF-A-001']` | — |
| registry profile/digest/revision 與自身 record 不一致 | `['AFC_OWN_RECORD_REGISTRY_MISMATCH']` | — |
| registry `record_id` 不一致 | `['AFC_REGISTRY_ID_MISMATCH:KAF-A-001','AFC_OWN_RECORD_IDENTITY_MISMATCH']` | — |
| 不提供 registry | `['AFC_ASSET_REGISTRY_REQUIRED']` | — |

### 2.3 Ledger／annex 一致性

- `deliverables/GAP_REMEDIATION_LEDGER.json:1955`（`gap_id: G-RT-20`，severity `HIGH`，disposition `CLOSED_IN_REMEDIATED_DOCUMENT_SCHEMA_OR_HARNESS_SCOPE` 於 `:1971`）；`:1965` `regression_oracle` 已改為 asset_key 重算 + 真實 KAF record objects + 五類 tamper 拒絕敘述，並保留「產品 runtime lookup/typed-edge store 尚未實作，仍列 residual HOLD」。
- `deliverables/GAP_REMEDIATION_LEDGER.json:1966` `residual_hold` 與 `deliverables/remediation/E12_v2_REMEDIATION_ANNEX.md:63-65`（R-E12-09）一致：harness 端已要求 typed asset refs 解析到 KAF record objects、重算 asset_key、拒 tampered placeholder registry；**production typed-edge store／runtime lookup 仍 HOLD**；AFC 正式 schema/name freeze 仍 HOLD。殘餘 HOLD 未被升格為 CLOSED。

## 3. B2-R2 closure evidence（G-RT-18 與 G-RT-11/14/27 oracle）

### 3.1 G-RT-18 六決策正反例已逐項實跑

- `harness/test_global_audit_gate.py:560-597` `test_navigator_six_decisions_positive_and_negative`：
  - 正例 `:565-576`：`REUSE`、`ADAPT`（含 `adapter_version`/`adapter_scope`）、`COMPOSE`（含 `constraint_ref`）、`EXTEND`（含 `gap_ref`/`negative_evidence_refs`）、`RESEARCH`（空 `selected_assets` + `evidence_refs`）、`REJECT`（含 `reject_reason`）逐一 `assertEqual(validate_navigator(rec, registry), [])`。
  - 負例 `:577-589`：REUSE 未知資產 `FAKE`／空 `selected_assets`；ADAPT 缺 `adapter_version`／缺 `adapter_scope`；COMPOSE 缺 `constraint_ref`；EXTEND 缺 `gap_ref`／缺 `negative_evidence_refs`；RESEARCH 帶 `selected_assets`／缺 `evidence_refs`；REJECT 缺 `reject_reason`，逐一 `assertTrue(errors)`。
  - Registry 軸 `:590-597`：`state="CANDIDATE"`、`current=False`、`scope="scope://wrong"` 三種皆必須拒絕。
- `harness/global_audit_gate.py:208-249`：`validate_navigator` 對應規則（含 `NAV_SELECTED_ASSETS_REQUIRED`、`NAV_ASSET_REGISTRY_REQUIRED`、`NAV_ASSET_UNKNOWN`、`NAV_ASSET_NOT_QUALIFIED`、`NAV_ASSET_NOT_CURRENT`、`NAV_ASSET_SCOPE_MISMATCH`、`NAV_ADAPT_NEEDS_ADAPTER_VERSION_AND_SCOPE`、`NAV_EXTEND_NEEDS_GAP_REF`、`NAV_EXTEND_NEEDS_NEGATIVE_EVIDENCE`、`NAV_COMPOSE_NEEDS_CONSTRAINT_REF`、`NAV_REJECT_REASON_REQUIRED`、`NAV_RESEARCH_CANNOT_SELECT_QUALIFIED_ASSET`、`NAV_RESEARCH_NEEDS_GAP_EVIDENCE`）。
- 實際執行：`python -B -m unittest discover -s harness -p 'test_global_audit_gate.py' -v` 明確輸出 `test_navigator_six_decisions_positive_and_negative … ok`（23 tests OK）。
- 獨立探針結果：六個正例全部 `[]` 且 `validate_example` ok；負例代碼逐一符合：`NAV_ASSET_UNKNOWN:FAKE`、`NAV_SELECTED_ASSETS_REQUIRED`、`NAV_ADAPT_NEEDS_ADAPTER_VERSION_AND_SCOPE`（兩種缺欄位）、`NAV_COMPOSE_NEEDS_CONSTRAINT_REF`、`NAV_EXTEND_NEEDS_GAP_REF`、`NAV_EXTEND_NEEDS_NEGATIVE_EVIDENCE`、`NAV_RESEARCH_CANNOT_SELECT_QUALIFIED_ASSET`、`NAV_RESEARCH_NEEDS_GAP_EVIDENCE`、`NAV_REJECT_REASON_REQUIRED`；registry `CANDIDATE` → `NAV_ASSET_NOT_QUALIFIED:KAF-A-001`、`current=False` → `NAV_ASSET_NOT_CURRENT:KAF-A-001`、`scope://wrong` → `NAV_ASSET_SCOPE_MISMATCH:KAF-A-001`、bool value → `NAV_ASSET_UNKNOWN:KAF-A-001`、無 registry → `NAV_ASSET_REGISTRY_REQUIRED`；原始 `navigator-decision.json` 範例 `validate_example` ok。
- `deliverables/GAP_REMEDIATION_LEDGER.json:1913`（G-RT-18）、`:1923` `regression_oracle` 已明列 `test_navigator_six_decisions_positive_and_negative` 與六決策正反例＋registry 條件；`:1929` disposition CLOSED；`:1924` residual HOLD（Navigator 僅候選決策、KAF 實作與 Owner 合格名冊 HOLD）。

### 3.2 G-RT-11/14/27（與 G-RT-20）oracle 已同步現行計數

- **G-RT-11**：`deliverables/GAP_REMEDIATION_LEDGER.json:1764`；oracle `:1774` 為「requirements_remediated.json 與 acceptance-register.json 以 **16/16 條 AC-GAUD-001..AC-GAUD-016** 一對一對齊，validate_requirement_traceability 檢查 goal/WP/acceptance refs 全部可解析…」；`:1780` CLOSED。實檔核對：`requirements_remediated.json` 為 16 條 `REQ-GAUD-001..016` 且 acceptance_refs 對應 `AC-GAUD-001..016`；`acceptance-register.json` 為 16 條 `AC-GAUD-001..016`；verifier `harness/global_audit_verify.py:229-240` 硬檢 16/16/16，`requirements_goals_wp_acceptance_chain` 實跑 detail `goals=8, requirements=16, acceptance=16, work_packages=12, req_errors=[], wp_errors=[]`。舊「34/34」只出現在同一 oracle 末尾的歷史註記「舊 v1 的 34/34 AC--KAF 錯字只保留為歷史缺陷證據」，非現行通過宣稱。
- **G-RT-14**：`deliverables/GAP_REMEDIATION_LEDGER.json:1828`；oracle `:1838` 為「contract v2 為 **18 definitions／18 examples**，validate_example 同時跑 schema strict subset 與 semantic_errors；global_audit_verify 重算全部 18 examples…」；`:1844` CLOSED。實檔核對：schema `$defs` = 18、`examples-v2/*.json` = 18、全部 validate_example ok（verifier `contract_v2_schema_examples_and_cross_refs` detail `definitions=18, examples=18, bad={}`）。舊「13-example」只以「舊 v1 13-example 範圍只列歷史」歷史註記出現。
- **G-RT-27**：`deliverables/GAP_REMEDIATION_LEDGER.json:2103`；oracle `:2113` 為 allOf/anyOf/not/if-then 支援＋未知 keyword fail-closed＋「contract v2 **18 examples** 全部通過」，舊 13-example 只列歷史；`:2119` CLOSED。實際 `test_schema_validator_supports_allof_anyof_not` ok，schema 18 examples 全數通過。
- **G-RT-20**：見 §2；active oracle 無 34/34 或 13 examples 宣稱。
- 全 ledger 98 gaps 掃描：active `regression_oracle` 無未標歷史的「34/34」「13 examples」現行宣稱；「34/34」「13-example」僅出現於上述明確標為「舊 v1…只列歷史」的歷史註記。所有 `remediation_refs` 中以 `test_` 開頭的識別碼都存在於現行 23 個實測方法中。

## 4. 實際指令與結果

> 所有 Python 指令皆在 `PYTHONPATH=<temp guard>` 與 `-B` 下執行；寫入 audit 目錄者被重導到 temp。以下 exit code 為原指令回傳值。

### 4.1 `python -B -m unittest discover -s harness -p 'test_global_audit_gate.py' -v`

- **結果**：`Ran 23 tests in 0.031s`、`OK`、`EXIT_CODE=0`（23/23 pass）。
- 明確包含並執行：`test_afc_asset_key_and_ref_resolution … ok`、`test_navigator_six_decisions_positive_and_negative … ok`、`test_all_47_redteam_mutations_detected … ok`（其餘 20 tests 全部 ok）。
- 攔截寫入：`assurance/redteam-negative-runner.json`（由 `test_all_47_redteam_mutations_detected` 呼叫 `run_all()` 所致），重導至 temp。

### 4.2 `python -B harness/redteam_negative_runner.py`

- **結果**：`{"total": 47, "caught": 47, "missed": []}`、`EXIT_CODE=0`。
- 攔截寫入：`assurance/redteam-negative-runner.json`；重導出的 receipt 與 workspace 現有 `assurance/redteam-negative-runner.json` byte-identical（SHA-256 `AD13E462BF8F21D37C2F6B991078289A7C19AB8719D24FFF25CB7C26223B907F`）。

### 4.3 `python -B harness/global_audit_verify.py`（v3 尚未寫入時）

- **結果**：`{"ok": false, "passed": 17, "total": 19, "failed": ["fresh_review_v3_accept_preserves_v1_v2_reject", "ckrs_jit_and_strict_report_manifest"], "receipt": "assurance/global-audit-verify.json"}`、`EXIT_CODE=1`。
- **17 passed（全部 ok）**：
  1. `toolchain_receipts_and_live_binding`（AES 1.0.0 / AMBP 2026.12.23-r14 / CKRS 0.7.0 tree `0b37a6ee…f32f7c`；live recheck true）
  2. `aes_goal_plan_activation`（LOCAL_TEST_ENV_ONLY / M2 / plan_revision 1 / P-E12-SUNF-GLOBAL-AUDIT）
  3. `source_inventory_recompute_and_required_set`（entries 71、source 65 files / 36,542,820 bytes / 64 unique SHA、missing_core []）
  4. `lanes_and_negative_cases_present`（lane_files 20、negative_cases 47）
  5. `gap_remediation_ledger_complete`（raw_gap_total 98、streams 9/17/23/12/8/29、open_hold_count 98、problems []）
  6. `contract_v2_schema_examples_and_cross_refs`（definitions 18、examples 18、bad {}）
  7. `traceability_16_contracts_24_invariants_12_events`（traceability_errors []、16 contracts / 24 invariants / 12 events、actual_test_names 23）
  8. `tool_matrix_167_named_and_anti_downgrade`（rows 167、errors []、missing []、Polars false）
  9. `requirements_goals_wp_acceptance_chain`（goals 8、requirements 16、acceptance 16、work_packages 12、errors []）
  10. `strict_six_member_bundle`（files 6：bundle.json、dag.tsv、PACK01–04；members 6；bundle_digest `e45e593623f5880df65204598cd1850e0a66089b9c6502cee028e84ca9f9d7ec`；errors []）
  11. `remediated_blueprints_integrity`（tokens true；forbidden []）
  12. `authority_clause_adr_flywheel_profile_ledgers`（clause_errors []、adr_domains 20、flywheels 32、profiles_ok true、external_items 6）
  13. `numeric_ledger_recompute`（source 65/36,542,820；global_upgrade 82；hy 5,796/770,325,182；database 2,953/407,955,505；sunf 0/0；session_inventory_present true；ledger_ok true）
  14. `source_reverse_explicit_locators_valid`（checked_locators 38、invalid []）
  15. `evaluation_not_run_and_claim_ceiling`（evaluation_arms 10、claim_tokens true）
  16. `unit_tests_global_audit_gate_pass`（returncode 0、tests 23、OK）
  17. `redteam_47_mutations_executed_and_caught`（total 47、caught 47、missed []）
- **2 failed（皆為預期）**：
  - `fresh_review_v3_accept_preserves_v1_v2_reject`：detail `{"v3_present": false, "v1_v2_reject_preserved": true, "v3_accept": false}`（執行時 v3 尚未寫入；本輪 verdict=ACCEPT 寫入後應轉為 ok）。
  - `ckrs_jit_and_strict_report_manifest`：detail `{"jit_status": "IN_PROGRESS", "triggered": false, "gap_rounds": 1, "node_bad": ["O6", "O7", "O8"], "report_audit_ok": true, "manifest_ok": true}`（O6 `NOT_TRIGGERED`、O7/O8 `PENDING`；report-audit ok、48-file research manifest verify ok，屬 review 後 Main 收尾 pending）。
- 攔截寫入：`assurance/redteam-negative-runner.json` ×2（verifier 的 unittest 子行程與 verifier 自身 `run_all()`）、`assurance/global-audit-verify.json`、`deliverables/remediation/SOURCE_REVERSE_AUDIT.json`，全部重導 temp。

### 4.4 獨立唯讀探針（`python -B`）

- **AFC**：見 §2.2，tamper/placeholder/unknown/錯 kind/無 registry 全部非 ok 且有 errors；合法 example `validate_afc_candidate` `[]`、`validate_example` `ok=True`。
- **Navigator**：見 §3.1，六決策正例全部 ok、負例與 registry 軸全部有 errors。
- **Ledger／boundary**：98 gaps；G-RT-11/14/18/20/27 oracle 與 disposition 如上；traceability 19 distinct refs ⊆ 實際 23 tests（未知 0）；schema 18 defs；examples 18 檔；bundle 6 檔且內容 digest／bundle digest 重算相符；AUTHORITY clause、evaluation arms、OPEN_HOLD、source-manifest 7 entries 均核對相符。

### 4.5 寫入 v3 後 verifier 重跑（write-guard）

- **結果**：`{"ok": false, "passed": 18, "total": 19, "failed": ["ckrs_jit_and_strict_report_manifest"], "receipt": "assurance/global-audit-verify.json"}`、`EXIT_CODE=1`。
- `fresh_review_v3_accept_preserves_v1_v2_reject` 已轉 ok：detail `{"v3_present": true, "v1_v2_reject_preserved": true, "v3_accept": true}`；唯一失敗為預期 CKRS JIT pending（`jit_status=IN_PROGRESS`、`triggered=false`、`gap_rounds=1`、`node_bad=["O6","O7","O8"]`、`report_audit_ok=true`、`manifest_ok=true`）。
- 攔截寫入 4 次（redteam receipt ×2、verify receipt、`SOURCE_REVERSE_AUDIT.json`），全部重導 temp。最終快照與初始 179 檔比對：**僅新增 v3 兩檔**（`fresh_review_v3.json`、`FRESH_REVIEW_v3.md`），其餘 179 檔 size/SHA-256 全不變。
## 5. 邊界維持確認（B1/B3 與其他）

- **B1 CLOSED（維持）**：`harness/global_audit_verify.py:202-212` 以 regex 解析 `harness/test_global_audit_gate.py` 實際 23 個 `def test_*` 名稱並傳入 `validate_traceability(t16,t24,valid_test_names)`，要求 `len(valid_test_names) >= 23` 且 `trace_err == []`；實跑該 check 通過（16 contracts / 24 invariants / 12 events / traceability_errors []）。19 個 distinct traceability test refs 全部存在於 23 個實際方法。
- **B3 CLOSED（維持）**：`research/numeric-ledger.json` 與 `research/session-inventory.json` 一致：source 65 檔／36,542,820 bytes／64 unique SHA；global upgrade 82 檔／723,040 bytes；HY-LTK 5,796 檔／770,325,182 bytes；SWNF GENIE database 2,953 檔／407,955,505 bytes（extended-length prefix）；SUNF workspace 0 檔／0 bytes。verifier 以 `walk_files_ext` 實際重算並通過（`numeric_ledger_recompute`）；`session-inventory.json` naive HY 註記已更正為「HY counted 5,796 files / 770,325,182 bytes in both walks」。藍圖實檔 bytes/SHA 與 numeric ledger `documents` 相符：E12 v2 = 133,899 bytes、SHA `2041061E…F14F7E`；SUNF v4 = 175,833 bytes、SHA `34CFC046…E8BFFB`。
- **source-manifest.json**：`research/source-manifest.json` 存在且 7 entries（6 核心來源 + CANONICAL PLAN），逐筆 bytes／SHA-256 與實際檔相符。
- **權威條款**：`deliverables/remediation/AUTHORITY_SUPERSESSION_CLAUSE.json`：`clause_id ASC-SUNF-E12-001`、`status CANDIDATE_OWNER_HOLD`、`declared_effect CANDIDATE_PROJECTION_ONLY`、`effective_from HOLD`、`parallel_authority_allowed false`、`fail_closed_code AUTHORITY_UNRATIFIED_HOLD`、`ratifier OWNER_ADR`；verifier `authority_clause_adr_flywheel_profile_ledgers` ok；SUNF v4 含 `CANDIDATE_OWNER_HOLD` 4 處、E12 v2 含 2 處。
- **評測維持 NOT_RUN**：`deliverables/remediation/evaluation-arms-remediated.json` 10 arms（A0–A4、B0–B4）全 `status=NOT_RUN`；SUNF v4 `:877-882` 明列 AAT-07/AAT-08 與 AAT-01..10 未執行／`NOT_RUN`；verifier `evaluation_not_run_and_claim_ceiling` ok（evaluation_arms 10、claim_tokens true）。
- **OPEN_HOLD**：`deliverables/remediation/OPEN_HOLD_REGISTER.json` 頂層 `status=HOLD`、`holds` 12 筆 `OH-01…OH-12`（`holds` 陣列 12 筆）。
- **schema／examples**：18 definitions／18 examples，全部 validate_example ok（verifier check ok）。
- **bundle**：`bundle/` 6 檔（`bundle.json`、`dag.tsv`、`packs/PACK01–04.md`），5 個 members 的 bytes/SHA-256 全部相符，`content_digest` 與 `bundle_digest`（`e45e5936…f9d7ec`）獨立重算相符；verifier `strict_six_member_bundle` ok。
- **v1/v2 歷史 REJECT 未被覆寫**（SHA-256）：
  - `FRESH_REVIEW.md`：`71933DFF7767B37659E9F9D2AE75AC05E09575F35E23BF7BEDC696E07057FBDE`
  - `fresh_review.json`：`D5C24B49D95DB893929E1FB33FBDCD7B53DEE1B2284FA037A676352FEE9842FA`
  - `FRESH_REVIEW_v2.md`：`08FA020614946AD1D3068D44E394F030D01D9260E717C44C2EF4630DE7FFE26C`
  - `fresh_review_v2.json`：`5EBA8F216DCC70686688A74D0C03E9A7DA15D9639953E97E8DC3C27B0855EA68`

## 6. Residual HOLD（保持 OPEN，不得升格）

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

另：CKRS JIT `O6=NOT_TRIGGERED`、`O7=PENDING`、`O8=PENDING`、`status=IN_PROGRESS`、`triggered=false`、`gap_rounds=1`、`required_missing=[O7,O8]`；`research/report-audit.json` `ok=true`、`assurance/ckrs-manifest-verify.json` `ok=true`（48/48 files）。此為預期 pending，待本 review ACCEPT 後由 Main 收尾，不列 blocker。

## 7. Non-blocking notes

1. **AFC registry 逃生門（未觸發）**：`harness/global_audit_gate.py:366` 的 `not rec.get("allow_example_refs")` 使直接呼叫 `validate_afc_candidate(rec, None)` 且 `rec["allow_example_refs"]=True` 時回 `[]`（本審查探針確認）。此欄位不在 contract schema（`additionalProperties: false`），無法經 `validate_example`／實際 JSON example 通過，且 `validate_example` 固定提供 registry；屬 latent API hardening，建議移除或限制為非資料驅動的內部參數。
2. **Navigator scope 檢查為條件式**：`harness/global_audit_gate.py:219-230` 僅在 `adapter_scope`/`request_scope` 與 registry record `scope` 皆為 truthy 時比對；若 REUSE 記錄未帶 scope 欄位或 registry entry 缺 `scope`，探針顯示不會回 `NAV_ASSET_SCOPE_MISMATCH`。本次要求的正反例與 registry qualified/current/scope mismatch 測試皆已覆蓋且實跑通過；建議後續把 scope 缺失本身列為拒絕條件。
3. **Ledger `remediation_refs` 未指向新增測試**：G-RT-18／G-RT-20 的 `remediation_refs` 仍列 `test_compile_ir4_and_navigator_and_afc`，未列入 `test_navigator_six_decisions_positive_and_negative`／`test_afc_asset_key_and_ref_resolution`（新增測試名已出現在 oracle 文字）。所有 test refs 仍存在且實跑；建議更新 `harness/build_gap_ledger.py` 指針。
4. **藍圖 bytes 顯示口徑**：`remediated_blueprints_integrity` detail 的 `sunf_bytes=174,385`／`e12_bytes=132,740` 是 `read_text()` 將 CRLF 正規化後的長度；原始檔 bytes 為 175,833／133,899，與 numeric ledger 及 raw hash 一致（verifier 的 `numeric_ledger_recompute` 用 `read_bytes()` 並通過）。僅欄位命名易混淆，無實質不一致。
5. **Harness 測試／verifier 有寫入副作用**：`redteam_negative_runner.run_all()` 寫 receipt、verifier 寫兩個 receipt；本次以 temp 重導並驗證 workspace 0 變更、redteam receipt byte-identical；建議增加 pure/verify-only 模式。
6. **CKRS JIT pending**：見 §6，預期收尾項。
7. **`semantic_errors` 直接呼叫未帶 registry**：`harness/global_audit_gate.py:1094` 的 AfcCandidate 分支呼叫 `validate_afc_candidate(obj)` 會 fail-closed 回 `AFC_ASSET_REGISTRY_REQUIRED`；`validate_example` 已在 `:1121-1124` 先分派帶 registry 的版本，故無繞過路徑。

## 8. Reviewed files (primary)

- `research/lanes/fresh_review/FRESH_REVIEW.md`、`fresh_review.json`、`FRESH_REVIEW_v2.md`、`fresh_review_v2.json`（唯讀比對）
- `harness/global_audit_gate.py`、`harness/test_global_audit_gate.py`、`harness/global_audit_verify.py`、`harness/redteam_negative_runner.py`、`harness/build_gap_ledger.py`
- `deliverables/GAP_REMEDIATION_LEDGER.json`（98 gaps 掃描，聚焦 G-RT-11/14/18/20/27）
- `deliverables/remediation/E12_v2_REMEDIATION_ANNEX.md`、`AUTHORITY_SUPERSESSION_CLAUSE.json`、`OPEN_HOLD_REGISTER.json`、`evaluation-arms-remediated.json`、`requirements_remediated.json`、`acceptance-register.json`、`sunf-16-contract-traceability.json`、`sunf-24-invariant-traceability.json`、`profile-gate-status-register.json`
- `deliverables/contracts/e12-cre-kaf-integration-contract-v2.schema.json`、`examples-v2/*.json`（18 檔）
- `deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md`、`deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md`
- `research/numeric-ledger.json`、`research/session-inventory.json`、`research/source-manifest.json`、`research/jit-state.json`、`research/report-audit.json`、`research/negative_cases` 相關 lane 檔、`bundle/*`

## 9. Review claim scope

本 FRESH REVIEW v3 僅為 fresh-context independent reviewer 的文件／契約／local harness／可重算證據審查；`TEST_ENV_ONLY / CANDIDATE / HOLD / FAIL-CLOSED`。不構成 Owner ACK、formal qualification、J5、host attestation 或 production release；v1/v2 REJECT 歷史與所有原始／前 RUN 檔案保持唯讀未改動。