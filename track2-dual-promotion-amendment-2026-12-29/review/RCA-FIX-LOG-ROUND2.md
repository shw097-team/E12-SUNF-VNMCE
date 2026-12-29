# RCA / Fix Log — Round 2 (Attempt 03)

- Attempt-02 review preserved at `review/attempts/ATTEMPT-02/` (REJECT, 1 blocking: residual B-05).
- Fixed B-05: removed word-boundary dependence, added CJK/underscore adjacency coverage, split contrastive clauses, made negation target-scoped, and preserved canonical prohibition wording.
- Also addressed NB-04 (G4 forbidden ref required), NB-05 (phase-consistent per-label/G4 state check), NB-06 (runtime-purpose rejection), NB-07 (auto-event chain).
- Because guardrail code changed, the room was rebuilt from pending and re-promoted: pre-verification `2026-12-29T08:12:44.983809Z` (`e8aca504…`) → promotion `2026-12-29T08:12:45.296640Z` → post-verification `2026-12-29T08:12:49.898085Z`.
- Regression: `test_guardrails.py` **115/115 PASS**; `verify_guardrails.py` pre/post **12/12 PASS**; scope fingerprint unchanged `2acb1c00…`.

Main finalization remains blocked until a fresh attempt-03 review reaches blocking 0.
