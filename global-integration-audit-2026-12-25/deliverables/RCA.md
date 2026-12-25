# RCA｜全域工程整合缺口根因分析

**Claim ceiling**：`TEST_ENV_ONLY`；本 RCA 為文件／契約／local harness 级，不宣稱 runtime 根因或產品 qualification。

## RCA-1｜權威由實作證據反向推導，未有 Owner ADR

- **症狀**：CANONICAL `:22/:234-235/:252/:315` 仍列 ONE ECP/Native PEP/TQAEP；SUNF v3 §4 改為 AES-EAG/AES-IAG；E12 §4/§5 又同時保留 SUNF admission/Qualification→SUNF；討論 `:14669` 明言不應互相取代。
- **5 Whys**：文件法位被當成權威移轉授權 → 沒有 versioned supersession clause → 沒有 Owner ratification status 欄 → schema/harness 沒有 fail-closed 的 authority unresolved gate → 審查以「已寫入新藍圖」當通過。
- **根因**：`AUTHORITY_SUPERSESSION_CLAUSE` 缺失，且沒有把「local functional capability」與「formal authority change」分開。
- **修補**：新增 `ASC-SUNF-E12-001`，`status=CANDIDATE_OWNER_HOLD`，`fail_closed_code=AUTHORITY_UNRATIFIED_HOLD`；未核准 RUNTIME_EFFECT HOLD；`validate_authority_supersession` / `test_authority_supersession_requires_hold_until_ratified`。
- **回歸/預防**：所有藍圖/角色表/事件表檢查唯一 writer；legacy issuer/domain/authority 拒絕；Owner ADR 未提供前不得把狀態改 ACTIVE。

## RCA-2｜KAF 狀態詞與 disposition/隔離欄位混用，且 envelope metadata 未進 schema

- **症狀**：E12 v1 §7.3 用 `state=SUPPORT_ONLY`/`QUARANTINED_CANDIDATE`，不在自己 8-state enum；v1 schema 無 `rights_ref/access_scope/claim_scope/valid_from/...`；profile `HQMCF-QFC` 與 canonical `hqmcf-qfc-mcf` 不一致。
- **5 Whys**：文件先寫概念表 → schema 只抄 identity/state → 未把 canonical envelope 必要欄轉為 required → 未做 stateful/negative tests → resolver 沒有 alias/migration gate。
- **根因**：名詞同居一欄（state vs disposition vs access_scope）且 schema 版本化缺席。
- **修補**：KAF v2 8-state + 獨立 disposition + metadata required；profile canonical enum + alias；private source/access 交叉檢查；`RegistryLedger` 檢 collision/revision/parent/stale；`test_kaf_*`、`test_registry_*`。

## RCA-3｜Handoff/Effect 同名異義，文件比 schema 嚴格

- **症狀**：E12 v1 §5.2 要 `aes_manifest_ref/subject_digest/scope_digest/contract_versions`，schema HandoffEnvelope 沒有；EffectReceipt v1 NOT_APPLIED 可 ACCEPTED 且無 provider receipt/readback time；SUNF v3 reconcile 不比較 observed/readback digest。
- **5 Whys**：E12 自建縮減版同名 envelope，未採 v3 canonical → 沒做 cross-version adapter → 只測 shape，不測 semantic composition → no ledger state/idempotency → no destructive mutation tests。
- **根因**：跨文件契約沒有「同一 canonical type 或唯一 adapter」原則。
- **修補**：E12 HandoffEnvelope v2 完全對齊 SUNF v3 fields；EffectIntent/Attempt/Receipt v2 + EffectLedger；strict gate rejects missing manifest/digest/grant/time/digest mismatch；negative tests + 47 redteam mutations保留。

## RCA-4｜16 契約/24 不變量/12 事件只有 flat list，沒有 owner→gate→test 鏈

- **症狀**：E12 §5.3 一行列 16 名稱並說 mapping CR-KAF-06；§5.4 一行摘要 24；E12 §05 無 12 events；release gate 6 conjunct 無 crosswalk。
- **5 Whys**：先求章節覆蓋 → 未產 machine-readable crosswalk → harness 只查 token 計數 → 沒有 status（DIRECT/PARTIAL/HOLD）→ 沒有 verifier 對每列 oracle。
- **根因**：摘要式承接被當成實作/驗收；缺少 traceability artifact。
- **修補**：`sunf-16-contract-traceability.json`、`sunf-24-invariant-traceability.json`、`SUNF-12-EVENT-TRACEABILITY.json`、`RELEASE-GATE-CROSSWALK.json`、`CROSS_DOCUMENT_CONSISTENCY_MATRIX.json`；`validate_traceability` + release evaluator。

