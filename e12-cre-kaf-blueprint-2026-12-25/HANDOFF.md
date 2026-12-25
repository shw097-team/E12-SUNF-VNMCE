# HANDOFF｜接續 E12-CRE × E12-KAF 工程整合藍圖的新 SESSION

## 1. 目前可依賴的狀態

- 本地 root：`C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25\e12-cre-kaf-blueprint-2026-12-25`
- 公開 repo 子目錄：<https://github.com/shw097-team/E12-SUNF-VNMCE> → `main` → `e12-cre-kaf-blueprint-2026-12-25/`
- Content commit：`7dc3f1466acc402ddf3d7e674d6a06c68bffc8a7`（135 files；已 fast-forward push 並遠端讀回）
- 研究狀態：`COMPLETE_FOR_SCOPE`；架構 `CANDIDATE_RECOMMENDED`；正式產品／Owner／release `HOLD／FAIL-CLOSED`
- Claim ceiling：`TEST_ENV_ONLY`；`host_authenticity_verified=false`
- 核心交付：`deliverables/E12-CRE × E12-KAF_工程整合藍圖.md`、`research/research-report.md`、13 strict definitions／examples、86 tests、15/15 verifier checks、六成員 bundle
- HY-LTK_Workspace：v1.1.2-r3 / v114，唯讀候選參考 Profile；5,796 檔／770,325,182 bytes；92-artifact main manifest；public `91a1148…` 僅 `PUBLIC_CANDIDATE_SYNCED (not L5)`

## 2. 不要重做或升格

1. 不要重寫已封存的 v3 藍圖、歷史 tags/ZIP、前 RUN 或 `master-research-2026-12-24/`。
2. 不要把 `LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED`、`PUBLIC_CANDIDATE_SYNCED`、`CANDIDATE`、`TEST_ENV_ONLY` 或 86 tests PASS 升格為 formal qualification、production Runtime、L5、Owner ACK、J5 或 host attestation。
3. 不要執行／import `HY-LTK_Workspace` 的 `.py/.exe/.dll/.pyc/.ps1/.zip`、不要讀 `.pem` 或憑證、不要把 private ledger／CBETA／holdout 公開或整庫入 KAF。
4. 不要把 HY-LTK、HQMCF、E12-KAF 或 v3 下位 schema 當成第二 Runtime／Registry／Gate／compiler。
5. 不要在 Owner 未凍結 K0／Oracle／名冊／rights 前開正式施工、部署或對外 effect。
6. 不要把 A0–A4（全 NOT_RUN）寫成任何改善率／成功率／成本節省。

## 3. 快速閱讀順序

1. `README.md` → `CLOSEOUT.md` → 本 HANDOFF
2. `deliverables/E12-CRE × E12-KAF_工程整合藍圖.md`（§00–§07 為核心，§11–§13 為風險／保證／交接）
3. `deliverables/hy-ltk-absorb-map.json`、`deliverables/work-packages.json`、`deliverables/unresolved-crs.json`
4. `research/research-report.md` → `research/report-audit.json` → `research/jit-state.json` → `research/evidence-ledger.json`
5. `assurance/fresh-review.md` → `assurance/e12-verify.json` → `assurance/github/remote-readback.json` → `MANIFEST.json`

## 4. 重驗命令（PowerShell，於 session root）

```powershell
$root = 'C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25\e12-cre-kaf-blueprint-2026-12-25'
Set-Location -LiteralPath $root
$env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'
python -B -m unittest discover -s harness -p 'test_e12_gate.py'
python -B harness\e12_verify.py
python -B harness\secret_scan.py
python -B harness\build_bundle.py
# CKRS strict audit / manifest 請以已掛載 CKRS 0.7.0 CLI 執行，輸出到 research/report-audit.json 與 research/delivery-manifest.json
```

