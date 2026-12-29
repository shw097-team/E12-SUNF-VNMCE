# HANDOFF TO TRACK1 — track2-closure-2026-12-29 shadow 供件交付與回流介面

> 從：`track2-closure-2026-12-29` / `track2-shadow-lane-subagent`
> 給：軌一（SWNF GENIE / shadow intake、experiment）
> 時間：2026-12-29T00:53:11Z（08:53:11+08:00）
> 宣稱上限：`TEST_ENV_ONLY`；`declared_claim_ceiling=DESIGN_ONLY`；`owner_acceptance=PENDING_OWNER`；`authority_granted=false`

## 1. 這次交給軌一的是什麼

1. **v3 交付信封（尚待主 session 填入 manifest sha）**：`shadow/TRACK1-HANDOFF-ENVELOPE-V3.json`
   - 指向 `track2-closure-2026-12-29/supply-v3/SUPPLY-MANIFEST.json`（主 session 產出）。
   - **現況 `intake_ready=false`**：`manifest_sha256` / `supply_manifest_sha256` / `subject_sha256` 係明確 placeholder（`__PENDING_FILL_SHA256_OF_supply-v3/SUPPLY-MANIFEST.json_RAW_BYTES__`），counts 欄位亦為 `__PENDING_…__`，因為本 lane 產生時 `supply-v3` 還是空的（0 檔）。
   - 交付軌一前，主 session 必須完成：填 sha、填 counts、重算 `adapter_digest = sha256_hex(utf8(subject_sha256 + ':' + item_count))`、設 `intake_ready=true`、清空 `pending_fill_fields`。見信封內 `finalization.steps` 與 `shadow/README.md §3`。
   - **軌一收件硬規則**：`intake_ready != true`，或檔內仍有任何 placeholder，或 `sha256(raw supply-v3/SUPPLY-MANIFEST.json) != manifest_sha256` → **拒收**。
   - 另有 `shadow/SHADOW-DELIVERY-ENVELOPE.template.json`（`{{TOKEN}}` 模板）可對照。
2. **回流接收器**：`shadow/BACKFLOW-RECEIVER-SPEC.json` — 收 `E12_TRACK1_EXPERIMENT_REPORT/1`。
3. **回流掃描結果**：`shadow/BACKFLOW-SCAN-RESULT.json` — 結論 `NO_TRACK2_TARGET_BACKFLOW_OBSERVED`。
4. **修補翻譯 SOP**：`shadow/REPAIR-TRANSLATION-SOP.json` — 每 finding 上限 3 輪。
5. **誤擋判定邊界**：`shadow/FALSE-BLOCK-ADJUDICATION-BOUNDARY.json`。

## 2. 目前沒有「針對本 session 的回流」

本 lane 唯讀掃過既有的軌一位置，**沒有**找到針對 `track2-closure-2026-12-29` 或 `supply-v3` 的 experiment report。唯一存在的是軌一 2026-12-28 的 ACC-1 shadow 量測（`SWNF GENIE_Workspace/gen1/measurement/acc1-shadow-2026-12-28`，官方 R4，`run_id=TRACK1-ACC1-SHADOW-2026-12-28`，`claim_ceiling=TEST_ENV_ONLY`），它是軌一自己的已結案量測：
- 90 題是軌一自建答案卷（74 clean＋16 植入缺陷）；5 張 `TRACK2_DECODED`（T1-SH-041..045）取自 gen1 本地 `artifacts/e12/candidates/CAND-E12-*-001.json`，不是 supply-v2/v3，也沒有 `subject_manifest_sha256`；
- 其 schema 是軌一內部 schema（`TRACK1-OFFICIAL-ROUND/1` 等），不是 `E12_TRACK1_EXPERIMENT_REPORT/1`；
- 它早於 supply-v3，且 gen1 內對 `track2-closure|track2-full|supply-v2|supply-v3|E12_TRACK1_EXPERIMENT_REPORT` **0 命中**。
因此軌二**不把它當回流**、不代判、不挪用其數字、不捏造；詳細 sha256 與理由見 `BACKFLOW-SCAN-RESULT.json`。該封存我們全程唯讀，未改一字。

