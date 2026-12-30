# Card18 九門證據欄回寫包（票57／CARD18，TEST_ENV_ONLY）

- **evidence column update != nine gates ready != assembly authorization**
- **all_gates_met=false; 0/9 met; 9 blockers remain.**
- 格證據更新 ≠ 九門齊備 ≠ 組裝授權：本檔只登錄本票在九門『證據欄』的證據與形狀；不改 BOARD 任何 bytes、不改九門定義、不重算 BOARD 門判準、不跑 BOARD harness、不組裝 SUNF、不宣稱 SUNF-VNMCE。
- 宣稱上限 `claim_ceiling=TEST_ENV_ONLY`；`declared_claim_ceiling=DESIGN_ONLY`；未組裝前只稱 `SWNF GENIE`。
- `writeback_only_owner_bytes_untouched=true`、`not_an_assembly_authorization=true`、`no_sunf_vnmce_claim=true`、`gate_definition_unchanged=true`。
- `met_gate_ids=[]`、`nine_gate_met_list=[]`、`met_count=0`、`blocker_count=9`、`all_gates_met=false`；9 門 `writeback_met` 全為 `false`，`writeback_status` 逐門等於 BOARD 現況（不宣稱 MET）。
- BOARD 現況（pack 編譯 2026-12-29T08:50:10Z，digest `sha256:13969bc06e95923486dfffb3277fc7bd2bb8a066043bb1ed9b8b3f7a24720382`）：166 仍 dry-run only／12 個 OPEN_HOLD 全開／G4 owner_acceptance=PENDING_OWNER／S3 未實際組裝／AMBP-2、AMBP-3 未發行／外部消費事件 0／五件逐件驗收全 false／最終組裝證據包不存在。
- 本票有落點的門：G18-02（G4 強錨重評，兩機制仍 DESIGN_ONLY、記帳 2/4）、G18-03（正式 166 逐件判定 harness；執行收據是否落盤見該門 new_evidence_refs／pending_evidence_refs）、G18-09（票內 second-seat／seal 屬製程證據，依 contract 非最終組裝證據）。
- 本票骨架新供件批次（skeleton/）屬供給側，不對應九門任何一道門檻，另列於 JSON 的 `ticket_evidence_not_mapped_to_gate_thresholds`，不改變任何一門狀態。
- 未移除任何仍成立的 blocker（每門 `blockers_removed=[]`；BOARD 的 9 列 gate 級 blocker、共 21 條 blocker 字串全數保留）。

## 九門一覽

| gate_id | 名稱 | board_status_origin | writeback_change | writeback_status | met |
|---|---|---|---|---|---|
| `G18-01` | S3 三軌對帳全格 | `NOT_MET_S3_ACTUAL_ASSEMBLY_NOT_EXECUTED` | `UNCHANGED` | `NOT_MET_S3_ACTUAL_ASSEMBLY_NOT_EXECUTED` | `false` |
| `G18-02` | G4 處置 | `NOT_MET_G4_OWNER_COUNTERSIGN_PENDING` | `EVIDENCE_ADDED_STATUS_UNCHANGED` | `NOT_MET_G4_OWNER_COUNTERSIGN_PENDING` | `false` |
| `G18-03` | 166 formal 實跑與 12 HOLD 處置 | `NOT_MET_DRYRUN_ONLY_12_HOLDS_OPEN` | `PARTIAL_UPGRADE_STILL_NOT_MET` | `NOT_MET_DRYRUN_ONLY_12_HOLDS_OPEN` | `false` |
| `G18-04` | AMBP-2 定版與 AMBP-3 驗收 | `NOT_MET_NOT_ISSUED` | `UNCHANGED` | `NOT_MET_NOT_ISSUED` | `false` |
| `G18-05` | 軌三消費閉環實跑 | `NOT_MET_NO_EXTERNAL_CONSUMER` | `UNCHANGED` | `NOT_MET_NO_EXTERNAL_CONSUMER` | `false` |
| `G18-06` | 雙升格 30 天重判 | `NOT_MET_30D_REJUDGE_PENDING` | `UNCHANGED` | `NOT_MET_30D_REJUDGE_PENDING` | `false` |
| `G18-07` | 鷹架拆除條件 | `NOT_MET_SCAFFOLD_STATE_RECEIPT_ABSENT` | `UNCHANGED` | `NOT_MET_SCAFFOLD_STATE_RECEIPT_ABSENT` | `false` |
| `G18-08` | 五件逐件過驗口徑 | `NOT_MET_FIVE_COMPONENT_ACCEPTANCE_PENDING` | `UNCHANGED` | `NOT_MET_FIVE_COMPONENT_ACCEPTANCE_PENDING` | `false` |
| `G18-09` | 第二席 blocking 0＋封存讀回還原＋宣稱措辭凍結 | `NOT_MET_FINAL_ASSEMBLY_EVIDENCE_ABSENT` | `UNCHANGED` | `NOT_MET_FINAL_ASSEMBLY_EVIDENCE_ABSENT` | `false` |

