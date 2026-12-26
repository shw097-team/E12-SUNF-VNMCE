# AMBP Full Compilation Session｜SUNF-VNMCE V2.0-HMGF × E12-CRE × E12-KAF

**Session**：`ambp-compilation-full-2026-12-26`  
**Goal / Plan**：`G-E12-SUNF-AMBP-FULL-20261226` / `P-AMBP-FULL-COMPILATION-R1`  
**最終狀態**：`COMPLETE_FOR_AMBP_COMPILATION_AND_CONSTRUCTION_BASELINE_SCOPE`／`PROMOTION_HYGIENE_CLOSEOUT_VERIFIED`
**升格／位置／衛生／遠端稽核**：已核對 `PRIMARY_EXECUTABLE_CONSTRUCTION_AMBP`、root/session MANIFEST、remote head、候選/可棄層 0 誤放與 cache 0 殘留（見 `CLOSEOUT.md` §6–§8、`control/HYGIENE_LEDGER.json`）  
**AMBP 狀態**：`MAIN_EXECUTABLE_CONSTRUCTION_BASELINE`（主用 + 可執行施工）；`formal_qualification=false`、`production_release=false`、`host_authenticity_verified=false`。  
**Toolchain**：AES 1.1.0（AMBP r18）· AES-CKRS 0.8.0 · PA-ASES Blueprint Compiler 0.6.0 · PA-ASES FDE Stack 0.5.0。  
**Claim ceiling**：所有本地 receipts 為 `TEST_ENV_ONLY`；12 類 `OPEN_HOLD` 維持 HOLD。

## 最終入口

- **結案**：`CLOSEOUT.md`｜**交接**：`HANDOFF.md`｜**規則**：`GOAL.md`、`PLAN.md`、`TASKS.md`
- **SUNF AMBP 主文**：`deliverables/SUNF-VNMCE V2.0-HMGF_AMBP_v1.0.md`（62 requirements／62 acceptance／24 WPs／P0–P7／16/24/12／20 ADR）
- **E12 AMBP 主文**：`deliverables/E12-CRE × E12-KAF_AMBP_v1.0.md`（50 requirements／50 acceptance／20 WPs／P0–P7／34 KAF+16 overlay）
- **自審**：`deliverables/AMBP_SELF_AUDIT.md`
- **獨立審查（v2 ACCEPT、0 blocking）**：`deliverables/AMBP_INDEPENDENT_REVIEW.md`、`assurance/independent-review-receipt.json`
- **歷史 v1 REJECT**：`deliverables/AMBP_INDEPENDENT_REVIEW_v1.md`、`assurance/independent-review-receipt-v1.json`
- **Compiler bundles**：`bundle/sunf-ambp/`（digest `38d3dc15…f4ea72`）、`bundle/e12-kaf-ambp/`（digest `323ec3e1…01c35`）
- **Verification**：`assurance/ambp-verify.json`（final ok=true）、`assurance/redteam-negative-runner.json`、`assurance/secret-scan.json`、`assurance/toolchain/*`
- **Research/JIT**：`research/research-report.md`、`research/jit-state.json`（COMPLETE）、`research/report-audit.json`（ok=true）、`research/delivery-manifest.json`
- **Review subject**：`control/REVIEW_SUBJECT_MANIFEST.json`（93 files、1,422,099 bytes、digest `96ee918b…09b1a4`）
- **GitHub readback**：`assurance/github/remote-readback.json`、`assurance/github/final-readback.json`

## 核心結果

- Unit tests：90 tests OK（`evidence/unit-tests.txt`）。
- Destructive mutations：86/86 caught、0 missed（`assurance/redteam-negative-runner.json`）。
- Gate validator：`harness/ambp_gate.py` `validate_all` 16/16 PASS。
- Official compiler strict validation：兩組 exact six-member bundle PASS（`evidence/compiler-v1-*.json`、`evidence/compiler-v1-*.stdout.txt` 已更新為 current digest）。
- CKRS strict report audit：ok=true、missing_dimensions=[]、source coverage 0.7826；JIT COMPLETE triggered=true required_missing=[]；delivery manifest 7 files verified。
- Secret scan：0 findings（pattern scan only）。
- Independent review：v1 REJECT（3 blocking）→ 修補 → v2 ACCEPT（0 blocking）on `96ee918b…09b1a4`。

## 重跑

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'
python -B harness/collect_toolchain.py
python -B -m unittest discover -s harness -p "test_ambp_gate.py" -v
python -B harness/redteam_negative_runner.py
python -B harness/ambp_verify.py --stage final
python -B harness/secret_scan.py
```

> 若改動 review subject 內任何檔案，必須重建 `control/REVIEW_SUBJECT_MANIFEST.json`，並重新取得 fresh-context independent review；不可沿用本次 ACCEPT。

## 邊界紅線

1. 本 AMBP 是主用＋可執行施工基線，不是正式產品 qualification、Owner ACK for release、J5、host attestation 或 production release。
2. 不建立第二 Runtime／Registry／grant／lease／ledger／terminal writer／issuer；`RUNTIME_EFFECT` 需另案 Owner scope/ADR。
3. 12 OPEN_HOLD 不因本輪 PASS 關閉；98 gaps 的 runtime/Owner/rights/tools 殘餘維持 HOLD。
4. 不執行/import `source/`、`資料庫/`、`HY-LTK_Workspace` 程式；不讀 `.pem`/憑證，不把原始私有語料推公開 repo。
5. 不改寫已受審 v4/v2 bytes；後續變更需新 revision、新 review 與新 manifest。
