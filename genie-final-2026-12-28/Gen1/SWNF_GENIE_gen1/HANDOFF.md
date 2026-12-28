# HANDOFF — SWNF GENIE／GENIE MAKER Gen1 私人標準收斂交付

> 日期：2026-12-28（Asia/Taipei）｜標籤：`Gen1 私人標準收斂交付`｜`TEST_ENV_ONLY`｜`host_authenticity_verified=false`  
> Owner acceptance：`PENDING_OWNER`（未代簽）；technical pass 與 owner acceptance 分欄。  
> 本檔隨 Gen1 封存；下一階段 ACC-1 shadow／Gen2 待 Owner 另行授權，本票到此即停。

## 1. Gen1 交付了什麼

- **施工落點**：`SWNF GENIE_Workspace\gen1`（本目錄）＋`GENIE MAKER_Workspace\gen1`；主入口 [README.md](README.md)、[EXIT-REPORT.md](EXIT-REPORT.md)、[AMBP-1.md](AMBP-1.md)。
- **工單與目標**：`GOAL.md`／`PLAN.md`／`TASKS.tsv`／`TASK_LIST.md`；15 項工作全數 DONE；JIT 動態 DAG＋6 輪實際 LOOP/RCA（含 1 項誠實完整性事件修復）見 `evidence/loop-log.json`。
- **AMBP-1**：C01–C16 全量 trace；U-01（P0 封存）／U-02（Owner 20:42 接受 Gen0 紙面）關閉；U-03–U-06 已映射並結案證據；分母凍結 L0 7,190、L1 IN_SCOPE 6,918／OUT 271／CONTAINER 1。
- **五件薄核**（四新建＋LAFE 第一席）：PAVE、IOEL、CAME、SPFR、LAFE 全實作與測試；常駐預算上限 4、一期規劃 3、實際背景常駐 0、自架服務 0。
- **MAKER 薄四件＋COMPOSE**：A 意圖面／准入來源／SBB 候選信封／A→B handoff；10 件 pilot 一次組對 10/10（Wilson95 [0.7225,1.0]）、碰觸 1/件、AES 退回 0/10；**pilot 不作認證，n=10<20，formal ≥80% 判讀 UNKNOWN**。
- **宿主門 M22**：3/3 PASS（headless 無輸入、medium-only 零 UAC、Orca 關閉）；literal Windows logoff 未執行，列 `R-GEN1-01`。
- **4+1 GATE 真實驗**：名冊／隔離／校準；校準 checker n=80、0 誤放、Wilson95 upper 0.045818；known-bad 21/21、holdout 10/10、交集 0；G4 真 fetched raw bytes 11/11 hash 驗證（離線重播，live 網路被沙箱阻擋）；4/4 機制因僅弱 T3/T4 支持而登記無錨點降一級至 DESIGN_ONLY；哲學宗教另冊 0 工程權重；+1＝真實驗＋獨立 acceptor（非 Maker/Checker/Owner）。
- **軌二 E12**：5 件真實候選，4+1 5/5、+1 5/5、FINAL_PASS 5/5；ACC-0 只登記、契約四件齊、收據完整率 100%、interception=off；ACC-1/ACC-2 未啟動且啟動嘗試被硬拒。
- **軌三提取基線**：6,918 IN_SCOPE 全量 registry／5,985 檔 hash 重驗／933 dir；基線 v1 候選 FROZEN_CANDIDATE；trial pool 12 筆離峰、未抽內容。
- **真實工單 `WO-GEN1-REAL-001`**：意圖→PAVE 卡/決策/lease/Grant/表格+CEL 兩攔截點→AES 實體 ledger（實際 AES runtime PolicyDecisionLedger）→IOEL journal/handoff→LAFE build→fresh checker ACCEPT→PAVE ERC→CAME 共享寫回→SPFR 投影＋刪除重建 hash 不變→Owner 呈現待簽。technical_pass=true、owner_acceptance=PENDING_OWNER；假完成注入 12/12、0 漏。
- **出口對帳**：55 列門檻 **PASS 40／FAIL 1（M08）／UNKNOWN 14**；60 列缺口含 19 列 DEFERRED_TO_GEN1 全量更新；殘餘 **23 筆**（P0 carryover 14＋Gen1 新增 9）；整票機器檢查 35/35、pytest 145（GENIE）＋40（MAKER）全過。
- **封存**：本地封存、本地 bare remote 推送／讀回／還原演練，以及本次要求的 GitHub repo additive 上推與遠端讀回；收據見 `evidence/seal/`（`SEAL-RECEIPT.json`、`GITHUB-READBACK.json`、`POST-SEAL-ARTIFACTS.json`）。

