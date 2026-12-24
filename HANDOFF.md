# HANDOFF｜SUNF-VNMCE V2.0-HMGF 工程整合藍圖 v3 → 新 SESSION

**交接狀態**：`READY_FOR_NEW_SESSION`  
**交接對象**：全新 context 的 AI／工程接手者（不得依賴本次對話記憶）  
**Goal／Plan**：`G-SUNF-HMGF-BLUEPRINT-V3-20261224`／`P-SUNF-HMGF-BLUEPRINT-V3-R1`  
**日期**：2026-12-24（Asia/Taipei）  
**Canonical repo**：<https://github.com/shw097-team/E12-SUNF-VNMCE>（branch `main`，public）

---

## 0. 先讀什麼（20 分鐘路徑）

1. [`CLOSEOUT.md`](CLOSEOUT.md) — 本次結案、升格稽核與衛生整理。
2. [`MANIFEST.json`](MANIFEST.json) — 全部檔案的 lifecycle、bytes、SHA-256；動態 readback receipts 以 `dynamic_receipts` 列出。
3. [`README.md`](README.md) — 快速理解 v3 三項核心修補與限制。
4. [`deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md`](deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md) — 主契約；尤其 §0、§4–§8、§10.4、§12、§14、§15。
5. [`research/research-report.md`](research/research-report.md) + [`research/evidence-ledger.json`](research/evidence-ledger.json) — 研究裁決與每條 claim 的 claim ceiling。
6. [`assurance/fresh-review-v2.md`](assurance/fresh-review-v2.md) — 已接受 review；v1 為歷史 REJECT 證據。
7. [`control/handoff-state.json`](control/handoff-state.json) — 機器可讀的開項清單與禁則。

**不要先做**：不要直接新建第二 Runtime／Registry／ECP／TQAEP；不要將 local receipts 升格為正式 release；不要執行來源礦或 `資料庫` 內程式。

---

## 1. 目前交付狀態（接手時的事實）

| 項目 | 狀態 |
|---|---|
| 主藍圖 v3 | Accepted by fresh-review v2（SHA-256 `4e5cd76c…c312`）；已升格 session baseline |
| Strict schema v3 | 13 definitions／13 examples，全 `schema_version const 3`（SHA-256 `2352070a…85ee`） |
| Harness | 103 tests OK；`sunf_verify` 對已驗來源快照 `ok=true`（`TEST_ENV_ONLY`） |
| Bundle | 六成員；bundle digest `1f0eb33e…324a`；content digest `f2c77c2a…fcc5` |
| CKRS JIT | `COMPLETE`、`triggered=true`、`required_missing=[]` |
| Local delivery manifest | `research/delivery-manifest.json` 38 entries，`manifest-verify ok=true` |
| Main manifest | `MANIFEST.json`（repo-wide lifecycle 清冊） |
| Repo readback | `assurance/github/remote-readback.json`（內容 commit 驗證）＋`assurance/github/final-readback.json`（最終 metadata commit 驗證） |
| 正式產品／release | `HOLD／FAIL-CLOSED`；`Owner ACK=MISSING`；`formal_qualification=false`；`host_authenticity_verified=false` |

> 權威 commit SHA 請以 `git rev-parse HEAD` 與 `assurance/github/final-readback.json`、`remote-readback.json` 為準；receipt 有明確的 content-commit／metadata-commit scope。不要用本文件靜態文字代替 live receipt。

---

## 2. 接手第一步（必做檢查）

```powershell
$workspace = "<authorized E12 & SUNF-VNMCE workspace>"
Set-Location (Join-Path $workspace "AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24")
git status --short
git log --oneline -5
git remote -v
Get-Content assurance/github/final-readback.json -Raw | ConvertFrom-Json | Select-Object repo,private,visibility,local_commit_sha,remote_head_sha,all_checks_match
```

確認：

