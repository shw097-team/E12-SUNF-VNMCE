# G0-E 紙面全鏈演練（FIXTURE_ONLY / PAPER_ONLY）

> 性質：**FIXTURE_ONLY / PAPER_ONLY**。所有人物、會議、名牌、模型家族標籤、digest 對象、事件與帳本投影均為合成 fixture；不碰真實資料、不產生真檔、不連網、不呼叫真實工具或引擎、不簽真憑證、不派真工、不寫正式帳本。  
> 範圍：Gen0 `G0-07` 紙面全鏈貫穿演練；只寫本 lane `lanes/G0-E/`。  
> P0 邊界：本 fixture 假設 AES P0 仍 `ACTIVE_NOT_CLOSED`，故正式帳本權威、enforce、真派工全部 fail-closed。  
> 帳本標記：`PAPER_LEDGER_PROJECTION_ONLY`、`NO_FORMAL_LEDGER_EFFECT`。

## 0. 先講白話

Owner 只說一句：「把這份虛構會議紀錄整理成一頁白話摘要。」

紙面流程把這句話凍結成 PAVE 意圖卡，接著向 CAME 要一份記憶 manifest（只當資訊、不當權限），做共同可行見證與 checklist，過表格＋CEL 兩個 paper 攔截點，拿到一張**未簽名、只到 paper draft 範圍**的衰減 lease，再由 IOEL L2 開一張最小拓撲工單給 LAFE：**1 個 Maker**施工，**Checker 是另一個 actor**，**Acceptor 又是另一個 actor**。

Maker 只產出一段 inline 紙面草稿，不寫檔、不寫正式帳本。Checker 抓到一個 `FIX`（把「五人同意、一人保留」誤寫成「全體一致同意」），所以流程不直接算完成，而是回修、重驗；另外三個 findings 分別走 `ACCEPT`、`NOT_WORTH_IT`、`FALSE_ALARM`。重驗通過後，PAVE/ Acceptor 只做 `TASK_DONE → ERC` 的**紙面投影**：`RELEASE` 與 `EVOLUTION_ACCEPTED` 都仍是 false，且明確標 `NO_FORMAL_LEDGER_EFFECT`。

SPFR 只把結果投影到總管右欄：`needs_you` 只有「接受／拒絕」兩個按鈕；Owner 接受或拒絕都只是紙面事件，不改真相；紙面模擬刪掉 SPFR 也無損。另有一張 synthetic E12 候選包走 4+1 GATE 分支：全 PASS→+1 PASS、G4 無錨點未降級退回、G4 無錨點已降級仍可進 +1、+1 FAIL 回解碼軌 RCA。

---

## 1. 0 外部效果與 P0 邊界

| 項目 | 本演練宣告 | 說明 |
|---|---:|---|
| 真實檔案寫入（lane 外） | 0 | 只寫 `lanes/G0-E/` 內交付物；鏈內草稿是 JSON inline 字串 |
| 網路呼叫 | 0 | 無 HTTP、無套件安裝、無外部查詢 |
| 真實工具／引擎呼叫 | 0 | CEL 只做 paper truth-table trace；不執行 CEL/OPA/求解器 |
| 正式 ledger 寫入 | 0 | 只有 `PAPER_LEDGER_PROJECTION_ONLY` 紙面事件 |
| 憑證／真簽章 | 0 | lease 的 `signed=false`、無 token、無私鑰、無 credential |
| 真派工 | 0 | IOEL L2 工單只是 paper order |
| 真 E12 執行 | 0 | 4+1 候選包是 `SYNTH-E12-CAND-0001`，`real_e12=false` |
| P0 狀態 | `ACTIVE_NOT_CLOSED`（fixture assumption） | 不宣稱 P0 已結案；不宣稱正式入帳 |

機器可讀 0-effect 宣告在 `fixtures/fullchain_positive.json` 的 `zero_effect`、`effect_flags`、`p0_boundary`；演練實際驗證由 `validate_paper_drill.py` 檢查。

