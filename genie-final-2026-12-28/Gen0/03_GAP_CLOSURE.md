# G0-09 缺口逐項對帳銷帳（Gen0 紙面／唯讀）

> **狀態：Proposed Gen0 paper / TEST_ENV_ONLY**；本表把所有已知缺口逐項給 disposition、證據、殘餘與下一關卡。  
> **不是所有列都已結案**：`BLOCKED_EXTERNAL_P0`、`PENDING_OWNER_ONCE_ACCEPTANCE`、`DEFERRED_TO_GEN1`、`OUT_OF_SCOPE` 都是仍未完成的事，不假裝 PASS。  
> 機器可讀同表：`Gen0/03_GAP_CLOSURE.tsv`（60 列）。

## 0. 計數（實際由 TSV 計算）

| disposition | 列數 |
|---|---:|
| `BLOCKED_EXTERNAL_P0` | 2 |
| `CLOSED_EXTERNAL_OWNER_UAC_APPLIED` | 1 |
| `CLOSED_IN_GEN0_PAPER` | 27 |
| `DEFERRED_TO_GEN1` | 19 |
| `NOT_A_GAP_OWNER_FIXED` | 1 |
| `OUT_OF_SCOPE` | 4 |
| `PENDING_OWNER_ONCE_ACCEPTANCE` | 6 |
| **合計** | **60** |

解讀：`CLOSED_IN_GEN0_PAPER` 只代表本次授權可做的紙面／唯讀／驗證已落盤並可重跑；不代表 Owner 已接受、P0 已結案、或 Gen1 可施工。`NOT_A_GAP_OWNER_FIXED` 是 Owner 已定案、不得列缺口的事項（僅作審計記錄）。

## 1. 不列為缺口（Owner 定案／現測為準）

- 資料庫現測 **7,190 項＝6,227 檔＋963 目錄**（Owner 已調整並去重；舊報告 9,621 僅歷史），**不得列阻斷／缺口／瑕疵**；本次 L0 實測 delta +0。

- source **66 檔**（delta 0）；GENIE MAKER 新路徑 **28 檔**（delta 0，重定位前後 hash 一致）。

- 40 最終版 57,812B／SHA-256 `0766d4d6…`／15:00:26；Owner 14:13 接受、15:00 4+1 入冊，皆 Owner 定案。

- 上述事項不列為 gap；本表只在末列 `X-28-DB-DENOM` 留審計註記，狀態為 `NOT_A_GAP_OWNER_FIXED`。

## 2. 逐項銷帳表（節錄；完整見 TSV）

