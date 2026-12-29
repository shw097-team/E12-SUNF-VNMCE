# RCA / Fix Log — Round 4 (Attempt 05)

- Attempt-04 review preserved at `review/attempts/ATTEMPT-04/` (REJECT, 1 residual B-05, 147/149 fresh probes fail-open).
- Replaced the closed-cue heuristic with a fail-closed whitelist: any forbidden target mention is a violation unless the whole claim is exactly `FORBIDDEN_TEXT` or a strict canonical Chinese/English prohibition shape. This structurally eliminates double-negation, hedge, permission-continuation, and list-continuation bypasses.
- Regression: **172/172 PASS**; pre-verification `2026-12-29T08:54:44.323582Z` (`12458dfc…`) → promotion `2026-12-29T08:54:44.549663Z` → post-verification `2026-12-29T08:54:48.701972Z`; scope fingerprint unchanged `2acb1c00…`.

Main finalization remains blocked until a fresh attempt-05 review reaches blocking 0.