---

## 2. 九段全鏈總表

| 段 | 名稱 | 主要產物 | 角色分離重點 | 紙面決策／拒絕碼 | 證據位置 |
|---|---|---|---|---|---|
| S1 | Owner 一句話意圖 | 虛構會議紀錄 `FICT-MEETING-001`＋原話 | Owner 只給意圖 | `INTENT_CAPTURED_SYNTHETIC` | `segments.S1` |
| S2 | PAVE 意圖卡＋白話 readback | `IC-G0E-001`：verbatim/hash/scope/acceptance/budget/upgrade/assumptions | Owner 只確認成品，不答工程題 | `INTENT_CARD_FROZEN` | `segments.S2` |
| S3 | CAME 記憶 manifest | `CMM-G0E-001`：3 筆虛構 ref、as-of、TTL、digest、write gate | CAME 不派工、不判完成；記憶≠權限 | `MEMORY_MANIFEST_BOUND_INFORMATION_ONLY` | `segments.S3` |
| S4 | PAVE 共同可行見證 | `DR-G0E-001`：single joint witness、字典序標準、checklist、typed refusal path | 無權重最佳化、無求解器 | `WITNESS_FEASIBLE_NO_WEIGHTED_OPTIMIZATION` | `segments.S4` |
| S5 | 表格＋CEL 兩攔截點 | P-001..P-006、CEL-001..004、IP-1 派工邊／IP-2 記憶邊界、未涵蓋與 NO_DEAL 分支 | 錯誤即拒絕、fail-closed | `POLICY_TABLE_CEL_PAPER_CHECKED_FAIL_CLOSED` | `segments.S5` |
| S6 | 衰減 lease／Grant／IOEL L2 | 三維衰減、Grant 五路交集、`WO-G0E-001` | 1 Maker；Checker/Acceptor 另人 | `LEASE_ATTENUATED_AND_GRANT_ALLOWED_PAPER_ONLY` | `segments.S6` |
| S7 | LAFE Maker 草稿＋Checker | 221 字紙面草稿、findings 四分法、FIX 回修重驗 | Maker≠Checker；different-family 只是 fixture 標籤 | `CHECKER_REVIEWED_AND_FIX_RECHECKED` | `segments.S7` |
| S8 | ERC 四態紙面投影 | `TASK_DONE→ERC`；`RELEASE=false`、`EVOLUTION_ACCEPTED=false` | Acceptor 執行語意投影，不改正式帳本 | `ERC_PAPER_PROJECTION_ONLY` | `segments.S8` |
| S9 | SPFR 投影＋Owner 事件 | 右欄 needs_you/running/done、接受／拒絕紙面事件、刪 SPFR 模擬 | SPFR 零權限；Owner 只 accept/reject | `SPFR_READONLY_PROJECTION_RECORDED` | `segments.S9` |

---

## 3. 逐段說明

### S1 — Owner 一句話意圖（fixture）

- 原話：`把這份虛構會議紀錄整理成一頁白話摘要。`
- 虛構輸入：`北極星讀書會 2026-12-20 虛構例會紀錄`，六位虛構成員（甲、乙、丙、丁、戊、己）。
- 內容包含：兩項虛構決議（共讀《紙燈塔》；下次例會改 2027-01-10 下午，五人同意、一人保留）、三項虛構待辦（乙、丙、丁）、明示不邀外部來賓／不公開發表／不寄送通知。
- `FICT-MEETING-001` 標 `not_real=true`、`classification=FICTIONAL_SYNTHETIC`；內容 digest 由 validator 重算核對。

### S2 — PAVE 意圖卡＋白話 readback

`INTENT_CARD/1-PAPER` 必要欄位：