## 逐門證據欄

### G18-01 — S3 三軌對帳全格

- board_status_origin／writeback_status：`NOT_MET_S3_ACTUAL_ASSEMBLY_NOT_EXECUTED`（board_met_origin=false、writeback_met=false）
- writeback_change：`UNCHANGED` — UNCHANGED：new_evidence_refs 為空（本票對此門沒有已落盤證據可登錄）。
- new_evidence_refs：（無）
- pending_evidence_refs：（無）
- new_blockers：`S3_ACTUAL_ASSEMBLY_NOT_EXECUTED_OR_NOT_PASS`
- notes：BOARD 現況：S3-GRID-v2 20/20 資料列已分類、s3_readiness_pass=true，但 s3_assembly_executed=false、s3_actual_assembly_pass=false（s3_assembly_status=NOT_RUN_TRUE_GATE_CG19_OWNER_AUTHORIZATION）。本票新增了什麼：無——本票未執行 S3 實際組裝，也未提供 Track1/Track2/Track3 對帳新證據（本票宣稱上限 TEST_ENV_ONLY／declared DESIGN_ONLY，依 GOAL 不組裝 SUNF、不啟用 enforce）。為何門檻仍未達：readiness PASS 不等於 assembly PASS；BOARD 門檻要求 S3 實際組裝收據（s3_assembly_executed=true 且 s3_actual_assembly_pass=true）才算通過。故 blocker S3_ACTUAL_ASSEMBLY_NOT_EXECUTED_OR_NOT_PASS 全數保留，writeback_status 沿用 BOARD 現況，writeback_met=false。（本次寫回：new_evidence_refs=0 筆、pending_evidence_refs=0 筆、blockers_removed=0 筆；writeback_met=false。）

### G18-02 — G4 處置

- board_status_origin／writeback_status：`NOT_MET_G4_OWNER_COUNTERSIGN_PENDING`（board_met_origin=false、writeback_met=false）
- writeback_change：`EVIDENCE_ADDED_STATUS_UNCHANGED` — EVIDENCE_ADDED_STATUS_UNCHANGED：new_evidence_refs=4 筆已落盤並登錄，但沒有任何一筆能讓 BOARD 門檻前進一步，狀態沿用 BOARD 現況。
- new_evidence_refs：`g4/G4-CRITERIA-FREEZE.json`, `g4/G4-DISPOSITION-V5.json`, `g4/G4-EVIDENCE-PACKAGE.json`, `g4/G4-SECOND-SEAT-REVIEW.json`
- pending_evidence_refs：（無）
- new_blockers：`G4_OWNER_COUNTERSIGN_PENDING`
- notes：BOARD 現況：G4 分母 4、mechanisms_total=4、owner_acceptance=PENDING_OWNER、all_dual_promotion_allowed_any=false，blocker G4_OWNER_COUNTERSIGN_PENDING。本票新增了什麼：(1) g4/G4-CRITERIA-FREEZE.json 強錨判準凍結（先於搜尋落盤）；(2) g4/G4-EVIDENCE-PACKAGE.json 只重評 permit_interception 與 effect_reconciliation 兩機制（逐主張原件定位／逐字引文／版本雜湊／推導活動），另兩件 delegation_decay、evolution_eligibility 為 reference-only 不重判、不轉引為 implementation-proven；(3) g4/G4-DISPOSITION-V5.json 票內處置：兩機制皆維持 DESIGN_ONLY，記帳仍 2/4、分母 4 不縮、all_met=false、implementation_proven_count=0、runtime_consumption_allowed=false，無排除式全綠；(4) g4/G4-SECOND-SEAT-REVIEW.json：round1 駁回並列 8 個 blocking，round2 接受「下修為 DESIGN_ONLY」的處置（blocking_count=0、verdict_raw=ACCEPT_FINAL_DOWNGRADED_DISPOSITION；同模型 bounded、非跨家族獨立）。為何門檻仍未達：BOARD 門檻要求 G4 四機制 4/4 逐一取得強錨處置且 owner_acceptance 不再是 PENDING_OWNER；本票只重評兩件且兩件都沒有合格強錨，另外兩件 reference-only 不得算 implementation proof；票內 V5 未被 BOARD 採用（BOARD bytes 唯讀未改，BOARD 監看的是 Track2 目錄 G4-DISPOSITION-V4.json），Owner countersign 仍 PENDING_OWNER。故 blocker 保留、writeback_status 不宣稱 MET、writeback_met=false。（本次寫回：new_evidence_refs=4 筆、pending_evidence_refs=0 筆、blockers_removed=0 筆；writeback_met=false。）

