# E12 & SUNF-VNMCE — SUNF-VNMCE V2.0-HMGF 工程整合藍圖 v3

> **2026-12-25 新增｜全域工程整合審查與修補 SESSION**  
> 本次交付位於 [`global-integration-audit-2026-12-25/`](global-integration-audit-2026-12-25/README.md)；結案／交接入口：[`CLOSEOUT.md`](global-integration-audit-2026-12-25/CLOSEOUT.md)、[`HANDOFF.md`](global-integration-audit-2026-12-25/HANDOFF.md)。本次以 CANONICAL PLAN v2.0-upgraded 為主契約骨架、SUNF v3＋E12-CRE×E12-KAF 為審查對象，完成 98 raw gap 審查、RCA、additive SUNF v4／E12 v2 修補藍圖、contract v2（18 definitions／18 examples）、167-row tool matrix、JIT/HARNESS/LOOP、fresh review；本地 commit 與 root additive 索引已完成，GitHub push／remote readback 目前為 `PUSH_BLOCKED`（尚待對確切 repo 與 `main` 分支之明確授權），Goal 維持 `ACTIVE`；全部本地收據維持 `TEST_ENV_ONLY`，正式產品／Owner ACK／production release 仍 `HOLD／FAIL-CLOSED`。Root `MANIFEST.json` 已 additively 收錄本 SESSION，既有 v3、master-research、e12-cre-kaf-blueprint 內容保留。

> **2026-12-25 新增｜E12-CRE × E12-KAF 工程整合藍圖 SESSION**  
> 本次交付位於 [`e12-cre-kaf-blueprint-2026-12-25/`](e12-cre-kaf-blueprint-2026-12-25/README.md)；結案／交接入口：[`CLOSEOUT.md`](e12-cre-kaf-blueprint-2026-12-25/CLOSEOUT.md)、[`HANDOFF.md`](e12-cre-kaf-blueprint-2026-12-25/HANDOFF.md)。本次以 CANONICAL PLAN 為主契約骨架、SUNF-VNMCE V2.0-HMGF v3 為上位契約章節，交付 E12-CRE × E12-KAF 工程整合藍圖、HY-LTK_Workspace 唯讀吸收規劃、strict schema/examples、86 tests、CKRS JIT 與 fresh review；全部本地收據維持 `TEST_ENV_ONLY`，正式產品／Owner ACK／production release 仍 `HOLD／FAIL-CLOSED`。Root [`MANIFEST.json`](MANIFEST.json) 已 additively 收錄本次子目錄，原 v3 與 `master-research-2026-12-24/` 內容保留。

> **2026-12-24 新增｜AES × AES-CKRS LOOP 跨來源研究交付**  
> 依使用者明確授權，本次交付已整合於原本的公開 repo，位置：[`master-research-2026-12-24/README.md`](master-research-2026-12-24/README.md)；本次結案與接班入口：[`CLOSEOUT.md`](master-research-2026-12-24/CLOSEOUT.md)、[`HANDOFF.md`](master-research-2026-12-24/HANDOFF.md)。此子目錄包含獨立完整的研究報告、65 檔來源清冊、327 條證據、AES 1.0.0／AES-CKRS 0.7.0 控制收據、JIT/LOOP/harness 與 fresh review；**不覆寫** repo 原有的 v3 藍圖、研究、manifest 或分支內容。原始 `source/` 全文沒有上傳（權利與體積限制）；公開的是研究整合、hash/manifest 與短逐字引文。


**公開 repo**：<https://github.com/shw097-team/E12-SUNF-VNMCE>（GitHub repo 名稱不接受 `&` 與空白，故將指定名稱「E12 & SUNF-VNMCE」合法化為 `E12-SUNF-VNMCE`；owner：`shw097-team`。先前誤建的 `E12-SUNF-VNMCE-V3` 已依 Owner 指示刪除；舊 v2 歷史保存於 `v2-archive-20261224` 分支，`main` 承載本 v3 session 交付。）  
**Goal**：`G-SUNF-HMGF-BLUEPRINT-V3-20261224`｜**Mission**：`sunf-hmgf-blueprint-v3-20261224`｜**Plan**：`P-SUNF-HMGF-BLUEPRINT-V3-R1`  
**日期**：2026-12-24（Asia/Taipei）  
**狀態**：研究整合 `COMPLETE（LIMITED）`；架構選型 `RECOMMENDED`；工程方案 `CANDIDATE`；正式產品 `HOLD`；正式發布 `FAIL-CLOSED`；本機收據 `TEST_ENV_ONLY`；`host_authenticity_verified=false`；Owner ACK `MISSING`；formal qualification `false`。

