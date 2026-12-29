# E12-SUNF-VNMCE — Track2 Execution Evidence and Closure Delivery

**Canonical repository**：<https://github.com/shw097-team/E12-SUNF-VNMCE>（branch `main`，public）

> **STATUS / 狀態**：`TRACK2_CLOSURE_OWNER_ACCEPTED_2026-12-29`（Owner 已接受，2026-12-29，Asia/Taipei）
> **CLAIM CEILING / 宣稱上限**：`TEST_ENV_ONLY`
> **DECLARED CLAIM CEILING / 供件與 S3 宣稱上限**：`DESIGN_ONLY`
> **OWNER ACCEPTANCE**：`ACCEPTED_2026-12-29`（由 `PENDING_OWNER` 入帳）
> **DUAL PROMOTION ALLOWED**：`false`
> **FORMAL QUALIFICATION / PRODUCTION RELEASE**：`false`

本 repo 是 E12 軌二（Track2）2026-12-28 全量第一程與 2026-12-29 closure、以及 Owner 接受結案增補的公開證據與交付封存，供外部 AI 與工程團隊參照後續開發。

**Owner 已接受 closure 結案，但不代表任何未列明的授權**：不授權組裝完整 AMBP、不做 SUNF 初步實作、不開 ACC-2/Gen2、不雙升格、不正式 qualification/release。所有結果維持 `TEST_ENV_ONLY` / `DESIGN_ONLY`。

## Repository Layout

| 路徑 | 內容 | 狀態 |
|---|---|---|
| `track2-full-2026-12-28/` | 第一程 v2 全量執行證據與封存（1036 檔，含 `seal/` 4 檔；archive manifest 1032 檔 / 21,427,550 bytes / tree `5fa4a94db2effcc811ea278d12e868c1adecd77744a03e19425f69dbc813db02`） | 原始封存唯讀；`effective_n=42 < 74` 之歷史第一程，不是現行收件供件 |
| `track2-closure-2026-12-29/` | 現行 closure 全量執行、供件 v3、GATE 3.1、第二席盲抽、hidden set、G4、E1、字典/覆蓋、shadow、S3 準備包、外部審查、封存與還原證據（698 檔 / 15,538,529 bytes；manifest sha256 `21ac208f42bc31920ca6462bbee90343948c816b7c509038b15e5fe3a3277141`；tree sha256 `4a8b0757bad4c73a4032d0157aa3f885844ebf11e00721a791d472fed0d56b82`） | 封存本體唯讀、未修改；內含文件為封存當時狀態（見下） |
| `track2-acceptance-2026-12-29/` | Owner 2026-12-29 接受入帳收據、接受增補、狀態同步副本、上推前 secret scan、獨立稽核、接受封存增補 | 接受層（additive seal） |
| `PUSH-MANIFEST.json` | 本次上推 payload 的逐檔 bytes/sha256 與 tree digest | 遠端讀回比對基準 |

### 重要：封存原文與接受狀態的關係

- `track2-closure-2026-12-29/` 的所有檔案（包含 `HANDOFF-S2-S3.md`、`CLOSEOUT.md`、`EXIT-GATE.json/.md`、`README.md`）保持 **封存當時 byte-for-byte 原樣**，因此原文內仍可見封存時的 `PENDING_OWNER` / `OWNER_REVIEW_PENDING` 狀態行；這是封存證據本體，不得回寫。
- Owner 2026-12-29 的接受入帳見 `track2-acceptance-2026-12-29/OWNER-ACCEPTANCE-RECEIPT.json`；狀態已同步的副本見 `track2-acceptance-2026-12-29/status-sync/`（HANDOFF、CLOSEOUT、EXIT-GATE、README）；前後替換與 sha256 見 `track2-acceptance-2026-12-29/STATUS-SYNC.json`。
- `track2-full-2026-12-28/` 亦為第一程封存原文，其中 `PENDING_OWNER` 為當時狀態，不代表現行 closure 狀態。

## Current Closure Headline

