# INDEPENDENT REVIEW — E12 Track2 full v2

> Provenance: `SAME_SESSION_FRESH_CONTEXT_SUBAGENT`; `external_independent=false`; `model_family_bounded=true`; `maker_reasoning_provided=false`. This is a fresh-context same-session review, not external independent certification or owner acceptance.

## Verdict

**REJECT** — 3 blocking findings.

The substantive supply, scaffold, coverage, G4/E1 disposition, second-seat spot-check evidence, residual ledger, and boundary containment are largely real and internally documented, but the delivered artifact set contains factual inconsistencies that make it false as currently composed. The strict verdict rule requires zero false/unverifiable claims for ACCEPT.

## Blocking findings

### F-01 — Track1 handoff envelope reports `item_count: 0` instead of 47

- `supply-v2/TRACK1-HANDOFF-ENVELOPE.json` has `item_count: 0` and `adapter_digest: 3aaa8201...`, which is `sha256(subject_sha256 + ":0")`; with 47 items the digest would be `28d01f07...`.
- `supply-v2/SUPPLY-MANIFEST.json` has `effective_count: 47`, `raw_valid_count: 47`, and 47 `entries`; `scaffold/cli.py verify-supply` verified 47 entries.
- Cause is visible in `scaffold/fabric_adapter.py`: `to_handoff()` reads `supply_manifest.get("item_count", 0)`, but the manifest uses `effective_count`/`raw_valid_count`. `harness/finalize_supply.py` writes the envelope.

**Required fix:** regenerate the envelope with `item_count=47`, recompute `adapter_digest` and bound hashes, rerun verification, and include it in the post-review seal.

### F-02 — HANDOFF/EXIT-GATE/CLOSEOUT carry stale acceptance counts

The raw final acceptance artifacts say:

- `acceptance/AC-166-FINAL-SUMMARY.json`: applicable denominator **35**, PASS **33**, FAIL **0**, NOT_RUN **2**, `acceptance_complete_on_frozen_track2_denominator=false`.
- `acceptance/AC-166-FINAL-STATUS.tsv`: 33 PASS and 2 NOT_RUN (`AC-E12-R021`, `AC-SUNF-R034`, both waiting on the independent review).

But `HANDOFF-S2-S3.md` §8, `EXIT-GATE.json` MP-08, `EXIT-GATE.md` MP-08, and `CLOSEOUT.md` all state **PASS 0 / FAIL 0 / NOT_RUN 0**. The documents were generated at `2026-12-28T17:22:35Z`, before `AC-166-FINAL-SUMMARY.json` was generated at `2026-12-28T17:23:58Z`.

**Required fix:** regenerate these summaries from the current acceptance summary after review/seal; keep MP-08 pending/not complete while any applicable NOT_RUN/FAIL remains; never claim 0/0/0 in place of the actual 33/0/2 (or rerun) counts.

### F-03 — Gate summary reports gate version 2.0.0 while all final results are 2.1.0

- `supply-v2/SUPPLY-GATE-SUMMARY.json` reports `gate_version: E12-TRACK2-SEMANTIC-GATE/2.0.0`.
- All 47 `supply-v2/gate-results/*.json` and all 47 items carry `E12-TRACK2-SEMANTIC-GATE/2.1.0`, with `criteria_sha256=4020f3ae4ba8b9a300cd26b79fecea865d3f431361314b14a8f07bd3a084f82b` matching the 2.1.0 `control/SEMANTIC-GATE-SPEC.json`.
- `harness/finalize_supply.py` hardcodes 2.0.0, `SUPPLY-MANIFEST.json` binds this stale summary as `reports.gate_summary`, and `evidence/ADDITIVE-REVIEW.json` cites it.

**Required fix:** regenerate the summary using the actual current gate version/results, update the manifest report reference/hash and citations, rerun verification, and retain the old summary only in archive.

## Non-blocking findings

