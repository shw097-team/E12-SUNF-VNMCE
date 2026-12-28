# G0-C 單一法位／狀態表（AUTHORITY-STATUS）

> 產物：`PROPOSED_GEN0_PAPER`｜`PAPER_ONLY`｜`TEST_ENV_ONLY`  
> 範圍：研究紙面／唯讀；不施工五件、不接線、不裝引擎、不跑真實派工、不產生正式帳本效果。  
> 生成時間：2026-12-28 17:16 +08（Asia/Taipei）  
> 唯一可寫：`Gen0/lanes/G0-C/`；未改任何原件或憑證。  
> 機器可讀版：`AUTHORITY-STATUS.json`；檢查收據：`AUTHORITY-CHECK.json`；未解項：`GAPS.md`

## 0. 白話結論

1. **唯一現行根是 40 最終版 57,812B**：`sha256 = 0766d4d6790fa5e42639879f1e2a833cd3c7c99d92406ea7133e65e5c1ac7487`，mtime `2026-12-28T15:00:26.726169+08:00`，共 318 行。40 的 14:13 接受紀錄在 L318；15:00 的 4+1 GATE 入冊由 Owner 最終補充定案。**接受不等於施工授權。**
2. **39 是已接受的下位收斂層**：Owner 於 12:45 接受為 LAFE 收斂與按件預算口徑；39 內文 L6／L111 的「待 Owner」只是未同步舊句，已被 12:45 紀錄取代。39 與 40 衝突時以 40 為準；39 未被 40 覆寫的內容仍有效。
3. **00 索引只是二級索引，不是法位最高源**：00 後段現行條目與 40/39 一致；但 00 的泛稱「待接受」、舊「01 最高」與「飛輪上限 3 輪」是未清舊摘要，不具現行裁決力。
4. **28 是研究輸入，不是施工准證**：A＝`CONDITIONAL_ACCEPT`、B＝`NO_GO_NOW` 必須一起讀。Owner 啟動 Gen0，只授權紙面＋唯讀 E0，沒有把 B 改成 GO。
5. **Owner 即時更正已鎖定**：資料庫現測 **7,190 項＝6,227 檔＋963 目錄**（9,621 僅歷史）；source **66 檔**；4+1 GATE 時序 **14:52 三重→14:55 四重→14:59 定名→15:00 最終入冊**；GENIE MAKER 新路徑為 `C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\SWNF_Workspace\GENIE MAKER_Workspace`（28 檔）。這些已定案，不重問、不列缺口／瑕疵。
6. **衝突總數 11 組（另 C-03 內含 7 個子衝突）**：11/11 都有唯一 disposition；**無唯一處置＝0**。狀態分布：`OWNER_FIXED` 1（C-01）、`SUPERSEDED` 1（C-02）、`PROPOSED_GEN0_PAPER` 7（C-03/04/05/06/07/08/09）、`OUT_OF_SCOPE` 1（C-10）、`EXTERNAL_BLOCKED` 1（C-11）。  
   **尚待 Owner 一次接受或外部 P0 的開放列＝8**（7 個 proposed＋1 個 external-blocked）；C-10 是刻意越界，C-01/C-02 已由所有者紀錄／後文鎖定。
7. **P0 仍未結案**：截至 2026-12-28 17:44 +08 最新唯讀重讀（17:09–17:11 初讀、17:44 更新），`AES-P0-RCA-2026-12-27-01` 仍 `ACTIVE_NOT_CLOSED`。Round 7 fresh pre-review 抓到 **5 個 blockers（F1–F5）**；修正已入源碼，**UAC exception 已於 17:14 由 Owner 同意並解除**（`RESOLVED_OWNER_UAC_APPLIED`；admin exit 0、protected components 同步、ledger 4 筆 legacy REJECT 已遷移）；Round7B L0/L1 已完成（839 passed/5 skipped ×2、targeted 51 passed、red→green mutants 10/10），**L2 fresh-context 對抗預審與預審結論尚未補**；無 dual signed ACCEPT、無 validate 全綠、無封存／推送／readback、無 CLOSEOUT。**完整 Gen0 exit ＝ `CONDITIONAL_HOLD_ON_P0`；Gen1 ＝ `NO_GO_NOW`。**
8. **無雙 AUTHORITATIVE**：來源登記中只有 `SRC-05`（40 最終版）為 `AUTHORITATIVE_CURRENT`；衝突表本身 0 個 `AUTHORITATIVE_CURRENT`（皆為已鎖定、被取代、紙面擬議、越界或外部阻斷）。

---

## 1. 關鍵事實底座（Owner-fixed）

