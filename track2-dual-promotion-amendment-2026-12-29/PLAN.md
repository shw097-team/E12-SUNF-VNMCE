# PLAN — 雙升格修正接受＋常設規則（additive amendment）

**Goal**：`G-E12-TRACK2-HOUSE-DUAL-PROMOTION-AMENDMENT-20261229`｜**Plan**：`P-E12-TRACK2-HOUSE-DUAL-PROMOTION-AMENDMENT-R1`
**模式**：JIT × HARNESS × LOOP × 動態 DAG；無額度、無 LOOP 輪次上限；每未收斂輪自我 RCA 修機制續跑。

| 階段 | 任務 | 依賴 | 退出／證據 |
|---|---|---|---|
| P00 | 建 Goal/Plan/TASKS/TASK LIST；釘住前封存、request、v3、additive、G4、shared 前態；記 Owner directive | 無 | `GOAL.md`、`PLAN.md`、`TASKS.tsv`、`preflight/` |
| P01 | Scope lock：v3 115/effective_n 83、additive 12、逐件 sha/fingerprint；G4 2/4 分母；policy pack 與禁止清單 | P00 | `policy/`、`labels/SCOPE-LOCK.json` |
| P02 | 機器可驗標籤：127 件供件三件套；G4 兩件 reference-only 標、兩件 excluded DESIGN_ONLY；初始態 `DESIGN_ONLY_PENDING_GUARDRAIL_VERIFICATION` | P01 | `labels/SUPPLY-LABELS.jsonl`、`labels/G4-LABELS.json`、`labels/LABEL-STATE.json` |
| P03 | 166 dry-run watermark 衍生收據；殘餘全照帳；常設規則帳（第二筆帳） | P01 | `watermarks/`、`ledger/RESIDUAL-LEDGER.json`、`ledger/STANDING-AUTHORIZATION-ACCOUNT.*` |
| P04 | 護欄落地：指紋失效、無限定 claim 降回、disable/forbidden use、shadow 缺陷降回、恢復、到期/300件/166 formal重判、30天到期、runtime 跨家族硬門；正負向測試 | P02、P03 | `guardrails/controller.py`、`guardrails/test_guardrails.py`、`guardrails/VERIFICATION-RESULT.json` |
| P05 | 護欄驗證通過後才 apply promotion：修正接受入帳、127 標籤 active、G4 2/4、promotion account（第一筆帳）；未過即 HOLD | P04 | `acceptance/OWNER-ACCEPTANCE-AMENDMENT.json`、`labels/LABEL-STATE.json`、`ledger/PROMOTION-ACCOUNT.*` |
| P06 | 全量機器驗證＋多子代理獨立紅隊/第二席審查；blocking→RCA→修補→回歸至 0 | P05 | `review/`、`guardrails/VERIFICATION-RESULT-FINAL.json` |
| P07 | 封存/readback/restore、共用收據帳 append（兩筆帳事件）、EXIT/HANDOFF/CLOSEOUT、停點 | P06 | `seal/`、`ledger/SHARED-RECEIPT-ACCOUNT-APPEND.json`、`EXIT-GATE.*`、`HANDOFF.md` |

## 護欄先行原則

任何 promotion 狀態變更前，必須存在 `guardrails/VERIFICATION-RESULT.json` 且 `ok=true`、標籤三件套齊、scope fingerprints 全符、Owner 指示已入帳；否則 fail-closed 保持 `DESIGN_ONLY`。