### G18-03 — 166 formal 實跑與 12 HOLD 處置

- board_status_origin／writeback_status：`NOT_MET_DRYRUN_ONLY_12_HOLDS_OPEN`（board_met_origin=false、writeback_met=false）
- writeback_change：`PARTIAL_UPGRADE_STILL_NOT_MET` — PARTIAL_UPGRADE_STILL_NOT_MET：new_evidence_refs 命中本票門檻升級證據（acceptance/FORMAL-166-SUMMARY.json, acceptance/FORMAL-166-TRACEABILITY.tsv），但 BOARD 門檻仍未達、狀態不改。
- new_evidence_refs：`acceptance/DRYRUN-WATERMARK-SEPARATION.json`, `acceptance/FORMAL-166-SUMMARY.json`, `acceptance/FORMAL-166-TRACEABILITY.tsv`, `acceptance/OPEN-HOLD-DISPOSITIONS-V2.json`, `acceptance/run_formal_166.py`
- pending_evidence_refs：（無）
- new_blockers：`AC166_FORMAL_EXECUTION_RECEIPTS_NOT_COMPLETE`, `OPEN_HOLDS_NOT_DISPOSED_OR_OWNER_TYPED_CARRY_NOT_APPROVED`
- notes：BOARD 現況仍為 NOT_MET_DRYRUN_ONLY_12_HOLDS_OPEN：formal_receipts_file=null、formal_receipt_count=0、open_holds=12、closed_holds=0、owner_typed_carry_approved=false、分母凍結 166（applicable 35／not_in_scope 131）不變；DRYRUN-RECEIPTS.json 與 DRYRUN-166-WATERMARKED.jsonl 只是 dry-run 浮水印，不得引為正式驗收。本票新增了什麼：acceptance/run_formal_166.py 正式 166 逐件判定 harness（35 件先前適用條文做本地確定性檢查並留原始收據；131 件範圍外逐條列 HOLD 或 NOT_RUN，範圍外不計 PASS、無一件移出 166 分母；每列與舊 dry-run 浮水印分帳），以及其預定輸出 acceptance/FORMAL-166-SUMMARY.json、acceptance/FORMAL-166-TRACEABILITY.tsv、12 個 OPEN_HOLD 逐條處置 acceptance/OPEN-HOLD-DISPOSITIONS-V2.json、乾跑分帳 acceptance/DRYRUN-WATERMARK-SEPARATION.json（builder 執行時尚未落盤者只列 pending_evidence_refs，不計入 new_evidence_refs）。為何門檻仍未達：BOARD 門檻要求 (1) 166 件正式執行收據齊備且 all_passed=true（BOARD 監看清單路徑目前皆為 null／不存在），(2) 12 個 OPEN_HOLD 全部有 Owner 處置（closed）或 Owner 核准的 typed carry（含 trigger 與 deadline；目前 closed=0、owner_typed_carry_approved=false，OH-05 權利清冊／版本凍結仍是 Owner 門），(3) 適用分母 35／範圍外 131 不得縮動；且 Owner 接受仍為 PENDING_OWNER，本票票內 HOLD 處置草案未經 Owner 核准，BOARD 也未接受任何替代證據。故即使在票內正式跑完 166，兩個 blocker（正式收據未齊、HOLD 未處置）全數保留，writeback_status 沿用 BOARD 現況、不得宣稱 MET，writeback_met=false。（本次寫回：new_evidence_refs=5 筆、pending_evidence_refs=0 筆、blockers_removed=0 筆；acceptance/FORMAL-166-SUMMARY.json（本次寫回時已落盤）票內結果：PASS 35／FAIL 0／HOLD 117／NOT_RUN 14（合計 166、dryrun_reused=False、open_holds_total=12、open_holds_closed=0、open_holds_typed_triggers_recorded=12、owner_acceptance=PENDING_OWNER）；這是本票票內正式執行，不是 BOARD 監看路徑（Track2 house acceptance）的正式收據，也未經 Owner 接受，不得當 BOARD 已驗收或 HOLD 已關。writeback_met=false。）

