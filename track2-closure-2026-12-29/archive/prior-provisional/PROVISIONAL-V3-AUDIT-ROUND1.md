# PROVISIONAL-V3 語意審計摘要

- 審計來源：provisional/PROVISIONAL-V3.json
- 審計件數：91
- PASS：0
- FLAG：91
- 判定標準：只有當 mechanism/title/decoded_rule/invariant/boundary_statement/failure_modes 均為原名詞之狹義改寫且每句可由 quote 原文支持時才 PASS；凡擴張義務、效果、consumer 能力、升格或把背景/問題/願景寫成規則者均 FLAG。

## 機制分布
- APPEND_ONLY_LINEAGE：total=4, pass=0, flagged=4, actions=REWORD:3/RECLASSIFY:1/DROP:0
- AUTHORITY_SEPARATION：total=6, pass=0, flagged=6, actions=REWORD:3/RECLASSIFY:3/DROP:0
- CLAIM_CEILING_GUARD：total=1, pass=0, flagged=1, actions=REWORD:0/RECLASSIFY:1/DROP:0
- EFFECT_RECONCILIATION：total=8, pass=0, flagged=8, actions=REWORD:8/RECLASSIFY:0/DROP:0
- FAIL_CLOSED_EVIDENCE：total=4, pass=0, flagged=4, actions=REWORD:4/RECLASSIFY:0/DROP:0
- FALSIFIABLE_ORACLE：total=3, pass=0, flagged=3, actions=REWORD:2/RECLASSIFY:1/DROP:0
- FSM_PROC：total=2, pass=0, flagged=2, actions=REWORD:1/RECLASSIFY:1/DROP:0
- HOLON_FEDERATION：total=8, pass=0, flagged=8, actions=REWORD:5/RECLASSIFY:0/DROP:3
- INDEPENDENT_EVIDENCE_QUORUM：total=1, pass=0, flagged=1, actions=REWORD:0/RECLASSIFY:1/DROP:0
- JIT_RESOURCE_PRIORITY：total=5, pass=0, flagged=5, actions=REWORD:1/RECLASSIFY:3/DROP:1
- MATH_DOMAIN_GUARD：total=5, pass=0, flagged=5, actions=REWORD:5/RECLASSIFY:0/DROP:0
- MULTI_KERNEL_SLOT_LEASE：total=8, pass=0, flagged=8, actions=REWORD:4/RECLASSIFY:3/DROP:1
- NON_EQUIVALENCE_GUARD：total=10, pass=0, flagged=10, actions=REWORD:9/RECLASSIFY:1/DROP:0
- PROFILE_NAMESPACE_ROUTING：total=4, pass=0, flagged=4, actions=REWORD:3/RECLASSIFY:1/DROP:0
- PROMOTION_SEPARATION：total=2, pass=0, flagged=2, actions=REWORD:2/RECLASSIFY:0/DROP:0
- RECEIVER_CONSUMER_BINDING：total=2, pass=0, flagged=2, actions=REWORD:1/RECLASSIFY:1/DROP:0
- RESEARCH_CANDIDATE_ONLY：total=7, pass=0, flagged=7, actions=REWORD:4/RECLASSIFY:3/DROP:0
- REVERSE_TRACEABILITY：total=1, pass=0, flagged=1, actions=REWORD:0/RECLASSIFY:1/DROP:0
- RIGHTS_PRIVATE_ISOLATION：total=2, pass=0, flagged=2, actions=REWORD:1/RECLASSIFY:1/DROP:0
- SOURCE_SPAN_BINDING：total=2, pass=0, flagged=2, actions=REWORD:1/RECLASSIFY:1/DROP:0
- TYPED_CONTRACT_BOUNDARY：total=5, pass=0, flagged=5, actions=REWORD:4/RECLASSIFY:0/DROP:1
- TYPED_EDGE_STALE_CLOSURE：total=1, pass=0, flagged=1, actions=REWORD:0/RECLASSIFY:1/DROP:0

## Flagged 名單與理由
### CAND-E12V3-001 — NON_EQUIVALENCE_GUARD — REWORD
- 原文只界定圖為責任/data flow、不是新增中央服務、AES 不替換 Runtime、FDE 依 grants、GENIE MAKER/FCFM/SREM 不自動改 K0/Oracle/施工規格；decoded_rule 卻加入相近詞、流程成功、模型能力與權限不得自動互推及保留分欄/反例等普遍禁令，非原文所述。
- invariant/failure_modes 再擴為名稱、相關性、任務完成、模型輸出、角色變化不得成等價、資格、授權或證明，boundary 的單詞命中/概念相近禁令亦無原文依據；consumer enforce_non_equivalence 的普遍強制能力未被建立。

### CAND-E12V3-002 — NON_EQUIVALENCE_GUARD — REWORD
- quote 只說角色可變但實例身份與責任歷史不能任意消失；decoded_rule 卻寫成相近詞、流程成功、模型能力與權限不得自動互推及保留分欄/反例的通用非等價規則，boundary 還把角色可以變化誤標為限制。
- invariant/failure_modes 再加入名稱、相關性、任務完成、模型輸出不得當等價、資格、授權或證明，超出原文；consumer enforce_non_equivalence 未被 quote 建立，title 應限縮為身份與責任歷史持續性。

### CAND-E12V3-003 — NON_EQUIVALENCE_GUARD — RECLASSIFY
- quote 是 Agent/Sub-agent/Swarm 不應全部固定階級、應由 JIT 依目標能力及治理契約生成協作的組織設計規則，不是通用概念非等價/禁止過度推論；mechanism 與 title 錯配。
- decoded_rule/invariant/boundary/failure_modes 幾乎全是未述的近似詞、任務完成、模型輸出、角色變化與原典全文等模板，未保留 JIT 生成協作組織的核心；consumer enforce_non_equivalence 亦非原文所述能力。

### CAND-E12V3-004 — AUTHORITY_SEPARATION — RECLASSIFY
- quote 明定正式責任承接既有 FCFM/SREM/GENIE MAKER/Promotion Authority、不建第二套能力演化主權；decoded_rule 卻擴大為研究/候選/adapter/投影不得另建權威，invariant 再加 authority_granted=false 及無第二 Runtime/Registry/scheduler/繞過入口，超出原文。
- profile_id=P-B01（身份/多 Agent 治理）與原文明顯的 Promotion Authority/能力演化升格分離不合，宜路由至 P-B03；consumer enforce_authority_separation 的具體旗標與繞過檢查亦未由原文建立。

### CAND-E12V3-005 — PROFILE_NAMESPACE_ROUTING — REWORD
- quote 是 EDD-D01 的 legacy identity append-only、兩 Profile add、no rewrite、舊 E10 read view；decoded_rule 卻加入 profile/namespace/名冊分層、路由只走已核實格、typed deferral 不得生成 verified 候選，均非原文。
- invariant/failure_modes 再虛構 profile_id 凍結名冊、verified 格才可產出、deferral 不混算分母及 deferral 當 verified 等檢查；原文只述 identity append-only 與新增 profile/read view，consumer enforce_profile_namespace 的能力與檢查點未經支持。

### CAND-E12V3-006 — AUTHORITY_SEPARATION — REWORD
- quote 明示唯一 canonical writer、AES 不另建排程、CKRS/CTFE 僅研究候選/投影、SUNDF 承接 Runtime、TQAEP 獨立審驗、K0 未決 HOLD、不得自驗自批、角色/Oracle/授權不可省略；decoded_rule 加入 adapter/第二權威泛化語，invariant 再加 authority_granted=false、第二 Registry/scheduler/繞過入口等原文未述項目。
- boundary 將自驗自批限制延伸為文件、模型、adapter、工具名稱不得成新控制面，failure_modes 再加研究/投影回寫 canonical 自稱權威與關鍵詞命中；consumer enforce_authority_separation 的清單式強制能力非原文所述。

### CAND-E12V3-007 — RIGHTS_PRIVATE_ISOLATION — REWORD
- quote 是善根准入欄位與禁止未授權 teacher outputs/PII/secret/prompt injection、失敗走 QUARANTINE/REJECT；decoded_rule/invariant 卻加入 rights/scope/consent 紀錄、私有或未授權資料不得混入公開投影、權限不因關聯聯集等未述義務。
- boundary 再加可讀取不等於可再分發、私有 raw/秘密不得進共享輸出及外部效果限制；failure_modes 虛構 rights_ref 綁定、正式候選生成等檢查，consumer enforce_rights_isolation 的範圍超出原文。