| 項目 | 唯一現行值 | 來源定位 | 法位狀態 |
|---|---|---|---|
| 現行總規劃根 | 40 最終版；57,812B；SHA-256 `0766d4d6790fa5e42639879f1e2a833cd3c7c99d92406ea7133e65e5c1ac7487`；mtime `2026-12-28T15:00:26.726169+08:00`；318 行 | `40`；28/evidence/OWNER-SUPPLEMENT-4PLUS1-FINAL.json；00:L326 | `AUTHORITATIVE_CURRENT`（僅此一根） |
| 40 接受紀錄 | 2026-12-28 **14:13** Owner 接受為現行口徑；不授權施工 | 40:L318；00:L11、L326 | `OWNER_FIXED`（文件內紀錄；未見另份 signed receipt） |
| 39 接受紀錄 | 2026-12-28 **12:45** Owner 接受為收斂修訂／按件預算口徑；37 降歷史 | 40:L6、L261；00:L319；39:L6、L111（舊待接受句） | `OWNER_FIXED`（下位收斂層） |
| 資料庫分母 | **7,190 項＝6,227 檔＋963 目錄**；9,621 僅歷史，不列阻斷／缺口／瑕疵 | Owner supplement DB；40:L64；28/03:L14-L21 | `OWNER_FIXED` |
| source 檔數 | **66 檔** | Owner supplement 4+1 final；40:L64；00:L326 | `OWNER_FIXED` |
| 4+1 GATE 定案時序 | **14:52 三重 → 14:55 四重 → 14:59 定名「全自動化 4+1 疊合 GATE」→ 15:00 最終 40 入冊** | 40:L68、L89、L91、L99；Owner supplements；SOURCE-UPDATE-40-4PLUS1.json | `OWNER_FIXED`（方向）／營運 schema 仍 `PROPOSED_GEN0_PAPER` |
| GENIE MAKER 新路徑 | `C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\SWNF_Workspace\GENIE MAKER_Workspace`；28 檔；重定位前後 hash 一致 | Owner supplement PATH；28/03:L20-L21 | `OWNER_FIXED` |
| P0 現況 | `ACTIVE_NOT_CLOSED`；17:44 最新唯讀快照；R7 5 blockers 修復入源碼；UAC 已 17:14 解除（RESOLVED_OWNER_UAC_APPLIED）；Round7B L2 尚未補；無 closeout／雙 ACCEPT | `G0/P0-STATUS-READONLY.json`、`.md`；最新捕捉 17:44:49+08 | `EXTERNAL_BLOCKED` |

---

## 2. 來源檔／決策法位表

| source_id | 來源檔／決策 | locator／digest | 法位作用 | status | 備註 |
|---|---|---|---|---|---|
| SRC-01 | Owner 即時補充：DB 7,190（6,227 檔＋963 目錄）；9,621 歷史 | `28/evidence/OWNER-SUPPLEMENT-DB-DENOMINATOR.json`；sha256 `9b0818a0…`；40:L64；28/03:L14-L21 | 現行分母；不得列缺陷 | `OWNER_FIXED` | E0 仍分 L0/L1/L2/L3，不用總數冒充語料量 |
| SRC-02 | Owner 即時補充：source 66 檔 | `28/evidence/OWNER-SUPPLEMENT-4PLUS1-FINAL.json`；sha256 `8252040b…`；40:L64 | 現行 source 分母 | `OWNER_FIXED` | 不以舊 65 檔充現況 |
| SRC-03 | Owner 4+1 時序：14:52／14:55／14:59／15:00 | 40:L68、L89、L91；TRIPLE-OVERLAY、4PLUS1-FINAL、SOURCE-UPDATE-40-4PLUS1 | 4+1 為現行解碼方向 | `OWNER_FIXED` | 方向已定；schema 完整度另見 C-09 |
| SRC-04 | Owner GENIE MAKER 新路徑 | `28/evidence/OWNER-SUPPLEMENT-GENIE-MAKER-PATH.json`；sha256 `a97cd9db…`；28/03:L20-L21 | 唯讀原件新位置；28 檔 | `OWNER_FIXED` | 舊路徑保留 provenance |
| SRC-05 | **40 最終版 57,812B** | `40`；sha256 `0766d4d6790fa5e42639879f1e2a833cd3c7c99d92406ea7133e65e5c1ac7487`；57,812B；mtime 15:00:26；L318 | **唯一現行根** | **`AUTHORITATIVE_CURRENT`** | §九 supersede＋§十四 Owner 更正均在內 |
| SRC-06 | 40 prior acceptance 14:13 | 40:L318；00:L11、L326 | 40 為現行口徑；不授權施工 | `OWNER_FIXED` | 未見獨立 signed receipt（GAPS O-05） |
| SRC-07 | 39 prior acceptance 12:45 | 40:L6、L261；00:L319；39 全文 sha256 `2ddc5eae…`；16,960B；111 行 | 已接受之下位收斂層 | `OWNER_FIXED` | 與 40 衝突處由 40 取代 |
| SRC-08 | 39 內文「待 Owner 整表接受／拒絕」 | 39:L6、L111 | 舊自我狀態句 | `SUPERSEDED` | 被 12:45 紀錄取代，不得再稱 39 待接受 |
| SRC-09 | 00 索引現況（含 28 節） | `00`；sha256 `ee2bf484…`；58,703B；338 行；mtime 15:11:19 | 二級描述索引 | `OWNER_FIXED` | L4／L13／L41 為舊摘要；L11／L319／L326／L331-L338 現行 |
| SRC-10 | 28 研究包（01／02／03／07／11；含 P0 核實） | 28/01 sha256 `edb2b56e…`；28/03 `e4fb8312…`；28/02 `e4ede217…` | 研究輸入與對帳證據；**非施工授權** | `OUT_OF_SCOPE`（僅施工准入面） | A＝條件接受、B＝NO_GO 必須一起讀 |
| SRC-11 | Gen0 Owner 授權／G0 工單範圍 | `G0/GOAL.md`；`G0/PLAN.md`；`G0/TASKS.tsv`；WO-G0 G0-06 | 紙面＋唯讀 E0；不改原件、不施工 | `OWNER_FIXED` | P0 只核實，不在此授權修 |
| SRC-12 | Gen0 paper（含本 G0-C） | `G0/GOAL.md` 必交；`G0/lanes/G0-C/*` | 紙面草案；待 Owner 一次接受 | `PROPOSED_GEN0_PAPER` | 上限 `TEST_ENV_ONLY`／`PAPER_ONLY` |
| SRC-13 | AES P0 唯讀快照（G0-01） | `G0/P0-STATUS-READONLY.json` sha256 `b01f0cea…`；captured 17:11:57+08 | 外部狀態；Gen0 exit 判 `CONDITIONAL_HOLD_ON_P0` | `EXTERNAL_BLOCKED` | 時間切片，下次決策前須重讀 |
| SRC-14 | 40 內殘留舊句（L7、L16、L40、L150、L188、L200、L219、L261） | 40 同檔 sha256 `0766d4d6…`，條款級 | 被 40 較晚條文／Owner supplements 覆寫 | `SUPERSEDED` | 不是把整份 40 降級 |

