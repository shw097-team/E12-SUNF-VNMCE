# GOAL — GEN1-SWNF-GENIE-MAKER-2026-12-28

## 可執行目標

依 AES（installed `1.1.2 / r23-20261227`，釘版指紋全程凍結）與研究包 28/39/40 的 Gen0 接受面，在
`SWNF GENIE_Workspace\gen1` 與 `GENIE MAKER_Workspace\gen1` 完成 SWNF GENIE／GENIE MAKER Gen1
全範圍施工：

1. AMBP-1 正式化（C01–C16 全量、U-01/U-02 關閉、U-03–U-06 轉本票任務、分母凍結指紋）。
2. 宿主門 M22 三硬測（無人登入式無互動背景執行、全鏈零 UAC、Orca 關照跑）與可重播收據。
3. GENIE MAKER 薄四件（意圖面、准入來源、SBB 信封、A→B 交接＋COMPOSE）及 10 件 pilot。
4. 五件薄核：PAVE、IOEL、CAME、SPFR 四新建＋LAFE 第一席（G0-03 介面、按件預算、常駐 ≤4／一期規劃 3／自架服務 0）。
5. 4+1 GATE 真實驗：checker 名冊／隔離／校準、known-bad/holdout 版本化、G4 外部搜尋收據、成本漏斗、+1 A 實驗＋獨立驗收。
6. 軌二 E12 解碼供件（30%）：候選逐件走 4+1，ACC-0 只登記；ACC-1/ACC-2 不開。
7. 軌三提取基線（20%）：E0 7,190／L1 6,918 上建登記表 schema／處置分類／完整性門，凍結基線 v1 候選。
8. 真實工單生產線：意圖→組包→派工→施工→checker 四分法→四態入帳→記憶寫回→SPFR 呈現→Owner 接受/拒絕待簽；假完成注入 ≥10 攔截、漏 1 必硬停 RCA。
9. 出口對帳：55 列逐列判定、60 列缺口銷帳、五條件對帳、封存／本地推送／讀回／還原演練、P1 delta 重驗、殘餘帳與成本。

## 硬邊界

- 不改 `AES_Workspace` 任何檔案；不改 `資料庫`／`source` 原件；不改研究包 28/39/40 原件。
- 不改 P0、不重開 P0、不追雙 ACCEPT；P0 只唯讀核實其已封存收據。
- 不開 ACC-1/ACC-2；不建 OS 級 ARTIFICIAL runtime；不建第二常駐艦隊；不引入 OPA/Cedar/Hindsight/求解器。
- 不對外發布、不花費、不碰憑證內容；不代簽 Owner acceptance；technical pass 與 owner acceptance 分欄。
- 宣稱上限 `TEST_ENV_ONLY`；`host_authenticity_verified=false`；樣本不足記 `UNKNOWN`，不記 `PASS`。
- 零裁決；只在五類例外（意圖矛盾／不可逆／預算超限／對外發布花費／Owner-only 權限門）升級。

## 靜態完成判定

所有 TASKS.tsv 工作項達 `DONE`（或依法殘餘入帳）且 `verify_all.py` 全綠，且 55 列判定、60 列銷帳、
成本與殘餘帳、封存讀回、P1 delta 報表存在，即達本票停點；下一階段（ACC-1 shadow／Gen2）待 Owner 另行授權。
