# HY-LTK_Workspace 唯讀盤點與 E12-KAF 吸收附錄

**lane：** `lower_lineage`  
**研究日期：** 2026-12-25  
**盤點對象：** `C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\E12-CRE_Workspace\HY-LTK_Workspace`  
**安全邊界：** 本回合僅列舉檔名／大小並讀取 Markdown、文字收據與指定 JSON 中繼資料；未執行、未 import 工作區內任何 `.py/.exe/.dll/.ps1/.bat`，未讀任何 `.pem` 或憑證，未連網、未改寫 HY-LTK_Workspace，也未動原 `REPORT.md`／`claims.json`／`coverage.json`。  
**輸出定位：** 本附錄只提出 E12-KAF 吸收與隔離規劃，不構成正式採納、資格核准、Runtime 接線或新的 Gate 權威。

---

## 1. 上位裁決先於工作區成熟度

原 `lower_lineage` 主文與上位討論已把 HY-LTK 固定在「CTFE-HY／Huayan Reference Profile 候選與唯讀 adapter」的位置：

- `source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md` L139（R01）要求在既有 CTFE Core 上接 HY-LTK reference profile，保留 `LEX/REL/PAT/ARC` schema、revision、dependency、stale、source locator 與 private/public 分離，並明言「不是重寫十/十一套引擎」。
- 同檔 L195 的 D7 准入要求四軸 independent receipts 與 gates，只有既有 TQAEP／Owner 可准入；L75 又把 Owner 核准主權、OpenSpec/K0/ADR/凍結 Oracle 與原不衝突契約置於 AI 候選與外部 SUPPORT 之上。
- `source/12-EDD_12經統一工程解碼字典_藍圖.md` L113 把 E12-KAF 前面的 EDD 定位為單一邏輯字典、11+1 Profile、一套 E12-CTFE Core 與 AFC registry；AFC 是資產層，不是運行時。
- `source/E12-CRE V2.0 x E12-KAF_討論.md` L3477–3495 把 HY-LTK 列為華嚴專域 Reference Profile，而 E12-KAF 是持久化、查詢、導航與演化層；L3030–3032 則把 E12-KAF 定義為 E12-CRE 的內部領域資產層，不是另一個 Agent OS、AES 或 SUNF Runtime。

因此，即使 HY-LTK_Workspace 已有本地候選工程結案、main manifest、public CI 與收據，其最高可達狀態仍只是 **可供證據抽取、方法映射與隔離驗證的 `SUPPORT_ONLY`／`CANDIDATE` 參考來源**。它不得派生任務、訓練模型、授權作用、對外發布，也不得成為第二 Runtime、第二 Registry、第二 Gate 或第二 SSOT。

---

## 2. 唯讀盤點結果

### 2.1 頂層結構與規模

盤點以 PowerShell 遞迴列舉 metadata（檔名、大小、路徑）；總計 **5,796 個檔案、770,325,182 bytes**。

| 頂層項目 | 檔案數 | bytes | 觀察 |
|---|---:|---:|---|
| `.judge1_tmp` | 22 | 1,887,401 | 臨時／外部檢查資料，不屬正式權威。 |
| `.pytest_cache` | 5 | 10,003 | 快取，不屬證據。 |
| `.research` | 30 | 2,961,365 | 研究暫存／輔助資料，需另分法位。 |
| `CLOSEOUT.md` | 1 | 522 | 根結案入口，指向 v1.1.2-r3 / v114。 |
| `control` | 14 | 262,931 | 計畫／控制資料，非 runtime 授權。 |
| `docs` | 36 | 106,177 | `final-v1.1.1`、`final-v1.1.2`、`final-v1.1.2-r2`、`final-v1.1.2-r3` 與 session 文件。 |
| `HANDOFF.md` | 1 | 1,186 | 根交接入口；明列 current 與歷史指標。 |
| `private` | 5,468 | 764,215,824 | 絕大多數 bytes；含私人來源、work、delivery、venv 與收據。只抽讀少數交付文字／JSON，不視為可批次吸收。 |
| `public` | 122 | 109,296 | 公開投影；`public/HY-LTK/README.md` 明示 CANDIDATE / FAIL-CLOSED。 |
| `scripts` | 97 | 770,477 | 可執行自動化與測試腳本；本 lane 未執行、未 import。 |

