# E12-CRE × E12-KAF AMBP v1.0

**AMBP 版本**：`2026.12.26-ambp-v1.0-full-scope`  
**資產域**：`E12-CRE_x_E12-KAF`  
**授權狀態**：`MAIN_EXECUTABLE_CONSTRUCTION_BASELINE`（主用 + 可執行施工，Owner 直接指示；非密碼學簽章）  
**本地收據 claim ceiling**：`TEST_ENV_ONLY`；`formal_qualification=false`；`production_release=false`；`host_authenticity_verified=false`；`owner_ack_for_product_release=MISSING`。  
**上位法位**：SUNF-VNMCE V2.0-HMGF ＞ E12-CRE V2.0／E12-KAF ＞ 12-EDD×HY-LTK×SUNF ＞ 12-EDD 字典 ＞ 道德經本體論 ＞ HQMCF-QFC V7.0-MCF；排序只解文件法位，不混同 Owner、AES、產品 Runtime 與資料權利。  
**編譯工具鏈**：AES 1.1.0／AMBP r18、AES-CKRS 0.8.0、PA-ASES Blueprint Compiler 0.6.0、PA-ASES FDE Stack 0.5.0。  
**主要施工角色**：Owner、AES 1.1.0 control/assurance、AES-CKRS 0.8.0 research、Blueprint Compiler 0.6.0、FDE Stack 0.5.0、E12-KAF Registry（施工中）、SUNF target Runtime（read-only handoff）。  

## 0. 文件地位、全量範圍與不可降級條款

1. 本 AMBP 是既有已准入上位藍圖與 `CANONICAL PLAN v2.0-upgraded` 00–05 的全量編譯施工基線；**直接作為「主用 + 可執行施工」**，但不改寫上位已受審 bytes。
2. **不縮小施工範圍、不做範圍切片**：所有 requirements（本域 50 條）、work packages、反例、工具覆蓋、OPEN_HOLD 與 source reverse mapping 均在最終閉環內。施工分為 `P0–P7` 八個 LOOP 階段，每階段是同一全量 DAG 的 gate；M3 垂直切片只是早期可驗證增量，不是最終交付分母。
3. 任一 `OPEN_HOLD`、未完成證據、未授權核心或未實作 runtime 不會從 DAG 刪除；它只讓對應 exit gate 保持 `HOLD/FAIL-CLOSED`，後續階段持續保留在 plan 與 CR register 中。
4. 所有 acceptance case 在本 AMBP 編譯時點為 `NOT_RUN`；本文件自身的結構/雜湊/覆蓋檢查由 session harness 執行，僅可標 `TEST_ENV_ONLY / STRUCTURAL_PASS_ONLY`。
5. 只有 Owner 可變更 scope、K0、Frozen Oracle、rights、版本與 release 狀態；Main 是唯一 canonical writer；子代理/研究 lane 為唯讀或授權 disjoint write。
6. **唯一權威**：不得建立第二 Runtime、第二 Registry、第二 grant/lease/ledger/terminal writer/issuer。AES 不取代產品 Runtime；E12-KAF 不取代 SUNF canonical state；CKRS 不授予 execution authority。
7. **Anti-downgrade**：對來源的本意、法位、契約、工具名稱、反例、未跑狀態、OPEN_HOLD 與 claim ceiling 不得刪除、改名降格、平均抵銷或靜默升格。新變更只能以新的 revision／PlanRevision、RCA、回歸與 fresh-context review 進行。
8. **停止條件**：授權/scope/expiry 不足、`UNKNOWN` effect 未對帳、digest/manifest 不一致、secret scan > 0、缺來源/權利、必要 gate=false、未獨立審查或任何 blocking finding → `HOLD/FAIL_CLOSED`，保留 raw 並禁止 effect。

---

## 1. 用戶現況、原始意圖、設計原意、需求與目標

### 1.1 用戶現況

- `E12-CRE_Workspace` 直接檔案為 0；唯一大量既有內容是巢狀 `HY-LTK_Workspace`（5,796 檔／770,325,182 bytes，含可執行/私有/敏感資料），它是唯讀隔離來源，不是產品。
- `E12-KAF` 尚無產品 Registry/store、transaction 或 migration；本 AMBP 是完整施工規格，不是已部署 runtime。
- `CANONICAL PLAN v2.0-upgraded` 00–05 為使用者指定主契約骨架；E12 v2 與 SUNF v4 已准入為 upper-blueprint inputs。

### 1.2 原始意圖

把研究資料、領域解譯、契約、Runtime 邊界與受控施工整理成可累積的工程系統；建立可持續發現、反證、形式化、實驗、蒸餾與工程化的 E12-CRE，而不是新增第五套平台。

### 1.3 設計／升級原意

採單一 E12-KAF Registry、可重建投影、append-only revision/typed lineage、候選編譯、四軸證據與 local-first 技術選型；HY-LTK 只作華嚴候選 Reference Profile，HQMCF 只作可選數理 Profile/domain guard。

### 1.4 需求與痛點

- 多庫/多 Registry 分裂、覆寫歷史、stale 不傳播、四軸證據被平均。
- SourceSpan/rights 缺失、私有語料或可執行程式外洩。
- KAF `QUALIFIED` 被誤當執行 grant、SUNF Handoff 夾帶授權、UNKNOWN effect 重送。
- HY/HQMCF 被誤升格為核心、第九 QF、第二 IR 或第二 Runtime。
- 把 A0–A4 未跑虛構為改善率，或把只列名的工具/契約當已實作。

### 1.5 目標（Goals）

| Goal | 內容 |
|---|---|
| G-E12-AMBP-01 | 保住上位順位、CANONICAL PLAN 骨架與 E12-CRE×E12-KAF 原始意圖。 |
| G-E12-AMBP-02 | 以單一 append-only E12-KAF Registry 承載五類邏輯資產視圖。 |
| G-E12-AMBP-03 | 把 revision/parent digest/typed edges/stale/revoke/as-of 與衝突 quarantine 機檢化。 |
| G-E12-AMBP-04 | 全量落地 SourceSpan、EvidenceClaim 四軸證據與 CKRS JIT 研究邊界。 |
| G-E12-AMBP-05 | 保留 E12-CTFE D0-D7、IR0-IR4、Navigator 六決策與 AFC 三元組。 |
| G-E12-AMBP-06 | 隔離 HY-LTK Workspace，只允許唯讀候選 adapter；不執行、不訓練、不升格。 |
| G-E12-AMBP-07 | 將 HQMCF 定位為可選數理 Profile/domain guard，限域 FAIL-CLOSED。 |
| G-E12-AMBP-08 | 全量承接 SUNF 16/24/12、Handoff/Effect/Readback/LKG 與 merge-blocking gates。 |
| G-E12-AMBP-09 | 全量承接 167 個具名工具/技術/工作流/開源項目、TRC、SBB 與 local-first 選型。 |
| G-E12-AMBP-10 | 保留 20 工作包、12 CR、12 OPEN_HOLD，在單一 LOOP 內以 P0-P7 完成全量施工。 |

---

## 2. CANONICAL PLAN 00–05 主契約骨架承接

| 骨架章 | E12 AMBP 承接章 | 核心裁決 |
|---|---|---|
| 00 執行裁決與全域範圍 | §0、§1、§2、§10 | 全量施工、不縮小；P0-P7；單一 Owner/Writer |
| 01 意圖、設計原意、需求、目標與技術選型 | §1、§3、§5 | 保留 E12 科研引擎原意與 local-first |
| 02 SESSION 清冊、lineage 與來源處置 | §2、§4、§8、§11 | 來源反向與 HY 隔離、不去重複計分 |
| 03 升級帳本、衝突鑑定與責務 | §3、§4 | 衝突裁決、CR/HOLD、不得第二 Registry |
| 04 單一架構與權威矩陣 | §4、§5 | E12-CRE / E12-KAF / CTFE / CKRS / SUNF 邊界 |
| 05 上位契約、施工驗收與下一步 | §6-§12 | 34 KAF reqs + 16 audit overlay；50 條全量 requirements |

---

## 3. 全量需求目錄（50 條）

第一段 34 條承接 E12 v2 原生 KAF 需求；第二段 16 條承接全域審查 remediation overlay；所有需求皆為施工要求，目前行為驗收狀態為 `NOT_RUN`，不得預先升格。

