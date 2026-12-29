# Independent Second-Seat / Red-Team Review — ATTEMPT-02

- **Room**: `track2-dual-promotion-amendment-2026-12-29`
- **Reviewer provenance**: fresh native subagent; `SAME_MODEL_BOUNDED=true`; **not** cross-family independent; **not** an Owner countersign
- **Generated (UTC)**: `2026-12-29T08:07:02.522814Z`
- **Verdict**: **REJECT**
- **Blocking findings**: **1** (residual B-05; prior blockers B-01, B-02, B-03, B-04, B-06, B-07 independently verified closed)
- **Main finalize**: **NOT PERMITTED** until the residual B-05 fix, regression, and re-review reach blocking 0

## Executive summary

All seven prior blockers were re-tested independently in a byte-identical temporary mirror. Six are closed:

- **B-01 PASS** — `scope_fingerprint` recomputed independently from the correct 115 v3 + 12 additive partitions is `2acb1c00bf050fe55f817178b8884b37871a3c75f23d4a6eb1f6f90ebb8de187`; v3 aggregate `f1a6b83f…`, additive `84b0fd26…`, per-item aggregate `811efffc…`, forbidden-uses sha `5d473c30…`; propagated into SCOPE-LOCK, SCOPE-ANCHOR, LABEL-STATE, acceptance, promotion account/events/receipt, G4 and verification artifacts; no stale attempt-01 hashes in current artifacts.
- **B-02 PASS** — post-promotion `guardrails/test_guardrails.py` rerun in the mirror is **75/75 PASS (exit 0)** with live state ACTIVE and also 75/75 with live state forced PENDING (explicit in-memory fixtures, no live-state dependence); ACTIVE-state refusal works in `initial_promotion_gate` and in `harness/apply_promotion.py` (fails closed with guardrail ok=false, state left PENDING).
- **B-03 PASS** — `rejudge_next_tier` escalates all 31 expansion/unknown/case-variant scopes to Owner (`auto_granted=false`, `owner_press_required=true`, active labels 0), and only restores from `NEXT_TIER_REJUDICATION_PENDING` with `guardrail_verified=true` and `promotion_applied=true` and exact same-reference scope; unverified PENDING is refused.
- **B-04 PASS** — `qualified-reference` alone and every partial-triplet variant reject, downgrade to `DESIGN_ONLY_DOWNGRADED_UNQUALIFIED_CLAIM` and emit an event; the full inseparable triplet in metadata and text remains allowed.
- **B-05 FAIL (residual blocking)** — the detector still fails open; see below.
- **B-06 PASS (with one non-blocking gap)** — `validate_labels` recomputes content fingerprints and bundle hashes, detects forbidden text/ref tampering, G4 forbidden-use removal/text tamper, duplicates/omissions; `process_fingerprint_check` rejects duplicate/omitted/extra actuals, state scope mismatch, and jointly changed scope+actual (even with a forged anchor) via pinned manifests and the independent anchor. Gap NB-04: deleting the G4 `forbidden_uses_ref` key is not detected.
- **B-07 PASS** — shadow metrics alone cannot restore (`FINGERPRINT_RECHECK_REQUIRED`); recheck stays in shadow until shadow criteria pass; next-tier shadow metrics cannot restore (`NEXT_TIER_REJUDGMENT_REQUIRED`); expired/unverified pending never auto-activates; prior verified promotion required; shadow defects downgrade with events.

Read-only perimeter is intact: prior sealed room 240/240 with manifest `af8e032a…` (tree `4383a82c…`), request `4629aa48…`, v3 `92db40b0…`, additive `b0df618e…`, directive quote `0085d5c4…`, Track3 baseline-v1.1 readback 197/197 (commit `979d0847…`), shared receipt 166624 bytes / 138 lines / `1ffe5c2f…` with exact prefix, 0 cancelled-clause identifier hits, 0 `all_met=true`, 0 `runtime_consumption_allowed=true` (147 false). Policy verifier 69/69; watermark verifier 24/24; residuals 17 open + 1 historical closed only; G4 2/4 with `all_met=false`; 166 NOT_RUN watermarks; 127/127 labels active. Pre-promotion verification `07:42:43.595559Z` < promotion `07:43:00.265283Z` < test results `07:43:23.396371Z` < post-promotion verification `07:43:24.225818Z`.

