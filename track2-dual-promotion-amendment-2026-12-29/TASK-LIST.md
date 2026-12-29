# TASK LIST — 雙升格修正接受＋常設規則（additive amendment）

狀態：`ALL_TASKS_DONE`｜must-pass `18/18`｜second seat `ACCEPT`／blocking `0`｜claim_ceiling `TEST_ENV_ONLY`｜reference-layer only｜`non-runtime`

| ID | 任務 | lane | 狀態 |
|---|---|---|---|
| `A00` | Goal/Plan/TASKS/TASK LIST＋前封存 pin＋Owner directive | main | `DONE` |
| `A01` | Scope lock（v3 115/effective_n 83＋additive 12）與 G4 2/4、禁止清單 | main+policy-lane | `DONE` |
| `A02` | 127 件供件三件套標籤＋G4 2/4 標籤 | main | `DONE` |
| `A03` | 166 dry-run watermark＋殘餘全開＋常設政策包/第二筆帳 | watermark-lane;policy-lane | `DONE` |
| `A04` | 護欄 controller、default-deny claim gate、metamorphic/mutation 與回歸 | main+guardrail-lane | `DONE` |
| `A05` | 護欄驗證通過後始 apply promotion＋第一筆帳 | main | `DONE` |
| `A06` | 多子代理獨立審查＋RCA/修補/回歸至 blocking 0（ATTEMPT-11 ACCEPT） | second-seat-lane | `DONE` |
| `A07` | 封存/readback/restore、共用收據 append、EXIT/HANDOFF、停點 | main | `DONE` |

## 兩層量測
- policy 列舉層：88 probes / 0 misses。
- 開放語意層：unknown-purpose default-deny rate `1.0`；safe-claim false-block rate `0.0`（門檻 `0.0`）。
- escape promotion：regression 885/885；metamorphic 696/696；mutation 7/7 killed。
