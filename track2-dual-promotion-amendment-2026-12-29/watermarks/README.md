# 166 dry-run watermark 衍生檔（E12 Track2 雙升格修正 2026-12-29｜A03 watermark-lane）

- room：`track2-dual-promotion-amendment-2026-12-29`（additive amendment，不重開、不重做、不改封存 bytes）
- 宣稱上限：`TEST_ENV_ONLY`；declared claim ceiling：`DESIGN_ONLY`；reference-layer only、`non-runtime`
- 產生時間（pinned）：`2026-12-29T07:08:09Z`
- 本 lane 只寫 `watermarks/` 與 `ledger/RESIDUAL-LEDGER.json`；其餘全部唯讀（未連網、未升格、未發布、未 enforce／組裝／花錢／碰憑證）

## 1. 用途

把前封存 room `../track2-house-full-2026-12-29/acceptance/DRYRUN-PER-CASE.jsonl` 的原始 166 行（DESIGN_ONLY dry-run 逐件收據）
原樣包成 166 個帶 watermark 的 wrapper，輸出 `DRYRUN-166-WATERMARKED.jsonl`：**不新增、不漏件、不改序、不改原檔 bytes**。
原檔的 `clause_id`、`dryrun_decision`、`receipt_sha256` 等全部欄位原樣保留在 `watermarked_record` 內。

Watermark 字串：

```
DESIGN_ONLY_DRYRUN_ONLY_NOT_FORMAL_ACCEPTANCE_EVIDENCE_FORMAL_166_NOT_RUN
```

- `watermark_id`：`E12-T2A-DRYRUN-WM-20261229-V1`（version 1）
- `watermark_hash`：`a5de4c58ef097f90ab2125334733e7af7df81e87ffeb04651186782817d57af9`
  （= sha256(canonical_json(watermark_definition))，定義見 `DRYRUN-WATERMARK-POLICY.json` 的 `watermark_definition`）

## 2. 限制（正式跑完前不得引為驗收證據）

- `formal_execution_status = NOT_RUN`（166/166）；`formal_pass_claimed = false`；`usable_as_formal_acceptance_evidence = false`；`dryrun_only = true`。
- 166 正式 AMBP AC 仍全部 `NOT_RUN`，`actual_formal_runs = 0`；本檔 formal PASS 數為 0。
- `dryrun_decision` 分佈：`WOULD_RUN_ON_APPLICABLE_DENOMINATOR` 35、`SCOPE_EXCLUDED_PRESERVED` 131、`HOLD_BLOCKED_NO_FORMAL_RUN` 0（分母 35/131 不變）。
- 12 個 OPEN_HOLD（OH-01..OH-12）仍全開、closed=0。
- `watermarked_record` 內出現的 `PASS` 字串（例如前次 closure 的 `final_track2_result=PASS`／`T2-AC-0xx=PASS`）是**前次 Track2-scoped local 證據的歷史字串**，原樣保留，不是本 amendment 的正式 PASS，也不是 166 正式驗收。
- **禁止用途**：正式執行完成前，不得把本檔或其任何一行／subset／sha256 引用為正式驗收證據、formal PASS、qualification、release、runtime 消費資格、或 S3 組裝／SUNF／enforce／ACC-2／Gen2 前提；引用即違規。
- 不得移除或改寫 wrapper 的 watermark 與 formal 狀態欄位；不得剝離 watermark 單獨引用 `watermarked_record`。
- 不得改寫 `../track2-house-full-2026-12-29` 任何封存 bytes（含原 `DRYRUN-PER-CASE.jsonl`）。
- 本檔不代表任何殘餘已關；所有殘餘照帳不關，見 `../ledger/RESIDUAL-LEDGER.json`。

## 3. 檔案與 sha256

| 檔案 | bytes | sha256 |
|---|---:|---|
| `../track2-house-full-2026-12-29/acceptance/DRYRUN-PER-CASE.jsonl`（來源，唯讀未改） | 329245 | `1b04bb7623e055d3bc2d760cef8f58d53af5e59071b34b37ab3c7e46b1598ad6` |
| `watermarks/DRYRUN-166-WATERMARKED.jsonl`（衍生） | 507152 | `540fa9c738fefbab08e2ca4a5bd81a118c1b3e57f8b64ec35a0ef51c791af27a` |
| `watermarks/DRYRUN-WATERMARK-POLICY.json` | 11124 | `d0ee72e6277fc6f707c8cfe68c79f9ce704455650b5ca51aee63bdc4bbbb3beb` |
| `ledger/RESIDUAL-LEDGER.json` | 47586 | `6a547f8fb49efaf434db1979286ae570d3c2096e166fd47a2e2d513638f6046c` |
| `watermarks/WATERMARK-INDEX.json` | 見索引檔 | 見索引檔 `files` |

