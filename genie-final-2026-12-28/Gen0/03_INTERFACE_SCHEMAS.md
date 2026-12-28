# G0-03 介面／Schema／Ownership 紙面定版（INTENT_CARD／DECISION_RECORD／ERC／Lease／Grant）

> **狀態：`PROPOSED_GEN0_PAPER`｜`PAPER_ONLY`｜`TEST_ENV_ONLY`｜待 Owner 一次整表接受**  
> 本檔是原 28 號 Gen0 工單 G0-03 的紙面交付：只定欄位、型別、必填、拒絕碼、唯一 writer 與 consumer；**不施工、不接線、不產生正式帳本效果、不改原件**。  
> 欄位形狀對齊 `Gen0/paper-drill/fixtures/fullchain_positive.json`（G0-E 紙面演練）與 `Gen0/G0-04b_LANDING-PREREQS.md`（三面帳本／角色分離）；命名衝突時以本檔為 Gen0 紙面引用面，Gen1 施工前再依 Owner 接受版凍結。

## 1. 共用規則

1. **唯一 canonical writer**：PAVE 寫語意判定（INTENT_CARD、DECISION_RECORD、ERC 判定、lease、Grant 交集）；AES 是 P0 結案後唯一 append-only 實體收據帳 writer；IOEL 只寫執行 journal；CAME 只寫記憶 manifest；SPFR 只讀投影；LAFE 只讀判定／寫執行事件。同一欄位不得有第二 writer。
2. **所有 ID**：`^[A-Z][A-Z0-9-]{2,63}$`；digest 欄位為 `sha256:<64 lowercase hex>`；時間為 UTC RFC 3339。
3. **Fail-closed**：缺必填、型別不合、enum 未列、跨欄 hash 不一致、未驗收記憶被引用、角色重疊、P0 未結案卻要求正式效果，一律回 typed refusal；不得用預設值偷偷補成 PASS。
4. **Append-only**：寫入後不可改；修訂只能新增 superseding record（`supersedes` 指向舊 ID），舊 record 永久保留。
5. **紙面邊界**：所有 `paper_only=true`、`formal_ledger_effect=false`、`real_token=false`；`signature.signed=false`；不得出現真憑證、真簽章或真派工。

## 2. `INTENT_CARD`（PAVE-INTENT-CARD/1-PAPER）

唯一 writer：**PAVE**。consumer：CAME（記憶 manifest 綁定）、IOEL（派工單）、SPFR（投影）、Owner（唯讀白話回讀）。

| 欄位 | 型別 | 必填 | 規則／拒絕碼 |
|---|---|---|---|
| `schema` | string | 是 | 固定 `PAVE-INTENT-CARD/1-PAPER` |
| `card_id` | ID | 是 | 唯一；重複＝`PAVE_SCHEMA_INVALID` |
| `intent_binding_id` | ID | 是 | 對應一次意圖綁定；下游 record 必須同值 |
| `intent_verbatim` | string | 是 | Owner 原話逐字；不得改寫；空白或過短＝`PAVE_INTENT_AMBIGUOUS` |
| `intent_hash` | digest | 是 | 必須等於 `SHA-256(UTF-8(intent_verbatim))`；不符＝`PAVE_INTENT_HASH_MISMATCH` |
| `hash_algorithm` | string | 是 | 固定 `SHA-256` |
| `hash_covers` | string | 是 | 固定 `UTF-8 bytes of intent_verbatim` |
| `scope` | object | 是 | 必含 `in_scope[]`、`out_of_scope[]`、`input_ref`、`output_form`；空 scope 或範圍外動作＝`PAVE_SCOPE_VIOLATION` |
| `acceptance_definition` | object | 是 | 必含 `criteria[]`、`frozen_before_work=true`、`denominator`、`mandatory_criteria_count`；未凍結＝`PAVE_ACCEPTANCE_NOT_FROZEN` |
| `budget` | object | 是 | 必含模式、上限、seat/checker 上限、`real_cost=0`、`real_spend=0`；負值或超限＝`PAVE_BUDGET_EXCEEDED` |
| `upgrade_condition` | object | 是 | 必須明寫 `release_allowed=false`、`evolution_allowed=false`（本紙面）；要求升格＝`PAVE_UPGRADE_NOT_AUTHORIZED` |
| `assumptions[]` | array | 是 | 至少一筆；每筆 `id,text,status`；不得把假設寫成已證 |
| `defaults_filled_by_system[]` | array | 是 | 每筆 `field,value`；未登錄預設＝`PAVE_UNREGISTERED_FIELD` |
| `ambiguity_check` | object | 是 | 說明歧義判定與結果；未過＝`PAVE_INTENT_AMBIGUOUS` |
| `agreed` | boolean | 是 | 紙面須為 `true` 才可進下一段；未同意不得施工 |
| `status` | enum | 是 | `DRAFT`／`AGREED`／`BLOCKED_AMBIGUOUS`／`SUPERSEDED` |