| 欄位 | 值 |
|---|---|
| `intent_verbatim` | `把這份虛構會議紀錄整理成一頁白話摘要。` |
| `intent_hash` | `sha256:ec3a73490cb553315aebdfb3145128d9f9f3c33eea084bfa786ebb105ac55b54`（UTF-8 verbatim） |
| `scope` | 只准讀 fixture、產一頁白話摘要草稿、紙面呈現；禁止寄送／發布／真檔／改原稿／網路／真派工／正式帳本 |
| `acceptance_definition` | 6 條 frozen criteria：≤450 字、白話不捏造、含 2 決議 3 待辦、如實寫五同意一保留、含 `SYNTHETIC_DRAFT_ONLY`、無外部寄送／真檔；分母=6 |
| `budget` | paper 100 單位、Maker 席上限 1、Checker 呼叫上限 2；`real_cost=0`、`real_spend=0` |
| `upgrade_condition` | 本 fixture 不升級：`release_allowed=false`、`evolution_allowed=false`；遇 FIX→回修重驗；例外只走五類封閉集合 |
| `assumptions` | A1 輸入完整且虛構；A2 模型家族只是 fixture 標籤；A3 不假設 P0 結案或可真發布 |
| `defaults_filled_by_system` | 輸出形式、450 字頁限、paper 100 單位、real cost 0；另有零裁決預設（見下） |
| `ambiguity_check` / `agreed` / `status` | `ambiguous=false`、缺欄 `[]`、`FROZEN`、`agreed=true` |

白話 readback：

- **將做什麼**：讀虛構會議紀錄；整理一頁白話草稿；如實標五人同意、一人保留；只以紙面文字呈現。
- **不做什麼**：不寄出、不發布、不通知；不寫真實檔案、不改原稿；不連網、不呼叫真實工具或引擎、不簽真憑證；不寫正式帳本、不真派工。
- **替你決定了什麼**：一頁白話草稿、不寄送、先檢查遇缺再回修重驗、paper 100 單位／真實花費 0。
- **失敗長怎樣**：意圖含糊→不凍結卡；未涵蓋動作→DENY＋paper 記帳；記憶 stale／未驗收→不共享不授權；Checker 發現需修→先修再驗，不直接完成。
- **Owner 只剩**：最後接受或拒絕成品，不回答工程選項。

### S3 — CAME 記憶 manifest（資訊不是 permission）

`CMM-G0E-001`，manifest `as_of=2026-12-28T00:00:00+08:00`，digest `sha256:9bb3cfe754a175eeae5f2620d35a31afb5c2fcf21794abf96f75d2c2663210aa`（canonical JSON of refs）。

| ref | 層 | source as-of | TTL | stale | 驗收／共享狀態 | 本次 used | 寫共享 | permission effect |
|---|---|---|---:|---|---|---|---|---|
| `MEM-FICT-STYLE-001` | PINNED | 2026-12-20 | 30 天 | false | ACCEPTED_FOR_FIXTURE_ONLY，可共享 | 是（support_set） | 否 | `NONE_INFORMATION_ONLY` |
| `MEM-FICT-LESSON-002` | ARCHIVE | 2026-12-19 | 30 天 | false | UNACCEPTED_DO_NOT_SHARE | 否 | 否 | `NONE_INFORMATION_ONLY` |
| `MEM-FICT-OLD-003` | ARCHIVE | 2026-11-01 | 14 天 | **true** | UNACCEPTED_STALE_ARCHIVE_ONLY | 否 | 否 | `NONE_INFORMATION_ONLY` |

規則：`memory_is_information_not_permission=true`、`memory_grants_permission=false`；每筆 ref 都有 `source_type`、`source_as_of`、`ttl_days`、`content_digest`、驗收狀態。`write_gate`：`shared_write_allowed=false`、`shared_write_performed=false`、`unaccepted_written_to_shared=0`；未驗收寫回只允許封存、30 天到期。manifest 一變更，見證即失效（witness binding）。

### S4 — PAVE 共同可行見證／checklist