副檔名掃描顯示工作區含大量執行或供應鏈資產：`.py` 2,456、`.pyc` 2,343、`.json` 259、`.md` 248、`.exe` 21、`.dll` 10、`.bat` 2、`.ps1` 1，以及 1 個 `.pem` 檔的 metadata；**該 `.pem` 及其他憑證類內容均未開啟**。此結構說明 HY-LTK_Workspace 不能被整個目錄直接搬入 E12-KAF；必須先做檔案級權利、角色、可執行性與敏感性分類。

### 2.2 README／CLOSEOUT／HANDOFF 的現行入口

工作區根目錄沒有 `README.md`；實際入口是根 `CLOSEOUT.md`、`HANDOFF.md`，另有 `public/HY-LTK/README.md` 說明公開投影。

- `CLOSEOUT.md` L3–4 明示最新結案是 **v1.1.2-r3 / v114**，terminal 為 `LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED`，且括號註明「本地候選，不是正式 qualification」[HW-001]。同檔 L11 仍列 `CKRS-RUNTIME-001`、`SWOF-SCOPE-001`、`L3-L5`、formal HC/CT03/04–05 未完成 [HW-002]。
- `HANDOFF.md` L21–25 把 `current_handoff.json`、`delivery_manifest.json`、舊 `hy_ltk_cli.py`／`hy_ltk_cli_v112.py`、舊 ledger 列為歷史，不得作現行入口 [HW-003]。因此吸收時必須只認 main manifest／current handoff／v114 receipt 這條現行指標，不引用舊 v112 的 75 hits。
- `public/HY-LTK/README.md` L3–5 明言 `CANDIDATE / FAIL-CLOSED`，且是受限公開投影，不是 release、資料權威或第二 runtime [HW-004]；L8–11 又界定公開範圍只有自有代碼、validator、query CLI、合成 fixtures、候選 CI 與方法文件，不含原典、私有 corpus、holdout、憑證或 logs [HW-005]。

### 2.3 `docs/final*` 的版本線與成熟度

1. **v1.1.1**：`docs/final-v1.1.1/README_FINAL_v1.1.1.md` L3–4 明示 terminal 為 `GOAL_DELIVERED_CONVERGENT_LOCAL_CANDIDATE`，L3–L5 仍 MISSING/FAIL-CLOSED [HW-006]。`HY-LTK_FINAL_REPORT_2026-12-14_v1.1.1.md` L9–11 把本地必要任務完成與外部資格軸分開：獨立語義評審、獨立 holdout/issuer、真實 native receiver 均未取得 [HW-007]；L75–77 更將 C3 same-model candidate、C5 獨立 review = 0、正式 release FAIL-CLOSED、L3/L4/L5 未取得，以及 V7 1000-case 原件缺失列為限制 [HW-008]。
2. **v1.1.2-r3 / v114**：`docs/final-v1.1.2-r3/CLOSEOUT_v1.1.2-r3.md` L11–12 只稱必要本地候選責任已驗證，明示 formal HC、L3–L5、CKRS runtime 與 SWOF 上游 scope 仍未完成 [HW-009]。`HANDOFF_v1.1.2-r3.md` L74–76 的硬邊界要求不把本地候選升格為 formal release／qualification，不公開私有 ledger、CBETA 原文、CKRS/AMBP 文件、holdout 或憑證，且不改寫 v111–v114 歷史 receipts/manifests [HW-010]。
3. `docs/final-v1.1.2-r3/HY-LTK_FINAL_ACCEPTANCE_2026-12-14_v1.1.2-r3.md` L4 再次註明 `LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED` 不是 formal qualification [HW-011]。L13–14 的交易帳是 127 個 rc.2 source entries 全入帳，但 **98 entries 有 atoms、29 entries 為 inventory-only** [HW-012]；L50–54 明示不宣稱 formal HC PASS、L3/L4/L5、CKRS runtime、29 inventory-only 為語義 atom，且 10,571 REFERENCE occurrences 不是需求定義 [HW-013]。
4. 公開交付雖記錄 repo SHA、CI success、allowlist scan PASS、readback 14/14，但公開 summary 只放聚合數字與 source-coverage 計數，私有 ledger 原文不公開 [HW-014]。`PROMOTION_AUDIT_v1.1.2-r3.md` L33–34 又確認 C3 same-model candidate、benchmark dev scope、L3–L5、CKRS runtime、SWOF-SCOPE-001 仍是設計上未升格，而非錯放 [HW-015]。
5. `SWNF_REUSE_ENTRY_CURRENT.md` L3–4 將自身入口標為 LOCAL CANDIDATE / FAIL-CLOSED [HW-016]。L10–14 的可／不可表限定：可做 append-only 候選查詢、candidate/history/revoked/stale 分離、6 context packs、impact/revoke/delta 演練與 CKRS 唯讀知識來源；不可宣稱原典語義已獨立核證、candidate 當 qualified/release、公開原文或私有 corpus/holdout、成為第二 runtime/Gate/SSOT 或宣稱 CKRS 已整合 [HW-017]。

