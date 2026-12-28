# G0-C GAPS — 仍待 Owner／外部 P0 的項目

> 性質：`PAPER_ONLY`／`TEST_ENV_ONLY`；不改原件、不施工、不修 P0、不假稱解決。  
> 對應：`AUTHORITY-STATUS.md`／`AUTHORITY-STATUS.json`  
> 快照：2026-12-28 17:16 +08；P0 快照 17:09–17:11（落盤 17:11:57 +08）

## 0. 先講清楚

- **無唯一 disposition 的衝突＝0**（11/11 都已指派唯一處置）。
- **不等於全部已落地**：7 個衝突列為 `PROPOSED_GEN0_PAPER` 待 Owner 一次接受；1 個為 `EXTERNAL_BLOCKED`（P0）；1 個刻意 `OUT_OF_SCOPE`（Gen1 施工）；另 2 個已由 Owner 紀錄／後文鎖定。
- 以下只列**仍真正需要 Owner 或外部 P0** 的項目。資料庫 7,190、source 66、4+1 時序、MAKER 新路徑已是 Owner-fixed，**不列缺口**。

## 1. Owner 端（現階段）

| gap_id | 項目 | 現況 | 為何不是 G0-C 已解決 | 關閉條件（Owner 動作） | 影響 |
|---|---|---|---|---|---|
| O-01 | G0-C 七個紙面擬議預設：C-03／C-04／C-05／C-06／C-07／C-08／C-09 法位（含 C-03 七子項） | `OWNER_PENDING` | G0-C 只能提單一處置；不能替 Owner 接受。 | Owner 於 Gen0 一次接受面整表接受／拒絕；拒絕則維持 fail-closed 嚴格邊界。 | C-03/C-04/C-05/C-06/C-07/C-08 未接受前皆只是 PAPER 預設。 |
| O-02 | G0-A 4+1 GATE 可執行 schema＋validator 正負例（G0-04a） | `OWNER_PENDING`／待 G0-A 交付 | 方向已由 Owner 定，但候選前置包、typed fail／re-entry、checker 隔離校準、抽樣 CI、dev/holdout、G4 分級／哲學宗教另冊、成本漏斗仍未完整。 | G0-A 交付可解析 schema、正例 PASS、每層與升級負例 FAIL 的收據；Owner 一次接受。 | 未接受前不得稱 4+1 可執行或據以放行正式候選；4/4 仍不是最終 PASS。 |
| O-03 | G0-B `THRESHOLD-TABLE-vNext`（六欄 N/D/J/S/T/F） | `OWNER_PENDING`／待 G0-B 交付 | 40 §十一只有三欄且 0/18 列完整；G0-C 只定六欄法位，不能假稱表已補完。 | G0-B 全列補齊六欄＋值／reason code／現況，衝突唯一解或 UNKNOWN，machine check 0 error；Owner 整表一次接受。 | 未接受前門檻仍不可當可執行自動判定。 |
| O-04 | G0-D E0 唯讀 L1 範圍凍結清單 | `OWNER_PENDING`／待 G0-D 交付 | G0-C 不代 E0 盤點；40 §14.1 明定 E0 範圍由 Owner 接受一次。 | G0-D 交 7,190 全量 L0 與 L1 scope freeze；Owner 接受一次。 | 未接受前 E0 範圍／語料分母未凍結。 |
| O-05 | 12:45／14:13／15:00 的獨立 signed acceptance receipt（如制度需要） | `OWNER_PENDING_PROVENANCE` | 現有依據是 40:L318、00:L319／L326 與 Owner 補充 JSON；**未見另份獨立簽署 receipt**。G0-C 不偽造。 | Owner 一次接受時確認文件內紀錄即足，或另簽一份 receipt 補 provenance。 | 不影響目前「40 為現行根」之文件法位；影響可獨立稽核的簽證強度。 |

## 2. 外部 P0（不在 G0-C／Gen0 授權）