> 本 repo 是 **v3 升級修補候選方案**與其可重算研究收據，不是正式產品發布、Owner 核准、J5、host attestation、SUNF 產品 Runtime 實作或新物理／歷史／意識定理。所有 `MUST` 均是本候選方案的擬議硬性契約；未實作者一律 `NOT_RUN`／`HOLD`。

> **本 SESSION 已結案／可移交**：見 [CLOSEOUT.md](CLOSEOUT.md)、[HANDOFF.md](HANDOFF.md) 與主清冊 [MANIFEST.json](MANIFEST.json)。經 fresh-review v2 `ACCEPT` 的交付已歸位至本地指定 run 目錄與 canonical repo `main`，升格／保留判定見 [control/output-promotion-ledger.json](control/output-promotion-ledger.json)。藍圖內的產品狀態 `CANDIDATE／HOLD／FAIL-CLOSED` 是正式產品 qualification 邊界，不是已過審交付被錯放在 scratch／候選層。

## 先讀什麼

1. **主藍圖**：[`deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md`](deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md) — §0–§15 十六章；§4–§8 為五個 SUNF 上位契約章。
2. **研究報告**：[`research/research-report.md`](research/research-report.md) — Functions／Evidence／Limitations 與 strict CKRS audit（[`research/report-audit.json`](research/report-audit.json)）。
3. **Fresh-context reviews**：[`assurance/fresh-review-v1.md`](assurance/fresh-review-v1.md)（首次 `REJECT`、3 blocking findings）→ 修補 → [`assurance/fresh-review-v2.md`](assurance/fresh-review-v2.md)（`ACCEPT`、0 blocking；reviewed commit `a983aba…`）；修補帳見 [`research/fresh-review-repair-ledger.json`](research/fresh-review-repair-ledger.json)。
4. **四條唯讀研究 lane**：
   - [`research/lanes/aes_equivalence/REPORT.md`](research/lanes/aes_equivalence/REPORT.md) — AES 1.0.0 功能承接 ECP／Native PEP／TQAEP；v2 衝突與 blocker。
   - [`research/lanes/ontology_lineage/REPORT.md`](research/lanes/ontology_lineage/REPORT.md) — V5.5「上德不德／無形 HARNESS／動力場／勢場」跨版本 crosswalk。
   - [`research/lanes/upper_contracts/REPORT.md`](research/lanes/upper_contracts/REPORT.md) — 五個上位契約 v3 的欄位、狀態機與拒斥矩陣。
   - [`research/lanes/redteam_antianchoring/REPORT.md`](research/lanes/redteam_antianchoring/REPORT.md) — RTA-01..13、AAT 判準、negative cases、anti-anchoring 建議。
5. **契約與 harness**：[`deliverables/contracts/sunf-hmgf-contract-v3.schema.json`](deliverables/contracts/sunf-hmgf-contract-v3.schema.json)（13 strict definitions／13 examples）、[`harness/sunf_gate.py`](harness/sunf_gate.py)、[`harness/test_sunf_gate.py`](harness/test_sunf_gate.py)、[`harness/sunf_verify.py`](harness/sunf_verify.py)。
6. **JIT 與證據**：[`research/jit-state.json`](research/jit-state.json)、[`research/evidence-ledger.json`](research/evidence-ledger.json)、[`assurance/sunf-verify.json`](assurance/sunf-verify.json)、[`bundle/bundle.json`](bundle/bundle.json)。
7. **本 SESSION 結案／移交**：[`CLOSEOUT.md`](CLOSEOUT.md)（完整結案、升格稽核、衛生整理）、[`HANDOFF.md`](HANDOFF.md)（新 SESSION 入口）、[`MANIFEST.json`](MANIFEST.json)（全部檔案 lifecycle 主清冊）。

## v3 三項核心修補

### 1. AES 全棧功能承接 ECP／TQAEP（取消第二 authority）

以**功能原意**而非字面名稱比對：本地 AES `1.0.0`／AMBP `2026.12.23-r14`（loop1 build）已把舊 `ONE ECP／Native PEP` 與 `ONE TQAEP` 的控制面／保證面功能吸收到同一個可執行控制權威：

