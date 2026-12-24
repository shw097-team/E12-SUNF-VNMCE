# SUNF-VNMCE V2.0-HMGF 工程整合藍圖 v3 研究報告

**Goal**：`G-SUNF-HMGF-BLUEPRINT-V3-20261224`｜**Plan**：`P-SUNF-HMGF-BLUEPRINT-V3-R1`｜**日期**：2026-12-24（Asia/Taipei）  
**工具鏈**：本地 AES `1.0.0`／AMBP `2026.12.23-r14`（loop1；bundle `4e0ae298…`）＋本地 CKRS `0.7.0`（tree `266f35a8…`）；doctor `ok=true`、v1 live bindings `PASS`。  
**狀態**：研究 `COMPLETE（LIMITED）`；架構 `RECOMMENDED`；工程方案 `CANDIDATE`；正式產品 `HOLD`；正式發布 `FAIL-CLOSED`；本機收據 `TEST_ENV_ONLY`。

## Functions 核心功能裁決

1. **AES 功能承接舊 ECP／TQAEP，取消第二 authority**：按功能原意不是名稱，AES `orchestrator.activate/next/ticket/grant/verify-grant/event/result/verify_accept`、`RoundGuard.effect_begin/complete/unknown/reconcile`、`stages_v1` RRR/ABAR/FSAR、`v1_audit.final_gate`、PA-ASES `assure.py`、`delivery_v1` 已承接作用准入、租約／fence、effect 狀態、UNKNOWN 對帳、一次 NOT_APPLIED 重試、非自審獨立審查、exact-set、唯一 Mission terminal、install readback／InstallLKG rollback。v3 以 **AES-EAG（Execution Admission Gate）** 與 **AES-IAG（Independent Assurance Gate）** 命名，舊 `ONE ECP／Native PEP`、`ONE TQAEP` 僅列 compatibility alias，不再另立第二 grant／effect ledger／acceptance writer。
2. **單一控制權威、兩個 scope class**：AES 控制權威下區分 `ENGINEERING_BUILD` 與 `RUNTIME_EFFECT`，各自 grant、TTL、evidence、acceptance scope 不互推；AES 不自己執行業務 effect，Native Host／FDE／Provider 才提供實際作用與 readback。AES engineering acceptance 不能自動成為 SUNF 產品 qualification；需同核心 AES-IAG 以 domain scope 與 actual readback 另結。
3. **V5.5 詞彙譜系已被承接、升級、延伸到不同詞族**：`上德不德／無形 HARNESS／動力場／勢場` 在 V5.5 藍圖與討論中出現；四份後續文件並無字面「上德不德」，功能已轉成 `RPDF／RPS／RPD／RPF＋RPEP`、`VAGF／MGC／QSRF`、`Semantic Topology JIT`、`Dynamic Holarchy`、`MHC／Holon`。承接不是直線同義，而是「上位中心法位反轉、局部安全功能保留」；`Harness` 必須 scope-tag：H-VNEH（無形治理概念）、H-NATIVE-LOCAL（局部 runtime）、H-ASSURANCE-DOUBLE（雙重編譯／審查）、H-AES-ENGINEERING（本 repo 驗證腳本）。
4. **Anti-anchoring clean-room 本體**：v2 仍以 Agent／Harness／Loop 作 primary 標題、模型與 schema，會讓後續 AI 以舊詞重建中央控制。v3 primary ontology 改為 `L0 VNMCE 不變量 → MHC/Cell/Holon → RPDF×RPEP → VAGF/MGC/QSRF → Semantic Topology JIT → NativeEffectBoundary/RoundGuard → AES-IAG/PA assure → LKG`；Agent 只作 RoleProjection，Harness／Loop 只作 Appendix B／adapter／history。功能保留但本體改名，並加入 AAT-01..10 與 legacy alias gate。
5. **五個上位契約 v3**：§4 責任邊界、§5 Handoff（`aes_manifest_ref`、`ontology_version=GEN2_ONTOLOGY_V3`、`authority_granted=false`、records、scope/digest）、§6 AES RoundGuard Effect/Readback（mission/effect/attempt、UNKNOWN 封鎖、NOT_APPLIED 一次重試、APPLIED readback triple）、§7 AES-EAG/AES-IAG（verify-grant、RRR/ABAR/FSAR、verify_accept、final_gate、PA exact-set）、§8 LKG（InstallLKG 與 RuntimeLKG 分型、AES/PA release pin/delivery manifest/readback/rollback/effect ledger/history）。schema v3 有 13 definitions、13 examples（全部 `schema_version const 3`）；harness 103 tests（含 JSON-type-strict boolean、unknown field 與 AuthorityBinding v3 負向測試）。
6. **不可越界**：不另建第二排程器、第二 Registry、第二 Runtime、第二 IR、第二 ECP／TQAEP 服務；不以 legacy word 作 primary schema／gate／issuer；不把 local tests、schema PASS、digest seal 或文件完成度升格為 Owner ACK、J5、host attestation 或 production release。

