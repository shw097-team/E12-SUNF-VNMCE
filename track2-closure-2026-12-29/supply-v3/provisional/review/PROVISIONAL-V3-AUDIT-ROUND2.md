# PROVISIONAL-V3 第二輪語意審計摘要

- 受審檔：`provisional/PROVISIONAL-V3.json`（128 件）
- 結果：**PASS 116 件、FLAG 12 件**
- 判定口徑：decoded 各欄僅逐字摘錄/標示 span 且不宣稱 quote 以外的義務、效果、升格或 consumer 能力，且 mechanism_id/mechanism_title 所標路由與 quote 主要內容相符，才列 PASS；路由標籤錯配即列 FLAG。`is_prior_seed`、`selection_score` 等欄位未納入判定。
- 本輪 FLAG 均為機制路由／consumer 能力與 quote 主要內容不符；未把 framing（候選 receipt、digest、本機 falsifier、CANDIDATE_ONLY）誤當作原文外部義務。

## FLAG 摘要表

| provisional_id | profile_id | mechanism_id | suggested_action |
|---|---|---|---|
| CAND-E12V3-051 | P-B04 | HOLON_FEDERATION | RECLASSIFY |
| CAND-E12V3-054 | P-B04 | HOLON_FEDERATION | RECLASSIFY |
| CAND-E12V3-063 | P-B04 | HOLON_FEDERATION | RECLASSIFY |
| CAND-E12V3-067 | P-B04 | HOLON_FEDERATION | RECLASSIFY |
| CAND-E12V3-072 | P-B05 | FALSIFIABLE_ORACLE | RECLASSIFY |
| CAND-E12V3-079 | P-B05 | JIT_RESOURCE_PRIORITY | RECLASSIFY |
| CAND-E12V3-098 | P-B06 | JIT_RESOURCE_PRIORITY | RECLASSIFY |
| CAND-E12V3-103 | P-B08 | MULTI_KERNEL_SLOT_LEASE | RECLASSIFY |
| CAND-E12V3-104 | P-B08 | MULTI_KERNEL_SLOT_LEASE | RECLASSIFY |
| CAND-E12V3-107 | P-B08 | MULTI_KERNEL_SLOT_LEASE | RECLASSIFY |
| CAND-E12V3-119 | P-S12 | TYPED_CONTRACT_BOUNDARY | DROP |
| CAND-E12V3-123 | P-S12 | JIT_RESOURCE_PRIORITY | RECLASSIFY |

## FLAG 逐件理由

### CAND-E12V3-051 — HOLON_FEDERATION（P-B04）

- **mechanism_title**：原文規則摘錄｜Holon 聯邦
- **quote**：一個具有完整執行契約的確定性運算服務，可以是 Functional Holon；一個包含多種模型及工具的自治智慧體，可以是 Cognitive Holon。
- **suggested_action**：`RECLASSIFY`
- **理由 1**：quote 僅定義 Functional Holon（確定性運算服務）與 Cognitive Holon（含多模型/工具的自治智慧體）兩種類型；沒有 Holon 間聯邦、跨域 scope、peer cooperation、receiver admission、lease 或權限不得聯集等內容。
- **理由 2**：故 mechanism_id/mechanism_title 的『HOLON_FEDERATION／Holon 聯邦』與 quote 主要內容錯配，consumer=federate_holon_scope 的能力亦不由 quote 支撐。
- **理由 3**：本件除路由標籤外，decoded_rule/invariant/boundary_statement/failure_modes 均僅逐字摘錄，未另行外推；可改列概念/型別區分路由。

### CAND-E12V3-054 — HOLON_FEDERATION（P-B04）

- **mechanism_title**：原文規則摘錄｜Holon 聯邦
- **quote**：**鑑定：採納作為 TY-UFP 與自治整體生成的工程研究來源；保留 Agent 與 Holon 的型別差異。**
- **suggested_action**：`RECLASSIFY`
- **理由 1**：quote 主文是採納為 TY-UFP 與自治整體生成的『工程研究來源』，並保留 Agent 與 Holon 的型別差異；未述多 Holon 聯邦、scope 聯邦、receiver admission 或跨域協作。
- **理由 2**：HOLON_FEDERATION／Holon 聯邦標籤與 consumer=federate_holon_scope 超出 quote；quote 只足以支撐研究來源候選或 Agent/Holon 型別邊界。
- **理由 3**：decoded 欄位本身僅逐字引用，無額外義務或效果外推。