## 3. `DECISION_RECORD`（PAVE-DECISION-RECORD/1-PAPER）

唯一 writer：**PAVE**。consumer：IOEL、LAFE、SPFR、AES（P0 後正式收據）。  
此 record 取代「價值協議協商」：不是權重最佳化，而是**共同可行見證＋字典序檢查＋滿意門檻**。

| 欄位 | 型別 | 必填 | 規則／拒絕碼 |
|---|---|---|---|
| `schema` | string | 是 | 固定 `PAVE-DECISION-RECORD/1-PAPER` |
| `decision_id` | ID | 是 | 唯一；append-only |
| `intent_binding_id` / `intent_hash` | ID / digest | 是 | 必須指向存在且 `AGREED` 的 INTENT_CARD；不符＝`PAVE_BINDING_MISMATCH` |
| `manifest_digest` / `snapshot_id` | digest / string | 是 | 必須指向已驗收記憶 manifest；stale 或未驗收＝`CAME_MEMORY_UNACCEPTED_SHARED_BLOCK` |
| `witness_type` | string | 是 | 固定 `SINGLE_JOINT_WITNESS_NOT_CONJUNCTION_OF_SEPARATE_PASSES` |
| `support_set[]` | array | 是 | 支持此見證的記憶／證據 ID；空＝`PAVE_WITNESS_INCOMPLETE` |
| `criteria_order[]` | array | 是 | 每筆 `rank,criterion,threshold,weighted`；`weighted` 必須 false；用權重＝`PAVE_WEIGHTED_OPTIMIZATION_FORBIDDEN` |
| `margins` | object | 是 | 至少 `goal,observation,continuity,budget`，每筆 `value,threshold,pass`；任一必需 margin false 不得 `DEAL_FEASIBLE` |
| `candidates[]` | array | 是 | 每筆 `candidate_id,description,feasible,selected`；未選需 `reason_code,reason` |
| `unselected_reasons[]` | array | 是 | 未選候選原因；缺原因＝`PAVE_DECISION_INCOMPLETE` |
| `missing_conditions[]` | array | 是 | 空缺條件；非空不得 `DEAL_FEASIBLE` |
| `satisfaction_threshold` | object | 是 | `rule` 與 `met`；未達＝`PAVE_SATISFACTION_THRESHOLD_NOT_MET` |
| `optimization_policy` | object | 是 | 固定 `CHECKLIST_AND_LEXICOGRAPHIC`、`weighted_optimization_used=false`、`weights=null`、`solver_called=false` |
| `no_deal_possible` | boolean | 是 | true 時狀態只能是 `NO_DEAL`；不得放行 |
| `status` | enum | 是 | `DEAL_FEASIBLE`／`NO_DEAL`／`NEED_INFO`／`SUPERSEDED` |
| `witness_digest` | digest | 是 | 對 canonical JSON 的核心欄位計算；不符＝`PAVE_WITNESS_DIGEST_MISMATCH` |

## 4. `ERC` 四態（PAVE-ERC-FOUR-STATE/1-PAPER）

四態**不可互推**：`TASK_DONE` 是事件，不是完成；`ERC` 是證據合格完成；`RELEASE` 是對外效果許可；`EVOLUTION_ACCEPTED` 是升格／演化接受。

| 狀態 | 意義 | 必要條件 | 不可由何者推出 | 判定者 |
|---|---|---|---|---|
| `TASK_DONE` | 工作者表面完成／門鈴 | 有 execution event | 不等於 ERC | IOEL journal（事件） |
| `ERC` | 證據合格完成 | pre-frozen subset、Maker≠Checker、Checker 非 proposer、open blocking FIX＝0、`Q8∧Γ∧W∧O∧P` 全 PASS、P0 邊界符合 | 不得只憑 TASK_DONE／自述／顯示 | PAVE 判定＋Acceptor（非 Maker/Checker） |
| `RELEASE` | 對外發布或正式效果 | 另有 release 授權、範圍與收據；P0 未結案時為 false | 不得由 TASK_DONE 或 ERC 自動推出 | Owner 或受權 Acceptor（封閉五類例外） |
| `EVOLUTION_ACCEPTED` | 升格／演化接受 | 三尺度量測、eval／缺陷門檻、獨立驗收 | 不得由 TASK_DONE 或 ERC 自動推出 | 獨立 Acceptor／制度規則 |