來源：166 行、LF、檔尾換行、329245 bytes。衍生：166 行、LF、檔尾換行、UTF-8。

## 4. Wrapper schema（每行一個 JSON 物件）

```json
{
  "schema": "E12-TRACK2-DRYRUN-WATERMARKED/1",
  "watermark": "DESIGN_ONLY_DRYRUN_ONLY_NOT_FORMAL_ACCEPTANCE_EVIDENCE_FORMAL_166_NOT_RUN",
  "watermark_id": "E12-T2A-DRYRUN-WM-20261229-V1",
  "watermark_version": 1,
  "source_ref": "../track2-house-full-2026-12-29/acceptance/DRYRUN-PER-CASE.jsonl",
  "source_ref_loop_root": "track2-house-full-2026-12-29/acceptance/DRYRUN-PER-CASE.jsonl",
  "source_file_sha256": "1b04bb7623e055d3bc2d760cef8f58d53af5e59071b34b37ab3c7e46b1598ad6",
  "source_line_no": 1,
  "source_line_sha256": "<sha256 of original line bytes INCLUDING trailing LF>",
  "source_line_sha256_basis": "<convention string>",
  "clause_id": "<mirror of watermarked_record.clause_id>",
  "receipt_id": "<mirror of watermarked_record.receipt_id>",
  "dryrun_decision": "<mirror of watermarked_record.dryrun_decision>",
  "receipt_sha256": "<mirror of watermarked_record.receipt_sha256>",
  "usable_as_formal_acceptance_evidence": false,
  "formal_execution_status": "NOT_RUN",
  "formal_pass_claimed": false,
  "dryrun_only": true,
  "watermarked_record": { "...original JSON object verbatim..." }
}
```

### Hash 慣例（固定並可重算）

- `source_line_sha256`：**原行 UTF-8 bytes 含行尾 LF `\n`** 的 sha256；與 `DRYRUN-RECEIPTS.json` 的 `hash_rule.line_sha256` 完全一致（166/166 對得上，見 `WATERMARK-INDEX.json` 的 `full_per_line`）。
- 衍生行 bytes：compact JSON（`ensure_ascii=False`、`separators=(',',':')`、固定鍵序）＋ LF，UTF-8；衍生行 sha256 同樣「含行尾 LF」。
- 檔案 sha256：整檔 raw bytes（不轉換換行）。
- `watermark_hash`：`sha256(canonical_json(watermark_definition))`，`canonical_json = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',',':')).encode('utf-8')`。

## 5. 重算方法（本機 python 實跑）

本機 python：`C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1221-1159-0_26.1221.1159.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe`

在 room 根目錄執行：

```powershell
$py='C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1221-1159-0_26.1221.1159.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe'
& $py -B watermarks/build_watermarks.py --verify
```

`--verify` 只讀不寫：重讀來源與衍生檔，重算全部 sha256、逐行比對 wrapper 欄位／原 JSON 深層相等／`source_line_sha256`、
核對前 `DRYRUN-RECEIPTS.json` 的 `line_sha256`、核對 policy 的 watermark hash、核對 ledger 的 18 筆／17 open／1 歷史 closed／0 本次關閉／blocking_for_exit=0，
全部通過才輸出 `ok: true`（exit 0），否則 exit 1。`python -B watermarks/build_watermarks.py` 會以 pinned 時間戳重建出 byte-identical 的衍生檔。

手動最小重算（不需要本腳本）：