| gap_id | 項目 | 現況 | 為何不是 G0-C 可解 | 關閉條件（外部／Owner） | 影響 |
|---|---|---|---|---|---|
| P-01 | AES P0 結案：`AES-P0-RCA-2026-12-27-01` | `EXTERNAL_BLOCKED`；`ACTIVE_NOT_CLOSED` | P0 修補不在 Gen0 授權；G0-C 亦只讀。17:44 最新唯讀重讀：R7 fresh pre-review 5 blockers F1–F5 修復已入源碼；**UAC exception 已於 17:14 解除（RESOLVED_OWNER_UAC_APPLIED，admin exit 0、pending_count 0）**；Round7B L0/L1 839 passed／5 skipped ×2、targeted 51 passed、red→green 10/10；**L2 fresh-context 對抗預審與預審結論尚未補**；`R23-SELF-CHECK` FAIL／`INDEPENDENT_REVIEW_MISSING`／`review_gate=null`；無 `CLOSEOUT-REPORT.md`、無雙 signed ACCEPT、無 validate 全綠、無封存／推送／readback。 | 既有 AES P0 工單完成全部驗收、雙 signed ACCEPT、validate `--require-review` exit 0、封存／推送／readback、白話 CLOSEOUT 報告。 | 完整 Gen0 exit ＝ `CONDITIONAL_HOLD_ON_P0`；Gen1 ＝ `NO_GO_NOW`；正式帳本權威、enforce、無人值守、SUNF 命名組裝全部封鎖。 |
| P-02 | P0 consolidated admin UAC exception | `RESOLVED_OWNER_UAC_APPLIED`（17:14；已關） | 例外卡 `EXC-...-UAC-PENDING` 於 2026-12-28T09:14:06Z 更新為 `RESOLVED_OWNER_UAC_APPLIED`：Owner 同意一次合併 UAC，consolidated admin script elevated exit 0、pending_count=0、protected components 同步、ledger accepted_remaining=0／moved_to_attempted=4。先前 6 次 RunAs 取消只是歷史。 | 已由 Owner 完成，不再是 Gen0 阻斷。 | 權限門已解除；P0 仍未結案的其他原因見 P-01（L2 預審未補、無 signed verdict、self-check FAIL、無 closeout）。 |
| P-03 | P0 即時重讀（time-slice） | `REQUIRED_BEFORE_NEXT_DECISION` | 40:L16 的 round5→6、00:L326 的 round5→6→7、28/evidence 的 15:11 round7 均是舊切片；17:09–17:11 已是 round7／7B／round8 準備。狀態會再變。 | 任何 Gen0 出口／Gen1／正式帳本／enforce 判定前，重新唯讀讀回 GOAL、closeout、雙 ACCEPT、validate、SELF-CHECK、封存 readback。 | 防止拿靜態紙面或舊快照宣告 P0 結案。 |

## 3. 刻意越界／未來閘（不是本次可解）

| gap_id | 項目 | 狀態 | 說明 |
|---|---|---|---|
| X-01 | Gen1 五件施工、E12 `ACC-1` shadow 以後、正式帳本、enforce、無人值守宣稱 | `OUT_OF_SCOPE`／`NO_GO_NOW` | 須 P0 真正結案＋Gen0 完整出口＋Owner 另一次四段式授權。宿主三硬測（無人登入照跑、全鏈零 UAC、Orca 全關照跑）亦未跑，不能宣稱無人值守。 |
| X-02 | 提取 E1–E4 完整執行、基線 v1、Owner E4 接受 | `FUTURE_GATE_NOT_DUE` | 不在本次 Gen0；40 §14.1 排入未來，E0 授權也不等於 E1–E4 或基線完成。 |
| X-03 | 原件物理清理／00 舊句改寫 | `OUT_OF_SCOPE_FOR_G0-C` | G0-C 只讀且唯一可寫 `lanes/G0-C/`；不改 40／39／00 原件。00 索引同步由 Main 在授權範圍處理；舊句由本表覆寫解讀，不得再引為現行。 |

## 4. 不列為 GAP（避免重複問 Owner）

- 資料庫現測 **7,190 項（6,227 檔＋963 目錄）**；9,621 僅歷史，**不是**阻斷／缺口／瑕疵。
- source **66 檔**。
- 4+1 方向與時序 **14:52→14:55→14:59→15:00**。
- GENIE MAKER 新路徑（28 檔）與重定位前後 hash 一致。
- 40 於 **14:13** 接受為現行口徑；39 於 **12:45** 接受為下位收斂層。
- C-01、C-02 已由 Owner 紀錄／40 §十四鎖定，不是 open conflict。

## 5. G0-C exit 影響

- **G0-C 本 lane**：G0-06 法位表已落盤，11/11 有唯一 disposition；可供 Main 合併與 checker 檢查。
- **完整 Gen0**：仍 `CONDITIONAL_HOLD_ON_P0`；P-01（P0 未結案）未過（P-02 UAC 已於 17:14 解除），且 O-01～O-04 未完成。
- **Gen1**：`NO_GO_NOW`；O-01～O-04 或 G0-A/B 交付完成也不會自動授權 Gen1，仍須 P0 結案＋Gen0 完整出口＋Owner 另行四段式授權。
- **不得假稱已解**：G0-C 不修 P0、不代替 UAC、不批准自己的預設、不把「無 disposition 未解」寫成「全部已接受」。
