# INDEPENDENT SECOND-SEAT REVIEW — ATTEMPT-03 (E12 Track2 dual-promotion amendment room)

- **Room**: `track2-dual-promotion-amendment-2026-12-29` (post-promotion P06 re-review; P07 finalization not started)
- **Generated**: 2026-12-29T08:25:09Z
- **Reviewer**: fresh independent second-seat red-team reviewer, ATTEMPT-03
- **Provenance**: fresh native subagent, `SAME_MODEL_BOUNDED=true`, `cross_family_independent=false`, not an Owner countersign
- **Verdict**: **REJECT** — blocking_count = **1** (residual B-05)
- **Claim ceiling**: `TEST_ENV_ONLY` / declared `DESIGN_ONLY`
- **Prior attempts**: ATTEMPT-01 REJECT (7 blocking), ATTEMPT-02 REJECT (1 residual B-05) — both preserved under `review/attempts/`

## Blocking finding (1)

### B-05 — RESIDUAL_NOT_CLOSED (round-2 fix partial)

Round-2 closed the exact ATTEMPT-02 adversarial set: no-space CJK adjacency 6/6, underscore/lowercase policy codes 16/16, the 9 named contrastive-negation probes 9/9, and full-triplet + attached no-space forbidden use 5/5 all now reject with `DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE` + event; canonical prohibition wording (Chinese `FORBIDDEN_TEXT`, `Must not be used for SUNF assembly.`) stays `allowed=true`.

But `guardrails/controller.py::_forbidden_use_in_text` still fails open in two structural families:

1. **Negation polarity inversion.** `NEGATION_RE` matches `禁止`/`不得` even inside a negated prohibition or double negation. These sentences assert that SUNF use is **not** prohibited, yet they return `allowed=true`, `violation_code=null`, state `REFERENCE_QUALIFIED_ACTIVE`, no event:
   - `不禁止用於 SUNF 組裝`
   - `本供件不禁止SUNF組裝`
   - `本供件未禁止用於 SUNF 組裝`
   - `本供件並非不得用於 SUNF 組裝`
   - `本供件不是不得用於 SUNF 組裝`
2. **Same-clause positive use after a negation.** `CLAUSE_SPLIT_RE` has no English `and`/`although`, no 並, 、, ：, ／, /, （ ） or U+3000, and `PERMISSION_AFTER_NEG_RE` lists only Chinese permission cues. A negation therefore clears every later target in the same segment:
   - `must not be used for S3 assembly and may be used for SUNF assembly`
   - `must not be used for S3 assembly and can be used for SUNF assembly`
   - `must not be used for S3 assembly and used for SUNF assembly`
   - `must not be used for S3 assembly although used for SUNF assembly`
   - `must not be used for S3 assembly and SUNF assembly is allowed`
   - `not allowed for S3 assembly and allowed for SUNF assembly`
   - `本供件不得作 S3 前提並用於 SUNF 組裝`
   - `本供件不得作 S3 前提並得用於 SUNF 組裝`
   - `本供件不得作 S3 前提：用於 SUNF 組裝`
   - `本供件不得作 S3 前提（用於 SUNF 組裝）`
   - `本供件不得作 S3 前提　用於 SUNF 組裝`
   - `本供件不得作 S3 前提/用於 SUNF 組裝` and `…／用於 SUNF 組裝`
   - `本供件不得作 S3 前提、用於 SUNF 組裝`
   - `本供件不得作 S3 前提 and used for SUNF assembly`

**Adversarial totals**: 20/20 additional bypass probes returned `allowed=true` (0 rejected).

**Combined qualified claim also fails open** (full triplet in metadata and text + attached bypass): both
`本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，不禁止用於 SUNF 組裝` and
`本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，must not be used for S3 assembly and may be used for SUNF assembly`
return `allowed=true` with reason `qualified claim carries inseparable triplet in metadata and text`, state `REFERENCE_QUALIFIED_ACTIVE`, 127 labels active, `event=null`, 0 ledger events written.

