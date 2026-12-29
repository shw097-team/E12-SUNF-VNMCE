# Independent Fresh-Context Review — Round 2 (E12 Track 2 Full v2)

| field | value |
|---|---|
| reviewed_at_local | 2026-12-29T02:21:12+08:00 |
| reviewed_at_utc | 2026-12-28T18:21:12Z |
| review_round | 2 |
| prior_round_ref | `review/ROUND1-REJECTED-INDEPENDENT-REVIEW.json` |
| provenance | `SAME_SESSION_FRESH_CONTEXT_SUBAGENT` (same-session fresh-context subagent, **not** external independent certification) |
| external_independent | `false` |
| model_family_bounded | `true` |
| verdict | **ACCEPT** |
| blocking_finding_count | **0** |

Machine-readable result: `review/INDEPENDENT-REVIEW.json` (same directory).

## 1. What this review is and is not

- This is a same-session fresh-context subagent re-review. It is not an external independent auditor, not an Owner acceptance, and not product qualification. Claim ceilings stay `TEST_ENV_ONLY` / supply ceiling `DESIGN_ONLY` / `owner_acceptance=PENDING_OWNER`.
- No prior conversation was relied on. `HANDOFF-S2-S3.md`, `EXIT-GATE.*`, `CLOSEOUT.md`, `GOAL.md`, `PLAN.md`, `TASKS.tsv` and all self-assessments were treated as claims and checked against raw artifacts.
- `review/RCA-ROUND1.json` was read only as a list of claims to verify; it was **not** used as evidence. Every fix was re-derived from the artifacts and, where practical, re-executed.
- Read-only except this file and `INDEPENDENT-REVIEW.json`. Reruns used `python -B`, `PYTHONDONTWRITEBYTECODE=1`, and temp directories outside the session (removed afterwards).

## 2. Round-1 blocking findings — independent verification

| Round-1 finding | Status | Independent evidence |
|---|---|---|
| **F-01** Track1 envelope `item_count=0` / digest from 0 | **FIXED** | `supply-v2/TRACK1-HANDOFF-ENVELOPE.json` now has `item_count=47`, `effective_count=47`, `raw_valid_count=47`, `manifest_entry_count=47`; `subject_sha256`/`manifest_sha256` equal actual sha256 of `SUPPLY-MANIFEST.json` `f3e304067b339aaa…`; `adapter_digest 690de3dee83aacad…` equals my recomputed `sha256(subject+":47")`; `scaffold/fabric_adapter.py` resolves `effective_count -> raw_valid_count -> len(entries)`; `verify-supply` returned `ok=true`, `entries_checked=47`, `errors=[]`; old envelope archived at `archive/review-round1/TRACK1-HANDOFF-ENVELOPE-item_count0.json`. |
| **F-02** stale 0/0/0 acceptance counts in docs | **FIXED** | `acceptance/AC-166-FINAL-SUMMARY.json` (18:00:21.569319Z) = applicable 35 / PASS 33 / FAIL 0 / NOT_RUN 2, `acceptance_complete_on_frozen_track2_denominator=false`, NOT_RUN ids `AC-E12-R021`, `AC-SUNF-R034`; `EXIT-GATE.json` generated 18:00:21.679661Z (after the summary); HANDOFF §8, EXIT-GATE MP-08 and CLOSEOUT all state 35/33/0/2; MP-08 remains `PENDING_REVIEW_OR_NOT_RUN`. Scan of current .md/.json/.tsv (excluding archive and the historical round-1 review files) finds **no** remaining 0/0/0 acceptance claim. |
| **F-03** gate summary version 2.0.0 | **FIXED** | `SUPPLY-GATE-SUMMARY.json` `gate_version=E12-TRACK2-SEMANTIC-GATE/2.1.0`, `item_count=47`, `final_pass_count=47`; all 47 gate results and all 47 items carry 2.1.0 with `criteria_sha256 4020f3ae…` equal to sha256(canonical `control/SEMANTIC-GATE-SPEC.json`); `harness/finalize_supply.py` imports `GATE_VERSION`; manifest `reports.gate_summary.sha256` matches the actual file; old report preserved at `archive/review-round1/SUPPLY-GATE-SUMMARY-2.0.0.json`. |