| gap_id | 來源 | 要求 | disposition | 殘餘／下一關 | 證據 |
|---|---|---|---|---|---|
| `WO-G0-00` | Gen0 工單§3/WO TASKS G0-00 | 建立 GOAL/PLAN/TASKS/TASK-LIST 與目錄，JIT 先行 | `CLOSED_IN_GEN0_PAPER` | 無 | GOAL.md;PLAN.md;TASKS.tsv;TASK-LIST.md;ckrs/jit-state.json |
| `WO-G0-01` | Gen0 工單 G0-01（原 G0-01 P0 核實） | AES P0 結案狀態唯讀核實；不得重做 P0 | `BLOCKED_EXTERNAL_P0` | P0 仍 ACTIVE_NOT_CLOSED：round7B 預審 L2 尚未完成、R23-SELF-CHECK FAIL/INDEPENDENT_REVIEW_MISSING、無雙 signed ACCEPT/validate 全綠/封存 readback/closeout；UAC 已於 17:14 由 Owner 同意並解除（RESOLVED_OWNER_UAC_APPLIED）。核實已完成，結案未達。 | P0-STATUS-READONLY.json;P0-STATUS-READONLY.md |
| `WO-G0-02` | Gen0 工單 G0-02（原 G0-02 E0） | E0 全量 L0 盤點＋L1 範圍凍結候選（現測 7,190） | `CLOSED_IN_GEN0_PAPER` | L1 範圍與根計數慣例待 Owner 一次接受（D-E0-01/02）；不執行 E1–E4。 | E0/L0-INVENTORY.tsv;E0/L0-MANIFEST.json;E0/L1-SCOPE.tsv;E0/L1-SCOPE-FREEZE.md;E0/E0-VALIDATION.json |
| `WO-G0-03` | Gen0 工單 G0-03（原 G0-03 介面/schema/ownership） | INTENT_CARD、DECISION_RECORD、ERC 四態、typed refusal、lease、Grant、五件 ownership/interface、常駐白名單、名詞表紙面定版 | `CLOSED_IN_GEN0_PAPER` | machine validator、真簽章、真 token、真 OPA/CEL 與正式 enum 待 Gen1；findings 第四值 FALSE_ALARM 待 Owner 接受。 | 03_INTERFACE_SCHEMAS.md;paper-drill/PAPER-DRILL-RESULTS.json |
| `WO-G0-04a` | Gen0 工單 G0-04a（4+1 GATE） | 4+1 GATE 可執行 schema＋validator＋正負 fixtures＋收據 | `CLOSED_IN_GEN0_PAPER` | 只證明紙面 validator 自測 22 fixtures PASS；真實 checker/校準/+1 A 實驗未成立（GAP-A-01..05）。 | gate/4PLUS1_GATE_SPEC.md;gate/four_plus_one_gate.schema.json;gate/validate_gate.py;gate/fixtures/*;gate/VALIDATION-RESULTS.json |
| `WO-G0-04b` | Gen0 工單 G0-04b | shadow→formal 等價、獨立 checker/Acceptor、三面帳本介面、P0 兩道門、封閉五類例外 | `CLOSED_IN_GEN0_PAPER` | 實作與真隔離未做；P0 未結案前 fail-closed 只准紙面/唯讀。 | G0-04b_LANDING-PREREQS.md;03_INTERFACE_SCHEMAS.md |
| `WO-G0-05` | Gen0 工單 G0-05（門檻表修復） | 門檻表 vNext：全列 N/D/J/S/T/F、值、量測窗、失敗動作、解互斥 | `CLOSED_IN_GEN0_PAPER` | 55 列 330/330 非空、15/15 衝突有唯一解；全部 PROPOSED_GEN0_PAPER，待 Owner 整表接受；runtime 未量測。 | thresholds/THRESHOLD-TABLE-VNEXT.tsv;thresholds/THRESHOLD-TABLE-VNEXT.md;thresholds/threshold-validation.json;thresholds/threshold-check.py |
| `WO-G0-06` | Gen0 工單 G0-06（法位與接受狀態單一表） | 每份現行文件版本、來源時間、接受/待接受/取代、receipt、裁決序 | `CLOSED_IN_GEN0_PAPER` | 11/11 有唯一 disposition、0 未處置；7 列 PROPOSED_GEN0_PAPER＋1 列 EXTERNAL_BLOCKED(P0) 仍開放；無獨立 signed receipt。 | authority/AUTHORITY-STATUS.md;authority/AUTHORITY-STATUS.json;authority/AUTHORITY-CHECK.json;authority/GAPS.md |
| `WO-G0-07` | Gen0 工單 G0-07（紙面全鏈演練） | 意圖→意圖卡→記憶 manifest→見證→表格/CEL→lease→checker→ERC 四態→SPFR→Owner 接受/拒絕；三角色分離、0 外部效果 | `CLOSED_IN_GEN0_PAPER` | 全程 FIXTURE_ONLY/PAPER_ONLY；無真 runtime、真模型、真簽章、真 ledger；4+1 分支為合成。 | paper-drill/PAPER-FULLCHAIN-DRILL.md;paper-drill/PAPER-DRILL-RESULTS.json;paper-drill/validate_paper_drill.py;paper-drill/fixtures/* |
| `WO-G0-08` | Gen0 工單 G0-08（AMBP-1 草案） | AMBP-1 紙面草案：薄 MAKER＋首版薄核＋E12 單位契約／4+1 前置條款，逐條 trace | `CLOSED_IN_GEN0_PAPER` | 草案僅紙面；正式 AMBP-1 待 P0 結案＋Owner 接受 Gen0＋Gen0 完整 exit＋Gen1 授權。 | 05_AMBP-1_DRAFT.md |
| `WO-G0-09` | Gen0 工單 P2 缺口逐項對帳銷帳 | 所有已知缺口有狀態與證據，無漏帳 | `CLOSED_IN_GEN0_PAPER` | 本表殘餘列仍按 disposition 保留，不假裝已結。 | 03_GAP_CLOSURE.tsv;03_GAP_CLOSURE.md |
| `WO-G0-10` | Gen0 工單 P2 LOOP/RCA | 驗證錯先 RCA 修再跑；記錄 loop log | `CLOSED_IN_GEN0_PAPER` | 無未收斂 loop；外部 P0 blocked 不屬可修機制。 | evidence/LOOP-LOG.json |
| `WO-G0-11` | Gen0 工單 P3 出口報告與驗證 | 出口判定、覆蓋、限制、下一授權 | `CLOSED_IN_GEN0_PAPER` | 本次授權範圍 GEN0_SCOPE_COMPLETE；完整原 Gen0 exit CONDITIONAL_HOLD_ON_P0；Gen1 NO_GO_NOW。 | 00_GEN0_EXIT_REPORT.md;evidence/GEN0-SANITY.json |
| `WO-G0-12` | Gen0 工單 P3 CKRS/manifest | report audit errors=0、JIT COMPLETE、manifest verify ok | `CLOSED_IN_GEN0_PAPER` | manifest 驗證收據另存，不列可變收據。 | ckrs/research-report.md;ckrs/report-audit.json;ckrs/jit-state.json;DELIVERY-MANIFEST-GEN0.json |
| `WO-G0-13` | Gen0 工單 P3 索引/README | 更新研究包 00 索引並指向 Gen0；更新 28 README | `CLOSED_IN_GEN0_PAPER` | 僅追加／更新指標，不改 01–40 內文。 | ../../00_索引.md;../00_README_交付索引.md |
| `WO-G0-14` | Gen0 工單 P3 GitHub/不變性 | additive push、readback、原件不變核對、secret scan | `CLOSED_IN_GEN0_PAPER` | readback 於 push 後寫入（排除 manifest）；任何網路失敗記 receipts。 | GEN0-GITHUB-READBACK.json;evidence/GEN0-IMMUTABILITY.json;evidence/GEN0-SECRET-SCAN.json |
| `GAP-A-01` | G0-A GAPS §3 | 真正獨立 checker、模型家族配置、隔離/fresh context 驗證 | `DEFERRED_TO_GEN1` | 紙面只有 synthetic checker IDs/flags；未部署模型、未驗證隔離。 | gate/GAPS-AND-CLOSURE.md;G0-04b_LANDING-PREREQS.md |
| `GAP-A-02` | G0-A GAPS §3 | 真實校準數據、誤放/誤殺地面真值、Wilson CI | `DEFERRED_TO_GEN1` | 校準 floor=74、fixture n=200/k=2 全 synthetic；無 +1 真實結果。 | gate/GAPS-AND-CLOSURE.md;gate/4PLUS1_GATE_SPEC.md §7 |
| `GAP-A-03` | G0-A GAPS §3 | 真實 known-bad/holdout 題庫與各冊分母 | `DEFERRED_TO_GEN1` | case IDs 10+10 為 synthetic；E0 已凍結候選 7,190/6,918，但各冊概念分母與衝突對未建。 | gate/GAPS-AND-CLOSURE.md;E0/L1-SCOPE.tsv |
| `GAP-A-04` | G0-A GAPS §3 | G4 真實外部搜尋、來源分級、反證收據、哲學宗教另冊 | `DEFERRED_TO_GEN1` | schema 有；URLs/arXiv 字樣為 example.invalid/synthetic；無真網路/真分級。 | gate/GAPS-AND-CLOSURE.md;gate/4PLUS1_GATE_SPEC.md §8 |
| `GAP-A-05` | G0-A GAPS §3 | 真正 A 實驗場、+1 執行器、獨立 acceptor、自動降級/re-entry | `DEFERRED_TO_GEN1` | 未建 A 實驗場、未跑 +1、未接帳本/CEL；P0 未結案亦封鎖。 | gate/GAPS-AND-CLOSURE.md;G0-04b_LANDING-PREREQS.md |
| `GAP-B-01` | G0-B GAPS §1 | 18+ 表外門檻全數補六欄（N/D/J/S/T/F） | `CLOSED_IN_GEN0_PAPER` | 55 列、330/330 非空、0 重複 ID、0 placeholder；全部紙面提案。 | thresholds/THRESHOLD-TABLE-VNEXT.tsv;thresholds/threshold-validation.json |
| `GAP-B-02` | G0-B GAPS §1 | 既有 15 組互斥（含假完成 9/10 vs 漏 1 硬門、配額重疊、四/五件）有唯一解 | `CLOSED_IN_GEN0_PAPER` | 15/15 衝突解到齊；解為紙面預設待 Owner 接受。 | thresholds/THRESHOLD-TABLE-VNEXT.md;thresholds/threshold-validation.json;authority/AUTHORITY-STATUS.md §3.1 |
| `GAP-B-03` | G0-B GAPS §1 | 4+1 GATE 拆 16 列（GATE-*）並與 M36 總門組合 | `CLOSED_IN_GEN0_PAPER` | 16/16 GATE 主題覆蓋、GATE 欄位可機檢；無 runtime 樣本。 | thresholds/THRESHOLD-TABLE-VNEXT.tsv;gate/4PLUS1_GATE_SPEC.md |
| `GAP-B-04` | G0-B GAPS §1 | Owner 一次接受 55 列 vNext 與 15 組衝突解 | `PENDING_OWNER_ONCE_ACCEPTANCE` | 0 列冒稱 OWNER_FIXED；接受後才可批次改狀態。 | thresholds/THRESHOLD-TABLE-VNEXT.tsv;authority/AUTHORITY-STATUS.md §4 |
| `GAP-B-05` | G0-B GAPS §2 | runtime 門檻實測（碰觸、假完成注入、checker、心跳備份、MAKER/E1-E3、額度、提取、GATE） | `DEFERRED_TO_GEN1` | 無真實樣本；表中只寫規則/預設，未達標不記 PASS。 | thresholds/GAPS.md §2 |
| `GAP-B-06` | G0-B GAPS §1；G0-C O-05 | 12:45/14:13/15:00 獨立 signed acceptance receipt（若制度需要） | `PENDING_OWNER_ONCE_ACCEPTANCE` | 現有依據為 40:L318、00:L319/326 與 Owner 補充 JSON；未見另份簽署收據。 | authority/GAPS.md O-05;authority/AUTHORITY-STATUS.md §1 |
| `GAP-B-07` | G0-B GAPS §3；updated 40:L99 | G4 搜尋成本上限首批實測校準 | `DEFERRED_TO_GEN1` | 起始計入軌二配額；上限待首批查詢實測。 | thresholds/GAPS.md §3;thresholds/THRESHOLD-TABLE-VNEXT.tsv GATE-COST |
| `GAP-B-08` | G0-B GAPS §3 | checker 隔離/模型家族/校準實作（未校準不得單獨放行） | `DEFERRED_TO_GEN1` | 規則已在 J/S/F 欄；identity/隔離環境/校準紀錄未建。 | thresholds/GAPS.md §3;gate/4PLUS1_GATE_SPEC.md §7 |
| `GAP-B-09` | G0-B GAPS §3 | 候選前置包/typed fail 再入場真實跑過 | `DEFERRED_TO_GEN1` | 欄位與狀態機規則已寫死；尚無真實候選跑過。 | thresholds/GAPS.md §3;gate/4PLUS1_GATE_SPEC.md §4/§6 |
| `GAP-B-10` | G0-B GAPS §3 | +1 獨立驗收人/席位配置與成本 | `DEFERRED_TO_GEN1` | 規則要求非產出者；實際人/模型配置待 Gen1 指定。 | thresholds/GAPS.md §3;gate/4PLUS1_GATE_SPEC.md §7 |
| `AUTH-O-01` | G0-C GAPS §1 | 7 個紙面擬議預設（C-03/C-04/C-05/C-06/C-07/C-08/C-09）法位待 Owner 一次接受 | `PENDING_OWNER_ONCE_ACCEPTANCE` | 無 disposition 未解=0，但 7 列仍 PROPOSED_GEN0_PAPER。 | authority/AUTHORITY-STATUS.md §3;authority/GAPS.md O-01 |
| `AUTH-P-01` | G0-C GAPS §2 | AES P0 結案（AES-P0-RCA-2026-12-27-01） | `BLOCKED_EXTERNAL_P0` | ACTIVE_NOT_CLOSED；UAC 已 17:14 解除；round7B L2 fresh-context 對抗預審與預審結論待補、R23-SELF-CHECK 仍 FAIL/INDEPENDENT_REVIEW_MISSING/review_gate=null、無雙 signed ACCEPT、無 validate 全綠、無封存/推送/readback/closeout。 | P0-STATUS-READONLY.json;authority/GAPS.md P-01 |
| `AUTH-P-02` | G0-C GAPS §2 | P0 consolidated admin UAC exception | `CLOSED_EXTERNAL_OWNER_UAC_APPLIED` | Owner 已於 17:14 同意一次合併 UAC；consolidated admin elevated exit 0、pending_count 0、protected components 同步、ledger accepted_remaining=0 / moved_to_attempted=4；UAC 權限門不再阻擋。P0 仍未結案（見 AUTH-P-01）。 | authority/GAPS.md P-02;P0-STATUS-READONLY.md |
| `AUTH-P-03` | G0-C GAPS §2 | P0 狀態時間切片，任何決策前需重讀 | `DEFERRED_TO_GEN1` | 17:09–17:11 快照不是永久狀態；40:L16/00:L326 為更舊切片。 | authority/GAPS.md P-03;P0-STATUS-READONLY.json |
| `AUTH-X-01` | G0-C GAPS §3 | Gen1 五件施工、ACC-1 shadow 以後、正式帳本/enforce/無人值守 | `OUT_OF_SCOPE` | 需 P0 真正結案＋Gen0 完整 exit＋Owner 另一次四段式授權；宿主三硬測未跑。 | authority/GAPS.md X-01 |
| `AUTH-X-02` | G0-C GAPS §3 | 提取 E1–E4 完整執行、基線 v1、Owner E4 接受 | `OUT_OF_SCOPE` | 不在本次 Gen0；E0 授權不等於 E1–E4 或基線完成。 | authority/GAPS.md X-02 |
| `AUTH-X-03` | G0-C GAPS §3 | 原件物理清理／00 舊句改寫 | `OUT_OF_SCOPE` | 00 僅授權更新索引節；不改 01–40 舊句；本表覆寫解讀。 | authority/GAPS.md X-03 |
| `E0-01` | G0-D GAPS §1 | 資料庫掃描根計數慣例（排除根=7,190；含根=7,191） | `PENDING_OWNER_ONCE_ACCEPTANCE` | 本交付採排除根（與 Owner 7,190 baseline delta 0）；Owner 接受 L1 時一併確認。 | E0/L1-SCOPE-FREEZE.md §1;E0/L0-MANIFEST.json root_metadata |
| `E0-02` | G0-D GAPS §2 | L1 範圍凍結：IN_SCOPE SWNF/SWOF、OUT AI教程_1208、CONTAINER SWNF資料庫 | `PENDING_OWNER_ONCE_ACCEPTANCE` | 7,190 全數有 decision/reason；IN_SCOPE 6,918、OUT 271、CONTAINER 1；狀態 SCOPE_FREEZE_CANDIDATE。 | E0/L1-SCOPE.tsv;E0/L1-SCOPE-FREEZE.md;E0/E0-VALIDATION.json |
| `E0-03` | G0-D GAPS §3 | E1–E4 深度內容、L2 de-dup、語意分類、embedding、正式帳本 | `OUT_OF_SCOPE` | BY DESIGN 未做；不得把 L1 範圍當語意已讀。 | E0/GAPS.md §3 |
| `E0-04` | G0-D GAPS §4 | 長路徑/完整性/無 error/無 reparse 覆蓋 | `CLOSED_IN_GEN0_PAPER` | 7,190 items＝6,227 files+963 dirs；761,815,691 bytes；errors 0；最長 367 chars、>260 chars 89 項全掃到；reparse 0。 | E0/E0-VALIDATION.json;E0/L0-MANIFEST.json |
| `E0-05` | G0-D GAPS §5 | 憑證類檔名防護（啟發式；0 命中） | `CLOSED_IN_GEN0_PAPER` | 只做檔名啟發式，非內容掃描；未列印/儲存憑證；本次 0 命中。 | E0/scan_e0.py;E0/GAPS.md §5 |
| `E0-06` | G0-D GAPS §6 | 伴隨根 source 66 檔、GENIE MAKER 28 檔（不計入 7,190）與路徑別名 | `CLOSED_IN_GEN0_PAPER` | source 66 files/11 dirs/43,448,566B delta 0；Maker 28 files/5 dirs/2,283,239B delta 0；literal E12 dir 不存在，實際解析 SWNF_Workspace 下路徑。 | E0/COMPANION-ROOTS.json;E0/E0-VALIDATION.json |
| `E0-07` | G0-D GAPS §7 | E0 驗證非獨立第三方 checker；快照為時間切片非 VSS | `DEFERRED_TO_GEN1` | E0-VALIDATION 28/28 PASS 是重讀自檢；未做獨立 checker 簽核；掃描後原件可變。 | E0/GAPS.md §7;E0/E0-VALIDATION.json |
| `DRILL-01` | G0-E GAPS Top 3 | 紙面全部非 runtime（0 真程式/真簽章/真 ledger） | `DEFERRED_TO_GEN1` | 0 效果為宣告＋validator 檢查；SPFR 刪除/lease 放大/接受事件皆 JSON 模擬。 | paper-drill/GAPS.md §1.1–1.2 |
| `DRILL-02` | G0-E GAPS Top 3 | 4+1 GATE／自動化／校準／保留集／成本漏斗皆合成值 | `DEFERRED_TO_GEN1` | 無真 E12 候選、真外部收據、真 known-bad/holdout、真 checker 校準。 | paper-drill/GAPS.md §1.6 |
| `DRILL-03` | G0-E GAPS Top 3 | Checker 不同模型家族只是 fixture 標籤 | `DEFERRED_TO_GEN1` | 未跑第二模型/跨 harness；同模型多角僅標 SAME_MODEL_BOUNDED_REVIEW。 | paper-drill/GAPS.md §1.3 |
| `DRILL-04` | G0-E GAPS §1.4 | 無真 policy engine／lease 簽章（表格+CEL、衰減、Grant 皆紙面） | `DEFERRED_TO_GEN1` | 未執行 OPA/CEL；未驗簽章/撤銷/replay/fencing。 | paper-drill/GAPS.md §1.4 |
| `DRILL-05` | G0-E GAPS §1.5 | findings 第四值 FALSE_ALARM 正式命名與 ERC 計算式待定版 | `PENDING_OWNER_ONCE_ACCEPTANCE` | G0-03 已把 FALSE_ALARM 列為紙面封閉四值之一；正式 enum 待 Owner 接受。 | paper-drill/GAPS.md §1.5;03_INTERFACE_SCHEMAS.md §4–§5 |
| `DRILL-06` | G0-E GAPS §1.7 | SPFR／UI 未實跑（投影/名牌/Owner 事件/刪層重建） | `DEFERRED_TO_GEN1` | 全部欄位設計非實際 UI；無無障礙/延遲/重放/髒資料測試。 | paper-drill/GAPS.md §1.7 |
| `DRILL-07` | G0-E GAPS §1.8 | 負例只覆蓋五類故障，非完整攻擊面 | `DEFERRED_TO_GEN1` | 路徑遍歷、重放、偽造 digest、TOCTOU、跨載體攻擊等未覆蓋。 | paper-drill/GAPS.md §1.8;paper-drill/PAPER-DRILL-RESULTS.json |
| `DRILL-08` | G0-E GAPS §1.9 | 與 G0-03/G0-04 正式 schema 對齊 | `CLOSED_IN_GEN0_PAPER` | 本輪已以 G0-03 明列欄位對齊 G0-E fixture；正式 schema 凍結後需重跑 validator。 | 03_INTERFACE_SCHEMAS.md;gate/4PLUS1_GATE_SPEC.md;paper-drill/PAPER-DRILL-RESULTS.json |
| `DRILL-09` | G0-E GAPS §2 | 真 PAVE/CAME/IOEL/LAFE/ERC/4+1/SPFR 執行與門檻量測 | `DEFERRED_TO_GEN1` | 7 大類真跑清單全部未做；P0 前無正式帳本。 | paper-drill/GAPS.md §2 |
| `X-28-M36-CL51` | 28 號報告 01/03/11（M36／CL-51） | 原判 4+1 GATE 框架入冊但營運 schema PARTIAL（候選前置/typed fail/校準/保留集/成本漏斗） | `CLOSED_IN_GEN0_PAPER` | 紙面補全＋validator 正負例 PASS；真實執行與校準仍 DEFERRED_TO_GEN1（GAP-A-01..05）。 | gate/4PLUS1_GATE_SPEC.md;gate/four_plus_one_gate.schema.json;gate/VALIDATION-RESULTS.json;thresholds/THRESHOLD-TABLE-VNEXT.tsv GATE-* |
| `X-28-THRESH` | 28 號報告 04_門檻總表 | 原始 40 §十一 18 列中 0 列完整具 N/D/J/S/T/F、多組互斥 | `CLOSED_IN_GEN0_PAPER` | 55 列全六欄 330/330 非空；原 37/37 覆蓋、15/15 衝突解；待 Owner 接受。 | thresholds/THRESHOLD-TABLE-VNEXT.tsv;thresholds/threshold-validation.json;authority/AUTHORITY-STATUS.md C-08 |
| `X-28-AUTH` | 28 號報告 01/03；G0-C | 39/40/00/首版件數/MAKER 身分/4+1/P0 等狀態衝突 | `CLOSED_IN_GEN0_PAPER` | 11 組衝突＋C-03 七子項唯一 disposition；7 擬議＋1 P0 仍開放；不再雙讀法。 | authority/AUTHORITY-STATUS.md;authority/AUTHORITY-CHECK.json |
| `X-28-INTF` | 28 號 Gen0 工單 G0-03 | 介面/schema/ownership/常駐白名單/名詞表未落盤 | `CLOSED_IN_GEN0_PAPER` | 已補紙面欄位/型別/必填/拒絕碼/writer/consumer；machine validator 待 Gen1。 | 03_INTERFACE_SCHEMAS.md |
| `X-28-AMBP` | 28 號 Gen0 工單 G0-08 | AMBP-1 草案未落盤 | `CLOSED_IN_GEN0_PAPER` | 已補 16 條 trace＋前置＋typed 未解項；正式 AMBP-1 未成立。 | 05_AMBP-1_DRAFT.md |
| `X-28-DB-DENOM` | Owner 補充定案（DB 7,190 vs 舊報告 9,621） | 資料庫 9,621 vs 現測 7,190 差異原因 Owner 已調整並去重 | `NOT_A_GAP_OWNER_FIXED` | 現測 7,190 為正確分母；不得列阻斷/缺口/瑕疵。source 66、MAKER 28 同為現測。 | E0/L0-MANIFEST.json;evidence/OWNER-SUPPLEMENT-DB-DENOMINATOR.json（28 號） |

## 3. 本次授權可結的與不可結的（白話）

1. **可結（紙面／唯讀）**：G0-03 介面、G0-04a 4+1 GATE schema/validator/22 fixtures、G0-04b 落地前置、G0-05 55 列 vNext、G0-06 法位表、G0-07 紙面全鏈、G0-08 AMBP-1 草案、E0 7,190 全量盤點＋L1 範圍候選、LOOP 收據、出口報告。
2. **不可結（外部／Owner）**：AES P0 未結案（round7B L2 尚未完成、SELF-CHECK FAIL／INDEPENDENT_REVIEW_MISSING、無雙 ACCEPT／closeout；UAC 已於 17:14 解除）；Owner 尚未一次接受 vNext / 4+1 schema / 法位表 / L1 範圍 / 介面規格 / AMBP-1；無獨立 signed acceptance receipt。
3. **不可結（Gen1 才有）**：真 checker／校準資料、真 known-bad/holdout、真 G4 外部搜尋收據、真 A 實驗場＋+1 獨立驗收、真 runtime 門檻量測、真宿主三硬測、正式帳本（P0 後且 Gen1 後另授權）。
4. **越界（不做）**：Gen1 五件施工、接線、安裝引擎、真派工、正式帳本效果、ACC-1 shadow、enforce、無人值守宣稱、E1–E4 提取。

## 4. 出口判定

- 本次授權範圍：**`GEN0_SCOPE_COMPLETE`**（上述可結項全部落盤／可重跑；缺口逐項有狀態與證據）。
- 完整原 Gen0 exit：**`CONDITIONAL_HOLD_ON_P0`**（G0-01 P0 未結案＋Owner 一次接受未完成）。
- Gen1：**`NO_GO_NOW`**（不得以本表任何紙面 PASS 當施工授權）。

## 5. 重跑

- 本表由 `Gen0` 交付內容人工對帳＋機器計數產生；無執行原件、無網路、無正式帳本效果。