`erc_basis` 必含：`pre_frozen_subset`、`post_hoc_gate_removed`（必須 false）、`checker_is_proposer`（必須 false）、`checker_verdict`、`open_blocking_fix_count`、`conjunction_values{Q8,GAMMA,W,O,P}`、`conjunction_result`。  
`ledger_projection` 必含：`mode=PAPER_LEDGER_PROJECTION_ONLY`、`no_formal_ledger_effect=true`、`formal_ledger_write_attempted=false`、`formal_ledger_entry=null`、`paper_event_id`、`p0_status_at_fixture`。任何 `formal_ledger_authority_allowed=true` 或正式入帳字樣＝`FORMAL_LEDGER_EFFECT_FORBIDDEN`。

## 5. Typed refusal codes

統一 envelope：`{code, phase, subject_ref, reason, evidence_ref, retryable}`。未知 code 一律 fail-closed 為 `UNCLASSIFIED_REFUSAL`，不得當 allow。

| 群組 | 代表 codes（封閉初始集，擴充需升 schema 版本） |
|---|---|
| 意圖／政策 | `PAVE_INTENT_AMBIGUOUS`、`PAVE_SCOPE_VIOLATION`、`PAVE_POLICY_UNCOVERED_ACTION`、`PAVE_POLICY_DENY_PRECEDENCE` |
| 見證／決策 | `PAVE_WITNESS_INCOMPLETE`、`PAVE_SATISFACTION_THRESHOLD_NOT_MET`、`PAVE_NO_DEAL`、`PAVE_WEIGHTED_OPTIMIZATION_FORBIDDEN` |
| 記憶 | `CAME_MEMORY_UNACCEPTED_SHARED_BLOCK`、`CAME_MEMORY_STALE_REFUSED`、`CAME_MEMORY_WRITE_SCOPE_DENIED` |
| Lease／Grant | `PAVE_LEASE_AMPLIFICATION_DENIED`、`PAVE_LEASE_EXPIRED`、`PAVE_GRANT_INTERSECTION_DENY`、`PAVE_CREDENTIAL_COPY_FORBIDDEN` |
| 角色／完成 | `ROLE_SEPARATION_VIOLATION`、`SAME_MODEL_BOUNDED_REVIEW`（警告非獨立）、`ERC_EVIDENCE_INCOMPLETE`、`RELEASE_NOT_AUTHORIZED` |
| 邊界 | `FORMAL_LEDGER_EFFECT_FORBIDDEN`、`P0_NOT_CLOSED_BLOCKS_FORMAL`、`HOST_PERMISSION_GATE_REQUIRED`、`UNCLASSIFIED_REFUSAL` |
| 4+1 GATE | 見 `Gen0/gate/4PLUS1_GATE_SPEC.md` §12 與 `Gen0/gate/VALIDATION-RESULTS.json` 的 typed fail codes（如 `G1_ORPHAN`、`G3_SEMANTIC_DRIFT`、`G4_PHILO_RELIGION_MISUSED`、`FOUR_OF_FOUR_NOT_FINAL_PASS`、`PLUS1_NOT_RUN`） |

## 6. `LEASE`（PAVE-CAPABILITY-LEASE/1-PAPER）

唯一 writer：**PAVE**。consumer：IOEL（派工 tuple）、LAFE（執行）、SPFR（只存 digest，不存 token）。