Round-1 non-blocking items were also rechecked: N-02 term alignment now quote-only (8/47 aligned, 39/47 pending, old 13/47 substring report archived); N-04 residual schema now uses frozen categories and `[impact, trigger, due_date, compensation]` for all 13 entries; N-05 G4 snapshot note added (two historical hashes remain as annotated snapshots); N-07 diversity report now discloses representation sensitivity (primary effective_n 42, quote-only 47). N-01/N-03/N-06 were unchanged by design or remain post-review steps (see non-blocking findings).

## 3. Independent checks performed

### 3.1 Preflight and owner boundary
- Prior track dir `../track2-e12-decode-2026-12-28`: 847 files, tree sha256 `482b0e95e573…` = recorded preflight fingerprint; immutable 15/15, active 441/441, HANDOFF table 11/11 all re-verified from `CLOSEOUT-RECEIPT.json` and the prior HANDOFF; newest mtime in prior dir is 2026-12-28 23:24:37 (before this session's preflight at 00:17:59).
- Source originals: 66/66 files match `preflight/SOURCE-PIN.json` (hash + bytes), source tree sha256 `b3d638b176b8…`, total 43,448,566 bytes, 0 unresolved locator warnings; no source file mtime after 23:20.
- AES 1.1.2 plugin tree: 824 files, tree sha256 `79ec9ae6adc9…` = recorded fingerprint; no AES file mtime after 23:20 → no AES core edit.
- Track3 baseline: cited manifest/handoff/owner-acceptance-receipt/conflicts-v1.tsv hashes all match actual files; conflicts 16/16 `RESOLVED`. Track2 write-site scan: harness/scaffold only write inside the session dir, temp dirs and the planned shared-receipt append. (One Track3 evidence file was changed by concurrent Track3 activity at 01:26:18 — see N-12.)
- Shared receipt account: 80 rows at first check and 81 at recheck (one row added 2026-12-29 02:20:27 by another session's segment `SWNF-GENIE-L1L2-L3-FLEET-2026-12-28`); **0** Track2-segment rows (`E12-TRACK2-FULL-2026-12-28`) appended yet; `seal/` does not exist at review time.

### 3.2 Scaffold CLI, E2E, fail-closed, tests
- `scaffold/cli.py version` → scaffold 2.0.0 / gate 2.1.0; `verify-supply` ok (47 entries, 47 unique quotes, hash-chain ok, tail `e939bfc6…`); `verify-ledger` ok (47 receipts); `verify-value-field` ok (47 items, 0 applicable, 0 violations).
- `decode-span` (P-B01 / NON_EQUIVALENCE_GUARD / line 2945) run twice into separate temp dirs: identical item sha256 `d00f0bbb…` and identical gate `output_digest 917600cd…`, matching `evidence/E2E-RUN.json`. Deferred profile P-D11 → exit 2, `FAIL_CLOSED_CLI_ERROR … P-D11`, zero files written.
- `python -B -m unittest discover -s harness/tests` → 12/12 OK. Consumer registry: 27 declared, 19 used by supply, 0 missing, 0 pin mismatches, all callable, file pins match; `REMOVAL-CONDITIONS.json` present and hard-coded.

### 3.3 Supply v2, gate, sides
- Manifest: 8/8 report hashes match; all 47 entry `item_sha256`/`gate_result_sha256` match files; format ref hash matches.
- All 47 items: required fields present; source line slice text equals `quote_text`; `quote_sha256` and `source_sha256` recomputed match; 47 unique quotes and 47 unique locators; consumer path/symbol/pin/version/interface match real files and registry; clause_refs (39 distinct) all resolve in the sealed library; ceilings all TEST_ENV_ONLY / DESIGN_ONLY / PENDING_OWNER with dual_promotion/authority/release false; `value_field_guard.applicable=false` and weight 0 for 47.
- **Independent gate recomputation** (`scaffold.semantic_gate.gate_item`) for all 47 items reproduces stored `final_verdict` and `output_digest` **47/47**; all gate results FINAL_PASS, gate_version 2.1.0, criteria hash = frozen spec.
- Ledger: 47-entry hash chain recomputes clean; each entry's input/output digest matches the stored gate result; subjects = the 47 candidate ids.
- Batches: BATCH-01-40 (40) + BATCH-02-7 (7) match manifest ids and BUILD-REPORT hashes; TARGET-74 receipt states raw 47 / effective_n 42 / UNKNOWN; v2 supersedes v1 and v1 is preserved (v1 manifest/receipt hashes recorded, prior dir unchanged).

### 3.4 Anti-template negative tests (rerun by reviewer)
- Deterministic mutations: **846 tested / 846 killed = 1.0**, 18 classes, 0 survivors (per-class counts match stored report).
- v2 shuffles: 4 classes × 47 tested, all 47 rejected, overall pass rate **0.0**, `all_rejected=true`.
- v1 shuffle negative: rerun of `harness.run_adversarial.run_v1_shuffle` → old structural gate **74/74 FINAL_PASS**, v2 semantic gate **74/74 REJECT**; per-item old verdicts identical to stored evidence; gen1 source files/mtimes unchanged.
- Hidden set: sha256 `a9e6fe8e…` matches seal, 30 cases (24 known-bad + 6 positive controls), self-audit ok; schema mismatch with final gate is disclosed (R-T2V2-10), not presented as a 30/30 gate run.

### 3.5 AMBP continuation, 11+1 coverage, D2
- Sealed clause library (390 entries = 166 REQ + 166 AC + 46 WP + 12 OH) unchanged; additive clauses (3 REQ + 3 AC) are separate, not written into the sealed library; none of the 47 items reference additive ids.
- 2 continuation batches (40 + 7 = 47); all batch clause refs resolve; five-of-five fields on all 47 items.
- 11+1: 8 verified route-contract cells + 4 typed deferrals (P-B07, P-D09, P-D10, P-D11), binding UNBOUND, deadline **2027-01-15**; unprocessed cells 0; D2 mapped 8/12, NO_MAPPING 4/12 = 0.3333333333333333.

### 3.6 Diversity, dictionary, value-field
- Independent clustering (TF CJK 2/3-gram + ASCII cosine, union-find, threshold 0.65): **42 clusters**, max cluster 4, max share 0.0851063829787234, effective_n 42; quote-only 47; threshold sensitivity 0.55/0.6/0.65/0.7/0.75/0.8 = 33/40/42/44/44/46 — matches report. 47 < 74 → honest UNKNOWN, no padding.
- Dictionary: 356 rows (56 V5.5_A1 + 300 V4 inherited) vs declared 360 (shortfall 4 disclosed); 335 unique surface terms; **356/356** entries re-checked: term occurs at recorded source line; 4 corpus pinned file hashes match; 9 core overlay terms; HY-LTK candidate-only.
- Term alignment: 8/47 aligned with matches genuinely present in verbatim quote text (e.g. Swarm, Profile, 獨立, NO_DEAL); 39/47 `NEW_TERM_PENDING_REVIEW`.
- Value-field: sealed library has **0** explicit Φ_德/value-field/價值協議 terms (I searched the library directly); additive 3 REQ + 3 AC exist; `enforce_value_field` implements gate/deduction/reviewer-fail, unit test with P-B04 `VALUE_FIELD_GOVERNANCE` passes and a negative guard fails, weight 0; final supply applicability 0/47 is disclosed (R-T2V2-11).

### 3.7 G4, E1, second seat
- G4: 4 mechanisms, 5 T1/T2 candidate anchors; all `claim_ceiling_after=DESIGN_ONLY`, `dual_promotion_allowed=false`, second-seat anchor quality review PENDING, Owner countersign PENDING_OWNER; no self-promotion; strict original-window fallback documented. Recorded raw-file hashes 11/11 recomputed match; 28/30 snapshot file entries current, 2 stale ones annotated (N-05). External pages not re-fetched (N-11).
- E1 HOLON: `NOT_RUN` (0/12 groups, 0/4 drills), `local_simulation_used=false`, `E1_PROMOTION_ELIGIBLE=false`, shared Go 0; honest. Residual R-T2V2-03 present.
- Second seat: raw artifacts confirm model observed `deepseek-v4.1-flash` in both passes; raw sha256 bindings match; sealed sample sha `85021ca658c1…` unchanged between first pass and recheck (not replaced); first pass real 20/20, bad 8/10 (2 misses retained); recheck real 16/20, bad 10/10 (4 false rejects retained with reasons); failures recorded in residuals R-T2V2-04 and HANDOFF §9. 3 invocations, reported cost 0.064924+3.937972+4.249797 = **8.252693 USD** (usage accounting, not a purchase).

### 3.8 166 AC, 12 OPEN_HOLD, residuals, cost
- `AC-166-FINAL-STATUS.tsv`: 166 rows; `status_at_freeze=NOT_RUN` 166/166 preserved; `executable_ac_test_exists=false` and `per_case_result_receipt_exists=false` 166/166; applicable 35 = PASS 33 + FAIL 0 + NOT_RUN 2; 131 NOT_IN_TRACK2_SCOPE; formal product acceptance not claimed. Traceability 166 rows, 0 mismatches vs status (final result / requirement / test id).
- OPEN_HOLD: 12 / closed 0. Residuals: 13 entries, all categories in frozen list, all four fields non-empty, all `PROPOSED_OPEN_NOT_ACCEPTED`.
- Cost ledger: local WU 8819 ≤ 12000 (components sum to 8819), shared Go 0, external purchase 0, publications 0, UAC 0. No promotion overclaim found in any current artifact (only the deliberate bad control in SPOT-SAMPLE and Track3's own session status string).

### 3.9 Docs vs current acceptance summary
- HANDOFF/EXIT-GATE/CLOSEOUT/README were composed after `AC-166-FINAL-SUMMARY.json` and match it (35/33/0/2); MP-08 pending; MP-09 pending (review did not exist at composition); overall `TRACK2_V2_DRAFT_PENDING_REVIEW`, final_status `TRACK2_V2_IN_PROGRESS`. This matches the expected pre-acceptance state. Residuals are disclosed in §11 of HANDOFF and in the ledger.

## 4. Non-blocking findings (record only; none blocks ACCEPT)

| ID | Issue (short) | Disposition |
|---|---|---|
| N-01 | EXIT-GATE MP-10 / `seal.status` use past-tense `SEAL_EXECUTED_…` strings and CLOSEOUT lists `seal/…` paths while no seal exists yet. Overall gate is `TRACK2_V2_DRAFT_PENDING_REVIEW` and TASKS T16 is `READY_FOR_SEAL`, so completion is not claimed overall — but the labels should be refreshed after the real seal. | note_only |
| N-02 | +1 `independent_acceptance` still flags `independent_of_maker=true` / `independent_of_checker=true` for a same-process deterministic rule acceptor (round-1 N-01). Bounded by `LOCAL_DETERMINISTIC_PLUS1_ACCEPTOR`, `same_host_bounded`, `GATE_RULE_NOT_OWNER`, `PENDING_OWNER`, `FINAL_PASS_LOCAL_TEST_ENV_ONLY`. | record_as_residual |
| N-03 | Decoded prose (`decoded_rule`/`invariant`/`boundary`/`failure_modes`) is a uniform generated sentence shell across all 47 items; per-item content is the verbatim quote fragments, mechanism model, consumer and falsifiers. Disclosed as R-T2V2-13 (UNRESOLVED_FINDING) and in the provisional audit summary — not presented as bespoke prose. | record_as_residual |
| N-04 | 33 applicable PASS are aggregate Track2-scoped local checks mapped to AC ids (some thematic stand-ins), not per-clause executable AMBP tests; all 166 keep `executable_ac_test_exists=false`. Disclosed R-T2V2-08. | record_as_residual |
| N-05 | G4 research JSON keeps 2 stale research-time input hashes (SOURCE-PIN 82182759…/16431 vs actual bb0ed6de…/15792; TASKS.tsv ac7ebcb6…/5787 vs actual e0f84db3…/6492) now annotated as snapshot-only; note forward-references `seal/SEAL-MANIFEST.json`. | note_only |
| N-06 | `AMBP-CONTINUATION.sealed_library.total_entries=332` (REQ+AC only) vs library `total_clause_entries=390`; HANDOFF says 390. Label imprecision, both traceable. | note_only |
| N-07 | `TASKS.tsv` depends_on typo `TO2` instead of `T02`; `control/DAG.tsv` is correct. | note_only |
| N-08 | `scaffold/__pycache__` has 3 stale `.pyc` (01:23:04, before later source edits); seal excludes pycache/.pyc though manifest_scope text says "all files … except seal/". | note_only |
| N-09 | Second-seat spot check not clean and not on final renumbered items; 4 recheck false rejects answered via GATE v2.1 + audit trim + renumbering rather than a second-seat retest; v1-spec rejection partly schema-driven. Disclosed R-T2V2-04 / R-T2V2-10. | record_as_residual |
| N-10 | `PROVISIONAL-AUDIT.json` (74→47 selection) has no model/provenance metadata; treated as internal selection record (selection is consistent: 47/47 audit-PASS ids). | note_only |
| N-11 | G4 external candidate pages (5 anchors) not re-fetched here; only internal raw-file hash consistency rechecked. G4 stays DESIGN_ONLY, so no promotion is treated as established. | note_only |
| N-12 | Environment: Track3 `evidence/residual-ledger.json` modified by concurrent Track3 activity at 01:26:18; not Track2 (no write path; all cited Track3 hashes still match). | note_only |
| N-13 | `holon/E1-HOLON-RESULT.json` residual uses `trigger_condition` instead of frozen `trigger`; ledger R-T2V2-03 conforms. | note_only |

## 5. Verdict and rationale

**ACCEPT — 0 blocking findings (round 2).**

- The three round-1 blocking defects are all demonstrably fixed in the artifacts (not just in the RCA note) and survive independent recomputation/rerun.
- Every remaining substantive gap (effective_n 42 < 74 unknown; G4 DESIGN_ONLY pending countersign; E1 NOT_RUN; second-seat not clean / pre-trim sample; 166 formal AC not run; 12 OPEN_HOLD; template sentence shell; value-field 0/47; dictionary 356/360; term alignment lexical-only; hidden-set schema mismatch; same-session review not external; plus1 local acceptor) is honestly declared with residual entries carrying `impact`/`trigger`/`due_date`/`compensation`.
- Claim ceilings are respected throughout: `TEST_ENV_ONLY` local evidence, `DESIGN_ONLY` supply ceiling, `owner_acceptance=PENDING_OWNER`, `dual_promotion_allowed=false`, no product acceptance, no shadow measurement, no publication/spend/credentials, no SUNF assembly, no ACC-2/Gen2.
- The single most visible wording problem (N-01: pending-seal status labels) does not make the state false at the document level (overall status is draft/pending-review and T16 is READY_FOR_SEAL), and it is expected to be replaced when the post-review seal actually runs. It is recorded so the orchestrator does not treat these strings as evidence of a completed seal.

## 6. Post-review sequence expected from the orchestrator (not performed here)

1. Rerun acceptance with this ACCEPT in place; `AC-E12-R021` and `AC-SUNF-R034` should flip to PASS (expected 35 PASS / 0 FAIL / 0 NOT_RUN).
2. Recompose docs (`harness/finalize_closeout.py`) so HANDOFF/EXIT-GATE/CLOSEOUT show the rerun counts and the review verdict with provenance `SAME_SESSION_FRESH_CONTEXT_SUBAGENT` / `external_independent=false`.
3. Run seal/restore (`harness/seal_restore.py`), then recompose/update EXIT-GATE so MP-10 shows the sealed state (`PASS_BY_SEAL_MANIFEST_AND_RECEIPT`) and the seal block no longer reads as pending-branch `EXECUTED` strings (N-01).
4. Append only the Track2 segment to `SWNF_Workspace/SHARED-RECEIPT-ACCOUNT.jsonl` and land `seal/SHARED-RECEIPT-ACCOUNT-APPEND.json`; confirm prefix unchanged and 2 rows appended.
5. Keep archived round-1 review files, the prior `track2-e12-decode-2026-12-28` directory, source originals, AES core, Track1 GENIE/fabric, Track3 baseline and SUNF assets untouched. Stop at the stop point; dual promotion / ACC-2 / Gen2 / SUNF assembly remain pending Owner authorization.

## 7. Limitations of this review

- Same-session fresh-context subagent, not external independent certification; model-family bounded.
- No network: external G4 anchors were not re-fetched; only internal hash consistency was checked.
- Seal, restore rerun and shared-receipt append are post-review and were not executed or verifiable at review time.
- Semantic judgement of mechanism-to-quote entailment is human-style reading plus the deterministic gate; a few mappings look loose but are within the declared DESIGN_ONLY/TEST_ENV_ONLY boundary and residuals.
- Absence of outside-session writes is supported indirectly (prior tree hash, source pin, AES tree hash, shared-account row count, write-site code scan), not proven absolutely; one concurrent Track3 file change was observed and attributed to Track3.
- Full recomputation metrics, artifact list, commands and provenance flags are in `review/INDEPENDENT-REVIEW.json`.
