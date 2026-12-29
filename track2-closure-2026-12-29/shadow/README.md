# shadow/ — 軌二 closure 的 shadow 供件交付與回流 lane（T10）

> session：`track2-closure-2026-12-29`｜lane：`track2-shadow-lane-subagent`｜產生時間：2026-12-29T00:53:11Z（08:53:11+08:00）
> 宣稱上限：`TEST_ENV_ONLY`；declared claim ceiling：`DESIGN_ONLY`；`owner_acceptance=PENDING_OWNER`；`authority_granted=false`；`dual_promotion_allowed=false`
> 唯一寫入範圍：本目錄 `shadow/`。其餘（SWNF_Workspace、track2-full、source、AES 本體、軌一本體）全程唯讀，0 修改。

## 0. 一句話狀態

**掃描結論：`NO_TRACK2_TARGET_BACKFLOW_OBSERVED`** — 現有軌一位置（`gen1/measurement/acc1-shadow-2026-12-28`、`gen1/ledger/shadow-acc1-2026-12-28`）只有軌一自己已封存的 ACC-1 shadow 量測（官方 R4，`run_id=TRACK1-ACC1-SHADOW-2026-12-28`），**不是**針對本 session 或 `supply-v3` 的回流；已如實記錄、不捏造、提供接收器待收。
**沒有執行或模擬 shadow 量測；沒有對外發布；沒有花費（real_spend=0）；沒有碰憑證。**

## 1. 檔案清單

| 檔案 | sha256 | 角色 |
|---|---|---|
| `TRACK1-HANDOFF-ENVELOPE-V3.json` | `6d09720df4da9a3d3955b905c005423e87e1f84cb10a51098cc3e329e5549898` | 給軌一的 v3 交付信封（instance）。指向 `supply-v3/SUPPLY-MANIFEST.json`；目前 `intake_ready=false`，`manifest_sha256` 為清楚標示的 placeholder，待主 session 封存 supply-v3 後填入。 |
| `SHADOW-DELIVERY-ENVELOPE.template.json` | `46da3ebf61f46579e4fc4def599d27c8ee5cd2c85e8d99bf75acd9e5192fca6d` | 同結構 `{{TOKEN}}` 模板＋token 說明；主 session 可直接照填。 |
| `BACKFLOW-RECEIVER-SPEC.json` | `218571cf26a7beed2e1689eb3f5d4a048455d01f58a54e4d7013de88415d54ea` | 回流接收器規格：`E12_TRACK1_EXPERIMENT_REPORT/1` 全部 13 個必填欄位、per-item 6 欄、4 個合法 decisions、12 條驗證碼 RCV-01..12、拒收與收件後路由。 |
| `BACKFLOW-SCAN-RESULT.json` | `f9d8cdc648bd10e1d24ec4405c6923bb81a7354346338ebe1aeb3b2e3997fee8` | 回流掃描結果：來源路徑、anchor 檔 sha256、搜尋證據、找到什麼、為何不可作本 session 回流。 |
| `REPAIR-TRANSLATION-SOP.json` | `785e335f0591cd640b3340f20462ddd94ec836714870340b7e83bb20bf274def` | 回流修補翻譯 SOP：每 finding 上限 3 輪；每輪 `root_cause → fixed_artifact_sha256 → full_regression → fresh_context_review`（＋redeliver）；未收斂入 residual HOLD；禁止靜默替換。 |
| `FALSE-BLOCK-ADJUDICATION-BOUNDARY.json` | `c38b5f80986fab9712b5c0208462775a172895e518a4344c0f8e514fdb0b9641` | 誤擋判定邊界：false_block 只由軌一實驗（封存答案卷計分）＋獨立第三方審查人判定；軌二不自跑、不自判、不自簽。 |
| `HANDOFF-TO-TRACK1.md` | 見 `SHA256SUMS.txt` | 給軌一 shadow intake 的一頁交接：現在該做什麼、不要做什麼、怎麼回流。 |
| `SHA256SUMS.txt` | （自身除外） | 本目錄全部檔案的 sha256 清單。 |

> 註：`SHA256SUMS.txt` 是本 lane 交付當下（信封尚未 finalize）的快照；主 session 填入 supply-v3 manifest sha 後，請重算 `TRACK1-HANDOFF-ENVELOPE-V3.json` 的 sha 並更新 `SHA256SUMS.txt`。

## 2. 掃描結果摘要（詳見 `BACKFLOW-SCAN-RESULT.json`）

