# G4 強錨判準凍結（先於搜尋）

- `criteria_id`：`G4-T57-STRONG-ANCHOR/1`
- 範圍：只重評 `permit_interception`、`effect_reconciliation`；`delegation_decay`、`evolution_eligibility` 不重判、不轉引為 implementation-proven。
- 起記帳：G4 `2/4`，分母固定 `4`；補不到維持 `DESIGN_ONLY`＋明文排除＋updated typed trigger；**禁止排除式全 MET**。
- **沿用既有嚴格窗與來源級別（不降標準）**：`2026-11-01..2026-12-29`；只收 T1 peer-reviewed／independent measurement、T2 final standard／official normative docs、或 pinned commit/tag 且 commit/version 窗內的獨立實作。arXiv/Zenodo/Figshare/SSRN preprint、非 final Internet-Draft、undated page/blog、社群 prototype/自評均不可作強錨。

## 強錨判準（凍結）

1. 來源類別：一手來源（final standard/spec、official normative docs、peer-reviewed；具責任者與版本/日期）或獨立實作（pinned repo tag/commit＋file-level locator）。Undated rolling page、preprint、blog、自我評估、名稱相似皆不算。
2. 必須錨定核心動力學，不是名稱/術語/縮寫/領域相似。只寫 policy enforcement point、reconciliation、idempotency 而無前效攔截/對帳動力學者，blocking。
3. 逐主張五要件：原件定位＋逐字引文＋版本/雜湊＋推導活動＋責任者；未錨定主張列 residual。
4. 三層核銷：
   - `structural`：provenance、責任者、primary/independent 性質、精確 locator、raw bytes hash。
   - `resolvability`：locator/URL/version 可解析；存檔 raw bytes 可重算。
   - `semantic`：引文蘊含所稱動力學；列入 countercheck；不得名稱承接或過度推論。
5. 獨立實作須在可執行源碼或 pinned official behavior docs 露出該機制路徑；引文需指到 enforcement/reconciliation 路徑，不是只有模組名。
6. reference-only strong anchor ≠ E12 implementation proof、runtime qualification、formal qualification 或 runtime 升格；全程 `TEST_ENV_ONLY`／`DESIGN_ONLY`／`non-runtime`。

## Blocking

`NAME_CARRYOVER_WITHOUT_DYNAMICS`、`STANDARD_RELAXATION_TO_FORCE_PASS`、`NO_PER_CLAIM_LOCATOR_OR_QUOTE`、`NO_VERSION_OR_HASH_OR_RESPONSIBLE_PARTY`、`UNDATED_ROLLING_DOC_OR_PREPRINT_AS_STRONG_ANCHOR`、`IMPLEMENTATION_ANCHOR_CLAIMED_AS_E12_IMPLEMENTATION_PROOF`、`EXCLUSION_STYLE_ALL_MET`、`REFERENCE_ONLY_TO_RUNTIME_PROMOTION`。

## 補不到時

維持 `DESIGN_ONLY`、明文排除雙升格、更新 typed trigger（owner／解除條件／重跑證據）；不擋結案，擋升格宣稱。
