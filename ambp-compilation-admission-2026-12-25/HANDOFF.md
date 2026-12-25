# HANDOFF｜Owner 授權准入 AMBP 編製 → 新 SESSION

**交接狀態**：`READY_FOR_NEW_SESSION`  
**Goal / Mission / Plan**：`G-E12-SUNF-AMBP-ADMISSION-20261225` / `ambp-compilation-admission-20261225` / `P-AMBP-COMPILATION-ADMISSION-R1`  
**Owner 授權狀態**：`OWNER_AUTHORIZED_ADMISSION_FOR_AMBP_COMPILATION`（「授權准入 AMBP 編製」）  
**Canonical repo**：`shw097-team/E12-SUNF-VNMCE` @ `main`

---

## 1. 新 SESSION 的最短閱讀路徑

1. 先讀 repo root [`AGENTS.md`](../AGENTS.md) 與 [`README.md`](../README.md)。
2. 讀本 session [`CLOSEOUT.md`](CLOSEOUT.md) → [`control/OWNER_AUTHORIZATION.json`](control/OWNER_AUTHORIZATION.json) → [`control/PROMOTION_AUDIT.json`](control/PROMOTION_AUDIT.json)。
3. 讀見證收據 [`assurance/admission-verify.json`](assurance/admission-verify.json) 與 [`evidence/TEST_EVIDENCE.md`](evidence/TEST_EVIDENCE.md)。
4. 讀兩份已准入藍圖與其 normative annexes：
   - `../global-integration-audit-2026-12-25/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md`
   - `../global-integration-audit-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md`
   - `../global-integration-audit-2026-12-25/deliverables/remediation/SUNF_v4_REMEDIATION_ANNEX.md`
   - `../global-integration-audit-2026-12-25/deliverables/remediation/E12_v2_REMEDIATION_ANNEX.md`
5. 讀 `global-integration-audit-2026-12-25/CLOSEOUT.md`、`HANDOFF.md`、`deliverables/GAP_REMEDIATION_LEDGER.json`、`deliverables/remediation/OPEN_HOLD_REGISTER.json`。
6. 在任何修改前確認 `git status --short --branch`、`git log -5 --oneline`、`git ls-remote origin refs/heads/main`，以及 `MANIFEST.json` hash 與實際檔案一致。

## 2. 你可依賴的事實

| 項目 | 狀態／位置 |
|---|---|
| SUNF v4 blueprints | `ADMITTED_FOR_AMBP_COMPILATION_PRIMARY`；SHA-256 `34cfc046…8bffb`；175,833 bytes |
| E12 v2 blueprints | `ADMITTED_FOR_AMBP_COMPILATION_PRIMARY`；SHA-256 `2041061e…f14f7e`；133,899 bytes |
| Owner authorization | present；explicit direct；見 `control/OWNER_AUTHORIZATION.json` |
| Fresh review | v3 `ACCEPT`、0 blocking；v1/v2 `REJECT` 歷史保留 |
| Verification receipts | 23 tests PASS、47/47 mutations、19/19 checks、secret scan 0 findings |
| Root manifest | 已重建，含本 session、README、AGENTS、admitted lifecycle、global evidence |
| GitHub receipts | `assurance/github/remote-readback.json`、`final-readback.json`（post-push dynamic） |
| Ongoing holds | 12 類 OPEN_HOLD；30 個 partial gaps；見 `OPEN_HOLD_REGISTER.json`、`GAP_REMEDIATION_LEDGER.json` |

## 3. 這次准入代表什麼、不代表什麼

### 代表什麼

- Owner 明確授權，把兩份已受審且 hash 固定的藍圖、相關 contract/examples、annexes、fresh review 與測試證據，作為**下一版 AMBP 編製的 primary inputs**。
- 可在後續 session 以這兩份文件為 canonical baseline，推進 AMBP 契約與施工包的編製，以及與其相容的工程驗證。

### 不代表什麼（不得越界）

- 不是正式產品 qualification、Owner ACK for product release、J5、host attestation 或 production release。
- 不是 `RUNTIME_EFFECT` 授權，也不關閉 `OPEN_HOLD_REGISTER.json` 的 12 類 hold。
- 不批准第二 authority、第二 grant／lease／ledger／terminal／issuer；`ASC-SUNF-E12-001` 仍為 `CANDIDATE_OWNER_HOLD`。
- 不表示藍圖內文的 `CANDIDATE/HOLD/FAIL-CLOSED` 已被刪除或改寫；那些是正式產品／release 的 claim ceiling，不是本次准入未完成。

## 4. 下一 SESSION 的建議工作（依優先級）

### P0｜先做邊界檢查（不產生新 effect）

1. 讀 Owner authorization 與 promotion audit，確認目前取得的授權範圍僅到 AMBP 編製准入與出版。
2. 讀 `OPEN_HOLD_REGISTER.json` 與 `GAP_REMEDIATION_LEDGER.json` 的全部 residual holds；不可把 admitted 當成 qualification。
3. 確認外部來源／工具鏈快照位址仍與 accepted session manifest 相符；若 drift，先開新 snapshot 或記錄 manifest diff，不得默默覆寫舊 receipt。
4. 不要執行 `source/`、`資料庫/`、`E12-CRE_Workspace/HY-LTK_Workspace/` 內程式，不要讀 `.pem`／憑證內容，不要把秘密或 credential path 寫進 repo/log。

