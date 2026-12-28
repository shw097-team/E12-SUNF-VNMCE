# G0-E 紙面全鏈演練：限制與待 Gen1 實跑

> 性質：`FIXTURE_ONLY / PAPER_ONLY`。本檔只列紙面演練做不到的事、以及哪些格式／語意仍待 Main 對齊或 Gen1 真跑；不把紙面 PASS 當成 runtime 已證明。

## Top 3 限制

1. **全部是紙面，不是 runtime**：沒有真實 PAVE/IOEL/CAME/SPFR/LAFE 程式、沒有真實 OPA/CEL/求解器、沒有真簽章、沒有正式帳本；lease 與 digest 只是 fixture 內的 SHA-256 綁定，不能當成 tamper-evident 憑證或正式入帳。
2. **4+1 GATE 與自動化／校準／保留集／成本漏斗都是合成值**：沒有真 E12 候選、沒有真實外部搜尋收據、沒有真 known-bad/holdout 執行、沒有真 checker 校準；B1–B4 只證明紙面分支邏輯，不證明 GATE 對真候選有篩選力。
3. **Checker「不同模型家族」只是 fixture 標籤**：沒有真的跑第二模型或跨 harness；同模型多角只按規則標 `SAME_MODEL_BOUNDED_REVIEW`。此外多個 schema 名稱與拒絕碼是本次紙面提案，尚未和 Main 的 G0-03/G0-04 正式 schema 合併定版。

---

## 1. 紙面演練本身的限制

### 1.1 沒有真實副作用，也沒有真實副作用證據

- 0 真檔寫入（lane 外）、0 網路、0 真實工具／引擎呼叫、0 真派工、0 真 E12、0 真憑證、0 正式 ledger 寫入是**宣告值與 validator 檢查值**；不是由外部稽核器對整台主機做 diff 的結果。
- `validate_paper_drill.py` 只讀本 lane fixtures，並只寫本 lane 的 `PAPER-DRILL-RESULTS.json`；它沒有能力證明其他程式沒有動用網路或檔案。
- SPFR 刪除、lease 放大拒絕、Owner 接受／拒絕、NO_DEAL 放鬆階梯都只是 JSON 內的 paper simulation，不是實際執行。

### 1.2 沒有真 P0 狀態重讀

- fixture 以 `ACTIVE_NOT_CLOSED` 作為 P0 假設（依來源文件時間切片）；validator 不會即時查詢 AES P0，也不應在紙面演練中宣稱 P0 已結案。
- 因此 `PAPER_LEDGER_PROJECTION_ONLY` 與 `NO_FORMAL_LEDGER_EFFECT` 是硬標記；任何 `FORMAL_LEDGER_AUTHORITY=true`、正式入帳字樣、真路徑外洩都由負例與 validator 拒絕。

### 1.3 沒有真實模型／harness／checker 獨立性

- `FIXTURE_FAMILY_ALPHA` / `FIXTURE_FAMILY_BETA` 是假標籤；沒有真的模型家族驗證、fresh context 硬重置、唯讀 sandbox 或非作者簽署。
- 規則層面已強制：同模型多角只能標 `SAME_MODEL_BOUNDED_REVIEW`，且永不算獨立；負例 `fullchain_negative_role_collapse.json` 已驗證會拒。
- 但真實世界仍需量測 checker 誤放率、誤殺率、一致率、處置分鐘與模型家族輪換；本演練沒有這些數據。

### 1.4 沒有真實 policy engine 或 lease 簽章

- 表格＋CEL 只是 paper truth table；沒有執行 cel-python/OPA，也沒有量測 fail-closed 效能或跨 harness 差分。
- 三維衰減以 budget／expiry／delegation depth 表示（依 27A/27B 的「預算／期限／深度」形狀），但沒有正式 leastward/biscuit 憑證、簽章驗證、撤銷、replay 或 fencing。
- Grant 五路交集只在 JSON 中呈現為五個 allow factor；沒有真的 OPA/政策引擎跨引擎一致性測試。

### 1.5 四態與 findings 的 schema 尚未定版

- `TASK_DONE≠ERC≠RELEASE≠EVOLUTION_ACCEPTED` 的語意已按現行研究寫入，但 `Q8∧Γ∧W∧O∧P` 只是 paper symbolic trace；沒有正式 ERC 計算式、狀態轉移圖、誰可把 ERC 升到 RELEASE 的權限定義。
- 來源只明說 findings 三分法加 `NOT_WORTH_IT`；本紙面用封閉四值 `FIX / ACCEPT / NOT_WORTH_IT / FALSE_ALARM` 示範，**第四欄的正式命名與 confirmed/debatable/false alarm 的對映仍待 G0-03／Main 接受**。
- `PAVE_INTENT_AMBIGUOUS`、`CAME_MEMORY_UNACCEPTED_SHARED_BLOCK`、`PAVE_LEASE_AMPLIFICATION_DENIED` 等 reason codes 是本次 fixture 的 paper 命名；正式 typed refusal enum 仍待 G0-03 統一。

### 1.6 4+1 GATE 的營運細節仍是紙面

