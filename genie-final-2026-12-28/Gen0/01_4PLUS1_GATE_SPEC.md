# 全自動化 4+1 疊合 GATE — 可執行紙面規格（G0-A）

> **狀態：`PROPOSED_GEN0_PAPER`**  
> 本文件是 Gen0 唯讀研究子代理 G0-A 的紙面草案，**不是 Owner 已接受版本**，也不是 Gen1 實作授權。  
> 範圍：研究／紙面；不施工五件、不接線、不安裝引擎、不跑真實 A 實驗、不產生正式帳本效果、不讀寫憑證。  
> 所有 fixture 均為 `SYNTHETIC_ONLY`、`PAPER_ONLY`；`VALIDATION-RESULTS.json` 只證明 schema／validator 的自測結果，不證明任何真實候選件或系統有效。

## 0. 依據與檔案

本規格只讀取並整理下列輸入，未修改原件或 28 號其他檔案：

1. `..\workorders\GEN0_施工工單包.md` 的 **G0-04a**（全自動化 4+1 疊合 GATE 可執行規格補全）。
2. `..\03_反證與推翻清單.md` 的 **§4.4**（4+1 框架已入冊、營運細節仍 PARTIAL）。
3. `..\04_門檻總表.tsv` 的 **M36**（4+1 GATE 門檻列）。
4. `..\..\40_升級新版總規劃CKRS\CKRS_E12-SUNF-VNMCE_SWNF-GENIE-MAKER_升級新版總規劃_2026-12-28.md` 最終版 **57,812B，L68–L99**。
5. `..\01_最終研究主報告_雙判定.md` 的 **§5（4+1 GATE）**。