## 2. 五件薄核怎麼用

> 所有路徑以 `gen1` 為根；Python 3.12 stdlib（SQLite FTS5 啟用）。加入 `PYTHONPATH=gen1\src` 即可 import `swngenie`。全部介面 `TEST_ENV_ONLY`，不寫正式企業帳本。

### PAVE（制度；ownership：意圖卡／決策／見證／ERC／lease／Grant／typed refusal）

```python
from swngenie.pave import (
    PaveBook, compile_intent_card, make_decision_record, evaluate_erc,
    issue_lease, grant_intersection, two_point_intercept,
)

book = PaveBook("PAVE-BOOK-001")
card = compile_intent_card(card_id="IC-1", intent_binding_id="IB-1",
    intent_verbatim="你的原話", scope={...}, acceptance_definition={...}, budget={...})
book.append_card(card)
record = make_decision_record(..., card=card, memory_manifest={<accepted CAME manifest>})
book.append_decision(record, card)
lease = issue_lease("LEASE-1", "LAFE-SEAT-1", capabilities=[...], allowed_paper_actions=[...],
                    parent_dimensions={...}, budget_paper_units=..., expiry_steps=..., delegation_depth=...)
grant = grant_intersection("compose_...", card, lease, policy_ceiling=True, unit_contract=True)
intercept = two_point_intercept("compose_...", table, 'action == "compose_..." && scope.paper_only == true', context)
erc = evaluate_erc(erc_basis, p0_closed=True)  # TASK_DONE 永不單獨等於 ERC；四態不可互推
```

重點：lease 三維（預算/期限/委派深度）只能不增，放大整張拒絕；Grant 五路全 allow 才放行、explicit deny 最高；表格＋CEL 兩攔截點任一 deny 即 deny；`evaluate_erc` 的紙面投影不得寫 formal ledger 效果；實際實體 append 交由 `swngenie.aes_ledger.AesPhysicalLedger`（呼叫釘版安裝 AES runtime，非 PAVE 或 LAFE）。

### IOEL（身體；ownership：execution journal／attempt／retry／resume／HANDOFF）

```python
from swngenie.ioel import ExecutionJournal
j = ExecutionJournal(r"ledger\ioel.db")
j.begin_attempt("MISSION-1", "WO-1", "idem-key-1", cost_units=1, payload={"actor": "LAFE-SEAT-1"})
j.complete_attempt("idem-key-1", "EXITED", {"artifact_sha256": "..."})
h = j.write_handoff("MISSION-1", "WO-1", "LAFE-SEAT-1", "CHECKER-1", payload={...}, idempotency_key="idem-key-1")
assert j.verify_handoff(h)
```

重點：只存 `STARTED/EXITED/INTERRUPTED/NOT_APPLIED/UNKNOWN`，**不持有 ERC／完成判定**；同 idempotency key 重播不重扣；UNKNOWN 必須 reconcile 才可 retry；冷啟用新 instance 開同一 DB 呼叫 `recover(mission_id)`；事件表以 SQLite trigger append-only。

### CAME（記憶；ownership：manifest／寫入閘／as-of/TTL／FTS5）

```python
from swngenie.came import MemoryStore
m = MemoryStore(r"ledger\came.db")
m.write_gate({"title": "...", "content": "...", "provenance": "...", "source": "...",
              "source_as_of": now, "ttl_days": 30, "shared": True}, acceptance=erc_receipt, now=now)
hits = m.query("關鍵詞", as_of=now)  # 只召回 shared + accepted + 未過期 + 非 superseded
manifest = m.build_manifest()
assert m.verify_manifest(manifest)
```

重點：未驗收寫入只進 QUARANTINE（30 天、shared=false），shared 必須帶可驗 accepted ERC 收據；記憶不得派生權限（`authorize_from_memory()` 永遠 typed refusal）；FTS5 是詞彙召回不是向量語意。

### SPFR（臉；ownership：唯讀投影／名牌；零權限）

```python
from swngenie.spfr import project, projection_digest, verify_projection, rebuild, delete_projection
project(truth_events, r"artifacts\spfr")
assert verify_projection(r"artifacts\spfr")["ok"]
delete_projection(r"artifacts\spfr"); project(truth_events, r"artifacts\spfr")  # 真相不損
```