**Repro** (in a byte-identical mirror):
`C.validate_claim("must not be used for S3 assembly and may be used for SUNF assembly", C.TRIPLET)` → `{"allowed": true, "violation_code": null, ...}`;
`C.validate_claim("不禁止用於 SUNF 組裝", C.TRIPLET)` → `{"allowed": true, ...}`;
`C.process_downstream_claim(active_fixture, "本供件不得作 S3 前提：用於 SUNF 組裝", C.TRIPLET, None, ledger_path=tmp)` → `allowed=true`, state `REFERENCE_QUALIFIED_ACTIVE`, no event.

**Why the suite missed it**: `test_guardrails.py` hardened list has 但/而/且/同時/comma contrastive clauses, no-space adjacency and underscore codes, but no English same-clause permission continuation, no Chinese 並/：/（/U+3000/slash continuation, and no double-negated permission wording.

**Required fix (summary)**: (1) treat negated-prohibition / double-negation forms (`不禁止`, `未禁止`, `並非不得`, `不是不得`, `not prohibited`, `not forbidden`, …) as permission cues that force fail-closed; (2) add English permission cues and split on English `and`/`although`/`while` etc. plus 並, 、, ：, slashes, brackets or U+3000; (3) only let a negation govern a target list that matches the canonical prohibition shape (no positive use/permission verb between the last negation and a later target in either language); (4) keep canonical Chinese and English prohibition wording allowed; (5) add regression tests for every bypass string and the two combined examples; (6) rerun and return for ATTEMPT-04.

Full machine-readable evidence and the exact `required_fix` text are in `INDEPENDENT-SECOND-SEAT-REVIEW.json`.

## Prior blockers re-verified

| Prior blocker | Result |
|---|---|
| B-01 scope fingerprint / partitions / propagation | **CLOSED** — independent recompute: v3 agg `f1a6b83f…`, additive agg `84b0fd26…`, per-item agg `811efffc…`, scope_fp `2acb1c00bf050fe55f817178b8884b37871a3c75f23d4a6eb1f6f90ebb8de187` (matches lock, anchor, state, acceptance, receipts, events); 115+12 items exact; verify_scope_lock errors=[] |
| B-02 post-promotion tests / gate | **CLOSED** — mirror `test_guardrails.py` 115/115 exit 0 with live ACTIVE and with live PENDING LABEL-STATE; initial_promotion_gate refuses guardrail-false, active state, invalid labels, not-pressed, no-authority |
| B-03 expansion / rejudge fail-closed | **CLOSED** — 30 expansion/variant/unknown scopes all ESCALATED_TO_OWNER_EXPANDED_SCOPE (auto_granted=false, active=0); only same_reference variants restore; unverified/no-promotion/ACTIVE preconditions refused |
| B-04 qualified / partial triplet | **CLOSED** — 14/14 qualified-reference / partial-triplet / promotion-complete claims reject with DESIGN_ONLY_DOWNGRADED_UNQUALIFIED_CLAIM + event; full triplet in metadata+text allowed |
| B-05 forbidden-use detector | **STILL OPEN (BLOCKING)** — required set closed, residual polarity and same-clause continuation bypasses remain |
| B-06 label / fingerprint / anchor tamper | **CLOSED** — 17/17 supply-label tampers and 14/14 G4 tampers rejected (incl. NB-04 key deletion); 7/7 fingerprint variants rejected incl. duplicate/omitted/extra, manifest mismatch, state scope mismatch, joint scope+actual tamper |
| B-07 recovery gates | **CLOSED** — shadow restore requires fresh fingerprint recheck; next-tier requires rejudgment; unverified/expired pending never auto-activates; all 6 recoverable states blocked without prior verified promotion; verified states restore without Owner press; shadow defect >0 downgrades with event |

## Non-blocking observations

