# Card18 watcher 觸發事件清單（確定性查核，票57，TEST_ENV_ONLY）

- 對象：BOARD `W-CARD18-PROPOSAL-DAILY`（`harness/monitor.py --watcher W-CARD18-PROPOSAL-DAILY` → `harness/card18_proposal.py`）。本檔只讀 BOARD，不寫 BOARD、不執行 BOARD harness。
- ledger 有 11 條 policy `trigger_rules`（T18-*），與 `harness/card18_proposal.py` 的 `POLICY_TRIGGER_IDS_SUPPORTED` 集合 11/11 完全一致（`True`）。
- 另有 2 條操作型 trigger：`T18-INITIAL_BASELINE`（無 baseline 時）、`T18-FORCED_TEST`（force 時）；兩者都不在 `POLICY_TRIGGER_IDS_SUPPORTED`。
- **watcher does not accept external event JSON（不接受外部事件 JSON）**：`detect_triggers()` 每次都 `base=_read(BASELINE)` 後即時重算 `cur=trigger_baseline()`，再 `compare_trigger_baselines(base, cur, now)`；`run_watch()` 只吃 `as_of`、`force`。手寫 event JSON 無效，唯一有效途徑是改動 baseline 所指真實檔案（或跨過日期門檻）。
- **CARD5 對照組不是證據**：`CARD5-GUARDRAIL-BINDING-2026-12-29` 的 scheduled wrapper 只呼叫 CARD5 `watcher_runner.py`，只寫 `CARD5_WATCHER_HEARTBEAT`（kind=`CARD5_WATCHER_HEARTBEAT/1`），對 BOARD 呈請包僅唯讀 sha256，不呼叫 `detect_triggers`／`run_watch`；BOARD registry 的 `first_scheduled_heartbeat_observed=false`。
- 現行 `state/card18-trigger-baseline.json` 為 13 keys；BOARD pack 內 `baseline_snapshot` 是較舊的 12 keys 快照（缺 `formal_166_state`），在 4 個共用 key 上與現行 baseline 不同，不得當現行 baseline。

## 11 條 policy trigger（ledger 順序，condition 逐字）

| # | trigger_id | condition（ledger 逐字） | baseline 對應 | 日期門檻 | detail（harness） |
|---|---|---|---|---|---|
| 1 | `T18-DUAL-30D` | dual promotion 30-day re-evaluation due/reached (approx. 2027-01-28; exact expiry from LABEL-STATE expires_at_utc) or label state change | `label_state.expires_at_utc` | label_state.expires_at_utc (fallback DUAL_30D_FALLBACK=2027-01-28T07:43:00Z) | `dual-promotion expiry ` / ` reached` |
| 2 | `T18-G4` | G4 disposition/status changes (digest change or all_met/countersign change) | `g4.sha256` | — | `G4 disposition changed` |
| 3 | `T18-166` | 166 formal state or 12 HOLD disposition changes | `open_holds.sha256`, `formal_166_state` | — | `166/HOLD summary changed` / `166 formal/traceability state changed` |
| 4 | `T18-AMBP` | AMBP-2/AMBP-3 issuance/acceptance state changes | `ambp_docs` | — | `AMBP-2/3 document set changed` |
| 5 | `T18-DEFERRAL-EXPIRY` | deferral 2027-01-15 expiry/renewal/closure | `deferral` | DEFERRAL_DUE=2027-01-15T23:59:59+08:00 (Asia/Taipei 2027-01-15 23:59:59) | `deferral disposition changed (expiry/renewal/closure)` / `deferral 2027-01-15 deadline reached` |
| 6 | `T18-FULL-ENFORCE` | Card5 / canary full-enforce activation state changes | `card5_full_enforce_enabled` | — | `full enforce activated` |
| 7 | `T18-LABEL-STATE` | 127 supply tri-label state/fingerprint changes or 30-day expiry | `label_state.sha256` | — | `label state file changed` |
| 8 | `T18-OWNER-DUAL-DECISION` | Owner accepts/rejects/amends the dual-promotion request, or promotion is actually applied | `request_package`, `owner_dual_decision` | — | `dual-promotion request package changed` / `Owner dual-promotion decision/acceptance state changed` |
| 9 | `T18-TRACK3-CONSUMER-OR-MANIFEST` | first real external consumer event for baseline-v1.1, baseline/supply manifest digest change, or Track3 governance batch | `track3_consumer_manifest` | — | `Track3 consumer/baseline/supply manifest evidence changed` |
| 10 | `T18-SOAK-OR-SCAFFOLD` | soak 72h completes/fails, scaffold removal condition is met/changes, or residual deadline arrives | `soak_scaffold` | — | `soak/scaffold/S3 state changed` |
| 11 | `T18-REVIEW-OR-SEAL-MISMATCH` | new second-seat blocking finding, seal/readback/restore mismatch, or audit resolution change | `review_seal_mismatch.signature` | — | `review/seal mismatch signature changed` |

