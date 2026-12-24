# Assurance artifact lifecycle

## Current / accepted evidence

- `fresh-review-v2.md` — independent fresh-context review; verdict `ACCEPT`, 0 blocking. Reviewed blueprint/SHA and schema/SHA still match current files.
- `sunf-verify.json` — deterministic verifier receipt from the accepted v3 snapshot (`ok=true`, `TEST_ENV_ONLY`).
- `secret-scan.json` — pre-push pattern scan (`ok=true`, 0 findings; not absolute proof).
- `github/remote-readback.json` and `github/final-readback.json` — dynamic Git/hash receipts for the canonical repo; see their own `note` fields for commit scope.
- `github/repo-relocation.json` — canonical-repo correction record; old mislocated `E12-SUNF-VNMCE-V3` returned HTTP 404 after deletion.
- `source-snapshot-drift.json` — post-closeout observation of external sibling-workspace drift; not a change to the accepted snapshot.
- `toolchain/` — local AES/CKRS version, doctor, binding and plugin receipts.

## Historical evidence (retained, not current acceptance)

- `fresh-review-v1.md` — first review `REJECT` with blockers B-01..B-03; repaired and closed by v2. Retained unedited for audit trail.
- `fresh-review-normalization-v1.json` — records only local-path normalization applied to v1 for public-repo hygiene.
- `github/final-readback-pre-hygiene.json` — final readback captured before closeout hygiene; historical metadata snapshot.

## Rules

- Do not treat a rejected review, pre-fix test log, or pre-hygiene receipt as current acceptance.
- Fresh-context review is process separation only; it is not a cryptographic signature, host attestation, J5, Owner ACK or formal qualification.
- All local receipts remain `TEST_ENV_ONLY` and snapshot-bound.
