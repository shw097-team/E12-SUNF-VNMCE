# E12 × SUNF-VNMCE｜全量 AMBP 施工基線與工程治理入口

**目前狀態**：`MAIN_EXECUTABLE_CONSTRUCTION_BASELINE`（中文：**新版 AMBP 主用 + 可執行施工**）  
**Owner 直接指示日**：2026-12-26（本次 AMBP 編譯／檢測／修補／獨立審查授權）  
**Canonical repo**：`https://github.com/shw097-team/E12-SUNF-VNMCE` @ `main`（public）  
**最新 session**：[`ambp-compilation-full-2026-12-26/`](ambp-compilation-full-2026-12-26/README.md)  
**最新結案／交接**：[`CLOSEOUT.md`](ambp-compilation-full-2026-12-26/CLOSEOUT.md)｜[`HANDOFF.md`](ambp-compilation-full-2026-12-26/HANDOFF.md)  
**Agent 規則**：[`AGENTS.md`](AGENTS.md)（任何 AI／工程接手者先讀）
**升格／位置／衛生稽核**：已核對兩份新版 AMBP 為 `PRIMARY_EXECUTABLE_CONSTRUCTION_AMBP`、已在 root/session MANIFEST 與 GitHub `main`、未落入 `tmp`／`candidate`／`discard`／`archive`；repo/session 無快取或暫存殘留。詳見 [`CLOSEOUT.md`](ambp-compilation-full-2026-12-26/CLOSEOUT.md) §6–§8。  

> 新版 AMBP 已經 fresh-context independent review v2 `ACCEPT`（0 blocking），作為主用＋可執行施工基線。這**不授予**正式產品 qualification、Owner ACK for product release、J5、host attestation、production release、`RUNTIME_EFFECT` scope、第二 Runtime／Registry／authority 或關閉 12 類 `OPEN_HOLD`。所有本地收據為 `TEST_ENV_ONLY`；正式 release 維持 `HOLD／FAIL-CLOSED`。

---

## 1. 現行可施工 AMBP（主用 + 可執行施工）

| 文件 | 版本 | Bytes | SHA-256 | 摘要 |
|---|---|---:|---|---|
| [`SUNF-VNMCE V2.0-HMGF_AMBP_v1.0.md`](ambp-compilation-full-2026-12-26/deliverables/SUNF-VNMCE%20V2.0-HMGF_AMBP_v1.0.md) | `2026.12.26-ambp-v1.0-full-scope` | 98,977 | `5005c683216dc627e9e69ac2399995448ff1624c0571032bb7a41127bbd77452` | 62 reqs／62 NOT_RUN acceptance／24 WPs／P0–P7／16 contracts／24 invariants／12 events／20 ADR／167 tools／12 holds |
| [`E12-CRE × E12-KAF_AMBP_v1.0.md`](ambp-compilation-full-2026-12-26/deliverables/E12-CRE%20%C3%97%20E12-KAF_AMBP_v1.0.md) | `2026.12.26-ambp-v1.0-full-scope` | 75,555 | `25e25f05141a94b3cf618717f42245df7cfb6b5f06228340242822fc5528288e` | 50 reqs／50 NOT_RUN acceptance／20 WPs／P0–P7／34 KAF + 16 overlay／12 CRs／167 tools／12 holds |