## 操作型 trigger

- `T18-INITIAL_BASELINE`（kind=OPERATIONAL、in_policy_trigger_ids_supported=false）
  - 何時發：detect_triggers() 讀 state/card18-trigger-baseline.json 得 None（檔案不存在）時，append {'trigger_id':'T18-INITIAL_BASELINE','detail':'first baseline capture'} 後立即 return，此次不執行 compare_trigger_baselines（若同時 force=True，T18-FORCED_TEST 會排在其前）。
  - detail 字串：`first baseline capture`（harness 內存在：True）
  - run_watch 效果：baseline 為 None 時：寫入新 baseline、build_proposal(triggers=[])、回傳 action=INITIAL_BASELINE_ONLY；『不』append state/card18-trigger-events.jsonl，proposal state 的 last_triggers=[]、pack 的 triggered=false。
- `T18-FORCED_TEST`（kind=OPERATIONAL、in_policy_trigger_ids_supported=false）
  - 何時發：detect_triggers(force=True) 先 append {'trigger_id':'T18-FORCED_TEST','detail':'forced test trigger'}，再照常執行 compare_trigger_baselines；card18_proposal.py 的 --force-trigger（run_watch 路徑，含 --watch）與 monitor.py --watcher W-CARD18-PROPOSAL-DAILY --force-trigger 都走這條。CLI 的 --build --force-trigger 則直接合成 {'trigger_id':'T18-FORCED_TEST','detail':'operator forced build'} 進 build_proposal。
  - detail 字串：`forced test trigger`, `operator forced build`（harness 內存在：True）
  - run_watch 效果：T18-FORCED_TEST 不在排除名單（只有 T18-INITIAL_BASELINE 被排除），故被視為 meaningful：重編呈請包、append trigger-events 一行、刷新 baseline，回傳 action=RECOMPILED_ON_TRIGGER。

## 事件形狀

- trigger 元素：`{"trigger_id": str, "detail": str}`
- `state/card18-trigger-events.jsonl` 追加行：`{"at_utc": str, "triggers": [{"trigger_id", "detail"}], "recompiled": true, "pack_digest": str}`（僅 `run_watch()` 在 meaningful 觸發時 append；目前該檔存在=False）
- heartbeat `checks.watch`：`{"action": "NO_TRIGGER|RECOMPILED_ON_TRIGGER|INITIAL_BASELINE_ONLY", "triggers": [...], "pack_digest": str|null}`（本次觀測：action=`NO_TRIGGER`、triggers=`[]`）
- `state/card18-proposal-state.json` 的 `last_triggers`：`list[str]`（本次觀測：`[]`）
- 呈請包 `triggers_this_compile`：`list[{"trigger_id","detail"}]` + `triggered: bool`（本次觀測：`[]`、triggered=`False`）

## baseline 快照摘要（現行 13 keys vs pack 較舊 12-key 快照）