---

## 3. 衝突逐項唯一裁決表

> 下表 11 列對應工單指定之 11 組；每列只有一個 `authoritative_disposition` 與一個 `status`。C-03 的 7 個子衝突在 §3.1 逐項展開。  
> 全表無衝突列使用 `AUTHORITATIVE_CURRENT`；唯一 `AUTHORITATIVE_CURRENT` 是來源表的 40 根（SRC-05），避免「雙 AUTHORITATIVE」。

| id | subject | sources（locator） | conflicting_states | authoritative_disposition | status | evidence | notes |
|---|---|---|---|---|---|---|---|
| C-01 | 版本與接受狀態：40 vs 39 vs 39 自身「待 Owner」vs 00 索引 | 40:L6,L7,L261,L318；39:L6,L111；00:L4,L5,L11,L13,L319,L326；OWNER-SUPPLEMENT-4PLUS1-FINAL；28/01:L11-L25；28/03 §4.2 #10 | 40:L7/L261 仍寫待接受，但 L318 記 14:13 接受；39 自稱待 Owner，但 40/00 記 12:45 已接受；00:L4 泛稱待接受、L13 仍稱 01 最高，但 L5/L11/L326 列 40 現行。 | **唯一現行根＝40 最終 57,812B（15:00 入冊）；39 為 12:45 已接受之下位收斂層，衝突處由 40 取代。** 39 自我待接受句、40 舊待接受句、00 泛稱／舊最高句，以較晚紀錄與 Owner 最終入冊覆寫；00 只作二級索引，28 只作研究輸入；接受不等於施工授權。 | `OWNER_FIXED` | 40:L318；40:L6/L261；00:L319；OWNER-SUPPLEMENT-4PLUS1-FINAL `effective_rule`；40 57,812B hash／mtime | 14:13 早於 15:00 4+1 入冊；未見另份獨立 signed receipt（GAPS O-05）。40 §十一可執行性另見 C-08/C-09。 |
| C-02 | 40 §十三舊文已被 §十四取代 | 40:L225（§九 #16）；40:L279；40:L284-L294 | §十三第 2 點舊「B 錨點五件凍結」vs §十四「源礦封存／提取升級基線／SUNF 成品」三對象凍結。 | **§十四＋§九 #16 唯一控制；§十三第 2 點僅刪線歷史文字，不得作現行規範。** B＝源礦封存＋提取升級基線雙物件；SUNF 只由過驗件組裝後凍結。 | `SUPERSEDED` | 40:L279 明註歷史／不作現行；40:L286 明寫取代 §十三第 2 點；40:L225 | 舊 B 五錨點不得再抽作凍結規則；引用須帶 supersede 關係。 |
| C-03 | 40／39 內部數值與邏輯衝突（7 子項） | 40:L150,L163,L186,L193,L200-L201,L243,L250,L257-L258,L304；39:L41,L69,L91,L94,L97,L100；28/03 §4.2；28/02 CL-34/37/40/42/52 | 9/10 允許一漏 vs 漏 1 即硬門；30% 月／15% 週／20% 提取重疊；四類 vs 四類＋權限門 vs 五類；四件 vs 五件首版；接入-1 在／不在第 1 代；「一期實際 3」vs 未施工；漂移稱五數只列三數。 | **採 §3.1 七個子裁決為唯一紙面預設，交 G0-B 六欄門檻表 vNext 固化；任何子項不得再並列兩讀法。** C-03.4 委派 C-05；全組待 Owner 一次接受，非施工授權。 | `PROPOSED_GEN0_PAPER` | 40:L243,L163,L200-L201,L193,L150,L186,L258,L304；39:L94,L91,L97,L100,L69,L41；28/11 §5.2 | 7 子衝突逐項見 §3.1；配額只定「不得超賣＋池內從屬」，精確實數交 G0-B。 |
| C-04 | MAKER 薄 compiler vs OS 級 GENIE ARTIFICIAL | 40:L106,L184,L219,L294；28/01:L59；28/03:L56；28/02 CL-23；28/11 §3 #7 | 40:L106 稱 OS 級、L219 把薄／非 OS 列被取代；但 L184/L294 與 28／PC 原件研究支持第 1 代薄 compiler，OS 級更正缺原始行號／時間。 | **Gen0／Gen1 預設＝薄意圖 compiler：首版只開 A 意圖面＋COMPOSE，不建 OS 級 ARTIFICIAL runtime。** OS 級另列後續獨立案，須 Owner 明示＋原件證據＋新範圍／預算；40:L219 OS 定性對 Gen1 不生效，但不改寫 40 原文。 | `PROPOSED_GEN0_PAPER` | 40:L184,L294；28/01:L59；28/03:L56；28/02 CL-23 | 不得用 40:L106 長期願景擴張 Gen1 scope；要 OS 級需另案。 |
| C-05 | 首版四件／五件 | 40:L14,L15,L129,L150,L151,L182,L184,L261,L294；39:L69；28/03 §4.2 #6；28/11 §5.2 | 39:L69 稱首版五件薄核；40:L15 身體五件，但多處稱首版四件／升級四件／薄四件；AMBP-1 同時列薄 MAKER 四件＋五件薄核，無對照。 | **首版分母＝四新建＋LAFE 既有第一席。** 四新建＝PAVE／IOEL／CAME／SPFR；LAFE＝既有 Codex+AES 第一席（常駐 1、自架服務 0）＋adapter／registry／checker-RCA 膠水，不另造第五套產品。五件介面全列 AMBP-1／驗收矩陣；第一期規劃常駐 3（IOEL 2＋LAFE 1），目前未施工、實際 0。 | `PROPOSED_GEN0_PAPER` | 40:L15,L129,L150,L182,L184,L251,L261,L294；39:L38,L41,L69；28/11 §5.2 | 若 Owner 要五件全新建，需改預算與首版範圍；G0-03 矩陣須分清「介面五件」與「新建四包」。 |
| C-06 | P0 開工前後矛盾 | 40:L162,L188,L265,L267,L294,L318；28/01:L23-L25,L172-L189；28/03:L45；28/07 §3；G0/GOAL.md；WO-G0 §2,§7 | 40:L188 容許 P0 前薄形施工／shadow、L162 說 P0 未結案照交；L265/L267/L294/L318 又說 P0 結案後才授權施工。 | **Fail-closed：P0 未結案前只准紙面規格、唯讀 E0、P0 唯讀核實；不施工五件、不接線／裝引擎／真派工／正式帳本效果。** 40:L188 寬鬆清單不生效，除 Owner 明示例外。Gen1 須 P0 真正結案＋Gen0 完整出口＋Owner 另一次四段式授權。 | `PROPOSED_GEN0_PAPER` | 40:L188 vs L265/L267/L294/L318；28/01:L23-L25；G0/GOAL.md；WO-G0 §2 | 本次 Gen0 的「不施工」已由 Owner GOAL 固定；不得把 shadow 讀成施工許可。 |
| C-07 | 三軌命名：P/E/M/G vs GENIE/E12/提取 | 39:L77-L89；40:L163-L165,L200-L201,L278；00:L326；28/03 §4.2 #8；28/02 CL-34 | 39 稱三軌但列 P/E/M/G 四項；40 又以三軌指 GENIE/MAKER/五件、E12、提取三配額軌；E 同字撞名提取 E0-E4／試驗 E1-E3／E12。 | **唯一前綴 taxonomy：** `ALLOC-T1/T2/T3` 僅指三條配額／研究軌（GENIE/MAKER/五件、E12、提取）；`OPS-P/OPS-E/OPS-M/OPS-G` 為四條運行軌（永不稱三軌）；子碼固定 `EXP-E1..E3`、`EXT-E0..E4`、`ACC-0..2`、`GEN-0..N`、`PH-0/1`、`L0..L3`。 | `PROPOSED_GEN0_PAPER` | 39:L77,L82-L89；40:L163-L165,L200-L201,L278；28/03 §4.2 #8；28/02 CL-34 | 詳見 §3.2；所有 AMBP／DAG／報表一律用前綴 ID，禁裸用 E。 |
| C-08 | 40 §十一自稱四欄可證偽，實際只有三欄 | 40:L234,L238-L259,L259；39:L93-L94；28/03 §4.1；28/02 CL-36；G0/TASKS.tsv G0-05 | 40:L234/L259 與 39:L93 宣告四欄可證偽（N/D/J/S）；實際 40:L240 只有「門檻／數值／判定」三欄，18 列中 0/18 完整具 N/D/J/S/T/F；39:L94 僅散文。 | **四欄宣告未達成；40 §十一 18 列三欄表降為原始輸入，不再當可執行驗收表。** 唯一替代為 G0-B（G0-05）`THRESHOLD-TABLE-vNext`，每列六欄 N/D/J/S/T/F＋值、reason code、現況；樣本不足記 UNKNOWN 不記 PASS。vNext 交付並經 Owner 一次接受前，不得稱可自動判定。 | `PROPOSED_GEN0_PAPER` | 40:L240（三欄表頭）、L242-L259（18 列）；40:L234/L259；28/03 §4.1；28/02 CL-36；G0/TASKS.tsv G0-05 | G0-C 只定法位，不冒充 G0-B 已完成；詳見 §3.3 六欄定義。 |
| C-09 | 4+1 GATE 是現行方向，但營運 schema 待 Gen0 vNext 完整 | 40:L68-L99,L318；Owner TRIPLE/4PLUS1 supplements；28/01 §5；28/03 §4.4；28/02 CL-51；WO-G0 G0-04a | Owner 已定 14:52→14:55→14:59→15:00 方向，40 已列四層判準、防玩弄三紀律、五升級與門檻；但 L99 自承分母、壞例集、自動化實作、G4 成本待定，28 判營運 schema PARTIAL。 | **方向與語義 Owner-fixed：G1-G4 全 PASS 僅取 +1 進場資格；+1＝A 實驗場＋獨立驗收才是最終充分判定；4/4 非最終 PASS；+1 失敗回解碼 RCA 重走全程。** 營運 schema 明列 PARTIAL；唯一補全載體為 G0-A（G0-04a）可執行規格＋validator 正負例，交付並經 Owner 一次接受前不得稱可執行或據以放行正式候選。 | `PROPOSED_GEN0_PAPER` | 40:L76-L79,L83-L87,L89,L91-L99；28/01 §5.2；28/03 §4.4；28/02 CL-51；WO-G0 G0-04a | 方向不可重開；schema 不得假稱完成。詳見 §3.4 4+1 法位邊界。 |
| C-10 | 28 研究判定 vs Gen0 授權（Gen0 不是施工授權） | 28/01:L11-L25；28/11 §2；28/00_README L9-L10；G0/GOAL.md；G0/PLAN.md；G0/TASKS.tsv；WO-G0 首段 | 28 的 A＝CONDITIONAL_ACCEPT 易被讀成可施工；但 B＝NO_GO_NOW。Owner 啟動 Gen0 也易被讀成 B 翻 GO，實際只授權紙面＋唯讀 E0。 | **法位分離：28 是研究判定／對帳證據；Gen0 是限縮紙面／唯讀授權。A 不解除 B；Gen0 存在或完成都不構成施工授權。** Gen1 五件施工、E12 ACC-1 以後、正式帳本／enforce／無人值守均在範圍外，須 P0 結案＋Gen0 完整出口＋Owner 另一次四段式授權。 | `OUT_OF_SCOPE` | 28/01:L11-L25；28/11 §2；G0/GOAL.md；WO-G0 首段 | 不得把 G0-C 或任何 Gen0 文件當施工許可；Gen0 紙面完成≠Gen1 GO。 |
| C-11 | P0 未結案（截至 17:44：ACTIVE、R7 5 blockers 修復入源碼、UAC 已 17:14 解除、L2 預審尚未補、無 closeout／雙 ACCEPT） | `G0/P0-STATUS-READONLY.json`、`.md`；28/07；28/evidence/AES-P0-STATUS.json（15:11 舊切片）；40:L16,L217（舊 round5→6）；00:L326,L337 | 40:L16 仍寫 round5→6；00 寫 round5→6→7；28 15:11 快照寫 round7 L0/L1；17:44 現況＝round7B（subject d999b96e… 1020 files）、UAC 已解除、L2 待補、SELF-CHECK FAIL、無 closeout。 | **P0 唯一現況＝`ACTIVE_NOT_CLOSED`。** 外部阻斷不在 G0-C／Gen0 授權可修範圍；只可由既有 AES P0 工單續跑；UAC exception 已於 17:14 Owner 同意解除（`RESOLVED_OWNER_UAC_APPLIED`，admin exit 0、pending_count 0），但 P0 尚未結案：Round7B L2 尚待補、R23-SELF-CHECK FAIL／`INDEPENDENT_REVIEW_MISSING`／review_gate=null、無雙 signed ACCEPT、無 validate 全綠、無 closeout。Gen0 完整出口＝`CONDITIONAL_HOLD_ON_P0`；Gen1＝`NO_GO_NOW`；正式帳本完成權威／enforce／無人值守／SUNF 命名組裝全部封鎖。 | `EXTERNAL_BLOCKED` | P0 JSON：captured 17:44:49+08，status ACTIVE_NOT_CLOSED，closeout_exists=false，self_check FAIL/INDEPENDENT_REVIEW_MISSING，review_gate=null；round7B L0/L1 839 passed/5 skipped ×2、targeted 51；exception RESOLVED_OWNER_UAC_APPLIED；guardian freeze validation VALID（只驗 freeze，不是 review ACCEPT）；fake freeze 被拒（FREEZE_SUBJECT_DRIFT） | 17:44 最新唯讀重讀；任何下一步前 JIT 重讀 P0。詳見 §6 與 GAPS.md。 |

