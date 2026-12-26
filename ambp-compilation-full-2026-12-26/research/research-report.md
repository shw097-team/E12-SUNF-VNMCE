# SUNF-VNMCE V2.0-HMGF × E12-CRE × E12-KAF｜AMBP 全量編譯研究報告

## summary｜摘要

本輪以已准入的 SUNF v4、E12 v2 為上位藍圖，以 `CANONICAL PLAN v2.0-upgraded` 00–05 為主契約骨架，使用實際 AES 1.1.0／AMBP r18、AES-CKRS 0.8.0、Blueprint Compiler 0.6.0、FDE Stack 0.5.0 工具鏈，完成兩份全量、主用且可執行施工的新版 AMBP。交付含 SUNF 62 條與 E12 50 條 normative requirements、各 62/50 個 NOT_RUN acceptance cases、24/20 個全量 work packages、P0–P7 八階段、16 contracts／24 invariants／12 events、167 個具名工具/技術/工作流/開源項目、98 gap 殘餘帳本與 12 類 OPEN_HOLD。所有本地收據維持 `TEST_ENV_ONLY`；正式產品 qualification、Owner ACK、J5、host attestation 與 production release 維持 `HOLD／FAIL-CLOSED`。

## original_intent｜原始意圖、設計原意與用戶現況

- 用戶現況：v4／E12 v2 已准入為 AMBP 編製 primary inputs，但 SUNF 產品 Runtime、E12-KAF product Registry、actual provider effect/readback、RuntimeLKG 皆尚未實作；12 類 hold 未關閉。
- 原始意圖：把研究來源、領域語義、契約、Runtime 邊界、效果與讀回、保證與 LKG 整理成可累積且可受控施工的工程系統，不建立第二 Agent OS、Runtime、Registry 或排程器。
- 設計原意：一體兩域（SUNF／E12）、分層編譯、證據交接、單一 Writer、單一 Runtime；AES 是唯一工程控制/保證核心，CKRS 是唯一研究證據服務，E12-KAF 是單一 Registry，SUNF 是唯一產品 Runtime。
- 本次授權：Owner 明確要求兩份新版 AMBP 完整全量編寫、自檢修補、獨立審查與 GitHub 出版；並預授權將檢測修補後的新 AMBP 升格為「主用 + 可執行施工」，但不變更正式產品 release 邊界。
- 法位衝突的 RA：D0–D7↔IR0–IR4 在 E12 附件中仍有兩份候選表，本報告保留為 HOLD／需 Owner 裁決；不得靜默選一份。見 `file:E12_v2_REMEDIATION_ANNEX.md:55-57` 與 `file:E12_v2_REMEDIATION_ANNEX.md:98-103`。

## requirements｜全量需求與施工

- SUNF AMBP：62 條 requirement（16 contracts + 24 invariants + 12 events + 10 core），全部對應 acceptance、phase 與 WP；24 WPs 覆蓋 P0–P7，無 scope 縮小、無循環依賴、write_scope 無父子重疊。
- E12 AMBP：50 條 requirement（34 KAF requirements + 16 global audit overlay），20 個 `KAF-W00..W19` work packages，全量 P0–P7；HY-WP01..05 以 alias 保留，避免與 KAF 命名碰撞。
- 施工要求保留完整範圍，不用 M3 垂直切片取代最終範圍；每階段為同一個全量 LOOP 的 gate，未解 hold 不從 DAG 刪除。
- 需求、接受條件與來源錨點見 `file:requirements_remediated.json:1-20`、`file:work-packages-remediated.json:1-20`、`file:acceptance-register.json:1-20`、`file:OPEN_HOLD_REGISTER.json:1-20`。
- 原意保真：需求引用 `file:SUNF_v4_REMEDIATION_ANNEX.md:1-40`、`file:E12_v2_REMEDIATION_ANNEX.md:1-40`；intent ledger 在 `control/AMBP_INTENT_LEDGER.json`，8 個 Owner atoms 全部 verbatim 且投影到交付。

## findings｜研究發現、衝突與 RCA

0. **Independent review v1 REJECT → repair → re-review**：fresh-context reviewer v1 指出三項 blocking（E12 KAF-W00 舊工具鏈/65 sources、SUNF ADR 表空殼、bundle U06 意圖原子非逐字）；本輪已修補並加入 `TOOLCHAIN_DRIFT`/`ADR_TABLE_INCOMPLETE`/`INTENT_QUOTE_NOT_VERBATIM` gate，重跑 90 tests、86/86 mutations；v1 歷史保留於 `deliverables/AMBP_INDEPENDENT_REVIEW_v1.md`，待 fresh re-review。

