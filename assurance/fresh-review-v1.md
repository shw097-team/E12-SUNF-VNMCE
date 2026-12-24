# Fresh-context review v1

**Scope**：`AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_2026-12-24`  
**Review type**：bounded adversarial read-only review  
**Final verdict**：`REJECT`

## 方法（唯讀）

- 僅以讀檔／清單／唯讀雜湊檢視指定 8 個檔案；未執行測試、未執行或 import 來源程式、未連網、未讀憑證。
- 小檔全文閱讀；藍圖以標題與關鍵詞掃描全檔，重點閱讀 §0–§1.5、§4–§8、§12.1、§13.4、§14 與最終結論；schema、gate、JIT 全文閱讀。
- 唯一寫入為本檔 `assurance/fresh-review-v1.md`。
- 未重跑 harness；`evidence/unit-tests.txt` 僅作為既有紀錄閱讀。
- 為核對收據，唯讀重算藍圖 bytes、實體行數與 SHA-256：`83,562 bytes`、`836` 實體行（`639` 非空行）、SHA-256 `5fa6076e4a2aa5f2ea02bf17ef6a7f64891aabbd46888dab26a5c04a3b7ee9e9`。

## 已讀檔與 bytes

| 檔案 | Bytes | 閱讀範圍 |
|---|---:|---|
| `README.md` | 5,985 | 全文 |
| `deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` | 83,562 | 全檔掃描；重點章節閱讀（見方法） |
| `research/research-report.md` | 10,936 | 全文 |
| `deliverables/contracts/sunf-hmgf-contract-v1.schema.json` | 23,873 | 全文 |
| `harness/sunf_gate.py` | 19,684 | 全文 |
| `assurance/sunf-verify.json` | 3,948 | 全文 |
| `evidence/unit-tests.txt` | 5,412 | 全文 |
| `research/jit-state.json` | 18,821 | 全文 |

## Findings

### F-01 — BLOCKER — JIT／O6 完成狀態被文件誇稱

- **Section**：藍圖 §12.1（第 671 行）；`README.md`（第 32 行）；`research/research-report.md`（Evidence 第 30 行、Limitations 第 41 行）。
- **Observed**：藍圖稱本次 Run「O6 以紅隊與 fresh-context reviewer 真正 challenge，之後才 O7/O8」；README 稱「O6 triggered challenge」。
- **Contradicting state**：
  - `research/jit-state.json`: O6 `NOT_TRIGGERED`、`attempts: 0`（第 287–290 行）；頂層 `triggered: false`（第 353 行）；O7／O8 `PENDING`（第 301–317 行）；`required_missing: ["O7","O8"]`（第 587–590 行）。
  - `assurance/sunf-verify.json`: `jit_dynamic_dag_complete.ok=false`，錯誤含 `O6:NOT_TRIGGERED`、`O7:PENDING`、`O8:PENDING`、`status_not_complete`、`required_missing_nonempty`、`O6_not_triggered`（第 84–112 行）；頂層 `ok=false`。
- **已支持部分**：O4 gap → O1b/O3b → O4 recheck 確實見於 JIT 事件（第 530–559 行）與 nodes（第 249–260、320–350 行）。
- **Impact**：把未觸發的 O6、未完成的 O7/O8 寫成已執行，屬執行與 provenance 狀態的實質不實陳述；不可由本輪 fresh-context review 事後代為補造。
- **Fix**：先將藍圖、README、research report 改為如實記載「O4 gap→O1b/O3b→recheck 已記錄；O6 NOT_TRIGGERED；O7/O8 PENDING」；或改由真正的 CKRS 流程完成並持久化 O6 challenge／O7／O8，再更新 JIT 與 verify。不得手改 JIT 狀態冒充已觸發。

### F-02 — BLOCKER — verify 收據未綁定目前藍圖

- **Section**：`assurance/sunf-verify.json` 的 `blueprint_required_chapters`（第 151–158 行）。
- **Observed**：該檢查為 `ok:true`，記載 `bytes: 82897`、`sha256: 93c9512dd94483efc651011a91c64cd9ed0b44bbced98a90ff0bf3f41cde280a`。目前藍圖為 `83,562 bytes`、SHA-256 `5fa6076e4a2aa5f2ea02bf17ef6a7f64891aabbd46888dab26a5c04a3b7ee9e9`。行數同為 836，但 bytes 相差 665，SHA-256 不符。
- **Impact**：內層檢查宣稱目前藍圖章節已驗證且 `ok:true`，但收據實際綁定的是另一個版本；不可作為目前交付物的可重算證據。
- **Fix**：內容凍結後重跑 verifier，重新產生包含目前 bytes/SHA-256 的 `assurance/sunf-verify.json`；在更新前不得引用現收據作為目前藍圖已通過章節檢查的證據。

### F-03 — HIGH — TQAEP `QualificationReceipt` 的 exact-set／無 skipped 限制未與契約文字一致

