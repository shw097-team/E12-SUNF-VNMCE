## 4. 上位契約 I｜責任邊界、AES 功能承接與唯一權威矩陣

### 4.1 v3 裁決：AES 功能承接不是名稱替代，而是取消第二套權威

本地 AES `1.0.0`／AMBP `2026.12.23-r14`（loop1 build）已把舊 `ECP／Native PEP` 與 `TQAEP` 的**功能原意**吸收到同一套可執行控制與保證核心；功能分散在 **AES orchestrator／RoundGuard／stages_v1／v1_audit＋PA-ASES assure/delivery＋Native Host/FDE 作用邊界**，不是單一 Python 模組，也不是 AES 自己執行業務作用。所有這些功能仍屬同一個 AES 控制權威，依 `scope_class=ENGINEERING_BUILD|RUNTIME_EFFECT` 分帳：grant、TTL、receipt、acceptance scope 不可互推，但不建立第二 ECP/TQAEP。

- **execution admission／effect 功能**：`orchestrator` 是 activation、grant、lease、ticket、event、result、acceptance 的唯一狀態 writer；`verify-grant` 在每次執行前依 current plan、subject、scope、lease、fence、grant 新鮮驗證；`round_guard` 的 `effect_begin／complete／unknown／reconcile` 實作 effect ledger、`UNKNOWN` 封鎖、`NOT_APPLIED` 恰一次重試；FDE／Native Host 才是實際業務作用邊界。這在功能上已承接 ECP＋Native PEP。
- **independent assurance／acceptance 功能**：`stages_v1` 實作 RRR／ABAR／FSAR 分離審查，要求 reviewer context ≠ maker context、read-only、不得修補、不得持有 terminal；`orchestrator.verify_accept` 是唯一 Mission ACCEPTED writer；`v1_audit.final_gate` 綁定 subject／plan／oracle／fresh review／完整 ledger；PA-ASES `assure.py` 執行 exact-set、oracle、runner 與 independent verdict。這在功能上已承接 TQAEP。
- **LKG／rollback 功能**：PA-ASES `delivery_v1` 與 AES release pin／delivery manifest／證據流程完成 local install→readback→LKG rollback→reinstall；SUNF 產品域快照若存在，只是綁同 digest 的域投影，不是第二 LKG 權威。

因此本版**不再把 `ONE ECP／Native PEP`、`ONE TQAEP` 寫成與 AES 並列的第二套 authority**。它們只保留為 legacy functional aliases；凡在 v3 中出現，必經 Appendix B 的 legacy→native 投影，且不得生成 grant、terminal acceptance 或第二作用管線。

### 4.2 責任邊界圖（責任／資料流，不是隱含授權）

```text
Owner / GENIE：意圖、範圍、預算、權利、K0、Frozen Oracle、最終升格
        │
        ▼
AES 1.0.0 / AMBP r14（唯一可執行控制與保證核心）
  ├─ Goal/Plan/Activation → DispatchTicket → ExecutionGrant/LaneLease(fence) → verify-grant
  ├─ orchestrator / RoundGuard：effect_id 穩定、attempt_id 分離、UNKNOWN reconcile
  ├─ RRR → ABAR → FSAR 獨立審查（reviewer ≠ maker；不得修補／terminal）
  ├─ orchestrator.verify_accept(MISSION)（唯一 Mission terminal）
  ├─ v1_audit.final_gate / PA-ASES assure exact-set / delivery LKG rollback
  └─ audit、secret scan、manifest、install-readback、release pin

AES-CKRS：研究與證據服務 → EvidenceClaim／反證 → ResearchReport
12-EDD／E12-CTFE／E12-KAF：候選解碼／IR0–IR4／AFC → 單一 Registry／血緣
PA-ASES：六 payload bundle／OpenSpec／施工計畫
FDE／Native Host：在有效 ExecutionGrant/Lease 下為唯一實際施工／作用邊界
        │
        │ typed adapter / AESIntegrationEvidenceManifest / HandoffEnvelope
        ▼
SUNF-VNMCE V2.0-HMGF（唯一產品域 Runtime 語義與目標架構）
  L0 VNMCE 不變量 → L1 SUNDF/SUNMF → L2 RPDF×RPEP → VAGF/MGC/QSRF
  → L3 MHC/Cell/Holon/TY-UFP/HJ-CTEP → L4 Semantic Topology JIT
  → actual effect/readback/reconcile → L6 獨立保證 → L7 受治理演化
```

### 4.3 唯一權威矩陣（v3 去重版）