| 欄位 | 型別 | 必填 | 規則 |
|---|---|---|---|
| `schema`／`lease_id` | string／ID | 是 | 固定前綴；唯一 |
| `holder_actor`／`issued_by` | string | 是 | holder 必須是已登記執行者；issuer 只能是 PAVE |
| `paper_only`／`real_token`／`credential_material` | bool／bool／string | 是 | 紙面固定 `true/false/NONE`；出現真憑證＝`PAVE_CREDENTIAL_COPY_FORBIDDEN` |
| `signature` | object | 是 | 紙面 `signed=false, signature_material=null, status=NOT_SIGNED_PAPER_FIXTURE_NO_CREDENTIAL` |
| `capabilities[]`／`allowed_paper_actions[]`／`explicit_denies[]` | array | 是 | 必須非空；deny 優先於任何 allow |
| `attenuation_dimensions` | object | 是 | 必須含 `budget_paper_units`、`expiry_steps`、`delegation_depth`，各含 `parent,child,non_increasing`；子遞增＝`PAVE_LEASE_AMPLIFICATION_DENIED` |
| `amplification_attempt` | object | 是 | 記錄嘗試、`decision=DENY_WHOLE_LEASE`、reason code、`dispatch_happened=false`；任何派工發生＝`PAVE_LEASE_AMPLIFICATION_DENIED` |
| `lease_digest` | digest | 是 | canonical JSON 計算；不符＝`PAVE_LEASE_DIGEST_MISMATCH` |

衰減三維（依 27／28 收斂形）：**預算、期限、委派深度**，只能不增；任何一維放大 → 整張 lease 拒絕並記 event，不得只砍該維放行。

## 7. `GRANT` 交集（PAVE-GRANT-INTERSECTION/1-PAPER）

唯一決策者：**PAVE**（`only_decision_owner=PAVE`）。consumer：IOEL／LAFE。  
五個 allow factor **全部**為 true 才允許（`all_factors_must_allow=true`、`explicit_deny_precedence=true`）：

1. `intent_binding`（意圖卡已同意且 hash 相符）
2. `policy_ceiling`（政策上限；未覆蓋即拒絕）
3. `unit_contract`（單位契約／席位限制）
4. `attenuated_lease`（衰減後 lease）
5. `explicit_deny_precedence`（任何顯式 deny 優先）

`intersection_result`：`ALLOW_PAPER_DRAFT_ONLY` 或 `DENY_WHOLE_ACTION`；`non_pave_credential_copies=0`；`spfr_stores_only_lease_digest=true`。

## 8. 五件所有權／介面矩陣（＋AES 宿主）

| 件／宿主 | 唯一擁有（canonical writer） | 可讀／消費 | 明確不可做 | 對外介面 |
|---|---|---|---|---|
| **PAVE** | 意圖卡、決策記錄、見證、ERC 語意判定、typed refusal、lease、Grant 交集、政策 | 記憶 manifest（唯讀）、AES 收據（唯讀） | 不寫實體收據、不寫 journal、不改記憶 | 產出 `DecisionRecord`／判定 → AES 記；下游消費判定 |
| **IOEL** | 執行 journal、執行事件、attempt／retry／resume／idempotency、監控與備份事件 | PAVE 判定、lease digest、CAME manifest | 不另建完成判定、不寫正式帳本、不擁有政策 | 派工單／事件流；只讀判定 |
| **CAME** | 記憶 manifest、as-of／TTL、封存／寫入閘 | 意圖卡、來源 digest | 記憶不得派生權限、未驗收不得共享寫入、不寫決策 | manifest digest → PAVE／IOEL；查詢介面 |
| **SPFR** | 投影 read model、名牌、右欄觀察窗 | 判定結果、收據投影、lease digest | 不存真相、不存 token、不簽收、不決策、不寫 ledger | 唯讀投影給 Owner；可重建、可刪不影響真相 |
| **LAFE** | 執行事件（交 IOEL）、席位／工單執行 | PAVE 判定、lease、Grant | 對帳本零擁有；自架服務 0；不改政策、不寫記憶 | 接收派工單 → 回報執行事件 |
| **AES（宿主）** | 實體 append-only 收據帳（**P0 結案後**才准 formal） | PAVE 判定、IOEL journal digest | 不改 PAVE 語意判定、不自行簽核語意 | formal receipt / hash chain / checkpoint |

**帳本三面（與 G0-04b 一致）**：語意 PAVE → 實體 AES（唯一 writer）→ 執行 journal IOEL；順序不可倒；`receipt_id` 以 canonical hash 去重。

## 9. 常駐計數白名單（第一期規劃，非施工）

| 件 | 第一期**規劃**常駐上限 | 現測實際 | 備註 |
|---|---:|---:|---|
| PAVE | 0 | 0 | 無常駐服務 |
| IOEL | ≤2 | 0 | 監控／備份等 |
| CAME | ≤1 | 0 | 記憶引擎 |
| SPFR | 0 | 0 | 純投影 |
| LAFE | ≤1 | 0 | 既有 Codex+AES 第一席；自架服務 0 |
| **合計** | **≤4（第一期只稱規劃 3＝IOEL 2＋LAFE 1）** | **0** | 新增需 Owner 核准＋新預算；不得把「一期實際 3」寫成已施工 |