### 2.4 private delivery 收據與 machine-readable evidence

- `private/delivery/final_receipt_v114.json` L261–271 的 disposition 仍是本地候選工程結案；`not_claimed` 清單拒絕宣稱 formal HC PASS、L3 獨立資格、L4 native use、L5 release、CKRS 已採納／建置／整合、REFERENCE 是需求定義、29 inventory-only 已語義覆蓋 [HW-022]。
- `private/delivery/current_handoff_main.json` L29–33 保留 `CKRS-RUNTIME-001`、`SWOF-SCOPE-001`、`L3-L5` 為 open [HW-023]。
- `private/delivery/delivery_manifest_v114.json` L281–289 顯示 L0/L1/L2 complete，但 L3/L4 為 MISSING、L5 為 FAIL-CLOSED；`missing: []` 只表示交付檔沒有缺件，不代表外部資格通過 [HW-024]。
- `private/delivery/public_remote_receipt_v114.json` L22–28 記載掃描 PASS、公開 SHA `91a1148f093c...` 與 public tree digest，但等級明寫 `PUBLIC_CANDIDATE_SYNCED (not L5)` [HW-025]。
- `private/delivery/CLOSEOUT_v1.1.2-r3.md`、`HANDOFF_v1.1.2-r3.md`、`HY-LTK_FINAL_ACCEPTANCE_v1.1.2-r3.md` 與 `docs/final-v1.1.2-r3/` 對應檔內容一致，屬同一版本線，不應重複計為多個獨立證據。

### 2.5 CKRS FIT/GAP 與重用邊界

`docs/final-v1.1.2-r2/CKRS_AMBP_FIT_GAP_v1.1.2.md` 是理解 HY-LTK 與 E12-CKRS/CKRS 關係的關鍵：

- L15 明示 CKRS 不是既存 runtime、亦無 HY-LTK 專屬 schema；原件對 HY-LTK／SWNF／LTK 命中為 0，machine_summary 自述 FAIL-CLOSED、`NOT_RUN`、`bundle_digest=null` [HW-020]。
- L16–18 明示 CKRS 的 32 REQ／64 cases 不是 HY-LTK 分母；可複用的是方法與契約欄位，不是產品權威；不得把 CKRS Gate／summary／`VERIFIED` 直接投影成 HY PASS，且本次未安裝、編譯或真實 run，不能宣稱整合 [HW-021]。
- `SWNF_REUSE_ENTRY_CURRENT.md` L57–63 亦要求 HY-LTK 只作 local/project 唯讀來源，引用時保留 `source_refs`、`claim_scope`、`information_loss`；若 CKRS 需 `observed_at/published_at/independence`，另寫 adapter 投影，不改 ledger、不把 CKRS 分母帶入 HY，任何「已整合／已 native 使用／已 qualification」均須新證據 [HW-018]。
- 同檔 L69–73 把產品查詢（661 records／708 revisions snapshot）與研究證據（v114 ledger 17,155 segments）分開，私有 ledger 含上游定位且不進公開 repo，consumer 只引 id／裁決而不搬全文 [HW-019]。

