# PLAN — 軌二 closure / shadow / S3（2026-12-29）

## P0 前置與範圍對帳
- T00：建 Goal、Plan、TASKS、TASK LIST、must-pass、DAG、成本帳；唯讀重算第一程封存 manifest/tree；確認不回寫。
- T01：釘版 source/AES/工具鏈；範圍對帳（總規劃、藍圖、條款庫、HANDOFF 逐項核漏，漏項補 must-pass）。

## P1 GATE/解碼與供件
- T02：GATE v3（三重疊合＋+1＋非模板檢查；local rule acceptor 標籤修正），全量 known-bad/mutation/shuffle 回歸。
- T03：解碼器 v3＋候選擴大抽取；消除統一外殼；修復/重產 27 FLAG 或新產真件。
- T04：產出 v3 供件，逐件真 span/locator/digest/機制/consumer/失效/可證偽/三軸/+1；mutation kill、shuffle、diversity/effective_n>=74。
- T05：value-field 供件補齊；術語逐項裁定；V5.5 356/360 對帳；4 deferral 綁定或 typed trigger 更新。

## P2 第二席、hidden、G4
- T06：第二席分層盲抽 n>=20 real + known-bad（決策硬門模型 deepseek-v4.1-flash），clean pass；失敗保留舊樣本並 RCA 後重抽。
- T07：hidden set schema 對齊、封存、直跑、揭曉計分（30/30）。
- T08：G4 四機制第二席逐項核定；不足維持 DESIGN_ONLY 並明確排除雙升格。

## P3 E1 HOLON
- T09：建立真 workorder/共用資源排程；真跑 12 組＋4 演練，失敗/資源未得如實記錄，不以模擬冒充。

## P4 Shadow 與 S3
- T10：shadow envelope 更新交付軌一、回流接收器、RCA 修補翻譯 SOP（上限 3 輪）、誤擋不自判邊界。
- T11：S3 組裝準備包（manifest、接口、衝突/缺口、驗收條款草案、dry-run DESIGN_ONLY；不產正本）。

## P5 驗收、審查、封存
- T12：166 AC 適用分母/追溯更新；12 OPEN_HOLD 保留；0 假關閉。
- T13：外部獨立審查（異 session/第二席），blocking RSA/修補/回歸至 0。
- T14：全量測試、manifest 封存、暫存還原重跑、共用收據帳 append 本段。
- T15：殘餘、成本、EXIT-GATE、CLOSEOUT、HANDOFF 給軌一與 S3，停點。

## P6 Owner additive（2026-12-29，不重凍結既有判準）
- T16：KAF 外部參照層 v1.1 釘版登記（306 收養、21 衝突、pack/interface/receipt）。
- T17：TRACK3-INTERFACE v1→v1.1 更新、前後對照、adoption_rule、provenance-only 禁用規格。
- T18：敗者詞負測 oracle＋勝者詞對照，結果入 mutation/negative report。
- T19：供件 concept_id 清單＋subject_digest 對位 v1.1 306 收養；第三疊合軸證據改引 v1.1。
- T20：基線改版 delta 重驗觸發寫入 HANDOFF 與 fabric trigger。

## 迴圈規則

每個 failed/unverified 項進 LOOP：RCA → 修補 → 回歸 → 重驗；無輪次上限、不設 token/時間/成本上限（成本只記帳）。僅五類升級（意圖矛盾、不可逆、真金錢支出、對外發布、UAC）；其餘自主處理。