| 角色／功能 | 唯一主要權威／定位 | 可產出／可做 | 明確不可做 |
|---|---|---|---|
| **Owner／GENIE** | 人類決策、K0、Frozen Oracle、權利、預算、最終升格 | 核准、版本升格、Owner ACK、release | 不能被 AI 自評、CI 綠燈或 local harness 取代。 |
| **AES 1.0.0／AMBP r14** | 唯一可執行控制與保證核心 | activation、grant、lease、ticket、effect ledger、reconcile、RRR/ABAR/FSAR、verify_accept、final_gate、LKG／交付收據 | 不執行使用者業務 effect；不冒充 Owner；不建立第二套 ECP/TQAEP。 |
| **FDE／Native Host** | 受權實際施工與作用邊界 | 在有效 grant/lease/fence/scope 下執行、回報 native event、測試、readback、rollback | 不得繞過 verify-grant、自簽 acceptance、偽造 host readback。 |
| **AES-CKRS** | 唯一研究／證據服務 | ResearchBrief、JIT DAG、EvidenceClaim、反證、report audit、manifest | 不授予作用權、不升格 ACTIVE。 |
| **12-EDD／E12-CTFE** | 單一領域語義／能力編譯核心 | 11+1 Profile、D0–D7、一套 IR0–IR4、AFC 候選、Navigator 候選 | 不建第二 compiler／IR／Runtime；候選不直接作用。 |
| **E12-KAF** | 唯一知識與工程資產 Registry | 單一 envelope、五 facet 視圖、typed lineage、append-only、stale／revoke | 不簽發權限或資格，不成為第二研究／控制權威。 |
| **PA-ASES** | Blueprint Compiler／Assure／Delivery 實作 | 六 payload bundle、exact-set／oracle／runner、install/readback/LKG rollback、manifest | 不取代 AES grant/verify_accept，不獨立放行效果。 |
| **SUNF-VNMCE V2.0-HMGF** | 唯一產品域 Runtime 語義／正式狀態責任域 | MHC/Cell/Holon 域狀態、RPDF×RPEP、Semantic Topology JIT、效果提供者、域 LKG 投影 | 不另立第二 ECP/TQAEP；不繞過 AES 功能；自動生成域的一級本體不得使用 legacy 角色名。 |
| **Execution admission function（legacy ECP／Native PEP）** | **功能名稱，不是第二 authority** | 由 AES `orchestrator`＋`verify-grant`＋`RoundGuard`＋FDE/Native Host 接合實現 | 不得另建 service／grant／lease；不得成為 second admission gate。 |
| **Independent assurance function（legacy TQAEP）** | **功能名稱，不是第二 authority** | 由 AES `stages_v1` RRR/ABAR/FSAR＋`orchestrator.verify_accept`＋`v1_audit.final_gate`＋PA `assure.py` 實現 | 不得另建 TQAEP signer／terminal writer；不得作者自簽或繞過 FSAR。 |
| **LKG（不是行為者）** | Owner／AES release 權威控制的不可變 accepted snapshot／rollback 目標 | AES release pin、delivery manifest、install-readback、rollback receipt；SUNF 域投影 | 不成為自主 agent；不能被 RSI／forger 改寫。 |

### 4.4 兩個語義域、一個可執行控制與保證核心

| 維度 | AES 可執行功能核心 | SUNF 題域語義與目標 Runtime |
|---|---|---|
| 核心責任 | Goal/Plan/Activation／Grant/Lease／Effect/Reconcile／Review/Acceptance／LKG | MHC/Cell/Holon、RPDF×RPEP、VAGF/MGC/QSRF、SUNDF/SUNMF、Semantic Topology JIT |
| 權威實現 | AES 1.0.0／AMBP r14 canonical code與 receipts | 目標產品域狀態與 effect provider；**調用同一 AES canonical functions** |
| execution permission | `ExecutionGrant`＋`verify-grant`＋`LaneLease/fencing` | 若需域 lease，只作同 digest 的 typed projection；不得自行核發 |
| effect ledger | `RoundGuard` effect_id／attempt_id／UNKNOWN reconcile；FDE/Native Host actual effect | 域 real effect/readback 必須回寫同一 effect_id／evidence_ref；不得另造成功表 |
| independent acceptance | RRR/ABAR/FSAR＋`verify_accept`＋`final_gate`＋PA exact-set | 域驗收只可引用同一 acceptance digest；legacy TQAEP 名僅作 alias |
| LKG | AES release pin／delivery manifest／install-readback／rollback | 域 snapshot 為同一 LKG digest 的投影；不得擁有第二回滾權 |

**硬邊界**：AES 與 SUNF 是「可執行控制／保證核心」與「域語義／目標 Runtime」的兩域，不得被舊詞 `ECP/TQAEP` 重新拆回兩套 authority。任何未來 SUNF 實作，其控制／效果／驗收介面都應以 AES canonical IDs、grant、effect ledger、review/acceptance receipts 為準；若無法綁定，狀態為 `BLOCKED_ADAPTER`，不得新建平行核心。