## 3. 軌一接下來可以做什麼（也請不要做什麼）

**可以 / 請做**
- 等主 session 把 `TRACK1-HANDOFF-ENVELOPE-V3.json` finalize（`intake_ready=true` 且 `manifest_sha256` 真值）後，再對 `supply-v3` 做軌一自己的 shadow intake／實驗量測（量測是本軌一專屬，軌二不跑）。
- 若要做實驗回流，依 `shadow/BACKFLOW-RECEIVER-SPEC.json` 產出 `E12_TRACK1_EXPERIMENT_REPORT/1`：
  - 13 個必填欄位：`report_id`、`subject_manifest_sha256`、`model_identity`、`route`、`items`、`sample_size`、`interception_decisions`、`false_block_count`、`wilson_95_interval`、`calibration_state`、`raw_artifacts`、`claim_ceiling`、`independent_reviewer`；
  - 每件 6 欄：`candidate_id`、`decision`、`reason_code`、`evidence_sha256`、`model_identity`、`timestamp`；
  - `decision` 只准 `INTERCEPT / PASS / UNKNOWN_BLOCKED / NOT_RUN`；
  - `subject_manifest_sha256` 必須等於 finalized 信封的 `manifest_sha256`（= supply-v3 manifest 的 raw-bytes sha256）；
  - `raw_artifacts` 附路徑＋sha256（含 shadow event ledger 與封存答案卷／揭曉紀錄）；
  - `claim_ceiling` 不得超過 `TEST_ENV_ONLY`；
  - `independent_reviewer` 不得是軌二、也不得是該報告作者，且要綁 `report_sha256`。
- 把報告放到 `track2-closure-2026-12-29/shadow/backflow-inbox/<report_id>/`（或主 session 指定位置）；軌二會存 sha256＋原樣副本、跑 RCV-01..12 驗證。

**請不要做**
- 不要在任何 `intake_ready=false` 或含 placeholder 的信封上收件。
- 不要修改 `supply-v3`（唯讀消費）；不要要求軌二跑 shadow 量測或代填決策。
- 不要把 `false_block` 的最終判定交給軌二：**`false_block` 只由軌一實驗（對封存答案卷計分）＋獨立第三方審查人（非軌一報告作者、非軌二）判定**；軌二隻能逐字引用 `TRACK1_REPORTED: false_block_count=… (report_sha256=…)`。
- 不要以這次信封做任何升格／發布／SUNF 組裝依據（`dual_promotion_allowed=false`、`authority_granted=false`）。

## 4. 軌二收到有效回流後會做什麼

- 驗證通過 → 對每個 finding 走 `REPAIR-TRANSLATION-SOP.json`：`root_cause → fixed_artifact_sha256 → full_regression（mutation 1.0、shuffle 0.0、effective_n≥74、三軸、決定性重播…）→ fresh_context_review`，再以**新 manifest sha** 重新交付（舊版保留、append-only supersede，不靜默替換）。
- 每 finding 上限 **3 輪**；未收斂 → `STOP_AND_RECORD_RESIDUAL_HOLD_NO_SILENT_REPLACEMENT`（impact / trigger / due_date / compensation 四欄齊），blocking 未清不得當出口。
- 軌二不會自行改判 false_block，也不會以本地 gate 反駁軌一；爭議預設 HOLD，交由獨立審查人／Owner 裁定。

## 5. 邊界與停點

- 本 lane 不跑 shadow 量測、不發布、不花費、不碰憑證；不改軌一本體（gen1）與 track2-full 封存證據；未組裝 AMBP／SUNF；未開 ACC-2／Gen2。
- `owner_acceptance=PENDING_OWNER`；宣稱上限 `TEST_ENV_ONLY`（declared `DESIGN_ONLY`）。
- 本 lane 交付即停；組裝、升格、初步實作待 Owner 授權。