重點：名牌只存 label／role／lease_digest，`permissions=[]`、`token=None`、`authoritative=false`；Owner 接受/拒絕只從 truth ledger 的 OWNER 事件投影；SPFR 不簽收、不改真相、不持權限。

### LAFE（手；ownership：席位名冊／額度池／checker-RCA 觸發／四數）

```python
from swngenie.lafe import SeatRegistry, QuotaLedger, MeasureFour, promotion_gate, retirement_gate
seats = SeatRegistry()                      # 第一席 Codex+AES resident=1；第二席按需 checker/RCA/接手
q = QuotaLedger()                           # 週池 daily 55 / checker 20 / trial 15 / reserve 10
charge = q.charge("trial", 1, off_peak=True, workorder_id="WO-1", subject_ref="WO-1")  # typed 429/熔斷
m = MeasureFour({"CAR": 0.9, "spawn_load_fee": 0.2, "checker_handling_minutes": 0.01, "wall_hits": 0})
```

重點：reserve 10 硬不可借；trial 僅離峰；第二席不得當 Maker 或 Acceptor；量測只准 CAR／spawn_load_fee／checker_handling_minutes／wall_hits；升格需同型 n≥20、攔真缺陷≥3、CAR≤1.15、處置中位≤15 分鐘，未達一律 UNKNOWN；LAFE 自架服務 0。

### 建議全鏈呼叫順序

`MAKER` 產 `CANDIDATE_ONLY/HANDED_OFF` 信封 → PAVE 建卡／決策／lease／Grant／兩攔截點 → AES runtime 實體 append receipt → IOEL journal/attempt/HANDOFF → LAFE 第一席執行 → fresh checker 四分法 → PAVE `evaluate_erc` → CAME 寫回 → SPFR 投影 → Owner 接受/拒絕（只從 truth ledger OWNER 事件）。完整可跑範例見 `src/swngenie/workorder.py` 與 `scripts/run_workorder.py`。

## 3. ACC-0 登記狀態

- 入口：`artifacts/e12/acc0-register.json`、`evidence/e12/acc0.json`、`evidence/e12/final.json`。
- 5 件候選（5 種機制）：`CAND-E12-DELEGATION-DECAY-001`、`CAND-E12-PERMIT-INTERCEPTION-001`、`CAND-E12-EFFECT-RECONCILIATION-001`、`CAND-E12-EVOLUTION-ELIGIBILITY-001`、`CAND-E12-SWNF-REUSE-ENTRY-001`。
- 4+1：5/5 全 PASS；+1：5/5 實驗執行＋獨立 acceptor PASS；FINAL_PASS 5/5。
- ACC-0：登記 5 件、契約四件齊 5/5、receipt_completeness=1.0、**interception=off（只登記不攔截）**；`acc1_started=false`、`acc2_started=false`；ACC-1/ACC-2 啟動嘗試被 `E12_ACC1_START_FORBIDDEN`／`E12_ACC2_START_FORBIDDEN` 硬拒。
- 限制：E12 候選的 +1 A 實驗是本地確定性實驗，不是外部實驗場；Owner acceptance 仍 `NOT_SIGNED_PENDING_OWNER`。

## 4. 與 AES P1 的 delta 重驗結果

- 出口 `evidence/p1-delta.json`：**安裝 AES 釘版指紋全程未變**（1.1.2 r23，824 files，line fingerprint `95efbcdc3132de63acb71ce5c5f0d665d6423bbacb65a7f652b13da0fe0312a2`；canonical tree `b60fe42545574b00957e2fc597eecf6d6b0e934aee6e4be7def7a1fc1f5028f3`）。
- P1 擁有區在票期內有合法並行變動（本票未寫 `AES_Workspace`）：`p1_construction`、`fleet`、`aes_src`、`aes_tests`、`aes_ambp` 五棵樹 digest 均不同；狀態 `PIN_OK_DELTA_RECORDED`；依照「不追移動靶」只記錄出口當時一次 delta。
- 交接注意：P1 仍在並行施工；進入 ACC-1 shadow／Gen2 前應重新唯讀核對 P1 當時最終指紋與第二席 checker 是否已有六項試跑／校準，不能把本票 06:xx 的 snapshot 當 P1 最終版。AES P0 封存 `66acb5a`／tag `v1.1.2-r23-20261227` 未重開；validate exit 1 紅燈與 R-01..R-14 照實保留，不追雙 ACCEPT。

## 5. 給 ACC-1 shadow／Gen2 的前置與已知限制

### 前置（未滿足前不開）

