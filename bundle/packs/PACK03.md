# PACK03｜Architecture, Upper Contracts & Safety Invariants

**Projection of** `deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` (`sha256:68f7e726b16d56ff1fc78944272f47a3532fbf229e9b64ad8558708ddb21a954`).

## Upper Contract Chapters
1. Responsibility Boundary: Owner intent/approval; AES engineering Goal/Plan/Grant/Receipt; AES-CKRS evidence; 12-EDD/CTFE candidate compilation; E12-KAF single Registry; PA-ASES/FDE bundle + single Writer; SUNF Runtime; ONE ECP/Native PEP admission; ONE TQAEP acceptance; LKG snapshot/rollback.
2. Handoff: `HandoffEnvelope` carries scope, subject digest, versions, mapped types, evidence, open CRs, and `requested_authority`. `authority_granted=false`; no grant/lease fields; missing mapped type => HOLD/REJECT.
3. Effect/Readback: `EffectIntent → admission → receiver → actual readback → EffectReceipt → reconcile`. Same key/same payload is idempotent; same key/different payload is QUARANTINE; UNKNOWN is SAFE_HOLD; NOT_APPLIED allows one retry only.
4. ONE ECP / ONE TQAEP: Permit = identity ∧ grant ∧ scope ∧ freshness ∧ local admission ∧ resource ∧ invariants. Independent TQAEP requires exact case set, non-self issuer, scope/digest binding, validity, and four-axis AND.
5. LKG: immutable snapshot + manifest digest + version pointer + rollback ref + restore readback; stale/revocation propagates to all dependents; rollback preserves effect ledger.

## Structural Contract Assets
- `deliverables/contracts/sunf-hmgf-contract-v1.schema.json` (11 strict definitions).
- `harness/sunf_gate.py` and 60 unit tests for authority, handoff, effect, gate, LKG, DAG, and release negatives.