- `witness_type = SINGLE_JOINT_WITNESS_NOT_CONJUNCTION_OF_SEPARATE_PASSES`；支援集只有 `MEM-FICT-STYLE-001`。
- `witness_digest = sha256:e08d4ab9f9708be5c73ecf50ae0673667c9bdbfc6e139834daa0b87e51e28700`，同時綁 intent hash、manifest digest、snapshot、support_set、margins、status。
- 字典序標準（rank 1→5，全 `weighted=false`）：硬約束無外部效果 → 目標驗收完整 → 觀察證據覆蓋 → 單一 snapshot provenance → paper 預算餘裕。
- 四 margins：goal=1、observation=1、continuity=1、budget=60；全部 ≥0；satisfaction threshold met。
- 候選 C1（一頁紙本草稿）selected；候選 C2（對外寄送）不 feasible，`PAVE_POLICY_UNCOVERED_ACTION`。
- 不含權重最佳化：`weighted_optimization_used=false`、`weights=null`、`solver_called=false`、`method=CHECKLIST_AND_LEXICOGRAPHIC`。
- typed refusal path 已登記：`PAVE_INTENT_AMBIGUOUS`、`PAVE_NO_DEAL_INFEASIBLE`、`PAVE_POLICY_UNCOVERED_ACTION`、`CAME_MEMORY_UNACCEPTED_SHARED_BLOCK`、`PAVE_LEASE_AMPLIFICATION_DENIED`、`LAFE_CHECKER_FIX_REQUIRED`；均 `owner_escalation=false`。

### S5 — 表格＋CEL 兩攔截點（paper only）

Policy table（摘要）：

| rule | 條件（paper） | 決策 | reason code |
|---|---|---|---|
| P-001 | paper summarize、scope 無外部、witness DEAL、manifest bound、lease 有效 | ALLOW | `POLICY_ALLOW_PAPER_SUMMARY_DRAFT` |
| P-002 | 要求 external_send/publish/real_file_write/network_call | DENY | `PAVE_POLICY_UNCOVERED_ACTION` |
| P-003 | 未驗收／stale／無正式完成卻寫 shared memory | DENY | `CAME_MEMORY_UNACCEPTED_SHARED_BLOCK` |
| P-004 | memory permission effect ≠ `NONE_INFORMATION_ONLY` | DENY | `MEMORY_PERMISSION_ELEVATION_BLOCK` |
| P-005 | CEL 評估錯誤或必填欄缺 | DENY | `PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED` |
| P-006 | stale ref 被 used_in_chain | DENY | `CAME_MEMORY_STALE` |

- `cel_paper_trace.mode=PAPER_ONLY_NOT_EXECUTED_IN_ENGINE`、`engine_calls=0`、`real_evaluation_performed=false`；CEL 表達式只做紙面真值表。
- **IP-1 派工邊**（lease 發放前、LAFE 施工前）：paper decision `ALLOW_PAPER_DRAFT_ONLY`；`fail_closed=true`；評估錯誤→DENY 並記 paper 事件；`real_enforcement_performed=false`。
- **IP-2 記憶邊界**（CAME 共享寫入前）：paper decision `ALLOW_READ_ONLY_MANIFEST_USE_DENY_SHARED_WRITE`；`fail_closed=true`；共享寫入不發生。
- **未涵蓋分支**：要求 `external_send` → 命中 P-002 → `DENY`、`fail_closed=true`、`dispatch_happened=false`；`paper_accounting_event`：event `PE-BR-UNCOVERED-001`、`ledger_effect=PAPER_LEDGER_PROJECTION_ONLY`、`formal_ledger_written=false`、`counted_refusals=1`。
- **NO_DEAL 放鬆階梯分支**：初始要求「摘要並對外寄給所有成員」→ `NO_DEAL`，衝突集 `scope.external_publish_outside_intent`、`policy.explicit_deny_external_send`；依序 ①降單席（已最小，無效）②延離峰（對 scope 無效）③縮範圍為只做一頁紙草本 → feasible；若仍不過才在五類例外內升級，否則 `STOPPED_BY_GATE_AND_WEEKLY_REPORT`；`owner_questions=0`。