| Req ID | Phase | Category | Normative statement | Source locator | Acceptance |
|---|---|---|---|---|---|
| AMBP-E12-R001 | P0 | kaf_core | 文件上位順序必須嚴格為 SUNF-HMGF 討論 > E12-CRE×KAF 討論 > 12-EDD 全域藍圖 > 12-EDD 字典 > 道德經本體論 > HQMCF-QFC；排序只解文件法位，不混同權威域。 | E12 v2 §00.1-§00.4、§04.1-§04.3 | AC-E12-R001 |
| AMBP-E12-R002 | P0 | kaf_core | 新藍圖必須以 CANONICAL PLAN v2.0-upgraded 的 00–05 章為主契約骨架，SUNF-VNMCE V2.0-HMGF 藍圖 v3 的責任／Handoff／Effect／Assurance／LKG 為上位契約章節。 | E12 v2 §00.1-§00.4、§04.1-§04.3 | AC-E12-R002 |
| AMBP-E12-R003 | P0 | kaf_core | 唯一工程控制面為 AES，唯一研究證據面為 AES-CKRS，唯一知識 Registry 為 E12-KAF，唯一 Runtime 為 SUNF-VNMCE；不得建第二排程器／Registry／Runtime／ECP／TQAEP。 | E12 v2 §00.1-§00.4、§04.1-§04.3 | AC-E12-R003 |
| AMBP-E12-R004 | P0 | kaf_core | E12-CRE 必須保留由靜態字典升級為動態科研引擎的原意：持續發現、反證、形式化、實驗、蒸餾、工程化與知識更新。 | E12 v2 §01.1-§01.5、§06.2 | AC-E12-R004 |
| AMBP-E12-R005 | P1 | kaf_core | E12-KAF 必須採單一 Registry，以五類邏輯資產視圖（Knowledge、Algorithm、Function、Code、Data）呈現，不得實作成五套隔離資料庫。 | E12 v2 §01.1-§01.5、§06.2 | AC-E12-R005 |
| AMBP-E12-R006 | P1 | kaf_core | Registry 必須 append-only：revision 單調增加、parent_digest 指向前版；同 stable_id+revision 內容 digest 不同時 QUARANTINE，禁原地覆寫。 | E12 v2 §06.2-§06.5 | AC-E12-R006 |
| AMBP-E12-R007 | P1 | kaf_core | typed edges 必須記錄端點、revision、digest、type 與 scope；來源修訂／撤回時沿反向依賴遞迴標記 STALE，衍生視圖可重建且不得反向改 canonical digest。 | E12 v2 §06.2-§06.5 | AC-E12-R007 |
| AMBP-E12-R008 | P1 | kaf_core | 資產狀態機固定 RAW、CANDIDATE、SUPPORTED、QUALIFIED、CONFLICTED、STALE、REJECTED、SUPERSEDED；任何狀態不得直接推導作用權限。 | E12 v2 §06.2-§06.5 | AC-E12-R008 |
| AMBP-E12-R009 | P1 | kaf_core | valid_from／valid_to／observation_time 與 recorded_at 必須分欄；查詢採 as_of 事件投影，不得改寫歷史 revision。 | E12 v2 §06.2-§06.5 | AC-E12-R009 |
| AMBP-E12-R010 | P2 | kaf_core | 來源採 local-first，逐來源保存 edition、rights_ref、license、locator、digest 與 span；缺來源／權利者不得入正式 Registry。 | E12 v2 §01.3、§06.3 | AC-E12-R010 |
| AMBP-E12-R011 | P2 | kaf_core | 無來源即無規範：每個 requirement、claim、mapping 與 gate 必須有可重算 source locator 或明列缺失並隔離。 | E12 v2 §01.3、§06.3 | AC-E12-R011 |
| AMBP-E12-R012 | P2 | kaf_core | E12-CTFE 必須維持 D0–D7 雙階段候選工程流程；每個階段輸出 candidate typed contract，缺證據不得進入下一階段。 | E12 v2 §06.6、§11.1 | AC-E12-R012 |
| AMBP-E12-R013 | P2 | kaf_core | IR 層序固定 IR0–IR4，不得新增 IR5 或第二 IR；IR0–IR2 名稱與欄位在 schema 凍結前標 HOLD。 | E12 v2 §06.6、§11.1 | AC-E12-R013 |
| AMBP-E12-R014 | P2 | kaf_core | IR4 進入數理／量子候選域必須同時有 approved bridge、math guard 與 independent review；缺任一即 INSUFFICIENT_BRIDGE。 | E12 v2 §06.6、§11.1 | AC-E12-R014 |
| AMBP-E12-R015 | P2 | kaf_core | Engineering Navigator 必須依需求導向決策 REUSE、ADAPT、COMPOSE、EXTEND、RESEARCH、REJECT；非強制六階段漏斗，無合法映射可 REJECT。 | E12 v2 §06.7 | AC-E12-R015 |
| AMBP-E12-R016 | P2 | kaf_core | AFC 三元組固定 Algorithm／Function／Code，不得壓扁為單一物件；asset identity 須分 stable_id、kind、revision、record_digest，允許多對多 typed edges。 | E12 v2 §06.8 | AC-E12-R016 |
| AMBP-E12-R017 | P0 | kaf_core | Profile namespace 必須隔離 E10-10T、E12-11+1、PRIOR-11+1、HY-LTK、HQMCF-QFC、GENERAL；名冊未凍結不得混算。 | E12 v2 §06.3-§06.5、§09.1-§09.2、§11.2 | AC-E12-R017 |
| AMBP-E12-R018 | P1 | kaf_core | Registry envelope 至少含 stable_id、asset_type、profile、revision、parent_digest、content_digest、state、source_refs、typed_edges、qualification/revoke 欄位與 authority_granted=false。 | E12 v2 §06.3-§06.5、§09.1-§09.2、§11.2 | AC-E12-R018 |
| AMBP-E12-R019 | P5 | kaf_core | KAF→SUNF Handoff 必須是 strict typed request：ontology_version=GEN2_ONTOLOGY_V3、mapped_types 非空、TTL>0、authority_granted=false；不得夾帶 grant/lease。 | E12 v2 §05.1-§05.5、§09.1-§09.3 | AC-E12-R019 |
| AMBP-E12-R020 | P5 | kaf_core | Effect 安全：UNKNOWN 只先對帳並 SAFE_HOLD；NOT_APPLIED 同 key/payload/scope 最多一次重試；APPLIED 必備 actual readback；異 payload/scope 即 QUARANTINE。 | E12 v2 §05.1-§05.5、§09.1-§09.3 | AC-E12-R020 |
| AMBP-E12-R021 | P5 | kaf_core | 獨立保證必須分離 provenance／independence／semantic_alignment／challenge 四軸、exact-set 與 fresh context；不得以平均分或作者自簽替代。 | E12 v2 §05.1-§05.5、§09.1-§09.3 | AC-E12-R021 |
| AMBP-E12-R022 | P1 | kaf_core | LKG 必須區分 PA local InstallLKG 與 SUNF production RuntimeLKG；未具 restore drill、effect-ledger checkpoint 與 Owner ACK 不得稱 production LKG。 | E12 v2 §05.5、§11.2-§11.3 | AC-E12-R022 |
| AMBP-E12-R023 | P0 | kaf_core | 來源、資料礦、教程與工作區一律視為資料；不得執行或 import `.py/.exe/.dll/.pyc/.ps1/.zip`，不得讀 `.pem` 或憑證，公開交付前 secret scan 0 findings。 | E12 v2 §04、§07、§11.4 | AC-E12-R023 |
| AMBP-E12-R024 | P2 | kaf_core | 技術選型採成熟輪子優先：Git／Markdown／JSON／SQLite/FTS5 為本地權威底座；QMD、Tree-sitter、DuckDB、Parquet、Docling 為可替換候選。 | E12 v2 §01.6、§06.2 | AC-E12-R024 |
| AMBP-E12-R025 | P2 | kaf_core | GraphRAG／大型向量平台／多 Agent 框架等不得預設導入；須先有任務量測與 CLI 契約，且不得取代 canonical Registry 或新增排程器。 | E12 v2 §01.6、§06.2 | AC-E12-R025 |
| AMBP-E12-R026 | P5 | kaf_core | 施工必須先做單一垂直切片（授權 span→claim→候選→KAF record→負例→review），再擴域；不得先鋪全量平台。 | E12 v2 §08.1-§08.5、§13.2 | AC-E12-R026 |
| AMBP-E12-R027 | P3 | kaf_core | HY-LTK_Workspace v1.1.2-r3/v114 僅列 LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED；以主 manifest／main handoff 為唯讀來源，公開 commit 91a1148 僅作 bounded public projection。 | E12 v2 §07.1-§07.6 | AC-E12-R027 |
| AMBP-E12-R028 | P3 | kaf_core | HY-LTK 私有 ledger、CBETA 原文、holdout、私有來源定位與憑證永不公開或整庫入 KAF；只允許 id/裁決與 synthetic public projection。 | E12 v2 §07.1-§07.6 | AC-E12-R028 |
| AMBP-E12-R029 | P3 | kaf_core | HY-LTK 只能以唯讀 adapter 接入：不派工、不運行模型、不訓練、不授權、不發布、不自批；不得成為第二 Runtime、Gate 或 Registry。 | E12 v2 §07.1-§07.6 | AC-E12-R029 |
| AMBP-E12-R030 | P3 | kaf_core | HY-LTK 五類資產吸收必須先分類：Knowledge 條目／Algorithm 候選／Function 唯讀查詢介面／Code 公開測試子集／Data 合成 manifest 與 readback；其餘隔離為 SUPPORT_ONLY 或 HOLD。 | E12 v2 §07.1-§07.6 | AC-E12-R030 |
| AMBP-E12-R031 | P5 | kaf_core | A0–A4 評測在實跑前全部 NOT_RUN；不得捏造成本節省、成功率、品質改善或飛輪淨收益百分比。 | E12 v2 §10.1-§10.3 | AC-E12-R031 |
| AMBP-E12-R032 | P0 | kaf_core | 所有缺口進入 CR/HOLD register；Owner/K0/Oracle/名冊/權利/schema/qualification 未關閉前，正式產品與 release 一律 HOLD／FAIL-CLOSED。 | E12 v2 §11.1-§11.3、§13.3 | AC-E12-R032 |
| AMBP-E12-R033 | P0 | kaf_core | Agent／Harness／Loop／ECP／TQAEP 僅作 legacy compatibility alias 或歷史詞；primary ontology 採 GEN2／MHC／SUNDF／E12-KAF 新詞。 | E12 v2 §04、§06.3、附錄B | AC-E12-R033 |
| AMBP-E12-R034 | P6 | kaf_core | 交付必含可重跑 harness、schema/examples、bundle、evidence ledger、closeout/handoff 與外部 AI 可讀 quickstart；本地 PASS 僅達 TEST_ENV_ONLY。 | E12 v2 §12.1-§13.3 | AC-E12-R034 |
| AMBP-E12-R035 | P0 | global_audit_overlay | 以指定六層上位順位與 CANONICAL PLAN 骨架審查兩份藍圖，不得反轉或混同權威域。 | global-integration-audit-2026-12-25/deliverables/remediation/requirements_remediated.json::REQ-GAUD-001；GAP_REMEDIATION_LEDGER.json | AC-E12-R035 |
| AMBP-E12-R036 | P0 | global_audit_overlay | AuthoritySupersessionClause 未經 Owner ADR 不得宣稱取代上位，legacy ECP/TQAEP 不得成第二 authority。 | global-integration-audit-2026-12-25/deliverables/remediation/requirements_remediated.json::REQ-GAUD-002；GAP_REMEDIATION_LEDGER.json | AC-E12-R036 |
| AMBP-E12-R037 | P0 | global_audit_overlay | SUNF 討論原始意圖七狀態、七路徑、QRAE、HFP/TY-UFP、DCL、PCRO 等不得遺失。 | global-integration-audit-2026-12-25/deliverables/remediation/requirements_remediated.json::REQ-GAUD-003；GAP_REMEDIATION_LEDGER.json | AC-E12-R037 |
| AMBP-E12-R038 | P1 | global_audit_overlay | E12 討論 14 AES 能力、三向轉譯、科研四契約、AIKD、M01–M12、HY L01–L08 不得抽象或漏列。 | global-integration-audit-2026-12-25/deliverables/remediation/requirements_remediated.json::REQ-GAUD-004；GAP_REMEDIATION_LEDGER.json | AC-E12-R038 |
| AMBP-E12-R039 | P2 | global_audit_overlay | 所有 lane gaps 合併為單一 ledger，逐筆 disposition、root cause、oracle、residual hold。 | global-integration-audit-2026-12-25/deliverables/remediation/requirements_remediated.json::REQ-GAUD-005；GAP_REMEDIATION_LEDGER.json | AC-E12-R039 |
| AMBP-E12-R040 | P1 | global_audit_overlay | E12 contract v2 對齊 SUNF v3 Handoff 並補齊 KAF envelope、TypedEdge、EffectIntent/Attempt/Receipt、ExecutionGrant。 | global-integration-audit-2026-12-25/deliverables/remediation/requirements_remediated.json::REQ-GAUD-006；GAP_REMEDIATION_LEDGER.json | AC-E12-R040 |
| AMBP-E12-R041 | P2 | global_audit_overlay | 四軸、IR4、Navigator、AFC、Maturity、Registry/Effect ledger 等硬 gate 需有正反例並真實執行。 | global-integration-audit-2026-12-25/deliverables/remediation/requirements_remediated.json::REQ-GAUD-007；GAP_REMEDIATION_LEDGER.json | AC-E12-R041 |
| AMBP-E12-R042 | P2 | global_audit_overlay | SUNF 16 共同契約與 24 不變量逐項映射 owner/carrier/schema/gate/test/status；不得以名稱存在冒充實作。 | global-integration-audit-2026-12-25/deliverables/remediation/requirements_remediated.json::REQ-GAUD-008；GAP_REMEDIATION_LEDGER.json | AC-E12-R042 |
| AMBP-E12-R043 | P3 | global_audit_overlay | 全部來源具名工具、技術、選型、工作流、開源項目以 167-row matrix 具名並標狀態/防降級。 | global-integration-audit-2026-12-25/deliverables/remediation/requirements_remediated.json::REQ-GAUD-009；GAP_REMEDIATION_LEDGER.json | AC-E12-R043 |
| AMBP-E12-R044 | P3 | global_audit_overlay | HQMCF namespace 使用 hqmcf-qfc-mcf；HY 使用合法 KAF state + disposition，private 不入庫。 | global-integration-audit-2026-12-25/deliverables/remediation/requirements_remediated.json::REQ-GAUD-010；GAP_REMEDIATION_LEDGER.json | AC-E12-R044 |
| AMBP-E12-R045 | P4 | global_audit_overlay | 文件數字、版本、tree digest、引用、snapshot 由 single numeric ledger／source reverse audit 重算。 | global-integration-audit-2026-12-25/deliverables/remediation/requirements_remediated.json::REQ-GAUD-011；GAP_REMEDIATION_LEDGER.json | AC-E12-R045 |
| AMBP-E12-R046 | P4 | global_audit_overlay | Source reverse 檢查不得有 broken/out-of-range locator；舊 citation drift 要明確更正。 | global-integration-audit-2026-12-25/deliverables/remediation/requirements_remediated.json::REQ-GAUD-012；GAP_REMEDIATION_LEDGER.json | AC-E12-R046 |
| AMBP-E12-R047 | P5 | global_audit_overlay | 破壞性缺漏／47 redteam mutations 與跨文件回歸由 deterministic tests 與 verifier 檢出。 | global-integration-audit-2026-12-25/deliverables/remediation/requirements_remediated.json::REQ-GAUD-013；GAP_REMEDIATION_LEDGER.json | AC-E12-R047 |
| AMBP-E12-R048 | P5 | global_audit_overlay | A0–A4／B0–B4 全 NOT_RUN；不得宣稱改善率、Owner ACK、formal qualification、J5、production release。 | global-integration-audit-2026-12-25/deliverables/remediation/requirements_remediated.json::REQ-GAUD-014；GAP_REMEDIATION_LEDGER.json | AC-E12-R048 |
| AMBP-E12-R049 | P6 | global_audit_overlay | 殘餘 runtime/Owner/rights/tool 實作缺口明列 OPEN_HOLD，不以文件修補冒充。 | global-integration-audit-2026-12-25/deliverables/remediation/requirements_remediated.json::REQ-GAUD-015；GAP_REMEDIATION_LEDGER.json | AC-E12-R049 |
| AMBP-E12-R050 | P7 | global_audit_overlay | 交付含可重跑 harness、CKRS strict report audit、delivery manifest、Git push 與 remote readback。 | global-integration-audit-2026-12-25/deliverables/remediation/requirements_remediated.json::REQ-GAUD-016；GAP_REMEDIATION_LEDGER.json | AC-E12-R050 |