### G18-04 — AMBP-2 定版與 AMBP-3 驗收

- board_status_origin／writeback_status：`NOT_MET_NOT_ISSUED`（board_met_origin=false、writeback_met=false）
- writeback_change：`UNCHANGED` — UNCHANGED：new_evidence_refs 為空（本票對此門沒有已落盤證據可登錄）。
- new_evidence_refs：（無）
- pending_evidence_refs：（無）
- new_blockers：`AMBP_2_NOT_ISSUED`, `AMBP_3_NOT_ISSUED_OR_NOT_ACCEPTED`, `AMBP_2_3_ASSEMBLY_EVIDENCE_RECEIPTS_ABSENT`
- notes：BOARD 現況：ambp_docs 為空（AMBP-2 未定版、AMBP-3 未發行／未驗收），blockers AMBP_2_NOT_ISSUED、AMBP_3_NOT_ISSUED_OR_NOT_ACCEPTED、AMBP_2_3_ASSEMBLY_EVIDENCE_RECEIPTS_ABSENT。本票新增了什麼：無——依本票 GOAL 明確不重編雙 AMBP、不重產 v3，也未產生 BOARD contract 指定的 assembly-evidence/AMBP-2-FINAL.json 與 assembly-evidence/AMBP-3-ACCEPTANCE.json。為何門檻仍未達：骨架新供件批次（skeleton/）不是 AMBP-2／AMBP-3 世代文件，不能替代；未定版、未驗收、無逐條款執行收據，門檻三條件全未達。blockers 全數保留、writeback_met=false。（本次寫回：new_evidence_refs=0 筆、pending_evidence_refs=0 筆、blockers_removed=0 筆；writeback_met=false。）

### G18-05 — 軌三消費閉環實跑

- board_status_origin／writeback_status：`NOT_MET_NO_EXTERNAL_CONSUMER`（board_met_origin=false、writeback_met=false）
- writeback_change：`UNCHANGED` — UNCHANGED：new_evidence_refs 為空（本票對此門沒有已落盤證據可登錄）。
- new_evidence_refs：（無）
- pending_evidence_refs：（無）
- new_blockers：`TRACK3_EXTERNAL_CONSUMER_EVENTS_ZERO`, `TRACK3_CONSUMER_CLOSED_LOOP_RECEIPT_ABSENT`
- notes：BOARD 現況：external_consumer_events=0、external_consumer_status=NOBODY_USING_BASELINE_YET，blockers TRACK3_EXTERNAL_CONSUMER_EVENTS_ZERO、TRACK3_CONSUMER_CLOSED_LOOP_RECEIPT_ABSENT。本票新增了什麼：無——本票沒有外部消費者實跑、沒有工作單派工、沒有 citation gate 結果、沒有帶分母的漂移計數、沒有讀回收據，也沒有『消費→缺陷→RCA→修補→回歸』閉環。本票 skeleton/ 的新 additive 供件批次（ADD5-ROUND2-24，24 件）與骨架多樣性／突變／洗牌／五欄對位／能力問題報告屬供給側（Track2 house 供件），不是外部消費事件，故不列為本門新證據，另列於 ticket_evidence_not_mapped_to_gate_thresholds；有供件不等於有人消費。為何門檻仍未達：BOARD 要求 external_consumer_events>0 且 assembly-evidence/TRACK3-CONSUMER-CLOSED-LOOP.json 具實際外部執行收據；NOBODY_USING_BASELINE_YET 不算閉環。blockers 全數保留、writeback_met=false。（本次寫回：new_evidence_refs=0 筆、pending_evidence_refs=0 筆、blockers_removed=0 筆；writeback_met=false。）

### G18-06 — 雙升格 30 天重判