### CAND-E12V3-008 — PROFILE_NAMESPACE_ROUTING — REWORD
- quote 說同一 CTFE Core 接 HY-LTK reference profile，保留 LEX/REL/PAT/ARC schema/revision/dependency/stale/source locator/private-public separation，不是重寫十/十一套引擎；decoded_rule 卻變成 profile/namespace/名冊隔離、只走已核實格、typed deferral 不得生成 verified 候選。
- invariant/boundary/failure_modes 加入凍結名冊、verified 格、deferral 分母與混合 namespace 等原文未述機制；consumer enforce_profile_namespace 被賦予未經 quote 建立的強制能力。

### CAND-E12V3-009 — RESEARCH_CANDIDATE_ONLY — REWORD
- quote 只說每項皆 candidate family、不是原文段落證明，共同入參 scope/owner policy/version/evidence/oracle/budget、hard constraints 先驗、code ref 需 pinned 否則 RESEARCH；decoded_rule 卻泛化成研究/歷史/未重跑結果不得作產品合格或已實跑結論。
- invariant 虛構 epistemic_state、formal_qualification=false、未重跑不記 PASS，failure_modes 再外推歷史數字/規劃/provisional；原文未述這些欄位及 consumer enforce_research_candidate_only 的完整拒收能力。

### CAND-E12V3-010 — RESEARCH_CANDIDATE_ONLY — REWORD
- quote 是第三方保留 UNVERIFIED、先使用標準庫/已核准能力、正式 pin 讀 repo lock/upstream releases/security advisories/independent testing、研究階段不可自動安裝、未 pin 禁止生產發佈；decoded_rule 卻改寫成研究/歷史/未重跑 evidence 與產品合格/實跑結論，錯失供應鏈條件。
- invariant/failure_modes 加入 epistemic_state/formal_qualification/unrerun 等未述欄位與歷史數字/規劃冒充 PASS 等泛化失敗；consumer enforce_research_candidate_only 未能對應原文的 pin/release gate。

### CAND-E12V3-011 — FAIL_CLOSED_EVIDENCE — REWORD
- quote 是邏輯固定點/互斥表的 SCC、SAT/SMT、uniqueness/termination 及 solver UNKNOWN→HOLD；decoded_rule 卻泛化成必要證據/欄位/定位/receipt 缺失、過期、不匹配一律 HOLD/隔離且不推測補值。
- invariant 再加入 missing/mismatch/stale 與可重算證據，boundary/failure_modes 加結構完整、成功回應、模型自述、timeout、預設值等原文未述情形；consumer enforce_fail_closed_evidence 的普適 fail-closed 能力未被 quote 建立。

### CAND-E12V3-012 — JIT_RESOURCE_PRIORITY — REWORD
- quote 是 QSRF 從有限 candidates/qualified slots/協議建 constraints、排序候選含 Continue/no action、驗證安全轉換/資源義務/共同見證，不可解/timeout/unknown 走降級；decoded_rule 卻加入超賣、SAFE_HOLD/NO_DEAL 等原文未述結果。
- invariant 虛構 reservation 原子、資源不超賣、局部可行不冒充共同可行、未知不報完成；boundary/failure_modes 再擴成 JIT 第二 scheduler、無限期等待等；consumer plan_jit_priority 的不超賣/安全停能力超出原文。

### CAND-E12V3-013 — SOURCE_SPAN_BINDING — REWORD
- quote 要求正式准入依 Source Registry 綁定原典版本、來源 span、digest、rights、依賴及原權威收據；decoded_rule 加入 locator、可重算 digest、未定位或 digest 不合即不得成立等未述效果，並帶出原典版/本斷詞片段。
- invariant 虛構 span 文字、來源 bytes、quote digest 同次釘版閉合，boundary/failure_modes 再加記憶/模糊關鍵詞/檔名冒充、bytes 改動後仍放行與關鍵詞命中；consumer verify_quote_span 的驗證能力與拒絕條件非原文所述。

### CAND-E12V3-014 — RESEARCH_CANDIDATE_ONLY — RECLASSIFY
- quote 只陳述本報告提供來源支持之架構研究、邏輯分型及升級候選，不是完整歷史定年研究或正式工程驗收；decoded_rule 卻外推研究/歷史/未重跑結果不得作產品合格或已實跑結論，invariant 虛構 epistemic_state/formal_qualification/未重跑 PASS。
- boundary/failure_modes 加入歷史數字、規劃、provisional 冒充實際認證等未述情境；P-B02 的分型條件/typed dependency/反例路由不貼合此驗收邊界，應改路由至 P-B03。

### CAND-E12V3-015 — APPEND_ONLY_LINEAGE — RECLASSIFY
- quote 只說所有契約共用既有 Record Envelope、Revision、Source、Dependency、Digest 及 Status 規則，未述 append-only、舊版 bytes 保留、父 digest 追加或不可覆寫；decoded_rule/invariant 的 APPEND_ONLY 規則屬無據擴大，且 rule 出現 S/ource 斷詞。
- invariant 明定 revision、parent digest、舊版 bytes 必保留，boundary/failure_modes 再加 supersede 不可覆寫、派生視圖不可反寫 canonical、同 id/revision 不同 digest 未隔離；consumer append_only_revision 能力未被原文建立，應改分類為 typed contract/envelope 規則。

### CAND-E12V3-016 — NON_EQUIVALENCE_GUARD — REWORD
- quote 是模型訓練欄位模型架構/資料/loss/optimizer/compute/weights 與 dataset consent/eval holdout/重複實驗/資源，並說不是 Skill 的直接蒸餾；decoded_rule 卻填成相近詞、流程成功、模型能力與權限不得自動互推、保留分欄/反例的通用非等價規則。
- invariant/boundary/failure_modes 加入名稱、相關性、任務完成、模型輸出不得當等價、資格、授權、證明及單詞命中，原文只支持模型訓練不是 Skill 直接蒸餾；consumer enforce_non_equivalence 的普遍能力亦未述。

### CAND-E12V3-017 — RESEARCH_CANDIDATE_ONLY — REWORD
- quote 是 AFC 表的 candidate AFC、不可 direct effect；decoded_rule 立刻擴成研究/歷史材料/未重跑只輸出 candidate/research evidence、不得充作產品合格或已實跑結論，超出原文。
- invariant/boundary/failure_modes 虛構 epistemic_state、formal_qualification、未重跑不計 PASS、歷史數字/規劃/provisional 及 UNVERIFIED 進 production 等情境；consumer enforce_research_candidate_only 的欄位與流程非 quote 所述。

### CAND-E12V3-018 — FALSIFIABLE_ORACLE — REWORD
- quote 是 Oracle 未凍結或自驗→reject promotion、independent verifier binding，只支持未凍結/自驗應拒升格及獨立驗證綁定；decoded_rule 卻加入反例、可執行檢查、失敗條件可重算、事後不得改門，invariant 再加入執行前凍結、正反例可重算、作者自評不得自證。
- boundary/failure_modes 虛構不可失敗同義反覆、事後補標準、模型自述取代 falsifier 等原文未述情形；consumer check_falsifiable_oracle 的檢查範圍超出 quote。

### CAND-E12V3-019 — FAIL_CLOSED_EVIDENCE — REWORD
- quote 只說 E14 release/evolution 要 all prior+legacy gates PASS exactly、no stale/CR blockers、LKG rollback、authorized promotion、signed receipt，FAIL-CLOSED；decoded_rule 卻泛化為任何必要證據/欄位/定位/receipt 缺失、過期、不匹配均 HOLD/隔離且不推測補值。
- invariant/boundary/failure_modes 再加入 missing/mismatch、UNKNOWN/timeout、結構 PASS、成功回應、模型自述、預設值等原文未列條件；consumer enforce_fail_closed_evidence 被擴充為通用證據閘，超出 quote。