交付物（全部位於 `Gen0\lanes\G0-A\`）：

- `4PLUS1_GATE_SPEC.md`：本規格。
- `four_plus_one_gate.schema.json`：JSON Schema 2020-12 strict schema。
- `validate_gate.py`：Python 3.12 stdlib 可重跑驗證器。
- `fixtures\positive_case.json`、`fixtures\negative_*.json`、`fixtures\MANIFEST.json`：正負例與期望碼。
- `VALIDATION-RESULTS.json`：validator 實際執行輸出。
- `GAPS-AND-CLOSURE.md`：已補／紙面／待真正 checker、校準數據、Gen1 的缺口。

## 1. 判定語義（必要條件 vs 充分條件）

### 1.1 四重 GATE 是必要條件，不是最終 PASS

- **G1**：各冊各自自洽互補閉環。
- **G2**：E-12 跨冊互補自洽。
- **G3**：與 SUNF-VNMCE V2.0-HMGF 疊合自洽互補閉環。
- **G4**：契合外部最新研究（2026-11-01 後；AI、量子物理、數學、函數等工程型與量子物理型；哲學／宗教另冊只作語意溯源，**不作工程支持或反證**）。
- **+1**：送 A 實驗場檢驗 + 獨立驗收（充分條件、最終判定）。

規則：

1. **G1 ∧ G2 ∧ G3 ∧ G4 = PASS** 只取得 **+1 進場資格**，`verdict.decision` 不得為 `FINAL_PASS`。
2. 四重任一 `FAIL` 或 `UNKNOWN` → 不進 +1、不接入-0、不升格。
3. **+1 執行且實驗 PASS、獨立驗收 PASS** → 才可 `FINAL_PASS`。
4. +1 FAIL → `FINAL_FAIL` 或非最終退件；必須有失敗歸因、RCA、修補、校準回饋、known-bad 登錄與全程重跑旗標。
5. **UNKNOWN 不得以超時自動放行**；缺欄／缺證據一律 fail-closed。

### 1.2 真值表（紙面預設）

| G1 | G2 | G3 | G4 | +1 | 允許判定 | 備註 |
|---|---|---|---|---|---|---|
| PASS | PASS | PASS | PASS | NOT_RUN | `NOT_FINAL` / `A_EXPERIMENT_ELIGIBLE_NOT_FINAL_PASS` | 4/4 只取得進場資格；validator 記 `PLUS1_NOT_RUN` |
| PASS | PASS | PASS | PASS | PASS（實驗＋獨立驗收） | `FINAL_PASS` | 唯一最終通過 |
| PASS | PASS | PASS | PASS | FAIL（RCA 完整） | `FINAL_FAIL` | 不得升格；重走 4+1 全程 |
| PASS | PASS | PASS | PASS | FAIL（RCA 缺） | `FINAL_FAIL` + 不合格 | 驗證器記 `PLUS1_FAILED_RCA` |
| 任一 FAIL | * | * | * | BLOCKED_BY_FOUR_GATES | `NOT_FINAL` | 回解碼軌修補 |
| 任一 UNKNOWN | * | * | * | BLOCKED / 不得執行 | `UNKNOWN` / `NOT_FINAL` | `UNKNOWN_BLOCKS_PLUS1` |

`verdict.decision = FINAL_PASS` 而 `+1` 未 PASS 者，validator 一律記 `FOUR_OF_FOUR_NOT_FINAL_PASS`。

## 2. 五升級與防玩弄紀律

### 2.1 五升級（全部進 schema／validator）

| 升級 | 資料模型 | 可執行規則 |
|---|---|---|
| 逐重自動化分級 | `automation_profile.levels.*`、`layers.*.automation_level`、`layers.*.decision_mode`、`plus1.experiment.automation_level` | 必須逐層等於指定級別；整體只能 `PER_LAYER_GRADED_ONLY`；宣稱全自動即 `GATE_AUTOMATION_OVERCLAIM` |
| 門事前登記 | `pre_registration`（時間、digest、判準 ref、sample floor、release lines、`frozen_before_candidate_evaluation`、`post_hoc_modifications`） | 進件前凍結；事後改門或未事前登記 → `GATE_POST_HOC_TUNING` |
| 校準回路 | `calibration`（真值來源、n、誤放/誤殺、Wilson 95% CI、有效期限、涵蓋層）＋ `plus1.rca` 回饋欄 | 未達 sample floor／CI 超線／未校準者 → `GATE_UNCALIBRATED_CHECKER`；+1 FAIL 必須回寫 known-bad 與校準回饋 |
| 保留集 | `dev_holdout`：`dev_set`、`known_bad_set`、`holdout_set`、版本資格 | holdout 不得供調參；漏擋 → `GATE_HOLDOUT_MISSED` + `GATE_VERSION_UNQUALIFIED`；known-bad 漏擋亦然 |
| 成本漏斗 | `cost_funnel`：逐層成本、進件、殺數、殺率、軌二配額、降級旗標、異常檢討 | 超配額未自動降級 → `GATE_COST_OVERFLOW`；長期殺 0 或殺近全未檢討 → `GATE_COST_KILL_RATE_ANOMALY_UNREVIEWED` |

### 2.2 防玩弄三紀律

1. **已知壞例集**：`known_bad_set`。每個 GATE 版本更新需**全集重跑**；漏擋一件 → GATE 版本不合格。不得用抽樣冒充全量。
2. **空洞檢查**：`layers.G1.checks.emptiness_check_passed`；G1 要求每個機制有可觀測效應、後置條件、消費者；空洞者不過，只能登錄為 provenance-only。
3. **異源判定**：`checker_signature` 與逐層 `checker` 欄位。作者／Maker、checker、+1 acceptor 分離；fresh context、不同模型家族；簽署、校準與 sample 分母入帳。未校準 checker 不得單獨放行。

### 2.3 第四重防挑櫻桃紀律

- `search_scope` 事前登記 `window_start=2026-11-01`、`window_end`、工程/量子物理 domains、source classes。
- `search_registration` 必須 `registered_before_search=true`、`window_frozen=true`，且事前有 `SUPPORT`、`CHALLENGE`、`COUNTER_EVIDENCE` 查詢詞。
- `search_receipts` 必須有實際執行收據（query_id、時間、result_count、receipt_ref）。
- `sources` 分級：`INDEPENDENT_MEASUREMENT_OR_PEER_REVIEW` > `OFFICIAL_DOCUMENTATION` > `VENDOR_SELF_REPORT` > `COMMUNITY_POST`；廠商自述不可作唯一支持。
- `philosophy_religion_register` 另冊：`usage=SEMANTIC_PROVENANCE_ONLY`、`engineering_weight=0`、`engineering_support=false`、`engineering_counterevidence=false`；一旦被當工程支持／反證，`G4_PHILO_RELIGION_MISUSED`。
- 無外部錨點主張：`anchor_status=NO_EXTERNAL_ANCHOR` 且 `candidate.known_no_anchor_declaration` 與 mechanism `downgrade` 都要 `applied=true`、至少降一級；否則 `G4_NO_ANCHOR_DOWNGRADE`。

## 3. 逐層自動化分級（禁止整體宣稱全自動）

`automation_profile.overall_claim = "PER_LAYER_GRADED_ONLY"`；`end_to_end_unattended_verified=false`、`full_autonomy_claimed=false`、`no_overall_full_automation_claim=true`。

| 層 | 指定級別（schema const） | 自動範圍 | 人工／異源範圍 | 不可宣稱 |
|---|---|---|---|---|
| G1 | `DETERMINISTIC_AUTO_WITH_CHECKER_AUDIT` | 登記表、孤兒、矛盾、閉環、證據覆蓋、已知壞例全集回歸 | checker 抽查、簽署 | 不得說 G1 全自動無人判定 |
| G2 | `DETERMINISTIC_AUTO_WITH_CHECKER_AUDIT` | 跨冊引用解析、衝突對、別名攔截、重複定義、覆蓋分母 | checker 抽查、簽署 | 同上 |
| G3 | `SEMI_AUTOMATIC_STRUCTURAL_WITH_HETEROGENEOUS_JUDGE` | 結構欄位對位、HMGF 差異表、四機制逐件 map | 異源 judge 判語意漂移、衝突、未映義務、第二權威、繞過 | 不得說 G3 全靠 linter 自動判 |
| G4 | `SEARCH_AND_ALIGNMENT_AUTO_JUDGMENT_SEMI_AUTO` | 搜尋、日期／domain 過濾、來源分級正規化、機制對位 | 支持／反證判定、反證處置、無錨點降級判斷半自動 | 不得說 G4 搜尋結果自動等於支持 |
| +1 | `EXPERIMENT_AUTO_INDEPENDENT_ACCEPTANCE` | A 實驗執行、oracle、觀測與收據 | 非產出者獨立驗收判定 | 不得以四重 PASS 取代實驗；不得自驗收 |

> 自動化宣稱上限：**僅逐層分級**。除非未來 4+1 全程有超時／預算／異常處理之無人值守實測，且 Owner 另行驗收，否則禁止宣稱「全程全自動」。

## 4. 候選件前置包（進場不齊即拒）

`candidate` 物件必要欄位；schema `additionalProperties=false`。

| 欄位 | 內容 | 缺件／不合格預設 |
|---|---|---|
| `candidate_id` | 唯一 ID | schema fail；`CANDIDATE_PREREQUISITE_MISSING` |
| `book_ids` | 冊別（可多冊） | 空陣列 fail-closed |
| `source` | 來源檔、sha256、locator（start_line/end_line/anchor_text） | 缺 hash/locator → 拒收 |
| `four_layer_evidence` | 四層證據：`claim`（主張）、`contract`（契約）、`check`（檢查）、`measurement`（量測），每格含 `evidence_ref`、digest、locator、summary | 缺任一格 → 拒收 |
| `promotion` | 升格理由、上限、basis evidence refs | 不得把設計寫成已證明 |
| `plus1_purpose` | `purpose_type`（`A_EXPERIMENT_CANDIDATE` 或 `ACCESS_0_REGISTRATION`）、目的 ref、experiment plan、預期效應、否證條件 | 無目的不得進場 |
| `checker_signature` | 作者／checker、模型家族、角色、簽署時間、獨立／fresh／異家族、校準 ID | 不合格 → `ROLE_SEPARATION_VIOLATION` / `GATE_UNCALIBRATED_CHECKER` |
| `version_chain` | version、supersedes、superseded_by、source_hash_immutable、reentry_count、prior_failure_codes、rca_ref | 不可覆寫原件；re-entry 缺 RCA → `REENTRY_RCA_REQUIRED` |
| `conflicts` | 衝突清單與處置（RESOLVED / OPEN / REJECTED_NON_CONFLICT） | 有 OPEN → `G2_UNRESOLVED_CONFLICT` |
| `known_no_anchor_declaration` | 是否有無錨點主張、逐 mechanism 降級宣告 | 有無錨點但未宣告／未降級 → `G4_NO_ANCHOR_DOWNGRADE` |
| `declared_claim_ceiling` | `DESIGN_ONLY` / `A_EXPERIMENT_ELIGIBLE` / `A_EXPERIMENT_VERIFIED` | 不得超過證據上限 |

## 5. 四重與 +1 判準（可證偽）

### 5.1 G1 — 各冊自洽互補閉環

`layers.G1.checks` 全為 true 才可 PASS：

- `all_units_registered`（全單元登記）
- `no_orphan_claims`（無孤立主張）
- `no_internal_conflicts`（無冊內矛盾）
- `closed_loop_complete`（輸入→機制→效應→收據→回饋可追）
- `evidence_complete`（證據齊）
- `emptiness_check_passed`（空洞檢查）
- `known_bad_regression_passed`（壞例全集回歸）

`coverage` 分母／已處理／未解需一致（`processed=denominator`、`unresolved=0`、`coverage_rate=1.0`）。  
FAIL 碼示例：`G1_ORPHAN`、`G1_CONFLICT`、`G1_NO_CLOSURE`、`G1_MISSING_EVIDENCE`、`G1_EMPTY_MECHANISM`、`G1_COVERAGE_GAP`。

### 5.2 G2 — E-12 跨冊互補自洽

`layers.G2.checks` 全 true：

- `all_cross_refs_resolved`（跨冊引用全解）
- `unique_terminology`（術語唯一）
- `duplicate_definitions_deconflicted`（重複定義去重）
- `conflicts_resolved`（衝突全結案）
- `alias_references_blocked`（別名引用被擋）
- `regression_conflict_pairs_passed`（衝突對回歸全過）
- `coverage_complete`（覆蓋分母全覆蓋）
- `bad_example_regression_passed`

FAIL 碼示例：`G2_DANGLING_REF`、`G2_UNRESOLVED_CONFLICT`、`G2_DUPLICATE_CONFLICT`、`G2_ALIAS_REFERENCE`、`G2_COVERAGE_GAP`。

### 5.3 G3 — 與 SUNF-VNMCE V2.0-HMGF 疊合

`layers.G3.checks` 全 true，且四機制逐件對位：

1. 委派衰減（delegation decay）
2. Permit 攔截
3. 效應對帳
4. 演化資格

另需 `semantic_drift_zero`、`hmgf_conflicts_zero`、`no_second_authority_root`、`no_bypass_path`、`unmapped_obligations_zero`、`unsupported_claims_zero`、`bad_example_regression_passed`；`overlay_map_ref`、`hmgf_source_digest` 必填；`coverage.mechanisms_mapped=mechanisms_total`。  
FAIL 碼示例：`G3_SEMANTIC_DRIFT`、`G3_HMGF_CONFLICT`、`G3_UNMAPPED_OBLIGATION`、`G3_UNSUPPORTED_CLAIM`、`G3_SECOND_AUTHORITY_ROOT`、`G3_BYPASS_PATH`。

### 5.4 G4 — 外部最新研究契合

`layers.G4` 必要結構：

- `search_scope`：`window_start=2026-11-01`、`window_end`、`domains`（AI／量子物理／數學／函數／工程）、`source_classes`。
- `search_registration`：`registered_before_search=true`、`window_frozen=true`、至少 SUPPORT / CHALLENGE / COUNTER_EVIDENCE 三類事前查詢。
- `search_receipts`：對查詢的 executed 收據；反證查詢收據缺 → `G4_COUNTER_SEARCH_MISSING`。
- `mechanisms`：每機制 `anchor_status`（`ANCHORED` / `NO_EXTERNAL_ANCHOR`）、`support_source_ids`、`counter_source_ids`、`counter_disposition`、`downgrade`。
- `sources`：來源在窗內、domain 正確、`source_grade` 合法、`independent`、`vendor_self_report`。
- `philosophy_religion_register`：另冊，工程權重 0。
- `checks`：上述紀律 + 不挑櫻桃 + 壞例回歸；全 true 才 PASS。

FAIL 碼示例：`G4_NO_ANCHOR_DOWNGRADE`、`G4_COUNTER_SEARCH_MISSING`、`G4_GRADE_INSUFFICIENT`、`G4_PHILO_RELIGION_MISUSED`、`G4_CHERRY_PICKING`、`G4_OUT_OF_WINDOW_SOURCE`、`G4_OUT_OF_SCOPE_DOMAIN`、`G4_DANGLING_SOURCE`、`G4_COUNTER_EVIDENCE_UNPROCESSED`。

### 5.5 +1 — A 實驗場 + 獨立驗收（充分條件、最終判定）

- `plus1.status=BLOCKED_BY_FOUR_GATES`：四重未全 PASS 時唯一合法狀態（或非最終 not-run 狀態）。
- `plus1.status=PASS` 必須同時：
  - `experiment.executed=true`、`field=A_EXPERIMENT_FIELD`、`result=PASS`、`falsification_condition_met=false`；
  - `independent_acceptance.decision=PASS`；
  - acceptor 非 Maker、非 Checker，`independent_from_maker=true`、`independent_from_checker=true`、`fresh_context=true`、`different_model_family=true`、校準有效；
  - `sample_n >= plus1_acceptance_n`（草案 1）。
- `plus1.status=FAIL` 必須有 `rca.required=true`、`performed=true`、`failure_attribution` 為三類之一（`DECODING_BASIS` / `IMPLEMENTATION` / `EXTERNAL_ANCHOR_FAILURE`）、`root_cause`、`repair_plan_ref`、`calibration_feedback_ref`、`known_bad_entry_ref`、`full_rerun_required=true`；否則 `PLUS1_FAILED_RCA`。

## 6. 狀態機

### 6.1 九步流程

| 步 | 名稱 | 執行者 | 核心動作 | 輸出／通過條件 | 未過動作 |
|---|---|---|---|---|---|
| 1 | 門版本與事前登記 | Gate owner（紙面草案） | 凍結判準 ref、sample floor、release line、dev/holdout 版本、G4 搜尋窗與查詢詞 | `pre_registration` digest；`registered_at < candidate_entry_at` | 未凍結不得收件；事後改門 `GATE_POST_HOC_TUNING` |
| 2 | 候選前置收件 | Intake audit | 檢查 candidate_id、冊別、來源 hash+locator、四層證據、+1 目的、checker 簽署、版本／取代鏈、衝突清單、無錨點宣告 | 前置完整；否則 fail-closed | `CANDIDATE_PREREQUISITE_MISSING` / `ROLE_SEPARATION_VIOLATION` |
| 3 | G1 各冊自洽互補 | 確定性檢查 + checker 抽查 | 登記／孤兒／矛盾／閉環／證據／空洞檢查、壞例全集回歸 | G1 PASS | `G1_ORPHAN` 等；回解碼軌修補 |
| 4 | G2 E-12 跨冊互補 | 確定性檢查 + checker 抽查 | 引用解析、術語唯一、衝突回歸、別名攔截、覆蓋分母 | G2 PASS | `G2_UNRESOLVED_CONFLICT` 等；不進 G3/+1 |
| 5 | G3 HMGF 疊合 | 結構對位半自動 + 異源 judge | 四機制逐件對位：委派衰減／Permit 攔截／效應對帳／演化資格；查第二權威與繞過 | G3 PASS | `G3_SEMANTIC_DRIFT` 等；回 HMGF 對齊 |
| 6 | G4 外部最新研究 | 搜尋／對位自動 + 支持反證判定半自動 | 事前查詢收據、反證處置、來源分級、無錨點降級、哲學宗教另冊 | G4 PASS | `G4_COUNTER_SEARCH_MISSING` / `G4_NO_ANCHOR_DOWNGRADE` / `G4_PHILO_RELIGION_MISUSED` 等 |
| 7 | 四重閘門判定 | Gate runner | 只檢查 G1∧G2∧G3∧G4 是否全 PASS；UNKNOWN 不得進 +1 | 4/4 PASS → `PLUS1_ELIGIBLE`（**非 FINAL_PASS**） | 任一 FAIL/UNKNOWN → `RETURN_TO_DECODING_TRACK`；`UNKNOWN_HOLD` |
| 8 | +1 A 實驗與獨立驗收 | A 實驗自動執行；獨立 acceptor 判定 | 跑實驗、收觀測／oracle；非作者非 checker 的異源 acceptor 簽署 | 實驗 PASS + 獨立驗收 PASS | 未跑 `PLUS1_NOT_RUN`；自驗收 `PLUS1_SELF_ACCEPT`；FAIL 需 RCA |
| 9 | 最終判定與收據 | Gate runner + independent acceptor | 只有步 8 通過才 `FINAL_PASS`；否則 `FINAL_FAIL`/`NOT_FINAL`；+1 FAIL 回解碼軌 RCA 修補後重走 1–9 | 最終 receipt、reason codes、版本鏈；4+1 全程重跑 | `PLUS1_FAILED_RCA`、`FOUR_OF_FOUR_NOT_FINAL_PASS`；無超時放行 |

### 6.2 狀態

`DRAFT` → `PREREGISTERED_FROZEN` → `G1_EVAL` → `G2_EVAL` → `G3_EVAL` → `G4_EVAL` →
`PLUS1_ELIGIBLE` → `PLUS1_RUNNING` → `INDEPENDENT_ACCEPTANCE` →
`FINAL_PASS` / `FINAL_FAIL`；旁路：`INTAKE_REJECTED`、`UNKNOWN_HOLD`、`RETURN_TO_DECODING_TRACK`、`RCA_IN_PROGRESS`、`PLUS1_FAILED_RCA_REQUIRED`、`METHOD_RCA_REQUIRED`、`REENTRY_PENDING`。

### 6.3 轉移表

| From | Trigger | Guard | To | Output / code |
|---|---|---|---|---|
| DRAFT | 凍結門版本 | `registered_at < candidate_entry_at`；判準／floor／release line 已寫入 | PREREGISTERED_FROZEN | `pre_registration`、digest |
| PREREGISTERED_FROZEN | 收候選包 | 前置必要欄位齊、hash/locator 可解、無未處置衝突 | G1_EVAL / INTAKE_REJECTED | 缺欄：`CANDIDATE_PREREQUISITE_MISSING` |
| G1_EVAL | 判 G1 | checks 全 true，coverage 完整 | G2_EVAL / RETURN_TO_DECODING_TRACK | `G1_ORPHAN` 等 |
| G2_EVAL | 判 G2 | checks 全 true，跨冊衝突全解 | G3_EVAL / RETURN_TO_DECODING_TRACK | `G2_UNRESOLVED_CONFLICT` 等 |
| G3_EVAL | 判 G3 | 四機制逐件對位、異源 judge、checks 全 true | G4_EVAL / RETURN_TO_DECODING_TRACK | `G3_SEMANTIC_DRIFT` 等 |
| G4_EVAL | 判 G4 | 事前搜尋、反證收據、分級、無錨點降級、哲學另冊 | PLUS1_ELIGIBLE / RETURN_TO_DECODING_TRACK | `G4_COUNTER_SEARCH_MISSING` 等 |
| PLUS1_ELIGIBLE | 進入 +1 | 四重全 PASS（只代表 eligible） | PLUS1_RUNNING | 不得直接 FINAL_PASS |
| PLUS1_RUNNING | A 實驗執行 | executed、oracle、observation、falsification | INDEPENDENT_ACCEPTANCE / UNKNOWN_HOLD | `PLUS1_UNVERIFIED_CLAIM` |
| INDEPENDENT_ACCEPTANCE | 獨立驗收 | 非作者、非 checker、異家族、校準有效、樣本達 floor | FINAL_PASS / FINAL_FAIL / PLUS1_FAILED_RCA_REQUIRED | `PLUS1_SELF_ACCEPT` 等 |
| any gate / +1 | FAIL | 有 typed reason | RETURN_TO_DECODING_TRACK / PLUS1_FAILED_RCA_REQUIRED | 見 reason catalog |
| RETURN_TO_DECODING_TRACK | 修補後 re-entry | 新版本、原件不改、known-bad 全集重跑、必要時方法 RCA | REENTRY_PENDING → G1_EVAL | `REENTRY_RCA_REQUIRED` |
| any | 缺證據／缺欄／UNKNOWN | 不得超時放行 | UNKNOWN_HOLD / RETURN | `..._UNKNOWN`、`UNKNOWN_BLOCKS_PLUS1` |

### 6.4 Re-entry 規則

1. FAIL／UNKNOWN → 產出 typed reason code 與回退層。
2. 修補只能建立**新版本**（`version_chain.version` 遞增、`supersedes` 指向舊版、不覆寫原件）；`reentry_count>0` 必須有 `prior_failure_codes` 與 `rca_ref`。
3. 同一根因連續兩輪 FAIL → 強制方法 RCA（`METHOD_RCA_REQUIRED`）；不得靠修改門檻救同一件。
4. +1 FAIL → 實驗報告 + 三類歸因（解碼基礎／實作／外部錨點失效）→ RCA 修補 → **重走 4+1 全程**（不是只重跑失敗層）。
5. 任何門檻／判準／sample floor 修改 → 必須新 GATE 版本；已知壞例全集與 holdout 全部重跑；holdout 不得回灌調參。
6. 成功走完 +1 前不得宣稱 `FINAL_PASS`；不得以 shadow、臨時豁免、Owner 被動追問、同模型多角、未校準 checker、no-anchor 未登記繞過。

## 7. 角色分離與校準

### 7.1 三角色分離

| 角色 | 身份要求 | 不可兼任 |
|---|---|---|
| Maker / Author | 產出候選冊與主張 | 不得簽 checker、不得當 +1 acceptor |
| Independent Checker / Judge | 非作者、fresh context、與作者不同模型家族；逐層簽署 | 不得由作者自判；不得未校準單獨放行 |
| Independent Acceptor | 非 Maker、非 Checker、fresh context、異家族、受校準 | 不得自驗收；不得只看四重 PASS 取代 +1 |

候選 `checker_signature` 必須有作者／checker、角色、簽署 ref、時間、獨立／fresh／異家族、校準 ID；逐層 `checker` 另有獨立 sample。

### 7.2 校準回路

- 真值來源：`PLUS1_INDEPENDENT_ACCEPTANCE`（+1 結果回校前四重與 checker/judge）。
- 校準記錄 `calibration` 必含：`audited_n`、`false_release_count/rate`、`false_reject_count/rate`、`agreement_rate`、95% Wilson CI upper、pre-registered sample floor、涵蓋層、有效期限。
- **草案預設**：
- `sample_floors.calibration_n = 74`（對齊 vNext GATE-CHK：0 誤放時 Wilson 95% upper≤5% 的最低樣本；若 >0 誤放須依 Wilson CI 達標）；`checker_audit_n = 20`（每層）；`known_bad_n = 10`；`holdout_n = 10`；`cost_kill_anomaly_min_n = 20`；`plus1_acceptance_n = 1`。
  - 誤放線：`checker_false_release_max <= 0.05`；以 **Wilson score 95% upper bound <= 0.05** 作保守判定；分數點估計單獨不足以免責。
  - `known_bad_missed_max = 0`、`holdout_missed_max = 0`、`unregistered_entry_max = 0`。
  - `ci_upper_within_release_line` 必須 true；若 `calibrated=true` 但 floor／CI／算術任一不成立 → `GATE_UNCALIBRATED_CHECKER`（fail-closed）。
- +1 Failed 的 `failure_attribution` 只能三選一；入 known-bad 與校準回饋後才可校準下一版。

### 7.3 抽樣分母與 CI（預設草案）

- 校準 `n=200`、誤放 `k=2`：點估計 `2/200 = 1.00%`；Wilson 95% upper ≈ **3.572%**（`0.035722`）≤ 5% → 通過。若 `n=50, k=4`：點估計 8%，Wilson upper ≈ 18.838% → `GATE_FALSE_RELEASE_CI_EXCEEDED` 且低於 74 floor → `GATE_SAMPLE_FLOOR_NOT_MET`。
- 每層 checker 審核 sample：`n >= 20`，且 `population_n >= n`；sample floor 不足 → `GATE_SAMPLE_FLOOR_NOT_MET`。
- holdout 與 known-bad 不能用「30 件抽樣」冒充 100%；validator 直接檢查 missed 清單與全集重跑旗標。

## 8. G4 外部搜尋 schema 摘要

```text
search_scope:
  window_start = 2026-11-01          # 2026-11-01 後；不可任意縮窗
  window_end                         # 評估截止日
  domains = AI | QUANTUM_PHYSICS | MATHEMATICS | FUNCTIONS | ENGINEERING
  source_classes = ARXIV | GITHUB | FORUM | TEACHING | COLUMN | BLOG | PROFESSIONAL_RESEARCH