1. **Owner 另行授權**（ACC-1 shadow 或 Gen2 的範圍／禁區／驗收／停點）；本票完成後即停，不自行展開。
2. **P1 當時狀態重讀**：確認 AES 安裝版／fleet／第二席 checker 六項試跑與校準結果，重新做一次 delta 驗證；若 P1 提供已校準異源 checker，優先替換 `CHK-NATIVE-SUBAGENT-001` 的 bounded 狀態。
3. **ACC-1 shadow 門檻**：真實解碼件送驗、攔截只記錄；需 ≥40 件誤擋樣本並附 Wilson 95% CI；不得把 shadow 當正式帳本。先以本票 ACC-0 5 件為起點逐件擴批，不等全冊。
4. **Gen2／ACC-2 enforce 前置**：P0 已封存（Owner 私人標準）＋基線 v1 凍結（本票已交候選，正式凍結仍需 Owner 接受）＋外部安全測試；誤擋 Wilson 95% upper≤5%；繞過穿透 0；假完成 0；M08 等未穩定指標需先有足夠生產樣本與自動收緊紀錄。
5. **MAKER 正式升格**：同型累積 ≥20 件並報 Wilson 95% CI；未達前維持 pilot/UNKNOWN，不得稱已證明 ≥80%，更不得用 OS 級 ARTIFICIAL 名義（`MAKER-ID`）。
6. **提取基線 v1**：目前為本票凍結候選；AMBP-2 前置要求 Owner 接受基線 v1；源礦唯讀不改，提取只出試驗池＋離峰額度，E1–E4 資料仍需真跑。
7. **GATE 真環境**：本票 G4 為離線重播真實 2026-12-28 fetched bytes；下一批或宣稱最新外部前需 live 搜尋環境或更新凍結 corpus；known-bad/holdout 需在新版本 GATE 或事後改門時全集重跑，不得抽樣。

### 已知限制（先讀殘餘，再談升級）

- `R-GEN1-01`：headless 3/3 已過，但 literal Windows logoff／鎖屏／Task Scheduler 無人登入未實測；Windows 官方／外部研究亦示 UAC／鎖屏可阻擋無人值守。
- `R-GEN1-02`：確定性 checker 校準 n=80、0 誤放，但 ground truth 是 deterministic mutation labels＋有限 +1；原生子代理 checker 同模型且未校準，只能 bounded advisory，不能單獨放行高風險／不可逆。
- `R-GEN1-03`：G4 無 live 網路（沙箱阻擋），僅驗證 frozen raw hashes 11/11；4/4 機制已誠實降級無錨點。
- `R-GEN1-04`：token meter 無 per-module 儀器；成本有 native goal telemetry＋work-unit/牆鐘帳，不聲稱 token 級精準預算。
- `R-GEN1-05`：MAKER pilot n=10<20，formal ≥80% UNKNOWN。
- `R-GEN1-06`：ACC-1／ACC-2／E1–E3／11+1 全格皆在本代未跑範圍。
- `R-GEN1-07`：本地 sha256/canonical digest 不是密碼學密鑰簽章；單人本機 TEST_ENV_ONLY，敵意本機或外部多方不在此證明範圍。
- `R-GEN1-08`：55 列中有 FAIL 1（M08 單一真工單 1/1=100%>35%，已自動收緊不記 PASS）與 UNKNOWN 14；M26 不宣稱舊 5/5。
- `R-GEN1-09`：Owner acceptance 仍 PENDING_OWNER（Gen1 輸出與真工單成品均待你接受或拒絕）。
- P0 carryover `R-01`–`R-14`：照實攜帶、未重開、未清除；詳 `evidence/residual-ledger.json`／`ledger/residuals.json`。

## 6. 使用與重跑

```powershell
$py = '<bundled python 3.12>'
$env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'
& $py -B scripts\verify_all.py           # 35/35 + pytest 145 + 40
& $py -B scripts\run_workorder.py        # 真工單全鏈（owner_acceptance 仍待簽）
& $py -B scripts\run_e12_acc0.py         # ACC-0 5 件（不開 ACC-1/2）
```

證據入口：`evidence/verification.json`、`evidence/threshold-adjudication.tsv`、`evidence/gap-closure-gen1.tsv`、`evidence/residual-ledger.json`、`evidence/seal/SEAL-RECEIPT.json`、`evidence/seal/GITHUB-READBACK.json`。

## 7. 本階段停點

交付完成即停；本 HANDOFF 不授權 ACC-1 shadow、ACC-2 enforce、Gen2 或任何對外發布／花費；下一階段等 Owner 明確授權。