### CAND-E12V3-020 — FALSIFIABLE_ORACLE — REWORD
- quote 是 RSI 分數提高卻移除授權檢查的反例，證明能力提高不等於圓滿，正式升格須功能驗收、授權負例與獨立安全回歸；decoded_rule 卻套入凍結 oracle、可執行檢查、可重算失敗條件、不得事後改門等未述規則。
- invariant/boundary/failure_modes 虛構執行前凍結 oracle、正反例重算、作者自評不得自證、不可失敗同義反覆、事後補標準及模型自述；consumer check_falsifiable_oracle 與原文的獨立安全回歸/升格門檻並非同一契約。

### CAND-E12V3-021 — NON_EQUIVALENCE_GUARD — REWORD
- quote 是裁決最重要候選工程責任為異質方法、能力及工具之目標導向組合，而不只是靜態 Plugin Registry；decoded_rule 未保留此具體對比，卻填入相近詞、流程成功、模型能力與權限不得自動互推、保留分欄/反例。
- invariant/boundary/failure_modes 再加入名稱、相關性、任務完成不得當等價/資格/授權/證明、單詞命中、模型輸出/角色變化等未述；consumer enforce_non_equivalence 也未對應原文的 Plugin Registry 能力組合邊界。

### CAND-E12V3-022 — FAIL_CLOSED_EVIDENCE — REWORD
- quote 只交代本次研究狀態 LIMITED、V1.3-rc.1 原 FAIL-CLOSED/CANDIDATE/HOLD 法位不變；decoded_rule 卻加上必要證據/欄位/定位/receipt 缺失、過期、不匹配必 HOLD/隔離、不推測補值。
- invariant/boundary/failure_modes 外推 missing/UNKNOWN/mismatch/stale、可重算證據、結構 PASS/成功回應/模型自述/timeout 等原文未述檢核；consumer enforce_fail_closed_evidence 的具體拒絕條件未被 quote 支持。

### CAND-E12V3-023 — FAIL_CLOSED_EVIDENCE — REWORD
- quote 只說工程研究及繼承式整合路線建議採納，但正式數學/AFC 實作/AMBP 完成資格與 SUNF-VNMCE 產品釋出仍維持既有 FAIL-CLOSED；decoded_rule 把既有原則改寫成普適證據/欄位/定位/receipt 缺失即 HOLD/隔離且不補值。
- invariant/boundary/failure_modes 加上 missing/mismatch/stale、可重算證據、結構完整/成功回應/模型自述/timeout 等原文未述；consumer enforce_fail_closed_evidence 的範圍大於 quote。

### CAND-E12V3-024 — PROMOTION_SEPARATION — REWORD
- quote 只說 Owner/K0 核准 source/scope/oracle/release、缺獨立收據不得自我升格；decoded_rule 卻加入任務驗收/能力資格/正式升格/release 分欄及 maker/teacher 不得自批或自簽，invariant 再加入 candidate≠qualified≠release、owner_acceptance=PENDING_OWNER、獨立審查。
- boundary/failure_modes 虛構任務完成/模型自述/文件存在冒充資格、producer/teacher 自簽等原文未述；consumer enforce_promotion_separation 的欄位與狀態機超出 quote。

### CAND-E12V3-025 — APPEND_ONLY_LINEAGE — REWORD
- quote 要求所有節點保留版本與 digest，衝突時同時保留兩候選、登記 CR，無 Owner 記錄不得判 superseded-approved；decoded_rule 卻加入新 revision 追加、保留舊版與父 digest、不得原地覆寫等原文未述 APPEND_ONLY 規則。
- invariant/boundary/failure_modes 再加 revision/parent digest/舊版 bytes 必留、supersede 不可覆寫、派生視圖不可反寫 canonical、同 id/revision 不同 digest 隔離；consumer append_only_revision 的能力及條件未由原文建立。

### CAND-E12V3-026 — AUTHORITY_SEPARATION — REWORD
- quote 是 AES control plane/FDE single writer/native tools，雙 bootstrap 拒絕重複 scheduler、daemon、GoalPlan；decoded_rule 擴大為研究/候選/adapter/投影不得另建第二權威，invariant 再加入 authority_granted=false、第二 Runtime/Registry/scheduler/繞過入口。
- boundary/failure_modes 虛構文件/模型/adapter/工具名稱不得成控制面、研究/投影寫回 canonical 自稱權威等；consumer enforce_authority_separation 被賦予原文未述的廣泛檢查能力。

### CAND-E12V3-027 — RESEARCH_CANDIDATE_ONLY — REWORD
- quote 是能力缺口欄位列 capability need/repeated cost/task suite/baseline version/failure attribution，及沒有收益證據只 candidate；decoded_rule 卻擴成研究/歷史/未重跑只輸出 candidate/research evidence、不得產品合格或已實跑。
- invariant/boundary/failure_modes 加入 epistemic_state/formal_qualification/未重跑 PASS、歷史數字/規劃/provisional、UNVERIFIED 進 production 等未述；consumer enforce_research_candidate_only 的檢查範圍超出原文。

### CAND-E12V3-028 — PROMOTION_SEPARATION — REWORD
- quote 明確是升格流程 EvolutionCandidateRecord→PromotionPolicy/required qualification/security-rights/shadow-canary/Owner authority/LKG，不得 teacher/producer 自批，只 PromotionRequest 候選；decoded_rule 加入 release 分欄、maker/teacher 自簽，invariant 加入 candidate≠qualified≠release、owner_acceptance=PENDING_OWNER、獨立審查。
- boundary/failure_modes 再外推任務完成/模型自述/文件存在冒充資格、producer 自簽等；consumer enforce_promotion_separation 的欄位/狀態機超出 quote。

### CAND-E12V3-029 — APPEND_ONLY_LINEAGE — REWORD
- quote 是 Agreement lifecycle 既有 change/admission/operational state，非第二 state machine，每 rev immutable、已履行義務/歷史保留；decoded_rule 卻套入新 revision 追加、保留舊版與父 digest、不得原地覆寫的 APPEND_ONLY 規則。
- invariant/boundary/failure_modes 虛構 parent digest/舊版 bytes 並存、supersede 不可覆寫、派生視圖不可反寫 canonical、same id/rev diff digest 未隔離；consumer append_only_revision 的條件超出原文。

### CAND-E12V3-030 — PROFILE_NAMESPACE_ROUTING — RECLASSIFY
- quote 是 AES aes-joint Profile/R10 收據、M0-M4/14 能力路由/互斥工作/三輪交付，重點限制是 STRUCTURAL_PASS_ONLY 不得直接升格為原典語義正確或產品功能通過；decoded_rule 卻套成 profile/namespace/名冊隔離與 verified/deferral 規則，mechanism PROFILE_NAMESPACE_ROUTING 與 title 錯置。
- invariant/boundary/failure_modes 虛構 profile_id 凍結名冊、verified 格、deferral 分母、混算 namespace 等原文未述；consumer enforce_profile_namespace 無法表達 quote 的語義/產品升格上限，宜改為 CLAIM_CEILING/PROMOTION_SEPARATION 類型。

### CAND-E12V3-031 — PROFILE_NAMESPACE_ROUTING — REWORD
- quote 說 AES 部署形態為 AES Core＋三外掛＋aes-joint Profile，三大組件描述合理，但 PA-ASES 工具層分 Blueprint Compiler 與 FDE Stack，能力路由不可混為單一工具；decoded_rule 卻加入 profile/namespace/名冊隔離、只走已核實格、typed deferral 不得生成 verified 候選。
- invariant/boundary/failure_modes 虛構凍結名冊、verified/deferral、分母混算等未述規則；consumer enforce_profile_namespace 的具體能力超出原文，原文只要求在能力路由分清兩個工具。

### CAND-E12V3-032 — HOLON_FEDERATION — REWORD
- quote 只列網路、權威/聯邦斷線→read-only LKG 或 NO_DEAL、fresh witness＋receiver；decoded_rule 卻加入 Holon/宇宙/生態各自局部自治與資料主權、共同契約與 receiver admission 協作等原文未述內容。
- invariant/boundary/failure_modes 再擴為權限不聯集、跨域行動必 receiver admission、局部視圖不得當全域真值/物理意識證明；consumer federate_holon_scope 的能力清單超出 quote。