### P1｜AMBP 編製（已獲准的方向）

1. 以 v4／v2 為規範輸入，建立下一版 AMBP 的「來源→章節→需求→驗收／證據」映射，保持六層上位法位與 claim ceiling。
2. 把兩份藍圖的 MUST 與候選契約逐條映射到 AMBP 條文；每個新 MUST 都要有可重跑 oracle／negative case／HOLD 標記，不得將 reserve 寫成已實作。
3. 保留 12 類 OPEN_HOLD；若新 AMBP 要求改變其中任何一類，需另案 Owner scope／ADR，不可自行升格。
4. 新 session 請建立新的 session folder 與 manifest（例如 `ambp-compilation-<date>/`），不要把本 session 的 `CLOSEOUT.md`／`HANDOFF.md` 當成可改寫草稿。

### P2｜後續若要做 runtime／product release（本授權未含）

需先取得新的 Owner scope／ADR、K0／Oracle／rights 決策與獨立驗收，並按原契約實作：

- SUNF 產品 Runtime、provider effect/readback、RUNTIME_EFFECT adapter、readback-bound EffectReceipt；
- Native Host enforcement、production RuntimeLKG／restore drill；
- E12-KAF product Registry/store、typed-edge store、migration；
- A0–A4／B0–B4、AAT-07/08、工具 TRC、簽章／principal／COI、production release。

在取得新授權前，以上全部維持 `HOLD／NOT_RUN／FAIL-CLOSED`。

## 5. 重跑與驗證指令

在 `global-integration-audit-2026-12-25/`：

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'
python -B -m unittest discover -s harness -p 'test_global_audit_gate.py' -v
python -B harness/redteam_negative_runner.py
python -B harness/global_audit_verify.py
python -B harness/secret_scan.py
```

在本 session：

```powershell
python -B harness/secret_scan.py
python -B harness/admission_verify.py --check-only
python -B harness/build_manifest.py
python -B harness/build_repo_main_manifest.py
```

> 重新執行 global verifier 會重寫 `global-integration-audit-2026-12-25/assurance/global-audit-verify.json` 等收據；之後必須重建 global session manifest 與 root manifest，再跑 admission verify。不要把 stale receipt 留在主 manifest。

## 6. Git／發布規則

1. 只使用非 force fast-forward push，目標 `https://github.com/shw097-team/E12-SUNF-VNMCE.git` 的 `main`。
2. 憑證只可在記憶體／暫存 askpass helper 使用；不得進 repo、argv、stdout、stderr、log 或 commit。
3. 每次 publish 後更新／保存 `assurance/github/remote-readback.json` 與 `final-readback.json`，並重建主 manifest；動態 readback 收據不列入靜態 manifest hash。
4. 不可覆寫已受審 v4／v2 藍圖 bytes；若需修改，必須建立新版本與新的 fresh-context review，不可拿舊 `ACCEPT` 套用到新 bytes。

## 7. 紅線摘要

- 唯一 canonical writer：Main；子代理／lane 只能唯讀研究或寫 disjoint scope。
- Owner 是最終升格與 release 權威；local PASS、review ACCEPT、Git readback 都不是 Owner ACK 或 production release。
- 不建立第二 Runtime／第二 Registry／第二 authority。
- 不把 legacy 詞寫回 primary ontology。
- 不執行未授權來源程式、不讀私有憑證、不把原始全文礦入 repo。
- 所有本地收據維持 `TEST_ENV_ONLY`，claim ceiling 不得因文字改寫而提高。

## 8. 快速索引

- Repo root：[`README.md`](../README.md)｜[`AGENTS.md`](../AGENTS.md)｜[`MANIFEST.json`](../MANIFEST.json)
- 本 session：[`README.md`](README.md)｜[`CLOSEOUT.md`](CLOSEOUT.md)｜[`MANIFEST.json`](MANIFEST.json)
- 授權／稽核：[`control/OWNER_AUTHORIZATION.json`](control/OWNER_AUTHORIZATION.json)｜[`control/PROMOTION_AUDIT.json`](control/PROMOTION_AUDIT.json)
- 驗證：[`assurance/admission-verify.json`](assurance/admission-verify.json)｜[`evidence/TEST_EVIDENCE.md`](evidence/TEST_EVIDENCE.md)
- 上一層最新藍圖：[`global-integration-audit-2026-12-25/README.md`](../global-integration-audit-2026-12-25/README.md)
- 開項：[`OPEN_HOLD_REGISTER.json`](../global-integration-audit-2026-12-25/deliverables/remediation/OPEN_HOLD_REGISTER.json)｜[`GAP_REMEDIATION_LEDGER.json`](../global-integration-audit-2026-12-25/deliverables/GAP_REMEDIATION_LEDGER.json)
