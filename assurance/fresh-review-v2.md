# Fresh-context review v2（有界快速複核）

**Scope**：`AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_2026-12-24`  
**Review type**：bounded read-only recheck  
**Final verdict**：`REJECT`

## 方法

- 僅讀取指定 9 個檔案；未連網、未讀憑證、未執行測試、未 import 或執行來源程式、未寫入 JIT 或其他產物。
- 小檔全文閱讀；`research/jit-state.json` 以 JSON 解析讀取指定欄位、相關 nodes 與 events；`assurance/sunf-verify.json` 全文閱讀。
- Schema 僅檢查 `$defs` 中 `QualificationReceipt`、`ReleaseDecision`、`HandoffEnvelope`、`EffectIntent`、`EffectReceipt`、`LKGManifest`；gate 僅檢查 `harness/sunf_gate.py` 的 `validate_qualification`／`evaluate_release`（第 146–193 行）。
- 藍圖先以標題定位，再僅閱讀 §0（第 16–51 行）、§7.2（388–397）、§7.5（438–450）、§12.1（667–672）、§13.4（744–749）；`README.md` 僅讀前 45 行。
- 以 PowerShell `Get-Item`／`Get-FileHash -Algorithm SHA256` 唯讀重算目前藍圖 bytes 與 SHA-256，未執行 verifier。
- 唯一寫入為本檔 `assurance/fresh-review-v2.md`。

## 已讀檔案

| 檔案 | 實際閱讀範圍 |
|---|---|
| `assurance/fresh-review-v1.md` | 全文（舊 verdict 與 F-01–F-05） |
| `research/fresh-review-repair-ledger.json` | 全文 |
| `assurance/sunf-verify.json` | 全文（最新收據） |
| `research/jit-state.json` | 指定頂層狀態、相關 nodes、events 與 gaps 記錄（最新） |
| `evidence/unit-tests.txt` | 全文（最新測試紀錄） |
| `deliverables/contracts/sunf-hmgf-contract-v1.schema.json` | 僅指定六類定義 |
| `harness/sunf_gate.py` | 僅 `validate_qualification`、`evaluate_release`（146–193） |
| `deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` | 僅 §0、§7.2、§7.5、§12.1、§13.4 |
| `README.md` | 僅前 45 行 |

## F-02 收據綁定重算

`assurance/sunf-verify.json` 頂層為 `ok=true`，內層 `blueprint_required_chapters.ok=true`，但收據值與目前藍圖不符：

| 項目 | 收據記載 | 目前檔案實測 | 相符 |
|---|---:|---:|---|
| bytes | 83,142 | 83,978 | **否** |
| SHA-256 | `7b062061a895ecb6d755aea29b1a9464825dd96d2c26d8b40beabca43954ebb4` | `68f7e726b16d56ff1fc78944272f47a3532fbf229e9b64ad8558708ddb21a954` | **否** |

因此 `sunf-verify.json` 目前仍不是現行藍圖內容的可重算收據，F-02 **未修復**。

## F-01–F-05 複核表

| ID | 原嚴重度 | 結果 | 查證摘要 |
|---|---|---|---|
| F-01 | BLOCKER | **PASS** | `jit-state.json`：`status=COMPLETE`、`triggered=true`、`gap_rounds=1`、`gaps=[]`、`required_missing=[]`、`pending_gap_closure=false`、`next_actions=[]`。O4 `DONE`（attempts=2）、O1b／O3b `DONE`、O6／O7／O8 `DONE`。events：O4 記錄 gap → O1b → O3b → O4 recheck；O6 event 為 `status=DONE, triggered=true`；O7／O8 event 均 `DONE`。`sunf-verify.json` 的 `jit_dynamic_dag_complete.ok=true`、`errors=[]`、全部 nodes `DONE`。 |
| F-02 | BLOCKER | **FAIL** | 見上表：收據 bytes／SHA-256 均不符合目前藍圖；頂層與內層雖宣稱 `ok=true`，證據未綁定現行內容。 |
| F-03 | HIGH | **PASS** | Schema `QualificationReceipt` 已 required `expected_cases_manifest_ref`（非空字串）、`exact_cases`（`minItems=1`、`uniqueItems=true`）、`skipped_cases`（`maxItems=0`）、`issued_at`／`expires_at`。Gate 檢查 manifest ref 非空、`sorted(exact_cases)==sorted(required_cases)` 且無重複、`skipped_cases==[]`、issuer 經 casefold 後不得在 author principals／別名集合內、`expires_at` 可解析且未過期，並要求 verdict／digest／authority／signature_ref／checker_version 等欄位。 |
| F-04 | MEDIUM | **PASS** | Schema `ReleaseDecision.required_gates[].gate_id` 已列舉六個 gate ID；gate 對不在 `RELEASE_GATE_IDS` 的 ID 加入 `unknown_gate:*` 並回 `FAIL_CLOSED`，同時拒絕重複及缺少六個必要 gate。測試紀錄載有 `test_release_unknown_gate_fails_closed ... ok`（本輪未重跑）。 |
| F-05 | LOW | **PASS** | 藍圖 §0 第 22 行已寫「§0–§15 共十六章」；`README.md` 第 9–10 行亦寫「16 章完整方案（§0–§15）」，表述一致。 |

## 新 finding 與其他檢查

- **新增 blocker**：無。
- **仍存在之 blocker**：既有 F-02 未結清；收據宣稱 `ok=true`，但 bytes 與 SHA-256 均不綁定目前藍圖，故仍須 `REJECT`。
- 非阻斷性邊界：`validate_qualification` 只確認 `expected_cases_manifest_ref` 非空，並不自行載入 manifest 或比對該 ref 與受信任 manifest；`required_cases` 必須由呼叫端自 frozen manifest 正確提供。此為呼叫端／整合層責任，不另列 blocker。
- Schema 的 `HandoffEnvelope`（`authority_granted: const false`、必要 scope／mapped types／TTL 欄位）、`EffectIntent`／`EffectReceipt`（三態 outcome、attempt 1–2、nullable readback 欄位）與 `LKGManifest`（restore_tested、readback、rollback／effect-ledger／history refs）在本次指定定義範圍內未見新增 blocker。
- `evidence/unit-tests.txt` 記載 `Ran 60 tests ... OK`，包含 qualification exact-set／manifest-ref／skipped／self-issued／expired 與 release unknown-gate 負向案例；本輪僅讀收據，未獨立執行測試。

## 剩餘限制

- 僅審查上述指定檔案與指定章節／定義／函式，未審閱完整 schema、gate、藍圖、verifier／bundle builder、examples、report-audit、來源 manifest、lane 報告或測試原始碼。
- 未重跑 `test_sunf_gate.py`、`sunf_verify.py` 或 `build_bundle.py`；60 tests 與 schema／bundle 等收據結果僅屬既有紀錄，未經本輪獨立確認。
- 未驗證 JIT 事件是否確由 CKRS CLI 產生、全域時序或不可否認 provenance；僅確認目前檔內狀態與事件欄位自洽。
- 未進行密碼學簽章驗證、principal registry／簽章金鑰查驗或主機真實性驗證；gate 僅作結構與跨欄位檢查。
- 未驗證 Owner ACK、正式 TQAEP qualification、production Runtime、實機 effect/readback 或可還原 production LKG；本輪結果僅供目前候選產物之唯讀複核。

## 最終 verdict

`REJECT`