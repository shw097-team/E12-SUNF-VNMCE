# JIT O4 Gap Closure Note

**Gap registered at O4**：`scope_digest_issuer_principal_lkg_effect_ledger_hard_binding`

## Why it was a real gap
First synthesis already listed handoff/effect/ECP/TQAEP/LKG chapters, but the security red-team report (`lanes/assurance_redteam/REPORT.md`, R-02/R-04/R-07/R-08/R-09/R-10/R-11) showed that the first schema could still accept scope drift, role-string self-issuance, an Owner ACK boolean detached from subject/scope, and an LKG manifest without effect-ledger/history continuity.

## Targeted O1b re-read
- Re-read red-team report clauses R-02, R-04, R-07, R-08, R-09, R-10, R-11 and SUNF §18–19/§24.
- Re-read upper-contract lane sections B/C/D/E and CANONICAL §02–05.
- No source file was modified.

## O3b synthesis / repair applied
- Added `scope_ref` + `scope_digest` to `HandoffEnvelope`; added `scope_digest` to EffectIntent/EffectReceipt.
- Replaced Gate/Qualification role-string checks with explicit `author_principal` / `issuer_principal` / `issuer_authority` / `signature_ref` and alias-aware separation.
- Added `skipped_cases` and enforced empty set; exact-case set equality remains mandatory.
- Upgraded `ReleaseDecision.owner_ack` to an object carrying `confirmed`, `ack_ref`, `subject_digest`, `scope_digest`; added `gate_packet_digest` and per-gate receipt refs.
- Upgraded LKG manifest with `effect_ledger_ref`, `preserved_history_ref`, `restore_readback_digest`, `restore_observed_at`.
- Hardened examples and tests to 56 passing unit tests.

## Recheck
The second O4 pass closes this specific gap for the local candidate schema and blueprint. It does NOT close the production-runtime gaps: actual SUNF implementation, signed TQAEP receipts, provider idempotency, distributed transactions, production LKG restore drill and Owner ACK remain HOLD/NOT_RUN.
