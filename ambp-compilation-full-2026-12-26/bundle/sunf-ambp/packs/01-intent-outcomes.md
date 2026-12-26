# PACK01 · 原意、成果與非目標（sunf-vnmce-v2-hmgf-ambp-20261226）

## 原意 ledger（逐輪，不升格推論）
- `U01` [explicit] 你必須先讀取「新版《SUNF-VNMCE V2.0-HMGF_工程整合藍圖》&《E12-CRE × E12-KAF_工程整合藍圖》」SESSION的HANDOFF，**以新版《SUNF-VNMCE V2.0-HMGF_工程整合藍圖》&《E12-CRE × E12-KAF_工程整合藍圖》為上位藍圖，**參考《CANONICAL PLAN｜E12-CRE V2.0 × E12-KAF × SUNF-VNMCE V2.0-HMGF 全域工程整合方案（v2.0-upgraded）》為**主契約為骨架，並依照「用戶現況、原始意圖、設計原意、需求、目標」，最後進行「SUNF-VNMCE V2.0-HMGF AMBP」&「E12-CRE × E12-KAF AMBP」的完整全量編寫製作，並進行自檢修補。**
- `U02` [explicit] 你必須先對本次任務設置可用的「goal 、PLAN、 任務清單」**。**
- `U03` [explicit] AMBP不可直接縮小施工範圍或切片，而是要求在施工LOOP內分施工階段，但最終必須要求是完整全量的版本被落地實作施工。
- `U04` [explicit] 你必須啟用「多子代理併行協作+ "AES、AES-CKRS、AES-PA-ASES Blueprint Compiler " + 完整對應工具鏈」。
- `U05` [explicit] 你必須以「JIT orchestration +HARNESS + LOOP+動態DAG」，對「goal 、PLAN、 任務清單」進行自動化「 編制升級AMBP→檢測/審查/檢查 → 研究 → RCA → 修補 → 回歸 → 驗收」，直到完成任務目標、任務清單。
- `U06` [explicit] 你必須對交付物(新版AMBP)進行對應且必須的「原意保真審查；破壞性缺漏測試；來源反向檢查；整合/升級回歸審查；飄移審查；需求覆蓋審查；全部「工具、技術、選型、工作流、開源項目」的覆蓋度&具名&防降級審查；落地可行性檢查；全系統單一單人Owner；Native E2E 自主執行閉環；適合無人值守高自動化執行；內部衝突；各種阻斷；鏈路問題；治理過重 」的完整「可行/可達成性、檢測、檢查、修補」，最後產出完整可執行、可直接進入實作施工的修補升級新版定案「AMBP」。
- `U07` [explicit] 授權你使用本地「@LOCAL_CREDENTIAL_REF@」憑證，將執行過程的內容、證據、產物和交付上推到"執行目標"的REPO，供外部AI 和工程團隊可以參照REPO進行後續開發。本次任務執行過程的產物，必須分別妥善放在「@WORKSPACE@」。
- `U08` [explicit] 用戶預授權，對於進行「檢測、檢查、修補」後產出的修補升級新版**AMBP** **，直接升格/授權/宣達為「主用 + 可執行施工」。**
- `U09` [explicit] 必須收到獨立審查通知，沒問題了才可以結案。
- `I01` [inferred] 以既有 v4/v2 已受審 bytes、ANSI/UTF-8 JSON/Markdown/SQLite 本地可重算證據、六成員 Blueprint Compiler bundle、CKRS JIT 與 fresh-context 獨立審查組成可維持的編譯閉環。

## 非目標

- no second Runtime/ECP/TQAEP/Registry/grant/lease/ledger/issuer
- no production release or formal qualification under AMBP compilation
- no actual provider effect without separate RUNTIME_EFFECT scope
- no scope reduction to one vertical slice; P0-P7 full phase coverage required

## Owner intent anchors（原文/定位/digest）

- `A01` [explicit] 你必須先讀取「新版《SUNF-VNMCE V2.0-HMGF_工程整合藍圖》&《E12-CRE × E12-KAF_工程整合藍圖》」SESSION的HANDOFF，**以新版《SUNF-VNMCE V2.0-HMGF_工程整合藍圖》&《E12-CRE × E12-KAF_工程整合藍圖》為上位藍圖，**參考《CANONICAL PLAN｜E12-CRE V2.0 × E12-KAF × SUNF-VNMCE V2.0-HMGF 全域工程整合方案（v2.0-upgraded）》為**主契約為骨架，並依照「用戶現況、原始意圖、設計原意、需求、目標」，最後進行「SUNF-VNMCE V2.0-HMGF AMBP」&「E12-CRE × E12-KAF AMBP」的完整全量編寫製作，並進行自檢修補。**
- `A02` [explicit] AMBP不可直接縮小施工範圍或切片，而是要求在施工LOOP內分施工階段，但最終必須要求是完整全量的版本被落地實作施工。
- `A03` [explicit] 用戶預授權，對於進行「檢測、檢查、修補」後產出的修補升級新版**AMBP** **，直接升格/授權/宣達為「主用 + 可執行施工」。**

## Intent atoms / projections（quote-bound）

- `U03-ATOM-1` MUST: AMBP不可直接縮小施工範圍或切片
- `U03-ATOM-2` MUST: 最終必須要求是完整全量的版本被落地實作施工
- `U08-ATOM-1` MUST: 直接升格/授權/宣達為「主用 + 可執行施工」
- `U06-ATOM-1` MUST: 必須收到獨立審查通知，沒問題了才可以結案
- projection `PRJ-01` ADOPT: 所有已提取 requirements 全量進入 PACK02 與 PACK04。
- projection `PRJ-02` ADOPT: 全量 P0-P7 階段映射進 DAG；M3 只作驗證里程碑。
- projection `PRJ-03` HOLD: 12 OPEN_HOLD、未跑驗收與產品 release 邊界保留，不自動關閉。