### 3.1 C-03 七個子衝突的唯一處置

| sub_id | subject | 唯一 disposition（PROPOSED_GEN0_PAPER） | evidence |
|---|---|---|---|
| C-03.1 | 假完成 9/10 vs 漏檢 1 件＝硬門 | 採 **10/10 全攔**。月注入全數被攔才過；漏 1＝FAIL，不得用 9/10 當通過。樣本不足記 UNKNOWN；分母／注入器／J／T／F 交 G0-B 六欄。 | 40:L243；39:L94；28/03 §4.2 #1；28/11 §5.2 |
| C-03.2 | 配額重疊：E 30% 月／週池 15%／提取 20% | 單一額度帳、雙硬上限。週池 55/20/15/10 不變；reserve 10% 與 checker/RCA 20% 不可借；**提取與 E 共用同一個 15% 週試驗池，提取「20%」改為該池內子上限（非全週 20%）**；E1-E3 同池且 ≤30% 月額；逐段解鎖只在上一段收據過門後；禁跨池借貸。G0-B 固化換算式與 `QUOTA_POOL_OVERSELL`。 | 40:L163,L200-L201,L250,L257；39:L85-L91,L97；28/03 §4.2 #5；28/02 CL-40 |
| C-03.3 | 例外四類／四類＋權限門／五類 | 封閉五類：`INTENT_CONTRADICTION`／`IRREVERSIBLE`／`BUDGET_OVER_LIMIT`／`EXTERNAL_RELEASE_OR_SPEND`／`OWNER_ONLY_PERMISSION_GATE`。四類與四類＋權限門均為舊簡寫；輪次不升級。 | 40:L40,L193,L216；39:L100；28/03 §4.2 #9 |
| C-03.4 | 首版四件 vs 五件 | 委派 **C-05**：四新建（PAVE/IOEL/CAME/SPFR）＋LAFE 既有第一席；五件介面全列矩陣，但不是五套新產品。 | 40:L14,L15,L150,L182,L184,L261,L294；39:L69；C-05 |
| C-03.5 | 接入-1 時序 | Fail-closed 取 40:L186：Gen1 只做 **ACC-0** 登記＋4+1 驗證；**ACC-1 shadow 等 Gen1 出口 PASS 後另授權**；ACC-2 enforce 留第 2 代且先凍結基線 v1。40:L150 不採。 | 40:L150,L186；28/01 §7；28/02 CL-52；28/11 §5.2 |
| C-03.6 | 「一期實際 3」vs 未施工 | 改稱 **第一期規劃常駐配額 3**（IOEL 2＋LAFE 1；CAME 0；PAVE/SPFR 0）；現測實際 **0**（未施工）。LAFE 常駐 1＝既有 Codex+AES 第一席，自架服務 0＝不另建服務；白名單由 G0-03 定義。 | 39:L38,L41；40:L4,L15,L129,L251；28/02 CL-18 |
| C-03.7 | 基線漂移五數／三數 | 固定五個每週計數、目標全 0：①封存別名引用 ②源礦直引 ③基線外概念引用 ④未登錄來源路徑引用 ⑤未帶基線 digest 引用。任一非零連續兩週觸發制度 RCA；N/D/T/F 交 G0-B。 | 40:L258,L304；28/03 §4.1；28/02 CL-42 |

