# Fresh-context review v3（有界快速複核）

**Scope**：`AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_2026-12-24`  
**Review type**：bounded read-only recheck  
**Final verdict**：`ACCEPT_WITH_LIMITATIONS`

## 方法與已讀範圍

- 僅重讀目前 `assurance/sunf-verify.json`、藍圖檔案 raw bytes／SHA-256，以及 F-01／F-03／F-04／F-05 的直接核對點；未廣讀其他檔案、未連網、未讀憑證、未執行測試或 verifier。
- 以 PowerShell `Get-Item`／`Get-FileHash -Algorithm SHA256` 唯讀重算藍圖目前檔案大小與原始位元組雜湊。
- 重讀 `research/jit-state.json` 的頂層狀態、O1b／O3b／O4／O6／O7／O8 nodes 與相關 events。
- 重讀 schema 的 `QualificationReceipt`、`ReleaseDecision` 指定約束與 `harness/sunf_gate.py` 的 `validate_qualification`／`evaluate_release`。
- 重讀藍圖第 22、390、395、447、671、746–747 行及 `README.md` 前 45 行相關表述；重讀 `evidence/unit-tests.txt` 結尾與四項新負向測試列。
- 唯一寫入為本檔 `assurance/fresh-review-v3.md`。

## F-02 收據重綁定核對

| 項目 | `sunf-verify.json` 記載 | 目前藍圖實測 | 結果 |
|---|---:|---:|---|
| bytes | 83,978 | 83,978 | **相符** |
| SHA-256 | `68f7e726b16d56ff1fc78944272f47a3532fbf229e9b64ad8558708ddb21a954` | `68f7e726b16d56ff1fc78944272f47a3532fbf229e9b64ad8558708ddb21a954` | **相符** |

- 頂層 `ok=true`；`blueprint_required_chapters.ok=true`、`missing_tokens=[]`；其餘列示 checks 均為 `true`。
- 收據維持 `claim_scope=TEST_ENV_ONLY`、`host_authenticity_verified=false`、`formal_qualification=false`。
- **F-02：PASS（已修復）**。本輪僅確認最新收據已綁定目前 raw bytes／SHA-256，未另行審閱 `harness/sunf_verify.py` 原始碼。

## F-01／F-03／F-04／F-05 無回歸核對

| ID | 結果 | 最新核對摘要 |
|---|---|---|
| F-01 | **PASS** | `jit-state.json` 仍為 `status=COMPLETE`、`triggered=true`、`gap_rounds=1`、`gaps=[]`、`required_missing=[]`、`pending_gap_closure=false`、`next_actions=[]`。O4（attempts=2）、O1b、O3b、O6、O7、O8 均 `DONE`；events 保留 O4 gap → O1b／O3b → O4 recheck → O6 `triggered=true, DONE` → O7／O8 `DONE`。Verify 的 `jit_dynamic_dag_complete.detail` 亦為 `status=COMPLETE`、`triggered=true`、全 nodes `DONE`、`errors=[]`。 |
| F-03 | **PASS** | `QualificationReceipt` 仍 required `expected_cases_manifest_ref`（非空）、`exact_cases`（minItems=1、uniqueItems=true）、`skipped_cases`（maxItems=0）及有效期欄位；`validate_qualification` 仍檢查 manifest ref、exact cases 與 `required_cases` 排序集合相等且無重複、`skipped_cases==[]`、issuer 不得在 author／別名集合內、`expires_at` 可解析且未過期，並要求 verdict／digest／signature_ref 等欄位。manifest 內容解析仍由呼叫端提供可信 `required_cases`。 |
| F-04 | **PASS** | `ReleaseDecision.required_gates[].gate_id` 仍列舉六個 gate ID；`evaluate_release` 仍以 `RELEASE_GATE_IDS` 拒絕未知 gate（`unknown_gate:*`），並拒絕重複或缺必要六 gate。測試紀錄仍載 `test_release_unknown_gate_fails_closed ... ok`。 |
| F-05 | **PASS** | 藍圖第 22 行仍為「§0–§15 共十六章」；README 第 9 行仍為「16 章完整方案（§0–§15）」。 |

## 新 finding 與剩餘限制

- **新增 blocker／回歸**：無。
- 本輪僅快速核對指定檔案與片段，未廣讀完整 blueprint、schema、gate、verifier 原始碼、bundle、manifest、report-audit 或 lane 報告。
- 未執行 `test_sunf_gate.py` 或 `sunf_verify.py`；`evidence/unit-tests.txt` 的 `Ran 60 tests ... OK` 僅作為既有紀錄閱讀。
- 未驗證密碼學簽章、principal registry、主機真實性、JIT 事件不可否認 provenance、Owner ACK、正式 TQAEP、production Runtime、實機 effect/readback 或 production LKG。
- 結果僅限目前 `TEST_ENV_ONLY` 候選產物的結構／收據一致性，不得升格為正式 qualification 或 release。

## 最終 verdict

`ACCEPT_WITH_LIMITATIONS`