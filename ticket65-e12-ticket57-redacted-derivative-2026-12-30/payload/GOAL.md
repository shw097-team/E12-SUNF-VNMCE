# GOAL — 【票57】E12 第二輪定向票全量

- **Goal ID**：`G-E12-ROUND2-TICKET57-2026-12-29`
- **Plan ID**：`P-E12-ROUND2-TICKET57-R1`
- **Mission**：`e12-round2-ticket57-full`
- **Owner authority**：本次使用者直接指示；同一票內部階段，非逐段停點。
- **根路徑**：`C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\SWNF_Workspace`（SWNF 根）。
- **寫入邊界**：只寫 `E12-ROUND2-TICKET57-2026-12-29\**` 與 `SHARED-RECEIPT-ACCOUNT.jsonl` 的原子 append；其他全部唯讀。
- **宣稱上限**：`TEST_ENV_ONLY`；`declared_claim_ceiling=DESIGN_ONLY`；`host_authenticity_verified=false`；`formal_qualification=false`；`production_release=false`；`public_release=false`；`owner_acceptance=PENDING_OWNER`。
- **不可剝離三件套**：`qualified-reference`＋`TEST_ENV_ONLY`＋`non-runtime`；僅 reference layer，不得作 S3/SUNF/enforce/ACC-2/Gen2 前提證據；引用即違規。
- **模式**：JIT 編排 × HARNESS × LOOP × 動態 DAG；原生多子代理並行；無 token budget、無 LOOP 輪次上限、無時間/工作單位配額；成本只記錄。
- **決策規則**：內部技術/證據/RCA/修補由政策包、證據與預設自動解決；只在意圖矛盾、不可逆、真錢、對外發布、Owner 權限門五類升級。
- **不做**：不雙升格 runtime、不組裝 SUNF、不啟用 enforce、不開 ACC-2/Gen2、不作 S3/enforce/ACC-2 前提證據、不重編雙 AMBP、不重產 v3、不改封存 bytes、不重下語料、不重跑 shadow 充數、不重做 166 追溯表、不重開雙升格判定、不重跑卡17、不混編 baseline-v1.1 進 KAF 本體、不花真錢、未授權不對外發布、不上推。

## 三項正式出口

1. **G4 補錨**：只重評 `permit_interception` 與 `effect_reconciliation`；另兩件 reference-only 不重判、不轉引為 implementation-proven。強錨判準凍結並先落盤；逐主張附原件定位/逐字引文/版本雜湊/推導活動/責任者；過 structural/resolvability/semantic 三層與第二席。補不到維持 `DESIGN_ONLY` 明文排除＋更新 typed trigger。G4 以 2/4 起記帳，分母 4 不縮，禁止排除式全 MET。
2. **正式 166 逐件判定**：真跑與逐件收據；166 列追溯表（AC_ID/原文錨點/執行方法/證據路徑/結果/HOLD原因/重跑結果）；`PASS+FAIL+HOLD+NOT_RUN=166`；12 OPEN_HOLD 逐條證據或 typed trigger（owner/解除條件/重跑證據）；未解除不計 PASS、不移出分母；適用分母不縮小；dry-run watermark 不摘、不引為驗收；正式產物分帳；不組裝 SUNF、不宣稱 SUNF 成立。
3. **骨架多樣性**：新供件批次 additive 入帳、不回寫 v3；新批次最常見骨架佔比低於 38/115；mutation 全殺、洗牌全拒；effective_n 與覆蓋空格沿用結案口徑；分開報新批次/累計、骨架分布、Shannon 多樣性、能力問題通過率；零覆蓋格逐格標 `NO_SUPPLY/NO_ANCHOR/OUT_OF_SCOPE/UNVERIFIED`；五欄語意對位不成立者不計有效件，NO_MAPPING 照實；骨架下降不宣稱語意品質成立。

## 必要交付

- 開工原始對照＋九維簡表（第一段產物）、衝突/supersede 登記。
- 卡18回寫包：九門證據欄更新形狀＋watcher 觸發事件清單（確定性查核）；明標「格證據更新≠九門齊備≠組裝授權」；不自定門定義。
- 第二席 fresh-context 複核 blocking 修到 0，含假綠/宣稱超標專項掃描（標籤三件套、百分比誤導、dry-run 冒充、排除式全綠）。
- 封存讀回＋還原、共用收據帳原子 append 核銷、HANDOFF＋接受卡、殘餘逐筆四欄位（皇極正文、未補錨機制、未關 HOLD、骨架殘餘、同模型 bounded）。

## 停點

三項出口全達＋第二席過門＋封存讀回完成，停等 Owner 接受一次；完成後即停，下一階段待 Owner 授權。