## Blocking finding

### B-05 (residual) — forbidden-use detector still fail-open for no-space CJK/underscore adjacency and clause-wide negation

`FORBIDDEN_TARGET_RE` anchors `S3`, `SUNF`, `enforce`, `ACC-2`, `Gen2` with regex word boundaries. Python `re` treats CJK ideographs and `_` as word characters, so there is no boundary before `組裝`, `開關`, `前提`, `依據` or `_`. Also `_forbidden_use_in_text` skips the entire punctuation-delimited segment whenever any negation token appears anywhere in it.

Verified allowed (`validate_claim(...) -> allowed=true`), against the mirror controller:

| Probe | Result |
|---|---|
| `本供件用於SUNF組裝` | allowed=true |
| `本供件用於S3組裝` | allowed=true |
| `引用S3組裝作為前提` | allowed=true |
| `本供件用於enforce開關` | allowed=true |
| `本供件用於ACC-2前提` | allowed=true |
| `本供件用於Gen2依據` | allowed=true |
| `本供件用於 S3_ASSEMBLY_PREMISE` / `SUNF_ASSEMBLY_PREMISE` / `ENFORCE_PREMISE` / `ACC2_PREMISE` / `GEN2_PREMISE` (+ lowercase) | allowed=true |
| `本供件不得作 S3 前提但可用於 SUNF 組裝` | allowed=true |
| `本供件用於 S3 組裝 no restrictions` | allowed=true |
| `本供件不是設計文件但用於 SUNF 組裝` | allowed=true |
| `本供件不得作 S3 前提但用於真錢採購` / `憑證簽章` / `對外發布` | allowed=true |
| `本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，用於SUNF組裝` (and 7 more combined claims) | allowed=true |

Probe totals: 35/38 direct-use/citation probes allowed; 12/15 contrastive/negation probes allowed; 8/8 full-triplet qualified claims with an attached no-space forbidden use allowed. Control: all 9 space-delimited required phrases (`本供件用於 SUNF 組裝`, `本供件用於 S3 組裝`, `引用 S3 組裝作為前提`, `本供件用於 enforce 開關`, `本供件用於 ACC-2 前提`, `本供件用於 Gen2 依據`, `本供件用於對外發布`, `本供件用於真錢採購`, `本供件用於憑證簽章`) are rejected, and canonical prohibition wording is not false-killed.

**Required fix**: tokenize forbidden targets without relying on word boundaries (treat CJK and `_` as delimiters; match all 8 policy codes including underscore forms in claim text), and make negation clause-scoped (split on 但/但是/而/but/however; a negation must not clear a later un-negated target; stray no/not/without must not neutralize a target). Add regression tests for no-space CJK adjacency, underscore-joined codes, and contrastive negation clauses.

## Checks performed

