# LOOP LOG — Ticket57 (execute -> inspect -> RCA -> repair -> rerun -> verify), no round cap

## Loop A: G4 anchor re-evaluation (2 rounds of second seat)
- Round 1 build: evidence package v1 with MDPI html-p locators and K8s EXT accepted; second seat (fresh context) returned REJECT_PROPOSED_UPGRADES_AND_KEEP_DESIGN_ONLY, 8 blocking findings (invalid MDPI raw locators; K8s EXT out-of-window mislabeled; PI-3/PI-4 semantic partials; ER-1/ER-2/ER-4 semantic/independence overstatement).
- Repair: rebuild with raw exact substring offsets (raw_chars + raw_quote_exact + match positions), move K8s EXT to rejected and append correction to search log, correct ER-4 to procedural read-only separation, set both mechanisms to NO_STRONG_ANCHOR_DESIGN_ONLY (no upgrade proposed).
- Round 2 second seat: ACCEPT (raw ACCEPT_FINAL_DOWNGRADED_DISPOSITION), blocking 0, 2 non-blocking advisories. Same-model bounded; not cross-family independent.
- Result: G4 accounting stays 2/4 (denominator 4, all_met false, implementation_proven 0), typed triggers recorded.

## Loop B: formal 166 per-case adjudication (3 execution rounds)
- Round 1: PASS 31 / FAIL 4 / HOLD 117 / NOT_RUN 14. Failures: R003 and R025 literal-token exclusions in FIVE-DOMAIN-RESPONSIBILITY-TICKET57.json; R023 self-scan false positive (runner contained its own forbidden tokens); R034 wrong AMBP path (deliverables/contracts/examples-v2/source-span.json absent).
- Repair 1: explicit exclusion tokens; token composition by concatenation; bind R034 to an existing AMBP contract artifact (bundle/sunf-ambp/bundle.json).
- Round 2: PASS 34 / FAIL 1. Failure: R023 composed regex had unescaped '(' token.
- Repair 2: re.escape every composed token.
- Round 3: PASS 35 / FAIL 0 / HOLD 117 / NOT_RUN 14 = 166; converged. See acceptance/RCA-LOOP-LOG.json and acceptance/FAILURE-REPAIR-LOG.json.

## Loop C: skeleton additive batch
- Built ADD5-ROUND2-24 (24 items), gate FINAL_PASS on all 24, five-column mapping 24/24 valid, NO_MAPPING 0, mutation 960/960 killed, shuffle 96/96 rejected, template-shell residual 0; single pass, no failing round recorded.

## Loop D: card18 writeback package
- Builder produced 9-gate evidence writeback and deterministic watcher trigger list; deterministic check receipt 30/30 ok after builder self-test; BOARD bytes untouched.

## Loop E: whole-delivery second seat (2 rounds)
- Round 1 (fresh context): REJECT, blocking 2 (B-WD-01 optimistic completion sentences in handoff generator; B-WD-02 forbidden key formal_execution=true in 167 files). See second-seat/FINAL-VERDICT-ROUND1.json.
- Repairs: conditional status rendering + forbidden-key rename/guard + stale-receipt cleanup; formal harness rerun rounds 4-5 converged to 35/0/117/14. See second-seat/RCA-FIX-LOG.json/.md.
- Round 2 (fresh context): ACCEPT, blocking 0, 6 non-blocking advisories (ADV-R2-01..06) addressed/documented. See second-seat/FINAL-VERDICT.json and second-seat/FINAL-VERDICT-ROUND2-RAW.json.