### 3.2 唯一前綴 taxonomy（擬議）

| 類型 | 唯一 code | 定義 | 禁止 |
|---|---|---|---|
| 三條配額／研究軌 | `ALLOC-T1`／`ALLOC-T2`／`ALLOC-T3` | T1＝GENIE／MAKER／五件；T2＝E12 解碼；T3＝提取基線 | 不得把 P/E/M/G 叫三軌 |
| 生產線運行軌（四條） | `OPS-P`／`OPS-E`／`OPS-M`／`OPS-G` | 生產／試驗／維護／dogfood 自舉 | 不得叫「三軌」 |
| 試驗 epoch | `EXP-E1`／`EXP-E2`／`EXP-E3` | HOLON／VNMCE／HQMCF | 不得裸寫 E1 與提取混淆 |
| 提取階段 | `EXT-E0`…`EXT-E4` | 盤點／去重／提取／衝突／基線封存 | 不得與 EXP-E 混寫 |
| E12 接入 | `ACC-0`／`ACC-1`／`ACC-2` | 登記／shadow／enforce | 不得寫作「接入-E1」 |
| 代際／前置期／層 | `GEN-0..N`；`PH-0/1`；`L0..L3` | 世代／前置兩期／提取分層 | 不得與 EXP／EXT 代碼互借 |