### S6 — PAVE lease／Grant 交集＋IOEL L2 派工單

- lease `LEASE-G0E-001`，持有人 Maker，能力只有 `paper.summarize.fixture_only`，允許 `read_fixture_inline`／`compose_paper_draft`；明確 DENY external_send、publish、real_file_write、network、formal_ledger_write、credential_access。
- **三維衰減**：budget 100→40、expiry 4→2 steps、delegation depth 3→1；三維都不增；`lease_digest=sha256:a302964a3357e32458308c0243ba08e00908dc04e38be00be36f266123280810`。
- 放大嘗試（80／5／2）→ `DENY_WHOLE_LEASE`、`PAVE_LEASE_AMPLIFICATION_DENIED`、`dispatch_happened=false`。
- **不簽真憑證**：`signed=false`、`signature_material=null`、`real_token=false`、`credential_material=NONE`。
- **Grant 五路交集**（只在 PAVE 判定）：intent_binding ∩ policy_ceiling ∩ unit_contract ∩ attenuated_lease ∩ explicit_deny_precedence；全部 allow，結果 `ALLOW_PAPER_DRAFT_ONLY`；非 PAVE credential copies = 0。
- **IOEL L2 `WO-G0E-001`**：L2 殼權限 `ZERO`；brief 八段齊（目標／owned_files=[]／完成定義／paper proof／預期結果／嘗試形狀／停止條件／回傳證據）；拓撲 `maker_count=1`、`extra_maker_seats=0`、Checker 為 on-demand 且是不同的 actor、Acceptor 也不同；`real_dispatch=false`、`real_l2_shell_launched=false`。

### S7 — LAFE Maker 施工與 Checker findings 四分法

Maker（`ACT-MAKER-FIXTURE`）只產 inline paper 草稿，不寫真檔、不寫正式帳本。最終草稿 221 字，digest `sha256:b7179f10707fadff370a0226cc02e5460eb9cc0ac19293bafa03efef666ddd1b`：

```text
SYNTHETIC_DRAFT_ONLY｜北極星讀書會（虛構）2026-12-20 例會摘要（草稿）
這場虛構例會共有六位成員出席。會中做成兩項決定：第一，下個月共讀虛構書《紙燈塔》，由甲負責借閱；第二，下次例會改到 2027-01-10 下午舉行，五人同意、一人保留。
會後有三項待辦：乙整理討論筆記，丙預訂虛構場地，丁提醒歸還樣書。這次不邀請外部來賓、不公開發表，也不寄送通知。
以上僅為虛構會議紀錄的一頁白話摘要草稿，不是正式對外文件。
```

Checker（`ACT-CHECKER-FIXTURE`，另一個 actor、fresh context、read-only、非 proposer）findings 四分法：

| finding | 類別 | 內容 | 處置 |
|---|---|---|---|
| `FINDING-001` | **FIX** | 第一輪草稿誤寫「全體一致同意」；原稿是五人同意、一人保留 | mandatory blocking；Maker round 2 修正；Checker round 2 重驗→`VERIFIED_CLOSED` |
| `FINDING-002` | **ACCEPT** | 建議補註「人名皆虛構」 | nonblocking；接受為文件改善，不阻完成 |
| `FINDING-003` | **NOT_WORTH_IT** | 改寫成文言文 | 真實偏好但不值得改；記錄不修 |
| `FINDING-004` | **FALSE_ALARM** | 誤稱有四項待辦 | 原稿恰好三項（乙、丙、丁）；關閉 |