## Evidence 證據

- **本地 AES 工具與收據**：`assurance/toolchain/aes-doctor.stdout.json` 實跑 `ok=true`（AMBP bundle `4e0ae29859211e2defa45867e18bfd9ad203f78dac995849845e756d6dfbac9b`，CKRS tree `266f35a8…`，v1 live bindings `PASS`）；`AES/README.md:1-12`、`AES/RELEASE-v1.0.0.md:1-12` 載明 AES 1.0.0／AMBP r14 loop1 本地全棧。
- **AES 控制／保證程式定位**：`AES/src/aes/orchestrator.py:3-5,597-690,1048-1309`（不執行業務 effect；verify-grant；唯一 Mission ACCEPTED writer）；`AES/src/aes/round_guard.py:438-529`（effect begin/complete/unknown/reconcile、UNKNOWN blocks reconcile、NOT_APPLIED 一次重試）；`AES/src/aes/stages_v1.py:47-110,139-201`（RRR/ABAR/FSAR、非自審、read-only/no-repair/no-terminal）；`AES/src/aes/v1_audit.py:988-1083`（final_gate：summary／13 audits／checker negative／FSAR receipt 的 ok、binding、digest 檢查，失敗即 `FAIL_CLOSED`）；`AES/AMBP/openspec/changes/build-aes/specs/aes/spec.md:26,98,104,323,353,359`；`AES-PA-ASES/src/pa_ases/assure.py:23-60`。
- **V5.5 詞彙 origin**：`道德經&VNMCE_道德經解碼字典V5.5_藍圖.md:33510-33589,33836-33837,41544`（上德不德；Agent Dynamics 取代 Harness 主體控制採納、取代全部功能責任不採納；Syntergic Field 取代外加型 Harness 主要控制法位）；`...V5.5_討論.md:22207,22629,23000-23001`。
- **承接文件**：`E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:6795,7852,7909,8063,8365,8694`；`E12_SWOF升級／算法函數代碼_蒸餾_討論.md:280,301,450-472,746-748,3044-3045`；`12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:7607,8658-8678,8721,8765,8892,9173-9193`；`12-EDD × HY-LTK × SUNF-VNMCE_討論.md:817,1182,2222`。
- **四條子代理 lane**：`research/lanes/aes_equivalence/REPORT.md`（17 項 v2 衝突、功能等價矩陣）；`research/lanes/ontology_lineage/REPORT.md`（16 列 crosswalk、58 locators）；`research/lanes/upper_contracts/REPORT.md`（五契約 v3 欄位／狀態機／拒斥矩陣）；`research/lanes/redteam_antianchoring/REPORT.md`（RTA-01..13、32 acceptance tests、28 negative cases）。
- **HY-LTK 邊界**：`HY-LTK_藍圖_2026-12-14_rc2.md:7,10,136,369,388-389,431-432,863`（FAIL-CLOSED、非派工／不訓練／不授權、shape-only／MISSING）；`HY-LTK_藍圖_2026-12-14_rc1.md:129`（非第二權威 DB、本地候選）；`HY-LTK_華嚴_討論.md:1402,15767`（全文掃描非逐句專家審查；研究規劃未入正式藍圖）。
- **本輪可重算收據**：`research/source-manifest.json`（7 authority sources＋9 lineage sources＋10 AES tool evidence；路徑以 `@WORKSPACE@`／`@AES_WORKSPACE@` token 表示，bytes/lines/SHA-256 重算）；`research/session-inventory.json`；`research/jit-state.json`；`research/report-audit.json`；`deliverables/contracts/sunf-hmgf-contract-v3.schema.json`；`evidence/unit-tests.txt`（103 tests）；`assurance/sunf-verify.json`；`bundle/bundle.json` 與六成員 bundle。