- **供件 v3**：raw `115`、**`effective_n=83` ≥ 74**；unique quotes `115`、unique mechanisms `23`、最大簇占比 `0.2696`；三軸 `115/115 PASS`；`+1` 接受器為 `LOCAL_DETERMINISTIC_RULE_ACCEPTOR`（非外部獨立、非 Owner）；突變 `2760/2760 killed`（24 類）；洗牌 4 種全拒；`template_shell_residual_count=0`；Value-field 實件 `4`。
- **第二席盲抽**：真件 `20/20 PASS`、known-bad `12/12 REJECT`、模型硬門 `deepseek-v4.1-flash`、`clean_pass=true`；首次連線失敗保留，未換件重抽。
- **Hidden set**：對齊 GATE 3.1 schema 後先封存再直跑，`30/30` 正確（6 positive + 24 known-bad）。
- **外部審查**：異 session 第二席 direct CLI，最終 `ACCEPT`、`blocking_finding_count=0`；`same_model_bounded=true`、`cross_family_independent=false`。先前 2 次 REJECT 與修補歷史保留於 `track2-closure-2026-12-29/review/attempts/`。
- **Must-pass**：`33/33 PASS`；Track2-scoped 局部驗收 `35/35 PASS`（正式 166 AMBP AC 仍保留 NOT_RUN）。
- **封存**：`track2-closure-2026-12-29` 698 檔、manifest sha256 `21ac208f42bc31920ca6462bbee90343948c816b7c509038b15e5fe3a3277141`、tree `4a8b0757bad4c73a4032d0157aa3f885844ebf11e00721a791d472fed0d56b82`；還原副本 5 個指令全部 exit 0。
- **供件入口**：`track2-closure-2026-12-29/supply-v3/SUPPLY-MANIFEST.json`（sha256 `92db40b087a211d2bd62c2fd205212c8785fd89461c58aa0290e7f739d81ed53`）。

## Typed Limits（Owner 接受後全部不變）

Owner 接受 closure 結案，**不改變**以下 typed 限制，也不把它們轉成正式資格或升格：

1. **G4 無強錨點**：4 機制第二席核定為 3 個 `NO_STRONG_ANCHOR_DESIGN_ONLY` + 1 個 `STRONG_ANCHOR_REFERENCE_ONLY`；全部 `DESIGN_ONLY`、`dual_promotion_allowed=false`；G4 Owner countersign 仍 `PENDING_OWNER`。
2. **正式 166 AMBP AC `NOT_RUN`**：原始 166 AC 基線保留 `NOT_RUN`；`35/35 PASS` 僅是 Track2-scoped 局部檢查，**不是**正式產品驗收或 qualification。
3. **Track1 shadow 回流 0**：`track1_reports_received=0`、`NO_TRACK2_TARGET_BACKFLOW_OBSERVED`；軌二不跑 shadow 量測、不自判誤擋；修補翻譯 SOP 上限 3 輪、誤擋判定歸 Track1／獨立審查。
4. **4 個 typed deferral**：P-B07 / P-D09 / P-D10 / P-D11 維持 typed，`bound_to_verified=0`，D2 `NO_MAPPING=4/12`；不生成 verified 件、不硬湊。
5. **V5.5 356/360**：declared 360、actual 356、delta 4，不捏造缺列。
6. **12 OPEN_HOLD 全開**；0 closed。
7. **E1**：真跑 12 組＋4 演練（非模擬），但 `E1_PROMOTION_ELIGIBLE=false`（無 calibrated cross-family checker、native token cost UNKNOWN、shared Go 0）。
8. **Same-model bounded**：第二席／外部審查為 pinned `deepseek-v4.1-flash` 的異 session direct CLI，非跨家族獨立認證，也非 Owner 簽署本身之外的額外資格。
9. **殘餘帳**：`track2-closure-2026-12-29/ledger/RESIDUAL-LEDGER.json` 列 8 筆 declared typed/env/upstream limits、`blocking_for_closure_exit_count=0`；包含 v3 連接語殘餘 `R-T2V3-08` 之如實揭露。