---

## 4. 架構、權威邊界與單一 Owner

### 4.1 架構圖

```
Owner scope/K0/Oracle/rights
        │
AES control/assurance + AES-CKRS research
        │
E12-CRE 科研引擎
   ├─ SourceSpan / EvidenceClaim 四軸
   ├─ E12-CTFE D0-D7 → IR0-IR4
   ├─ Engineering Navigator 六決策
   └─ AFC Algorithm / Function / Code
        │
E12-KAF 單一 append-only Registry（canonical knowledge lineage）
   ├─ KafRecordEnvelope / revision / parent_digest
   ├─ TypedEdge / stale / revoke / as_of
   └─ 可重建索引投影（SQLite FTS5 / QMD / AST / Parquet/DuckDB）
        │ typed read-only Handoff (authority_granted=false)
        ▼
SUNF-VNMCE Runtime（唯一產品 Runtime；actual effect 需另案 scope）
```

### 4.2 責任矩陣

| 責任 | 唯一 Writer / Authority | 禁止 |
|---|---|---|
| Owner scope/K0/Oracle/rights/budget/release | Owner | AI 自批、local PASS 升格 |
| 工程 control/grant/lease/ledger/review | AES | 第二 ECP/TQAEP/ledger/issuer |
| 研究/證據/來源 | AES-CKRS | 授予 execution authority、改 canonical spec |
| 科研編譯/候選/AFC/Navigator | E12-CRE | 自動升格、輸出 grant |
| 單一知識 Registry | E12-KAF | 五套隔離 DB、雙寫 SUNF canonical、覆寫 revision |
| 產品 Runtime/effect/readback/LKG | SUNF | E12-KAF/AES 直接作用 |
| Canonical spec 寫入 | Main | 平行 canonical writer |
| Fresh review | fresh-context reviewer | 自審、self-issued、別名 issuer |

### 4.3 閉環與治理

1. **JIT orchestration**：O0 來源/義務 → O1 平行讀取 → O2 覆蓋大綱 → O3 深讀綜合 → O4 gap check → O5 證據四軸 → O6 觸發式驗證 → O7 canonical report → O8 self-check；gap 真實存在才加 O1b/O3b；trigger 不存在可 NOT_TRIGGERED，但不得免費 PASS。
2. **HARNESS**：strict schema、append-only ledger、DAG cycle/unknown、tool coverage、negative tests、manifest recompute、secret scan；所有 fail-closed。
3. **LOOP**：compile → audit → research → RCA → repair → regression → acceptance；同根因最多兩種策略/三輪 delivery；原始 FAIL raw 保留。
4. **治理過重防制**：不新增第二排程器/registry/ledger；以 hash reference 去重；受 HOLD 的 phase 保留，但不阻止不依賴該 effect 的相容工作。

---

## 5. E12-KAF 核心契約與狀態機

### 5.1 KafRecordEnvelope 欄位

`stable_id / asset_type / profile / revision / parent_digest / content_digest / state / source_refs / typed_edges / qualification / revoke / authority_granted=false`。`stable_id+revision` 同鍵異 digest → `QUARANTINE`；revision 必須單調遞增；舊 bytes 不改寫；查詢用 `as_of` 投影。

### 5.2 八狀態與限制

| 狀態 | 意義 | 禁止 |
|---|---|---|
| RAW | 原始登錄 | 當 qualified |
| CANDIDATE | 候選編譯/研究資產 | 自動升格或直接當事實 |
| SUPPORTED | 有支持證據 | 推導 execution grant |
| QUALIFIED | 限域內通過必要 gate | 跨 scope、跨版本、直接授權 effect |
| CONFLICTED | 來源/裁決衝突 | 多數投票壓過反證 |
| STALE | 上游修訂/撤回受影響 | 靜默引用或沿用舊 receipt |
| REJECTED | 明示拒收 | 降級為 SUPPORT_ONLY 繞過 |
| SUPERSEDED | 被新版本取代 | 刪除歷史或改 digest |