---

## 3. 成熟度判定

| 面向 | 可確認事實 | 成熟度／法位 | E12-KAF 可吸收性 |
|---|---|---|---|
| 本地工程結案 | D1–D8 本地結案、manifest、public CI、readback 有收據 | `LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED`，非 formal qualification | `SUPPORT_ONLY`：可作成熟度、來源與方法證據；不得升格 |
| 原典語義／獨立審查 | 127 entries 入帳但 29 inventory-only；C3 為 same-model candidate，C5 獨立 review 0 | `CANDIDATE`／`MISSING`，無 L3 獨立資格 | 只可作候選 Profile；不得當語義真值或全覆蓋 |
| 公開 repo／CI | 公開 validator、tests、docs、scan PASS、public tree digest | `PUBLIC_CANDIDATE_SYNCED (not L5)` | 可作公開 reference 證據；不得當 L5 或生產准入 |
| CKRS runtime | FIT/GAP 0 HY 命中、無專屬 schema、runtime MISSING_EVIDENCE | `FAIL-CLOSED`／`MISSING_EVIDENCE` | `SUPPORT_ONLY` 方法欄位；不得宣稱整合 |
| Native／L4／L5 | native receiver、independent holdout、L3-L5 均缺 | `MISSING`／`FAIL-CLOSED` | 僅隔離研究；不得授權、訓練、派工、發布 |
| Private corpus／ledger | 私有、含上游定位與 CBETA 限制 | `PRIVATE_ISOLATED` | 不得搬入公開／共享 KAF；只可保留 metadata／id 引用 |
| 可執行 code／binary | 工作區含大量 `.py/.pyc/.exe/.dll/.ps1/.bat` | 本 lane 未執行、未 import、未驗簽 | 隔離待審；不可直接進 E12-KAF 可執行代碼庫 |

---

## 4. 吸收什麼、如何映射進 E12-KAF 五類資產

`source/E12-CRE V2.0 x E12-KAF_討論.md` L3194–3206 的五類邏輯資產為 Knowledge Library、Algorithm Library、Function Library、Code Library、Data Library；五類共享統一 Registry 與 typed dependency graph，但實體仍可由 Markdown/JSON/TEI、Git metadata、原生程式庫、Git repo、Parquet/JSON 等承載。**統一資產身份不等於把 HY-LTK_Workspace 整體複製，也不等於建立第二 Runtime／第二 Registry。**