- 工作樹 clean；`origin` 指向 `https://github.com/shw097-team/E12-SUNF-VNMCE.git`。
- `main` 最新 commit 與最後 readback 的關係可由 receipt 的 `note` 判斷（metadata receipt commit 會比被證明的內容 commit 晚一筆）。
- 不要改寫舊 review 檔案（`fresh-review-v1.md`、`fresh-review-v2.md`）；它們是當時 context 的忠實證據。

### 2.1 必讀 OPEN ISSUE：外部 AES 來源 drift（EXT-DRIFT-01）

結案後 `AES_Workspace/AES/README.md` 已由外部流程改動：

- v3 驗證快照期望：5,329 bytes／52 lines／SHA-256 `24d170ec04407cc35cf5755632342448d37393773f6c57e3dcd93e014c2bf9d4`
- 現場目前：9,544 bytes／99 lines／SHA-256 `63ba4076f6a6c85807152c08cc2ec6faf34b2b081f97a8219db6e9d2aa6ed082`

證據：[`assurance/source-snapshot-drift.json`](assurance/source-snapshot-drift.json)。  
影響：**現在直接重跑** `python -B harness/sunf_verify.py` 會報 `source_manifest_recompute` 失敗；這是外部快照前進，不是原 accepted v3 檔案改變。

新 SESSION 應先做其一，且留下新證據：
1. 若目標是重現 SAVED 收據：將外部 sibling workspace 還原／指向記錄的 snapshot，再重跑；
2. 若目標是使用新版 AES：建立**新一輪** source manifest／bundle／verification／fresh review，明確記錄 `supersedes v3 snapshot`；不得默默覆寫 `research/source-manifest.json` 或把舊 `sunf_verify.json` 當成新快照 PASS。

---

## 3. 尚未完成／需要新 SESSION 的工作（依優先級）

### P0 — 先處理邊界與 drift

- **EXT-DRIFT-01**：決定還原源快照或開新一輪 re-snapshot；詳見 §2.1。
- **CR-BP-01**：取得 Owner 對 scope、K0、Frozen Oracle、版本、權利、預算與正式 commit 的核准；目前 Owner ACK `MISSING`。
- **CR-BP-02**：`E12-11+1` 名冊、原典 editions／rights 與 Profile namespace 尚未凍結。
- **CR-BP-09**：正式 schema／16 契約 exact version／event schema／SQLite transaction／migration 尚未凍結；目前 v3 schema 為候選。

### P1 — 最小充分垂直切片 M3（唯讀，先不產生 Runtime effect）

依藍圖 §14.3，新 SESSION 唯一建議入口：

1. Owner 核准小 scope／K0／Oracle／版本／權利／預算；FDE 凍結 repo commit／manifest。
2. 選一個已授權且 digest 固定的來源 span，記 `edition_id/source_digest/locator/license/rights_ref`。
3. 產出一條 `EvidenceClaim → DecodingRecord → AfcAsset candidate`，保留多義、反例、domain guard、版本／parent digest；不得把候選寫成 QUALIFIED。
4. 寫入單一 E12-KAF Registry（append-only、typed dependency、stale 傳播），重建一個可丟棄投影驗證 lineage。
5. 跑負例：T01–T20 核心子集＋103 tests＋strict schema v3＋cross-version stale＋AAT 定義／文件靜態檢查；AAT-07/08 行為驗收另行實作與執行；全部 local `TEST_ENV_ONLY`。
6. 只做唯讀 `FDE → SUNF` Handoff dry-run：`authority_granted=false`；缺 mapped type 即 HOLD；**不得實際作用**。
7. 由 fresh-context reviewer 獨立審查 scope／authority／readback／UNKNOWN／LKG／過度宣稱；有 blocker 即 HOLD。
8. 真正 effect 必須另開 Owner 授權，並具備 `RUNTIME_EFFECT` scope grant、Native Host/Provider enforcement、audit log、provider idempotency、readback-bound EffectReceipt、AES-IAG/PA exact-set 驗收與 restore drill。

### P2 — 實作／驗收 CR（均尚未完成）

