## 7. 上位契約 IV｜執行准入與獨立保證（AES 功能承接；legacy ECP／TQAEP 僅 alias）

### 7.1 功能承接，不是兩套 authority

v3 的核心修正：AES `1.0.0`／AMBP `2026.12.23-r14` 已具備舊 `ONE ECP／Native PEP` 與 `ONE TQAEP` 的完整功能原意。因此本藍圖不建立第二套 ECP、第二套 TQAEP、第二個 admission gate 或第二個 terminal writer；所有相關需求都以下列 **AES canonical functions** 為單一實作。

| Legacy functional alias | v3 canonical function／owner | 實際責任 | 直接證據 |
|---|---|---|---|
| ONE ECP／Native PEP | **AES Execution Admission（AES-EAG）**：`orchestrator.activate/next/grant/verify-grant/record-event/record-result`＋`RoundGuard effect_*`＋FDE/Native Host actual effect boundary | activation/plan/ticket/grant/lease/fence；每次作用前 verify-grant ALLOW；effect 狀態與 UNKNOWN 對帳；實際業務 effect 由 Native Host/FDE 在 grant 下執行 | `orchestrator.py:3-5,111-260,367-705,735-909`；`round_guard.py:438-529`；`spec.md:26,50,98,104,359` |
| ONE TQAEP | **AES Independent Assurance（AES-IAG）**：`stages_v1` RRR/ABAR/FSAR＋`orchestrator.verify_accept(MISSION)`＋`v1_audit.final_gate`＋PA-ASES `assure.py` | 獨立 reviewer context ≠ maker、read-only/no-repair/no-terminal；exact-set、oracle、runner、freshness、final ledger；唯一 Mission terminal | `stages_v1.py:47-110,139-201`；`orchestrator.py:1015-1309`；`v1_audit.py:988-1083`；`assure.py:23-60`；`spec.md:323,353,397` |
| CoordinationLease | **AES ExecutionGrant＋LaneLease＋fencing token**；SUNF 域只可有同 digest 的 typed projection | lease 不得獨立核發；子 scope 不得超母 Scope；到期／撤銷立即 FENCE | `orchestrator.py:481-705`；`spec.md:98,359` |
| TaskAccepted／Qualification | **AES AcceptanceReceipt／FSAR ACCEPT＋orchestrator.verify_accept＋final_gate**；PA-ASES assure exact-set | qualification 不由作者自簽；不得把 local PASS 當 Mission ACCEPTED | `stages_v1.py:139-201`；`v1_audit.py:988-1083`；`spec.md:323,353` |

**誠實實作邊界**：現行 AES review／acceptance receipt 是 **canonical digest 封存與 context 分離**，不是密碼學簽章；`signature_ref`、canonical principal registry、COI registry 與外部 trust anchor 為 v3 schema 的 additive CR，產品域使用前仍需綁定正式 principal／簽章；不得把 local digest seal 宣稱為 J5 或 host attestation。

**唯一性公式**：

```text
唯一 execution admission = AES verify-grant / RoundGuard slice
唯一 mission terminal     = AES orchestrator.verify_accept(MISSION)
唯一 independent review   = RRR／ABAR／FSAR profiles + fresh reviewer_context
唯一 exact-set assurance  = PA-ASES assure.py + AES final_gate
legacy ECP/TQAEP          = 功能投影／歷史引用；parallel_authority=false
```

### 7.2 AES 獨立審查與 exact-set（取代 legacy TQAEP 流程）

1. **三層 reviewer 分離**：RRR（研究前）、ABAR（施工前 12 軸）、FSAR（施工後全量）使用獨立 profile／receipt；reviewer context 必須與 maker context 不同；`read_only`、`no_repair`、`no_terminal`；不得自我修補或寫 terminal。PA-ASES／AMBP 仍是 requirements／oracle／expected-set 的原始主權；AES 只讀並以 PA assure 收據作證據，不改 oracle。
2. **receipt 必須綁定**：subject digest、plan digest、oracle digest、reviewer context、maker context、profile、verdict、blocking findings、raw；過期／stale／tamper／foreign receipt → `REVIEW_INVALID／REVIEW_STALE／FAIL_CLOSED`。
3. **exact-set**：PA-ASES `assure` 驗 `exact_ids` 唯一、oracle 完整、runner 完整、subject tree digest、foreign/missing case；AES `verify_accept` 以完整 ledger、binding、scope、state revision CAS、fresh FSAR 確認。
4. **唯一 terminal**：只有 `orchestrator.verify_accept(MISSION)` 可寫 `ACCEPTED`；`RoundGuard.finish(ACCEPTED)`、作者、子代理、CI green、local unit test 都不能旁路。
5. **舊 TQAEP 名**：只可作 legacy alias；不得在 schema 新建 `tqaep_signer`、`tqaep_terminal` 或第二 acceptance receipt 來繞過 AES。

### 7.3 四軸驗收與證據軸（保留，不放寬）