| Legacy 功能角色 | v3 canonical 承接 | 證據邊界 |
|---|---|---|
| `ONE ECP／Native PEP` | **AES Execution Admission（AES-EAG）**：`orchestrator.activate/next/ticket/grant/verify-grant`、`RoundGuard.effect_begin/complete/unknown/reconcile`、FDE／Native Host／Provider effect boundary | AES 不執行業務 effect；舊名只可作 compatibility alias，不得建第二 grant／lease／ledger／issuer |
| `ONE TQAEP` | **AES Independent Assurance（AES-IAG）**：`stages_v1` RRR／ABAR／FSAR、`orchestrator.verify_accept(MISSION)`、`v1_audit.final_gate`、PA-ASES `assure.py` exact-set／rollback LKG | reviewer context ≠ maker；digest seal 不是密碼學簽章；local PASS 不是正式 qualification |
| 作用記錄／對帳 | AES `RoundGuard`：`mission_id/effect_id/attempt_id`；`UNKNOWN` 只對帳不重送；`NOT_APPLIED` 同 key／payload／scope 最多一次重試；`APPLIED` 須 actual readback | 現行 RoundGuard `effects` 表只為部分欄位；v3 readback-bound schema 是 additive CR，尚未全面實作 |
| 交付 LKG | PA-ASES `delivery_v1` 的 install／readback／InstallLKG rollback | 不是 SUNF 產品域 RuntimeLKG；production rollback 仍 `HOLD／NOT_RUN` |

硬邊界：**一個可執行控制與保證核心（AES）**；`ENGINEERING_BUILD` 與 `RUNTIME_EFFECT` 依 `scope_class` 分帳，grant／TTL／receipt／acceptance scope 不自動互推；任何 `HandoffEnvelope` 的 `authority_granted` 必為 `false`；舊 ECP／TQAEP 不再列為獨立 actor／owner 或第二 terminal writer。

### 2. V5.5「上德不德／無形 HARNESS／動力場／勢場」跨版本 lineage

`道德經&VNMCE_道德經解碼字典V5.5_藍圖.md` 與其討論中的詞彙不是消失，而是被後續文件拆解、升級與改名為工程詞族：

`上德不德／無形 HARNESS／動力場／勢場`
→ `RPDF／RPS／RPD／RPF／RPEP`
→ `VAGF／MGC／QSRF`
→ `Semantic Topology JIT／Dynamic Holarchy`
→ `MHC／Cell／Holon`

本位圖 §10.4 建 crosswalk，區分「上位中心法位反轉」與「局部安全功能保留」。`Harness` 一詞至少四個不同 scope，v3 強制 tag：`H-VNEH`（V5.5 無形治理概念）、`H-NATIVE-LOCAL`（局部 Native／Local 執行）、`H-ASSURANCE-DOUBLE`（雙重 CTFE 保證）、`H-AES-ENGINEERING`（本 repo deterministic 驗證腳本）；四者不得互相推導或冒充 Runtime 層。

### 3. Ontology-first／anti-anchoring clean-room 重寫

v3 一級法位改為 `L0 VNMCE invariants／Owner scope／effect boundary → L1 SUNDF/SUNMF/World/Capability → L2 RPDF×RPEP＋VAGF/MGC/QSRF → L3 MHC/Cell/Holon → L4 Semantic Topology JIT／Dynamic Holarchy → L5 AES Execution Admission／RoundGuard Effect → L6 AES-IAG／verify_accept／final_gate → L7 Immutable LKG`。

`Agent／Harness／Loop／ECP／TQAEP` 只可出現在 Appendix B legacy compatibility map、legacy adapter、history evidence；primary headings 與 schema definition/property names 不使用它們作中央 authority。安全功能保留，但規範名稱改變。

**AAT 執行邊界**：`AAT-01..10` 目前只是藍圖中的驗收定義與一般文件／標題／schema／legacy-alias 靜態檢查；**編號行為驗收 AAT-01..10 均未執行**，AAT-07 fresh-AI clean-room 生成與 AAT-08 migration adapter 尚無實作（`NOT_RUN`）。不得把定義存在寫成全部 AAT 已通過。

## 六層上位裁決（只解文件法位）

`SUNF-VNMCE V2.0-HMGF` ＞ `E12-CRE V2.0／E12-KAF＋CANONICAL PLAN` ＞ `12-EDD×HY-LTK×SUNF 全域藍圖` ＞ `12-EDD 12經統一工程解碼字典` ＞ `道德經第一思想領域：道的本體論 SWNF 工程解密轉譯` ＞ `HQMCF-QFC V7.0-MCF`