- 現行 `state/card18-trigger-baseline.json`：13 keys、sha256 `7cfdfff1de77e18be1985bee2771fcc28afaf26d1a2478a03de720d92dae3bce`（與釘定的 13 keys 相符=True）
- pack `baseline_snapshot`（compiled_at_utc `2026-12-29T08:50:10Z`）：12 keys、缺 `['formal_166_state']`、共用 key 差異 `['label_state', 'owner_dual_decision', 'review_seal_mismatch', 'soak_scaffold']`
- 判定：BOARD pack 的 baseline_snapshot 是 2026-12-29T08:50:10Z 編譯當時的快照（12 keys，缺 ['formal_166_state']），在共用 key 上與現行 state/card18-trigger-baseline.json（13 keys）有 4 個不同：['label_state', 'owner_dual_decision', 'review_seal_mismatch', 'soak_scaffold']。pack 快照較舊，不得當作現行 baseline 或用來宣稱後續沒有觸發；以 state baseline 為準。
- `compare_trigger_baselines` 未比較的 baseline key：`['card5_effective_state']`
- 實況重算比對：`NOT_EVALUATED_BY_THIS_BUILDER`（本 builder 不執行 BOARD harness）

## CARD5 scheduled wrapper 區分

- `is_board_card18_trigger_recompile_watcher=false`、`is_evidence_of_board_recompile=false`、`first_scheduled_heartbeat_observed=false`（BOARD registry 綁定）、`board_registry_binding_first_scheduled_heartbeat_observed=False`
- BOARD monitoring/MONITOR-REGISTRY.json 對 W-CARD18-PROPOSAL-DAILY 的 scheduler_binding first_scheduled_heartbeat_observed=false（binding_note：automation ID registered; manual runner heartbeat verified; first scheduled tick still pending）；BOARD 自家心跳最新一筆 trigger_source=manual。CARD5 對照心跳的 trigger_source=scheduled 不能回填成 BOARD watcher 已由排程觸發的證據。
- 參考檔 `C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\SWNF_Workspace\CARD5-GUARDRAIL-BINDING-2026-12-29\harness\watcher_runner.py`（sha256 `05361cb07b8e0826d656425ea2ebb0bd70d29c614d58b62a997f54cb14f4919f`）
  - run_card18(as_of, trigger_source, scheduler_task) 只讀 BOARD gates/CARD18-PROPOSAL-PACK-CURRENT.json 的 sha256（card18_pack_sha256）作為唯讀檢查
  - 寫出的心跳 kind 為 CARD5_WATCHER_HEARTBEAT/1，落到 CARD5-GUARDRAIL-BINDING-2026-12-29/monitoring/heartbeats/W-CARD18-PROPOSAL-DAILY.jsonl 與 .latest.json
  - 不 import、不呼叫 BOARD 的 card18_proposal（無 detect_triggers／compare_trigger_baselines／run_watch／build_proposal）
- 參考檔 `C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\SWNF_Workspace\CARD5-GUARDRAIL-BINDING-2026-12-29\monitoring\scheduled-wrappers\run-W-CARD18-PROPOSAL-DAILY.ps1`（sha256 `48933609534f529d4677b5cdf4851dc6ed643bd06cbfe08b84e16b07c307f524`）
  - 設定環境變數 SWNF_SCHEDULER_TASK=SWNF-CARD5-W-CARD18-PROPOSAL-DAILY 後呼叫 CARD5 watcher_runner.py --watcher W-CARD18-PROPOSAL-DAILY --trigger-source scheduled
  - stdout/stderr 只導向 CARD5 自己的 state/scheduler-runs 日誌
  - 呼叫的是 CARD5 watcher_runner.py，不是 BOARD harness/monitor.py