- `CR-BP-03b`：`RUNTIME_EFFECT` domain adapter + readback-bound `EffectReceipt` additive schema（grant／lease／idempotency／payload／scope digest／provider receipt／readback digest）；現行 RoundGuard effects 表為部分實作。
- `CR-BP-03c`：SUNF 產品 Runtime 本體、actual provider effect/readback、產品域 qualification；`SUNF-VNMCE V2.0-HMGF_Workspace` 目前 0 檔。
- `CR-BP-04`：SUNF RuntimeLKG snapshot／restore drill／effect-ledger checkpoint／production rollback；PA `delivery_v1` 只是 local InstallLKG，不得混稱。
- `CR-BP-05`、`CR-BP-06`：HY-LTK（rc.2）與 HQMCF V7 的缺口／right／bridge／review；維持 `FAIL-CLOSED`，不可升為核心或新 QF。
- `CR-BP-07`：A0–A4／B0–B4 等預算實測、holdout、成本與成功率；目前全 `NOT_RUN`。
- `CR-BP-08`：2,953 檔資料礦與 5,796 檔 HY workspace 的全量語義／權利／供應鏈審計；不可全量公開或執行。
- `CR-BP-10`：production release／J5／host attestation／新物理歷史意識定理／效能百分比不在授權。
- `CR-BP-11`：密碼學簽章、principal registry、COI、external trust anchor；目前為 canonical digest seal＋context separation。
- `CR-BP-12`：AAT-01..10 行為驗收、AAT-07 fresh-AI clean-room 生成、AAT-08 legacy migration adapter；目前只有定義與靜態檢查。
- `CR-BP-13`：EffectReceipt/readback additive migration 的實作與拒絕測試。
- `CR-BP-14`：V5.5 原典義理、版本權利、「非物理、非唯一歷史」邊界仍需資料與權利核對。
- `CR-BP-15`：V5.5 七欄 Cell ↔ SUNF 十欄 MHC 的一對一 mapping。
- `CR-BP-16`：Harness 四 scope 在舊文件的全部分型與隔離（`H-VNEH`、`H-NATIVE-LOCAL`、`H-ASSURANCE-DOUBLE`、`H-AES-ENGINEERING`）。
- `CR-BP-03a`：是**已完成**的敘述性 constraint（AES 控制／保證功能已本地承接 ECP/TQAEP），不得再被誤判為待新建第二套權威。

### P3 — 已知文件 non-blocking 註記（fresh-review v2 NB）

- `NB-01`：藍圖 §12.1 時序文字仍把 fresh-review v2 寫在 O7/O8 前；JIT 狀態正確；下次編輯藍圖時再修，勿因此改已受審 hash 除非開新 review。
- `NB-02`：readback scope 為 content commit；metadata commit 由 `final-readback.json` 收尾。
- `NB-03`：已清除 tracked repo 外的 `__pycache__`；不要再把 raw worktree cache 當交付打包。
- `NB-04`：`jit-state.json.artifacts[]` 為事件時 SHA；現行 digest 以 `MANIFEST.json`／bundle／delivery manifest 為準。
- `NB-05`：未來 WorkPackage exit criteria 的「passes AAT」是前瞻條件，不是本輪已執行。

---

## 4. 交接期間不可跨越的紅線