## RCA-5｜來源原意被抽象化，工具/工作流未具名

- **症狀**：SUNF v3 丟失 SUNDF/SUNMF/QRAE/HFP/L2/DCL/Boundary/ST-JIT/QF/Cell Forge/ADR/PCRO/HJ-CTEP/飛輪/Janus 的責任；E12 v1 丟失 14 AES 能力、AIKD、科研四契約、M01–M12、HY L01–L08、Owner contract、教程方法；tool matrix 167 列中 118 OMITTED。
- **5 Whys**：以「最小必要摘要」壓縮原文 → 沒有來源→藍圖消歧表 → 沒有 named-entity 覆蓋 oracle → 沒有 anti-downgrade matrix → 未跑 fresh review 前無反向檢查。
- **根因**：深入來源責任未進 contract 層，摘要式寫作優先於可追溯承接。
- **修補**：A0–A22 原意/工具重建；R-E12-01–25；167-row matrix 全部具名/狀態/防降級；`validate_tool_matrix`；兩個 remediated doc 均附 TOOL_REGISTER。

## RCA-6｜數字、tree、citation、acceptance 鏈漂移

- **症狀**：v1 E12 寫 global upgrade 83 檔（現 82），CANON 舊 64（現 65）；CKRS tree 266f35a8/25df2984/0b37a6ee 三值不分 variant；`CLOSEOUT.md:1-12` 超檔長 11；v1 req acceptance refs `AC--KAF-*` vs trace `AC-KAF-*` 34/34 斷；receipt bytes 79,251 vs 現 80,064。
- **5 Whys**：手寫數字/引用 → 無 single numeric/snapshot ledger → 無 line-range check → 無 schema digest binding → verifier 只看 receipt 欄位不重算。
- **根因**：可變觀測值被當靜態正文；沒有 recomputation/freshness gate。
- **修補**：numeric ledger；source reverse audit；tree variant/observation time；v2/v4 receipt 由 verifier 重算；舊錯不沿用、以 AC-GAUD register 建立新鏈；`global_audit_verify.py` fail-closed。

## RCA-7｜Release/LKG/Registry/Effect 缺 stateful 與 trust boundary 強制

- **症狀**：KAF collision/stale 無 registry ledger；UNKNOWN/idempotency conflict 只看 caller prior；gate issuer_authority 可 legacy；Release 未檢查 NoBlockingCR/NoStale/RegressionPassed/ContractConformant；LKG digest mismatch 可過；AAT 只 token scan。
- **5 Whys**：form-only validators → no cross-record ledger → no issuer allowlist/receipt resolution → no conjunct external inputs → no behavioral AAT → no negative destructive suite 全面化。
- **根因**：安全不變量留在 prose，未分解為 stateful gate。
- **修補**：EffectLedger/RegistryLedger、issuer allowlist、receipt registry、conjunct/no_cr/no_stale、LKG digest/revoke、profile status register、AAT scope（AAT-07/08 NOT_RUN）；tests + verifier。

## RCA-8｜從「完整功能原意」到「已落地」的成熟度滑移

- **症狀**：AES 承接舊 ECP/TQAEP 被描述為「完整功能原意」，但同文 CR-BP-03b/11/13 明列 RUNTIME_EFFECT adapter/readback/簽章未完成；AAT 定義存在被誤讀為行為已通過。
- **5 Whys**：能力陳述未分 scope_class/implementation state/receipt → 無 claim-ceiling gate → 無 override 狀態 → 無 reviewer 必須列 residual hold → 無 destructive overclaim tests。
- **根因**：把 local partial capability 當 formal authority/qualification。
- **修補**：將字樣降 `LOCAL_PARTIAL`；AES-EAG/IAG 只 CANDIDATE_OWNER_HOLD；OPEN_HOLD_REGISTER 12 類；evaluation arms 10 全 NOT_RUN；no-overclaim scan + fresh review。

## 總結

所有可由本次授權完成的文件、契約、schema、local harness、證據與回歸已修補；根因均收斂至可重算 gate 或明列 OPEN_HOLD。任何 runtime/Owner/rights/名冊/tool TRC/簽章/成效實測缺口，未經新 Scope、Owner 核准與獨立審查不得升格。
