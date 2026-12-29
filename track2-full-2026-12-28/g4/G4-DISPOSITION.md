# G4 Anchor Disposition (v2)

- claim_ceiling: `TEST_ENV_ONLY`; declared promotion ceiling: `DESIGN_ONLY`; owner acceptance: `PENDING_OWNER`.
- Second-seat anchor quality review: PENDING. No self-promotion. dual_promotion_allowed=false for all four.

| Mechanism | Anchor status now | Strong candidates | Second seat | Promotion |
|---|---|---:|---|---|
| `delegation_decay` | STRONG_ANCHOR_CANDIDATE_PENDING_SECOND_SEAT_COUNTERSIGN | 1 | PENDING | HOLD_DESIGN_ONLY_PENDING_SECOND_SEAT_AND_OWNER_COUNTERSIGN |
| `permit_interception` | STRONG_ANCHOR_CANDIDATE_PENDING_SECOND_SEAT_COUNTERSIGN | 2 | PENDING | HOLD_DESIGN_ONLY_PENDING_SECOND_SEAT_AND_OWNER_COUNTERSIGN |
| `effect_reconciliation` | STRONG_ANCHOR_CANDIDATE_PENDING_SECOND_SEAT_COUNTERSIGN | 1 | PENDING | HOLD_DESIGN_ONLY_PENDING_SECOND_SEAT_AND_OWNER_COUNTERSIGN |
| `evolution_eligibility` | STRONG_ANCHOR_CANDIDATE_PENDING_SECOND_SEAT_COUNTERSIGN | 1 | PENDING | HOLD_DESIGN_ONLY_PENDING_SECOND_SEAT_AND_OWNER_COUNTERSIGN |

## Strict original-window view

- **delegation_decay**: If original G4 2026-11-01..2026-12-28 window is mandatory for strong support, Macaroons (2014) is out; only non-final WIMSE draft is in-window -> fallback NO_EXTERNAL_ANCHOR.
- **permit_interception**: If undated official pages are not treated as in-window, NIST (2020) is out and OpenAI page is undated -> fallback NO_EXTERNAL_ANCHOR under strict dated-window rule.
- **effect_reconciliation**: AWS page has update metadata 2026-12-16; if original publish date must be in-window and update does not count, fallback NO_EXTERNAL_ANCHOR; 2611.26966 is preprint.
- **evolution_eligibility**: MDPI Digital published 2026-11-30, peer-reviewed and in-window -> remains STRONG_ANCHOR_CANDIDATE under strict window rule.

No supply item was re-priced or promoted in this run; anchor status update only.