- 掃描來源：
  1. `C:/Projects/Agent_Workspace/E12 & SUNF-VNMCE_Workspace/SWNF_Workspace/SWNF GENIE_Workspace/gen1/measurement/acc1-shadow-2026-12-28/`（1,428 檔 / 60,660,133 bytes；R4 官方輪 30 檔）
  2. `.../gen1/ledger/shadow-acc1-2026-12-28/shadow-events.jsonl`（211,493 bytes、364 行、sha256 `0ab4e299…`；末事件 `SHADOW_SUMMARY_PRE_REVEAL` 綁 summary sha256 `2d96afb2…`）
  3. `.../gen1/` 根目錄 HANDOFF/EXIT-REPORT（Gen1 期，不是 shadow 回流）
  4. 本 session `shadow/`（掃描時 0 檔）與 `supply-v3/`（掃描時 0 檔；manifest 尚未存在）
  5. `fabric/FLYWHEEL-RETURN-INTERFACE.json`（全 workspace 唯一出現 `E12_TRACK1_EXPERIMENT_REPORT` 字樣之處，只是 schema 宣告，sha256 `bbb162c4…`，兩個 session 各一份、位元相同）
- 搜尋證據：gen1 內對 `E12_TRACK1_EXPERIMENT_REPORT|track2-closure|track2-full|supply-v3|supply-v2` → **0 命中**；全 workspace 對 `E12_TRACK1_EXPERIMENT_REPORT` → 只中 2 個 schema 宣告檔，0 份 report；gen1 以外無任何 EXPERIMENT-REPORT / BACKFLOW 命名檔案。
- 找到的軌一 shadow 材料：gen1 ACC-1 shadow 官方 R4（`n=90`＝74 clean＋16 植入缺陷；would_block 16 / would_allow 74；gen1 false_release 0 / false_block 0；Wilson95 upper 0.049349779…；seat2 R4 calibrated=true；30 筆殘餘；`claim_ceiling=TEST_ENV_ONLY`）。其中 5 張卡是 `TRACK2_DECODED`（T1-SH-041..045），來源是 **gen1 本地** `artifacts/e12/candidates/CAND-E12-*-001.json`，**不是** supply-v2 / supply-v3，也沒有任何 `subject_manifest_sha256` 綁定。
- **不可用原因**：不是寄給本 session / supply-v3（0 引用）；schema 是軌一內部 schema 不是 `E12_TRACK1_EXPERIMENT_REPORT/1`（13 個必填欄位皆缺）；無 manifest sha 綁定且量測早於 supply-v3（2026-12-28T16:52Z 封存，早於 track2-full 18:29Z 與本 session 00:46Z）；它是軌一自己的已結案量測，軌二不可挪用、不可代判、不可捏造回流。
- 影響：**對交付零影響**。接收器已就位，狀態 `WAITING_FOR_FIRST_VALID_E12_TRACK1_EXPERIMENT_REPORT`；false_block adjudication 狀態 `NOT_AVAILABLE`。

## 3. 主 session 交付前必做：把信封 placeholder 填掉

`TRACK1-HANDOFF-ENVELOPE-V3.json` 目前 `intake_ready=false`、`binding_status=PENDING_SUPPLY_V3_MANIFEST_FINALIZATION`，`manifest_sha256`/`supply_manifest_sha256`/`subject_sha256` = `__PENDING_FILL_SHA256_OF_supply-v3/SUPPLY-MANIFEST.json_RAW_BYTES__`，counts 欄位皆 `__PENDING_…__`。**在 supply-v3 封存後、交給軌一前**要做：

1. 算 `sha256`（raw bytes）`track2-closure-2026-12-29/supply-v3/SUPPLY-MANIFEST.json`。
2. 三個 sha 欄位填同一值；`item_count/effective_count/raw_valid_count/effective_n/manifest_entry_count` 從 manifest 頂層同名欄位（`manifest_entry_count = len(entries)`）填入。
3. 重算 `adapter_digest = sha256_hex(utf8(subject_sha256 + ':' + item_count))`（與 `track2-full-2026-12-28/scaffold/fabric_adapter.py` 的 `FabricAdapter.to_handoff` 同公式）。
4. 改 `binding_status=BOUND_TO_SUPPLY_V3_MANIFEST`、`intake_ready=true`、`intake_blocked=false`、`intake_blocking_reason=""`、`pending_fill_fields=[]`、`finalization.finalized=true`。
5. 確認檔內**不再有任何 `__PENDING…__` 或 `{{…}}` placeholder**。
6. 如欄位有其他變動（mapped_types 等），更新 `companion_documents` 內的 sha 與 `SHA256SUMS.txt`。
7. 軌一側拒收規則：`intake_ready!=true` 或殘留 placeholder 或 manifest sha 不符 → 軌一必須拒收。