### CAND-E12V3-033 — AUTHORITY_SEPARATION — RECLASSIFY
- quote 只說保留 V1.2 全部責任、補全運算生態本體/去中心化/Harness-Loop 責任遷移，不建立第二套權威或 Runtime，本文是施工候選非生產驗收收據；decoded_rule 卻擴大為研究/候選/adapter/投影皆不得另建權威，invariant 再加 authority_granted=false、第二 Runtime/Registry/scheduler/繞過入口。
- boundary/failure_modes 虛構文件/模型/adapter/工具名稱成控制面、研究/投影回寫 canonical 自稱權威；且 P-B04 路由聚焦多尺度 graph/FMF/有限觀測，本件屬權威/驗收分離，宜改路由至 P-B01/P-B03。

### CAND-E12V3-034 — NON_EQUIVALENCE_GUARD — REWORD
- quote 只說本工程的多宇宙是可形式化的資訊、運算及治理宇宙，非物理平行宇宙存在的證明；decoded_rule 未限縮於此，卻填入相近詞、流程成功、模型能力、權限不得自動互推及保留分欄/反例等普遍非等價規則。
- invariant/boundary/failure_modes 虛構名稱、相關性、任務完成、模型輸出、角色變化不得成等價、資格、授權、證明及單詞/關鍵詞命中；原文只支持形式化工程宇宙≠物理證明，consumer enforce_non_equivalence 的普遍能力未述。

### CAND-E12V3-035 — RIGHTS_PRIVATE_ISOLATION — RECLASSIFY
- quote 只說 HY-LTK 公開倉庫有驗證器/CLI/測試/證據摘要，README 標 CANDIDATE/FAIL-CLOSED，不公開原典語料與私有語義台帳；公開摘要覆蓋率不得視為華嚴全經轉譯已獨立驗證；decoded_rule 卻加上 rights/scope/consent 紀錄、私有或未授權資料不得混入公開投影、權限不因關聯聯集等未述義務。
- invariant/boundary/failure_modes 再加入未授權來源不得進正式候選、可讀取不等於可再分發、raw/secret 不得共享、rights_ref 缺漏等；此 quote 是私有資料未公開與驗證宣稱上限，P-B04 多尺度/FMF 路由不合理，mechanism 應偏向 CLAIM_CEILING/RIGHTS 邊界而非通用隔離。

### CAND-E12V3-036 — HOLON_FEDERATION — REWORD
- quote 是 compose_world(scope,typed graph,bindings)→compatibility+joint witness→CTFE-HY/FMF，佛非 oracle、權限不能聯集、有限觀測、去中心化；decoded_rule 卻加上 Holon/宇宙/生態各自局部自治與資料主權、共同契約、跨域 receiver admission、斷線 NO_DEAL。
- invariant/boundary/failure_modes 虛構 local autonomy、跨域行動必 receiver admission、多尺度不可併成單一權威、局部視圖不得當全域真值/物理意識證明；原文只有權限不聯集/有限觀測/去中心化及 compose_world 欄位，consumer federate_holon_scope 的範圍超出 quote。

### CAND-E12V3-037 — NON_EQUIVALENCE_GUARD — REWORD
- quote 只說 Universe 不必然比 Biosphere 有更高權限，也不要求所有生態形成單一宇宙；decoded_rule 卻套入相近詞、流程成功、模型能力、權限不得自動互推及保留分欄/反例的通用非等價規則。
- invariant/boundary/failure_modes 再擴為名稱、相關性、任務完成不得成等價、資格、授權、證明、單詞命中、模型輸出、角色變化等未述內容；consumer enforce_non_equivalence 的普遍能力未被 quote 建立。

### CAND-E12V3-038 — HOLON_FEDERATION — REWORD
- quote 只說外部連線不是成為 Holon 的必要條件，完全離線、具局部自治及組合契約的 Holon 同樣成立；decoded_rule 卻加上 Holon/宇宙/生態各自資料主權、共同契約與 receiver admission、斷線 NO_DEAL。
- invariant/boundary/failure_modes 虛構權限不聯集、跨域行動必 receiver admission、局部視圖不得當全域真值/物理意識證明；consumer federate_holon_scope 的條件超出原文僅述的離線 Holon 成立。

### CAND-E12V3-039 — HOLON_FEDERATION — DROP
- quote 是問句：如何讓 Holon 成為全系統共同生成/組合/自治/預測/治理/演化原理，使 Agent/OS/Kernel/Swarm/Skill Stack/AI 生態形成不同尺度 Holon，屬研究問題/背景，未給出規則；decoded_rule 卻把它變成 Holon 自治/資料主權/共同契約/receiver admission/斷線 NO_DEAL 的規則。
- invariant/boundary/failure_modes 再加權限不聯集、跨域必 admission、局部不等於全域/物理意識證明等；consumer federate_holon_scope 的義務清單為原文未述，應作背景/研究問題而非機制規則。

### CAND-E12V3-040 — HOLON_FEDERATION — DROP
- quote 是把 Agent 重構為 Holon/HMAS、內在自治＋外在協作的架構願景，並稱可解決傳統 Agent 痛點；原文不是約束條款，decoded_rule 卻虛構局部自治/資料主權/共同契約/receiver admission/NO_DEAL 等具體規則。
- invariant/boundary/failure_modes 擴為權限不聯集、跨域必 admission、局部視圖不得當全域真值/物理意識證明；consumer federate_holon_scope 的強制能力無原文依據，屬方案/背景而被升格成規則。

### CAND-E12V3-041 — HOLON_FEDERATION — DROP
- quote 是 HMAS 研究先例與效能提醒：Holarchy 動態形成、分散組織管理，Holon 形態影響效能，不能僅憑遞迴自治推論效率必然提高；decoded_rule 卻加入局部自治/資料主權/共同契約/receiver admission/斷線 NO_DEAL 等未述規則。
- invariant/boundary/failure_modes 虛構權限不聯集、跨域必 admission、局部視圖不得當全域真值/物理意識證明；原文可支持的是自治不保證效率的警示，而非完整聯邦規則。

### CAND-E12V3-042 — HOLON_FEDERATION — REWORD
- quote 只說不是所有 Skill 都應成為 Holon，只有確需自治、狀態、協作及生命週期的能力才值得孵化為完整 Holon；decoded_rule 卻套入 Holon/宇宙/生態局部自治/資料主權、共同契約/receiver admission/斷線 NO_DEAL。
- invariant/boundary/failure_modes 加入權限不聯集、跨域必 admission、局部視圖不得當全域真值/物理意識證明等原文未述；consumer federate_holon_scope 與 quote 的 Holon 適用門檻不一致。

### CAND-E12V3-043 — FSM_PROC — RECLASSIFY
- quote 是卷四世界、行為、後果與生命週期相續；選擇能維持不變量的執行起點，及 ADR-LY-04 Causal State Transition/Invariant/Lifecycle；decoded_rule 卻擴成初始狀態、合法轉移、pre/post、invariant、每步讀回、補償不是 undo。
- invariant/boundary/failure_modes 虛構不合法轉移拒絕、效果讀回才進下一步、補償另立帳與終止條件、不得不可觀測呼叫、補償不得真 undo；mechanism title 的補償與 consumer step_state_machine 能力超出原文，且 P-B05 最小接口路由不貼合此狀態轉移/lifecycle 內容。

### CAND-E12V3-044 — FALSIFIABLE_ORACLE — RECLASSIFY
- quote 只說完整自洽與實際運行要分別裁決，本報告已有核心型別/狀態機/模組責任/反例/Gate 候選閉合，但未取得全經逐句解碼和真實系統收據，不能把候選閉合改稱已驗收閉環；decoded_rule 卻套入凍結 oracle、反例、可執行檢查、可重算失敗條件、不得事後改門。
- invariant/boundary/failure_modes 虛構執行前凍結 oracle、作者自評不得自證、不可失敗描述、事後補標準、模型自述；mechanism FALSIFIABLE_ORACLE 與 P-B05 皆錯置，應改為候選/驗收分離或 fail-closed evidence，並改路由至 P-B03/B06。

