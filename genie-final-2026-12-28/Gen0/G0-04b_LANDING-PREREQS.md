# G0-04b — 落地前置紙面規格（shadow→formal 等價／獨立 checker／Acceptor／三面帳本介面）

> 研究／紙面 only；不施工、不寫正式帳本、不產生正式效果。狀態：`PROPOSED_GEN0_PAPER`（待 Owner 一次整表接受才成正式規則）。

## 1. Shadow → Formal 等價切換

### 1.1 定義
- **Shadow（P0 結案前）**：所有執行結果只寫 `shadow receipt`，欄位與正式規格相同，但狀態只能是 `SHADOW_COMPLETED_UNADJUDICATED`，不得叫 `ACCEPTED`／`DONE`／`RELEASED`。
- **Formal（P0 已結案）**：AES 物理帳本成為正式權威；收據仍按同 schema，不重跑證據，只把權威標記由 `shadow` 切為 `formal`。

### 1.2 等價檢核（全部成立才准切）
1. **同 subject**：shadow 與 formal 的輸入意圖 hash、scope、acceptance 定義、sources digest 相同。
2. **同 schema**：receipt schema version、欄位、digest 演算法相同；正式版只讀同一份 receipt。
3. **同證據**：候選件/測試/檢查/結果 digest 相同；切換前沒有任何檔案內容變更。
4. **同判定**：shadow verdict 與 formal 判定邏輯同版；若政策改版，必須位元重跑並發布新 subject，不得原地升。
5. **P0 closed**：`AES-P0-RCA-2026-12-27-01` 已雙 signed ACCEPT、validate `--require-review` 全綠、封存 push/readback；否則不得切 formal。
6. **可重現切換**：切換操作本身有一筆 `AUTHORITY_SWITCH` receipt：before/after digest、操作者、P0 收據 digest、rollback pointer；切換不修改原收據 bytes。

### 1.3 不准自動切換的紅線
- 不得因「P0 可能快好了」、時間到、Owner 未回答、shadow 樣本看起來好就自動切。
- 不得把 shadow 累積直接當正式 KPI／升格分數；P0 切換只改權威標記，不補造正式完成。
- Shadow 交付物若給 Owner 看，必須在檔名／頁面／receipt 標 `SHADOW_ONLY_NOT_FORMAL`。
- P0 前不施工五件（本研究 fail-closed 解讀）；如需在 P0 前做紙面以外工作，必須另有 Owner 明文例外，不在本 Gen0 授權。

## 2. 獨立 checker／Acceptor 角色分離

### 2.1 三角色（不可同一 actor 兼任）
| 角色 | 可以做 | 不可做 | 判定欄位 |
|---|---|---|---|
| **Maker** | 施工、產生候選、提證據、自測 | 不可簽自己的完成／不可自升格／不可當最終 checker | `maker_id`, `model_family`, `harness_id`, `context_id` |
| **Checker** | 只讀證據、fresh context、列 findings、出具獨立驗證/否決 | 不可改候選、不可代替 Acceptor、不可未校準單獨放行 | `checker_id`, `role=CHECKER`, `fresh_context=true`, `read_only=true`, `model_family`, `calibrated_at_utc`, `calibration_id`, `bounded_reason?` |
| **Acceptor** | 對「最終判定」簽收；Owner 私有成品只接受或拒絕；內部 gate 可依規則由程式+獨立 checker 自動判，但不可自稱 Owner | 不可同時是 Maker/Checker；不可繞過未過 gate 的結果 | `acceptor_id`, `role=ACCEPTOR`, `authority_basis=OWNER_FINAL|GATE_RULE`, `decision`, `time`, `evidence_digest` |

### 2.2 獨立性規則
- `actor_id` 至少三者互異；Checker context 必須是全新 context、只讀證據、不得看到未驗收的 Maker 私語。
- 優先 `model_family` / `harness_id` 與 Maker 不同；若同模型／同 harness → 必標 `SAME_MODEL_BOUNDED`，不得單獨作為高風險或最終升格的獨立驗收；需另一模型家族或 Owner Acceptor。
- `Checker` 必須先校準（見下）才可單獨放行；未校準時只能給 `ADVISORY_NOT_ACCEPTED`。
- 高風險（不可逆／對外發布／花費）必須不同模型家族 Checker 或 Owner 逐項授權（列五類例外）。
- Checker 的「結果計分」只看證據與可核對輸出；Maker 任何自述只能當待驗主張。

