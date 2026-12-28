# Gen1 Module Contract (Main canonical integration)

All modules live under `src/swngenie/` and import `swngenie.common`. Python 3.12 stdlib + pytest/FTS5.
Each module must be deterministic, no network, no writes outside its own data paths, no UAC, and must
label evidence `TEST_ENV_ONLY`. Refusals are typed envelopes:
`{code, phase, subject_ref, reason, evidence_ref, retryable}` (see G0-03).

## PAVE — `pave.py`
Exports: `TypedRefusal`, `fail(code, phase, subject_ref, reason, evidence_ref="", retryable=False)`,
`compile_intent_card(...)`, `validate_intent_card(card)`, `make_decision_record(...)`,
`validate_decision_record(record, card)`, `evaluate_erc(basis, p0_closed=True)`,
`issue_lease(...)`, `validate_lease(lease, now_step=0)`, `grant_intersection(...)`,
`cel_eval(expression, context)` (safe expression subset, no eval),
`intercept_table(action, table, context)`, `intercept_cel(expr, context)`,
`two_point_intercept(...)`, and append-only in-memory `PaveBook`.
Titles/status must match G0-03 (`PAVE-INTENT-CARD/1`, `PAVE-DECISION-RECORD/1`,
`PAVE-ERC-FOUR-STATE/1`, `PAVE-CAPABILITY-LEASE/1`, `PAVE-GRANT-INTERSECTION/1`).

## IOEL — `ioel.py`
SQLite `ExecutionJournal(db_path)`; methods:
`begin_attempt(mission_id, workorder_id, idempotency_key, cost_units=0, payload=None)`,
`complete_attempt(idempotency_key, outcome, payload=None)`,
`mark_unknown(idempotency_key, reason)`, `reconcile(idempotency_key, status)`,
`retry(idempotency_key, new_idempotency_key=None)`, `replay(idempotency_key)`,
`recover(mission_id)`, `write_handoff(...)`, `verify_handoff(handoff)`.
No completion verdict; statuses are execution-only (`STARTED/EXITED/INTERRUPTED/NOT_APPLIED/UNKNOWN`).
Replaying an idempotency key never double-charges. `retry` only after `NOT_APPLIED` or reconciled
`NOT_APPLIED`; `UNKNOWN` must reconcile first. Cold start = new instance over same DB resumes.

## CAME — `came.py`
SQLite FTS5 `MemoryStore(db_path)`; methods:
`write_gate(proposal, acceptance=None, now=None)`, `query(text, as_of=None, limit=10)`,
`build_manifest()`, `verify_manifest(manifest)`, `expire(now=None)`,
`authorize_from_memory(*args)` (always typed refusal).
Unaccepted writes go only to quarantine with 30-day expiry (`shared=false`); shared write needs
accepted ERC receipt. Every entry carries provenance, as-of/TTL, manifest digest. Memory never derives
permission. FTS5 recall test required.

## SPFR — `spfr.py`
`project(truth_events, out_dir)` writes deterministic read-only projection (`projection.json`,
`view.md`, `nameplates.json`). `projection_digest(out_dir)`, `delete_projection(out_dir)`,
`rebuild(truth_events, out_dir) = project`. Nameplates are labels with `permissions=[]`,
`token=null`, `lease_digest` only, `authoritative=false`. Owner accept/reject is read from truth
ledger events; SPFR cannot write/transition it.

## LAFE — `lafe.py`
`SeatRegistry`, `QuotaLedger` (weekly 55/20/15/10; reserve untouchable; trial off-peak only;
typed 429/circuit), `MeasureFour` (ONLY keys `CAR`, `spawn_load_fee`,
`checker_handling_minutes`, `wall_hits`; extra key -> typed refusal), `resident_budget()`.
Constants: LAFE resident <=1, total <=4, phase1 plan=3, self-hosted services=0; seat 2 role
restricted to checker/RCA/takeover. `promotion_gate(metrics20)` and `retirement_gate(two_gens)`.

## GATE — `gate.py`
Real 4+1 runner. Reuse the frozen Gen0 schema/validator by reading (not modifying)
`.../Gen0/gate/four_plus_one_gate.schema.json` and `validate_gate.py`.
Exports `audit_gate_case(case)`, `run_gate_candidate(candidate_bundle)`,
`calibrate_checker(labeled_cases)`, `build_known_bad_set()`, `build_holdout_set()`,
`verify_set_separation(manifest)`, `record_g4_search(prereg, results)`,
`run_plus1_experiment(candidate, experiment_fn)`, `wilson` helpers.
Calibration floor 74; release requires Wilson95 upper <= 0.05; uncalibrated -> `UNCALIBRATED`
and cannot sole-release. known-bad & holdout separated, full rerun, zero misses.
G4: pre-registered window+queries, support/counter/no-anchor triage, phi/religion appendix.
4/4 gives +1 eligibility only; +1 must run A experiment + independent acceptor != maker/checker.
Cost funnel per stage with kill rate.

## E12 / EXTRACTION — `e12.py`, `extraction.py`
E12: candidate four contracts (intent/scope/acceptance/budget), gate receipt, ACC-0 registration only
(no ACC-1/ACC-2), receipt completeness 100%, register-only no blocking. Write only under
`evidence/e12/` and `artifacts/e12/`.
Extraction: read-only E0/L1 TSV; SQLite/JSON baseline v1 candidate covering all 6,918 IN_SCOPE rows;
registry schema, disposition classification, completeness gate, source hash invariance; trial pool
off-peak selection only; write under `baseline-v1/` and `evidence/extraction/`.

## MAKER — separate workspace `GENIE MAKER_Workspace/gen1/`
Thin four: A intent compiler, admitted source registry, SBB reuse envelope, A→B handoff contract,
COMPOSE orchestrator. Output only `CANDIDATE_ONLY`/`HANDED_OFF`; never accepted/done; no OS-level
ARTIFICIAL claim. 10-intent pilot with one-shot grouping/touches/return rate + Wilson CI, labelled
`PILOT_ONLY_NOT_CERTIFIED`; real SBB reuse hashes from actual files. Write only under MAKER gen1.