### 3.3 六欄門檻表 vNext（G0-B 的唯一欄位骨架）

| 欄 | 定義 | 必要規則 |
|---|---|---|
| N | 分子 | 可數事件／通過數，不得空白 |
| D | 分母 | 明確群體、抽樣或全量；不得空白 |
| J | 判定者 | 非產出者／指定 checker 或制度判定者；不得空白 |
| S | 樣本下限 | 低於此值記 UNKNOWN，不記 PASS |
| T | 量測時窗 | 週／月／每代／每工單；不得空白 |
| F | 失敗動作 | stop／rollback／downgrade／rerun／escalate 的明確枚舉與 reason code |

> 40 §十一原表只作 18 列原始輸入；G0-B vNext 完成並經 Owner 一次接受前，任何列不得自稱可自動判定。

### 3.4 4+1 GATE 的法位邊界

- **方向已由 Owner 固定**：14:52 三重 → 14:55 四重 → 14:59 定名 → 15:00 入冊。
- **必要條件**：G1（各冊自洽互補閉環）∧ G2（E-12 跨冊互補自洽）∧ G3（與 SUNF-VNMCE V2.0-HMGF 疊合）∧ G4（外部最新工程研究契合；哲學／宗教只作語意溯源另冊）四重全 PASS，才取得 `+1` 進場資格。
- **最終充分條件**：`+1`＝送 A 實驗場檢驗＋獨立驗收。**4/4 不得取代 +1，也不得稱最終 PASS。** +1 不過→實驗報告回解碼軌 RCA→重走全程。
- **仍未完成**：候選前置包 schema、typed fail／re-entry 狀態機、判定者隔離與校準、抽樣／CI、dev/holdout、G4 搜尋窗與分級／哲學宗教另冊（三類欄位）、成本漏斗、逐重自動化實作表＋CEL/lint。**全部列 G0-A（G0-04a）補全，G0-C 不宣稱已補。**