### CAND-E12V3-063 — HOLON_FEDERATION（P-B04）

- **mechanism_title**：原文規則摘錄｜Holon 聯邦
- **quote**：其中純函數本身不一定具備自治能力，故應區分 Holonic Component 與完整 Autonomous Holon，避免為了統一命名而增加不必要的 Runtime。
- **suggested_action**：`RECLASSIFY`
- **理由 1**：quote 主文是純函數不必具備自治能力，故應區分 Holonic Component 與完整 Autonomous Holon，並避免為統一命名增加 Runtime；沒有聯邦、跨域 scope 或 peer 協作規則。
- **理由 2**：HOLON_FEDERATION／Holon 聯邦與 consumer=federate_holon_scope 無直接原文支撐；內容屬概念區分/型別邊界。
- **理由 3**：decoded 欄位僅逐字摘錄，沒有新增效果；問題在路由標籤錯配。

### CAND-E12V3-067 — HOLON_FEDERATION（P-B04）

- **mechanism_title**：原文規則摘錄｜Holon 聯邦
- **quote**：因此，「Holon 能改善中央控制與無序自治之間的矛盾」具有工程基礎；「Holon 徹底消除全部卡死、失控及失敗」則不是成立的普遍性命題。
- **suggested_action**：`RECLASSIFY`
- **理由 1**：quote 僅主張 Holon 對中央控制與無序自治矛盾有工程基礎，但『徹底消除全部卡死、失控及失敗』不是普遍性命題；沒有聯邦機制、scope、receiver 或 lease 規則。
- **理由 2**：HOLON_FEDERATION／Holon 聯邦標籤及 consumer=federate_holon_scope 不被支撐；主要語意是效益/宣稱上限。
- **理由 3**：decoded 欄位只是逐字摘錄此一主張界線，沒有再外推；應改列 claim ceiling 路由。

### CAND-E12V3-072 — FALSIFIABLE_ORACLE（P-B05）

- **mechanism_title**：原文規則摘錄｜可證偽檢查
- **quote**：**第四，完整自洽與實際運行必須分別裁決。** 本報告已形成核心型別、狀態機、模組責任、反例及 Gate 的候選閉合設計；未取得全經逐句解碼和真實系統收據，不能把候選閉合改稱已驗收閉環。
- **suggested_action**：`RECLASSIFY`
- **理由 1**：quote 主文是『完整自洽與實際運行必須分別裁決』，候選閉合設計在未取得全經逐句解碼與真實系統收據前，不得改稱已驗收閉環；沒有凍結 Oracle、反例測試輸入或可證偽門檻的具體規則。
- **理由 2**：FALSIFIABLE_ORACLE／可證偽檢查與 consumer=check_falsifiable_oracle 的主要能力未被 quote 支撐；『反例及 Gate』僅是名詞列舉。
- **理由 3**：decoded 欄位僅逐字摘錄，未新增外部義務；應改列 claim ceiling 或 fail-closed evidence 路由。

### CAND-E12V3-079 — JIT_RESOURCE_PRIORITY（P-B05）

- **mechanism_title**：原文規則摘錄｜資源優先
- **quote**：|S23-L6360|氣；typed information/resource/capability/evidence flows，不同單位不得混量；§5.4–5.5；D L24400；P；優先上下文|CANDIDATE|
- **suggested_action**：`RECLASSIFY`
- **理由 1**：quote 主要內容是 typed information/resource/capability/evidence flows 與『不同單位不得混量』；沒有候選排序、JIT 優先級、qualified slots 比較或資源調度演算。
- **理由 2**：JIT_RESOURCE_PRIORITY／資源優先與 consumer=plan_jit_priority 無原文支撐；文末『優先上下文』只是檢索 metadata，不是機制規則。
- **理由 3**：decoded 欄位僅逐字摘錄型別流與單位界線；可改列型別契約邊界或數理/單位域界，不應保留 JIT 優先能力。

### CAND-E12V3-098 — JIT_RESOURCE_PRIORITY（P-B06）