## Track3 baseline-v1.1（外部參照，只引用不混編）

- 登記為 E12-KAF 外部參照層：`baseline-v1.1`、306 收養、21/21 衝突 resolved、pack digest `sha256:80472a081d961ea1f811ca2cc6c3e2aa1e59f8737e355a82b20b812dbc343a89`；`reference_only=true`、`mixed_into_kaf_body_terms=false`；不改軌三基線。
- 172,411 條 `PROVENANCE_ONLY` 明文禁用為規格。
- 敗者詞負測：36/36 被 `KAF_LOSER_TERM_REJECT` 攔下；21/21 勝者對照通過。
- 供件對位：29 MATCHED / 86 `NO_CONCEPT_MATCH`（115 件，25.22%），`subject_digest` 全部可重算。
- 基線改版 delta 重驗觸發：`track2-closure-2026-12-29/fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json`（亦入 `HANDOFF-S2-S3.md §10.5`）；後續 digest 變動→受影響供件/GATE/接口標 `STALE_REVALIDATION_REQUIRED` 並依流程重驗。

## Boundaries for External Readers

- 這是 `TEST_ENV_ONLY`／`DESIGN_ONLY` 研究與測試證據，不是產品、不是 runtime、不是正式 qualification，也不是可執行組裝包。
- 不得把本 repo 的任何 PASS、Owner acceptance 或封存解讀為：授權組裝完整 AMBP、授權 SUNF 初步實作、開 ACC-2/Gen2、雙升格、對外產品發布或正式認證。
- 商業課程原文（`source/` 正本）**不在本 repo**；repo 內僅含軌二證據所需的逐字引文片段與定位。憑證、token、key、私鑰不在本 repo。上推前已對來源樹與最終 staging payload（含 root README 與 `PUSH-MANIFEST.json`）完成全量 secret scan：真 secret 0、憑證/token/key 0、`source/` 原文 0；掃描與遠端讀回收據保存在本地接受封存層，不隨 repo 發布原始掃描細節。
- 後續開發若需採用本 repo 的證據，必須保留原封存 manifest／digest 並自行比對；不可修改封存本體或回寫歷程。Owner 未授權任何新施工、升格或組裝。
- 本 repo 為既有 E12-SUNF-VNMCE 公開 repo 的 **additive Track2 交付**：先前 repo 內容與歷史保留（舊 README 原文接在本檔下方），本次只新增 `track2-full-2026-12-28/`、`track2-closure-2026-12-29/`、`track2-acceptance-2026-12-29/` 與 `PUSH-MANIFEST.json`，並在 root README 前置本 Track2 狀態區。

## Quick Navigation

- 接受入帳：`track2-acceptance-2026-12-29/OWNER-ACCEPTANCE-RECEIPT.json`
- 接受增補：`track2-acceptance-2026-12-29/ACCEPTANCE-ADDENDUM.md`
- 狀態同步副本：`track2-acceptance-2026-12-29/status-sync/` 與 `STATUS-SYNC.json`
- Closure 主入口（封存原文）：`track2-closure-2026-12-29/HANDOFF-S2-S3.md`、`EXIT-GATE.md`、`CLOSEOUT.md`
- Closure 供件：`track2-closure-2026-12-29/supply-v3/SUPPLY-MANIFEST.json`
- S3 準備包（DESIGN_ONLY，未組裝）：`track2-closure-2026-12-29/s3-prep/`
- 封存 manifest：`track2-closure-2026-12-29/seal/SEAL-MANIFEST.json`
- 第一程封存：`track2-full-2026-12-28/`（歷史 v2，非現行收件供件）


---

<!-- BEGIN PRESERVED PRIOR REPOSITORY README (byte-preserved below; historical context) -->

以下保留既有 repo README 原文（byte-for-byte；先前狀態屬歷史）；最新軌二 closure／Owner 接受狀態以本檔上方 Track2 區塊與 `track2-acceptance-2026-12-29/` 為準。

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
