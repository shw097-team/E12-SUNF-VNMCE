# GOAL — E12 軌二 closure / shadow 交付 / S3 準備包

## 任務

以 AES 控制面、JIT、HARNESS、LOOP 與動態 DAG，完成 `track2-full-2026-12-28` 的下一段全量閉合。第一程封存目錄只讀；本次所有產出寫入同層 `track2-closure-2026-12-29/`，不回寫第一程、封存證據、軌一/軌三本體或 `source/` 正本。

## 十項工作與出口

1. 供件補足：修復/重產原 27 件 audit-FLAG 或新產真件，`effective_n >= 74`，覆蓋空格 0，句式外殼殘餘消除，mutation kill 與洗牌鑑別力維持，逐件三重疊合證據。
2. 第二席分層盲抽 clean pass：`deepseek-v4.1-flash` 模型硬門；n>=20 真件 + known-bad 對照；未達則 RCA 修 GATE/供件後重抽新樣本，保留舊結果。
3. Hidden set：schema 對齊後封存、直跑、揭曉計分，不把舊 schema 或答案洩漏給 GATE。
4. G4：四機制逐項第二席核定；補不到強錨點則維持 `DESIGN_ONLY`，並明文排除雙升格範圍，不降標準。
5. E1 HOLON：真跑 12 組 + 4 演練；共用資源依優先序排程，排不到時並行其他項並持續重查；不得以本地模擬冒充真跑。
6. Value-field 供件補齊；術語待審 39 清零或逐項裁定；V5.5 356/360 對帳。
7. 4 個 typed deferral：能綁 edition/rights/span 則綁；綁不到維持 typed deferral 並更新 trigger。
8. Shadow 供件交付：更新 envelope 給軌一；建立實驗回流接收；RCA 修補轉譯（上限 3 輪）；誤擋由軌一/獨立方判定，軌二不自跑自判。
9. S3 組裝準備包：組裝 manifest、接口清單、衝突/缺口清單、組裝驗收條款草案、dry-run 對帳（`DESIGN_ONLY`），不產合併正本。
10. 外部獨立審查（異 session/第二席）blocking 清零；封存還原重跑；共用收據帳只 append 本段；更新 HANDOFF 給軌一與 S3。

## Owner additive（2026-12-29 核准，additive 併入，不重凍結）

11. KAF 外部參照層釘版登記：Track3 baseline-v1.1（306 收養、21 衝突、pack `sha256:80472a081d961ea1f811ca2cc6c3e2aa1e59f8737e355a82b20b812dbc343a89`、`interfaces/TRACK2.md`）登記為 E12-KAF 外部參照層，只引用不混編進 KAF 本體詞條，含版本/路徑/digest/接受收據。
12. TRACK3-INTERFACE v1→v1.1：16 裁決→21 衝突；pack/manifest/handoff digest 全換；adoption_rule 改為 v1.1 收養概念可作參照規格，provenance-only 172,411 條明文禁用為規格；提供前後對照。
13. 敗者詞彙負測 oracle：21 衝突敗者詞清單＋24 SUPERSEDED_BY 接入負測；敗者詞注入供件/GATE 必攔，勝者詞對照必過，結果入變異/負測報告。
14. 供件逐件帶 `concept_id` 清單＋`subject_digest`（對 v1.1 306 收養對位；無對位明標 `NO_CONCEPT_MATCH` 不硬湊）；三重疊合 GATE 第三環（SUNF-HMGF 疊合）證據改引 v1.1 基線。
15. 基線改版 delta 重驗觸發入 HANDOFF：v1.1 後續版 digest 變動→受影響供件/GATE/接口 delta 重驗流程與觸發條件明文。

上述五項全部列入 blocking must-pass；邊界不變：不改軌三基線本體、不混編 KAF、不組裝 AMBP/SUNF、不雙升格，宣稱上限維持 `TEST_ENV_ONLY`／`DESIGN_ONLY`。

## 宣稱上限與邊界

- `claim_ceiling=TEST_ENV_ONLY`
- 供件 `declared_claim_ceiling=DESIGN_ONLY`
- `owner_acceptance=PENDING_OWNER`，不得自批
- `host_authenticity_verified=false`、`formal_qualification=false`、`production_release=false`
- 不組裝完整 AMBP、不做 SUNF 初步實作、不開 ACC-2/Gen2、不雙升格。
- 不碰軌一/軌三本體、source 正本、封存證據；不發布、不購買、不碰憑證。

## 停點

出口門全過（effective_n>=74、第二席 clean、hidden 直跑、G4 逐機制核定且雙升格排除、E1 真跑、value-field/術語/V5.5 對帳、shadow 交付、S3 準備包、外部審查 blocking 0、封存還原、HANDOFF）即停；組裝、升格、初步實作待 Owner 授權。
