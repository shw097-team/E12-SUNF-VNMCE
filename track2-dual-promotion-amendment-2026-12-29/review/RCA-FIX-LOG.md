# RCA / Fix Log — Amendment Attempt 02

- **Prior review preserved**: `review/attempts/ATTEMPT-01/` (verdict REJECT, 7 blocking).
- **Scope fix**: batch partition corrected; `scope_fingerprint = 2acb1c00bf050fe55f817178b8884b37871a3c75f23d4a6eb1f6f90ebb8de187`.
- **Regression**: `guardrails/test_guardrails.py` -> **75/75 PASS** post-promotion; `guardrails/verify_guardrails.py` -> pre-promotion and post-promotion **12/12 PASS**; policy verifier **69/69 PASS**; watermark verifier **24/24 PASS**.
- **Ordering**: pre-promotion verification `2026-12-29T07:42:43.595559Z` → promotion `2026-12-29T07:43:00Z` → post-promotion verification `2026-12-29T07:43:24Z`.

## Blocker closure

| ID | Fix | Key regression evidence |
|---|---|---|
| B-01 | v3/additive batches partitioned before sorting; corrected aggregates and independent `preflight/SCOPE-ANCHOR.json`; recomputed and propagated all hashes. | `b01_scope_batch_partition_aggregates_correct`, scope fp `2acb1c00…` |
| B-02 | Explicit in-memory PENDING and ACTIVE fixtures; active-state refusal asserted. | `initial_promotion_refused_until_guardrail_ok`, `initial_promotion_gate_refuses_already_active_state` |
| B-03 | Canonical scope codes; only exact `SAME_REFERENCE` may auto-rejudge; all expansion/unknown scopes escalate to Owner; require next-tier state and prior verified promotion. | expansion matrix + `rejudge_refuses_unverified_pending` + `rejudge_refuses_no_prior_verified_promotion` |
| B-04 | Hyphenated `qualified-reference` and partial triplet detected; full triplet required in metadata and claim text. | qualified/partial-triplet rejection cases + full-triplet positive |
| B-05 | Clause-segmented forbidden-use detector; direct use/citation forms fail closed; canonical prohibition wording preserved. | SUNF/S3/enforce/ACC-2/Gen2/publication/spend/credential cases |
| B-06 | Recompute content fingerprints, bundle hashes, forbidden attachment; exact 1:1 coverage; anchored scope recomputation rejects joint scope+actual tamper. | tamper, duplicate/omission, state scope mismatch and joint-tamper tests |
| B-07 | Prior verified promotion required for auto-restore; fingerprint recheck and shadow criteria both required; next-tier restore only via rejudge; unverified expired states never reactivate. | fingerprint/next-tier/unverified-expiry recovery tests |

**Status**: fixes applied and regression passed; awaiting fresh second-seat attempt-02. Main finalization remains blocked until blocking = 0.