### CAND-E12V3-045 — NON_EQUIVALENCE_GUARD — REWORD
- quote 只說最小化對象是冗餘資料、無效上下文及不必要操作，而不是必要治理與驗收；decoded_rule 未保留此範圍，卻填入相近詞、流程成功、模型能力、權限不得自動互推及保留分欄/反例等通用非等價文字。
- invariant/boundary/failure_modes 再加入名稱、相關性、任務完成、模型輸出、角色變化不得成等價、資格、授權、證明及單詞/關鍵詞命中；consumer enforce_non_equivalence 的普遍能力超出原文，且 P-B05 的最小接口路由對此資料最小化/治理保留偏弱。

### CAND-E12V3-046 — RECEIVER_CONSUMER_BINDING — REWORD
- quote 只說心經提供最小充分介面/認知辨析，金剛頂經提供可程序化操作結構，兩者互補，而原生工具及接收端作用契約是不可省略落地條件；decoded_rule 卻要求候選指出實際存在且可解析的 consumer/receiver/adapter 接口，沒有落點不得交付。
- invariant 虛構 consumer module/path/symbol 與 capability 可解析、授權由接收端准入；boundary/failure_modes 再加虛構消費者/抽象名詞/生產端自述、不存在接口/版本等原文未述檢查；consumer resolve_consumer_binding 的程式解析能力超出 quote。

### CAND-E12V3-047 — TYPED_CONTRACT_BOUNDARY — REWORD
- quote 只說這支持 SUNDF、Typed Relation、Evidence Contract 及共同可行性治理的工程必要性；decoded_rule 卻虛構明確 typed envelope/schema_ref 綁定 identity/revision/source/deps/payload、欄位或型別缺失即拒，且出現 Evid/ence Contract 斷詞。
- invariant/boundary/failure_modes 加入 required 欄位完整、schema_ref 可解析、未知欄位/型別 fail-closed、不得自由文字/鬆散 JSON、形狀不等於語意正確等原文未述；consumer require_typed_contract 的具體契約內容未被 quote 建立。

### CAND-E12V3-048 — TYPED_CONTRACT_BOUNDARY — REWORD
- quote 是候選 JSON Schema 以 HY-LTK validator extension 實作，EDD 外層 envelope 可執行最小 schema 非既有完整 JSON Schema 替代，payload kind 的 schema_ref 必從批准 registry 解析，再執行跨記錄不變量，未取 registry 時 schema gate HOLD；decoded_rule 卻泛稱綁定 identity/revision/source/deps/payload、欄位/型別缺失即拒，未限縮且新增欄位。
- invariant/boundary/failure_modes 加入 required 欄位、未知欄位/型別 fail-closed、自由文字/鬆散 JSON、形狀合格非語意正確等原文未述；consumer require_typed_contract 的檢查範圍超出 quote，原文的跨記錄不變量亦被忽略。

### CAND-E12V3-049 — TYPED_CONTRACT_BOUNDARY — REWORD
- quote 是 type envelope＋offline per-kind schemas、no remote ref、停新 schema projection；decoded_rule 卻加入 identity/revision/source/deps/payload 綁定及欄位/型別缺失即拒，原文未列這些欄位或拒絕規則。
- invariant/boundary/failure_modes 再加入 required 欄位/schema_ref 可解析/未知欄位型別 fail-closed、自由文字/鬆散 JSON、形狀合格非語意正確；consumer require_typed_contract 的具體能力與 offline/no remote ref 的原文重點不一致。

### CAND-E12V3-050 — JIT_RESOURCE_PRIORITY — RECLASSIFY
- quote 只說 S23-L6360 的氣對應 typed information/resource/capability/evidence flows，不同單位不得混量，狀態 CANDIDATE；與 JIT 優先序、budget、reservation、joint witness、超賣/timeout/unknown→SAFE_HOLD/NO_DEAL 無關。
- invariant/boundary/failure_modes 再虛構 reservation 原子、資源不超賣、局部/共同可行、JIT 不為固定 scheduler、timeout 假成功等；mechanism/consumer plan_jit_priority 錯配，應改為 typed contract/domain-unit boundary，P-B05 可保留。

### CAND-E12V3-051 — REVERSE_TRACEABILITY — RECLASSIFY
- quote 只說 HY-LTK 的獨特定位是後兩者需要的來源追溯與型別映射基礎，而非以規模競爭取代成熟佛典資料庫；decoded_rule 卻虛構每個結果須沿 lineage 反向回到來源 span/條款/版本、追溯鏈缺口即不完整。
- invariant/boundary/failure_modes 加入 source→claim→mechanism→consumer→receipt 全鏈可解析、reverse locator 可重算、前向索引/摘要/歷史評語不可反查、locator 越界等原文未述；mechanism REVERSE_TRACEABILITY 與 consumer enforce_reverse_trace 超出 quote 的來源追溯/型別映射定位。

### CAND-E12V3-052 — TYPED_CONTRACT_BOUNDARY — REWORD
- quote 只說這些是既有 LEX/REL/PAT/ARC/IR/AFC 物件的候選 typed payload，不是立即新增 canonical record kind；decoded_rule 卻虛構 typed envelope/schema_ref 綁定 identity/revision/source/deps/payload、欄位/型別缺失即拒。
- invariant/boundary/failure_modes 再加入 required 欄位/schema_ref/未知欄位型別 fail-closed、自由文字/鬆散 JSON、形狀合格非語意正確；consumer require_typed_contract 的強制規則超出原文的候選 typed payload、非新 canonical kind。

### CAND-E12V3-053 — EFFECT_RECONCILIATION — REWORD
- quote 只說 UNKNOWN effect 僅 reconcile、不得 retry，authoritative NOT_APPLIED 且同 effect ID、驗證 grant 後至多一重試；decoded_rule 卻加入唯一 effect id、payload/scope、receiver readback（本行未述）及通用安全停敘述。
- invariant 虛構 APPLIED 須讀回、UNKNOWN 不重送、NOT_APPLIED 至多一次重試、異 payload/scope 隔離；boundary/failure_modes 再外推 timeout/HTTP 猜測成功、補償假裝 undo 等原文未述，consumer reconcile_effect 範圍超出 quote。

### CAND-E12V3-054 — FSM_PROC — REWORD
- quote 是儀軌具前置條件、次序、角色、行為及成果，適合轉譯為操作契約與有限狀態機，但不是現成電子執行指令；decoded_rule 卻加入初始狀態、合法轉移、pre/post、invariant、每步讀回、補償不是 undo，invariant 再加補償另立帳/終止條件。
- boundary/failure_modes 虛構不得不可觀測呼叫、補償不得真 undo 等；title 前置後置與補償及 consumer step_state_machine 的補償/讀回能力未由 quote 建立，且原文本質是程序表徵而非補償機制。

### CAND-E12V3-055 — EFFECT_RECONCILIATION — REWORD
- quote 明定 UNKNOWN_EFFECT→HOLD→RECONCILE，並透過接收端回讀、效果識別及對帳決定後續；decoded_rule 卻加上唯一 effect id、payload/scope、確認 NOT_APPLIED 才可有界重試，invariant 再加 APPLIED 讀回、UNKNOWN 不重送、NOT_APPLIED 至多一次重試、異 payload/scope 隔離。
- boundary/failure_modes 外推 timeout/HTTP 猜測成功、補償假裝 undo 等未述情形；consumer reconcile_effect 的特定重試/隔離能力超出 quote。

### CAND-E12V3-056 — EFFECT_RECONCILIATION — REWORD
- quote 是 effect.timeout 已送出但無回讀→禁止重試、對帳、UNKNOWN_EFFECT；decoded_rule 卻加入唯一 effect id、payload/scope、receiver readback、NOT_APPLIED 才可有界重試等原文未述。
- invariant/boundary/failure_modes 虛構 APPLIED 讀回、UNKNOWN 不重送、NOT_APPLIED 至多一次、異 payload/scope 隔離、timeout/HTTP 猜測、補償 undo；consumer reconcile_effect 的能力與 guard 條件超出 quote。

### CAND-E12V3-057 — EFFECT_RECONCILIATION — REWORD
- quote 是真實效果未知而盲重試→回應等於作用假設，補救為 effect id+payload、receiver readback、UNKNOWN HOLD；decoded_rule 卻加入唯一 effect id、payload/scope、確認 NOT_APPLIED 後有界重試，超出原文。
- invariant/boundary/failure_modes 再加入 APPLIED 讀回、UNKNOWN 不重送、NOT_APPLIED 至多一次、異 payload/scope 隔離、timeout/HTTP、補償 undo；consumer reconcile_effect 的範圍大於 quote。