排序只解文件法位，不混同權威域：Owner 權力、AES 工程控制域、SUNF 目標 Runtime 域、資料權利仍是不同帳。

## 五個 v3 上位契約章

| 章 | 主題 | 核心裁決 |
|---|---|---|
| §4 | 責任邊界 | 一個 Runtime：SUNF；一個控制／保證核心：AES 1.0.0（功能承接 ECP／TQAEP）；一個 Registry：E12-KAF；一套 IR；legacy 名稱不得生成第二權威。 |
| §5 | Handoff | `HandoffEnvelope` v3 是 typed request／adapter：必帶 `aes_manifest_ref`、`ontology_version=GEN2_ONTOLOGY_V3`、scope/digest/version/TTL；`authority_granted=false`；未知欄位／grant 欄位即拒。 |
| §6 | Effect／Readback／Reconcile | `EffectIntent → EffectAttemptRecord → EffectReceipt`；guard `APPLIED` ≠ `APPLIED_VERIFIED`；`UNKNOWN` 只能 reconcile；`NOT_APPLIED` 一次重試；`APPLIED` 必讀 provider receipt／readback／observed digest；同鍵異 payload/scope → `QUARANTINE`。 |
| §7 | 執行准入與獨立保證 | AES-EAG 七項硬 AND；AES-IAG：RRR／ABAR／FSAR、reviewer context ≠ maker、非自審、exact-set、`verify_accept(MISSION)`、`final_gate`、PA assure；四軸不得平均抵銷；release 是所有必要 gate＋Owner ACK 的 AND。 |
| §8 | LKG／Revoke／STALE／Rollback | 不可變快照；rollback 前封 effect、記 ledger／history、對帳 UNKNOWN、隔離還原、重算 digest、readback、獨立 review；區分 PA InstallLKG 與尚未成立的 SUNF RuntimeLKG。 |

## 本地工具鏈與實際驗證

- **AES**：`1.0.0`／AMBP `2026.12.23-r14`／loop1 build（profile `aes-joint`）；`aes doctor` `ok=true`；AMBP bundle digest `4e0ae29859211e2defa45867e18bfd9ad203f78dac995849845e756d6dfbac9b`；`v1_live_bindings=PASS`（結構／版本讀回，不是 host attestation）。
- **CKRS**：`0.7.0`；plugin tree SHA-256 `266f35a8d579ba48bb667f7e7101d6f627ef1852d0e895259edb031995924f7b`。
- **CKRS 研究流程**：brief → scope（`research/scope.json` `RESOLVED`；initial brief 保留 `NEEDS_SCOPE`，見 `research/brief-scope-resolution.json`）→ outcome contract → `jit-init` O0–O8；O4 登錄真實 gap → 動態 O1b／O3b → O4 recheck；O5 evidence ledger 保留 8 claims，全低於 CKRS `VERIFIED`；fresh-context reviewer v1 `REJECT` 觸發 O6；修正後 `jit-status` 為 `COMPLETE`、`triggered=true`、`required_missing=[]`。
- **來源 manifest**：26 entries（7 authority＋9 lineage＋10 AES tool evidence）逐筆重算 bytes／lines／SHA-256；路徑以 `@WORKSPACE@`／`@AES_WORKSPACE@` token 化，本地由 verifier 解析（可用 `SUNF_WORKSPACE_ROOT`／`AES_WORKSPACE_ROOT` 覆寫）。所有引文為短引用／locator；未把原始全文礦納入 repo。
- **Strict schema**：v3 有 13 definitions、13 examples，全部 `schema_version const 3`；custom subset validator 修正 JSON-type-strict boolean const/enum（拒 `0/1` 冒充 `false/true`），`validate_handoff` 拒未知欄位。
- **Harness 實跑**：`harness/test_sunf_gate.py` **103 tests 全部通過**（結構與負向案例，不是產品測試）；`harness/sunf_verify.py` 全部 checks `ok=true`（claim scope `TEST_ENV_ONLY`、`host_authenticity_verified=false`、`formal_qualification=false`）。
- **Bundle**：六成員（`bundle.json`＋4 PACK＋`dag.tsv`），members／content digest／bundle digest／canonical blueprint SHA 檢查通過；`dag.tsv` 16 WP 無環，含 `ontology_phase`。
- **Report audit**：CKRS strict coverage `ok=true`，missing dimensions `[]`；結構／grep 覆蓋不等於語義真值或全文逐句閱讀。
- **Secret scan**：公開前 pattern scan 0 findings（僅 pattern-based，不能絕對證明）。
- **Fresh review**：v1 `REJECT`（B-01 JIT／verify 狀態、B-02 AAT 過度宣稱、B-03 交付物缺失）；Main 逐項修補後，fresh-context reviewer v2 獨立重跑 103 tests、`sunf_verify.py` 與 CKRS `jit-status`，回傳 **`ACCEPT`、0 blocking**（B-01/B-02/B-03 全部 PASS）。Review context separation 僅為 process separation，不是密碼學簽章／host attestation／J5。

