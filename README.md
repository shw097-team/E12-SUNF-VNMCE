# E12 × SUNF-VNMCE｜全域工程整合升級與 AMBP 編製授權准入

**目前狀態**：`OWNER_AUTHORIZED_ADMISSION_FOR_AMBP_COMPILATION`（中文：**授權准入 AMBP 編製**）  
**Owner 授權日**：2026-12-25  
**Canonical repo**：`https://github.com/shw097-team/E12-SUNF-VNMCE` @ `main`（public）  
**最新 session**：[`ambp-compilation-admission-2026-12-25/`](ambp-compilation-admission-2026-12-25/README.md)  
**最新結案／交接**：[`CLOSEOUT.md`](ambp-compilation-admission-2026-12-25/CLOSEOUT.md)｜[`HANDOFF.md`](ambp-compilation-admission-2026-12-25/HANDOFF.md)  
**Agent 規則**：[`AGENTS.md`](AGENTS.md)（任何 AI／工程接手者先讀）

> 本狀態只表示兩份已受審藍圖與其測試證據已獲 Owner 明確授權，可作為**下一版 AMBP 編製**的 primary inputs。它不授予正式產品 qualification、Owner ACK for product release、J5、host attestation、SUNF product Runtime、actual provider effect/readback 或 production release；所有本地收據維持 `TEST_ENV_ONLY`。

---

## 1. 現行 canonical 藍圖（已准入）

| 文件 | 版本 | Bytes | SHA-256 | Manifest lifecycle |
|---|---|---:|---|---|
| [`SUNF-VNMCE V2.0-HMGF_工程整合藍圖 v4`](global-integration-audit-2026-12-25/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md) | `v4.0-global-audit-remediated` | 175,833 | `34cfc046ba6e929f91c2e5633efbfbaac78c94114573c3b9f87a2a6350e8bffb` | `ADMITTED_FOR_AMBP_COMPILATION_PRIMARY` |
| [`E12-CRE × E12-KAF_工程整合藍圖 v2`](<global-integration-audit-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md>) | `v2.0-global-audit-remediated` | 133,899 | `2041061eaaa14c9e2591cee386943d68191d8a80fbb475f9e6d9a79f8cf14f7e` | `ADMITTED_FOR_AMBP_COMPILATION_PRIMARY` |

### 配套規範與契約

- 補丁附錄：[`SUNF_v4_REMEDIATION_ANNEX.md`](global-integration-audit-2026-12-25/deliverables/remediation/SUNF_v4_REMEDIATION_ANNEX.md)、[`E12_v2_REMEDIATION_ANNEX.md`](global-integration-audit-2026-12-25/deliverables/remediation/E12_v2_REMEDIATION_ANNEX.md)
- Strict contract：[`e12-cre-kaf-integration-contract-v2.schema.json`](global-integration-audit-2026-12-25/deliverables/contracts/e12-cre-kaf-integration-contract-v2.schema.json)（18 definitions／18 examples）
- Fresh review：[`FRESH_REVIEW_v3.md`](global-integration-audit-2026-12-25/research/lanes/fresh_review/FRESH_REVIEW_v3.md)｜[`fresh_review_v3.json`](global-integration-audit-2026-12-25/research/lanes/fresh_review/fresh_review_v3.json) = `ACCEPT`、0 blocking
- 審查／RCA：[`GLOBAL_INTEGRATION_AUDIT_REPORT.md`](global-integration-audit-2026-12-25/deliverables/GLOBAL_INTEGRATION_AUDIT_REPORT.md)、[`RCA.md`](global-integration-audit-2026-12-25/deliverables/RCA.md)、[`GAP_REMEDIATION_LEDGER.json`](global-integration-audit-2026-12-25/deliverables/GAP_REMEDIATION_LEDGER.json)（98 raw gaps）
- 開放 HOLD：[`OPEN_HOLD_REGISTER.json`](global-integration-audit-2026-12-25/deliverables/remediation/OPEN_HOLD_REGISTER.json)（12 類）
- 工具矩陣：[`tool-technology-coverage-matrix.json`](global-integration-audit-2026-12-25/deliverables/remediation/tool-technology-coverage-matrix.json)（167 rows）
- Traceability：[`sunf-16-contract-traceability.json`](global-integration-audit-2026-12-25/deliverables/remediation/sunf-16-contract-traceability.json)、[`sunf-24-invariant-traceability.json`](global-integration-audit-2026-12-25/deliverables/remediation/sunf-24-invariant-traceability.json)、[`SUNF-12-EVENT-TRACEABILITY.json`](global-integration-audit-2026-12-25/deliverables/remediation/SUNF-12-EVENT-TRACEABILITY.json)