### 2.3 Checker 校準回路（paper 規格）
- 地面真值＝`+1` 實驗／獨立驗收結果；校正集與保留集分離。
- 每輪記錄：`agreement_rate`、`false_pass_rate`、`false_kill_rate`、n（分母）。
- 門檻草案（待 vNext 確認）：正式採信 Checker 需 `n≥20` 的校準樣本、`false_pass_rate` 95% Wilson 上界 ≤5%、且無保留集漏擋；未達＝`UNCALIBRATED`。
- 模型／harness／prompt 任何變更 → 校準失效，需重校；不得沿用舊 calibration id。

### 2.4 失敗與處置
- 發現 `Maker==Checker`、`Checker==Acceptor`、同 context ID、或未校準卻單獨放行 → **fail-closed**：候選無效、不得升格、開 RCA，不可只補簽名。
- Checker 誤放超門 → 同批全部回退重審；保留集漏擋 → 該 GATE 版本不合格。

## 3. 帳本三面介面（唯一 writer）

| 面 | 主人 | 只做 | 不可做 |
|---|---|---|---|
| **判定語意** | PAVE | 產生 `DecisionRecord`、ERC 四態、typed refusal、lease/evidence 判定 | 不可寫實體存放；不可改 receipt bytes |
| **物理宿主** | AES | 唯一 append-only 實體收據帳 writer；寫 `receipt_id/prev_digest/digest`、封存 | 不可自行改 PAVE 語意判定 |
| **執行 journal** | IOEL | 記錄 execution event、attempt、retry、resume、idempotency key | 不可另建完成判定／第二帳本 |

**規則**：
1. 任一狀態變更先經 PAVE 產生 signed/typed 判定 → AES 寫 receipt → IOEL/journal 記事件；順序不可倒。
2. `DecisionRecord` 一經寫入不可改；修訂只能新增 superseding record（帶 `supersedes`），不可覆寫。
3. `receipt_id` = 確定性 hash（canonical JSON + scope + subject）；重送同 idempotency key 回同 receipt，不再扣費、不再生效。
4. UNKNOWN effect → 先 reconcile，不重送；重送只允許 `NOT_APPLIED` 且同 idempotency key。
5. 三面不得另建第二完成判定／第二 TASK_DB／第二 scheduler；LAFE 只讀判定結果與寫事件。

## 4. P0 兩道門（本 Gen0 採 fail-closed）

| 時點 | 可做 | 不可做 |
|---|---|---|
| P0 未結案（目前） | Gen0 紙面、E0 唯讀盤點、AMBP 紙面編制、隔離 shadow 紙面演練（不真派工） | 五件施工、接線、安裝引擎、真派工、正式帳本、正式雙升格、enforce、無人值守宣稱、SUNF 命名組裝 |
| P0 結案後 | 依 Owner 四段式授權，進 Gen1 第一階段（宿主門、薄形） | 未過 Gen1/GATE 前仍不得宣稱已可用／無人值守／已證明 |

## 5. 例外封閉集（不再增加）
1. 意圖矛盾（Owner 原意互相衝突）
2. 不可逆（無法回滾的副作用）
3. 預算超限（超出政策 reserve 硬上限）
4. 對外發布／花費
5. Owner-only 權限門（UAC/憑證/私鑰操作等）

其餘一律政策自動判定：未涵蓋即拒絕＋記帳＋週報；不得把工程選項丟回 Owner。

## 6. Gen0 交付邊界
- 本規格只定義 paper contract，**不是** Gen1 施工授權，亦不是 P0 結案。
- Gen0 完整出口仍需 P0 結案＋Owner 對 vNext/4+1 schema/本介面規格一次接受；詳見 `00_GEN0_EXIT_REPORT.md`。