- **Strict bundles**：`ambp-compilation-full-2026-12-26/bundle/sunf-ambp/`（digest `38d3dc15…f4ea72`）、`bundle/e12-kaf-ambp/`（digest `323ec3e1…01c35`），由 Blueprint Compiler 0.6.0 編譯並通過 official `validate_bundle_v1(require_exact_six=True, require_open=True)`。
- **獨立審查**：v1 `REJECT`（3 blocking，歷史保留）→ 修補 → v2 fresh-context reviewer `ACCEPT`、0 blocking，subject digest `96ee918b…09b1a4`（93 核心檔）。見 [`deliverables/AMBP_INDEPENDENT_REVIEW.md`](ambp-compilation-full-2026-12-26/deliverables/AMBP_INDEPENDENT_REVIEW.md) 與 [`assurance/independent-review-receipt.json`](ambp-compilation-full-2026-12-26/assurance/independent-review-receipt.json)。
- **Final verification**：`assurance/ambp-verify.json` ok=true（11/11）；`ambp_gate.validate_all` 16/16；90 tests OK；86/86 destructive negative mutations caught；secret scan 0（pattern scan only）；CKRS JIT `COMPLETE` triggered=true；strict report-audit ok；delivery manifest 7 files verified。
- **工具鏈**：AES `1.1.0`／AMBP r18 · AES-CKRS `0.8.0` · PA-ASES Blueprint Compiler `0.6.0` · PA-ASES FDE Stack `0.5.0`。
- **來源與治理**：`sources/ambp_source_manifest.json` 30 entries（14 authority + 10 derived + 6 transitive read-only）；`AMBP_OPEN_HOLD_REGISTER.json` 12 holds；`AMBP_GAP_REMEDIATION_LEDGER.json` 98 gaps（68 doc/schema/harness scope、30 partial residual）；`AMBP_TOOL_COVERAGE.json` 167/167 具名防降級；`AMBP_ADR_RECONCILIATION.json` 20 ADR（AD15/19/20 OWNER_HOLD_AUTHORITY）。

### 配套上位藍圖（已准入、位元組未改寫）

| 文件 | 版本 | Bytes | SHA-256 | Lifecycle |
|---|---|---:|---|---|
| [`SUNF-VNMCE V2.0-HMGF_工程整合藍圖 v4`](global-integration-audit-2026-12-25/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md) | `v4.0-global-audit-remediated` | 175,833 | `34cfc046ba6e929f91c2e5633efbfbaac78c94114573c3b9f87a2a6350e8bffb` | `ADMITTED_FOR_AMBP_COMPILATION_PRIMARY` |
| [`E12-CRE × E12-KAF_工程整合藍圖 v2`](<global-integration-audit-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md>) | `v2.0-global-audit-remediated` | 133,899 | `2041061eaaa14c9e2591cee386943d68191d8a80fbb475f9e6d9a79f8cf14f7e` | `ADMITTED_FOR_AMBP_COMPILATION_PRIMARY` |

- 補丁附錄：`global-integration-audit-2026-12-25/deliverables/remediation/SUNF_v4_REMEDIATION_ANNEX.md`、`E12_v2_REMEDIATION_ANNEX.md`
- Strict contract：`global-integration-audit-2026-12-25/deliverables/contracts/e12-cre-kaf-integration-contract-v2.schema.json`（18 definitions／18 examples）
- 12 OPEN_HOLD：`global-integration-audit-2026-12-25/deliverables/remediation/OPEN_HOLD_REGISTER.json`
- 167 tools：`global-integration-audit-2026-12-25/deliverables/remediation/tool-technology-coverage-matrix.json`
- 16/24/12 traceability：`sunf-16-contract-traceability.json`、`sunf-24-invariant-traceability.json`、`SUNF-12-EVENT-TRACEABILITY.json`

---

## 2. 最新 session 入口

1. [`README.md`](ambp-compilation-full-2026-12-26/README.md)
2. [`CLOSEOUT.md`](ambp-compilation-full-2026-12-26/CLOSEOUT.md)｜[`HANDOFF.md`](ambp-compilation-full-2026-12-26/HANDOFF.md)
3. [`GOAL.md`](ambp-compilation-full-2026-12-26/GOAL.md)｜[`PLAN.md`](ambp-compilation-full-2026-12-26/PLAN.md)｜[`TASKS.md`](ambp-compilation-full-2026-12-26/TASKS.md)
4. [`deliverables/AMBP_SELF_AUDIT.md`](ambp-compilation-full-2026-12-26/deliverables/AMBP_SELF_AUDIT.md)
5. [`assurance/ambp-verify.json`](ambp-compilation-full-2026-12-26/assurance/ambp-verify.json)｜[`assurance/independent-review-receipt.json`](ambp-compilation-full-2026-12-26/assurance/independent-review-receipt.json)
6. [`research/jit-state.json`](ambp-compilation-full-2026-12-26/research/jit-state.json)｜[`research/report-audit.json`](ambp-compilation-full-2026-12-26/research/report-audit.json)
7. GitHub readback（dynamic receipts）：`ambp-compilation-full-2026-12-26/assurance/github/remote-readback.json`、`final-readback.json`
8. Root manifest：`MANIFEST.json`