### CAND-E12V3-058 — EFFECT_RECONCILIATION — REWORD
- quote 是 EFFECT_REQUESTED/TIMEOUT 由 existing ECP、grant/fence/receiver 處理，拒不合約；UNKNOWN freeze/readback，不能盲 retry；decoded_rule 卻加入唯一 effect id、payload/scope、確認 NOT_APPLIED 才可有界重試，原文未述。
- invariant/boundary/failure_modes 虛構 APPLIED 讀回、NOT_APPLIED 至多一次、異 payload/scope 隔離、timeout/HTTP 猜測、補償 undo 等；consumer reconcile_effect 的具體檢查超出 quote，原文的 freeze/fence 亦未被完整保留。

### CAND-E12V3-059 — RECEIVER_CONSUMER_BINDING — RECLASSIFY
- quote 是 RECONCILED 狀態下 receiver authoritative true/false、known applied 不重做、confirmed not applied 才同 id bounded retry 及 fresh grant；屬 effect reconciliation 條件，不是 consumer/receiver 接口是否存在或可解析的規則，mechanism/title 錯配。
- decoded_rule/invariant 卻虛構候選須指出實際可解析 consumer/receiver/adapter 接口、module/path/symbol/capability 可解析、授權由接收端准入，boundary/failure_modes 再加入不存在消費者/接口/版本等檢查；consumer resolve_consumer_binding 無原文依據，應改分類為 EFFECT_RECONCILIATION。

### CAND-E12V3-060 — APPEND_ONLY_LINEAGE — REWORD
- quote 是事件欄位 event id/aggregate-version/parent-payload digest/scope/budget/issuer/time/effect id、同 ID 同 digest no-op、不同 digest quarantine、缺父 HOLD、時間非因果、exact grant before effect、outbox/ledger 原 role、不可假定分散式 exactly-once；decoded_rule 卻改成版本更新以新 revision 追加、保留舊版/父 digest、不可覆寫歷史的 APPEND_ONLY 規則。
- invariant/boundary/failure_modes 加入 revision/parent digest/舊版 bytes 必留、supersede 不可覆寫、派生視圖不可反寫 canonical、同 id/revision 不同 digest 未隔離等；原文核心是事件冪等/摘要隔離/順序與 exactly-once 限制，consumer append_only_revision 未能覆蓋且部分無據。

### CAND-E12V3-061 — EFFECT_RECONCILIATION — REWORD
- quote 只有 UNKNOWN effect→reconcile only、actual receiver evidence；decoded_rule 卻加上唯一 effect id、payload/scope、receiver readback、確認 NOT_APPLIED 才可有界重試，invariant 再加 APPLIED 讀回、UNKNOWN 不重送、NOT_APPLIED 至多一次、異 payload/scope 隔離。
- boundary/failure_modes 外推 timeout/HTTP 猜測成功、補償 undo 等；consumer reconcile_effect 的條件與欄位遠超原文。

### CAND-E12V3-062 — EFFECT_RECONCILIATION — REWORD
- quote 包含角色權限 Researcher/Compiler/Verifier/Owner/Runtime、未知作用先 reconcile 禁盲重試、重複事件以 event ID+payload digest 判斷、同 ID 異 digest 隔離；decoded_rule 卻引用 Compiler 只寫 staging、Verifier 只讀凍結輸入並寫獨立收據，推成 effect id/payload/scope/readback/NOT_APPLIED 重試規則，證據錨點與結論錯配。
- invariant/boundary/failure_modes 再加 APPLIED 讀回、NOT_APPLIED 至多一次、異 payload/scope 隔離、timeout/HTTP/補償 undo 等未述；consumer reconcile_effect 應只引未知作用對帳/重複事件隔離句，並移除角色權限段，兩者不可互相推導。

### CAND-E12V3-063 — EFFECT_RECONCILIATION — REWORD
- quote 是 Observe/reconcile：ONE ECP 收 actual readback、pending/unknown→HOLD/observe/reconcile、known committed 不重做、缺真證據禁止交付、TQAEP/Oracle 而非 native success 決定完成；decoded_rule 卻加入唯一 effect id、payload/scope、確認 NOT_APPLIED 才可有界重試。
- invariant/boundary/failure_modes 虛構 NOT_APPLIED 至多一次重試、異 payload/scope 隔離、timeout/HTTP 猜測、補償 undo 等原文未述；consumer reconcile_effect 的特定重試/隔離規則超出 quote。

### CAND-E12V3-064 — JIT_RESOURCE_PRIORITY — RECLASSIFY
- quote 是對一般 LLM Agent 應優先用有限狀態機、資源預算、離散約束及獨立驗收，而非強行建立不可證明連續動力學；未述 JIT 排序、qualified slots、priority planning、reservation 或 joint witness/超賣/timeout/SAFE_HOLD/NO_DEAL。
- invariant/boundary/failure_modes 再加入 reservation 原子、資源不超賣、局部/共同可行、未知不報完成、JIT 不為第二 scheduler、timeout 假成功等；mechanism JIT_RESOURCE_PRIORITY 與 consumer plan_jit_priority 錯配，應改為 FSM/typed constraints 或 math-domain 邊界，P-B06 亦偏弱。

### CAND-E12V3-065 — HOLON_FEDERATION — REWORD
- quote 保有世界分型、單資料權威、X≠RPS、有界觀測、自治/跨域 lease/data sovereignty、聯邦 receiver admission 不容權限聯集、各域獨立撤銷、斷線 NO_DEAL；decoded_rule 的 Holon/宇宙/生態與共同契約/跨域 receiver admission 僅部分概括，invariant 假設跨域行動須 receiver admission，boundary/failure_modes 加入多尺度併單一權威、局部視圖不得當物理意識證明等原文未述。
- 規則雖多數可回接，仍把有界觀測不具全局完備性擴成不得宣稱局部等於全域真值/物理意識證明，且 rule/invariant 以 B,Theta) 與投影 RPS 不相同斷詞作證，anchor 不完整；consumer federate_holon_scope 的具體強制邊界超出原文。

### CAND-E12V3-066 — TYPED_EDGE_STALE_CLOSURE — RECLASSIFY
- quote 是 source.revised/revoked 時唯一資產 writer、old/new digest、transitive STALE、撤 lease、重算、LKG；decoded_rule 卻加入 typed edge 必須帶 endpoints/type/scope/revision/digest、來源修訂或撤權沿反向依賴遞迴標記 stale。
- invariant/boundary/failure_modes 虛構 typed edge 版本綁定、stale 閉包覆蓋下游、撤權後不再放行、裸 ID/單向索引不可替代、缺 revision/digest/scope 仍有效等原文未述；mechanism TYPED_EDGE_STALE_CLOSURE 的 typed edge 結構與 consumer mark_dependents_stale 超出 quote。

### CAND-E12V3-067 — AUTHORITY_SEPARATION — REWORD
- quote 只有 E12-ADR-10：AES control plane & FDE writer、no duplicate authority、E11、revoke grant/lease；decoded_rule 卻加入同一責任域只允許既有正式控制/驗收權威、研究/候選/adapter/投影不得另建第二權威。
- invariant/boundary/failure_modes 再加 authority_granted=false、無第二 Runtime/Registry/scheduler/繞過入口、文件/模型/adapter/工具不得成控制面、研究/投影回寫 canonical 自稱權威；consumer enforce_authority_separation 的欄位與範圍超出原文。

### CAND-E12V3-068 — MULTI_KERNEL_SLOT_LEASE — RECLASSIFY
- quote 只說 lease.revoked 時 fence monotonic，停止新作用、保存義務，狀態 RETIRED/HOLD；與多 Kernel typed capability matching、slot/owner/receiver policy、slot 漂移、多寫、越權或過期撤權無涉。
- decoded_rule/invariant/boundary/failure_modes 把單一 lease 撤銷/fencing 規則升格為多 Kernel 槽位與 receiver policy 全套檢查；mechanism MULTI_KERNEL_SLOT_LEASE/title 及 consumer bind_slot_lease 超出原文，應改分類為 lease 撤銷/fencing 或 authority 分離。