## Limitations 限制

1. **SUNF 產品域 Runtime 尚未建立**：`SUNF-VNMCE V2.0-HMGF_Workspace` 仍 0 檔；無 SUNF product effect provider／readback／RuntimeLKG。AES fullstack 的實作是控制與保證功能承接，不是 SUNF Runtime 本體。
2. **AES 仍有實作邊界**：現行 RoundGuard `effects` 表只為部分欄位；v3 EffectIntent/EffectReceipt 所需的 full grant/lease/idempotency/payload/scope digest 與 readback triple 是 additive schema CR，未實作完成。AES review／acceptance 為 canonical digest 封存與 context 分離，不是密碼學簽章；principal registry／COI／trust anchor 尚未完成。
3. **LKG 分型**：PA `delivery_v1` 提供 local install／readback／InstallLKG rollback／reinstall；它不是 SUNF RuntimeLKG，亦不等於 production rollback；RuntimeLKG snapshot／effective ledger checkpoint／restore drill 仍 `HOLD／NOT_RUN`。
4. **V5.5 lineage 邊界**：`上德不德／無形 HARNESS／動力場／勢場` 已用 crosswalk 承接為概念 origin，但 V5.5 原典的宗教／哲學義理、版本權利、與物理或歷史主張仍不得外推；「非物理、非唯一歷史」邊界保留。
5. **Harness 詞族與 MHC 分型**：Harness 四個 scope 已 scope-tag，但舊文件尚未全部分型；V5.5 七欄 Cell 與 SUNF 十欄 MHC 尚未一對一映射，列 `CR-BP-15／16`。
6. **評測與 Owner 邊界**：A0–A4／B0–B4 全部 `NOT_RUN`；無 improve percentage、成本節省、成功率或飛輪淨收益。Owner ACK／K0／Frozen Oracle／11+1 名冊未凍結；所有 local 收據 `TEST_ENV_ONLY`、`host_authenticity_verified=false`。
7. **不可誇稱**：不得把 AES 功能承接說成正式產品 qualification／J5／host attestation／production release；不得把 schema／unittest／digest／文件完成度當作實機效果、密碼學簽章或 Owner 核准；不得把 legacy ECP/TQAEP 名稱重建為第二 authority；不得宣稱 AAT 已在 SUNF 產品 Runtime 執行。
8. **Anti-anchoring 驗收邊界**：v3 僅驗證 AAT-01..10 的定義存在與文件／標題／schema 靜態結構；編號行為驗收 AAT-01..10 均 `NOT_RUN`，其中 AAT-07 fresh-AI clean-room 生成與 AAT-08 migration adapter 尚未實作；不得稱 AAT 全數通過。

## 結論

v3 已把使用者前幾輪指出的三項缺口正式納入藍圖：**AES 全棧功能承接舊 ECP／TQAEP；V5.5 上德不德／無形 HARNESS／動力場／勢場的跨版本詞彙 crosswalk；以及 clean-room ontology-first 反錨定重寫**。這一版可作為後續 AES-EAG/AES-IAG domain adapter、RUNTIME_EFFECT scope class、readback schema 與 SUNF 域 Lab 的單一施工基線；AES 既有本地控制／保證收據只支撐功能與結構，不支撐正式產品資格。