## 10. 專有名詞／ID 唯一表

| 類型 | 唯一 ID／寫法 | 定義／禁止 |
|---|---|---|
| 三條配額／研究軌 | `ALLOC-T1`（GENIE/MAKER/五件）、`ALLOC-T2`（E12）、`ALLOC-T3`（提取） | 不得叫「P/E/M/G 三軌」 |
| 四條運行軌 | `OPS-P`、`OPS-E`、`OPS-M`、`OPS-G` | 不得叫「三軌」 |
| 試驗 epoch | `EXP-E1`、`EXP-E2`、`EXP-E3` | 不得裸寫 E1/E2/E3 |
| 提取階段 | `EXT-E0`…`EXT-E4` | 不得與 EXP 混寫 |
| E12 接入 | `ACC-0`（登記）、`ACC-1`（shadow）、`ACC-2`（enforce） | 不得寫「接入-E1」 |
| 代際／前置／層 | `GEN-0..N`、`PH-0/1`、`L0..L3` | 不互借 |
| 五件 | PAVE、IOEL、CAME、SPFR、LAFE | PAVE＝Paved-path Authorization with Verifiable Evidence；LAFE＝Ledger-governed Agent Fleet Execution |
| 四重新字 | `G1`、`G2`、`G3`、`G4` | 見 4+1 GATE；`+1` 是 A 實驗＋獨立驗收，非第五重 |
| 角色 | `OWNER`、`MAKER`、`CHECKER`、`ACCEPTOR` | 不得同一 actor 兼任 Maker/Checker/Acceptor |
| 核心主體 | `SWNF GENIE`、`GENIE MAKER`、`E12`、`SUNF-VNMCE V2.0-HMGF` | 各自為體；HMGF 契約對位見 G3 |
| 證據／完成 | `TASK_DONE`、`ERC`、`RELEASE`、`EVOLUTION_ACCEPTED` | 四態不可互推 |
| 本代 | `GEN0`、`Gen0`、`GEN1` | GEN0 紙面／唯讀；GEN1 待授權 |

## 11. 本檔仍屬紙面／待 Gen1 實作

| 項目 | 狀態 | 說明 |
|---|---|---|
| 上述 schema 的 machine validator（G0-03 專用） | `DEFERRED_TO_GEN1` | 本檔以表格＋G0-E fixture validator 交叉覆蓋；Gen1 才建 JSON Schema 執行器 |
| findings 第四值 `FALSE_ALARM` 正式命名 | `PROPOSED_GEN0_PAPER` | G0-E 已用封閉四值 `FIX/ACCEPT/NOT_WORTH_IT/FALSE_ALARM`；正式 enum 待 Owner 接受 |
| 真簽章、真 token、OPA/CEL 執行器 | `DEFERRED_TO_GEN1` | 本檔全部 `paper_only`；不得把紙面 lease 當真憑證 |
| 角色隔離、模型家族、fresh context 證據 | `DEFERRED_TO_GEN1` | 規則已寫死；真實配置與量測未做 |
| P0 後正式帳本／enforce | `BLOCKED_EXTERNAL_P0`／`NO_GO_NOW` | 需 P0 真正結案＋Gen0 完整出口＋Owner 另一次四段式授權 |

## 12. 驗收與來源

- 工單依據：`28_最終研究AES-CKRS_GENIE五件全域整合/workorders/GEN0_施工工單包.md` G0-03。
- 法位依據：`28_最終研究AES-CKRS_GENIE五件全域整合/Gen0/authority/AUTHORITY-STATUS.md`（C-03/C-05/C-07 與 §3.2、§3.3）。
- 演練對齊：`28_最終研究AES-CKRS_GENIE五件全域整合/Gen0/paper-drill/PAPER-FULLCHAIN-DRILL.md` S2–S9；`paper-drill/PAPER-DRILL-RESULTS.json` 實跑 PASS（9 段、正例 100/100、4+1 分支 45/45、5/5 負例命中）。
- 落地前置：`28_最終研究AES-CKRS_GENIE五件全域整合/Gen0/G0-04b_LANDING-PREREQS.md`。
- **邊界**：本檔是紙面提案，不是 Gen1 施工授權，不是 P0 結案，不是 Owner 已接受。