PowerShell 取 sha 範例：`(Get-FileHash -Algorithm SHA256 -LiteralPath '...\supply-v3\SUPPLY-MANIFEST.json').Hash.ToLower()`。

## 4. 回流怎麼進來（軌一 → 軌二）

1. 軌一在**自己的** shadow 實驗產出 `E12_TRACK1_EXPERIMENT_REPORT/1`（欄位與規則見 `BACKFLOW-RECEIVER-SPEC.json`；`subject_manifest_sha256` 必須等於已 finalized 信封的 `manifest_sha256`）。
2. 放到保留位置 `shadow/backflow-inbox/<report_id>/`（或主 session 指定位置）；軌二只存 sha256＋原樣副本，**不改內文**。
3. 接收器跑 RCV-01..RCV-12；不過 → `QUARANTINE_NOT_TRANSLATED`；過 → 進 `REPAIR-TRANSLATION-SOP.json`。
4. 修補：每個 finding 上限 **3 輪**，每輪 `root_cause → fixed_artifact_sha256 → full_regression → fresh_context_review`，再新 manifest sha 重新交付；未收斂 → `STOP_AND_RECORD_RESIDUAL_HOLD_NO_SILENT_REPLACEMENT`（impact/trigger/due_date/compensation 四欄齊），且 blocking 未清不得當出口。
5. false_block 只能由軌一實驗＋獨立第三方審查人判定（`FALSE-BLOCK-ADJUDICATION-BOUNDARY.json`）；軌二隻能逐字引用 `TRACK1_REPORTED` 數字並修自己的件。

## 5. 邊界（本 lane 全程遵守）

- 不跑 shadow 量測、不模擬、不記錄 interception decisions、不自判 false_block、不自簽 independent_reviewer。
- 不組裝 AMBP / SUNF、不升格、不開 ACC-2 / Gen2、不改 source / AES 本體 / 軌一本體 / track2-full 封存證據。
- 不發布、不花費（成本 0）、不碰憑證、不 UAC；本 lane 0 次第二席呼叫、0 shared Go。
- 宣稱上限 `TEST_ENV_ONLY` / `DESIGN_ONLY`；`owner_acceptance=PENDING_OWNER`。停點：交付本目錄即停；後續由主 session 完成 supply-v3、填信封、對外獨立審查與封存。

## 6. T10 對帳

| TASKS.tsv T10 要求 | 本 lane 狀態 |
|---|---|
| envelope 綁新 manifest | `TRACK1-HANDOFF-ENVELOPE-V3.json` 已就位；manifest sha 待主 session 封存 supply-v3 後填（現為明確 placeholder，`intake_ready=false`）；模板另附 |
| 回流接收器 | `BACKFLOW-RECEIVER-SPEC.json`（`E12_TRACK1_EXPERIMENT_REPORT/1` 全必填欄位＋RCV-01..12） |
| 回流掃描 | `BACKFLOW-SCAN-RESULT.json`（`NO_TRACK2_TARGET_BACKFLOW_OBSERVED`） |
| 修補上限 3 輪 | `REPAIR-TRANSLATION-SOP.json`（per-finding 3 輪硬上限、未收斂入 residual、禁靜默替換） |
| 不自跑/不自判 shadow、誤擋 | `FALSE-BLOCK-ADJUDICATION-BOUNDARY.json`；本目錄所有檔案均標 `track2_does_not_run_shadow=true` / `track2_shadow_measurement=NOT_RUN_BY_TRACK2` |


## Finalization note (2026-12-29)

- Envelope finalized and bound to `supply-v3/SUPPLY-MANIFEST.json` sha256 `b3896e1d03e855e5378aca3818ccc46fbe48aa27ac85e109823adbefcab7fcbf`.
- Item count `115`, effective_n `83`, intake_ready=true, no placeholders.
- Envelope sha256 after finalization: `354f1c4c06cf8c68f2834955f785725393447240ecc768c3364aad9862b4de2b`; receipt: `shadow/ENVELOPE-FINALIZATION-RECEIPT.json`.