> 藍圖內文中的 `CANDIDATE／HOLD／FAIL-CLOSED` 是**正式產品 qualification 與 production release 的 claim ceiling**，不是本次 AMBP 編製准入未完成，也不是這些檔案被放在候選／可棄層。本次准入不改寫受審 bytes。

---

## 2. 最新准入與結案入口

1. **Owner 授權**：[`OWNER_AUTHORIZATION.json`](ambp-compilation-admission-2026-12-25/control/OWNER_AUTHORIZATION.json)｜[`OWNER_AUTHORIZATION.md`](ambp-compilation-admission-2026-12-25/control/OWNER_AUTHORIZATION.md)
2. **升格及位置稽核**：[`PROMOTION_AUDIT.json`](ambp-compilation-admission-2026-12-25/control/PROMOTION_AUDIT.json)
3. **准入驗證收據**：[`admission-verify.json`](ambp-compilation-admission-2026-12-25/assurance/admission-verify.json)
4. **測試證據索引**：[`TEST_EVIDENCE.md`](ambp-compilation-admission-2026-12-25/evidence/TEST_EVIDENCE.md)
5. **工程衛生紀錄**：[`HYGIENE_LEDGER.json`](ambp-compilation-admission-2026-12-25/control/HYGIENE_LEDGER.json)
6. **完整結案**：[`CLOSEOUT.md`](ambp-compilation-admission-2026-12-25/CLOSEOUT.md)
7. **新 SESSION 交接**：[`HANDOFF.md`](ambp-compilation-admission-2026-12-25/HANDOFF.md)
8. **Readback 收據**：`ambp-compilation-admission-2026-12-25/assurance/github/remote-readback.json`、`final-readback.json`

### 准入後的判定

| 問題 | 判定 |
|---|---|
| 已過審項目是否已在 canonical main？ | 是；v4/v2 與相關證據已在 main、本 session folder、root MANIFEST。 |
| 是否曾被錯放 `tmp/`／discard／candidate layer？ | 否；名稱含 `candidate` 的檔案是 domain schema fixture `AfcCandidate`。 |
| 是否已從泛化 `AUDITED_SESSION_ARTIFACT` 升格？ | 是；root manifest 已標 `ADMITTED_FOR_AMBP_COMPILATION_PRIMARY` 及對應 evidence lifecycle。 |
| 是否因此成為正式產品／release？ | 否；`formal_qualification=false`、`production_release=false`，12 類 OPEN_HOLD 維持。 |

---

## 3. 版本與 session 索引（歷史保留）

| Session／baseline | 角色 | 入口 |
|---|---|---|
| `ambp-compilation-admission-2026-12-25/` | **最新**：Owner 授權准入 AMBP 編製、首頁／AGENTS 升級、衛生與結案移交 | [`README.md`](ambp-compilation-admission-2026-12-25/README.md)｜[`CLOSEOUT.md`](ambp-compilation-admission-2026-12-25/CLOSEOUT.md)｜[`HANDOFF.md`](ambp-compilation-admission-2026-12-25/HANDOFF.md) |
| `global-integration-audit-2026-12-25/` | 全域審查、98 gap ledger、RCA、v4／v2 修補藍圖、contract v2、fresh review v3 | [`README.md`](global-integration-audit-2026-12-25/README.md)｜[`CLOSEOUT.md`](global-integration-audit-2026-12-25/CLOSEOUT.md)｜[`HANDOFF.md`](global-integration-audit-2026-12-25/HANDOFF.md) |
| `e12-cre-kaf-blueprint-2026-12-25/` | E12-CRE × E12-KAF v1 藍圖、HY-LTK 吸收規劃、86 tests | [`README.md`](e12-cre-kaf-blueprint-2026-12-25/README.md) |
| `master-research-2026-12-24/` | AES × AES-CKRS 跨來源研究交付 | [`README.md`](master-research-2026-12-24/README.md) |
| Repo root v3 baseline（root `CLOSEOUT.md`／`HANDOFF.md`／`PLAN.md` 等） | v3 基線與歷史 evidence；仍保留原 bytes | 由 root manifest 與 git history 追溯 |