```python
import hashlib, json
sha = lambda b: hashlib.sha256(b).hexdigest()
raw = open(r'..\track2-house-full-2026-12-29\acceptance\DRYRUN-PER-CASE.jsonl','rb').read()
assert sha(raw) == '1b04bb7623e055d3bc2d760cef8f58d53af5e59071b34b37ab3c7e46b1598ad6'
src = raw.split(b'\n')[:-1]; assert len(src) == 166
out = open('watermarks/DRYRUN-166-WATERMARKED.jsonl','rb').read()
assert sha(out) == '540fa9c738fefbab08e2ca4a5bd81a118c1b3e57f8b64ec35a0ef51c791af27a'
wlines = out.split(b'\n')[:-1]; assert len(wlines) == 166
for i,(s,wl) in enumerate(zip(src,wlines),1):
    w = json.loads(wl.decode('utf-8'))
    assert w['schema'] == 'E12-TRACK2-DRYRUN-WATERMARKED/1'
    assert w['watermark'] == 'DESIGN_ONLY_DRYRUN_ONLY_NOT_FORMAL_ACCEPTANCE_EVIDENCE_FORMAL_166_NOT_RUN'
    assert w['source_line_no'] == i
    assert w['source_line_sha256'] == sha(s + b'\n')
    assert w['usable_as_formal_acceptance_evidence'] is False
    assert w['formal_execution_status'] == 'NOT_RUN'
    assert w['formal_pass_claimed'] is False
    assert w['dryrun_only'] is True
    assert w['watermarked_record'] == json.loads(s.decode('utf-8'))
print('recompute ok: 166/166')
```

## 6. 殘餘 ledger 摘要

- `ledger/RESIDUAL-LEDGER.json`：total 18（前 room 14 筆承接＋本 amendment 新增 4 筆）、open 17、closed 1（僅 `R-T2V3-06` 前 room 歷史 closed 狀態照實保留）、`closed_by_this_amendment=0`、`blocking_for_exit_count=0`、`no_false_closure=true`。
- 明列保持 open：P-D10 皇極經世正文（R-T2V3-01 open 部分／R-T2H-01）、32 新詞（R-T2V3-03／R-T2H-02）、12 OPEN_HOLD（R-T2V3-04）、166 正式 NOT_RUN（R-T2V3-04）、同模型 bounded（R-T2V3-07）、v3 骨架 38/115（R-T2V3-08）。
- 本 amendment 新增 open typed：`R-T2A-01`（runtime 跨家族第二席硬門未滿足，runtime_consumption_allowed=false）、`R-T2A-02`（30 天到期／300 件／166 formal 重判 trigger 待觸發）、`R-T2A-03`（G4 2/4 僅 reference-only metadata-reviewed not implementation-proven）、`R-T2A-04`（禁止作 S3／SUNF／enforce／ACC-2／Gen2 前提證據）。
- 已知繼承註記：`O-LEDGER-01`（前封存 ledger 對 `R-T2V3-07` 一個 evidence_ref 的 path/sha 不一致，已照實標註，非 blocking，不改前帳）。

## 7. Owner 指示引用

- authority_ref：`OWNER_DIRECTIVE_2026-12-29_DUAL_PROMOTION_AMENDMENT_AND_STANDING_RULE`（Owner 2026-12-29，一次按壓、兩筆帳；agent 未代簽）
- 來源：`preflight/OWNER-DIRECTIVE-2026-12-29.json`（sha256 `dd874ba7b94e813edfb20205356e344df7df345043df3ae509ded37a184cac0c`）
- owner_quote_sha256：`0085d5c49c196f3fc88834cad4f10887e73a19e17791eff4a388b38615cbbafe`
- 逐字節錄：

> 166 dry-run 產物加 watermark，正式跑完前不得引為驗收證據；殘餘全照帳不關（皇極正文 P-D10、32 新詞、12 OPEN_HOLD、166 正式 NOT_RUN、同模型 bounded、v3 骨架 38/115）。

## 8. 檔案清單

- `watermarks/DRYRUN-166-WATERMARKED.jsonl`：166 行 wrapper（本 lane 主交付）
- `watermarks/DRYRUN-WATERMARK-POLICY.json`：watermark 政策、套用範圍、禁止用途、正式狀態、Owner 指示引用
- `watermarks/WATERMARK-INDEX.json`：來源／衍生 sha、bytes、lines、watermark 字串、逐行 source/derivative sha 全量、validation ok=true
- `watermarks/README.md`：本檔
- `watermarks/build_watermarks.py`：建置＋驗證腳本（只寫本 lane 允許路徑）
- `ledger/RESIDUAL-LEDGER.json`：殘餘照帳（全部不關）