| E12-KAF 資產類 | 可吸收輸入（限本案） | 如何映射 | 禁止／隔離 | 退出條件 |
|---|---|---|---|---|
| Knowledge Library | `public/HY-LTK/README.md` 的範圍聲明、`docs/final-v1.1.2-r3/CKRS_AMBP_FIT_GAP_v1.1.2.md` 的方法／邊界、`SWNF_REUSE_ENTRY_CURRENT.md` 的引用契約與法位 | 映射為 KAF 的 `SourceRef`、`Claim`、`MethodNote`、`BoundaryNote`；保留 `source_refs`、`claim_scope`、`information_loss`、版本與線索；必要時對應 EDD `Record`、`Provenance`、`Conflict` | 不吸收私有 ledger 原文、CBETA 原典、私有 corpus、holdout；不把候選語義、same-model C3、inventory-only 29 檔寫成 accepted knowledge | 每條有來源版本、權利、角色、限制與失敗路徑；未閉合者標 `CANDIDATE`／`OPEN` |
| Algorithm Library | 可從公開方法文件抽出的候選查詢／版本／stale 分離與 impact／revoke／delta 演練程序；CKRS FIT/GAP 的場位與欄位方法 | 以 EDD `IR3`／`AFC` 要求落成候選 AlgorithmRecord：domain、assumptions、algorithm、complexity、negative cases；與 CTFE-HY reference profile 對接但不重定義 | 不把 HY-LTK 的本地 closure 數字、CI success、read-only query 性能當作新定理或正收益；不把 Q／H profile 混入；不從工作區 `.py` 直接匯入未審算法 | 有固定問題、假設、反例、終止與資源界；獨立重跑／review 前只可 `CANDIDATE` |
| Function Library | `verify/query/show/impact` 等介面的候選契約語意、candidate/history/revoked/stale 的輸出欄位、6 context packs 的候選描述 | 映射為 EDD/FAC 候選 `FunctionSpec`：input/output、pre/post、invariant、effects、scope、failure semantics；註明「唯讀、不派工、不授權、不訓練、不發布」 | 不將 `hy_ltk_cli_current.py` 視為合格函數；不執行、不 import、不安裝成 E12工具；不把 product query 與 semantic ledger 混為同一資料源 | 在隔離環境中有 frozen oracle、介面測試、負向案例與授權邊界；未測試前 `SUPPORT_ONLY` |
| Code Library | `public/HY-LTK` 的自有 validator／tests／docs 可作候選 reference code；v114 的版本 pin 與 digest 可作供應鏈 metadata | 以 Git commit、license、SBOM、scan、ast／symbol index 映射，掛入 KAF 的 `CodeArtifact` 與 `depends_on`；保留 `commit_sha`、tree digest、測試收據 | 禁止搬入私人 `scripts/`、`.exe`、`.dll`、`.ps1`、`.bat`、venv、憑證、`.pem`；本 lane 未執行任何程式，故不得寫成已驗證可執行 | license／security／供應鏈／獨立 review 齊備；只進 sandbox candidate，未經 Owner/TQAEP 不進 production |
| Data Library | `final_receipt_v114` 的聚合數字、manifest digest、source coverage 計數、public tree digest、readback 結果、661/708 snapshot metadata、17,155 segments 計數 | 以 `DataManifest`／dataset card 形式映射：分類、權利、時間、digest、覆蓋率、限制、不可外推欄位；只存 metadata 與可公開聚合值 | 私有 corpus、CBETA 原文、holdout、私有 ledger 原文與憑證一律隔離；不因 receipt 可讀就搬資料；不把聚合覆蓋率寫成語義真值 | 有 rights/classification/retention/export 限制，任何原文或敏感資料另案核准；維持 `PRIVATE_ISOLATED` |

### 4.1 可直接支援 E12-CRE/CKRS 的內容

1. **參考 Profile 與邊界語言**：`public/HY-LTK/README.md`、`SWNF_REUSE_ENTRY_CURRENT.md`、`CKRS_AMBP_FIT_GAP_v1.1.2.md` 提供「候選／歷史／撤銷／stale 分離、唯讀查詢、不得升格」的現成治理詞彙，可直接映射到 E12-KAF 的知識資產類型與狀態機，但不能代替 E12-EDD 的 `LEX/REL/PAT/ARC` 定義。
2. **來源引用契約**：`source_refs`、`claim_scope`、`information_loss` 與 `native_semantics=null`／`independent_review=MISSING` 的負向欄位，適合作為 KAF 的 `KnowledgeAsset` 追溯欄位；缺 `observed_at/published_at/independence` 應明列為 adapter gap，不得假裝已有。
3. **版本與 receipt 文化**：v114 manifest、final receipt、current handoff、public remote receipt 示範了「主用指標 vs 歷史指標」分離；可作為 E12-KAF `Revision`、`Provenance`、`Dependency`、`Stale` 的證據範例。
4. **公開／私人隔離策略**：public 只放自有代碼、合成 fixtures、聚合數字；private ledger 與原典原文不外流。這與 E12-KAF 的 rights、scope、stale、不可公開私有資料原則相容。