- **N-01 (note_only):** `scaffold/overlap_axes.py` `plus1_experiment()` labels same-process deterministic rule acceptance as `independent_of_maker=true`, `independent_of_checker=true` in all 47 gate results. It is explicitly a local rule acceptor (`same_host_bounded=true`, `owner_acceptance=PENDING_OWNER`) and does not promote beyond `TEST_ENV_ONLY`/`DESIGN_ONLY`; relabel or obtain independent countersign.
- **N-02 (record_as_residual):** `dictionary/TERM-ALIGNMENT.json` reports 13/47 aligned using raw substring matching. Matches for CAND-E12V2-001/021/022/023 are the character `中` inside unrelated text, and several matches (`Holon`, `獨立`) occur only in decoded-rule/title boilerplate. Recompute with token-aware/semantic matching or label as raw substring hits.
- **N-03 (record_as_residual):** The 33 applicable-AC PASS entries are aggregate `TRACK2_SCOPED_LOCAL_TEST` checks, not per-case executable AC tests: all 166 rows have `executable_ac_test_exists=false` and `per_case_result_receipt_exists=false`. The summary correctly disclaims formal product acceptance, but traceability is coarser than the final PASS count may suggest.
- **N-04 (note_only):** Residual `R-T2V2-13` uses category `METHODOLOGICAL_LIMITATION`, which is not in `control/RESIDUAL-CATEGORIES.json`, and residual rows use `trigger_condition` rather than nominal `trigger`; all four semantic fields are populated.
- **N-05 (note_only):** `g4/G4-ANCHOR-RESEARCH.json` evidence hashes for `preflight/SOURCE-PIN.json` and `TASKS.tsv` are stale relative to current files; G4 disposition itself remains honestly DESIGN_ONLY pending second-seat/Owner countersign.
- **N-06 (note_only):** Seal/restore-rerun/shared-receipt append are pending; `seal/` does not exist at review time (TASKS T16 `READY_FOR_SEAL`). Per the review instruction this is not counted as a defect unless falsely claimed; complete after review.
- **N-07 (note_only):** Diversity `effective_n` definition wording is imprecise (`sum 1/size = cluster count`), and the value (42) is computed over a representation that includes decoded template text; quote-only clustering at 0.65 yields 47 clusters. The report discloses its method and uses the conservative value.

## What was checked and independently recomputed

- **Preflight / boundary:** prior immutable 15/15, active 441/441, HANDOFF table 11/11, prior tree SHA-256 `482b0e95...` matched; source 66/66 hashes matched; AES 824-file tree `79ec9ae6...` matched. No prior/source/AES/Track1/Track3 writes found.
- **Supply v2:** 47 manifest entries; 47 exact source spans + quote/source SHA-256; 47 consumer files/pins; 47 item/gate hashes; 47 gate results recomputed as `FINAL_PASS` under gate 2.1.0; all three axes and +1 PASS; `verify-supply`, `verify-ledger`, `verify-value-field` exit 0. All 47 final items map to `PROVISIONAL-AUDIT` PASS sources; 27 flagged sources excluded honestly.
- **Anti-template:** 18 mutation classes × 47 = 846/846 killed (kill rate 1.0); v2 shuffle pass rate 0.0 (all 47 rejected in each of 4 shuffle categories); v1 74/74 old-gate PASS and 74/74 v2-gate REJECT; hidden set wire seal/self-audit checked (30 cases: 24 known-bad + 6 positive, hash `a9e6fe8e...`).
- **AMBP / coverage:** 2 batches (40 + 7), 47 items; 12 cells = 8 verified + 4 typed deferrals (P-B07/P-D09/P-D10/P-D11, deadline 2027-01-15), unprocessed 0; D2 8 mapped / 4 NO_MAPPING = 0.3333333333333333; sealed clause library 332 req+AC (390 total) unchanged; additive 3 req + 3 AC separate.
- **Value field / dictionary:** sealed library has no explicit Φ_德/value-field REQ/AC; additive clauses and `enforce_value_field` gate/deduction/reviewer-fail present; philosophy/religion authority weight 0. V5.5 actual table rows 356 (56 + 300) vs nominal 360, honestly recorded; 9-term cross-script core preliminary; HY-LTK candidate-only.
- **G4 / E1:** 4 mechanisms, 5 candidate anchors, all claim ceilings DESIGN_ONLY, no dual promotion, second-seat/Owner countersign pending; E1 HOLON `NOT_RUN`, no local simulation, shared Go 0.
- **AC / open holds:** 166/166 baseline NOT_RUN preserved; 35 applicable; raw summary 33 PASS/0 FAIL/2 NOT_RUN; traceability 166 rows; 12 OPEN_HOLD all open/0 closed; no formal product acceptance.
- **Second seat:** raw stdout/JSON preserved with hash matches; observed model `deepseek-v4.1-flash` in transcript metadata; firstpass 28/30 exact (2 bad missed), recheck 26/30 exact (4 real false rejects, 10/10 bad rejected); sealed sample hash unchanged; failures retained in result files/residual R-T2V2-04.
- **Other:** 13 residual entries with four semantic fields; cost 8819/12000 WU, 3 second-seat invocations, reported $8.252693; Track3 baseline hashes match; flywheel interface and five-domain map present; unit tests 12/12 OK; fresh temp E2E replay item/gate digests identical.

## Limitations

- Same-session fresh-context subagent; not external independent certification.
- No prior conversation/maker reasoning relied on; self-assessment files treated as claims.
- No shell HTTP; external G4 citations not fetched independently; G4 remains DESIGN_ONLY pending countersign.
- Seal/restore/shared receipt append pending at review time; formal product acceptance and Track1 shadow measurement not claimed.