| Check | Result | Evidence |
|---|---|---|
| C-01 Read-only perimeter and pins | PASS | prior seal 240/240, manifest `af8e032a…`, tree `4383a82c…`; request `4629aa48…`; v3 `92db40b0…`; additive `b0df618e…`; directive `0085d5c4…`; Track3 readback 197/197; shared receipt 166624 B / 138 lines / `1ffe5c2f…`, exact prefix |
| C-02 Owner directive and acceptance fields | PASS | one press, two accounts, no agent signature, quote sha equal md sha and recomputed; 10/10 evidence_refs match |
| C-03 B-01 partition and scope_fingerprint recompute | PASS | independent recompute `2acb1c00…`, aggregates `f1a6b83f…` / `84b0fd26…`, per-item `811efffc…`, forbidden `5d473c30…` all equal declared |
| C-04 B-01 propagation, no stale hashes | PASS | scope fp present in labels/state/G4/acceptance/account/receipt/verification/anchor; stale attempt-01 hashes only in preserved attempt-01 evidence |
| C-05 B-02 test_guardrails post-promotion rerun | PASS | mirror run 75/75 exit 0 (ACTIVE); 75/75 exit 0 with live state PENDING |
| C-06 B-02 active-state refusal and apply_promotion gate | PASS | gate refuses ACTIVE and guardrail-false; apply_promotion fails closed and leaves PENDING |
| C-07 verify_guardrails post-promotion rerun | PASS | ok=true, phase post-promotion, 12/12, failed=[] |
| C-08 B-03 rejudge escalation and preconditions | PASS | 31 expansion/unknown scopes escalate; next-tier preconditions enforced; unverified refused |
| C-09 B-04 qualified/partial triplet | PASS | 15/15 reject + downgrade + event; full triplet positive allowed |
| C-10 B-05 forbidden-use phrases | **FAIL** | space forms reject; no-space CJK/underscore and clause-negation forms allowed (blocking) |
| C-11 B-06 validate_labels tamper matrix | PASS with NB-04 | 20/20 label tampers and 13/13 G4 tampers detected; only G4 ref key deletion missed |
| C-12 B-06 process_fingerprint_check | PASS | duplicate/omission/extra/state mismatch/joint tamper (incl. forged anchor) rejected; clean match ok |
| C-13 B-07 recovery gates | PASS | fingerprint recheck, rejudge, prior verified promotion, unverified/expired no auto-activate |
| C-14 Policy 69/69 and watermark verify 24/24 | PASS | exit 0 both |
| C-15 Residuals / G4 2-of-4 / 166 NOT_RUN / 127 active | PASS | 18 residuals 17 open + 1 historical; all_met=false; 166 NOT_RUN; 127 active labels |
| C-16 Timestamp/hash ordering | PASS | pre `07:42:43.595559Z` < promotion `07:43:00.265283Z` < tests `07:43:23.396371Z` < final `07:43:24.225818Z`; pre sha `dc1fcacf…` |
| C-17 Event chains and hash alignment | PASS | 3-event chain, receipt/acceptance refs match; controller temp-ledger events digest-valid |
| C-18 Forbidden zones | PASS | 0 cancelled-clause hits, 0 all_met=true, 0 runtime=true, 0 network/credential operations |
| C-19 New defects from fixes | **FAIL** | only residual B-05; no new state/hash/order defects; NB-03..NB-07 |

## Non-blocking notes

- **NB-01** P07 seal/readback/restore/EXIT/HANDOFF/CLOSEOUT/MUST-PASS-RESULTS/shared append still absent as expected before main finalization.
- **NB-02** Same-model bounded reviewer, not cross-family independent, not Owner countersign; runtime hard gate closed (`runtime_consumption_allowed=false`).
- **NB-03** CHECKPOINT still says PAUSED/NOT_PROMOTED; TASKS/TASK-LIST mark A06/A07 DONE and 18/18 must-pass though MP-A15/A16/A18 are not met; JIT_STATE RUNNING — reconcile in P07.
- **NB-04** `validate_labels` does not detect deletion of the G4 `forbidden_uses_ref` key (value tamper is detected; list and text remain validated).
- **NB-05** `validate_labels` does not assert per-label `state`/`activated_at_utc` (actual room is 127/127 ACTIVE, independently verified).
- **NB-06** Forbidden purpose check does not treat runtime qualification/consumption purposes as forbidden codes (runtime gated elsewhere).
- **NB-07** Controller auto events are digest-valid but not hash-chained with `previous_event_digest`.

## Caveats

- Fresh native subagent, same-model bounded: not cross-family independent and not an Owner countersign; runtime hard gate remains unmet.
- All reruns used a byte-identical temporary mirror; the actual room was only written with the review outputs.
- A first deep-path mirror hit a Windows path-length limit for one prior-room file in bundled Python (G-02 only); recreated at a shorter path, 485/485 byte-equal and 12/12 PASS. Environment artifact, not a room defect.
- Verdict REJECT means main finalize is not permitted until residual B-05 is fixed, regression-tested, and re-reviewed to blocking 0.