### 4.2 只能隔離、標記或拒絕的內容

- **不得吸收為 Runtime／Registry／Gate**：HY-LTK Workspace 的 script、CLI、manifest、local ledger、private sources、control recipes 都不能取代 E12-CTFE、E12-KAF 或 SUNF/TQAEP 的既有權威。
- **不得作為派工／訓練／授權／發布來源**：`SWNF_REUSE_ENTRY_CURRENT.md` L10–14 與 L75–81 明示不能當第二 runtime、Gate、SSOT，不能新增 ACTIVE training/promotion；`TaskAccepted`、`ExperienceAdmitted`、`CapabilityQualified`、`Promotion` 必須保持不同法位。
- **不得把公開 CI 當 L5**：`public_remote_receipt_v114.json` 自標 `PUBLIC_CANDIDATE_SYNCED (not L5)`；`readback 14/14` 只證明公開檔可讀取、不是語義正確。
- **不得把 CKRS FIT/GAP 當整合**：CKRS 無 runtime、無專屬 schema、兩原件 0 命中，`runtime=MISSING_EVIDENCE`、`not_claimed` 已明列；只有方法欄位可作 adapter 候選。
- **不得把本地 `LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED` 當 E12-KAF `QUALIFIED`**：它只是本地候選工程結案標籤；E12-KAF 仍需四軸證據與既有 TQAEP／Owner 准入。
- **不得把 `.py/.exe/.dll/.ps1/.bat` 或 `.pem` 帶進共享資產**：本 lane 未執行也未讀密鑰；供應鏈、license、CVE、簽章、sandbox 與 Owner 授權均尚未在 E12 端驗證。

---

## 5. 吸收施工 WP 與退出條件

以下 WP 僅為 `P`（提案），不得直接變成 repo commit 或 runtime 變更。

| WP | 工作內容 | 輸入／介面 | 退出條件（Exit） | 回退／阻斷 |
|---|---|---|---|---|
| HYW-WP0 安全盤點凍結 | 重跑只讀 metadata inventory；排除 `.pem`、憑證與敏感檔；固化檔案數、bytes、digest 與排除清單 | HY-LTK_Workspace 根；不執行 | 得到可重算 inventory、排除原因與 lane 只寫本目錄之證明 | 任一憑證被讀或有程式被執行即 `HOLD`；回退不做 |
| HYW-WP1 權利與分級 | 逐類分 public／private／內部／禁止；為 Knowledge、Data、Code 建 rights/classification/retention | public README、delivery receipt、private tree metadata | 每項有 `rights_ref`、visibility、可引用範圍；private 不進共享 KAF | 權利不明或憑證路徑→隔離 `FAIL-CLOSED` |
| HYW-WP2 CTFE-HY Profile crosswalk | 將候選詞義／映射欄位對到 E12-EDD `LEX/REL/PAT/ARC`、`Record identity`、`source_refs`、`claim_scope`、`information_loss` | `SWNF_REUSE_ENTRY_CURRENT`、HY rc.2 文件、E12 字典 | 欄位級 diff、missing fields、不可映射項與 loss 清單；所有新欄位走 append-only | 缺原典／缺 sense／缺 review→保持 `CANDIDATE`，不得改原 R1 |
| HYW-WP3 證據與差集對齊 | 把 127 entries、98 with atoms、29 inventory-only、17,155 segments、661/708 snapshot 分開記錄；標 C3 same-model、C5=0 | v114 receipt、acceptance、source coverage metadata | KAF 資料模型中沒有把 inventory-only 或 REFERENCE 計入語義分母；每個 gap 有 reason/evidence | 分母混用、C3 升格、C5 假 PASS→`HOLD` |
| HYW-WP4 五類資產候選封包 | 產出 Knowledge／Algorithm／Function／Code／Data 五個 KAF 候選 manifest；每項有狀態、provenance、negative case | WP1–WP3 | 五類均由 E12-KAF 統一 Registry 引用，無第二 Registry；私有內容不搬運 | 任一類需執行未審程式或公開私有資料→`BLOCKED` |
| HYW-WP5 唯讀 adapter 契約 | 定義唯讀 `lookup/show/context-pack/impact` 的候選契約與輸出 schema；不得有派工／授權／training／publish API | public CLI docs、method notes；不執行 | 契約有 pre/post、stale/revoked 行為、no-effect、negative fixtures；source digest pinned | adapter 需要寫 ledger、授予 effect 或自簽 PASS→拒收 |
| HYW-WP6 版本與 stale 掛接 | 以 v114 current 指標為準；歷史 v111–v114 原樣保留；掛入 KAF dependency／stale closure | manifests、handoff、receipts | current pointer 唯一；舊 CLI／manifest 只作 `SUPERSEDED`／history；變更能反向傳播 stale | 以舊 v112 或舊 `current_handoff.json` 作 current→`HOLD` |
| HYW-WP7 隔離實測與獨立審查 | 在 Owner 核准 sandbox 對公開 synthetic fixtures 作靜態檢查、schema 驗證與負向案例；不執行原生工具鏈之外的二元檔 | public projection、frozen contract | 取得各自可重算的 receipt，分清 LOCAL/CANDIDATE/FAIL-CLOSED；不以本地測試宣稱 L3–L5 | 無可信環境、授權或 oracle→只留設計 `CANDIDATE` |
| HYW-WP8 准入與回退 | 把結果送既有 Owner/TQAEP 流程；保留 LKG、撤回與版本回退 | WP0–WP7 | 公開匯入只接受有資格子集；未 qualified 永為候選；可由 main manifest 回到前一版 | 任一必要證據缺、stale、self-review、Rights 不明→`FAIL-CLOSED` |