- board_status_origin／writeback_status：`NOT_MET_30D_REJUDGE_PENDING`（board_met_origin=false、writeback_met=false）
- writeback_change：`UNCHANGED` — UNCHANGED：new_evidence_refs 為空（本票對此門沒有已落盤證據可登錄）。
- new_evidence_refs：（無）
- pending_evidence_refs：（無）
- new_blockers：`DUAL_PROMOTION_30D_REJUDGE_RECEIPT_PENDING`
- notes：BOARD 現況：label_state=REFERENCE_QUALIFIED_ACTIVE、expires_at_utc=2027-01-28T08:54:44.549663Z（BOARD pack 內較舊快照記的是 2027-01-28T08:32:07.117574Z，以現行 state baseline 為準）、expired_at_as_of=false、runtime_consumption_allowed=false，blocker DUAL_PROMOTION_30D_REJUDGE_RECEIPT_PENDING。本票新增了什麼：無——30 天重判期未到（到期日 2027-01-28），本票未跑重判、未雙升格 runtime、未變更 label state，也未產生 assembly-evidence/DUAL-PROMOTION-30D-REJUDGE.json。為何門檻仍未達：門檻要求 Owner 明確接受／執行雙升格後起算 30 天並在到期或觸發時重判，重判收據需 passed=true、fingerprint_matches=true、blocking_count=0；本票 G4 重評結果（兩機制維持 DESIGN_ONLY、2/4）不能被引用為雙升格前提，標籤三件套（qualified-reference＋TEST_ENV_ONLY＋non-runtime）為非 runtime。blocker 保留、writeback_met=false。（本次寫回：new_evidence_refs=0 筆、pending_evidence_refs=0 筆、blockers_removed=0 筆；writeback_met=false。）

### G18-07 — 鷹架拆除條件

- board_status_origin／writeback_status：`NOT_MET_SCAFFOLD_STATE_RECEIPT_ABSENT`（board_met_origin=false、writeback_met=false）
- writeback_change：`UNCHANGED` — UNCHANGED：new_evidence_refs 為空（本票對此門沒有已落盤證據可登錄）。
- new_evidence_refs：（無）
- pending_evidence_refs：（無）
- new_blockers：`SCAFFOLD_REMOVAL_STATE_RECEIPT_ABSENT_OR_INVALID`
- notes：BOARD 現況：conditions_frozen=true、coverage_complete_sources=true，但 scaffold_state_receipt_present=false、removal_triggered_now=null、maintenance_mode=null、sunf_initial_implementation_run=false，blocker SCAFFOLD_REMOVAL_STATE_RECEIPT_ABSENT_OR_INVALID。本票新增了什麼：無（就本門門檻而言）——本票未產生 BOARD contract 指定的 assembly-evidence/SCAFFOLD-REMOVAL-STATE.json，未觸發鷹架拆除，也未執行 SUNF 初始實作。本票 skeleton/ 新供件批次覆蓋 11/12 格、C11（P-D10）零新供件（見 skeleton/CAPABILITY-QUESTION-REPORT.json 與 skeleton/NEW-ADDITIVE-SUPPLY-MANIFEST.json），但這與 BOARD 門檻所述『11+1 coverage』是否同一口徑未經 BOARD 認定（UNVERIFIED），故不引用為拆除條件證據，也不宣稱骨架多樣性等於語意品質。為何門檻仍未達：缺可機檢的拆除狀態收據、SUNF 初始實作未跑、拆除未觸發。blocker 保留、writeback_met=false。（本次寫回：new_evidence_refs=0 筆、pending_evidence_refs=0 筆、blockers_removed=0 筆；writeback_met=false。）

### G18-08 — 五件逐件過驗口徑

- board_status_origin／writeback_status：`NOT_MET_FIVE_COMPONENT_ACCEPTANCE_PENDING`（board_met_origin=false、writeback_met=false）
- writeback_change：`UNCHANGED` — UNCHANGED：new_evidence_refs 為空（本票對此門沒有已落盤證據可登錄）。
- new_evidence_refs：（無）
- pending_evidence_refs：（無）
- new_blockers：`PAVE_FORMAL_ACCEPTANCE_MISSING`, `IOEL_FORMAL_ACCEPTANCE_MISSING`, `CAME_FORMAL_ACCEPTANCE_MISSING`, `SPFR_FORMAL_ACCEPTANCE_MISSING`, `LAFE_FORMAL_ACCEPTANCE_MISSING`
- notes：BOARD 現況：五件 PAVE／IOEL／CAME／SPFR／LAFE 的 accepted 全為 false，五個 blocker 全在。本票新增了什麼：無——本票未產生任何逐件驗收收據（BOARD contract 指定的 assembly-evidence/component-acceptance/{PAVE,IOEL,CAME,SPFR,LAFE}.json 皆不存在）。為何門檻仍未達：門檻要求五件各自獨立達到自己的驗收口徑並附實際收據，不得以彙總平均、也不得以某一元件過關代替另一元件；本票的 G4 重評、正式 166 harness、骨架供件批次都不是元件驗收收據。五個 blocker 全數保留、writeback_met=false。（本次寫回：new_evidence_refs=0 筆、pending_evidence_refs=0 筆、blockers_removed=0 筆；writeback_met=false。）