---

## 3. Session 索引（歷史保留）

| Session | 角色 | 入口 |
|---|---|---|
| `ambp-compilation-full-2026-12-26/` | **最新**：全量 SUNF/E12 AMBP 編譯、v1 REJECT 修補、v2 ACCEPT、完整工具鏈與出版 | [`README.md`](ambp-compilation-full-2026-12-26/README.md) |
| `ambp-compilation-admission-2026-12-25/` | Owner 授權准入 AMBP 編製、v4/v2 升格、repo 入口升級 | [`README.md`](ambp-compilation-admission-2026-12-25/README.md) |
| `global-integration-audit-2026-12-25/` | 98 gap ledger、RCA、v4/v2 修補藍圖、contract v2、fresh review v3 | [`README.md`](global-integration-audit-2026-12-25/README.md) |
| `e12-cre-kaf-blueprint-2026-12-25/` | E12-CRE × E12-KAF v1 藍圖、HY-LTK 規劃、86 tests | [`README.md`](e12-cre-kaf-blueprint-2026-12-25/README.md) |
| `master-research-2026-12-24/` | AES × AES-CKRS 跨來源研究交付 | [`README.md`](master-research-2026-12-24/README.md) |
| Repo root v3 baseline | 歷史 v3 基線與 evidence，唯讀保留 | git history／root `MANIFEST.json` |

---

## 4. 驗證與重跑（最新 session）

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'
Set-Location ambp-compilation-full-2026-12-26
python -B -m unittest discover -s harness -p "test_ambp_gate.py" -v
python -B harness/redteam_negative_runner.py
python -B harness/collect_toolchain.py
python -B harness/ambp_verify.py --stage final
python -B harness/secret_scan.py
```

> 注意到 `redteam_negative_runner.py`、`collect_toolchain.py`、`ambp_verify.py`、`secret_scan.py` 會重寫 **dynamic/exclusion receipts**；不得任意重寫 reviewed subject。若改動任何 review subject 內檔案，需重建 `control/REVIEW_SUBJECT_MANIFEST.json` 並取得新的 fresh-context review。

歷史基線（選用）：

```powershell
Set-Location ambp-compilation-admission-2026-12-25
python -B harness/admission_verify.py --check-only
Set-Location ..\global-integration-audit-2026-12-25
python -B -m unittest discover -s harness -p "test_global_audit_gate.py" -q
python -B harness/global_audit_verify.py
```

---

## 5. 邊界紅線

1. **主用 + 可執行施工 ≠ 正式產品 release**：`formal_qualification=false`、`production_release=false`、`host_authenticity_verified=false`、`owner_ack_for_product_release=MISSING`。
2. **唯一權威**：Owner 最終升格/scope/K0/Oracle/rights/release；AES 1.1.0 唯一工程控制/保證核心；AES-CKRS 0.8.0 唯一研究證據；E12-KAF 單一 Registry；SUNF 單一產品 Runtime；Main 唯一 canonical writer。禁止第二 grant／lease／ledger／terminal writer／issuer／排程器。
3. **12 OPEN_HOLD 不關閉**；`ASC-SUNF-E12-001`、actual `RUNTIME_EFFECT`、SUNF product Runtime、E12-KAF product Registry/store/migration、production RuntimeLKG、HY/HQMCF qualification、AAT/評測、TRC、密碼學簽章與 production release 仍需新 Owner scope/ADR。
4. **不改寫歷史**：v4/v2、舊 sessions、v1 REJECT、歷史 tags/證據保留；已受審 AMBP 修訂需新 revision＋新 fresh review。
5. **來源安全**：不執行/import `source/`、`資料庫/`、`HY-LTK_Workspace` 程式；不讀 `.pem`/憑證；公開 repo 不放秘密或私有語料；secret scan 0 僅 pattern-based。
6. **不縮小 scope**：P0–P7 全量施工階段與 24/20 WPs 保留；M3 只作早期驗證里程碑；任何 hold 只阻斷其 gate，不刪除後續 scope。