---

## 6. 與 E12-KAF 五類資產的最終對照

| E12-KAF 五類 | 本案可吸收的 HY-LTK 內容 | 建議狀態 | 不可吸收／需隔離 | 主要理由 |
|---|---|---|---|---|
| Knowledge | 邊界／方法文件、候選詞義與 relation crosswalk、引用契約 | `CANDIDATE`／`SUPPORT_ONLY` | 私有原文、私有 ledger 全文、CBETA 原文、29 inventory-only 當語義 | 知識需 source、sense、context、rights 與 disposition；HY 只提供研究參考 |
| Algorithm | 唯讀查詢、stale/revoked 分離、版本／delta／impact 的候選程序 | `CANDIDATE`／`UNVERIFIED` | 不把 closure 指標當新定理、不把 local PASS 當 algorithm 收益 | E12 的 Algorithm Library 要 domain、assumptions、complexity、negative tests |
| Function | `verify/query/show/impact` 候選函數契約與失敗語意 | `SUPPORT_ONLY`／`CANDIDATE` | 不執行 `hy_ltk_cli_current.py`、不把 CLI 當合格能力、不供派工 | function contract 需 pre/post/invariant/effects/scope；目前沒有 E12 端獨立測試 |
| Code | `public/HY-LTK` 公開 validator、tests、docs（待 license/security 掃描） | `CANDIDATE`／`QUARANTINED` | `private/scripts`、`.exe/.dll/.ps1/.bat`、venv、`.pem`、憑證 | code 尚未在 E12 審查／執行；只可作業界參考，不可成為 runtime |
| Data | 聚合 counts、digest、manifest metadata、source coverage receipts、CI/readback receipts | `SUPPORT_ONLY` | 私有 corpus、holdout、private ledger 全文、CBETA raw、credentials | Data Library 需 rights/lineage/retention；本案只可收 metadata 與聚合證明 |

---

## 7. 關鍵衝突與紅線