- **Section**：藍圖 §7.2（第 390–396 行）；schema `QualificationReceipt`（第 540–621 行）；`harness/sunf_gate.py` `validate_qualification`（第 145–159 行）。
- **Observed**：
  - 藍圖要求 `GateReceipt` 與 `QualificationReceipt` 的 `exact_cases[]` 集合等於 frozen manifest，且 `skipped_cases` 必須空。
  - `QualificationReceipt` schema 未設 `exact_cases.minItems`、沒有 `skipped_cases` 欄位（且 `additionalProperties:false` 使該欄無法表達）。
  - gate 只要求 `exact_cases` 非空；未與 frozen expected set 比對，亦未檢查 skipped。
- **Impact**：`GateReceipt` 有 exact-set 檢查，但 `QualificationReceipt` 的對應限制明顯較弱；若稱 schema＋gate 已落實 TQAEP exact-set／無 skipped，屬不一致。
- **Fix**：為 qualification 定義 frozen expected-case manifest/ref，加入集合相等、重複禁止及 skipped（空集合）驗證；同步 schema、gate、examples 與負向測試，再重算收據。

### F-04 — MEDIUM — Release 未知 gate 的拒絕規則未落實

- **Section**：藍圖 §7.5（第 447 行）；schema `ReleaseDecision.required_gates[].gate_id`（第 657–681 行）；gate `evaluate_release`（第 166–177 行）。
- **Observed**：藍圖稱未知 gate／必要 gate 缺失皆 `FAIL_CLOSED`；schema 允許任意非空 `gate_id`；gate 只檢查必要六個 gate 是否存在與重複，未拒絕未知 gate id。
- **Impact**：必要 gate 仍被強制，故較難單獨造成放行，但明示拒絕規則與可執行契約不一致。
- **Fix**：以 schema enum／gate registry 定義合法 gate universe，gate 拒絕未知 id，補負向測試。

### F-05 — LOW — 章節數殘留不一致

- **Section**：藍圖 §0（第 22 行）稱「十四個……章節」；實際編號為 §1–§15，`README.md` 第 9 行稱 15 章。
- **Fix**：統一為目前章節數。

## Consistency matrix

| 檢查面向 | 結果 | 摘要 |
|---|---|---|
| 上位順位／權威矩陣 | PASS（本輪範圍） | 六核心來源及排序與 gate 的 `EXPECTED_AUTHORITY` 一致；責任邊界、AES 工程域與 SUNF Runtime 域分離，無第二 Runtime／Registry／IR／ECP／TQAEP 之主張。 |
| §4 責任邊界 | PASS（本輪範圍） | Owner 最終權、AES 控制面、CKRS 研究、KAF Registry、FDE Writer、SUNF Runtime／ONE ECP／TQAEP／LKG 定位一致。 |
| §5 Handoff | PASS | 必要欄位、`authority_granted=false`、`scope_digest`、mapped types／TTL 限制與 schema/gate 基本一致。 |
| §6 Effect／Readback／Reconcile | PASS（結構範圍） | `observed_outcome` 三態、APPLIED readback、UNKNOWN hold、NOT_APPLIED 一次重試與 schema/gate 對齊；未實機驗證。 |
| §7 ONE ECP／TQAEP／Release | PARTIAL | 七項 bool AND、GateReceipt、Release 六必要 gate＋Owner ACK 綁定一致；但有 F-03、F-04。 |
| §8 LKG | PASS（候選契約範圍） | manifest 欄位、`restore_tested`、readback／digest、effect ledger／history 保存與 gate 一致；文件明示無 production LKG／restore drill。 |
| JIT 狀態 | FAIL | O4 gap→O1b/O3b 有紀錄；但 O6 `NOT_TRIGGERED`、O7/O8 `PENDING`，與文件所稱 O6 已 challenge／O0–O8 完成不符。 |
| Schema／gate 對齊 | PARTIAL | 主要欄位、enum、64-hex、bool、readback 與 release AND 大致對齊；F-03、F-04 為可執行契約落差。 |
| Verify／test 收據 | FAIL | `unit-tests.txt` 記載 56 tests OK，但本輪未重跑；verify 頂層 `ok=false`，且藍圖 bytes/SHA 與目前檔案不符。 |
| 狀態用語／不可誇稱項目 | PASS（除 F-01） | 未見把 local tests／RECOMMENDED 誇稱為 Owner ACK、formal qualification、J5、production release、實機 effect 或 production LKG；但 JIT 執行狀態有 F-01 誇稱。 |

## Residual limitations

- 僅審查指定 8 檔；未讀取或重算 bundle、examples、report-audit、source/session manifests、各 lane、verify/gate 測試原始碼等相鄰證據。
- 未執行任何測試或 verifier；56 tests 的通過與 schema examples 的 9 個實例只以指定收據／文件敘述為限，不能由本輪獨立確認。
- 未驗證語義真值、實際簽章、主機真實性、Owner ACK、正式 TQAEP、production Runtime、實機 effect/readback 或 LKG restore；文件亦明確保持 `TEST_ENV_ONLY`／`HOLD`／`FAIL-CLOSED`。
- 本輪 fresh review 不觸發或寫入 JIT；O6／O7／O8 的正式狀態只能由 CKRS 真實執行與收據更新。

## 最終 verdict

`REJECT`
