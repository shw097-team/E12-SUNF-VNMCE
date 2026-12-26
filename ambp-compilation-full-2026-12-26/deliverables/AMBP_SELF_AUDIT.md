# AMBP SELF-AUDIT｜全量編譯自檢、獨立審查 v1 REJECT 修補與再驗證

**Goal**：G-E12-SUNF-AMBP-FULL-20261226｜**Plan**：P-AMBP-FULL-COMPILATION-R1  
**狀態**：`SELF_AUDIT_AND_V1_REPAIR_COMPLETE_READY_FOR_FRESH_REVIEW_2`  
**Claim ceiling**：`TEST_ENV_ONLY`；`host_authenticity_verified=false`；`formal_qualification=false`；`production_release=false`。

本報告逐項回答 Owner 要求的 15 類審查。所有 PASS 僅指本 session 結構、hash、schema、negative mutation 與本地工具鏈回讀；不代表產品 Runtime、正式 qualification 或 production release。

| 軸 | 判定 | 實際檢查與證據 |
|---|---|---|
| 1. 原意保真 | PASS（結構）／PENDING fresh review 2 | 9 個 Owner explicit turns（U01–U09）與 8 個 verbatim atoms；`control/AMBP_INTENT_LEDGER.json` 投影覆蓋 8/8；bundle U06 原子改用 U09 原文「必須收到獨立審查通知，沒問題了才可以結案」；新增 `validate_bundle_sources_atoms` 與 `INTENT_QUOTE_NOT_VERBATIM` 測試；U07 本地憑證/絕對路徑以 `@LOCAL_CREDENTIAL_REF@`、`@WORKSPACE@` 正規化，原意保留。 |
| 2. 破壞性缺漏測試 | PASS | `harness/test_ambp_gate.py` 實跑 90 tests OK；`redteam_negative_runner.py` 86/86 destructive mutations caught、0 missed；新增 `TOOLCHAIN_DRIFT`、`ADR_TABLE_INCOMPLETE`、`INTENT_QUOTE_NOT_VERBATIM` 回歸案例；覆蓋 source hash/path、bundle 六成員/digest/duplicate JSON、DAG cycle/unknown/write-scope 重疊、需求/驗收升格、工具降級、hold 關閉、gap disposition、claim ceiling 與 intent ledger。 |
| 3. 來源反向檢查 | PASS | `sources/ambp_source_manifest.json` 30 entries（14 authority + 10 derived + 6 transitive read-only），逐筆重算 bytes/lines/SHA-256；`deliverables/AMBP_SOURCE_REVERSE_TRACEABILITY.tsv` 30/30；原始 6 核心來源只讀未執行。 |
| 4. 整合／升級回歸 | PASS（結構）／PENDING fresh review 2 | v4/v2 reviewed bytes 不改寫；兩組 bundle 用 Blueprint Compiler 0.6.0 official `validate_bundle_v1(require_exact_six=True, require_open=True)` 驗證；compiler-v1 receipts 與 stdout 已刷新為 current digest；v1 REJECT 3 項 blocking 已修補並有回歸測試。 |
| 5. 飄移審查 | PASS（現時點） | 來源 SHA/bytes/lines 重算；工具鏈 receipts 綁定 AES 1.1.0/r18、CKRS 0.8.0 tree `d793fa13…`、Compiler 0.6.0、FDE 0.5.0；E12 KAF-W00 已改為 current toolchain 與 30-entry manifest，`TOOLCHAIN_DRIFT` 防止舊 AES 1.0.0/CKRS 0.7.0/65 來源回歸；TOOL-001 role/repair 已更新，term/status/anti-downgrade 仍保留。 |
| 6. 需求覆蓋審查 | PASS | SUNF 62 reqs/62 acc（16 contracts + 24 invariants + 12 events + 10 core）；E12 50 reqs/50 acc（34 KAF + 16 global overlay）；每條有 source locator、phase、acceptance、status，全部 acceptance `NOT_RUN`；phase summary 改列完整 ID 清單，不再 min..max 省略；無孤兒 requirement 或缺 acceptance。 |
| 7. 全部工具／技術／選型／工作流／開源項目覆蓋 & 具名 & 防降級 | PASS | `AMBP_TOOL_COVERAGE.json` 167/167 rows、dropped=0、term/status/anti_downgrade preserved；`owner_gate_required=true`；`Polars` 不在來源且 mutation 拒收；兩份 AMBP 文件各 167 terms 均出現；TOOL-001 role/repair 已對齊本輪 1.1.0/r18，歷史 1.0.0/r14 僅列 lineage。 |
| 8. 落地可行性 | PASS（施工規劃）／HOLD（產品 runtime） | P0–P7 每階段有 requirements/WPs；SUNF 24 WPs、E12 20 WPs；每 WP 有 phase、dependencies、exit criteria、rollback、唯一非重疊 write_scope；DAG 無 cycle/unknown；真正 provider effect/readback/RuntimeLKG 仍待另案 RUNTIME_EFFECT scope。 |
| 9. 全系統單一單人 Owner | PASS | Owner 唯一升格/scope/release 權威；Main 唯一 canonical writer；AES 1.1.0 唯一工程控制/保證核心；E12-KAF 單一 Registry；SUNF 單一產品 Runtime；禁止第二 grant/lease/ledger/terminal writer/issuer；三子代理唯讀。 |
| 10. Native E2E 自主執行閉環 | PASS（編譯／驗證閉環）／HOLD（Runtime E2E） | 實際命令鏈：build → Blueprint Compiler compile/validate → 90 tests → 86 negative mutations → CKRS brief/JIT/audit → secret scan → toolchain doctor → fresh review；Native provider effect E2E/actual readback 未授權，保持 HOLD。 |
| 11. 無人值守高自動化 | PASS（設計）／HOLD（runtime） | 全流程 deterministic scripts、manifest、exit code、schema、hash、negative guard 與 fail-closed stop conditions；遇 `UNKNOWN`、drift、secret>0、缺授權或 review reject 即停止；無猜測或自動升格。 |
| 12. 內部衝突 | REPAIRED＋HOLD 保留／PENDING fresh review 2 | 已修復：HY `KAF-W09..W11/W18` 命名碰撞 → `HY-WP01..05` alias；WP write_scope 重疊 → 24/20 互斥目錄；SUNF ADR 表空殼 → 完整 20 ADR（decision/reconciles_to/status/owner），AD15/19/20 `OWNER_HOLD_AUTHORITY` 明列；保留 HOLD：D0–D7↔IR0–IR4 的 R-E12-07/R-E12-16 差異，明列 `HOLD/RECONCILIATION_REQUIRED`。 |
| 13. 各種阻斷 | PASS（fail-closed） | 阻斷條件：來源 hash/bytes/lines drift、bundle 六成員/digest 錯、DAG cycle/unknown/write-scope 重疊、需求/acceptance 缺失、tool 缺名/降級、12 holds 被關、NOT_RUN 升格、claim ceiling 提高、secret scan>0、無 fresh review ACCEPT、RUNTIME_EFFECT 無新 scope。 |
| 14. 鏈路問題 | PASS（結構鏈）／PENDING final publish | source→requirement→acceptance→phase→WP→oracle→rollback 全鏈；Compiler 六成員+discovery+dag；CKRS JIT O0–O5 完成、O6 等 fresh review；Git push/readback 待 final 封裝；Runtime provider effect/readback/RuntimeLKG 仍未授權。 |
| 15. 治理過重 | PASS（無膨脹） | 不新增第二排程器/Registry/批准機關/daemon；沿用 AES Goal/Plan/Grant/Receipt、Blueprint Compiler 0.6.0、FDE 0.5.0；以 hash reference 去重；8 phases 為同一 LOOP 階段。 |

