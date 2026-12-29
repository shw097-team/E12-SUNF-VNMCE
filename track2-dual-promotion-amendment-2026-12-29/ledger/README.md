# ledger/ — 兩筆帳

1. `PROMOTION-ACCOUNT.jsonl` + `PROMOTION-ACCOUNT-RECEIPT.json`：本次修正接受、護欄驗證後之 reference 層升格、標籤 active、G4 2/4、事件鏈。
2. `STANDING-AUTHORIZATION-ACCOUNT.jsonl` + `STANDING-AUTHORIZATION-ACCOUNT-RECEIPT.json`：常設規則與 Owner 授權引用。

- `RESIDUAL-LEDGER.json`：全照帳不關；前 14 筆承接、本 amendment 新增 4 筆 open；`closed_by_this_amendment=0`、`blocking_for_exit_count=0`。
- `SHARED-RECEIPT-ACCOUNT-APPEND.json` 由 main 最後 append；共用收據帳 prefix 必須不變。