1. **唯一控制權威**：AES 1.0.0／AMBP r14 的功能承接 ECP/TQAEP，但不是第二產品 Runtime，也不執行業務 effect；不得新建第二 ECP／Native PEP／TQAEP 服務、第二 grant／effect ledger／terminal writer／issuer。
2. **產品與 session baseline 分離**：v3 藍圖／schema／harness 可作後續施工基線；`TEST_ENV_ONLY`、local PASS、digest seal、fresh-review ACCEPT **不是**正式 qualification、Owner ACK、J5、host attestation 或 production release。
3. **Unknown／readback 紅線**：`UNKNOWN` 只對帳、不重送；`NOT_APPLIED` 同 key／payload／scope 最多一次重試；`APPLIED` 必須有 provider receipt＋readback＋observed digest；guard `APPLIED` ≠ `APPLIED_VERIFIED`。
4. **本體紅線**：primary ontology 不得把 Agent／Harness／Loop／ECP／TQAEP 寫回中央 authority；它們只屬 Appendix B／legacy adapter／history。功能保留、名稱降格。
5. **資料與憑證**：不得讀取憑證到 repo／prompt／log；不得執行來源礦／資料庫程式；不得推原始全文或私有語料；公開 repo 僅非敏感研究、短引文與收據。
6. **環境唯讀**：前版 run `AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_2026-12-24`、global upgrade、source、資料庫等為唯讀 lineage；新工作請開新 run folder，不覆寫本次 v3 run。
7. **不得默默遷改已審 hash**：修改藍圖／schema／harness 後，需新一輪 verification 與 fresh review；不可把舊 review v2 的 ACCEPT 冒充對新內容的核准。

---

## 5. 重跑指令（在沒有外部 drift／或已還原快照時）

```powershell
python -B -m unittest discover -s harness -p "test_*.py" -v
python -B harness/build_bundle.py
python -B harness/sunf_verify.py
python -B harness/secret_scan.py
```

CKRS（plugin 路徑依本機安裝為準）：

```powershell
python -B <ckrs-plugin>/scripts/ckrs.py jit-status --state-file research/jit-state.json
python -B <ckrs-plugin>/scripts/ckrs.py manifest-verify --manifest research/delivery-manifest.json --run-dir research
python -B <ckrs-plugin>/scripts/ckrs.py report-audit --report research/research-report.md --brief-file research/brief.json --source-root "<workspace>/source/HY-LTK" --strict-coverage --out research/report-audit.json
```

> 若外部 AES README 仍不同於 manifest，`sunf_verify.py` 會失敗在 `source_manifest_recompute`；這是預期的 drift guard，不是叫你改 receipt 掩蓋。

---

## 6. 檔案與證據入口

- 主契約：[`deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md`](deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md)
- 契約 schema：[`deliverables/contracts/sunf-hmgf-contract-v3.schema.json`](deliverables/contracts/sunf-hmgf-contract-v3.schema.json)；legacy v1 僅在 `deliverables/contracts/legacy/`
- 研究報告：[`research/research-report.md`](research/research-report.md)
- JIT：[`research/jit-state.json`](research/jit-state.json)（`COMPLETE`）
- Review：[`assurance/fresh-review-v2.md`](assurance/fresh-review-v2.md)；歷史：[`assurance/fresh-review-v1.md`](assurance/fresh-review-v1.md)
- 升格稽核：[`control/output-promotion-ledger.json`](control/output-promotion-ledger.json)
- 衛生紀錄：[`control/hygiene-ledger.json`](control/hygiene-ledger.json)
- 結案紀錄：[`control/closeout-ledger.json`](control/closeout-ledger.json)；[`CLOSEOUT.md`](CLOSEOUT.md)
- 主清冊：[`MANIFEST.json`](MANIFEST.json)
- 外部 drift：[`assurance/source-snapshot-drift.json`](assurance/source-snapshot-drift.json)
- GitHub receipts：`assurance/github/remote-readback.json`、`assurance/github/final-readback.json`、`assurance/github/repo-relocation.json`

---

## 7. 新 SESSION 接手宣告範本

> 我已讀 HANDOFF、CLOSEOUT、MANIFEST、v3 主藍圖、fresh-review-v2 與 source-snapshot-drift。正式產品與 release 仍為 CANDIDATE／HOLD／FAIL-CLOSED，所有 local 收據為 TEST_ENV_ONLY。下一步先處理 EXT-DRIFT-01 與 Owner scope/K0/Oracle，再依藍圖 §14.3 執行最小唯讀垂直切片 M3；不建立第二 ECP/TQAEP 或第二 Runtime，不把 legacy 詞寫回 primary ontology，不把 local PASS 當正式 qualification。
