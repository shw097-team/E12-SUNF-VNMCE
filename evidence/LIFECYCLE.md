# Evidence lifecycle map

## Current / closing evidence

- `unit-tests.txt` — final run: 103 tests passed.
- `sunf-verify.stdout.json` and `../assurance/sunf-verify.json` — accepted v3 snapshot verification outputs.
- `delivery-manifest-build.json`, `delivery-manifest-verify.json` — CKRS research delivery-manifest receipts.
- `report-audit.stdout.json` and `../research/report-audit.json` — strict CKRS report audit.
- `jit-final-status.json`, `jit-O0.json` … `jit-O8.json`, `jit-O1b.json`, `jit-O3b.json`, `jit-O4-gap.json`, `jit-O4-recheck.json` — chronological JIT event/closeout evidence from CKRS `jit-advance`.
- `ckrs-brief.stdout.json`, `ckrs-jit-init.stdout.json`, `bundle-build.json` — successful command receipts.

## Historical evidence (kept only to preserve failure/repair lineage)

- `unit-tests-initial.txt` — pre-fix intermediate test log (did not include final 103-test result). Superseded by `unit-tests.txt`.
- `jit-initial-status.json` — initial `IN_PROGRESS` JIT state before O6–O8 closure. Superseded by `jit-final-status.json` and `../research/jit-state.json`.

These historical files are intentionally not promoted as current acceptance; they are referenced only as audit history.