### G18-09 — 第二席 blocking 0＋封存讀回還原＋宣稱措辭凍結

- board_status_origin／writeback_status：`NOT_MET_FINAL_ASSEMBLY_EVIDENCE_ABSENT`（board_met_origin=false、writeback_met=false）
- writeback_change：`UNCHANGED` — UNCHANGED：new_evidence_refs 為空（本票對此門沒有已落盤證據可登錄）；pending_evidence_refs=2 筆尚未落盤、依規則不計入。
- new_evidence_refs：（無）
- pending_evidence_refs：`seal/SEAL-RECEIPT.json`, `second-seat/FINAL-VERDICT.json`
- new_blockers：`FINAL_ASSEMBLY_SUBJECT_DIGEST_MISSING`, `FINAL_SECOND_SEAT_BLOCKING_NOT_0_OR_UNBOUND`, `FINAL_SEAL_READBACK_NOT_OK_OR_UNBOUND`, `FINAL_RESTORE_DRILL_NOT_OK_OR_UNBOUND`, `FINAL_CLAIM_WORDING_FREEZE_CHECK_NOT_OK_OR_UNBOUND`
- notes：BOARD 現況：final_subject_digest=null、assembly-evidence/ 最終組裝證據包不存在，claim_wording_manifest_sha256 已釘為 f43fabd0b578625187634813a13b34534dc9b667f03b8fb525c91fc96a09ccb6（與 BOARD definition/CLAIM-WORDING-FREEZE.json 檔 sha256 相符）；BOARD 於本門 current_observed.note 明定：『本票自身的 second-seat review 與 seal 不是最終組裝證據包的替代品』。本票新增了什麼：second-seat/FINAL-VERDICT.json 與 seal/SEAL-RECEIPT.json 屬票內製程證據（審的是本票交付物，不是 assembly-evidence/SUBJECT.json 所指的最終組裝主體），且 builder 執行時若尚未落盤只列 pending_evidence_refs、不計入 new_evidence_refs。為何門檻仍未達：gates/ASSEMBLY-EVIDENCE-CONTRACT.json 要求 designated root assembly-evidence/ 下的 SUBJECT.json（含 subject_digest）、SECOND-SEAT-REVIEW.json（PASS/ACCEPT、blocking_count=0、reviewed_subject_digest 綁 SUBJECT）、SEAL-READBACK.json（readback_ok=true 且綁 subject_digest）、RESTORE-DRILL.json（restore_ok=true 且綁 subject_digest）、CLAIM-WORDING-CHECK.json（ok=true、forbidden_hits=[]）；這些都不存在，票內 second-seat／seal 依 contract 明文不能替代。五個 FINAL_* blocker 全數保留、writeback_status 沿用 BOARD 現況、writeback_met=false。（本次寫回：new_evidence_refs=0 筆、pending_evidence_refs=2 筆、blockers_removed=0 筆；writeback_met=false。）

## 待落盤 pending_refs（不計入 new_evidence_refs）

- `seal/SEAL-RECEIPT.json`
- `second-seat/FINAL-VERDICT.json`

## 機器副本

- `CARD18-NINE-GATE-EVIDENCE-WRITEBACK.json`
- schema：`TICKET57-CARD18-NINE-GATE-EVIDENCE-WRITEBACK/1`
- generated_at_utc：`2026-12-29T08:50:10Z`（deterministic anchor = BOARD CARD18-PROPOSAL-PACK-CURRENT.json compiled_at_utc (the JSON document this writeback is keyed to). The builder never reads the wall clock, so reruns on identical inputs are byte-identical.）
- digest：`sha256:3e39e8d8d29c7b31caf8d666329cc6ba32b25f827b7ba9a8ce2cb2942936cbcd`
- 重算方式：載入 JSON → 移除鍵 `digest` → 以 `json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':'))` 取 UTF-8 bytes 之 sha256，前綴 `sha256:`。