- **mechanism_title**：原文規則摘錄｜資源優先
- **quote**：對一般 LLM Agent 則應優先使用有限狀態機、資源預算、離散約束及獨立驗收，而不是強行建立不可證明的連續動力學。
- **suggested_action**：`RECLASSIFY`
- **理由 1**：quote 主文是方法選擇：一般 LLM Agent 宜優先採用有限狀態機、資源預算、離散約束及獨立驗收，而非不可證明的連續動力學；沒有 JIT 候選排序、資源配置或優先佇列規則。
- **理由 2**：JIT_RESOURCE_PRIORITY／資源優先與 consumer=plan_jit_priority 不被支撐；『優先使用』只是架構方法偏好，不是資源調度。
- **理由 3**：decoded 欄位僅逐字摘錄，未外推額外效果；應改列 FSM 程序、型別/離散契約或 claim-ceiling 類路由。

### CAND-E12V3-103 — MULTI_KERNEL_SLOT_LEASE（P-B08）

- **mechanism_title**：原文規則摘錄｜多 Kernel lease
- **quote**：多 Kernel 的邏輯模型不等於必須在單機上同時運行大量獨立 Kernel 程序。
- **suggested_action**：`RECLASSIFY`
- **理由 1**：quote 僅指出『多 Kernel 的邏輯模型』不等於必須在單機同時運行大量獨立 Kernel 程序；完全沒有 slot、lease、fence、receiver admission 或撤權租約規則。
- **理由 2**：MULTI_KERNEL_SLOT_LEASE／多 Kernel lease 與 consumer=bind_slot_lease 的能力沒有 quote 原文支撐；此句只是部署模型的概念區分。
- **理由 3**：decoded 欄位僅逐字摘錄，沒有新增外部義務；應改列非等價守衛類路由。

### CAND-E12V3-104 — MULTI_KERNEL_SLOT_LEASE（P-B08）

- **mechanism_title**：原文規則摘錄｜多 Kernel lease
- **quote**：**鑑定：採納為多 Kernel 責任及協作模式的候選研究來源，不直接將宗教身分固化為 Runtime 權力階層。**
- **suggested_action**：`RECLASSIFY`
- **理由 1**：quote 是將多 Kernel 責任及協作模式採納為候選研究來源，並警告不得把宗教身分固化為 Runtime 權力階層；沒有 slot/lease 綁定、fencing、slot 漂移或 receiver admission。
- **理由 2**：MULTI_KERNEL_SLOT_LEASE／多 Kernel lease 與 consumer=bind_slot_lease 不被 quote 支撐；內容較接近研究候選或權威分欄。
- **理由 3**：decoded 欄位僅逐字摘錄，無額外效果外推。

### CAND-E12V3-107 — MULTI_KERNEL_SLOT_LEASE（P-B08）

- **mechanism_title**：原文規則摘錄｜多 Kernel lease
- **quote**：|S23-L6333|一；39章共同不變量；42章 SWNF profile 任務級多 Kernel 價值協議聯邦；Goal 是輸入；非單一 implementation；§5.3；D L10002–10019；P；優先上下文|CANDIDATE|
- **suggested_action**：`RECLASSIFY`
- **理由 1**：quote 只列 39 章共同不變量、42 章 SWNF profile 任務級多 Kernel 價值協議聯邦、Goal 是輸入、非單一 implementation；沒有 slot、lease、fence、過期/撤權或 receiver admission 規則。
- **理由 2**：MULTI_KERNEL_SLOT_LEASE／多 Kernel lease 與 consumer=bind_slot_lease 不被支撐；『價值協議聯邦』不能推導成槽租約。
- **理由 3**：decoded 欄位僅逐字摘錄該列；應改列價值場治理或 Holon 聯邦類路由（若以『聯邦』為主）。

### CAND-E12V3-119 — TYPED_CONTRACT_BOUNDARY（P-S12）

- **mechanism_title**：原文規則摘錄｜型別規則
- **quote**：第一階段只需要 Python、SQLite、Git、JSON Schema／Pydantic、pytest、Hypothesis、Z3，以及現有原生 Coding Agent。其餘依實際能力缺口逐步接入。
- **suggested_action**：`DROP`
- **理由 1**：quote 主文是第一階段工具清單（Python、SQLite、Git、JSON Schema/Pydantic、pytest、Hypothesis、Z3、現有 Coding Agent），其餘再依實際能力缺口逐步接入；沒有 typed contract 邊界、schema_ref registry、跨記錄不變量或型別相容規則。
- **理由 2**：TYPED_CONTRACT_BOUNDARY／型別規則與 consumer=require_typed_contract 只因工具名含 JSON Schema/Pydantic 而被錯配，主要內容是工具鏈/階段採納，不是型別契約邊界。
- **理由 3**：decoded 欄位本身僅逐字摘錄；在現有機制表中無乾淨對應時宜 DROP，或僅在另行改寫為能力缺口/JIT 採納規則後再考慮他列。

