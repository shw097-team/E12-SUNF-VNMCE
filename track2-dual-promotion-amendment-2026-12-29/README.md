# E12 Track2 Dual-Promotion Amendment Room (2026-12-29)

Additive amendment: Owner accepted E12-T2-HOUSE-DUAL-PROMOTION-REQUEST-2026-12-29 as amended, with two accounts (PROMOTION-ACCOUNT + STANDING-AUTHORIZATION-ACCOUNT), TEST_ENV_ONLY qualified-reference labels (127 supply items), G4 2/4 reference-only, 166 dry-run watermarks, residual ledger open, and a mechanism-level default-deny claim gate.

Key entry points:
- `EXIT-GATE.json/.md`, `CLOSEOUT.md`, `HANDOFF.md`, `control/MUST-PASS-RESULTS.json/.md`
- `labels/SCOPE-LOCK.json`, `labels/LABEL-STATE.json`, `labels/SUPPLY-LABELS.jsonl`, `labels/G4-LABELS.json`
- `guardrails/CLAIM-GATE-RESULTS.json`, `guardrails/WORDLIST-FREEZE.json`, `guardrails/SAFE-CLAIM-SHAPES.json`
- `guardrails/REGRESSION-CLAIM-CORPUS.jsonl`, `guardrails/metamorphic_generator.py`, `guardrails/OVERBLOCK-METRICS.json`
- `seal/SEAL-MANIFEST.json`, `seal/SEAL-RECEIPT.json`, `seal/READBACK.json`, `seal/RESTORE-RERUN.json`
- `ledger/SHARED-RECEIPT-ACCOUNT-APPEND.json`, `review/INDEPENDENT-SECOND-SEAT-REVIEW.json`

Claim ceiling: TEST_ENV_ONLY. Declared ceiling: DESIGN_ONLY. Runtime consumption allowed: false. No enforce/SUNF assembly/ACC-2/Gen2/publication/real spend/credentials/sealed-byte rewrite.
