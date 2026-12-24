## 5. 上位契約 II｜跨域 Handoff（AES canonical binding adapter）

### 5.1 定位

`HandoffEnvelope` v3 是跨域**型別化交接 adapter**：把 AES 1.0.0／AMBP r14 的 canonical manifest、PlanRevision／Grant／Effect／Review／Acceptance refs 轉成 SUNF 目標域可消費的 typed request。它不是授權、不是 grant/lease、也不是另一個 ECP/TQAEP；不得生成 `ONLY_ECP`、`ONLY_TQAEP`、`PARALLEL_AUTHORITY` 或等價旗標。

v3 新增兩條硬綁定：

1. **`aes_manifest_ref`**：必須指向 `AESIntegrationEvidenceManifest` 或其 canonical digest／ref；無有效 AES manifest 綁定 → `REJECT`／`HOLD`。
2. **`ontology_version = GEN2_ONTOLOGY_V3`**：接受端只可把 legacy 名詞用於 Appendix B 的相容投影；若 handoff 以 legacy 詞作 primary schema 或 authority，`REJECT`。

### 5.2 Strict `HandoffEnvelope` v3 必要欄位

| 欄位 | 型別／限制 | 語意與檢查 |
|---|---|---|
| `schema_version` | const `3` | 未知版本／bool 當整數 → `REJECT`。 |
| `kind` | const `HandoffEnvelope` | strict decode，unknown/extra field 拒。 |
| `handoff_id` | non-empty string | 唯一；同 ID 異 digest → `QUARANTINE`。 |
| `from_domain`／`to_domain` | AES／AES-CKRS／12-EDD／E12-CTFE／E12-KAF／PA-ASES／FDE／SUNF-VNMCE | 兩端不同；接收端需有 mapper。 |
| `work_order_ref` | non-empty ref | 綁定 current work order；不是授權。 |
| `aes_manifest_ref` | non-empty ref | **v3 新增**；指 AESIntegrationEvidenceManifest／canonical manifest digest；無此 ref → `MISSING_AES_BINDING`。 |
| `subject_digest` | 64-hex SHA-256 | 交接主體 canonical digest；接收端重算。 |
| `scope_ref`／`scope_digest` | ref＋64-hex | scope ID 與 canonical scope digest；防止 scope 漂移。 |
| `contract_versions[]` | non-empty `{contract, version}` | 契約版本 pin；未知／不相容 → `REJECT／HOLD`。 |
| `ontology_version` | const `GEN2_ONTOLOGY_V3` | **v3 新增**；legacy-only 或空白 → `REJECT`；不允許把 Agent／Harness／Loop 作一級 schema。 |
| `mapped_types[]` | non-empty unique list | 目標原生生型別；缺 mapper／未列 → `HOLD`。 |
| `records[]` | array of non-empty string refs | 可空陣列但欄位不得缺；每筆須回鏈 KAF／AES digest、revision、lineage、status。 |
| `inputs[]`／`outputs[]` | string refs | 只放 typed refs／digest，不放密鑰、私有全文或未授權 bytes。 |
| `evidence_refs[]` | string refs | 可重算證據；不是作用權。 |
| `open_crs[]` | string refs | 未解 CR；阻塞 scope → `HOLD`。 |
| `requested_authority` | `NONE／READ_ONLY／ENGINEERING_BUILD／RUNTIME_EFFECT` | 只是申請；永不授予權限。 |
| `authority_granted` | const `False` | true → `REJECT`。 |
| `issued_at`／`expires_at` | UTC ISO-8601 `...Z` | `issued_at ≤ now < expires_at`；過期 `REJECT`。 |

Schema v3 明確禁止：`grant_ref`、`lease_ref`、`execution_grant`、`runtime_lease`、`delegated_permissions`、`parallel_authority`、`ecp_grant_ref`、`tqaep_grant_ref`。所有權限仍只能由 AES `ExecutionGrant`／`LaneLease`／`verify-grant` 及 PA 施工接縫生成。

### 5.3 狀態機與處置