### Fresh-review v2 非阻斷註記（依 reviewer 原文，不修改已審 hash）

1. **NB-01（editorial chronology）**：藍圖 §12.1 將 fresh-review v2 寫在 O7/O8 之前；實際 persisted event 是 O6/O7/O8 先 DONE，v2 為後續複核。JIT 狀態與證據正確，列為下次編輯文字修正，不動已受審藍圖 hash。
2. **NB-02（readback scope）**：repo 內 `assurance/github/remote-readback.json` 證明的是內容 commit；後續 metadata commit 以此模式記錄，最終 commit readback 已於結案時歸位到 `assurance/github/final-readback.json`（pre-hygiene 版本保存於 `assurance/github/final-readback-pre-hygiene.json`）。
3. **NB-03（ignored cache）**：`harness/__pycache__/*.pyc` 為未追蹤／被忽略的本機快取，從未進入 Git；交付前清除。
4. **NB-04（event-time digests）**：`research/jit-state.json.artifacts[]` 是 CKRS 事件時 SHA，不是 current-file digest map；current manifest／bundle 才是現行 digest 權威。
5. **NB-05（prospective wording）**：部分 WorkPackage future exit criteria 使用「passes AAT」現在式；其為前瞻退出條件，本輪 AAT 行為驗收仍 `NOT_RUN`，不得誤讀為已通過。

## 重跑（於本目錄）

```powershell
python -B -m unittest discover -s harness -p "test_*.py" -v
python -B harness/build_bundle.py
python -B harness/sunf_verify.py
python -B harness/secret_scan.py
```

`sunf_verify.py` 預設以 `..` 解析 `@WORKSPACE@`、以 `..\AES_Workspace` 解析 `@AES_WORKSPACE@`；外部 AI／工程團隊若只讀 repo、沒有本地 AES workspace，source-manifest 重算需先提供同名來源，不能把缺來源當成 PASS，也不能把 repo 的 local receipts 當成產品 qualification。

**結案後外部 drift 警告**：本 SESSION 驗證收據綁定於 `research/source-manifest.json` 的來源快照。結案後並行的 `AES_Workspace/AES/README.md` 已被外部流程更新（52→99 行）；因此在未還原來源快照或未另開新一輪重驗前，直接重跑 `sunf_verify.py` 會在 `source_manifest_recompute` 報 drift。詳見 [`assurance/source-snapshot-drift.json`](assurance/source-snapshot-drift.json) 與 [`HANDOFF.md`](HANDOFF.md)；不得默默改寫 manifest 冒充原收據。

CKRS（plugin 路徑依本機安裝為準）：

```powershell
python -B <ckrs-plugin>/scripts/ckrs.py jit-status --state-file research/jit-state.json
python -B <ckrs-plugin>/scripts/ckrs.py report-audit --report research/research-report.md --brief-file research/brief.json --source-root "<workspace>/source/HY-LTK" --strict-coverage --out research/report-audit.json
```

## 目錄

- `control/`：GoalCard、PlanRevision、`TASKS.md`、`task-completions.json`、promotion／hygiene／closeout ledgers。
- `research/`：brief、scope、registry、source/session manifests、lineage、JIT state、searches、四條 lanes、research report、evidence ledger、repair／path-normalization ledgers；CLI-emitted duplicate brief 已歸位 `inputs/`。
- `deliverables/`：主藍圖、`sections_v3/` 章節來源、schema v3、examples、evaluation arms、資料狀態；v2 baseline `sunf-hmgf-contract-v1.schema.json` 僅存 `contracts/legacy/`，非現行契約。
- `bundle/`：六成員 strict bundle（`bundle.json`、四 PACK、`dag.tsv`）。
- `harness/`：gate、103-test suite、bundle builder、verifier、secret scan。
- `assurance/`：toolchain receipts、`sunf-verify.json`、`secret-scan.json`、fresh-review 檔案、GitHub remote readback／relocation receipts；lifecycle 見 `assurance/README.md`。
- `evidence/`：命令 stdout、unit tests、JIT events、bundle build receipts；current vs historical 見 `evidence/LIFECYCLE.md`。

