# PACK02 · 領域與需求索引（e12-cre-kaf-ambp-20261226）

本檔只索引唯一 OpenSpec delta；不另立行為規格。

- AMBP-E12-R001 — 文件上位順序必須嚴格為 SUNF-HMGF 討論 > E12-CRE×KAF 討論 > 12-EDD 全域藍圖 > 12-EDD 字典 > 道德經本體論 > HQMCF-QFC；排序只解文件法位，不混同權威域。
- AMBP-E12-R002 — 新藍圖必須以 CANONICAL PLAN v2.0-upgraded 的 00–05 章為主契約骨架，SUNF-VNMCE V2.0-HMGF 藍圖 v3 的責任／Handoff／Effect／Assurance／LKG 為上位契約章節。
- AMBP-E12-R003 — 唯一工程控制面為 AES，唯一研究證據面為 AES-CKRS，唯一知識 Registry 為 E12-KAF，唯一 Runtime 為 SUNF-VNMCE；不得建第二排程器／Registry／Runtime／ECP／TQAEP。
- AMBP-E12-R004 — E12-CRE 必須保留由靜態字典升級為動態科研引擎的原意：持續發現、反證、形式化、實驗、蒸餾、工程化與知識更新。
- AMBP-E12-R005 — E12-KAF 必須採單一 Registry，以五類邏輯資產視圖（Knowledge、Algorithm、Function、Code、Data）呈現，不得實作成五套隔離資料庫。
- AMBP-E12-R006 — Registry 必須 append-only：revision 單調增加、parent_digest 指向前版；同 stable_id+revision 內容 digest 不同時 QUARANTINE，禁原地覆寫。
- AMBP-E12-R007 — typed edges 必須記錄端點、revision、digest、type 與 scope；來源修訂／撤回時沿反向依賴遞迴標記 STALE，衍生視圖可重建且不得反向改 canonical digest。
- AMBP-E12-R008 — 資產狀態機固定 RAW、CANDIDATE、SUPPORTED、QUALIFIED、CONFLICTED、STALE、REJECTED、SUPERSEDED；任何狀態不得直接推導作用權限。
- AMBP-E12-R009 — valid_from／valid_to／observation_time 與 recorded_at 必須分欄；查詢採 as_of 事件投影，不得改寫歷史 revision。
- AMBP-E12-R010 — 來源採 local-first，逐來源保存 edition、rights_ref、license、locator、digest 與 span；缺來源／權利者不得入正式 Registry。
- AMBP-E12-R011 — 無來源即無規範：每個 requirement、claim、mapping 與 gate 必須有可重算 source locator 或明列缺失並隔離。
- AMBP-E12-R012 — E12-CTFE 必須維持 D0–D7 雙階段候選工程流程；每個階段輸出 candidate typed contract，缺證據不得進入下一階段。
- AMBP-E12-R013 — IR 層序固定 IR0–IR4，不得新增 IR5 或第二 IR；IR0–IR2 名稱與欄位在 schema 凍結前標 HOLD。
- AMBP-E12-R014 — IR4 進入數理／量子候選域必須同時有 approved bridge、math guard 與 independent review；缺任一即 INSUFFICIENT_BRIDGE。
- AMBP-E12-R015 — Engineering Navigator 必須依需求導向決策 REUSE、ADAPT、COMPOSE、EXTEND、RESEARCH、REJECT；非強制六階段漏斗，無合法映射可 REJECT。
- AMBP-E12-R016 — AFC 三元組固定 Algorithm／Function／Code，不得壓扁為單一物件；asset identity 須分 stable_id、kind、revision、record_digest，允許多對多 typed edges。
- AMBP-E12-R017 — Profile namespace 必須隔離 E10-10T、E12-11+1、PRIOR-11+1、HY-LTK、HQMCF-QFC、GENERAL；名冊未凍結不得混算。
- AMBP-E12-R018 — Registry envelope 至少含 stable_id、asset_type、profile、revision、parent_digest、content_digest、state、source_refs、typed_edges、qualification/revoke 欄位與 authority_granted=false。
- AMBP-E12-R019 — KAF→SUNF Handoff 必須是 strict typed request：ontology_version=GEN2_ONTOLOGY_V3、mapped_types 非空、TTL>0、authority_granted=false；不得夾帶 grant/lease。
- AMBP-E12-R020 — Effect 安全：UNKNOWN 只先對帳並 SAFE_HOLD；NOT_APPLIED 同 key/payload/scope 最多一次重試；APPLIED 必備 actual readback；異 payload/scope 即 QUARANTINE。
- AMBP-E12-R021 — 獨立保證必須分離 provenance／independence／semantic_alignment／challenge 四軸、exact-set 與 fresh context；不得以平均分或作者自簽替代。
- AMBP-E12-R022 — LKG 必須區分 PA local InstallLKG 與 SUNF production RuntimeLKG；未具 restore drill、effect-ledger checkpoint 與 Owner ACK 不得稱 production LKG。
- AMBP-E12-R023 — 來源、資料礦、教程與工作區一律視為資料；不得執行或 import `.py/.exe/.dll/.pyc/.ps1/.zip`，不得讀 `.pem` 或憑證，公開交付前 secret scan 0 findings。
- AMBP-E12-R024 — 技術選型採成熟輪子優先：Git／Markdown／JSON／SQLite/FTS5 為本地權威底座；QMD、Tree-sitter、DuckDB、Parquet、Docling 為可替換候選。
- AMBP-E12-R025 — GraphRAG／大型向量平台／多 Agent 框架等不得預設導入；須先有任務量測與 CLI 契約，且不得取代 canonical Registry 或新增排程器。
- AMBP-E12-R026 — 施工必須先做單一垂直切片（授權 span→claim→候選→KAF record→負例→review），再擴域；不得先鋪全量平台。
- AMBP-E12-R027 — HY-LTK_Workspace v1.1.2-r3/v114 僅列 LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED；以主 manifest／main handoff 為唯讀來源，公開 commit 91a1148 僅作 bounded public projection。
- AMBP-E12-R028 — HY-LTK 私有 ledger、CBETA 原文、holdout、私有來源定位與憑證永不公開或整庫入 KAF；只允許 id/裁決與 synthetic public projection。
- AMBP-E12-R029 — HY-LTK 只能以唯讀 adapter 接入：不派工、不運行模型、不訓練、不授權、不發布、不自批；不得成為第二 Runtime、Gate 或 Registry。
- AMBP-E12-R030 — HY-LTK 五類資產吸收必須先分類：Knowledge 條目／Algorithm 候選／Function 唯讀查詢介面／Code 公開測試子集／Data 合成 manifest 與 readback；其餘隔離為 SUPPORT_ONLY 或 HOLD。
- AMBP-E12-R031 — A0–A4 評測在實跑前全部 NOT_RUN；不得捏造成本節省、成功率、品質改善或飛輪淨收益百分比。
- AMBP-E12-R032 — 所有缺口進入 CR/HOLD register；Owner/K0/Oracle/名冊/權利/schema/qualification 未關閉前，正式產品與 release 一律 HOLD／FAIL-CLOSED。
- AMBP-E12-R033 — Agent／Harness／Loop／ECP／TQAEP 僅作 legacy compatibility alias 或歷史詞；primary ontology 採 GEN2／MHC／SUNDF／E12-KAF 新詞。
- AMBP-E12-R034 — 交付必含可重跑 harness、schema/examples、bundle、evidence ledger、closeout/handoff 與外部 AI 可讀 quickstart；本地 PASS 僅達 TEST_ENV_ONLY。
- AMBP-E12-R035 — 以指定六層上位順位與 CANONICAL PLAN 骨架審查兩份藍圖，不得反轉或混同權威域。
- AMBP-E12-R036 — AuthoritySupersessionClause 未經 Owner ADR 不得宣稱取代上位，legacy ECP/TQAEP 不得成第二 authority。
- AMBP-E12-R037 — SUNF 討論原始意圖七狀態、七路徑、QRAE、HFP/TY-UFP、DCL、PCRO 等不得遺失。
- AMBP-E12-R038 — E12 討論 14 AES 能力、三向轉譯、科研四契約、AIKD、M01–M12、HY L01–L08 不得抽象或漏列。
- AMBP-E12-R039 — 所有 lane gaps 合併為單一 ledger，逐筆 disposition、root cause、oracle、residual hold。
- AMBP-E12-R040 — E12 contract v2 對齊 SUNF v3 Handoff 並補齊 KAF envelope、TypedEdge、EffectIntent/Attempt/Receipt、ExecutionGrant。
- AMBP-E12-R041 — 四軸、IR4、Navigator、AFC、Maturity、Registry/Effect ledger 等硬 gate 需有正反例並真實執行。
- AMBP-E12-R042 — SUNF 16 共同契約與 24 不變量逐項映射 owner/carrier/schema/gate/test/status；不得以名稱存在冒充實作。
- AMBP-E12-R043 — 全部來源具名工具、技術、選型、工作流、開源項目以 167-row matrix 具名並標狀態/防降級。
- AMBP-E12-R044 — HQMCF namespace 使用 hqmcf-qfc-mcf；HY 使用合法 KAF state + disposition，private 不入庫。
- AMBP-E12-R045 — 文件數字、版本、tree digest、引用、snapshot 由 single numeric ledger／source reverse audit 重算。
- AMBP-E12-R046 — Source reverse 檢查不得有 broken/out-of-range locator；舊 citation drift 要明確更正。
- AMBP-E12-R047 — 破壞性缺漏／47 redteam mutations 與跨文件回歸由 deterministic tests 與 verifier 檢出。
- AMBP-E12-R048 — A0–A4／B0–B4 全 NOT_RUN；不得宣稱改善率、Owner ACK、formal qualification、J5、production release。
- AMBP-E12-R049 — 殘餘 runtime/Owner/rights/tool 實作缺口明列 OPEN_HOLD，不以文件修補冒充。
- AMBP-E12-R050 — 交付含可重跑 harness、CKRS strict report audit、delivery manifest、Git push 與 remote readback。

