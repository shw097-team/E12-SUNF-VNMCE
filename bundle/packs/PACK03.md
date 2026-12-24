# PACK03｜Architecture, Upper Contracts & Safety Invariants

**Projection of** `deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` (`sha256:4e5cd76c896033432512110663b8c033be985b64513dbd7720b835142d75c312`).

## Five v3 Upper Contract Chapters
1. Responsibility Boundary: AES is the single executable control/assurance core; SUNF is the target domain runtime; no second ECP/TQAEP; legacy aliases map to AES only.
2. Handoff: strict HandoffEnvelope v3 with `aes_manifest_ref`, `ontology_version=GEN2_ONTOLOGY_V3`, `authority_granted=false`, records, scope/digest/version/TTL checks.
3. Effect/Readback: AES RoundGuard canonical fields `mission_id/effect_id/attempt_id`; IN_FLIGHT/APPLIED/UNKNOWN/NOT_APPLIED; UNKNOWN blocks reconcile; NOT_APPLIED one retry; idempotent APPLIED.
4. Execution Admission & Independent Assurance: AES verify-grant + RoundGuard + FDE/Native Host boundary; RRR/ABAR/FSAR + verify_accept(MISSION) + final_gate + PA assure exact-set; reviewer context != maker; read-only/no-repair/no-terminal.
5. LKG: AES release pin + delivery manifest + install readback + rollback receipt + effect ledger/history; immutable snapshot; CAS/fence rollback.
- Strict schema v3: 13 definitions, all schema_version const 3. Harness: 103 structural/negative unit tests.

## Safety invariants
UNKNOWN is SAFE_HOLD/reconcile only; NOT_APPLIED max one retry; author cannot self-sign; local PASS cannot be release; Owner ACK and required gates are hard AND; legacy names cannot create parallel authority.