## 不可誤讀的限制

1. **SUNF 產品 Runtime 尚未建立**：`SUNF-VNMCE V2.0-HMGF_Workspace` 仍 0 檔；沒有 SUNF product effect provider／readback／RuntimeLKG。AES fullstack 是控制與保證功能承接，不是 SUNF Runtime 本體，也不自己執行業務 effect。
2. **AES 實作邊界**：RoundGuard 現行 `effects` 表是部分欄位；v3 所需的 grant／lease／idempotency／payload／scope digest／readback triple 是 additive migration，未實作前不得稱完整 actual readback 已由 AES Runtime 自動強制。
3. **審查與簽章邊界**：AES review／acceptance 是 canonical digest 封存與 context 分離，**不是密碼學簽章**；principal registry、COI、external trust anchor 尚缺。Fresh-context review 分離亦非密碼學簽章、host attestation 或 J5。
4. **LKG 分型**：PA `delivery_v1` 提供 local install／readback／InstallLKG rollback；不是 SUNF RuntimeLKG 或 production rollback。RuntimeLKG snapshot／effect-ledger checkpoint／restore drill 仍 `HOLD／NOT_RUN`。
5. **V5.5 邊界**：crosswalk 是工程 lineage 承接，不證明 V5.5 的宗教／哲學義理、版本權利、物理、歷史或意識主張；不得外推為新定理或量子實機。
6. **評測全部未跑**：A0–A4／B0–B4 全部 `NOT_RUN`；無 improve percentage、成本節省、成功率或飛輪淨收益。HY-LTK 44 tests、HQMCF 101 tests／Lean／遠端 CI、SUNF 產品 Runtime 演練均未在本輪執行。
7. **AAT 邊界**：只有 AAT-01..10 定義存在與文件／標題／schema 靜態檢查；AAT-07 fresh-AI 生成、AAT-08 migration adapter 及其他編號行為驗收均 `NOT_RUN`。
8. **Owner／Release**：Owner ACK、K0、Frozen Oracle、11+1 名冊未凍結；任何 local unit／schema／digest PASS 都不是 formal qualification、J5、host attestation 或 production release。

## 公開 repo 衛生

- 不含憑證、private key、`API KEY` 檔案、原始全文礦、資料庫內容、HY workspace 全文或 `.pem`；只含非敏感研究、schema、程式、短引文／locator 與收據。
- 本地絕對根路徑已以 `@WORKSPACE@`／`@AES_WORKSPACE@`／`@AGENT_WORKSPACE@` 正規化（紀錄於 [`research/path-normalization-ledger.json`](research/path-normalization-ledger.json) 與 [`assurance/fresh-review-normalization-v1.json`](assurance/fresh-review-normalization-v1.json)）；token 的解析只在本機 verifier 發生。
- GitHub repo 名稱：`shw097-team/E12-SUNF-VNMCE`；指定名稱「E12 & SUNF-VNMCE」因含 `&`／空白而依 GitHub 規則合法化。先前誤建的 `E12-SUNF-VNMCE-V3` 已刪除，v2 舊遠端 HEAD `037136cfd468585922d3a44470348b4e28ce5d23` 保存為 `v2-archive-20261224` 分支；relocation 證據見 [`assurance/github/repo-relocation.json`](assurance/github/repo-relocation.json)。
- `assurance/fresh-review-v1.md`、`assurance/fresh-review-v2.md` 為當時審查的忠實歷史檔案，內文若提及 `E12-SUNF-VNMCE-V3` 係臨時位置；後續 repo 更正不改寫 reviewer 原文，另由 `repo-relocation.json` 記錄。
- 結案衛生已移除空目錄 `tmp/` 與 `deliverables/exports/`、將 legacy schema／重複 brief 歸位，並產出 `MANIFEST.json`、`CLOSEOUT.md`、`HANDOFF.md`；動作與前後 hash 見 [`control/hygiene-ledger.json`](control/hygiene-ledger.json)。