1. **權威與範圍**：AES 1.1.0／AMBP r18 是唯一控制/保證核心，不可被 legacy ECP/TQAEP 名稱取代；`ASC-SUNF-E12-001` 仍 `CANDIDATE_OWNER_HOLD`。RCA 為舊文件以名稱對齊而忽略 authority domain；修補為雙欄位映射與負例。
2. **契約語義不足**：16 契約不能只列名，24 不變量不能只列標題，12 事件必須有唯一 writer candidate 與 envelope；本 AMBP 全量展開並要求 machine gates。見 `file:sunf-16-contract-traceability.json:1-20`、`file:sunf-24-invariant-traceability.json:1-20`、`file:SUNF-12-EVENT-TRACEABILITY.json:1-20`。
3. **工具覆蓋與防降級**：167 個名稱逐項保留，包含 AES、CKRS、PA-ASES、FDE、SQLite FTS5、QMD、Tree-sitter、DuckDB、Parquet、Docling、Lean、SymPy、Z3、OpenTelemetry 等；全部僅治理狀態，未安裝、未 qualified、未實跑。見 `file:tool-technology-coverage-matrix.json:1-20`、`file:TOOL_REGISTER.md:1-20`、`file:profile-gate-status-register.json:1-20`。
4. **OPEN_HOLD 與評測**：12 holds、98 gaps（68 文件/schema/harness scope 關閉、30 partial residual）、A0–A4／B0–B4 全部 NOT_RUN；不得捏造改善率。見 `file:OPEN_HOLD_REGISTER.json:21-60`、`file:evaluation-arms-remediated.json:1-20`。
5. **漂移與來源反向**：本輪以實際 bytes/hash 重建 30 條 source manifest，including 6 original read-only core sources；`toolchain` receipt 綁定 AES 1.1.0、CKRS 0.8.0、Compiler 0.6.0、FDE 0.5.0。見 `file:SOURCE_REVERSE_AUDIT.json:1-20`、`file:RELEASE-GATE-CROSSWALK.json:1-20`。
6. **RCA 根因分類**：C-01 authority/scope 混淆；C-02 schema 與文件措辭不同步；C-03 只列名未具名映射；C-04 stale/version drift 未以 hash 重算；C-05 evidence 四軸合併；C-06 把 local pass 當 qualification。修補均保留反例與 HOLD。

## evidence｜來源、定位與工具鏈

- 上位藍圖與附件：`file:SUNF_v4_REMEDIATION_ANNEX.md:1-20`、`file:E12_v2_REMEDIATION_ANNEX.md:1-20`、`file:CANONICAL_ADR_RECONCILIATION.json:1-20`、`file:goals-remediated.json:1-20`、`file:intent-traceability-remediated.json:1-20`。
- 來源清冊所覆蓋的原始唯讀核心：`source/SUNF-VNMCE V2.0-HMGF_討論.md`、`source/E12-CRE V2.0 x E12-KAF_討論.md`、`source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md`、`source/12-EDD_12經統一工程解碼字典_藍圖.md`、`source/《道德經》第一思想領域：道的本體論_SWNF工程解密轉譯.md`、`source/HQMCF-QFC V7.0-MCF_藍圖.md`；均只計算 bytes/SHA/lines，未執行任何來源程式。
- 工具鏈 evidence：`assurance/toolchain/aes-version.json`、`aes-doctor.json`、`ckrs-version.json`、`blueprint-compiler-version.json`、`fde-stack-version.json`；AES doctor ok=true，CKRS tree `d793fa13…`（僅本地結構讀回，不是 host attestation）。
- 測試 evidence：`evidence/unit-tests.txt`（90 tests OK）、`assurance/redteam-negative-runner.json`（86/86 mutations caught）、`assurance/secret-scan.json`（0 findings）、compiler official receipts `evidence/compiler-v1-sunf.json`、`evidence/compiler-v1-e12.json`。
- 逆向／覆蓋：`deliverables/AMBP_SOURCE_REVERSE_TRACEABILITY.tsv`、`deliverables/AMBP_REQUIREMENT_TRACEABILITY.tsv`、`deliverables/AMBP_TOOL_COVERAGE.tsv`、`deliverables/AMBP_TRACEABILITY_16.json`、`deliverables/AMBP_TRACEABILITY_24.json`、`deliverables/AMBP_TRACEABILITY_12.json`。
- 獨立檢查：`deliverables/AMBP_INDEPENDENT_REVIEW.md` 與 `assurance/independent-review-receipt.json` 於 fresh-context reviewer 完成後納入；未 ACCEPT 前不得結案。
- CKRS 邊界：本報告是 deterministic coverage heuristic 的 canonical report，不宣稱逐句 semantic truth；`report-audit` 結果保存於 `research/report-audit.json`。

## limitations｜限制、HOLD 與停止條件

1. 本輪沒有 Owner ACK for product release、K0、Frozen Oracle、rights 名冊、RUNTIME_EFFECT scope 或 independent cryptographic attestation；AMBP 主用/可執行施工僅為工程施工基線。
2. SUNF product Runtime、actual provider effect/readback、Native Host enforcement、production RuntimeLKG 與 E12-KAF product Registry/store/migration 尚未實作，仍 HOLD。
3. 12 類 OPEN_HOLD 與 98 gap 殘餘不因本輪編譯或測試 PASS 而關閉；需要 Owner 另案解鎖、rights/edition 審計、runtime scope 與獨立資質證據。
4. HY-LTK 私有語料/工作區 5,796 檔未逐檔權利/供應鏈審計；不執行、不 import、不讀 .pem、不公開私有內容。HQMCF 仍 FAIL-CLOSED，不建第九 QF、第二 Kernel、第二 IR 或第二 Runtime。
5. A0–A4、B0–B4、AAT-07/08 行為驗收全部未跑；所有工具 TRC 未完成；不得宣稱成功率、成本節省、效能改善、正式 qualification、J5 或 production release。
6. 所有本地收據均為 `TEST_ENV_ONLY`；United 等外部 claim 不作為獨立來源；CKRS coverage 只證明檔案被引用，非語義真值。