---

## 4. 主要驗證（本輪重跑）

- Unit tests：**23 tests OK**（`harness/test_global_audit_gate.py`）
- Redteam mutations：**47/47 caught**
- Global audit verifier：**19/19 PASS**
- Secret scan：**0 findings**（pattern scan only）
- CKRS delivery manifest verify：**ok=true**
- Strict contract：**18 definitions／18 examples**
- Gap ledger：**98 raw gaps**；**68** document/schema/local-harness closed；**30** partial with residual hold
- OPEN_HOLD：**12 類**
- Tool matrix：**167 rows**
- Traceability：**16** contracts／**24** invariants／**12** events

完整輸出與 hash 見 [`evidence/TEST_EVIDENCE.md`](ambp-compilation-admission-2026-12-25/evidence/TEST_EVIDENCE.md) 與 [`assurance/admission-verify.json`](ambp-compilation-admission-2026-12-25/assurance/admission-verify.json)。

### 快速重跑

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'
Set-Location global-integration-audit-2026-12-25
python -B -m unittest discover -s harness -p 'test_global_audit_gate.py' -q
python -B harness/redteam_negative_runner.py
python -B harness/global_audit_verify.py
python -B harness/secret_scan.py

Set-Location ..\ambp-compilation-admission-2026-12-25
python -B harness/secret_scan.py
python -B harness/admission_verify.py --check-only
```

> 若重跑 verifier 或修改任何受 manifest 約束的檔案，必須重建 session manifest 與 root `MANIFEST.json`，再跑 admission verification；不得沿用過期收據。

---

## 5. 邊界紅線

1. **Owner 是最終升格／release 權威**：local PASS、fresh review ACCEPT、Git readback 都不等於 Owner ACK、J5、host attestation 或 production release。
2. **一個可執行控制與保證核心**：AES 1.0.0／AMBP r14；`ASC-SUNF-E12-001` 仍 `CANDIDATE_OWNER_HOLD`，未經 Owner ADR 前 `RUNTIME_EFFECT` 全 HOLD；禁止第二 grant／lease／ledger／terminal／issuer。
3. **產品 Runtime／Registry 尚未成立**：SUNF product Runtime、actual provider readback、RuntimeLKG、E12-KAF product Registry/store、HY/HQMCF qualification 全 `HOLD／NOT_RUN`。
4. **來源與秘密安全**：不執行 `source/`、`資料庫/`、`E12-CRE_Workspace/HY-LTK_Workspace/` 程式；不讀 `.pem`／憑證入 repo、log 或 prompt；憑證只可在暫存記憶體 askpass 使用。
5. **不改寫已受審 bytes**：v4／v2 與 fresh review v3 綁定 hash；修改藍圖／schema／harness 後必須新版本＋fresh-context review，不得借用舊 `ACCEPT`。
6. **不改寫歷史**：v3、E12 v1、master research、fresh review v1/v2 `REJECT`、歷史 tags/ZIP 與前 RUN 檔案保留唯讀。

更完整操作規則請讀 [`AGENTS.md`](AGENTS.md)；接續工作請從 [`ambp-compilation-admission-2026-12-25/HANDOFF.md`](ambp-compilation-admission-2026-12-25/HANDOFF.md) 開始。