---

## 4. Owner 一次接受面

> 原則：已由 Owner 定案者不重問；未定的紙面預設整表一次接受／拒絕，不逐項拉 Owner 裁決。下列 `PENDING_*` 不是 G0-C 已獲授權，只是交付 Owner 的單一接受面。

| ID | 項目 | 狀態 | 範圍／備註 |
|---|---|---|---|
| OA-01 | 40 最終 57,812B 為現行根；39 為 12:45 下位收斂層 | `RECORDED_OWNER_FIXED_DO_NOT_REASK` | 40:L318＋Owner final supplement；39 12:45 紀錄 |
| OA-02 | Owner 即時補充：DB 7,190、source 66、4+1 時序、MAKER 新路徑 | `RECORDED_OWNER_FIXED_DO_NOT_REASK` | 不列缺口／瑕疵 |
| OA-03 | G0-C 擬議預設：C-03／C-04／C-05／C-06／C-07／C-08 與 C-09 法位 | `PENDING_OWNER_ONCE_ACCEPTANCE` | 連同本表整包接受／拒絕；不逐項重問 |
| OA-04 | G0-B `THRESHOLD-TABLE-vNext`（六欄 N/D/J/S/T/F） | `PENDING_DELIVERABLE_AND_OWNER_ONCE_ACCEPTANCE` | 由 G0-B 交付，非 G0-C 自稱完成 |
| OA-05 | G0-A 4+1 GATE 可執行 schema＋validator 正負例 | `PENDING_DELIVERABLE_AND_OWNER_ONCE_ACCEPTANCE` | 方向已定；schema 待補 |
| OA-06 | G0-D E0 唯讀 L1 範圍凍結清單 | `PENDING_DELIVERABLE_AND_OWNER_ONCE_ACCEPTANCE` | 40 §14.1 E0 範圍由 Owner 接受一次 |
| OA-07 | 未來 E4 基線 v1 | `FUTURE_GATE_NOT_DUE` | 提取軌完成後才到 |
| OA-08 | Gen1 及後續每代四段式施工授權 | `FUTURE_GATE_NOT_DUE_NO_GO_NOW` | 須 P0 結案＋Gen0 完整出口後另行授權 |
| OA-09 | AES P0 UAC permission gate | `OWNER_ONLY_EXTERNAL_ACTION` | 屬 P0 既有工單例外卡；不是 Gen0 紙面驗收項 |

