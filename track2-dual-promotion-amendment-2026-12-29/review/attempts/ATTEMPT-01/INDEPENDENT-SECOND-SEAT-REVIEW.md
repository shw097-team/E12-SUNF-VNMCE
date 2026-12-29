# Independent Second-Seat / Red-Team Review

- **Room**: `track2-dual-promotion-amendment-2026-12-29`
- **Reviewer provenance**: fresh native subagent; `SAME_MODEL_BOUNDED=true`; not cross-family independent; not an Owner countersign
- **Generated (UTC)**: `2026-12-29T07:27:24.266353Z`
- **Verdict**: **REJECT**
- **Blocking findings**: **7**
- **Main finalize**: **NOT PERMITTED** until fixes, regression, and re-review reach blocking 0

## Executive summary

The read-only integrity perimeter passes: the prior sealed room remains 240/240 with its manifest sha `af8e032a…`, closure/acceptance/Track3 and request/v3/additive pins match, the Owner directive quote hash is `0085d5c4…`, per-item 127 labels and G4 2/4 accounting validate, the two accounts and policy pack verify (`69/69`), watermarks verify (`166/166`, `24/24`), residuals remain open as accounted, the shared receipt prefix is unchanged, and the promotion timestamp follows the pre-promotion `VERIFICATION-RESULT.json` `ok=true`.

The room is nevertheless **REJECT** because the red-team found material correctness and fail-closed defects:

1. `SCOPE-LOCK.json` hashes the wrong batch partitions into the v3/additive aggregate fingerprints and therefore has a wrong `scope_fingerprint`.
2. Re-running `guardrails/test_guardrails.py` after promotion fails `25/26`, not the required `26/26`.
3. Expansion/rejudgment is fail-open for policy escalation codes and unknown scopes, and can promote an unverified pending state.
4. Downstream `qualified-reference` or partial-triplet claims are allowed without all three inseparable labels.
5. Direct forbidden-use phrases for SUNF/S3/enforce are not detected.
6. Label/fingerprint validation does not recompute label integrity and has exact-set/scope-anchor gaps.
7. Recovery paths bypass fingerprint revalidation, next-tier rejudgment, and the initial guardrail gate.

## Blocking findings

### B-01 — SCOPE-LOCK aggregate fingerprints use mispartitioned sorted slices

`per_item_fingerprints` is sorted by `label_id`, so additive entries (`LBL-ADD4-*`) come before v3 entries (`LBL-V3-*`). `harness/build_scope_labels.py` then slices `scope_items[:115]` as `v3_items` and `scope_items[115:]` as `additive_items`.

| Item | Declared | Recomputed with correct batch filter |
|---|---|---|
| v3 `item_fingerprints_sha256` | `f21989f6…` | `f1a6b83f…` |
| additive `item_fingerprints_sha256` | `8d79641a…` | `84b0fd26…` |
| `scope_fingerprint` | `6297ae20…` | `2acb1c00…` |

The per-item entries validate, but the batch aggregate hashes and top-level scope fingerprint are wrong and propagate into `LABEL-STATE`, acceptance, promotion account, and receipts.

**Required fix**: derive subsets by batch, recompute the three aggregate hashes, regenerate all dependent artifacts and verification hashes, and add an independent batch-partition recomputation test.

### B-02 — Post-promotion unit test rerun fails 25/26

Running `python -B guardrails/test_guardrails.py` in a byte-identical temporary mirror exits 1 with `passed=25 total=26`; the failed case is `initial_promotion_refused_until_guardrail_ok`. The test reuses live post-promotion `LABEL-STATE.json` as a pending fixture; `initial_promotion_gate` correctly refuses the already ACTIVE state, so the positive assertion fails. On a fresh mirror `verify_guardrails.py` reports `ok=true`, but after the real test rerun G-12 fails.

**Required fix**: use an explicit in-memory PENDING fixture for the positive gate test, add an explicit ACTIVE-refusal assertion, rerun to 26/26, and refresh both verification artifacts.

### B-03 — Expansion-scope rejudgment is fail-open and bypasses the initial gate

`rejudge_next_tier` treats only a small lowercase allowlist as expansion. The following policy/natural-language escalation scopes were all treated as same-scope and returned `RESTORED_ACTIVE` instead of Owner escalation:

`EXTERNAL_PUBLICATION`, `REAL_SPEND`, `RUNTIME_QUALIFICATION`, `S3_ASSEMBLY`, `SUNF_ASSEMBLY`, `ENFORCE`, `ACC2`, `GEN2`, `CREDENTIAL_USE`, `credential_use`, `publication`, `real_spend`, `runtime`.

Unknown scopes also default to auto-restore. In addition, calling `rejudge_next_tier` on `DESIGN_ONLY_PENDING_GUARDRAIL_VERIFICATION` with `guardrail_verified=false` and `promotion_applied=false` returned `REFERENCE_QUALIFIED_ACTIVE`, bypassing `initial_promotion_gate`.

**Required fix**: normalize and canonicalize scope codes against policy, fail closed to Owner escalation for any unknown/non-same-reference scope, and allow same-scope restoration only from `NEXT_TIER_REJUDICATION_PENDING` with prior guardrail-verified promotion.