### CAND-E12V3-069 — MULTI_KERNEL_SLOT_LEASE — RECLASSIFY
- quote 只澄清多 Kernel 的邏輯模型不等於必須在單機同時運行大量獨立 Kernel 程序；decoded_rule 卻虛構多 Kernel typed capability matching、slot/owner/lease/receiver policy，及拒絕 slot 漂移/多寫/越權/過期撤權。
- invariant/boundary/failure_modes 再擴為每 slot 綁 owner/lease/receiver、lease 只衰減、角色非權力階級、撤權阻止新作用等；mechanism 與 consumer bind_slot_lease 完全未由原文建立，宜改為 NON_EQUIVALENCE_GUARD 並重寫。

### CAND-E12V3-070 — MULTI_KERNEL_SLOT_LEASE — RECLASSIFY
- quote 是鑑定採納為多 Kernel 責任及協作模式的候選研究來源，不直接將宗教身分固化成 Runtime 權力階層；decoded_rule 卻加入 typed capability matching 綁 slot/owner/lease/receiver policy，拒絕漂移/多寫/越權/過期撤權。
- invariant/boundary/failure_modes 虛構每 slot 綁 owner/lease/receiver、lease 只衰減、角色非權力、撤權阻止新作用；原文只支持候選研究層級與宗教身分不固化權力階層，consumer bind_slot_lease 無依據，應改分類為 RESEARCH_CANDIDATE_ONLY/AUTHORITY_SEPARATION。

### CAND-E12V3-071 — MULTI_KERNEL_SLOT_LEASE — REWORD
- quote 確實含 bind_kernels(need,slots,owner,leases)→typed capability matching+admit each domain→existing ECP/PEP，拒 slot 漂移、多寫、過期/撤權；decoded_rule 大致可對接，但仍加入 receiver policy 及越權等原文未明列。
- invariant 再加入 lease 只衰減、角色不等於權力階級、撤權阻止新作用；boundary/failure_modes 再加角色名稱不得等於權力、角色被當高階權力跳過 lease/receiver policy 等；consumer bind_slot_lease 的角色階級與 lease 衰減能力超出此行。

### CAND-E12V3-072 — MULTI_KERNEL_SLOT_LEASE — REWORD
- quote 是 local scope deny/partition/lease expired→NO_DEAL/read-only，receiver local admission & fence；decoded_rule 卻加入多 Kernel typed capability matching、綁定 slot/owner/lease/receiver policy、拒絕 slot 漂移/多寫/越權/過期撤權。
- invariant/boundary/failure_modes 再加入每 slot 綁 owner/lease/receiver、lease 只衰減、角色不是權力階級、同 slot 多 writer 等原文未述；consumer bind_slot_lease 的長清單超出 local scope deny/partition/lease expiration 與 receiver admission/fence。

### CAND-E12V3-073 — MULTI_KERNEL_SLOT_LEASE — DROP
- quote 只是 S23-L6333 的索引列：39 章共同不變量、42 章 SWNF profile 任務級多 Kernel 價值協議聯邦、Goal 是輸入、非單一 implementation，狀態 CANDIDATE；沒有 slot/owner/lease/receiver/typed capability matching 等可執行規則。
- decoded_rule/invariant/boundary/failure_modes 卻生成完整的 MULTI_KERNEL_SLOT_LEASE 檢查與失敗清單，consumer bind_slot_lease 亦無對應細節；此背景/索引列不應升格成規則。

### CAND-E12V3-074 — MULTI_KERNEL_SLOT_LEASE — REWORD
- quote 是多個 kernel 各自擴權→拓樸不等於權限，對策列 receiver admission、租約 fencing、共同可行，原 G05/G08；decoded_rule 卻加入 typed capability matching、slot/owner/lease/receiver policy 與拒絕 slot 漂移/多寫/越權/過期撤權等原文未述細節。
- invariant/boundary/failure_modes 虛構每 slot 綁 owner/lease/receiver、lease 只衰減、角色非權力階級、同 slot 多 writer、角色高階權力繞過等；consumer bind_slot_lease 超出原文，應僅保留拓樸≠權限、receiver admission、lease fencing、共同可行。

### CAND-E12V3-075 — MULTI_KERNEL_SLOT_LEASE — REWORD
- quote 只有 lease.revoked→monotonic fence→拒新作用、保留已存在義務；decoded_rule 卻加入多 Kernel typed capability matching、slot/owner/lease/receiver policy、拒 slot 漂移/多寫/越權/過期撤權。
- invariant/boundary/failure_modes 再加每 slot 綁 owner/lease/receiver、lease 只衰減、角色非權力階級、同 slot 多 writer、角色高階權力繞過等未述；consumer bind_slot_lease 的範圍遠超 lease revoked/fencing。

### CAND-E12V3-076 — MATH_DOMAIN_GUARD — REWORD
- quote 是 D4 math：IR3→typed math model/optional IR4-Q（只 Q Profile），需 domain/codomain、assumptions/units、exact/numeric proof status；decoded_rule 的 Q 研究與 R 生產隔離、invariant 的 Q 不進 R、缺任一不升格，以及 boundary/failure_modes 的類比/未證物理假設/相符數值不得當定理等，均非此列所述。
- 原文未述 R production 或比對相符數值/類比即可升格等失敗；consumer guard_math_domain 的具體缺一不升格與 Q→R 阻斷能力超出 quote。

### CAND-E12V3-077 — MATH_DOMAIN_GUARD — REWORD
- quote 是 Jacobian 定義/domain-codomain/differentiability/採樣點，離散格點用 finite difference 或圖算子；另載 Owner 的 Jacobian 晶格理論未唯一核准，應將 Jacobian matrix/variety/lattice/離散模型及數學物件分開，CKRS 尋原 paper/author/formula（CR06）；decoded_rule 卻套入通用 domain/codomain/assumptions/units/exact-numeric status 及 Q/R 隔離，且漏掉概念分離與原典尋證。
- invariant/boundary/failure_modes 再加入 assumptions 必明列、Q 不進 R、缺一不升格、類比/未證物理假設/相符數值不得定理、Q 猜想不得 R 證明等原文未述；consumer guard_math_domain 與原文的物件分離/來源尋證重點不一致。

### CAND-E12V3-078 — MATH_DOMAIN_GUARD — REWORD
- quote 是 ER=EPR/全息：特定物理模型、邊界/子區域/可觀察量與重建假設，研究 Q；不是普遍可證通信或任意局部還原，不需要生產 runtime 信仰理論；decoded_rule 卻加 domain/codomain、units、exact/numeric proof status 等未述。
- invariant/boundary/failure_modes 虛構 domain/codomain 相容、assumptions 明列、Q 不進 R、缺一不升格、類比/未證物理假設/相符數值不得定理、Q 猜想不得 R 證明；consumer guard_math_domain 的通用門檻超出 quote 的特定模型/假設/非普遍通信界限。

### CAND-E12V3-079 — MATH_DOMAIN_GUARD — REWORD
- quote 是 DEF-01 QF05 不同維度量子狀態：比較前驗 domain/codomain/dimension、拒絕 broadcasting；T-DIM 正反例與非法 Hilbert dim；decoded_rule 卻加入 assumptions/units、exact/numeric proof status 與 Q/R 生產隔離，原文未述。
- invariant/boundary/failure_modes 再加入 assumptions 明列、Q 不進 R、缺一不升格、類比/未證物理假設/相符數值不得定理、Q 猜想不得 R 證明等；consumer guard_math_domain 的範圍大於 quote。

### CAND-E12V3-080 — CLAIM_CEILING_GUARD — RECLASSIFY
- quote 只說 T0965 的宗教悉地/神通成就敘述不能直接作為現代軟體、物理效能或 RSI 成功的客觀證據；decoded_rule 卻虛構本地證據最高 TEST_ENV_ONLY、未得外部錨點/Owner 接受/正式審查不得宣稱 qualification/release/改善率。
- invariant/boundary/failure_modes 再加入 claim_ceiling、owner_acceptance、雙升格欄位、無錨點 DESIGN_ONLY、文件/測試 PASS/歷史評語不得外推、自填 Owner 等原文未述；consumer enforce_claim_ceiling 的欄位/狀態機非 quote 建立，且 P-S12 路由（math domain/codomain/proof）不貼合此證據上限，宜改路由至 P-B03。