### CAND-E12V3-123 — JIT_RESOURCE_PRIORITY（P-S12）

- **mechanism_title**：原文規則摘錄｜資源優先
- **quote**：|S23-L6350|勢；環境/資源/能力/關係/演化形成可達成果優勢，量測 synergy，不等物理能量或數量；§5.4；D L15982、L24401；P；優先上下文|CANDIDATE|
- **suggested_action**：`RECLASSIFY`
- **理由 1**：quote 定義『勢』是環境、資源、能力、關係與演化形成可達成果優勢並量測 synergy，且『不等物理能量或數量』；沒有候選排序、JIT 分配、qualified slots 或資源優先演算。
- **理由 2**：JIT_RESOURCE_PRIORITY／資源優先與 consumer=plan_jit_priority 無原文支撐；文末『優先上下文』是 metadata 而非規則。
- **理由 3**：decoded 欄位僅逐字摘錄此概念與界線；應改列非等價守衛或價值場概念路由。

## 逐機制摘要

| mechanism_id | reviewed | pass | flagged | flagged_ids |
|---|---:|---:|---:|---|
| NON_EQUIVALENCE_GUARD | 12 | 12 | 0 | — |
| AUTHORITY_SEPARATION | 6 | 6 | 0 | — |
| PROFILE_NAMESPACE_ROUTING | 5 | 5 | 0 | — |
| RIGHTS_PRIVATE_ISOLATION | 2 | 2 | 0 | — |
| RESEARCH_CANDIDATE_ONLY | 9 | 9 | 0 | — |
| FAIL_CLOSED_EVIDENCE | 15 | 15 | 0 | — |
| EFFECT_RECONCILIATION | 14 | 14 | 0 | — |
| JIT_RESOURCE_PRIORITY | 5 | 2 | 3 | CAND-E12V3-079, CAND-E12V3-098, CAND-E12V3-123 |
| SOURCE_SPAN_BINDING | 3 | 3 | 0 | — |
| APPEND_ONLY_LINEAGE | 5 | 5 | 0 | — |
| FALSIFIABLE_ORACLE | 4 | 3 | 1 | CAND-E12V3-072 |
| PROMOTION_SEPARATION | 2 | 2 | 0 | — |
| HOLON_FEDERATION | 16 | 12 | 4 | CAND-E12V3-051, CAND-E12V3-054, CAND-E12V3-063, CAND-E12V3-067 |
| VALUE_FIELD_GOVERNANCE | 4 | 4 | 0 | — |
| FSM_PROC | 2 | 2 | 0 | — |
| RECEIVER_CONSUMER_BINDING | 2 | 2 | 0 | — |
| TYPED_CONTRACT_BOUNDARY | 5 | 4 | 1 | CAND-E12V3-119 |
| REVERSE_TRACEABILITY | 1 | 1 | 0 | — |
| TYPED_EDGE_STALE_CLOSURE | 1 | 1 | 0 | — |
| MULTI_KERNEL_SLOT_LEASE | 8 | 5 | 3 | CAND-E12V3-103, CAND-E12V3-104, CAND-E12V3-107 |
| MATH_DOMAIN_GUARD | 5 | 5 | 0 | — |
| CLAIM_CEILING_GUARD | 1 | 1 | 0 | — |
| INDEPENDENT_EVIDENCE_QUORUM | 1 | 1 | 0 | — |

## 範圍備註

- `profile_id` 與 `profile_application.profile_id` 128/128 一致；profile_application 均僅稱路由候選，未宣稱原典全文、產品資格或外部效果。
- PASS 件之 decoded_rule／invariant／boundary_statement／failure_modes 均僅引用 quote 子串、標示 span 或進行本機候選/失敗檢查，未見新增義務、效果、升格或 consumer 能力。