search_registration:
  registered_before_search = true
  window_frozen = true
  queries[purpose = SUPPORT | CHALLENGE | COUNTER_EVIDENCE]
search_receipts[executed, executed_at, result_count, receipt_ref]
mechanisms[anchor_status, support_source_ids, counter_source_ids,
           counter_disposition, downgrade{required, applied, steps}]
sources[published_at, source_grade, discipline, domain, research_class,
        independent, vendor_self_report]
philosophy_religion_register[discipline, usage, engineering_weight,
                             engineering_support, engineering_counterevidence]
```

**哲學／宗教另冊規則**：`usage` 只能是 `SEMANTIC_PROVENANCE_ONLY`；`engineering_weight=0`；`engineering_support=false`；`engineering_counterevidence=false`；且不得出現在任何 mechanism 的 `support_source_ids`／`counter_source_ids`。違者 `G4_PHILO_RELIGION_MISUSED`。

## 9. 成本漏斗與異常殺率

- `cost_funnel.layer_breakdown` 逐層：`in`、`killed`、`cost_units`、`kill_rate`（需等於 killed/in）。
- `total_cost_units` 必須等於各層成本和；`within_track_2_quota` 必須與 `total <= track_2_quota_units` 一致。
- 超過軌二配額 → 必須 `downgrade_triggered=true`、`downgrade_applied=true`、`over_limit_action=DOWNGRADE_TO_CORE_BOOKS_FIRST_LONG_TAIL_QUEUE`；否則 `GATE_COST_OVERFLOW`。
- 某層 `in >= cost_kill_anomaly_min_n` 且殺率為 0 或 ≥95% → 必須 `anomaly_review_required=true` 且有 `anomaly_review_ref`；否則 `GATE_COST_KILL_RATE_ANOMALY_UNREVIEWED`。
- 成本超限自動降級，不停等 Owner；紙面預設見 §11。

## 10. Schema 與 validator 的可執行介面

### 10.1 JSON Schema

- Draft：JSON Schema 2020-12；`$id = urn:gen0:paper:4plus1-gate:0.1.0`。
- 全部 object `additionalProperties:false`；未登記欄位不可帶入。
- 覆蓋：`candidate`、`pre_registration`、`automation_profile`、`dev_holdout`、`calibration`、`cost_funnel`、`layers.G1..G4`、`plus1`、`verdict`、`receipt`、`reasons`。
- 所有 fixture 根有 `paper_status=PROPOSED_GEN0_PAPER`、`synthetic_only=true`。

### 10.2 業務規則（標準庫可重跑）

`validate_gate.py` 使用 Python 3.12 stdlib，無外部套件，先做 schema 驗證，再做業務稽核：

- 缺候選前置 → `CANDIDATE_PREREQUISITE_MISSING`（fail-closed）
- 未登記欄位 → `GATE_UNREGISTERED_FIELD`
- 四重未全過不得進 +1 → `FOUR_GATES_NOT_ALL_PASS` / `UNKNOWN_BLOCKS_PLUS1`
- 4/4 不得當最終 PASS → `FOUR_OF_FOUR_NOT_FINAL_PASS`
- G4 無錨點未降級 → `G4_NO_ANCHOR_DOWNGRADE`
- 哲學／宗教當工程支持或反證 → `G4_PHILO_RELIGION_MISUSED`
- 未校準 checker → `GATE_UNCALIBRATED_CHECKER`
- 保留集漏擋 → `GATE_HOLDOUT_MISSED` + `GATE_VERSION_UNQUALIFIED`
- 成本超限未降級 → `GATE_COST_OVERFLOW`
- 事後改門 → `GATE_POST_HOC_TUNING`
- 整體全自動宣稱 → `GATE_AUTOMATION_OVERCLAIM`
- +1 未跑／未獨立驗收 → `PLUS1_NOT_RUN` / `PLUS1_UNVERIFIED_CLAIM` / `PLUS1_SELF_ACCEPT`
- +1 FAIL 無 RCA → `PLUS1_FAILED_RCA`

重跑（路徑以本 lane 為例）：

```powershell
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1221-1159-0_26.1221.1159.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe' -B .\validate_gate.py
```

退出碼語義：`0` = suite 正負例全部符合期望；陽性 fixture 的 `actual_audit_result=PASS`、陰性 fixture 均 `FAIL` 且 `fail_codes` 與 manifest 完全一致。**不代表**真實候選件可放行。

## 11. 未定／缺值預設草案（`PROPOSED_GEN0_PAPER`，待 Owner 整表接受）

| 情境 | 預設處理 | 理由碼 |
|---|---|---|
| 候選前置缺任一必填 | 拒收，不補值、不進 G1 | `CANDIDATE_PREREQUISITE_MISSING` |
| 無來源 hash/locator 或四層證據缺格 | fail-closed | 同上 |
| 證據不足／欄位矛盾／未決衝突 | 標 UNKNOWN 或 FAIL，不得進 +1 | `..._UNKNOWN` / `G2_UNRESOLVED_CONFLICT` |
| G4 無外部錨點 | 必須 `NO_EXTERNAL_ANCHOR`＋降一級＋候選與 mechanism 雙重 declaration | 缺者 `G4_NO_ANCHOR_DOWNGRADE` |
| checker 未校準或 calibration 無效 | 不得單獨放行／不得簽 PASS | `GATE_UNCALIBRATED_CHECKER` |
| 誤放 ≤5% 但 n 未達 floor 或 CI 上界 >5% | 視為未校準，不放行 | `GATE_SAMPLE_FLOOR_NOT_MET` / `GATE_FALSE_RELEASE_CI_EXCEEDED` / `GATE_UNCALIBRATED_CHECKER` |
| holdout 漏擋 | 該 GATE 版本直接不合格（不是只記 warning） | `GATE_HOLDOUT_MISSED` + `GATE_VERSION_UNQUALIFIED` |
| known-bad 漏擋或未全集重跑 | 版本不合格 | `GATE_KNOWN_BAD_MISSED` / `GATE_KNOWN_BAD_NOT_RERUN` |
| 成本超軌二配額 | 自動降級核心冊先行、長尾排隊；未降級才 fail | `GATE_COST_OVERFLOW` |
| 事後改門、看結果調門 | 無效，重新版本化＋全集重跑 | `GATE_POST_HOC_TUNING` |
| 整體宣稱全自動 | 禁止，只認逐層級別 | `GATE_AUTOMATION_OVERCLAIM` |
| +1 FAIL | 三類歸因 + RCA + known-bad + 校準回饋 + 全程重跑 | `PLUS1_FAILED_RCA` / 缺欄 fail-closed |
| 同因連續兩輪 FAIL | 強制方法 RCA，不改門救同一件 | `Method-RCA` 狀態 |
| 早退／超時 | 不得自動放行；保持 UNKNOWN/NOT_FINAL | `UNKNOWN_BLOCKS_PLUS1` |

## 12. Typed reason code 目錄（validator 實際輸出）

> validator 另會輸出 `SCHEMA_VALIDATION_FAILED`（其他 schema 錯）、`SCHEMA_INVALID_JSON`（讀檔失敗）、`VALIDATOR_INTERNAL_ERROR`（fail-closed）。

| 群組 | 代碼 |
|---|---|
| 前置／版本 | `CANDIDATE_PREREQUISITE_MISSING`、`CANDIDATE_SOURCE_MUTABLE`、`CANDIDATE_SUPERSEDED`、`REENTRY_RCA_REQUIRED`、`ROLE_SEPARATION_VIOLATION` |
| G1 | `G1_ORPHAN`、`G1_CONFLICT`、`G1_NO_CLOSURE`、`G1_MISSING_EVIDENCE`、`G1_EMPTY_MECHANISM`、`G1_COVERAGE_GAP`、`G1_UNKNOWN` |
| G2 | `G2_DANGLING_REF`、`G2_UNRESOLVED_CONFLICT`、`G2_DUPLICATE_CONFLICT`、`G2_ALIAS_REFERENCE`、`G2_COVERAGE_GAP`、`G2_UNKNOWN` |
| G3 | `G3_SEMANTIC_DRIFT`、`G3_HMGF_CONFLICT`、`G3_UNMAPPED_OBLIGATION`、`G3_UNSUPPORTED_CLAIM`、`G3_SECOND_AUTHORITY_ROOT`、`G3_BYPASS_PATH`、`G3_UNKNOWN` |
| G4 | `G4_NO_ANCHOR_DOWNGRADE`、`G4_COUNTER_SEARCH_MISSING`、`G4_GRADE_INSUFFICIENT`、`G4_PHILO_RELIGION_MISUSED`、`G4_CHERRY_PICKING`、`G4_OUT_OF_WINDOW_SOURCE`、`G4_OUT_OF_SCOPE_DOMAIN`、`G4_DANGLING_SOURCE`、`G4_COUNTER_EVIDENCE_UNPROCESSED`、`G4_MECHANISM_UNACCOUNTED`、`G4_UNKNOWN` |
| +1／判定 | `PLUS1_NOT_RUN`、`PLUS1_FAILED_RCA`、`PLUS1_SELF_ACCEPT`、`PLUS1_UNVERIFIED_CLAIM`、`PLUS1_UNKNOWN`、`PLUS1_NOT_PASSED`、`PLUS1_ELIGIBILITY_INCONSISTENT`、`FOUR_GATES_NOT_ALL_PASS`、`UNKNOWN_BLOCKS_PLUS1`、`FOUR_OF_FOUR_NOT_FINAL_PASS`、`VERDICT_INCONSISTENT` |
| Gate 升級 | `GATE_AUTOMATION_OVERCLAIM`、`GATE_POST_HOC_TUNING`、`GATE_UNCALIBRATED_CHECKER`、`GATE_HOLDOUT_MISSED`、`GATE_HOLDOUT_TUNED`、`GATE_HOLDOUT_CONTAMINATION`、`GATE_KNOWN_BAD_MISSED`、`GATE_KNOWN_BAD_NOT_RERUN`、`GATE_VERSION_UNQUALIFIED`、`GATE_VERSION_MISMATCH`、`GATE_COST_OVERFLOW`、`GATE_COST_ARITHMETIC_MISMATCH`、`GATE_COST_QUOTA_FLAG_MISMATCH`、`GATE_COST_KILL_RATE_ANOMALY_UNREVIEWED`、`GATE_SAMPLE_FLOOR_NOT_MET`、`GATE_FALSE_RELEASE_CI_EXCEEDED`、`GATE_CALIBRATION_CI_MISMATCH`、`GATE_CALIBRATION_ARITHMETIC_MISMATCH`、`GATE_CALIBRATION_EXPIRED`、`GATE_WEAKENED_RELEASE_LINE`、`GATE_UNREGISTERED_FIELD` |

## 13. 計算示例

### 13.1 4/4 PASS 只是進場資格

陽性 fixture：G1–G4 全 `PASS`，且 `plus1.status=PASS`、`experiment.result=PASS`、`acceptance.decision=PASS`、acceptor 非作者／非 checker、校準有效 → `verdict.decision=FINAL_PASS`。  
若把 `plus1` 改為 `NOT_RUN` 而 `verdict` 仍寫 `FINAL_PASS`：validator 記 `PLUS1_NOT_RUN` + `FOUR_OF_FOUR_NOT_FINAL_PASS`（negative `negative_four_of_four_direct_final_pass.json`）。

### 13.2 UNKNOWN 不得進 +1

若 G3=`UNKNOWN`，`plus1.status=PASS`：G3 檢查未全過（`G3_UNMAPPED_OBLIGATION`）＋`G3_UNKNOWN` ＋ `UNKNOWN_BLOCKS_PLUS1` ＋ `FOUR_OF_FOUR_NOT_FINAL_PASS`；結果 FAIL（negative `negative_unknown_enters_plus1.json`）。

### 13.3 Wilson CI

```
Wilson upper(k, n) = [p + z^2/(2n) + z*sqrt((p(1-p) + z^2/(4n))/n)] / [1 + z^2/n]
z = 1.959963984540054, p = k/n
```

- `k=2, n=200`：upper = `0.03572176...` ≤ 0.05；點估計 0.01；樣本 200 達 floor 74 → 通過。
- `k=4, n=50`：upper = `0.18838247...`；點估計 0.08；n < 74 → `GATE_FALSE_RELEASE_CI_EXCEEDED` + `GATE_SAMPLE_FLOOR_NOT_MET`，且有效校準不成立 → `GATE_UNCALIBRATED_CHECKER`（negative `negative_calibration_floor_and_ci_fail.json`）。

### 13.4 成本漏斗

- 陽性：各層成本 `5+5+10+15+25=60`，配額 100 → `within_track_2_quota=true`，不降級。
- 成本超限例：成本 `30+30+30+25+25=140`，配額 100，`within_track_2_quota=false`，但 `downgrade_triggered=false`、`downgrade_applied=false`、`over_limit_action=NONE` → `GATE_COST_OVERFLOW`。若已套用 `DOWNGRADE_TO_CORE_BOOKS_FIRST_LONG_TAIL_QUEUE` 且兩旗標 true，成本控制通過並記錄降級。

### 13.5 Holdout 與 known-bad

- holdout 的 `missed_case_ids=["HB-007"]` → `GATE_HOLDOUT_MISSED` + `GATE_VERSION_UNQUALIFIED`。
- known-bad 的 `missed_case_ids=["KB-004"]` → `GATE_KNOWN_BAD_MISSED` + `GATE_VERSION_UNQUALIFIED`。
- 即使 `version_qualification.qualified` 被寫成 true，validator 仍以實際 missed 清單強制判不合格（fail-closed）。

### 13.6 +1 FAIL 無 RCA

`plus1.status=FAIL`、`experiment.result=FAIL`、`falsification_condition_met=true`，但 `rca.performed=false`、無歸因／根因／修補／calibration feedback／known_bad entry／full rerun → `PLUS1_FAILED_RCA`；`verdict` 即便寫 `FINAL_FAIL` 也不能當已閉環，必須修補後重走。

## 14. 限制與實際驗證結果

- 本 lane 的 `VALIDATION-RESULTS.json` 是由 `validate_gate.py` 實際執行產生：共 **22** 個 fixture（1 正例、21 負例），正例 PASS、21 負例全部 FAIL，且每個負例的實際 reason codes 與 manifest 期望完全一致，suite exit code = 0（詳見該 JSON 及 `GAPS-AND-CLOSURE.md`）。
- 這是 **paper-only 自測**：所有 counts、來源、校準、A 實驗、成本均為 synthetic；未連網、未讀憑證、未執行 PC 原件程式、未建立正式帳本效果。
- 尚未證明：真實 checker 的誤放率、真實 holdout／known-bad 覆蓋、實際 G3 異源 judge 配置、G4 真實搜尋成本／召回、A 實驗自動化與真正獨立驗收、4+1 全程無人值守。上述缺口不得被本文件或 fixtures 掩蓋。