- 參考檔 `C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\SWNF_Workspace\CARD5-GUARDRAIL-BINDING-2026-12-29\monitoring\heartbeats\W-CARD18-PROPOSAL-DAILY.latest.json`（sha256 `e81a50d177779766c7deab9e97679f7ba8c0cbc893f21ef90d1e51b810da68e6`）
  - 觀測：kind=`CARD5_WATCHER_HEARTBEAT`、trigger_source=`scheduled`、scheduler_task=`SWNF-CARD5-W-CARD18-PROPOSAL-DAILY`、has_checks_watch=`False`、has_triggers=`False`

## 陷阱與 BOARD 現況差異

- BOARD pack 內 baseline_snapshot 只有 12 keys 且較舊（缺 formal_166_state），在 label_state、owner_dual_decision、review_seal_mismatch、soak_scaffold 四鍵與現行 13-key state baseline 不同；快照仍記著舊的 FAIL_CLOSED_RECEIPT_PRESENT mismatch，現行 baseline mismatches 已為空。
- baseline 的 card5_effective_state 不被 compare_trigger_baselines 比較；T18-FULL-ENFORCE 只偵測 card5_full_enforce_enabled 的 False→True 單向轉移，降回 false 不觸發。
- T18-DUAL-30D 只由日期門檻發射；label 檔 sha256 變更發的是 T18-LABEL-STATE，與 ledger condition 的字面描述（'or label state change'）對應到不同 trigger_id。
- T18-166 與 T18-OWNER-DUAL-DECISION 各由兩個比較餵同一個 trigger_id，dedupe 後 detail 只保留先命中的那一句。
- 兩個日期門檻（2027-01-15T23:59:59+08:00、label_state.expires_at_utc）到期後，baseline 刷新無法阻止重複觸發：到期後每次執行都會重編並 append 一行事件。
- T18-INITIAL_BASELINE 與 T18-FORCED_TEST 不在 POLICY_TRIGGER_IDS_SUPPORTED（該集合固定 11 條），且 T18-INITIAL_BASELINE 觸發時不 append state/card18-trigger-events.jsonl。
- BOARD state/card18-trigger-events.jsonl 目前不存在（歷次執行皆 NO_TRIGGER）；BOARD 最新心跳 trigger_source=manual。
- BOARD MONITOR-REGISTRY 對 W-CARD18-PROPOSAL-DAILY 的 scheduler_binding：name 為 'BOARD W-CARD18-EXPIRY-DAILY'（與 watcher_name 'Board Card18 Proposal Trigger Watcher' 不一致），automation_id 與 W-EXPIRY-DAILY 的 scheduler_binding 相同，first_scheduled_heartbeat_observed=false；此綁定是否確實指向 Card18 trigger watcher 屬 UNVERIFIED（registry 內部命名與 ID 重複）。
- CARD5-GUARDRAIL-BINDING 的 run-W-CARD18-PROPOSAL-DAILY.ps1 → watcher_runner.py 只寫 CARD5_WATCHER_HEARTBEAT（kind=CARD5_WATCHER_HEARTBEAT/1），對 BOARD 呈請包只做唯讀 sha256 讀取，不呼叫 detect_triggers/run_watch；其 trigger_source=scheduled 不能當作 BOARD Card18 watcher 已排程觸發或已重編的證據。

## 機器副本

- `WATCHER-TRIGGER-EVENTS.json`
- schema：`TICKET57-CARD18-WATCHER-TRIGGER-EVENTS/1`
- generated_at_utc：`2026-12-29T08:50:10Z`（deterministic anchor = BOARD CARD18-PROPOSAL-PACK-CURRENT.json compiled_at_utc (the JSON document this writeback is keyed to). The builder never reads the wall clock, so reruns on identical inputs are byte-identical.）
- digest：`sha256:f857b571256282ce34ffef75b291acb1572c19c12e33d38c3632c1a23a290ffe`
- 重算方式：載入 JSON → 移除鍵 `digest` → canonical JSON（`sort_keys=True, separators=(',', ':'), ensure_ascii=False`）→ sha256 hex → 前綴 `sha256:`。
