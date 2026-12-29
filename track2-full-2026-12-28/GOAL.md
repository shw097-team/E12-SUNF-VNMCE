# GOAL — SWNF GENIE 軌二全量（v2 / 2026-12-28）

## 目標

在同一 SESSION 內，以 AES 控制面與動態 DAG／JIT／HARNESS／LOOP，完整完成
E12-CRE V2.0 × E12-KAF 軌二解碼：

1. 唯讀核實第一程封存條款庫、11+1 覆蓋表、HANDOFF 與 v1 供件的雜湊；
2. 先做反模板鑑別力負測，凍結語意 GATE 三判準；
3. 完成 AMBP 續編、11+1 覆蓋推進與四格 typed deferral 處置；
4. 施工可端到端實跑的解碼腳手架（profile／政策治理 kernel／fabric adapter／管線／語意 GATE／收據帳）；
5. 以施工管線生產真解碼供件 v2，supersede v1 而不改 v1；
6. 做確定性變異測試、洗牌測試、多樣性聚類與 effective n；
7. 補強 G4 四機制外部錨點或維持 DESIGN_ONLY；
8. E1 HOLON 真跑 12 組＋4 演練或照實 NOT_RUN；
9. 完成 166 AC 逐條盤點、適用分母凍結與追溯表；
10. 第二席抽查（模型硬門）、fresh-context 獨立審查、全量測試、封存還原重跑、共用收據帳軌二段、HANDOFF 與 closeout。

## 宣稱上限

- `claim_ceiling=TEST_ENV_ONLY`
- 供件補強外部錨點前 `promotion_claim_ceiling=DESIGN_ONLY`
- `owner_acceptance=PENDING_OWNER`，不得自批
- `host_authenticity_verified=false`、`formal_qualification=false`、`production_release=false`

## 硬邊界

- 第一程目錄唯讀；本程只寫 `track2-full-2026-12-28/`，共用收據帳只 append 軌二段。
- 不改 AES 本體、source 正本、軌一 GENIE/fabric 本體、登記表、基線。
- 不組裝 SUNF、不開 ACC-2/Gen2、不對外發布、不花費、不碰憑證。
- 不跑 shadow 量測判定；供件交軌一。
- 哲學宗教材料工程權重為 0；無錨點不得雙升格。
- 只有意圖矛盾、不可逆、真金錢支出、對外發布、需本人 UAC 五類升級。
- must-pass 未過只能降標交付；typed deferral 與五例外可停該項並入殘餘。

## 停點

must-pass 全過（或照實未完成項＋RCA 入殘餘）並完成封存讀回／HANDOFF 即停；
雙升格、ACC-2、Gen2、SUNF 組裝待 Owner 授權。

## Owner additive 範圍（2026-12-28，additive）

D0 語料知識庫→D1 統一語意字典→D2 作用域映射→雙 AMBP 續編→腳手架→逐件真解碼→4+1 疊合 GATE→G4/E1→飛輪接口。
七項補充：三重疊合軸與 +1 最終判定；德勢場原意保真/additive 條款；字典層與 V5.5 360 詞種子；覆蓋完整性與 D2 NO_MAPPING；consumer 部件/接口/版本釘版；飛輪回流接口；軌三接口。
