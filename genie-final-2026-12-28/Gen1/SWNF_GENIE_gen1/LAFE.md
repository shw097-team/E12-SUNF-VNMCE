# LAFE 第一席薄核（GEN1-08）

> 宣稱上限：`TEST_ENV_ONLY`。僅 stdlib、無網路、無 UAC、不寫 `AES_Workspace` 或研究包原件。
> 本檔對應 `src/swngenie/lafe.py`、`tests/test_lafe.py`、`evidence/lafe/selfcheck.json`。

## 1. 範圍與硬邊界

LAFE 是「受帳本管轄」的執行艦隊薄核，不是第二控制平面、不是第二帳本，也不擁有完成判定。
本模組只實作第一席所需的名冊、週池配額、四數與升退格判定；不連線、不派工、不持有憑證。

| 項目 | 定案 | 實作 |
|---|---|---|
| 第一席 | Codex+AES，常駐 `resident=1` | `SeatRegistry` 預設 `SEAT-1`（`activation=RESIDENT`） |
| 第二席 | Claude Code 按需，`resident=0`，只准 `CHECKER` / `RCA` / `TAKEOVER`（接手） | `SEAT-2`（`ON_DEMAND`），越權職務 typed refuse `LAFE_SEAT_ROLE_FORBIDDEN` |
| 第三席 | OpenCode+DSH 紙面，`resident=0` | `SEAT-3`（`PAPER_ONLY`），不可派工 `LAFE_SEAT_PAPER_ONLY` |
| 自架服務 | `0` | `SELF_HOSTED_SERVICES_CAP=0`；任何註冊企圖 `LAFE_SELF_HOSTED_FORBIDDEN` |
| LAFE 常駐 | `<=1` | `LAFE_RESIDENT_CAP=1`；新增常駐席 `LAFE_RESIDENT_CAP_EXCEEDED` |
| 總常駐 | `<=4` | `TOTAL_RESIDENT_CAP=4`；超額 `LAFE_TOTAL_RESIDENT_CAP_EXCEEDED` |
| 一期規劃 | `3`（IOEL<=2 + LAFE<=1，紙面規劃非實測宣稱） | `PHASE1_PLAN=3`、`resident_budget()` |

## 2. 模組 API

### 2.1 `SeatRegistry`

- `SeatRegistry(other_resident=0, self_hosted_services=0)`：預設建立三席；超額或自架服務 >0 直接 typed refuse。
- `get(seat_id)` / `seats` / `list_seats()` / `snapshot()` / `resident_budget()`。
- `register_seat(...)`：新增席位時檢查 activation 與 resident 一致性、LAFE 常駐 <=1、總常駐 <=4、按需席角色限縮；失敗回滾。
- `authorize_dispatch(seat_id, role) -> dict`：只回授權形狀（`real_token=false`、`credential_material="NONE"`），不是憑證。
- `register_self_hosted_service(name)`：永遠拒絕（自架服務 0）。

### 2.2 `QuotaLedger`

週池合計 100：`daily=55`、`checker=20`（checker/RCA）、`trial=15`（trial/RSI）、`reserve=10`（結案 reserve）。

- `charge(pool, amount, off_peak=False, workorder_id=None, subject_ref="", request_id=None)`（別名 `spend`/`consume`/`draw`）。
- `reserve`：硬鎖定，任何消費或借用一律 `LAFE_RESERVE_UNTOUCHABLE`（HTTP 403），`reserve_untouched=true` 全程不變。
- `trial`：僅離峰；`off_peak is not True` → `LAFE_TRIAL_OFF_PEAK_ONLY`（HTTP 403，`retryable=true`，可離峰重試）。
- `daily`：額度不足時可在離峰向 `trial` 借，借額入 `borrow_events` 與 `daily_to_trial_debt`；峰值不足且需借 trial 時拒絕，不碰 trial。
- `repay_trial(amount)`：償還 daily→trial 債務，優先扣未用 daily，其餘記為 `deferred_daily_repayment`（下週 daily 配額扣回）；寫入 `repayments`。
- `rollover_week()`：重設週池並自新 daily 配額結清債務，寫入 `repayments`（`WEEKLY_DAILY_ALLOCATION` / `deferred`）。
- 超限：拋 `LafeRefusal`，`code=LAFE_QUOTA_EXCEEDED_429`，`http_status=429`、`retryable=false`、`resets_at="WEEK_WINDOW_RESET"`；**絕不靜默放行或部分扣款**。
- 請求數熔斷：`breaker_request_limit`（預設 12），同一 `workorder_id` 超過即 `LAFE_BREAKER_OPEN_429`（HTTP 429、`retryable=false`）；不同工單互不影響；手動 `reset_breaker()` 才重開。
- 所有拒絕對象：`LafeRefusal.envelope()` 固定六欄 `{code, phase, subject_ref, reason, evidence_ref, retryable}`（G0-03）；`to_dict()` 另附 `http_status`/`resets_at`。