- 候選包、G1–G4 證據、+1 進場目的、版本鏈、checker 簽署都是 `SYNTHETIC_BOOK_C` / `SYNTH-E12-CAND-0001` 的合成物，沒有真實 E12 解碼件。
- `known_bad_count=5`、`holdout_count=2`、成本漏斗的 paper units 都是示意，不是量測；沒有真 kill rate、真成本上限、真抽樣 CI 或真 calibration log。
- 4+1 自動化分級只寫在 `gate_policy.automation_tiers`，沒有實作分級；不能解讀為「已全自動」。
- G4 的外部搜尋窗、查詢詞、反證收據、哲學宗教另冊都只有 schema 欄位，沒有真實外部查詢收據。

### 1.7 SPFR／UI 未實跑

- 沒有真正單人格總管 UI、右欄投影器、名牌名冊、Owner accept/reject 點擊事件或刪層重建測試。
- `display_is_not_proof`、`source_digest_visible`、`watermark_visible` 只是投影欄位設計；沒有無障礙、延遲、事件重放或髒資料測試。

### 1.8 負例與 validator 只覆蓋 card 內的必備規則

- validator 是 stdlib 結構／不變量檢查，不是完整型別系統、不是 JSON Schema 編譯器、不是 CEL/OPA 評估器。
- 負例只代表已注入的五類故障：意圖含糊、記憶 stale／未驗收、Checker FIX 未關、角色崩壞／同模型誤標、真效果／正式帳本宣稱；不代表所有攻擊面（路徑遍歷、重放、偽造 digest、TOCTOU、跨載體組合攻擊等）都已覆蓋。
- 正向 fixture 的檢查多為欄位與交叉雜湊一致性；無法替代真 Pilot 的對抗測試。

### 1.9 待與 G0-03／G0-04 對齊

- 本次 lane 尚未讀到 Main 定版的 G0-03（INTENT_CARD / DECISION_RECORD / ERC / typed refusal / lease / Grant 正式 schema）與 G0-04（4+1 GATE 正式候選包與 validator）落盤檔；因此本 lane 的欄位名、reason code、findings 四值、lease 三維命名，可能需在 Main 合併時改名或補欄。
- 不應用「差不多」把本 lane 直接當 AMBP-1 定版；應以 G0-03/G0-04 的正式 schema 重新對映，重跑本 validator 與所有負例。

---

## 2. 待 Gen1 真實執行（最低清單）

1. **PAVE 薄核真跑**：正式 INTENT_CARD、DECISION_RECORD 見證、typed refusal、表格＋CEL（或依定版選型）真評估、fail-closed 錯誤測試、lease 衰減/撤銷/重放/放大拒絕、Grant 交集、真收據。
2. **CAME 真 manifest 與寫入閘**：FTS5/BM25（一期）、as-of/TTL、未驗收只封存 30 天、共享寫入拒絕、stale/unaccepted 拒絕、記憶不得派生權限、manifest 變更使見證 stale。
3. **IOEL/Lafe 真派工**：單 Maker 最小拓撲、獨立 on-demand Checker、fresh context、唯讀、不同模型家族（真的驗證或標 bounded）、findings 四分法真處置、處置分鐘計量。
4. **ERC 四態與正式帳本**：P0 真正結案後才能開正式帳本；真 append-only 收據/hash chain/checkpoint；真 `TASK_DONE→ERC` 判定；`RELEASE` 與 `EVOLUTION_ACCEPTED` 各自獨立權限與證據；不得以門鈴當完成。
5. **4+1 GATE 對真 E12 候選**：真候選前置包、真逐重證據與 checker、真 G4 查詢/反證/來源分級/哲學宗教另冊、真 known-bad/dev/holdout 全集重跑、真校準回路、真成本漏斗、真 +1 A 實驗與獨立驗收、+1 FAIL 的 RCA 回解碼軌與版本化再入場。
6. **SPFR 真投影與 Owner 事件**：唯讀/零 secrets/可重建；Owner accept/reject 真事件不改真相；拒絕成新意圖卡不開新房；刪 SPFR 不影響真相與權限；display 不作為 completion 證據。
7. **制度門檻真量測**：假完成注入全攔（10/10 或正式定版）、誤擋/誤放率與 CI、Checker 成本、碰觸預算、NO_DEAL/撞牆/預算超限的自動降級與每 5 輪 RCA；不得把本紙面 PASS 當這些門檻已達標。

---

## 3. 建議 Main 合併時的檢查清單

- [ ] 把本 lane 的 `fixtures/fullchain_positive.json`、`gate_branches.json` 和 5 個負例映射到 G0-03/G0-04 正式 schema。
- [ ] 確認 findings 四分法正式第四欄名稱（`FALSE_ALARM` 或 G0-03 定版值），並校正 `ACCEPT` 與來源 debatable 的對映。
- [ ] 確認三維衰減正式欄位名與 Grant 五路交集在 G0-03 的唯一寫法。
- [ ] 確認 `P0_ASSUMED_STATUS` 只作 fixture 假設，不寫成真狀態；正式驗證另讀 P0 收據。
- [ ] 重跑 `validate_paper_drill.py`，要求 positive 0 errors、gate 0 errors、5/5 負例命中預期拒絕碼。
- [ ] 把本 lane 的 0-effect 宣告和實際寫入清單交給獨立 checker 核對 diff／檔案樹；本 lane 只應有 lane 內檔案。