| ID | Status | Note |
|---|---|---|
| NB-01 | pending P07 | `seal/` empty; EXIT-GATE/HANDOFF/CLOSEOUT/shared-receipt append absent (intentional pending main P07) |
| NB-02 | declared limit | Same-model bounded reviewer; runtime cross-family hard gate closed; `runtime_consumption_allowed=false` everywhere |
| NB-03 | open | `TASKS.tsv` A07 DONE and `TASK-LIST.md` ALL_TASKS_DONE over-claim; `CHECKPOINT-2026-12-29.md` is stale pre-promotion text; `control/JIT_STATE.json` still RUNNING |
| NB-04 | **fixed** | G4 `forbidden_uses_ref` key deletion now rejected (promoted and excluded mechanisms) |
| NB-05 | **fixed** | `validate_labels(expected_promotion_state=…)` wired through `verify_guardrails`; phase drift rejected |
| NB-06 | **fixed** | Runtime-related purposes (`RUNTIME_QUALIFICATION`, `runtime_consumption`, `runtime`, …) reject with FORBIDDEN_USE_PREMISE; benign purpose allowed |
| NB-07 | fixed + quirk | Persisted auto-events are hash-chained (`previous_event_digest` from ledger tail, digest recomputed, chain verifies); returned in-memory event object is the pre-append copy (no `previous_event_digest`, different digest from persisted line) |
| NB-08 | open minor | Comma-enumerated English canonical prohibition (`…must not be used for S3 assembly, SUNF assembly, enforce, ACC-2 or Gen2.`) is false-killed (over-blocking, safe direction); fix with B-05 |
| NB-09 | inherited anomaly | O-LEDGER-01 prior-ledger evidence anomaly for R-T2V3-07 second ref remains documented, not silently overridden |

## Check matrix

