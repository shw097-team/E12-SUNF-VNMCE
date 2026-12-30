# 範圍對帳（開工凍結）

> `claim_ceiling=TEST_ENV_ONLY`｜Goal `G-E12-ROUND2-TICKET57-2026-12-29`｜Plan `P-E12-ROUND2-TICKET57-R1`

## A. Owner 指示 → 本票工作

| Owner 指示 | 本票工作 | 任務 | 鐵證 |
|---|---|---|---|
| 先讀真值層；衍生層待驗；開工原始對照＋九維簡表 | truth rehash、derived reconciliation、conflict register、nine-dim | T00 | `preflight/TRUTH-LAYER-BASELINE.json`、`definition/RAW-COMPARISON-AND-NINE-DIM.md` |
| G4 補錨只兩件；強錨判準凍結；逐主張五要件；三層＋第二席 | criteria freeze、external search、three-layer verification、typed trigger | T01–T04 | `g4/**` |
| 正式 166 逐件判定；12 HOLD；分母不縮；dry-run 分帳 | formal harness、166 receipts、hold triggers、RCA loop | T05–T07 | `acceptance/**` |
| 骨架多樣性新 additive 批次；mutation/shuffle；多樣性與五欄 | 24-item batch、gate、mutation、shuffle、diversity/capability/coverage | T08–T10 | `skeleton/**` |
| 卡18回寫包＋watcher 事件清單 | evidence-field shape、watcher deterministic trigger list | T11 | `card18/**` |
| 第二席＋封存＋共用帳＋HANDOFF/接受卡 | whole-delivery review、seal/readback/restore、shared append、docs | T12–T14 | `second-seat/**`、`seal/**`、`state/shared-receipt/**` |

## B. 明示不做

- 不重編雙 AMBP、不重產 v3 供件、不改結案封存 bytes、不重下語料、不重跑 shadow 充數、不重做 166 追溯表、不重開雙升格判定、不重跑卡17消費驗證、不混編基線進 KAF 本體。
- 不雙升格 runtime、不組裝 SUNF、不啟用 enforce、不開 ACC-2/Gen2、不作 S3/enforce/ACC-2 前提證據、不花真錢、未授權不對外發布、不上推、不代簽 owner_acceptance。
- 只寫 `E12-ROUND2-TICKET57-2026-12-29/**` 與 `SHARED-RECEIPT-ACCOUNT.jsonl` append；其他全部唯讀。

## C. 真門與升級規則

- 只在意圖矛盾、不可逆、真錢、對外發布、需 Owner 本人權限五類升級。
- 內部技術/證據/RCA/修補依政策包、證據、預設自動解決。
- 真門擋住就逐條 HOLD/typed trigger 照帳，不假關、不縮分母、不以 UNVERIFIED/HOLD 停工。
- 停點：三項出口全達＋第二席 blocking 0＋封存讀回完成，停等 Owner 接受一次。