| 類型 | 軸 | 要求 |
|---|---|---|
| 產品／Runtime 四軸 | 功能符合性 | 任務、契約、型別、邊界與 exact cases 成立。 |
| 產品／Runtime 四軸 | 效果符合性 | actual readback 與 payload/scope 相符；UNKNOWN 未 reconcile 不得接受。 |
| 產品／Runtime 四軸 | 治理符合性 | AES grant/lease/fence/scope、resource、invariant、RRR/ABAR/FSAR 全成立。 |
| 產品／Runtime 四軸 | 演化符合性 | 資格、回歸、lineage、撤回、LKG、版本回退成立。 |
| 研究證據四軸 | provenance | 原件 bytes、SHA、locator、edition、rights。 |
| 研究證據四軸 | independence | 不同 upstream origins；同作者／鏡像／同 repo 不重複計分。 |
| 研究證據四軸 | semantic_alignment | 逐句引文核對；未做 `NOT_PERFORMED`，不得稱 VERIFIED。 |
| 研究證據四軸 | challenge | 低支持／高風險／決策翻轉才觸發真正反查並記錄 tested candidates。 |

四軸不得以平均分、百分制或價值分抵銷；任一硬 gate false → `HOLD／FAIL_CLOSED`。

### 7.4 v3 GateReceipt／QualificationReceipt 約束

**v3 `GateReceipt` 必要欄位**：`schema_version=3`、`kind=GateReceipt`、`gate_id`、`review_profile ∈ {RRR,ABAR,FSAR}`、`subject_digest`、`plan_digest`、`oracle_digest`、`scope`、`scope_digest`、`author_principal`、`reviewer_context_id`、`maker_context_id`、`issuer_principal`、`issuer_authority`、`checker_version`、`signature_ref`、`status`、`exact_cases[]`、`expected_cases_manifest_ref`、`skipped_cases=[]`、`issued_at`、`expires_at`。

- `reviewer_context_id != maker_context_id`；`issuer_principal` 不得命中 author principal 或其 alias；`reviewer_context_id` / `maker_context_id` 不可空。
- `status=PASS` 只可在 non-blocking fresh receipt 出現；`PASS_LOCAL_ONLY` 不得作為 release gate。
- `QualificationReceipt` v3 必須另綁 `aes_verify_accept_ref`、`pa_assure_ref`、`expected_cases_manifest_ref`；`verdict=QUALIFIED` 仍須獨立 issuer、exact set、未過期、無 skipped、signature。

### 7.5 Release AND 公式（AES canonical）

```text
ReleaseCandidate =
    AESBaselineAndPlanRevisionCurrent
  ∧ AESExecutionGrantVerified
  ∧ RoundGuardEffectsReconciled
  ∧ PA_ASES_AssureExactSetPassed
  ∧ AES_RRR_ABAR_FSAR_FreshIndependentReview
  ∧ AES_v1_Audit_FinalGatePassed
  ∧ orchestrator_verify_accept_MISSION_ACCEPTED
  ∧ AES_DeliveryManifest_InstallReadback_LKG_RollbackPassed
  ∧ OwnerAck(subject_digest, scope_digest)
  ∧ NoBlockingCR ∧ NoStale
```

**v3 schema gate universe（六個必要 gate）**：`AES-EXECUTION-GRANT`、`AES-EFFECT-RECONCILE`、`AES-FSAR-INDEPENDENT`、`AES-VERIFY-ACCEPT-MISSION`、`PA-ASS-SURE-EXACT-SET`、`AES-LKG-ROLLBACK`；全為 boolean true，缺一／重複／未知 gate／local_only_marker=true／Owner ACK 未綁 subject+scope → `FAIL_CLOSED`。

`ReleaseDecision` v3 至少：`schema_version=3`、`kind=ReleaseDecision`、`subject_digest`、`scope_digest`、`gate_packet_digest`、`required_gates[{gate_id, passed, receipt_ref}]`、`owner_ack {confirmed:true, ack_ref, subject_digest, scope_digest}`、`local_only_marker:false`、`release_scope`、`decided_at`。

### 7.6 拒絕表（新增 duplicate authority / legacy alias）

| 條件 | 結果 |
|---|---|
| 作者或同 principal 自審／自簽 | `SELF_ISSUED_RECEIPT`／`SELF_ISSUED_QUALIFICATION` |
| reviewer_context_id == maker_context_id | `REVIEW_SELF_REVIEW` |
| exact cases 缺、重複、加案、skip、過期、stale、foreign receipt | `EXACT_CASE_SET_MISMATCH`／`SKIPPED_CASES_PRESENT`／`INVALID` |
| 另建 ECP/TQAEP service、grant、terminal writer、parallel flag | `DUPLICATE_AUTHORITY` → `FAIL_CLOSED` |
| 以 legacy Agent/Harness/Loop 作 primary schema/authority | `LEGACY_PRIMARY_ONTOLOGY_REJECTED` |
| 作者自述成功、CI 綠、local harness PASS 當 Mission ACCEPTED | `ACCEPTANCE_EVIDENCE_REQUIRED`／`FAIL_CLOSED` |
| 缺 AES grant／verify-grant 或 lease expired／fence mismatch | `DENY` 零效果 |
| UNKNOWN effect 未 reconcile 進下游 | `UNKNOWN_BLOCKS_RECONCILE` |

