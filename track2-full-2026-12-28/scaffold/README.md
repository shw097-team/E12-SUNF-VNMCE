# E12 Track 2 Decode Scaffold (temporary, TEST_ENV_ONLY)

這是一個**暫時性任務驅動腳手架**，不是第二 Runtime、第二 Registry、第二 scheduler 或第二 authority。

## 單一入口

從任何 cwd 執行（以 `$py` 代表 Python 3.12）：

```powershell
$py -B scaffold\cli.py version
$py -B scaffold\cli.py decode-span --profile P-B01 --mechanism NON_EQUIVALENCE_GUARD `
  --source-file "source/12-EDD_12經統一工程解碼字典_藍圖.md" --line 2945 `
  --out-dir <temp-dir> --ledger <temp-dir>\receipts.jsonl
$py -B scaffold\cli.py verify-supply --manifest supply-v2\SUPPLY-MANIFEST.json
$py -B scaffold\cli.py verify-ledger
$py -B scaffold\cli.py verify-value-field
```

`decode-span` 是完整端到端鏈：pinned source span → profile/mechanism decode → semantic GATE（三判準＋三重疊合軸＋+1 實驗/獨立規則接受） → append-only hash-chain receipt → JSON 輸出。

## 元件

- `profile_policy_kernel.py`：8 個 verified route cells、4 個 typed deferrals、policy ceilings、authority/promotion/rights/value-field guards。
- `semantic_decoder.py`：逐字引文片段、機制模型、消費者、失效模式、可證偽條件、科學/工程邊界；不作宗教權威。
- `span_semantics.py`：精確 span/digest、typed contract、consumer binding、handoff boundary、reverse trace、evidence quorum。
- `governance_kernels.py`：append-only lineage、stale closure、effect reconciliation、slot/lease、JIT priority、Holon federation、FSM、math domain、falsifiable oracle。
- `overlap_axes.py`：三軸（各冊自洽／E-12 跨冊／SUNF-HMGF 疊合）與 +1 實驗/接受。
- `semantic_gate.py`：fail-closed semantic GATE v2。
- `fabric_adapter.py`：只輸出本地 typed handoff envelope，不寫軌一 GENIE/fabric。
- `receipt_ledger.py`：append-only JSONL hash chain。
- `CONSUMER-REGISTRY.json`：27 個宣告之真實 callable 元件（19 個由供件使用）、版本與檔案 pin。
- `REMOVAL-CONDITIONS.json`：拆除條件寫死；未達前不得拆，拆除不得刪證據。

## 邊界

- 所有 receipt `claim_ceiling=TEST_ENV_ONLY`；供件 `declared_claim_ceiling=DESIGN_ONLY`；`owner_acceptance=PENDING_OWNER`。
- 只讀 source 正本與第一程封存目錄。
- 不跑 shadow 量測、不開 ACC-2/Gen2、不組裝 SUNF、不發布、不花費、不碰憑證。