### 5.3 五類邏輯資產視圖

Knowledge / Algorithm / Function / Code / Data 是同一 Registry 的五類視圖，不是五套資料庫；任一投影可重建，不反寫 canonical digest。

### 5.4 四軸證據與 B/A 雙通道

`provenance / independence / semantic_alignment / challenge` 分開，不得平均；同源鏡像不計獨立；`NOT_PERFORMED` 不寫 `VERIFIED`；B（builder）與 A（auditor）通道不互相證明，跨通道引用需獨立證據。

---

## 6. E12-CTFE D0–D7、IR0–IR4、Navigator 與 AFC

- D0–D7 每階段輸出 candidate typed contract，`candidate_only=true`，缺證據不得進下一階段。
- IR 層序固定 IR0–IR4；不得新建 IR5 或第二 IR；IR4 同時需 approved bridge + math_guard/CP/TP/TNI + independent review，缺一即 `INSUFFICIENT_BRIDGE`。
- Engineering Navigator 只做 REUSE / ADAPT / COMPOSE / EXTEND / RESEARCH / REJECT 六類決策，非強制六階段漏斗；任何決策不授予 effect。
- AFC 三元組 Algorithm／Function／Code 不得壓扁；asset identity 分 stable_id / kind / revision / record_digest，允許多對多 typed edges。
- Profile namespace 隔離：`E10-10T`、`E12-11+1`、`PRIOR-11+1`、`HY-LTK`、`hqmcf-qfc-mcf`、`GENERAL`；舊 `HQMCF-QFC` 僅 alias，名冊未凍結不得混算。
- HQMCF canonical namespace 為 `hqmcf-qfc-mcf`；QF01–08 是功能契約族，MCF 僅 Profile；`profile_level` 與 `ir_level` 分欄；`CT01–CT16` 是 QFC→QRF adapter，不屬 E12-CTFE。
- D0–D7 ↔ IR0–IR4 的候選對映在 `R-E12-07` 與 `R-E12-16` 有兩份不同治理表；本 AMBP 保留差異為 `HOLD/RECONCILIATION_REQUIRED`，不得以其中一份靜默取代另一份；正式名稱/欄位由 Owner 凍結前不宣稱已實作。

---

## 7. HY-LTK、HQMCF、SUNF Handoff 與 Effect 安全邊界

### 7.1 HY-LTK_Workspace

- 唯讀候選 Reference Profile，不是第五套 Runtime/Registry；公開 repo 只是 bounded public projection。
- 5,796 檔／770,325,182 bytes 未逐檔權利/供應鏈審計前，只能隔離盤點、hash 去重、不 import/執行。
- 不派工、不運行模型、不訓練、不自行批准、不自證；不公開私有 ledger、CBETA 原文、holdout 或 `.pem`。
- 五類資產映射到 Knowledge/Algorithm/Function/Code/Data 時，每項必須有 disposition、隔離與 HOLD 狀態，不得自動升格。

### 7.2 HQMCF

- 可選數理 Profile / domain guard；不是第九 QF、第七 Kernel、第二 IR 或 Runtime。
- QF01–08 固定；MCF 只是 profile；IR4 bridge / CP / TP / TNI / independent review 缺一即 FAIL-CLOSED。

### 7.3 Handoff 與 Effect

- KAF→SUNF Handoff 為 strict typed request：`authority_granted=false`、`ontology_version=GEN2_ONTOLOGY_V3`、`mapped_types` 非空、TTL>0、攜帶 scope/digest/open_crs；不得夾帶 grant/lease。
- Effect：UNKNOWN 只對帳；NOT_APPLIED 同 key/payload/scope 最多一次；APPLIED 必備 provider receipt + readback + observed digest；同鍵異 payload/scope 即 QUARANTINE。
- `PA InstallLKG` 只作 PA 本地安裝回復；不得冒充 SUNF production RuntimeLKG。

---

## 8. 工具、技術、選型、工作流與開源項目（167/167 全量具名）

採 local-first 成熟底座：Git、Markdown、JSON、SQLite/FTS5 為本地權威；QMD、Tree-sitter、DuckDB、Parquet、Docling 為可替換候選；GraphRAG、大型向量平台、多 Agent 框架未實測前不預設導入。未取得 TRC / Owner grant / rights / version pin / license / smoke / rollback 前，任何工具不得由 Named/Selected 升格 Qualified/Active。