### 2.3 `MeasureFour`

唯一允許四鍵：`CAR`、`spawn_load_fee`、`checker_handling_minutes`、`wall_hits`。

- 多任何一欄 → `LAFE_MEASURE_FOUR_EXTRA_FIELD`（HTTP 400，附 `extra_fields`）。
- 缺欄 → `LAFE_MEASURE_FOUR_MISSING_FIELD`；非數值、負值、NaN/Inf、bool、非整數 `wall_hits` → `LAFE_MEASURE_FOUR_VALUE_INVALID`。
- 物件不可變（`as_dict()` 回傳副本）；`CAR`/裝載費/處置分鐘/撞牆之外不設欄位、不別名合併。

### 2.4 升格／退場判定

`promotion_gate(metrics20)`：
- 條件：`n >= 20`、checker 攔真缺陷 `>= 3`、`CAR <= 1.15`、`checker_handling_minutes` 中位數 `<= 15`。
- 四條全達 → `status="PASS"`、`decision="PROMOTE"`、`promote=true`。
- 任何樣本不足、缺證據、未達 → `status="UNKNOWN"`、`promote=false`（**不記 PASS**，回傳 `missing`/`unmet`）。
- 輸入可為逐件 records（含四數 + 攔截數欄位）或摘要 mapping；僅四數而無攔截證據 → `UNKNOWN`。

`retirement_gate(two_gens)`：
- 需連續兩世代；每世代 `n >= 20` 且樣本足夠才判。
- 兩世代皆 `CAR > 1.15` 且攔截率 `< 3/20`（正規化每 20 件）→ `status="DOWNGRADE"`、`decision="SECOND_SEAT_TO_PAPER"`、`second_seat_mode_after="PAPER_ONLY"`、`second_seat_resident_after=0`、`irreversible=true`、`checker_retained=true`、`checker_required_for_irreversible=true`。
- 樣本不足或證據缺失 → `status="UNKNOWN"`、`downgrade=false`、`second_seat_mode_after="UNCHANGED"`（不降級、不記 PASS）。
- 樣本足夠但未同時觸發 → `status="KEEP"`；`checker_retained` 仍為 true。

## 3. 測試與證據

- 測試檔：`tests/test_lafe.py`（11 個測試；涵蓋 reserve 侵入拒、off-peak 限制、daily 借 trial 與償還、typed 429、breaker、四數多欄拒、第二席越權職務拒、第三席紙面不可派、常駐/自架服務預算、升退格 UNKNOWN 不記 PASS）。
- 執行（於 `gen1`，`PYTHONPATH=src`、`PYTHONDONTWRITEBYTECODE=1`）：
  `python -B -m pytest -o addopts= -p no:cacheprovider -q tests/test_lafe.py`
- 自檢證據：`evidence/lafe/selfcheck.json`（`TEST_ENV_ONLY`）與 `evidence/lafe/pytest.txt`。
- 本次結果：`tests/test_lafe.py` 11 passed；與 SPFR（8 測試）合跑 19 passed（0 failed）。

## 4. 明確未做（不在本薄核宣稱）

- 不建立任何常駐服務、不呼叫模型/供應商、不派真工單、不持有真 token/憑證。
- 不宣稱第一期實際常駐數已施工；`phase1_plan=3` 僅紙面規劃，實測仍以常駐白名單為準。
- 不自動把 `promotion_gate`/`retirement_gate` 結果寫入名冊或帳本；判定結果交主整合面消費。