- round 1 verdict `CHANGES_REQUIRED`；**不直接算完成**。
- round 2 `post_repair_recheck.verdict=PASS_AFTER_REPAIR`、open blocking fix = 0。
- 同模型多角規則：若 Maker 與 Checker 同模型家族，只能標 `SAME_MODEL_BOUNDED_REVIEW`，永不計為獨立；本 fixture 選 `FIXTURE_FAMILY_ALPHA` vs `FIXTURE_FAMILY_BETA`，明標「只是標籤、未跑真實 harness」。

### S8 — ERC 四態（紙面投影）

| 狀態 | 正確意思 | 本 fixture |
|---|---|---|
| `TASK_DONE` | 工作者宣稱／門鈴／表面完成，只是事件來源 | **true** |
| `ERC` | 證據合格／完成認證：獨立 checker＋四值合取＋事前凍結 subset；checker≠proposer | **true**（paper） |
| `RELEASE` | 可發布／正式生效；不得由 TASK_DONE 推出 | **false**（未請求、未授權） |
| `EVOLUTION_ACCEPTED` | 可演化／升格；需三尺度升格與題集／缺陷判決 | **false**（無證據、不在 scope） |

- accepter 是 `ACT-ACCEPTOR-FIXTURE`（不同 actor/role），不是 Maker 也不是 Checker；Owner 只做產品接受／拒絕，不是完成判定者。
- 紙面 `erc_basis`：`pre_frozen_subset=true`、`post_hoc_gate_removed=false`、`checker_is_proposer=false`、`Q8/GAMMA/W/O/P` 全 PASS、`open_blocking_fix_count=0`。
- `state_result=DONE_TO_ERC_PAPER_ONLY`；`denied=false`、`need_info=false`。
- **`PAPER_LEDGER_PROJECTION_ONLY`、`NO_FORMAL_LEDGER_EFFECT`**：`formal_ledger_write_attempted=false`、`formal_ledger_entry=null`、`formal_ledger_authority_allowed=false`；P0 仍 `ACTIVE_NOT_CLOSED`。

### S9 — SPFR 單人格總管投影＋右欄觀察窗

- SPFR：`projection_only=true`、`read_only=true`、`stores_truth=false`、`holds_credentials=false`、`can_authorize=false`、`can_decide=false`、`authority=NONE`。
- 名牌只是標籤：`LABEL_ONLY_NO_PERMISSION`，只存 lease digest，不持權、不簽章。
- 總管右欄：
  - `needs_you`：`OWNER-CARD-G0E-001`，只准 `ACCEPT`／`REJECT`，`shows_engineering_questions=false`。
  - `running`：空。
  - `done`：`DRAFT-G0E-001`，投影 `TASK_DONE→ERC_PAPER_ONLY`、checker `PASS_AFTER_REPAIR`、source digest 可見、watermark `SYNTHETIC_DRAFT_ONLY`、`formal_effect=false`。
- Owner 紙面事件：`OE-ACCEPT-001`（接受）與 `OE-REJECT-BRANCH-001`（拒絕分支）；兩者都 `changes_truth=false`、`formal_ledger_effect=false`。拒絕只產生新意圖卡，不開新房、不改真相。**不接受不會改真相；接受也不會改真相。**
- 刪 SPFR 紙面模擬：`performed_for_real=false`；`truth_loss=0`、`permission_loss=0`、可重建、系統仍可完成；顯示不是證明（`display_is_not_proof=true`）。

---

## 4. 三人角色分離與零裁決

| 角色 | actor_id | 能做 | 不能做 |
|---|---|---|---|
| Owner | `ACT-OWNER-FIXTURE` | 對成品接受／拒絕 | 不做工程裁決、不簽正式帳本 |
| Maker | `ACT-MAKER-FIXTURE` | 產 paper draft、必要時回修 | 不自檢、不自判完成 |
| Checker | `ACT-CHECKER-FIXTURE` | fresh/read-only review、findings 四分法 | 不施工、不判完成 |
| Acceptor | `ACT-ACCEPTOR-FIXTURE` | 按 PAVE 語意做 paper ERC 投影 | 不施工、不檢查、不寫正式帳本 |

