# E12 & SUNF-VNMCE｜SUNF-VNMCE V2.0-HMGF 工程整合藍圖

**公開 repo 名稱**：`E12-SUNF-VNMCE`（GitHub 不允許 repo 名稱包含 `&` 與空白，故將指定名稱「E12 & SUNF-VNMCE」合法化為 `E12-SUNF-VNMCE`；owner：`shw097-team`）  
**Goal**：`G-SUNF-VNMCE-V2-HMGF-BLUEPRINT-20261224`｜**Mission**：`sunf-hmgf-engineering-blueprint-20261224`｜**日期**：2026-12-24（Asia/Taipei）  
**狀態**：研究整合 `COMPLETE (LIMITED)`；架構 `RECOMMENDED`；工程方案 `CANDIDATE`；正式產品 `HOLD`；正式發布 `FAIL-CLOSED`；本機收據 `TEST_ENV_ONLY`；Owner ACK `MISSING`。

**Fresh-context review**：v1 `REJECT` → 修正 5 個問題（schema v1.2、60 tests、JIT O6–O8、raw-byte verifier、章節數）→ v2 再抓出 verifier 換行正規化造成的 hash 綁定缺陷 → 修正後 v3 最終 `ACCEPT_WITH_LIMITATIONS`。

## 先讀什麼

1. **主藍圖**：[`deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md`](deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md) — 16 章完整方案（§0–§15），收斂責任邊界、Handoff、Effect/Readback、ONE ECP/Native PEP、ONE TQAEP、LKG。
2. **研究報告**：[`research/research-report.md`](research/research-report.md) — findings／evidence／limitations 與 strict CKRS audit（[`research/report-audit.json`](research/report-audit.json)）。
3. **安全紅隊**：[`research/lanes/assurance_redteam/REPORT.md`](research/lanes/assurance_redteam/REPORT.md) — R-01–R-20 與 44 個待產品執行的 negative cases。
4. **其餘三條子代理 lane**：
   - [`research/lanes/sunf_upper/REPORT.md`](research/lanes/sunf_upper/REPORT.md) — 上位契約與 56 條定位。
   - [`research/lanes/e12_engineering/REPORT.md`](research/lanes/e12_engineering/REPORT.md) — AES/E12-KAF/CTFE/FDE 工程鏈。
   - [`research/lanes/lower_profiles/REPORT.md`](research/lanes/lower_profiles/REPORT.md) — 12-EDD/HY-LTK/HQMCF/道德經邊界。
5. **契約與 harness**：[`deliverables/contracts/sunf-hmgf-contract-v1.schema.json`](deliverables/contracts/sunf-hmgf-contract-v1.schema.json)、[`harness/sunf_gate.py`](harness/sunf_gate.py)、[`harness/test_sunf_gate.py`](harness/test_sunf_gate.py)、[`harness/sunf_verify.py`](harness/sunf_verify.py)。

## 已收斂的五個 SUNF 上位契約章

| 章 | 主題 | 核心裁決 |
|---|---|---|
| §4 | 責任邊界與權威矩陣 | 一個 Runtime：SUNF；一個工程控制面：AES；一個 Registry：E12-KAF；一套 IR；AES Grant 不推導 Runtime lease。 |
| §5 | Handoff | `HandoffEnvelope` 是 typed request，不是授權；`authority_granted=false`；缺 scope/digest/version/mapped type/TTL 即拒／HOLD。 |
| §6 | Effect / Readback / Reconcile | 先 `EffectIntent`；`APPLIED` 必須有 actual readback；`UNKNOWN` 只對帳不重試；`NOT_APPLIED` 最多一次重試；同鍵異 payload → QUARANTINE。 |
| §7 | ONE ECP/Native PEP × ONE TQAEP | 七項硬 AND admission；TQAEP 非自簽、exact-set、簽章、有效期、四軸不得平均抵銷；Release 是所有必要 gate＋Owner ACK 的 AND。 |
| §8 | LKG / Revoke / STALE / Rollback | LKG 是不可變快照；rollback 需對帳 UNKNOWN、隔離還原、digest 重算、readback、effect-ledger/history 保留與獨立 review；未演練不得稱可回滾。 |

## 本輪實際驗證（只到 TEST_ENV_ONLY）

- AES `1.0.0`／AMBP `2026.12.23-r14`／CKRS `0.7.0`；AES doctor 與 live CKRS binding 讀回成功（結構／版本讀回，不是 host attestation）。
- 來源：6 份核心來源＋6 份 lineage manifest，bytes/lines/SHA-256 重算一致。
- CKRS：brief、O0–O8 JIT、O4 gap → 動態 O1b/O3b → recheck、O5 evidence ledger、O6 triggered challenge；strict report-audit `ok=true`（3/3 HY 嚴格來源；全部 6 核心另有 manifest）。
- Schema：`sunf-hmgf-contract-v1.schema.json` v1.2，11 個 strict definitions，9 個 examples。
- Harness：`harness/test_sunf_gate.py` **60 tests 全部通過**（結構與負向案例，不是產品測試）；`harness/sunf_verify.py` 重算來源、session inventory、schema、bundle、16 WP DAG、JIT 與 A0–A4 `NOT_RUN`。
- Secret scan：`assurance/secret-scan.json`，公開 repo 前 0 findings（pattern scan，非絕對保證）。

## 重跑

```powershell
# 於本目錄
python harness/test_sunf_gate.py
python harness/build_bundle.py
python harness/sunf_verify.py
python harness/secret_scan.py
```

CKRS 指令（plugin 路徑依本機安裝為準）：

```powershell
python -B <ckrs-plugin>/scripts/ckrs.py jit-status --state-file research/jit-state.json
python -B <ckrs-plugin>/scripts/ckrs.py report-audit --report research/research-report.md --brief-file research/brief.json --source-root "<workspace>/source/HY-LTK" --strict-coverage --out research/report-audit.json
```

## 目錄與來源邊界

- `control/`：GoalCard、PlanRevision、TASKS、task-completions。
- `research/`：brief、scope、registry、source/session manifests、JIT state、searches、lanes、research-report、evidence ledger。
- `deliverables/`：主藍圖、schema/examples、evaluation arms、exports。
- `bundle/`：六成員 strict bundle（`bundle.json`＋四 PACK＋`dag.tsv`）。
- `harness/`：gate、tests、bundle builder、verifier、secret scan。
- `assurance/`：工具鏈 receipts、verify、fresh review、GitHub readback。
- `evidence/`：原始命令 stdout 與測試輸出。

**邊界**：本 repo 只放非敏感研究、契約、程式與收據；不收錄原始六份全部正文、2,953 檔資料礦、5,796 檔 HY workspace、憑證、`.pem` 或私有詞義證據。所有引文為短引用與 locator；引用仍屬原權利人。

## 不可誤讀的限制

本輪完成可重算、可審核、可拒絕錯誤的研究與工程候選方案；**不是**正式產品 qualification、J5、host attestation、Owner ACK 或 production release。`SUNF-VNMCE V2.0-HMGF_Workspace` 仍 0 檔；ONE ECP／Native PEP、ONE TQAEP、實機 effect/readback、LKG restore drill、HY-LTK 44 tests、HQMCF 101 tests／Lean／遠端 CI、A0–A4 與 B0–B4 均未執行或未建立。不得宣稱新物理／歷史／意識定理、量子實機、第二 Runtime／Registry／IR 或任何未實測效能改善百分比。
