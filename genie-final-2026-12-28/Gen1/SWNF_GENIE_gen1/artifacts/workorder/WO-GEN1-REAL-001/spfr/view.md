# SPFR Projection (READ-ONLY)

- Claim ceiling: `TEST_ENV_ONLY`
- Module: `SPFR` (projection face; zero authority)
- Projection read-only: `true`
- Authoritative: `false`
- SPFR can write truth: `false`
- SPFR can mutate state: `false`
- Truth ledger digest: `sha256:34267ae73b32e231063adac8a6d6860e250907c432b2a02ace977421ff561adc`
- Truth events: 13
- Non-authoritative claims ignored: 1

## Truth ledger events

| # | event_id | type | actor | subject_ref | timestamp |
|---:|---|---|---|---|---|
| 0 | EV-WO-001 | WORKORDER_CREATED | ORCHESTRATOR | WO-GEN1-REAL-001 | 2026-12-28T13:33:28.619279Z |
| 1 | EV-WO-002 | INTENT_CARD_AGREED | PAVE | WO-GEN1-REAL-001 | 2026-12-28T13:33:28.620278Z |
| 2 | EV-WO-003 | INTENT_CARD_ACCEPTED | PAVE | WO-GEN1-REAL-001 | 2026-12-28T13:33:28.812084Z |
| 3 | EV-WO-004 | DECISION_FEASIBLE | PAVE | WO-GEN1-REAL-001 | 2026-12-28T13:33:28.936285Z |
| 4 | EV-WO-005 | LEASE_ISSUED | PAVE | WO-GEN1-REAL-001 | 2026-12-28T13:33:28.947272Z |
| 5 | EV-WO-006 | GRANT_ALLOWED | PAVE | WO-GEN1-REAL-001 | 2026-12-28T13:33:28.947272Z |
| 6 | EV-WO-007 | BUILD_COMPLETED | LAFE-SEAT-1 | WO-GEN1-REAL-001 | 2026-12-28T13:33:29.316357Z |
| 7 | EV-WO-008 | CHECKER_VERDICT | CHK-GEN1-WO-001 | WO-GEN1-REAL-001 | 2026-12-28T13:33:29.452381Z |
| 8 | EV-WO-009 | ERC_ACCEPTED | ACC-GEN1-RULE-001 | WO-GEN1-REAL-001 | 2026-12-28T13:33:29.452883Z |
| 9 | EV-WO-010 | MEMORY_WRITTEN | CAME | WO-GEN1-REAL-001 | 2026-12-28T13:33:29.479385Z |
| 10 | EV-WO-011 | AES_RECEIPT_APPENDED | AES | WO-GEN1-REAL-001 | 2026-12-28T13:33:29.494856Z |
| 11 | EV-WO-012 | SPFR_PRESENTED | GENIE | WO-GEN1-REAL-001 | 2026-12-28T13:33:29.494856Z |
| 12 | EV-WO-013 | OWNER_ACCEPTANCE_PENDING_PRESENTED | GENIE | WO-GEN1-REAL-001 | 2026-12-28T13:33:29.521837Z |

## Owner decisions (projected from truth ledger only)

_No Owner decision present in truth ledger._

## Nameplates (labels only; zero permissions; never authoritative)

_No nameplates projected._

> This file is a derived, read-only projection. Truth is the append-only ledger;
> deleting this projection directory loses zero truth. Owner accept/reject is
> shown only when an OWNER-attributed truth-ledger event exists.