```text
DRAFT → PREFLIGHT（strict decode + aes_manifest_ref + digest/scope/ontology/version/mapper/TTL/CR）
  → ACCEPTED_AS_DATA（≠ authorized）
  → AES_CANONICAL_BINDING（查 current Activation/PlanRevision/Manifest digest）
  → MAPPED_TO_NATIVE（consumer 建 WorkOrder/Intent/Projection）
  → CONSUMED
  ├─ 缺欄／未知欄／digest 不符／版本錯／過期／未知 ontology → REJECT
  ├─ 缺 aes_manifest_ref／mapped type／blocking CR／上游 STALE → HOLD
  ├─ 同 ID 異 digest／同鍵異 payload → QUARANTINE
  └─ 請求 RUNTIME_EFFECT → 仍須 AES verify-grant／effect admission；無則 DENY
```

### 5.4 v3 跨域對映（AES canonical → SUNF target）

| 來源 → 目標 | 必要 typed payload（不含權限） | 目標必須自行做 |
|---|---|---|
| Owner／AES → CKRS | ResearchBrief、scope、budget、stop rules、aes_manifest_ref | CKRS 建 O0–O8 與 ledger；不自動授予存取。 |
| AES → FDE／Native Host | PlanRevision、task、write scope、execution grant/lease/fence、acceptance_ref | FDE 每次讀 current plan、verify-grant ALLOW 才能施工／record-result；不得只信 caller。 |
| CKRS → E12-CTFE／E12-EDD | EvidenceClaim、SourceSpan、counterevidence、stale／CR | 重算 digest、保持多義與反例、Profile namespace。 |
| E12-EDD/CTFE → E12-KAF | DecodingRecord／AfcAsset candidate、revision、parent digest、lineage | Registry append-only、碰撞隔離、stale closure。 |
| KAF → PA-ASES | 四 PACK 輸入 refs、契約版本、manifest digest、AES canonical binding | PA-ASES 重算 members／digest；不簽發效果權。 |
| PA-ASES／AES manifest → SUNF target | `WorkOrder`／`IntentContract` projection、AESIntegrationEvidenceManifest ref、Grant/Effect/Review/Acceptance refs、readback plan、open CR | SUNF mapper 只作 typed projection；**不建第二 ECP/TQAEP**；runtime 作用仍走 AES canonical grant／effect admission／Native Host 或已授權的未來 adapter。 |
| AES／SUNF → CKRS／L7 | EffectReceipt／TaskAccepted／EvolutionProposal／stale feedback | 只作研究與新 Plan 候選；不得覆寫 grant、review、terminal 或 Owner 權。 |

### 5.5 拒絕矩陣（v3 新增）

| 條件 | 結果 |
|---|---|
| 缺必要欄／額外欄／型別錯／schema_version 非 3 | `REJECT` |
| `aes_manifest_ref` 缺、digest 不合、非 AES canonical manifest | `MISSING_AES_BINDING` → `REJECT`／`HOLD` |
| `ontology_version` 缺／非 `GEN2_ONTOLOGY_V3`／以 Agent-Harness-Loop 作 primary | `REJECT` |
| `authority_granted=true`／夾帶 grant、lease、parallel authority 旗標 | `REJECT`＋`DUPLICATE_AUTHORITY` 記帳 |
| `requested_authority=RUNTIME_EFFECT` 但無有效 AES verify-grant | `DENY`（handoff 本身永不賦權） |
| `mapped_types` 缺／未知 mapper／缺 effect/readback 映射 | `HOLD` |
| blocking CR／上游 STALE／rewritten source 已撤回 | `HOLD`／`STALE`，重讀重驗 |
| 同 ID 同 digest 重放 | idempotent no-op；同 ID 異 digest → `QUARANTINE` |

**證據定位**：`AES/src/aes/orchestrator.py:1015-1047`（reviewer receipt）、`:1048-1309`（verify_accept）；`AES/src/aes/stages_v1.py:47-110`；`AES/AMBP/openspec/changes/build-aes/specs/aes/spec.md:98,323,353,359`；`AES-PA-ASES/src/pa_ases/assure.py:23-60`。