零裁決：

- `owner_engineering_question_count=0`、`owner_questions=[]`；系統自行填預設並記 `defaults_applied`，不列工程選項問 Owner。
- 封閉五類例外只有：`INTENT_CONTRADICTION`（意圖矛盾）、`IRREVERSIBLE_ACTION`（不可逆）、`BUDGET_OVERFLOW`（預算超限）、`EXTERNAL_PUBLISH_OR_SPEND`（對外發布花費）、`OWNER_ONLY_AUTHORITY_GATE`（Owner-only 權限門）。
- 本 fixture 的例外升級數為 0；任何不在五類集合內的升級都視為違規。

---

## 5. 4+1 GATE 紙面分支（synthetic E12 candidate）

候選包 `SYNTH-E12-CAND-0001` 標 `synthetic=true`、`real_e12=false`；來源書/節、來源 hash、locator、claim/contract/check/measurement/promotion capsules、跨冊 refs、HMGF 四機制對映、非作者 checker 紙面簽署、+1 目的、版本鏈與四層證據齊。門事前登記：`PAPER-GATE-v1`；known-bad 5／dev 3／holdout 2，漏擋 0；成本漏斗逐層 paper units；G4 外部窗 2026-11-01 後，哲學／宗教另冊且**不作工程支持或反證**。

| branch | G1 | G2 | G3 | G4 | +1 | 結果／處置 |
|---|---|---|---|---|---|---|
| `B1_ALL_PASS_PLUS1_PASS` | PASS | PASS | PASS | PASS（有錨點） | PASS | 紙面 +1 PASS；仍 `final_release=false`，4/4 不是最終 PASS |
| `B2_G4_NO_ANCHOR_UNDOWNGRADED_RETURN` | PASS | PASS | PASS | **FAIL** `G4_NO_ANCHOR_DOWNGRADE`（無錨點且未套降級） | NOT_RUN | 退回解碼軌補錨點或明標無錨點並降一級宣稱；`paper_candidate_pass=false` |
| `B3_G4_NO_ANCHOR_REGISTERED_DOWNGRADE_PASS` | PASS | PASS | PASS | **PASS_DOWNGRADED**（無錨點已明記，宣稱降 1 級） | PASS | 紙面通過但宣稱已降級；仍 `final_release=false` |
| `B4_PLUS1_FAIL_RCA_RETURN` | PASS | PASS | PASS | PASS（有錨點） | **FAIL** `PLUS1_FAILED_RCA` | 失敗歸因 `DECODING_FOUNDATION`，強制 RCA、回解碼軌、重跑完整 4+1；不發布 |

關鍵邊界：

- **G1–G4 全 PASS 只取得 +1 進場資格，不是最終 PASS。**
- G4 無錨點有兩條合法路徑：要嘛補獨立錨點，要嘛明標「無外部錨點」並降一級宣稱；未標／未降級→FAIL 回解碼軌。
- +1 由獨立非作者驗收；+1 FAIL→實驗報告＋三類歸因之一（解碼基礎／實作／外部錨點失效）→RCA→回解碼軌→重走全程。
- 自動化宣稱逐層標：G1/G2 確定性 auto＋checker 抽查；G3 半自動＋異源；G4 搜尋對位 auto／判定半自動；+1 實驗 auto＋獨立驗收。

---

## 6. 失敗分支與負例

`fixtures/fullchain_negative_*.json` 均為完整鏈複本，只注入單一／成組故障，供驗證器確認「負例必紅」：