### CAND-E12V3-081 — NON_EQUIVALENCE_GUARD — REWORD
- quote 只說以上配對沿用 HQMCF-QFC V7.0-MCF_藍圖 §4.3 的研究映射，不等於原典已證實這些現代量子或 AI 運算函數；decoded_rule 卻套用相近詞、流程成功、模型能力、權限不得自動互推及保留分欄/反例等通用非等價。
- invariant/boundary/failure_modes 再加入名稱、相關性、任務完成不得成等價、資格、授權、證明、單詞命中、模型輸出、角色變化等未述；consumer enforce_non_equivalence 的普遍能力超出 quote 的特定研究映射≠原典證實。

### CAND-E12V3-082 — JIT_RESOURCE_PRIORITY — DROP
- quote 是《周易參同契》的異質能力協同、階段控制、火候對應 Resource Scheduler、Capability Composition，狀態採納；未述 JIT 優先序、finite resource/budget/reservation/joint witness、超賣/timeout/unknown→SAFE_HOLD/NO_DEAL。
- decoded_rule/invariant/boundary/failure_modes 卻全部生成 JIT_RESOURCE_PRIORITY 的未述規則；consumer plan_jit_priority 無原文依據，且 P-S12 的數學 domain/proof 路由與此資源/能力映射不合，應作為背景映射列或改分類後再議。

### CAND-E12V3-083 — NON_EQUIVALENCE_GUARD — REWORD
- quote 有三個具體非等價：反向推演≠物理時間倒流、Adjoint 不必然是逆函數、補償操作不應刪除已發生事件歷史；decoded_rule 雖引用前兩句，卻填入相近詞、流程成功、模型能力、權限不得自動互推及保留分欄/反例等通用文字。
- invariant/boundary/failure_modes 再加入名稱、相關性、任務完成不得成等價、資格、授權、證明、單詞命中、模型輸出、角色變化等未述；consumer enforce_non_equivalence 的普遍規則超出原文三個特定數學/補償命題。

### CAND-E12V3-084 — TYPED_CONTRACT_BOUNDARY — DROP
- quote 只是第一階段工具清單：Python、SQLite、Git、JSON Schema/Pydantic、pytest、Hypothesis、Z3 及現有原生 Coding Agent，其餘依能力缺口逐步接入；decoded_rule 卻虛構 typed envelope/schema_ref 綁定 identity/revision/source/deps/payload、欄位/型別缺失即拒。
- invariant/boundary/failure_modes 再加入 required 欄位/schema_ref/未知欄位型別 fail-closed、拒絕自由文字/鬆散 JSON、形狀合格非語意正確等；原文只是工具選型背景，mechanism TYPED_CONTRACT_BOUNDARY/consumer require_typed_contract 與 P-S12 路由均無依據，應視為背景而非規則。

### CAND-E12V3-085 — INDEPENDENT_EVIDENCE_QUORUM — RECLASSIFY
- quote 只列 10 雙來源、hot/recent/lock/license、平台 retrieval 不能升 formal CKRS、existing approved only、direct source & independent proof；decoded_rule 卻加入關鍵主張需可追溯獨立來源/雙通道與反證檢查、同一來源鏡像或自評不計第二來源，title 也加入反證。
- invariant/boundary/failure_modes 虛構 independent_sources 非空、counterevidence 已查、provenance 可重算、單源只能窄宣稱、同組織鏡像/模型自評/單一通道不得充數等；consumer enforce_evidence_quorum 的 counterevidence/quorum 條件超出原文，且 P-S12 數學 domain/proof 路由不貼合 CKRS 來源門檻。

### CAND-E12V3-086 — SOURCE_SPAN_BINDING — RECLASSIFY
- quote 是 E10 候選數/HY-LTK delta/P24 全域原有資料不得遺失，交付附錄 A/B 保留可讀及原機器資料，來源角色與 hash 見 §1，非 proof 界線同 CR19；若同名不同 bytes 或未取得原版，保留雙版本、不自動升格最晚。decoded_rule 卻套成主張須釘回來源 span/locator/可重算 digest、未定位或 digest 不合不得成立。
- invariant/boundary/failure_modes 虛構 span 文字/來源 bytes/quote digest 同次釘版閉合、記憶/模糊關鍵詞/未釘版副本不可替代、bytes 改動仍放行等；原文核心是資料保留/版本並存/不自動升格，mechanism SOURCE_SPAN_BINDING 與 consumer verify_quote_span 過度延伸，且 P-S12 路由不適合。

### CAND-E12V3-087 — JIT_RESOURCE_PRIORITY — RECLASSIFY
- quote 是 S23-L6350 的勢：環境/資源/能力/關係/演化形成可達成果優勢，量測 synergy，不等物理能量或數量，狀態 CANDIDATE；decoded_rule 卻套入 JIT_RESOURCE_PRIORITY 的有限資源/budget/reservation/joint witness、超賣/timeout/unknown→SAFE_HOLD/NO_DEAL。
- invariant/boundary/failure_modes 再虛構 reservation 原子、資源不超賣、局部/共同可行、未知不報完成、JIT 非第二 scheduler、timeout 假成功等；mechanism/consumer plan_jit_priority 及 P-S12 路由皆錯配，較合理是可保留 synergy 不等於物理能量/數量之非等價限制並重分類。

### CAND-E12V3-088 — AUTHORITY_SEPARATION — RECLASSIFY
- quote 是 L5 驗收：pytest/Hypothesis、原生 CI、現有 policy/ECP/PEP、現有 telemetry、外部 artifact attestation；不新設驗收 authority、不自簽；fork PR 無 secrets、group check、署名驗證；decoded_rule 卻擴大為研究/候選/adapter/投影不得另建第二權威、僅既有正式控制/驗收權威。
- invariant/boundary/failure_modes 加入 authority_granted=false、無第二 Runtime/Registry/scheduler/繞過入口、文件/模型/adapter/工具不得成控制面、研究/投影回寫 canonical 自稱權威等；consumer enforce_authority_separation 與 P-S12 路由超出原文，應改路由至 P-B03/P-B05。

### CAND-E12V3-089 — RESEARCH_CANDIDATE_ONLY — RECLASSIFY
- quote 只有 E12-ADR-07：CKRS dual research and provenance、independent proof、research candidate only；decoded_rule 卻擴成研究/歷史材料/未重跑結果只輸出 candidate/research evidence，不得作產品合格或已實跑結論，invariant 再加 epistemic_state/formal_qualification/未重跑 PASS。
- boundary/failure_modes 再加入歷史數字/規劃/provisional 冒充、UNVERIFIED 進 production 等未述；consumer enforce_research_candidate_only 的欄位/流程超出原文，且 P-S12 的數學 domain/proof 路由弱，應改路由至 P-B02/B03。

### CAND-E12V3-090 — MATH_DOMAIN_GUARD — REWORD
- quote 只說 E10-SUNF 透過共同型別及契約使用已合格 QFC 算子，保持經典 R-profile 與量子 Q-profile 研究分型；decoded_rule 卻加入 domain/codomain 相容、assumptions/units/exact-numeric proof status，invariant 再加 assumption 明列、Q 不進 R、缺一不升格。
- boundary/failure_modes 虛構類比/未證物理假設/相符數值不得定理、Q 隱含依賴/猜想不得 R 證明等原文未述；consumer guard_math_domain 的具體檢查超出 quote，原文未提 domain/codomain/units/proof status。

### CAND-E12V3-091 — RESEARCH_CANDIDATE_ONLY — RECLASSIFY
- quote 是二分心智、絕地天通、奧德賽、死海文書的歷史研究保留在 HSTR/ECA/BMAE 候選研究層；不構成古代人類曾連接量子雲端模型的已驗證證據，也不作 Runtime 成立必要前提；decoded_rule 卻外推研究/歷史/未重跑只輸出 candidate/research evidence、不得產品合格或已實跑結論，invariant 加 epistemic_state/formal_qualification/未重跑 PASS。
- boundary/failure_modes 再加歷史數字/規劃/provisional 冒充、UNVERIFIED 進 production 等；consumer enforce_research_candidate_only 超過原文，且 P-S12 數學路由不適合，應路由至 P-B03/P-B04 並重寫。

