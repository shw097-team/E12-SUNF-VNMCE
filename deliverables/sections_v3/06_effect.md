## 6. 上位契約 III｜Effect / Readback / Reconcile（AES RoundGuard canonical）

### 6.1 核心物件與 v3 欄位

舊 ECP/Native PEP 的 effect 意圖／作用邊界／未知效果對帳功能，已由 AES `orchestrator`＋`RoundGuard` 承接。v3 不再以第二個 `EffectAuthority` 命名，而是把 AES effect ledger 作為唯一 canonical effect state，SUNF 域只持有綁同 digest 的投影。

**EffectIntent（作用前先持久化；對應 AES `effect_begin`）**：

`schema_version=3`、`kind=EffectIntent`、`mission_id`、`effect_id`（穩定，不含易變 plan/lane/attempt）、`attempt_id`（每次嘗試獨立，與 effect_id 分離）、`idempotency_key`、`handoff_ref`、`aes_manifest_ref`、`grant_ref`、`lease_ref`、`fencing_token`、`receiver_id`、`payload_digest`、`scope_digest`、`requested_effect`、`scope {scope_id, targets[], may_effect}`、`attempt ∈ {1,2}`、`created_at`。

**EffectReceipt（對應 AES `effect_complete / effect_unknown / effect_reconcile`）**：

`schema_version=3`、`kind=EffectReceipt`、`mission_id`、`effect_id`、`attempt_id`、`idempotency_key`、`intent_ref`、`aes_effect_ref`、`grant_ref`、`receiver_id`、`payload_digest`、`scope_digest`、`provider_receipt_ref`、`observed_outcome ∈ {APPLIED, NOT_APPLIED, UNKNOWN}`、`observed_digest`、`readback_ref`、`readback_digest`、`readback_observed_at`、`reconcile_evidence_ref`、`reconciled_at`。

> **邊界**：`aes_effect_ref`／`mission_id`／`attempt_id` 是 v3 與 AES 1.0.0 對齊所需；`evidence_ref` 在 RoundGuard 的 reconcile 中不得為空。`APPLIED` 仍必須有 actual readback（ref＋digest＋time＋provider receipt）；`observed_outcome=UNKNOWN` 僅代表已對帳到「仍未知」，不是完成。

### 6.2 AES canonical execution admission 公式（對應 legacy ECP／Native PEP）

v3 不再寫「獨立 ECP 的七項 permit」，而是映射到 AES v1.0.0 的實際 gate：

```text
AES_ALLOW =
    ActivationACTIVE
  ∧ GoalBindingValid
  ∧ CurrentPlanRevisionAndDigest
  ∧ DispatchTicketIssued
  ∧ ExecutionGrantACTIVE ∧ LeaseACTIVE ∧ FencingTokenMatch
  ∧ ScopeAndWriteScopeCovered
  ∧ SubjectGoalOracleMatch
  ∧ FreshAndUnexpired
  ∧ ResourceAvailable
  ∧ InvariantValid
  ∧ PA / SUNF domain adapter recognized
```

- `verify-grant` 對每次 task/effect 檢查 grant、lease、expiry、fencing_token、current plan/subject/scope；失敗輸出 `DENY` exit 2，零效果。
- `record-result` 前必須有 active grant；`effect-begin` 必須有 active activation/plan/lease；`effect-reconcile` 必須帶 non-empty evidence。
- 任一項為 false 即 `DENY／FAIL_CLOSED`；不得以平均分、價值或 legacy alias 補償。
- 來源：`AES/src/aes/orchestrator.py:3-5,597-690,735-909`；`AES/src/aes/round_guard.py:438-529`；`AES/AMBP/openspec/changes/build-aes/specs/aes/spec.md:26,50,98,104,359`。

### 6.3 狀態機（AES RoundGuard canonical + SUNF 域投影）