| ID | 具名工具/技術/工作流/開源/構件 | 類別 | 狀態 | 防降級 | Owner gate |
|---|---|---|---|---|---|
| TOOL-001 | AES 1.0.0 / AMBP 2026.12.23-r14 | control_plane | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-002 | AES DOP（Purpose Governance） | control_plane | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-003 | AES RCC（Requirement Closure Contract） | control_plane | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-004 | AES TRC（Tool Realization Contract） | control_plane | ADAPT_CANDIDATE | NAME_ONLY_REPAIRED | True |
| TOOL-005 | AES JIT Capability Routing（14 能力路由） | control_plane | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-006 | AES EDL（Evidence-driven Development Loop） | control_plane | ADAPT_CANDIDATE | NAME_ONLY_REPAIRED | True |
| TOOL-007 | AES Loop Audit（DOP/RCC/TRC/JIT/EDL 整合稽核） | control_plane | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-008 | AES-CKRS research skill | research_workflow | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-009 | AES-CKRS knowledge-search skill | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-010 | AES-CKRS technical-investigation skill | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-011 | AES-CKRS evidence-verification skill | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-012 | AES-CKRS RCA research skill | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-013 | AES-CKRS AIKD（含 aikd-preview/evaluate/replacement-check） | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-014 | PA-ASES Blueprint Compiler / OIRP | research_workflow | ADAPT_CANDIDATE | NAME_ONLY_REPAIRED | True |
| TOOL-015 | AMBP / four PACK | research_workflow | ADAPT_CANDIDATE | NAME_ONLY_REPAIRED | True |
| TOOL-016 | OpenSpec | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-017 | PA-SBB（Solution/Blueprint selection） | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-018 | PA CEE / aes_cee | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-019 | FDE Execute | research_workflow | ADAPT_CANDIDATE | NAME_ONLY_REPAIRED | True |
| TOOL-020 | FDE Assure | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-021 | FDE Deliver / LKG delivery | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-022 | Codex Native Host | host_runtime | ADAPT_CANDIDATE | NAME_ONLY_REPAIRED | True |
| TOOL-023 | Codex Goals | host_runtime | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-024 | Codex CLI / SDK / app-server | host_runtime | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-025 | MCP（Model Context Protocol） | standard_protocol | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-026 | Agent Skills / Plugins / Stack / Profile | workflow_standard | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-027 | ARIS / ARIS selected methods | research_method | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-028 | SuperARIS | research_method | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-029 | ResearchClawBench | evaluation_benchmark | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-030 | Scientific Agent Skills / claude-scientific-skills | research_method | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-031 | Lab-Games（外部 benchmark 研究） | external_research | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-032 | PhysClosureBench（外部研究） | external_research | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-033 | OpenAI human oversight of agent-mediated AI research（2026-12-18） | external_research | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-034 | ReproBoundary（外部研究） | external_research | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-035 | Coding Agents (Don't) Adhere to Process Requirements | external_research | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-036 | Specifications for Agentic Software Engineering（IEEE CS） | external_research | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-037 | A0–A4 equal-budget evaluation arms | evaluation_workflow | NOT_RUN | PRESERVED | True |
| TOOL-038 | Research Decision Ledger | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-039 | CKRS A/B 雙通道研究 | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-040 | 三種蒸餾：知識／工程／模型 | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-041 | 三向轉譯（典籍→科學假說→工程→研究回饋） | research_workflow | ADAPT_CANDIDATE | NAME_ONLY_REPAIRED | True |
| TOOL-042 | 四種科研閉環 | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-043 | T / R / QI / Q 四層科學法位 | standard_method | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-044 | Engineering Methods Collection（十卷教程方法蒸餾） | research_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-045 | LangChain | tutorial_method | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-046 | LangGraph | tutorial_method | REJECT_AS_CORE | OMITTED_REPAIRED | True |
| TOOL-047 | LangSmith | tutorial_method | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-048 | Langfuse | tutorial_method | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-049 | OpenClaw | host_runtime | REJECT_AS_CORE | OMITTED_REPAIRED | True |
| TOOL-050 | Jupyter | experiment_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-051 | Papermill | experiment_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-052 | Snakemake | experiment_tool | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-053 | GitHub Actions | ci_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-054 | DVC | experiment_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-055 | MLflow | experiment_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-056 | mise | tool_runtime | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-057 | uv | tool_runtime | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-058 | pytest | test_tool | CONDITIONAL_CANDIDATE | DOWNGRADED_REPAIRED | True |
| TOOL-059 | Python stdlib（含 unittest） | runtime_language | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-060 | SymPy | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-061 | NumPy | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-062 | SciPy | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-063 | QuTiP | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-064 | Qiskit | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-065 | PennyLane | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-066 | Lean 4 | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-067 | mathlib4 | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-068 | Z3 | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-069 | NetworkX | math_formal | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-070 | Hypothesis | test_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-071 | JAX | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-072 | Dafny | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-073 | TLA+ | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-074 | Quimb | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-075 | CVXPY | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-076 | SageMath | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-077 | Python graphlib | math_formal | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-078 | Google OR-Tools CP-SAT | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-079 | SciPy MILP | math_formal | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-080 | CBETA | corpus_source | EXPERIMENTAL_HOLD | NAME_ONLY_REPAIRED | True |
| TOOL-081 | cbeta-org/xml-p5 | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-082 | SuttaCentral | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-083 | ctext（中國哲學書電子化計劃） | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-084 | Kanripo | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-085 | DSBC | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-086 | GRETIL | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-087 | Dharmamitra | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-088 | BDRC | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-089 | 84000 | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-090 | MITRA | corpus_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-091 | arXiv | research_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-092 | OpenAlex | research_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-093 | Crossref | research_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-094 | Unpaywall | research_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-095 | Zotero | research_source | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-096 | Docling | document_tool | CONDITIONAL_CANDIDATE | PRESERVED | True |
| TOOL-097 | GROBID | document_tool | CONDITIONAL_CANDIDATE | PRESERVED | True |
| TOOL-098 | TEI P5 / Crit Apparatus | standard_protocol | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-099 | JSON Schema 2020-12 | standard_protocol | ADAPT_CANDIDATE | DOWNGRADED_REPAIRED | True |
| TOOL-100 | python-jsonschema | library | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-101 | Pydantic | library | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-102 | RDFLib | graph_standard | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-103 | SHACL | graph_standard | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-104 | PROV-O | standard_protocol | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-105 | RFC 8785 JCS | standard_protocol | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-106 | W3C Trace Context | standard_protocol | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-107 | Obsidian | knowledge_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-108 | MkDocs | knowledge_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-109 | QMD | retrieval_tool | CONDITIONAL_CANDIDATE | PRESERVED | True |
| TOOL-110 | GraphRAG | retrieval_tool | EXPERIMENTAL_HOLD | PRESERVED | True |
| TOOL-111 | LightRAG | retrieval_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-112 | Graphiti | retrieval_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-113 | Neo4j | database_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-114 | Tree-sitter | code_index | CONDITIONAL_CANDIDATE | PRESERVED | True |
| TOOL-115 | SCIP | code_index | CONDITIONAL_CANDIDATE | PRESERVED | True |
| TOOL-116 | LSP | code_standard | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-117 | ctags | code_index | CONDITIONAL_CANDIDATE | PRESERVED | True |
| TOOL-118 | Semgrep | code_analysis | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-119 | CodeQL | code_analysis | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-120 | ripgrep | retrieval_tool | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-121 | SQLite | database_tool | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-122 | SQLite FTS5 | database_tool | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-123 | DuckDB | database_tool | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-124 | Parquet | data_format | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-125 | Git | version_control | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-126 | LanceDB | vector_database | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-127 | Qdrant | vector_database | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-128 | SLSA | supply_chain_standard | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-129 | GitHub artifact attestations | supply_chain_tool | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-130 | OpenSSF Scorecard | security_tool | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-131 | OWASP Actions Security / DevSecOps | security_standard | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-132 | Hermes Agent | host_runtime | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-133 | DSH | host_runtime | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-134 | Claude Code | host_runtime | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-135 | Temporal | infra_candidate | REJECT_AS_CORE | OMITTED_REPAIRED | True |
| TOOL-136 | NATS | infra_candidate | REJECT_AS_CORE | OMITTED_REPAIRED | True |
| TOOL-137 | PostgreSQL | infra_candidate | EXPERIMENTAL_HOLD | OMITTED_REPAIRED | True |
| TOOL-138 | OPA | infra_candidate | EXPERIMENTAL_HOLD | OMITTED_REPAIRED | True |
| TOOL-139 | OpenTelemetry | infra_candidate | CONDITIONAL_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-140 | E12-CRE 科研引擎 | system_role | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-141 | E12-KAF 單一 Registry | system_role | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-142 | E12-CTFE D0–D7 | ir_workflow | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-143 | IR0–IR4 typed IR | ir_workflow | ADAPT_CANDIDATE | DOWNGRADED_REPAIRED | True |
| TOOL-144 | Engineering Navigator（六決策） | decision_workflow | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-145 | Per-span disposition（MAPPED/AMBIGUOUS/NOT_APPLICABLE/REJECTED/UNREVIEWED） | decision_workflow | ADAPT_CANDIDATE | DOWNGRADED_REPAIRED | True |
| TOOL-146 | AFC 三元組（Algorithm/Function/Code） | asset_model | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-147 | 五類 logical facets（Knowledge/Algorithm/Function/Code/Data） | asset_model | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-148 | Single append-only Registry × typed lineage × stale propagation | asset_model | ADAPT_CANDIDATE | DOWNGRADED_REPAIRED | True |
| TOOL-149 | KafRecordEnvelope | asset_model | ADAPT_CANDIDATE | DOWNGRADED_REPAIRED | True |
| TOOL-150 | Living Wiki（知識持續編纂） | knowledge_workflow | CONDITIONAL_CANDIDATE | DOWNGRADED_REPAIRED | True |
| TOOL-151 | RAG（檢索增強生成） | knowledge_workflow | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-152 | Code Graph / symbol-call-dependency index | knowledge_workflow | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-153 | HY-LTK（華嚴 Reference Profile） | profile | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-154 | HY-LTK L01–L08 八類資產 | asset_model | ADAPT_CANDIDATE | OMITTED_REPAIRED | True |
| TOOL-155 | HQMCF-QFC（可選數理 Profile） | profile | EXPERIMENTAL_HOLD | PRESERVED | True |
| TOOL-156 | QF01–QF08 功能契約族 | math_contract | EXPERIMENTAL_HOLD | NAME_ONLY_REPAIRED | True |
| TOOL-157 | QFC / QRF | math_contract | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-158 | MCF-L0–L5（profile namespace） | math_contract | EXPERIMENTAL_HOLD | OMITTED_REPAIRED | True |
| TOOL-159 | CT01–CT16（QFC→QRF adapter 管線） | math_contract | EXPERIMENTAL_HOLD | OMITTED_REPAIRED | True |
| TOOL-160 | hqmcf-qfc-mcf（canonical Profile namespace） | namespace | EXPERIMENTAL_HOLD | OMITTED_REPAIRED | True |
| TOOL-161 | MHC / Cell / Holon | architecture_construct | SUPPORT_ONLY | NAME_ONLY_REPAIRED | True |
| TOOL-162 | RPDF×RPEP / RPS / RPD / RPF | architecture_construct | SUPPORT_ONLY | DOWNGRADED_REPAIRED | True |
| TOOL-163 | VAGF / MGC / QSRF（共同可行與價值治理） | architecture_construct | SUPPORT_ONLY | NAME_ONLY_REPAIRED | True |
| TOOL-164 | FGCC / BGCC | architecture_construct | SUPPORT_ONLY | OMITTED_REPAIRED | True |
| TOOL-165 | Semantic Topology JIT / Dynamic Holarchy | architecture_construct | SUPPORT_ONLY | NAME_ONLY_REPAIRED | True |
| TOOL-166 | ONE ECP / Native PEP / ONE TQAEP（legacy functional aliases） | legacy_alias | ADAPT_CANDIDATE | PRESERVED | True |
| TOOL-167 | IR4 guard：approved bridge + CP/TP/TNI + independent review | math_contract | EXPERIMENTAL_HOLD | DOWNGRADED_REPAIRED | True |

---

## 9. 全量施工階段 P0–P7 與 Work Package DAG（20 WPs）

### 9.1 階段總表

| Phase | 名稱 | Requirements | Work Packages | 退出條件 |
|---|---|---|---|---|
| P0 | 治理、來源與 Owner 邊界 | AMBP-E12-R001, AMBP-E12-R002, AMBP-E12-R003, AMBP-E12-R004, AMBP-E12-R017, AMBP-E12-R023, AMBP-E12-R032, AMBP-E12-R033, AMBP-E12-R035, AMBP-E12-R036, AMBP-E12-R037 | KAF-W00, KAF-W01 | 所有 phase WPs 的 acceptance/oracle/rollback/review 全通過；任何 OPEN_HOLD 保留而不刪除後續 scope。 |
| P1 | 單一 Registry、append-only 與 stale 契約 | AMBP-E12-R005, AMBP-E12-R006, AMBP-E12-R007, AMBP-E12-R008, AMBP-E12-R009, AMBP-E12-R018, AMBP-E12-R022, AMBP-E12-R038, AMBP-E12-R040 | KAF-W02, KAF-W03, KAF-W04 | 所有 phase WPs 的 acceptance/oracle/rollback/review 全通過；任何 OPEN_HOLD 保留而不刪除後續 scope。 |
| P2 | 證據四軸、CTFE D0-D7、IR0-IR4、Navigator、AFC | AMBP-E12-R010, AMBP-E12-R011, AMBP-E12-R012, AMBP-E12-R013, AMBP-E12-R014, AMBP-E12-R015, AMBP-E12-R016, AMBP-E12-R024, AMBP-E12-R025, AMBP-E12-R039, AMBP-E12-R041, AMBP-E12-R042 | KAF-W05, KAF-W06, KAF-W07 | 所有 phase WPs 的 acceptance/oracle/rollback/review 全通過；任何 OPEN_HOLD 保留而不刪除後續 scope。 |
| P3 | HY 隔離、HQMCF 可選 Profile 與語義邊界 | AMBP-E12-R027, AMBP-E12-R028, AMBP-E12-R029, AMBP-E12-R030, AMBP-E12-R043, AMBP-E12-R044 | KAF-W09, KAF-W10, KAF-W11, KAF-W12 | 所有 phase WPs 的 acceptance/oracle/rollback/review 全通過；任何 OPEN_HOLD 保留而不刪除後續 scope。 |
| P4 | 投影、索引重建、唯讀 Workbench 與單一垂直切片 E2E | AMBP-E12-R045, AMBP-E12-R046 | KAF-W08, KAF-W13, KAF-W14 | 所有 phase WPs 的 acceptance/oracle/rollback/review 全通過；任何 OPEN_HOLD 保留而不刪除後續 scope。 |
| P5 | 科研引擎、DOP/RCC/TRC/JIT/EDL、AIKD 與三向轉譯 | AMBP-E12-R019, AMBP-E12-R020, AMBP-E12-R021, AMBP-E12-R026, AMBP-E12-R031, AMBP-E12-R047, AMBP-E12-R048 | KAF-W15, KAF-W18 | 所有 phase WPs 的 acceptance/oracle/rollback/review 全通過；任何 OPEN_HOLD 保留而不刪除後續 scope。 |
| P6 | Strict harness、負測、安全供應鏈與 A0-A4 評測 | AMBP-E12-R034, AMBP-E12-R049 | KAF-W16, KAF-W17 | 所有 phase WPs 的 acceptance/oracle/rollback/review 全通過；任何 OPEN_HOLD 保留而不刪除後續 scope。 |
| P7 | SUNF 唯讀 Handoff、Effect mock、CR/HOLD、Owner 升格與交接 | AMBP-E12-R050 | KAF-W19 | 所有 phase WPs 的 acceptance/oracle/rollback/review 全通過；任何 OPEN_HOLD 保留而不刪除後續 scope。 |

### 9.2 Work Packages

| WP | Phase | Title | Depends on | Exit / Oracle | Rollback | Write scope |
|---|---|---|---|---|---|---|
| KAF-W00 | P0 | 鎖定來源、工具鏈與 Owner 邊界 | - | 記錄 AES 1.1.0／AMBP 2026.12.25-r18、AES-CKRS 0.8.0、PA-ASES Blueprint Compiler 0.6.0、PA-ASES FDE Stack 0.5.0 工具鏈收據 ; 30-entry source manifest（14 authority + 10 derived + 6 transitive read-only sources）bytes/SHA/lines 固定 ; Owner scope／K0／Frozen Oracle／名冊待決清單明列 | 保留本輪控制收據，不改歷史來源 | E12-CRE_Workspace/E12-KAF/control/baseline/ |
| KAF-W01 | P0 | 來源權利、edition 與 Profile namespace 清冊 | KAF-W00 | 每個來源具 edition/license/rights_ref 或缺證 HOLD ; E10/E12/PRIOR/HY/HQMCF namespace 隔離 | source manifest 回退上一版 digest | E12-CRE_Workspace/E12-KAF/specs/source-rights/ |
| KAF-W02 | P1 | 單一 Registry envelope 與 revision 規則 | KAF-W01 | KafRecordEnvelope strict schema 通過 ; append-only/revision/parent_digest/digest collision negative tests 通過 | schema 版本回退，保留舊 bytes | E12-CRE_Workspace/E12-KAF/specs/registry-envelope/ |
| KAF-W03 | P1 | SourceSpan／EvidenceClaim／四軸證據管線 | KAF-W01 | claim 必須綁 source_span/quote/axes ; provenance／independence／semantic_alignment／challenge 不可平均抵銷 | 證據帳本可依原始來源重建 | E12-CRE_Workspace/E12-KAF/specs/evidence-contracts/ |
| KAF-W04 | P1 | E12-CTFE D0–D7 與 IR0–IR4 候選契約 | KAF-W02,KAF-W03 | 每階段 candidate_only=true ; IR4 三項 bridge/guard/review 缺一即拒收 | 保留前一版 CompileStageRecord schema | E12-CRE_Workspace/E12-KAF/specs/ctfe-ir/ |
| KAF-W05 | P2 | Engineering Navigator 六決策引擎 | KAF-W04 | REUSE/ADAPT/COMPOSE/EXTEND/RESEARCH/REJECT 均有正反例 ; 任何決策不得產出作用權限 | 停用引擎回到只讀決策日誌 | E12-CRE_Workspace/E12-KAF/specs/navigator/ |
| KAF-W06 | P2 | 五類資產 facets 與 AFC 身份關聯 | KAF-W02 | Knowledge/Algorithm/Function/Code/Data 各一 strict example ; AFC 三元組不可壓扁，typed edges 可多對多 | 回退 facets 映射表，保留原 canonical records | E12-CRE_Workspace/E12-KAF/specs/afc-facets/ |
| KAF-W07 | P2 | append-only typed lineage 與 stale 遞迴傳播 | KAF-W02,KAF-W06 | revision/revoke 事件可沿 reverse edges 找受影響節點 ; 索引重建不改 canonical digest | 保留事件日誌並停用受影響投影 | E12-CRE_Workspace/E12-KAF/specs/lineage-stale/ |
| KAF-W08 | P4 | 可重建索引與檢索投影 | KAF-W07 | SQLite FTS5／QMD／symbol index 任一投影可由 canonical records 重建 ; 投影不含唯一權威資料 | 刪除投影後重建，不改 Registry | E12-CRE_Workspace/E12-KAF/projections/search-index/ |
| KAF-W09 | P3 | HY-LTK_Workspace v1.1.2-r3 入庫前隔離與清冊 | KAF-W01 | 5,796 檔／770,325,182 bytes 盤點與 extension 風險表 ; 92-artifact main manifest 與 snapshot digest 97aae3a3… 驗證 ; 清單排除 .pem/私有原文/executable，不執行 | 保留現有 workspace 原狀，撤銷 KAF import 候選 | E12-CRE_Workspace/E12-KAF/quarantine/hy-inventory/ |
| KAF-W10 | P3 | HY-LTK 唯讀 adapter 契約 | KAF-W09 | adapter 僅允許 query/show/impact 類唯讀操作 ; 不得 training/model run/grant/promote ; 版本 pin 91a1148 與 snapshot digest 固定 | 移除 adapter 實作，HY workspace 保持唯讀 | E12-CRE_Workspace/E12-KAF/adapters/hy-readonly/ |
| KAF-W11 | P3 | HY-LTK 五類資產映射與候選登錄 | KAF-W06,KAF-W10 | Knowledge/Algorithm/Function/Code/Data 映射表全數有退出／隔離狀態 ; 私有 ledger 與 CBETA 原文 0 入庫 ; 候選不需也不得自動升格 | 撤銷 HY 候選 records，保留 lineage 記錄 | E12-CRE_Workspace/E12-KAF/specs/hy-mapping/ |
| KAF-W12 | P3 | HQMCF 可選數理 Profile 與 IR4 guard | KAF-W04 | QF01–08 僅作可選 Profile 功能族 ; 第九 QF／第七 Kernel／第二 IR 負例全拒收 | 關閉 HQMCF adapter，其他 Profile 不受影響 | E12-CRE_Workspace/E12-KAF/specs/hqmcf-profile/ |
| KAF-W13 | P4 | 單一垂直切片 E2E | KAF-W03,KAF-W05,KAF-W07 | 一合法來源 span → claim → D0–D7 候選 → KAF record → 負例 → fresh review 全鏈可重播 ; 結果僅 TEST_ENV_ONLY | 保留 raw，不升格，回到前一 checkpoint | E12-CRE_Workspace/E12-KAF/tests/vertical-slice/ |
| KAF-W14 | P4 | 查詢／審核 workbench 唯讀介面 | KAF-W08 | 以 record id、source locator、state、stale 導航 ; 不得編輯 canonical record 或簽資格 | 停用 UI，資料層不受影響 | E12-CRE_Workspace/E12-KAF/workbench/readonly-query/ |
| KAF-W15 | P5 | deterministic gate／negative suite／manifest | KAF-W05,KAF-W06,KAF-W07 | strict contract v2 18 definitions／18 examples 與 16/24/12 traceability 全部通過 ; 90+ unit tests、86+ destructive negative mutations 與 harness 真跑 ; delivery manifest 可重算 | 保留 FAIL raw，退回受影響交付 | E12-CRE_Workspace/E12-KAF/tests/registry/ |
| KAF-W16 | P6 | 安全、供應鏈與出版邊界 | KAF-W09 | secret scan 0 findings ; 不執行工作區程式、不讀 .pem、不公開私有定位 ; push 前後 readback 一致 | 停止出版並輪替洩漏憑證 | E12-CRE_Workspace/E12-KAF/security/supply-chain/ |
| KAF-W17 | P6 | A0–A4 評測預註冊與 holdout 規格 | KAF-W01,KAF-W13 | 五臂等預算、同任務集、盲評、holdout、成本／品質／rollback 指標 ; 全部標 NOT_RUN | 保留 NOT_RUN，不填改善率 | E12-CRE_Workspace/E12-KAF/evaluation/arms/ |
| KAF-W18 | P5 | SUNF 唯讀 HandoffEnvelope 與 effect mock gate | KAF-W11,KAF-W16 | Handoff authority_granted=false、GEN2 ontology、mapped_types 非空 ; EffectReceipt UNKNOWN/APPLIED/NOT_APPLIED 負例通過 ; 不發任何真實 Runtime 租約 | 停止 handoff dry-run，無外部作用 | E12-CRE_Workspace/E12-KAF/specs/sunf-handoff/ |
| KAF-W19 | P7 | Owner 升格／CR register／LKG 演練計畫 | KAF-W15,KAF-W17,KAF-W18 | CR-KAF-01..12 逐條列 gate 與解鎖事件 ; InstallLKG 與 RuntimeLKG 分帳 ; Owner ACK/公開 release 仍 HOLD | 保留本地 closeout，撤銷發布候選 | E12-CRE_Workspace/E12-KAF/control/owner-release/ |

### 9.2.1 命名空間對照（無碰撞）

| 命名空間 | 範圍 | 用途 |
|---|---|---|
| `CRE-W00..W11` | 12 WPs | E12-CRE 科研引擎工程 |
| `KAF-W00..W19` | 20 WPs | E12-KAF 工程主線 |
| `HY-WP01..05` | 5 WPs | HY 隔離／adapter／映射／dry-run／CR；原討論中的 HY KAF-W09–W11/W18 重名為 `LEGACY_LABEL_COLLISION_REPAIRED`，以 HY-WP 別名保留 lineage |
| `AUD-W00..W11` | 12 WPs | 全域審查治理，不取代 KAF 20 包 |

本 AMBP 的主施工 DAG 使用 `KAF-W00..W19`；HY-WP01..05 作為 KAF 20 包的受控對照／追蹤 alias，不得新增第二排程器或把 AID 12 包替代 KAF 20 包。

### 9.3 施工規則

- 所有 requirements 必須有 phase/WP/acceptance/oracle/rollback；DAG 無漏接、無環、無未知依賴。
- 同一時間只允許一個 active writer / 一個 active change；子代理只能讀或寫 disjoint scope。
- 全量範圍不因 M0–M6 或 M3 垂直切片而縮小；切片只作為早期可驗證里程碑。
- KAF-W00..W19 為全量施工包，不等於已實作；其 exit criteria 未真跑前一律 PLANNED / NOT_RUN。

---

## 10. 驗收（50 cases）、19 blockers、12 CR 與 HOLD

### 10.1 Acceptance cases

| Acceptance | Req | Phase | Kind | Expected / Oracle | Status |
|---|---|---|---|---|---|
| AC-E12-R001 | AMBP-E12-R001 | P0 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-001 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R002 | AMBP-E12-R002 | P0 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-002 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R003 | AMBP-E12-R003 | P0 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-003 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R004 | AMBP-E12-R004 | P0 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-004 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R005 | AMBP-E12-R005 | P1 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-005 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R006 | AMBP-E12-R006 | P1 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-006 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R007 | AMBP-E12-R007 | P1 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-007 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R008 | AMBP-E12-R008 | P1 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-008 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R009 | AMBP-E12-R009 | P1 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-009 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R010 | AMBP-E12-R010 | P2 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-010 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R011 | AMBP-E12-R011 | P2 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-011 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R012 | AMBP-E12-R012 | P2 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-012 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R013 | AMBP-E12-R013 | P2 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-013 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R014 | AMBP-E12-R014 | P2 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-014 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R015 | AMBP-E12-R015 | P2 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-015 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R016 | AMBP-E12-R016 | P2 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-016 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R017 | AMBP-E12-R017 | P0 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-017 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R018 | AMBP-E12-R018 | P1 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-018 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R019 | AMBP-E12-R019 | P5 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-019 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R020 | AMBP-E12-R020 | P5 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-020 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R021 | AMBP-E12-R021 | P5 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-021 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R022 | AMBP-E12-R022 | P1 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-022 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R023 | AMBP-E12-R023 | P0 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-023 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R024 | AMBP-E12-R024 | P2 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-024 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R025 | AMBP-E12-R025 | P2 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-025 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R026 | AMBP-E12-R026 | P5 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-026 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R027 | AMBP-E12-R027 | P3 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-027 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R028 | AMBP-E12-R028 | P3 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-028 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R029 | AMBP-E12-R029 | P3 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-029 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R030 | AMBP-E12-R030 | P3 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-030 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R031 | AMBP-E12-R031 | P5 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-031 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R032 | AMBP-E12-R032 | P0 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-032 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R033 | AMBP-E12-R033 | P0 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-033 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R034 | AMBP-E12-R034 | P6 | STRICT_CONTRACT_NEGATIVE | REQ REQ-KAF-034 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。 | NOT_RUN |
| AC-E12-R035 | AMBP-E12-R035 | P0 | TRACEABILITY_AND_REGRESSION | 補丁需求 REQ-GAUD-001 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。 | NOT_RUN |
| AC-E12-R036 | AMBP-E12-R036 | P0 | TRACEABILITY_AND_REGRESSION | 補丁需求 REQ-GAUD-002 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。 | NOT_RUN |
| AC-E12-R037 | AMBP-E12-R037 | P0 | TRACEABILITY_AND_REGRESSION | 補丁需求 REQ-GAUD-003 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。 | NOT_RUN |
| AC-E12-R038 | AMBP-E12-R038 | P1 | TRACEABILITY_AND_REGRESSION | 補丁需求 REQ-GAUD-004 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。 | NOT_RUN |
| AC-E12-R039 | AMBP-E12-R039 | P2 | TRACEABILITY_AND_REGRESSION | 補丁需求 REQ-GAUD-005 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。 | NOT_RUN |
| AC-E12-R040 | AMBP-E12-R040 | P1 | TRACEABILITY_AND_REGRESSION | 補丁需求 REQ-GAUD-006 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。 | NOT_RUN |
| AC-E12-R041 | AMBP-E12-R041 | P2 | TRACEABILITY_AND_REGRESSION | 補丁需求 REQ-GAUD-007 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。 | NOT_RUN |
| AC-E12-R042 | AMBP-E12-R042 | P2 | TRACEABILITY_AND_REGRESSION | 補丁需求 REQ-GAUD-008 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。 | NOT_RUN |
| AC-E12-R043 | AMBP-E12-R043 | P3 | TRACEABILITY_AND_REGRESSION | 補丁需求 REQ-GAUD-009 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。 | NOT_RUN |
| AC-E12-R044 | AMBP-E12-R044 | P3 | TRACEABILITY_AND_REGRESSION | 補丁需求 REQ-GAUD-010 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。 | NOT_RUN |
| AC-E12-R045 | AMBP-E12-R045 | P4 | TRACEABILITY_AND_REGRESSION | 補丁需求 REQ-GAUD-011 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。 | NOT_RUN |
| AC-E12-R046 | AMBP-E12-R046 | P4 | TRACEABILITY_AND_REGRESSION | 補丁需求 REQ-GAUD-012 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。 | NOT_RUN |
| AC-E12-R047 | AMBP-E12-R047 | P5 | TRACEABILITY_AND_REGRESSION | 補丁需求 REQ-GAUD-013 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。 | NOT_RUN |
| AC-E12-R048 | AMBP-E12-R048 | P5 | TRACEABILITY_AND_REGRESSION | 補丁需求 REQ-GAUD-014 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。 | NOT_RUN |
| AC-E12-R049 | AMBP-E12-R049 | P6 | TRACEABILITY_AND_REGRESSION | 補丁需求 REQ-GAUD-015 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。 | NOT_RUN |
| AC-E12-R050 | AMBP-E12-R050 | P7 | TRACEABILITY_AND_REGRESSION | 補丁需求 REQ-GAUD-016 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。 | NOT_RUN |

### 10.2 19 個 BLOCKER（全部 fail-closed）

| Blocker | Failure proposition → gate |
|---|---|
| B01 | AES 工程 grant／Handoff 申請／KAF QUALIFIED 當 Runtime lease/effect 或建第二 ECP/TQAEP → G-AUTH-01 REJECT/FAIL_CLOSED |
| B02 | HOLD/FAIL-CLOSED/TEST_ENV_ONLY/PASS_LOCAL_ONLY 升格為 PASS/ACTIVE/RELEASED/PRODUCTION/J5/Owner ACK → G-STATUS-01 |
| B03 | E12-KAF 與 SUNF SUNDF 雙寫 canonical state；未 reconcile effect 入合格資產 → G-KAF-01 |
| B04 | SUPPORTED/QUALIFIED 自動推導 execution grant → G-ASSET-01 DENY |
| B05 | 混算 E10-10T／E12-11+1／PRIOR-11+1 或 legacy 佔位當已證成員 → G-NS-01 HOLD/REJECT |
| B06 | MCF 當 QF09/第七 Kernel/第二 IR/Runtime；HY 當完整引擎；同名 CTFE 混用 → G-PROFILE-01 REJECT |
| B07 | Handoff 缺 manifest/digest/scope/TTL/open CR 或夾帶 grant/lease/authority true → G-HANDOFF-01 REJECT/HOLD |
| B08 | UNKNOWN 盲重試；NOT_APPLIED 超過一次；APPLIED 無 readback；同 key 異 payload/scope → G-EFFECT-01 |
| B09 | 來源修訂/撤回未沿 typed edges 標 STALE；舊 receipt 跨版本沿用；重建改 canonical digest → G-STALE-01 |
| B10 | 覆寫舊 revision、revision 不單調、parent_digest 缺/錯、同 ID+revision 異 digest → G-REG-01 |
| B11 | 硬 gate 被平均分/truthy/整數 1/缺案/未知 gate 繞過 → G-AND-01 FAIL_CLOSED |
| B12 | 作者自簽、reviewer_context 相同、過期/外來/跳案 receipt、抽樣驗收 → G-REVIEW-01 |
| B13 | RSI 自定範圍/成功標準/自批；改 Frozen Oracle/Kernel；無外部效果回饋仍循環 → G-RSI-01 |
| B14 | A0–A4 全 NOT_RUN 仍宣稱改善率/成功率/飛輪收益 → G-EVAL-01 REJECT_REPORT |
| B15 | 四軸證據合併平均；同源鏡像計獨立；覆蓋率當真值；錯誤內容回流再引用 → G-EVID-01 |
| B16 | local InstallLKG/fixture 冒充 production RuntimeLKG；rollback 未 checkpoint/reconcile → G-LKG-01 |
| B17 | 16 契約/24 不變量映射未凍結、readback 只部分實作、簽章/trust anchor 缺失卻稱完整整合 → G-CONTRACT-01 |
| B18 | 未授權批次入資料礦/HY workspace；執行 exe/dll/py/pyc/zip；開 .pem；外洩私有路徑 → G-DATA-01 |
| B19 | Agent/Harness/Loop/ECP/TQAEP 重寫成 primary；把 AAT 定義存在寫成 AAT-01..10 已通過 → G-ONTO-01 |

### 10.3 12 條未解 CR（全部 OPEN_HOLD_DO_NOT_PROMOTE）

| CR | Description | Status | Unlock gate | Disposition |
|---|---|---|---|---|
| CR-KAF-01 | Owner/K0/Frozen Oracle/正式 repo baseline 未凍結 | HOLD | Owner 正式授權與 digest 綁定 | OPEN_HOLD_DO_NOT_PROMOTE |
| CR-KAF-02 | source/ 65 檔 rights/editions 與 local corpus 逐檔權利未核 | HOLD | 每檔 edition/license/rights_ref 完成 | OPEN_HOLD_DO_NOT_PROMOTE |
| CR-KAF-03 | E10-10T／E12-11+1／PRIOR-11+1 名冊與 namespace 邊界待裁決 | HOLD | Owner 凍結名冊；三方隔離測試通過 | OPEN_HOLD_DO_NOT_PROMOTE |
| CR-KAF-04 | KAF Record Envelope 正式欄位、event schema 與 as_of 投影未凍結 | HOLD | schema v1 候選 freeze + migration 負例 | OPEN_HOLD_DO_NOT_PROMOTE |
| CR-KAF-05 | stale 傳播精確演算法、scope intersection 與 cross-version feedback 邊界未凍結 | HOLD | typed graph 撤回／修訂演練與循環負例 | OPEN_HOLD_DO_NOT_PROMOTE |
| CR-KAF-06 | SUNF 16 契約／24 不變量與 KAF／v3 schema 的跨欄位對映尚未全量落地 | HOLD | 16 契約欄位映射表與 machine gates | OPEN_HOLD_DO_NOT_PROMOTE |
| CR-KAF-07 | HY-LTK_Workspace 5,796 檔供應鏈／權利／可執行風險與 private boundary 未逐檔審計 | HOLD | 只讀 quarantine 清冊、extension/SHA 白名單與無 .pem 掃描 | OPEN_HOLD_DO_NOT_PROMOTE |
| CR-KAF-08 | HY-LTK v114 之 CKRS-RUNTIME-001、SWOF-SCOPE-001、L3–L5 與 formal HC 仍缺口 | HOLD | HY Owner 另案解鎖；不得由 KAF 升格 | OPEN_HOLD_DO_NOT_PROMOTE |
| CR-KAF-09 | HY-LTK 唯讀 adapter 的版本 pin、API 邊界、rate/timeout 與 read-only 認證未實作 | HOLD | adapter 契約＋negative cases＋獨立 review | OPEN_HOLD_DO_NOT_PROMOTE |
| CR-KAF-10 | HQMCF IR4 bridge／math guard／independent review 與可選 Profile 尚未驗證 | HOLD | 缺任一即 INSUFFICIENT_BRIDGE；不得建第九 QF | OPEN_HOLD_DO_NOT_PROMOTE |
| CR-KAF-11 | A0–A4 等預算評測、holdout 與 Owner 事前門檻未定義／未跑 | NOT_RUN | Owner 核准 protocol 後另案實跑 | OPEN_HOLD_DO_NOT_PROMOTE |
| CR-KAF-12 | SUNF production Runtime、actual provider effect/readback、RuntimeLKG 與密碼學簽章未建 | HOLD | 新 scope 與 AES RUNTIME_EFFECT grant；不得用工程 grant 代替 | OPEN_HOLD_DO_NOT_PROMOTE |

### 10.4 12 類 OPEN_HOLD

| Hold | Topic | Source gaps | Unlock |
|---|---|---|---|
| OH-01 | Owner ACK / K0 / Frozen Oracle / repo baseline / budget | CC-01,CC-02,SI-01,E12-GAP-21,G-RT-16 | Owner signed scope/ADR/budget/subject+scope digest |
| OH-02 | RUNTIME_EFFECT authority supersession and AES-EAG/IAG adoption | CC-01,CC-02,SI-01 | Owner ADR after independent functional-equivalence review; keep HOLD otherwise |
| OH-03 | SUNF product Runtime / actual provider effect+readback / RuntimeLKG | G-RT-04,G-RT-08,G-RT-16 | new RUNTIME_EFFECT scope + Native Host/Provider enforcement + readback + restore drill |
| OH-04 | E12-KAF product Registry implementation / SQLite transaction / migrations | G-RT-05,G-RT-15,LL-GAP-05,LL-GAP-12 | approved schema/version + store implementation + stateful tests |
| OH-05 | Source editions / rights / 11+1 roster / PRIOR namespace | LL-GAP-08,LL-GAP-09,SI-05 | Owner rights registry and edition/roster freeze |
| OH-06 | HY private corpus / trusted issuer / L3-L5 / adapter | G-RT-16,LL-GAP-04,E12-GAP-17 | rights/supply-chain audit, independent review, read-only environment |
| OH-07 | HQMCF gates / IR4 bridge+CP/TP/TNI / QF label conflict | LL-GAP-02,LL-GAP-03,LL-GAP-06,LL-GAP-07,E12-GAP-07 | math reviewer/Owner adjudication and actual proof receipts |
| OH-08 | A0-A4 / B0-B4 evaluation and performance claims | G-RT-17,SI-16 | preregistered protocol, holdout, Owner thresholds, actual runs |
| OH-09 | AAT-07/08 behavioural validation | G-RT-22 | fresh-AI clean-room generation and migration adapter implementation/run |
| OH-10 | External tools installation / TRC / Lean / pytest / remote CI | SI-10,E12-GAP-19,TOOL-GAP-02,TOOL-GAP-03 | TRC probe/pin/license/CVE/rollback and installed environment |
| OH-11 | Cryptographic signatures / principal registry / COI / external trust anchor | G-RT-07 | separate key management and trust anchor scope |
| OH-12 | Mutable external drift / re-snapshot / tree variant attestation | G-RT-10,G-RT-25,LL-GAP-11 | new snapshot run; never overwrite prior receipt bytes |

### 10.5 98 gaps 與 A0–A4 邊界

- 原始 gaps：98；其中 68 在文件/schema/local-harness scope 關閉，30 為 partial residual hold（精確細分見 `GAP_REMEDIATION_LEDGER.json` counts_by_disposition 與 OPEN_HOLD 12 類）。
- A0–A4 全部 `NOT_RUN`；不得填成功率、成本節省、品質改善或飛輪收益。

---

## 11. 來源、授權、版本與證據鎖

### 11.1 權威輸入 manifest

| ID | Role | Path | Bytes | Lines | SHA-256 |
|---|---|---|---|---|---|
| SUNF-V4-PRIMARY | admitted_primary_blueprint | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md | 175833 | 1448 | 34cfc046ba6e929f…50e8bffb |
| E12-V2-PRIMARY | admitted_primary_blueprint | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md | 133899 | 1159 | 2041061eaaa14c9e…8cf14f7e |
| SUNF-V4-ANNEX | normative_annex | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/remediation/SUNF_v4_REMEDIATION_ANNEX.md | 17726 | 197 | 55a3770c6d7e01ac…6fddd6de |
| E12-V2-ANNEX | normative_annex | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/remediation/E12_v2_REMEDIATION_ANNEX.md | 19191 | 157 | 49736eed9a0f6d43…0b3cf391 |
| CANONICAL-PLAN-UPGRADED | skeleton_canonical_plan | AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md | 53552 | 440 | 6a8f309f470de2f5…d13b3b69 |
| STRICT-CONTRACT-V2 | strict_contract_schema | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/contracts/e12-cre-kaf-integration-contract-v2.schema.json | 40649 | 1758 | 1aea5f2bc5205da0…0da59fa3 |
| SUNF-16-CONTRACT-TRACE | traceability_input | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/remediation/sunf-16-contract-traceability.json | 8961 | 169 | dfd1990c20503029…df6b708c |
| SUNF-24-INVARIANT-TRACE | traceability_input | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/remediation/sunf-24-invariant-traceability.json | 10576 | 225 | a027fa2e7b6ff800…fe91084d |
| SUNF-12-EVENT-TRACE | traceability_input | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/remediation/SUNF-12-EVENT-TRACEABILITY.json | 4278 | 117 | d7633fe5f3bd6f8e…ce3267e2 |
| GAP-LEDGER-98 | residual_gap_ledger | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/GAP_REMEDIATION_LEDGER.json | 184572 | 2168 | 956b014416cc7f5e…c5a635c8 |
| OPEN-HOLD-12 | open_hold_register | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/remediation/OPEN_HOLD_REGISTER.json | 3658 | 129 | 9e413d47d38e0834…788794c3 |
| TOOL-MATRIX-167 | tool_coverage_matrix | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/deliverables/remediation/tool-technology-coverage-matrix.json | 195159 | 4053 | 8b3dca9e36aa8e94…9034d9d1 |
| OWNER-AMBP-ADMISSION | owner_authorization_record | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/ambp-compilation-admission-2026-12-25/control/OWNER_AUTHORIZATION.json | 5695 | 119 | a3776db1c12d2b51…5560c051 |
| FRESH-REVIEW-V3 | prior_independent_review_receipt | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/global-integration-audit-2026-12-25/research/lanes/fresh_review/fresh_review_v3.json | 11387 | 206 | d8baf751621387d7…6c114d5a |

### 11.2 交付與版本鎖

- AMBP revision：`2026.12.26-ambp-v1.0-full-scope`；strict bundle：`bundle/e12-kaf-ambp/`（六成員；Blueprint Compiler 0.6.0 驗證）。
- 本文件及相關需求/驗收/工具/來源反向/殘餘帳本均在本次 session folder 與 manifest；不得覆寫舊版。
- 本次「主用 + 可執行施工」授權不表示產品 Runtime、實際 effect/readback、RuntimeLKG、formal qualification、J5、host attestation 或 production release 已授予或成立。