期望：86 tests OK；`assurance/e12-verify.json` ok=true、15/15；secret scan 0 findings；bundle digest 可重算。若改動 `deliverables/` 藍圖或 schema，先重建 bundle；若改動 `research/`，重跑 report-audit、manifest-build/verify，再 e12_verify。

## 5. 下一步（需 Owner 新 Scope／授權）

1. **M0**：Owner 凍結 K0、Oracle、Profile 名冊（E10／E12／PRIOR）、來源 editions/rights、預算與可寫 scope。
2. **M1**：實作 KAF append-only store、KafRecordEnvelope、SourceSpan/EvidenceClaim、typed edges、撤回／stale 事件與 negative tests。
3. **M2**：實作 Navigator 六決策與五 facets；將 HY-LTK_Workspace 以唯讀 adapter 的隔離方式接入（仍不執行原件，先處理 rights／SBOM／private boundary）。
4. **M3**：做一條可重播垂直切片：授權 span → claim → D0–D7 候選 → KAF record → 負例 → fresh review → 唯讀 Handoff dry-run。
5. **M4–M6**：再談 HQMCF IR4 guard、SUNF 16 契約欄位映射、A0–A4 預註冊實測、InstallLKG 回退演練；RUNTIME_EFFECT 與 production release 必須另案。

## 6. 未決 CR（完整見 deliverables/unresolved-crs.json）

`CR-KAF-01` Owner/K0/Oracle/baseline｜`02` source rights/editions｜`03` 名冊與 namespace｜`04` record/event schema｜`05` stale 演算法｜`06` SUNF 16 契約映射｜`07` HY Workspace 供應鏈／private boundary｜`08` HY L3–L5／CKRS runtime／SWOF scope｜`09` HY 唯讀 adapter｜`10` HQMCF IR4 bridge｜`11` A0–A4 protocol｜`12` SUNF production Runtime/readback/RuntimeLKG。全部 `OPEN_HOLD_DO_NOT_PROMOTE`。

## 7. 邊界

本地所有 receipt 為 `TEST_ENV_ONLY`；不得將本 SESSION 的結構 PASS、GitHub readback 或 review 當成 host attestation、Owner ACK、formal qualification 或 production release。任何正式升格須新 Scope、Owner 手動授權、 fresh independent review 與完整可重算證據鏈。

---

## 8. 升格、主 MANIFEST 與工程衛生狀態（2026-12-25 追加稽核）

- 本 SESSION 已過審的主交付均位於本地指定資料夾 `e12-cre-kaf-blueprint-2026-12-25/`，其 lifecycle 與路徑見 `control/output-promotion-ledger.json`；`tmp/` 已無檔案並移除，無已過審項目被留在可棄層。
- Repo 根層 `MANIFEST.json` 已 additively 收錄 `e12-cre-kaf-blueprint-2026-12-25/` 與 `included_sessions`，根層 `README.md` 也已加入本 SESSION 入口；請以 live main 的 root `MANIFEST.json` 與 `MANIFEST` 內 `included_sessions` 驗證。
- 已刪除 4 個 exact duplicate：`deliverables/contracts/evidence-ledger.json`（canonical：`research/evidence-ledger.json`）、`evidence/secret-scan.stdout.json`（canonical：`assurance/secret-scan.json`）、`evidence/aes-plan-revise-R2.txt`（canonical：`control/plan-revise-R2.json`）、`evidence/aes-plan-import.txt`（canonical：`control/plan-import-R1.json`）；詳細 SHA/bytes 見 `control/hygiene-ledger.json`。
- 新 SESSION 接手時，先讀 root `README.md` → root `MANIFEST.json` → 本 SESSION `CLOSEOUT.md` → `HANDOFF.md` → `deliverables/E12-CRE × E12-KAF_工程整合藍圖.md` → `deliverables/unresolved-crs.json`。
- 具體未完成項目與工作順序見本檔 §5–§7；所有正式升格仍須新 Owner Scope、手動授權、fresh review 與可重算證據鏈。