```text
[ADMITTED by AES verify-grant]
  → [effect_begin] : IN_FLIGHT, stable effect_id, unique attempt_id
      ├─ effect_complete（APPLIED）:
      │     需 provider_receipt_ref + readback_ref + readback_digest + readback_observed_at
      │     → APPLIED_VERIFIED → RECONCILED
      │     無／不符 readback → SAFE_HOLD（不得簽有效 receipt）
      ├─ effect_unknown（UNKNOWN / timeout）:
      │     → UNKNOWN → SAFE_HOLD → RECONCILE_ONLY
      │     begin 再送 → UNKNOWN_BLOCKS_RECONCILE
      ├─ NOT_APPLIED（有非空 evidence）:
      │     attempt=1 → RETRY_ALLOWED_ONCE（同 effect_id、同 idempotency_key、同 payload/scope；只換 attempt_id）
      │     attempt=2 → SAFE_HOLD（RETRY_EXHAUSTED）
      └─ 同 idempotency_key 異 payload/scope（或同 mission 衝突） → QUARANTINE
```

### 6.4 不可協商規則（與 AES v1.0.0 對接後）

1. **先意圖後作用**：`effect_begin` 先於 dispatch；`effect_id` 穩定；`attempt_id` 僅作嘗試分離，不輪換 idempotency key。對應 `spec.md:26,104`。
2. **APPLIED 需真 readback**：`effect_complete` 只可在 readback 可解析且綁 provider/intent/payload/scope；缺 readback/digest/time/provider ref → `SAFE_HOLD`，不得用 `APPLIED` 自述通關。
3. **UNKNOWN 永不自動重試**：timeout／未知狀態是 `UNKNOWN_BLOCKS_RECONCILE`；先 `effect_reconcile(effect_id, outcome, evidence)`，未對帳不得 begin／complete。對應 `round_guard.py:464-522`。
4. **NOT_APPLIED 只一次重試**：必須帶非空 evidence，`attempt` 由 1→2；第二次仍 `NOT_APPLIED` → `SAFE_HOLD`。`not_applied` 不可由 timeout 推定。
5. **APPLIED 冪等**：同 mission／同 effect_id／attempt_id 同 payload 重送為 `IDEMPOTENT_NOOP`；同 key 異 payload／scope → `QUARANTINE`。
6. **補償是新 effect**：補償另建 effect_id 並記錄 `compensates_ref`，不可刪原 ledger；RoundGuard 的 `effects` table 是 append-only 歷史。
7. **先 reconcile 才可下游 acceptance**：`orchestrator.verify_accept` 只可消費已 reconcile 的 evidence ledger；`UNKNOWN`／`SAFE_HOLD` 不得進 terminal。
8. **歷史不消失**：Re-charting／換模型／換 provider／換 cell 保留 intent、receipt、reconcile、compensation、人工對帳與 raw。對應 `AES/AMBP/.../spec.md:302,356,359`。

### 6.5 事件與對帳序列

`EffectRequested → EffectBegin(IN_FLIGHT) → EffectObserved → EffectComplete(APPLIED) | EffectUnknown(UNKNOWN) → EffectReconciled(outcome,evidence) → (Compensation effect?)`。

每個事件含：唯一 event_id、mission_id、effect_id、attempt_id、scope/version、來源、因果 parent ref、時間、證據、payload digest、idempotency key。事件 ledger 由 AES `orchestrator`／RoundGuard 交易式 append；SUNF 域只能引用 digest，不得覆寫。跨機分散式交易仍不在本候選範圍，先 local SQLite transaction＋provider idempotency/reconciliation。

### 6.6 v2→v3 修正

- v2 把 `ONE ECP／Native PEP` 當成平行 authority；v3 刪除此假設，改為 **AES canonical execution admission / RoundGuard effect**。
- v2 `EffectIntent` 只有 `attempt`，缺 `mission_id`、`attempt_id`、`lease/fence`；v3 補齊並與 AES fields 對齊。
- v2 `EffectReceipt` 缺 `aes_effect_ref`、`mission_id`、`attempt_id`、`reconcile_evidence_ref`；v3 全補並由 schema strict 驗證。
- v2 以通用 `readback` 自述為主；v3 直接綁 AES `evidence/v1/delivery`、RoundGuard effect state 與 `verify-accept` 的 fresh proof chain。

