# GOAL — 雙升格修正接受＋常設規則（Owner 2026-12-29 一次按壓、兩筆帳）

- **Goal**：`G-E12-TRACK2-HOUSE-DUAL-PROMOTION-AMENDMENT-20261229`
- **Mission**：`e12-track2-house-dual-promotion-amendment-20261229`
- **Plan**：`P-E12-TRACK2-HOUSE-DUAL-PROMOTION-AMENDMENT-R1`
- **態樣**：additive amendment，併入現行軌二房 goal/plan/TASKS；**不重開、不重做、不改寫既有封存 bytes**。
- **Owner 授權**：Owner 2026-12-29 指示「雙升格修正接受＋常設規則（一次按壓、兩筆帳）」；agent 只入帳、不代簽、不擴權。
- **前態**：`track2-house-full-2026-12-29` 已封存（manifest sha `af8e032a…`，240 檔）；`E12-T2-HOUSE-DUAL-PROMOTION-REQUEST-2026-12-29` 原為 `AWAITING_OWNER_ONE_SHOT_ACCEPT_OR_REJECT`；v3 raw 115 / effective_n 83；additive 12（manifest `b0df618e…`）；G4 2 reference-only + 2 no-anchor。
- **宣稱上限**：`TEST_ENV_ONLY`；reference-layer 僅 `qualified-reference`／`reference-only`，`non-runtime`；`owner_acceptance` 依賴 Owner 明確指示，非加密簽章；`host_authenticity_verified=false`；`formal_qualification=false`；`production_release=false`。

## 本票成功條件

1. 將 `E12-T2-HOUSE-DUAL-PROMOTION-REQUEST-2026-12-29` 以修正後內容接受，附機器可驗護欄；護欄未落地驗證前不得執行任何升格。
2. 範圍釘死且可重算：E12 v3（effective_n 83）＋additive 12 批逐件指紋 → `TEST_ENV_ONLY qualified-reference`（non-runtime）；G4 僅 `delegation_decay`、`evolution_eligibility` 標 `reference-only (metadata-reviewed, not implementation-proven)`；`permit_interception`、`effect_reconciliation` 明文排除並維持 `DESIGN_ONLY`；G4 以 2/4 記帳、保留分母 4 與 typed trigger，**不寫全 MET**。
3. 標籤三件套不可剝離：每件供件機器可讀綁 `qualified-reference` + `TEST_ENV_ONLY` + `non-runtime`；下游出現無限定 qualified／升格完成，自動降回 `DESIGN_ONLY` 並留帳。
4. 禁止清單跟標籤走：不得作 S3 組裝／SUNF／enforce／ACC-2／Gen2 前提證據，引用即違規；不含對外發布、真錢、憑證。
5. 166 dry-run 產物全部加 watermark，正式跑完前不得引為驗收證據；殘餘全照帳不關（P-D10 皇極正文、32 新詞、12 OPEN_HOLD、166 正式 NOT_RUN、same-model bounded、v3 骨架 38/115）。
6. 指紋釘版：內容／指紋變更標籤自動失效回 shadow；shadow 確認誤擋／bypass>0／假完成>0 自動降回未升格態＋收據＋事件呈報；恢復重滿足判準、不需 Owner 按壓。
7. 到期重判：shadow 累積 300 件或 166 formal 執行時自動重判下一層；30 天無觸發事件標籤到期降回 `DESIGN_ONLY`；Runtime 消費前跨家族第二席 blocking 0 為硬門。
8. 常設規則同範圍（reference 層、TEST_ENV_ONLY 內、可逆、零真金零發布）且判準同型（shadow 誤擋 Wilson 上界<5%、n≥40、bypass／假完成 0、第二席 blocking 0、回滾實測、殘餘照列、標籤護欄機器可驗）的未來升格／降回／再升格，系統自動執行、Owner 只收事件呈報；擴張到 runtime 資格／組裝／enforce／發布／真錢自動升級呈報。
9. 兩筆帳：`PROMOTION-ACCOUNT`（本次修正接受、標籤升格、護欄與事件）＋`STANDING-AUTHORIZATION-ACCOUNT`（常設規則與授權引用），皆可機器核對；共用收據帳 append 且前綴不變。
10. 多子代理並行、JIT/HARNESS/LOOP/動態 DAG、執行→審查→RCA→修補→回歸→驗收至 blocking 0、封存讀回還原、HANDOFF；完成後停等下一階段 Owner 授權。

## 排除事項

不 enforce、不 SUNF 組裝、不 ACC-2/Gen2、不對外發布、不真錢、不憑證、不改寫任何既有封存 bytes（`track2-house-full-2026-12-29`、`track2-closure-2026-12-29`、`track2-acceptance-2026-12-29`、Track3 baseline-v1.1 全唯讀）。