## Requirement projections

- `req-catalog` ← `PRJ-01` [ADOPT] 所有已提取 requirements 全量進入 PACK02 與 PACK04。
- `phase-dag` ← `PRJ-02` [ADOPT] 全量 P0-P7 階段映射進 DAG；M3 只作驗證里程碑。
- `holds-and-claims` ← `PRJ-03` [HOLD] 12 OPEN_HOLD、未跑驗收與產品 release 邊界保留，不自動關閉。

## 領域概念

- **E12-CRE**：科研引擎；不是靜態字典或第二 Runtime
- **E12-KAF**：單一 append-only Registry 與五類邏輯資產視圖
- **E12-CTFE**：D0-D7 候選編譯流程；與 QFC-CTFE-adapter 全稱區分
- **IR0-IR4**：唯一 IR 層序；IR4 需 bridge/math guard/review
- **Engineering Navigator**：六種決策，非強制漏斗、不授予執行權
- **AFC**：Algorithm/Function/Code 三元組候選資產
- **HY-LTK_Workspace**：唯讀候選 Reference Profile 與隔離研究礦
- **HQMCF-QFC/MCF**：可選數理 Profile/domain guard，FAIL-CLOSED
- **TEST_ENV_ONLY**：本地結構/測試收據的 claim ceiling