1. **名稱成熟度衝突**：`LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED`、`GOAL_DELIVERED_CONVERGENT_LOCAL_CANDIDATE`、GitHub CI success 都容易被誤讀成 formal release。依 `final_receipt_v114`、`SWNF_REUSE_ENTRY_CURRENT` 與 `public_remote_receipt_v114`，它們全都不是 L5，E12-KAF 必須維持 `CANDIDATE` 或 `SUPPORT_ONLY`。
2. **分母衝突**：CKRS 32 REQ／64 cases 不是 HY-LTK 分母；HY-LTK 127 rc.2 entries 中 29 是 inventory-only；這些都不等於 E12 的 11+1 Profile 或 E12-EDD 1075 候選列。KAF 應保留每個來源自己的 denominator source，不做跨來源混算。
3. **來源衝突**：舊 `delivery_manifest.json`、v112 CLI、`current_handoff.json` 是歷史指標；若 E12-KAF 誤用舊指標，會與 current v114 的版本、digest、stale 與計數不一致。必須以 `private/delivery/delivery_manifest_main.json`、`current_handoff_main.json`、`final_receipt_v114.json` 為現行引用。
4. **權威衝突**：CKRS/AMBP 的 Gate、`VERIFIED`、machine summary 與 HY-LTK 的 L0–L5 不是同一套；`CKRS_AMBP_FIT_GAP_v1.1.2.md` 已明示不可互相投影，E12-KAF 亦不得把 HY-LTK 的 readback 當 E12 independent acceptance。
5. **公私邊界**：`private` 佔 764,215,824 bytes，且含大量程式／資料；`public` 只有 109,296 bytes。這不是可全量同步的知識庫。任何私有 corpus、CBETA、holdout、ledger 原文、憑證或 `.pem` 都應保持 `PRIVATE_ISOLATED`，只能以 id、digest、聚合計數或受核准 metadata 引用。
6. **執行邊界**：本 lane 未執行 `.py/.exe/.dll/.ps1/.bat`、未 import 工作區程式、未讀 `.pem`；任何後續真實驗證需另開有權限的隔離環境，且先有凍結 oracle、授權、SBOM/license/security 檢查與回退計畫。

---

## 8. 最終建議

**建議採納為 E12-KAF 的，不是整個 HY-LTK_Workspace，而是其「受治理的唯讀參考 Profile × 邊界證據 × 可反駁方法」**：

- 以 `CTFE-HY／Huayan Reference Profile` 候選身份接入 E12-EDD 的 Knowledge 類，僅吸收經 rights/scope 標註的方法、欄位、限制與聚合證據；
- 以 `SUPPORT_ONLY` 將 `source_refs`、`claim_scope`、`information_loss`、stale/revoked 分離、版本 manifest 與四軸缺口映射進 Knowledge／Data 類；
- 將公開 `validator/tests/docs` 放進 Code／Function 類的 `QUARANTINED_CANDIDATE`，必須經 E12 端獨立的 license、供應鏈、sandbox 與測試審查；
- 保留 private corpus／CBETA／holdout／ledger 原文在私有隔離域，不因可讀取而搬入 E12-KAF；
- 以 HYW-WP0–WP8 的退出條件作為最小施工路線，任何未過權利、獨立 review、L3–L5 或 Owner/TQAEP 准入者，一律 `HOLD` 或 `FAIL-CLOSED`。

**最終裁決：** HY-LTK_Workspace 可作為 E12-KAF 的**隔離證據來源、參考 Profile 與方法對照輸入**；不得作 E12-CRE 的派工者、訓練資料授權者、發布權威、第二 Runtime／Registry，或其任何未經 E12 獨立核證的 `QUALIFIED` 資產。  

**檔案位置與證據：**

- 本附錄：`AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25\e12-cre-kaf-blueprint-2026-12-25\research\lanes\lower_lineage\HY_WORKSPACE_ADDENDUM.md`
- 本章逐筆 claim：`AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25\e12-cre-kaf-blueprint-2026-12-25\research\lanes\lower_lineage\hy_workspace_claims.json`（25 筆，source_path 均為 HY-LTK_Workspace 內相對路徑）
- 安全邊界：本回合只新增上述兩個檔案，未修改原 `claims.json`、`coverage.json` 或其他目錄。