**Scope class 硬規則**：同一個 AES 控制權威下，`ENGINEERING_BUILD`（FDE 施工／write scope／工程交付）與 `RUNTIME_EFFECT`（SUNF 域作用／Provider readback／產品效果）分帳、分 grant、分 TTL、分 evidence、分 acceptance scope；工程 grant／FSAR PASS **不得自動推導** `RUNTIME_EFFECT` grant 或產品 qualification。需要使用時，同一 AES authority 以 `scope_class=RUNTIME_EFFECT` 另簽 grant／effect admission，並綁 domain adapter、actual readback 與獨立 acceptance。

### 4.5 舊 ECP／TQAEP → AES v1.0.0 功能等價矩陣

| 舊功能原意 | AES／PA-ASES 對應實作 | 直接證據定位 | v3 命名／邊界 |
|---|---|---|---|
| 作用准入、先驗授權 | `orchestrator.activate/next`、`issue_grant`、`verify_grant`；ticket/lease/fencing/mission scope | `AES/src/aes/orchestrator.py:111-260,367-595,597-690`；`AMBP/.../spec.md:26,50,98,353,359` | `AES Execution Admission`；舊 ECP/Native PEP 僅 alias |
| effect intent/ledger、UNKNOWN、一次重試 | `RoundGuard.effect_begin/complete/unknown/reconcile/status`；`effects` table；`IN_FLIGHT/APPLIED/UNKNOWN` | `AES/src/aes/round_guard.py:438-529`；`spec.md:26,50,359` | `AES RoundGuard Effect Ledger`；不另建效果帳 |
| 執行前 freshness、scope、fence、grant | `verify_grant`；grant 與 lane lease expiry／fence／scope；`record_event`/`record_result` 要求有效 grant | `orchestrator.py:597-690,735-909`；`spec.md:359` | `AES Grant Verification Receipt` |
| 獨立審查、非自審 | `stages_v1` RRR/ABAR/FSAR；reviewer context ≠ maker context；read-only/no-repair/no-terminal | `AES/src/aes/stages_v1.py:47-110,139-201`；`spec.md:323,353` | `AES Layer Review`（RRR/ABAR/FSAR）；舊 TQAEP 僅 alias |
| Mission 唯一終態 | `orchestrator.verify_accept(MISSION)`；full scope／oracle／fresh review／ledger／binding 全綁 | `orchestrator.py:1048-1309`；`AES/src/aes/v1_audit.py:988-1083`；`spec.md:323,353` | `AES Mission Acceptance`；不由 ECP 或 legacy TQAEP 寫 terminal |
| exact-set、oracle、runner 完整性 | PA-ASES `assure.py` readiness／exact-set／foreign／runner／subject digest | `AES-PA-ASES/src/pa_ases/assure.py:23-60` | `PA-ASES Exact-Set Assurance` |
| LKG／install／rollback | PA-ASES delivery：build／install／readback／LKG rollback／reinstall；AES release pin／manifest | `AES/README.md`、`AES/RELEASE-v1.0.0.md`、`AES/HANDOFF.md` 所載 `evidence/v1/delivery/` | `AES/PA LKG Rollback`；SUNF 域只作 digest 投影 |

**v3 硬規則**：任何 schema、DAG、CLI、review checklist、AI prompt 若把 legacy ECP/TQAEP 當成 primary authority，或新增第二 grant／lease／effect／acceptance writer，皆判 `DUPLICATE_AUTHORITY` 並 `FAIL_CLOSED`。

### 4.6 五個不可跨越的邊界（更新）

1. **Owner 最終權不可代理**：AI、CI、schema、unit tests、AES doctor 或 local readback 都不等於 Owner ACK。
2. **AES 功能核心不得被 legacy 名稱複製**：ECP/TQAEP 是功能角色歷史名，不是第二 authority；`verify_accept`、FSAR、RoundGuard、PA exact-set 是唯一 canonical implementation。
3. **E12-KAF 單一 Registry**：五 facet 共用 envelope；衍生物可重建，不存為真相。
4. **SUNF 目標域與下位 Profile 不越權**：MHC/Holon 域使用 AES canonical functions；HY-LTK/HQMCF/12-EDD 只供候選與從屬 Profile，不得建第二 Runtime／Kernel／IR。
5. **local 不等於 release**：本輪 `TEST_ENV_ONLY`；`host_authenticity_verified=false`；正式 qualification、J5、production release 全部 `HOLD／FAIL-CLOSED`。