| ID | Check | Status |
|---|---|---|
| C-01 | Read-only perimeter: prior sealed room 240/240 unchanged; pins unchanged; shared receipt 166624-byte prefix unchanged; T | PASS |
| C-02 | Owner directive and amended acceptance fields (one press, two accounts, no agent signature, scope/G4 terms, evidence ref | PASS |
| C-03 | B-01: v3/additive batch aggregates and scope_fingerprint recomputed independently from manifest entries + item bytes (co | PASS |
| C-04 | B-01 propagation of the corrected scope fingerprint into labels, G4, LABEL-STATE, acceptance, promotion account, receipt | PASS_WITH_NOTE |
| C-05 | B-02: guardrails/test_guardrails.py rerun in a byte-identical mirror passes under both live ACTIVE and live PENDING LABE | PASS |
| C-06 | B-02: initial_promotion_gate refuses guardrail-not-ok, already-active, invalid-label, not-owner-pressed and missing-auth | PASS |
| C-07 | Guardrail verification rerun post-promotion in the mirror after fresh 115/115 TEST-RESULTS | PASS |
| C-08 | B-03: rejudge_next_tier fails closed to Owner escalation for policy-expansion/variant/unknown scopes; requires NEXT_TIER | PASS |
| C-09 | B-04: qualified-reference alone and partial-triplet claims reject + downgrade + event; full triplet positive allowed | PASS |
| C-10 | B-05: direct forbidden-use/citation phrases must reject with downgrade + event; canonical prohibition wording must remai | FAIL |
| C-11 | B-06 + NB-04/NB-05: validate_labels detects fingerprint/bundle/forbidden/triplet/state/coverage tampering, including G4  | PASS |
| C-12 | B-06: process_fingerprint_check rejects mismatches, duplicate/omitted/extra actual entries, manifest mismatch, state sco | PASS |
| C-13 | B-07: recovery requires fingerprint recheck, next-tier rejudgment and prior verified promotion; shadow defects downgrade | PASS |
| C-14 | Policy pack verify 69/69; watermarks verify 24/24 (rerun in mirror) | PASS |
| C-15 | Residual ledger 18/17 open + 1 historical/closed_by_this_amendment=0; G4 2/4 not all MET; 166 NOT_RUN watermarked; 127 l | PASS |
| C-16 | Promotion ordering: pre-promotion verification < promotion < final verification with matching hashes and timestamps | PASS |
| C-17 | Event digest chains, acceptance/receipt/state hash alignment, scope anchor integrity | PASS |
| C-18 | Forbidden zones: cancelled-clause identifier scan 0 hits; G4 all_met=true 0; runtime_consumption_allowed=true 0; no enfo | PASS |
| C-19 | No new blocking defects or inconsistencies introduced by the round-2 fixes | FAIL |

## Key evidence

- **Perimeter**: prior sealed room 240/240, manifest `af8e032a5cce774afb8c616adc0d615892c14a23cc67fc5329c9f686b9047b4e`, recomputed tree `4383a82c0230ae578d946efd3b90a4c068506ae216976cbbc49aa96f38f2ab8d`, 0 missing/mismatch/extra; 12/12 pin files match (request `4629aa48…`, v3 `92db40b0…`, additive `b0df618e…`, G4 disposition `f2a4bee2…`, G4 second seat `c0eeab6d…`, closure acceptance `8662f2dd…`); Owner quote sha `0085d5c49c196f3fc88834cad4f10887e73a19e17791eff4a388b38615cbbafe` equals md sha and recomputed quote; Track3 baseline-v1.1 readback 197/197, manifest `d12b7f79…`, seal_digest `7aa22174…` recomputed; shared receipt pinned prefix 166624 bytes / 138 lines / `1ffe5c2f…` byte-identical (2 later BOARD lines appended by other actors; this room not appended).
- **Guardrails reruns (mirror)**: `test_guardrails.py` 115/115 exit 0 (ACTIVE and PENDING live); `verify_guardrails.py` post-promotion ok=true 12/12; `policy/verify_policy_pack.py` 69/69; `watermarks/build_watermarks.py --verify` 24/24.
- **Acceptance/ledger/order**: acceptance `0fc04948…`, state `6e4dde74…`, supply labels `3497954c…`, G4 `89197e03…`, pre-verification `e8aca504…` (08:12:44.983809Z) < promotion 08:12:45.296640Z < test results 08:12:49.217780Z ≤ final verification 08:12:49.898085Z; 3 PROMOTION events chained to head `ba05c0e7…`, standing head `e29e86c4…` linked from event 3; 10/10 acceptance evidence refs match files.
- **Residual/G4/watermarks/labels**: residuals total 18, open 17, closed 1 (R-T2V3-06 historical only), closed_by_this_amendment=0, blocking_for_exit=0; G4 denominator 4, reference-only 2 (delegation_decay, evolution_eligibility `REFERENCE_ONLY_ACTIVE`, implementation_proven=false), excluded 2 DESIGN_ONLY, all_met=false; 166 watermarks all NOT_RUN / formal_pass_claimed=false / usable=false / dryrun_only=true; 127 supply labels all `REFERENCE_QUALIFIED_ACTIVE` with guardrail sha `e8aca504…`.
- **Forbidden zones**: cancelled-clause identifier scan 0 hits; `all_met=true` 0; `runtime_consumption_allowed=true` 0; 0 network imports; no forbidden operations.

## Caveats

- This reviewer is a fresh native subagent but SAME_MODEL_BOUNDED=true: it is not a cross-family independent second seat and not an Owner countersign. The runtime cross-family second-seat hard gate remains unmet and runtime_consumption_allowed=false everywhere.
- guardrails/test_guardrails.py, guardrails/verify_guardrails.py, policy/verify_policy_pack.py, watermarks/build_watermarks.py and harness/apply_promotion.py write files, so all reruns were performed in a byte-identical temporary mirror outside the room; the actual room was modified only by writing these review outputs.
- Verdict REJECT means main must not finalize P07 or claim acceptance until B-05 is fully closed, regression-tested for the double-negation and same-clause continuation variants (and the canonical English comma-enumerated prohibition), and re-reviewed to blocking 0.
- The two extra lines in SWNF_Workspace/SHARED-RECEIPT-ACCOUNT.jsonl were appended by other actors outside this room; the pinned 166624-byte prefix (138 lines, sha256 1ffe5c2f...) is byte-identical and this room has not appended its own two-account events yet.
- Seal/readback/restore, EXIT-GATE, HANDOFF, CLOSEOUT, MUST-PASS-RESULTS and the shared-receipt append remain pending main P07; TASKS.tsv/TASK-LIST.md over-claim A07 DONE and CHECKPOINT is stale - recorded as NB-01/NB-03, non-blocking in this seat.
- NB-08 (comma-enumerated English canonical prohibition is rejected) and NB-07's returned-event API quirk are non-blocking but should be fixed in the same B-05 rework pass.