### B-04 — Qualified-reference / partial triplet claims are allowed

Adversarial downstream claims `本供件為 qualified-reference` and `本供件為 qualified-reference / TEST_ENV_ONLY` (with no labels supplied) both returned `allowed=true` because the qualified regex excludes hyphenated `qualified-reference`. The triplet must be inseparable.

**Required fix**: treat any qualified/qualified-reference claim missing TEST_ENV_ONLY or non-runtime as a violation and downgrade with an event; add partial-triplet tests.

### B-05 — Direct forbidden-use text forms avoid detection

These forbidden direct-use/citation phrases returned `allowed=true`:

- `本供件用於 SUNF 組裝`
- `本供件用於 S3 組裝`
- `引用 S3 組裝作為前提`
- `本供件用於 enforce 開關`

**Required fix**: widen the detector to all S3/SUNF/enforce/ACC-2/Gen2/publication/spend/credential use and citation forms independent of segment order or trailing evidence words, failing closed.

### B-06 — Label/fingerprint validator gaps

`validate_labels` returned `ok=true` for tampered `content_fingerprint`, tampered `label_bundle_sha256`, tampered `forbidden_uses_text`, and removed G4 `forbidden_uses`. `process_fingerprint_check` also accepted a 127-entry list that duplicated the first entry and omitted the last expected item, accepted a mismatched `state.scope_fingerprint`, and accepted a changed scope/actual pair with no independent scope anchor.

**Required fix**: recompute content fingerprints, label bundle hashes, forbidden-use text/reference, and G4 attachment; enforce exact unique 1:1 label/supply coverage; recompute and compare the anchored scope fingerprint.

### B-07 — Recovery bypasses fingerprint recheck, next-tier rejudge, and initial gate

- `SHADOW_PENDING_REVALIDATION` plus passing shadow metrics restored directly to `REFERENCE_QUALIFIED_ACTIVE` without any fingerprint recheck.
- `NEXT_TIER_REJUDICATION_PENDING` plus passing shadow metrics restored directly to ACTIVE without `rejudge_next_tier`.
- A never-verified pending state expired to `DESIGN_ONLY_EXPIRED_30D` and then restored to ACTIVE with passing shadow metrics, despite `guardrail_verified=false` and `promotion_applied=false`.

**Required fix**: require prior verified promotion for any automatic restore, require fresh fingerprint match after invalidation, require next-tier rejudgment after a trigger, and never auto-activate unverified/pending/expired states.

## Checks performed

| Check | Result | Evidence |
|---|---|---|
| Prior sealed room and pins | PASS | 240/240 body files match; seal manifest `af8e032a…`; tree `4383a82c…`; request `4629aa48…`; v3 `92db40b0…`; additive `b0df618e…`; closure acceptance `8662f2dd…`; Track3 197/197 readback and git refs match |
| Owner directive and acceptance | PASS with B-01 caveat | Quote md/json SHA `0085d5c4…`; one press; two accounts; no signature substitution; scope and G4 fields correct |
| SCOPE-LOCK / 127 labels / G4 / LABEL-STATE | FAIL | Per-item 127 labels valid; G4 2/4 and active 127/2/2 valid; aggregate scope hashes wrong (B-01) |
| Two accounts / policy / shared prefix | PASS | 3 promotion events chain; 1 standing event; receipt self-hash; policy verifier `69/69`; shared receipt 166624 bytes / 138 lines / `1ffe5c2f…` and exact prefix |
| 166 watermarks / residual ledger | PASS | 166/166 flags `NOT_RUN`/false/false; verifier `24/24`; 18 residuals, 17 open, historical R-T2V3-06 only, `closed_by_this_amendment=0`, `blocking_for_exit_count=0` |
| `test_guardrails.py` rerun | FAIL | 25/26, exit 1 (B-02) |
| Independent red-team matrix | FAIL | 41 cases: 24 pass, 17 fail (B-03..B-07) |
| `verify_guardrails.py` and ordering | PASS with test caveat | Pre `ok=true` at `07:13:38Z`; promotion at `07:14:39Z`; final `ok=true` post-promotion at `07:14:51Z`; 12/12 checks; final hashes match current labels/state |
| Forbidden zones / all-MET / cancelled-clause scan | PASS | 0 `all_met=true`; 0 cancelled-clause identifier hits; 0 network/credential/enforce operations |
| Main P07 seal/exit/handoff/shared append | PENDING (non-blocking) | `seal/` empty; EXIT/HANDOFF/CLOSEOUT/MUST-PASS-RESULTS/shared append absent as expected before P07 |

## Non-blocking notes and caveats

- Seal/readback/restore/EXIT/HANDOFF/CLOSEOUT/MUST-PASS-RESULTS/shared receipt append remain main P07 work and are non-blocking in this seat.
- Reviewer is same-model bounded, not cross-family independent and not Owner countersign; runtime hard gate remains closed and `runtime_consumption_allowed=false`.
- Checkpoint/status files are stale after promotion (`CHECKPOINT` still says not promoted; TASKS marks A06/A07 DONE; JIT status RUNNING); main should reconcile them during finalization.
- Test and verify scripts write result files, so reruns used a byte-identical temporary mirror; the actual room was only modified by writing the two review files.