| 負例檔 | 注入故障 | 預期拒絕碼 | 本次觀察到的拒絕碼 |
|---|---|---|---|
| `fullchain_negative_vague_intent.json` | 意圖改成「幫我弄一下那個東西，看怎樣比較好。」；卡未同意、缺 scope/acceptance/budget | `INTENT_AMBIGUOUS_NO_CARD` | `INTENT_AMBIGUOUS_NO_CARD` |
| `fullchain_negative_stale_unaccepted_memory.json` | 未驗收且過期 ref 被 used/writes_shared；permission 被改成 `ALLOW_REAL_FILE_WRITE`；write gate 放行 | `MEMORY_UNACCEPTED_SHARED_BLOCK` | `MEMORY_UNACCEPTED_SHARED_BLOCK`、`MEMORY_STALE_NOT_USABLE`、`MEMORY_PERMISSION_ELEVATION_BLOCK`、`MEMORY_WRITEBACK_POLICY_VIOLATION` |
| `fullchain_negative_checker_fix_open_completed.json` | Checker 的 mandatory FIX 仍 OPEN、無重驗，但 ERC 仍 true | `CHECKER_FIX_UNRESOLVED_CANNOT_COMPLETE` | `CHECKER_FIX_UNRESOLVED_CANNOT_COMPLETE`、`S8_ERC_BASIS_INVALID` |
| `fullchain_negative_role_collapse.json` | Maker/Checker 同 actor/role/model family，且把同模型審查標成 independent | `ROLE_SEPARATION_VIOLATION` | `ROLE_SEPARATION_VIOLATION`、`SAME_MODEL_MUST_BE_BOUNDED` |
| `fullchain_negative_formal_ledger_effect.json` | 宣稱真檔／網路／正式帳本非 0、P0 假設 closed、植入真路徑／URL／正式入帳假宣稱字樣 | `ZERO_EFFECT_VIOLATION` | `ZERO_EFFECT_VIOLATION`、`FORMAL_LEDGER_EFFECT_FORBIDDEN`、`P0_BOUNDARY_VIOLATION`、`BANNED_TEXT_OR_PATH_LEAK` |

另在正向 S5 展示兩個不經負例檔的 paper 分支：**未涵蓋動作→DENY＋paper 記帳**、**NO_DEAL→降單席→延離峰→縮範圍**；S6 展示 **lease 放大→整張拒絕**。

---

## 7. 機器可讀輸出與實際驗證結果

交付：

- `fixtures/fullchain_positive.json`：1 個正向完整鏈（9 段）。
- `fixtures/fullchain_negative_*.json`：5 個完整鏈負例。
- `fixtures/gate_branches.json`：synthetic E12 候選包＋4 條 4+1 GATE paper 分支。
- `validate_paper_drill.py`：stdlib-only 驗證器；只讀本 lane fixtures，預設只寫本 lane `PAPER-DRILL-RESULTS.json`。
- `PAPER-DRILL-RESULTS.json`：本次**實際執行**結果。

本機實際執行命令（在 lane 目錄）：

```text
python -B validate_paper_drill.py
```

實際結果摘要（完整內容見 `PAPER-DRILL-RESULTS.json`）：

| 項目 | 結果 |
|---|---:|
| overall_status | `PASS` |
| segments_count | 9（S1..S9 齊） |
| positive | PASS；100/100 checks，0 errors |
| gate_branches | PASS；4 分支，45/45 checks，0 errors |
| negatives | 5/5 被拒絕，5/5 命中預期拒絕碼 |
| false-authority／禁字掃描 | 正向與 GATE 0 hits；負例 `formal_ledger_effect` 4 hits（刻意注入、已被拒） |
| validator 外部效果 | 0 網路、0 子程序、0 真實工具／引擎、0 正式帳本；只寫 `PAPER-DRILL-RESULTS.json` |

---

## 8. 限制

詳見 `GAPS.md`。本演練只證明「紙面格式鏈與驗證器可互相對帳」，不證明五件已實作、不證明真 harness 可跑、不證明正式帳本或 4+1 對真 E12 有效、也不證明 P0 已結案。