## Independent review v1（REJECT）→ 修補紀錄

- **v1 record**：`deliverables/AMBP_INDEPENDENT_REVIEW_v1.md`、`assurance/independent-review-receipt-v1.json`；subject digest `399a5928…`。
- **B1 修補（KAF-W00 舊工具鏈）**：builder 明確覆寫 `KAF-W00` exit criteria 為 AES 1.1.0/r18、CKRS 0.8.0、Compiler 0.6.0、FDE 0.5.0 與 30-entry manifest；`KAF-W15` 更新為 90+ tests/86+ mutations；`TOOL-001` role/repair 更新；新增 `TOOLCHAIN_DRIFT` gate。相關 JSON/主文/PACK04/dag/control sources 全部重生。
- **B2 修補（ADR 空表）**：SUNF §12.2 與 `deliverables/AMBP_ADR_RECONCILIATION.json` 全量輸出 20 類 ADR 的 domain/decision/reconciles_to/status/owner/derived_from；AD15/19/20 `OWNER_HOLD_AUTHORITY` 保留；新增 `ADR_TABLE_INCOMPLETE`/`ADR_OWNER_HOLD_MISSING` gate。
- **B3 修補（bundle U06 非逐字）**：Owner turns 精確化為 U01–U09；U06 原子改引 U09 原句；新增 `validate_bundle_sources_atoms` 對兩組 bundle sources 與 4 atoms 做 verbatim 檢查與 `INTENT_QUOTE_NOT_VERBATIM` 測試。
- **Advisory 修補**：phase summary 改完整 ID 清單；E12 gap 措辭改 68/30 清楚數字；compiler-v1 stdout 刷新 current digest；intent ledger landing_ref 改現有檔案/註明 forward-looking；PLAN/TASKS 編號同步；U07 本地憑證與絕對路徑正規化遮蔽；本自審補列 v1 blocking。

## 尚未由自審關閉的外部／Owner 項目

- 12 OPEN_HOLD、98 gap residual、rights/editions、Owner K0/Frozen Oracle/名冊、RUNTIME_EFFECT scope、actual provider/readback、RuntimeLKG、formal qualification、J5/host attestation、production release。
- Fresh-context independent review v2：本檔更新後尚未收到新 digest 的 ACCEPT；未 ACCEPT 不得結案或發布。