---

## 5. Gen0 exit 關係

| 出口條件 | 現況 | 與 G0-C 的關係 |
|---|---|---|
| **G0-06 法位／接受狀態單一表** | 本紙面表已產出（待在 Main 合併／checker） | **本檔就是 G0-06 交付**；11 組衝突皆有唯一 disposition，無未處置衝突列 |
| **G0-01 P0 結案核實 PASS** | **NOT CLOSED**：ACTIVE、R7 5 blockers 修復入源碼、UAC 已 17:14 解除、Round7B L2 尚未補、無 closeout／雙 ACCEPT | 不由 G0-C 解；封鎖完整 Gen0 exit |
| **G0-02 E0 7,190 全量＋L1 凍結** | 平行 lane（G0-D）交付，本 lane 不宣稱 | 7,190 已 Owner-fixed；L1 範圍仍待 E0 交付與 Owner 接受 |
| **G0-03..07 paper＋checker** | 部分待 G0-A／B／D／E 與 Main 整表檢查 | G0-C 只完成其中 G0-06；不冒稱其他項完成 |
| **G0-08 AMBP-1 草案** | 尚未完成 | 需前置通過後才產 |
| **Owner 一次接受 Gen0 vNext** | 未完成（GAPS O-01～O-04） | 無此接受不得把 paper 當正式門檻 |
| **完整 Gen0 exit** | **`CONDITIONAL_HOLD_ON_P0`** | 不可報「可進 Gen1」 |
| **Gen1 施工准入** | **`NO_GO_NOW`** | 需 P0 真正結案＋Gen0 完整出口＋Owner 另一次四段式授權 |

**一句話**：G0-C 完成只關掉「法位／狀態表」這一格，**不等於 Gen0 完整出口，更不是 Gen1 或施工授權**。目前完整 Gen0 exit 仍 `CONDITIONAL_HOLD_ON_P0`，Gen1 仍 `NO_GO_NOW`。

---

## 6. 仍待 Owner／外部 P0（不得假稱解決）

詳表見 `GAPS.md`；摘要如下：

1. **Owner 一次接受（O-01～O-04）**：G0-C 擬議預設（C-03/04/05/06/07/08/09）、G0-A 4+1 schema、G0-B 六欄 vNext、G0-D E0 L1 範圍凍結。
2. **Acceptance receipt 出處（O-05）**：12:45／14:13／15:00 是文件內與 Owner 補充紀錄，未見另份獨立 signed receipt；如需獨立簽證，須 Owner 簽發。
3. **AES P0 外部阻斷（P-01～P-03）**：P0 仍 ACTIVE；R7 五阻斷修復已入源碼且 UAC 已於 17:14 解除（admin exit 0、pending_count 0），但 Round7B L2 尚未補、R23-SELF-CHECK FAIL／INDEPENDENT_REVIEW_MISSING／review_gate=null、無雙 ACCEPT／validate 全綠／封存推送 readback／closeout。G0-C 不修 P0。
4. **Gen1 與後續（X-01）**：不在本次授權，NO_GO_NOW；宿主三硬測亦未跑，不得宣稱無人值守。
5. **未來 E4 基線 v1（X-02）**：屆時 Owner 一次接受，非本次。

---

## 7. 誠實邊界

- 本檔是**研究紙面覆寫層**，不是對原件的改寫；40／39／00 等原件保持未改，舊句仍在檔內，需連本表一起讀。
- 本檔不作施工、不作安裝、不作正式帳本效果、不作對外發布；全部宣稱上限 `TEST_ENV_ONLY`，所有預設 `PAPER_ONLY`。
- 未獨立驗證 acceptance receipt；只記錄檔案內明載與 Owner 補充證據。
- P0 狀態有時效；17:09–17:11 快照不是永久狀態。下一次決策前必重讀。
- 11 組衝突中 7 組為紙面擬議預設、1 組外部阻斷；「無未解 disposition」不等於「全部已落地」。
- 若 Owner 不接受任何擬議預設，依 fail-closed 維持現行較嚴格邊界（不施工、不啟用、不升格），不得以未決默認放行。
