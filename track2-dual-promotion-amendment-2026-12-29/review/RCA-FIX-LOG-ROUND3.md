# RCA / Fix Log — Round 3 (Attempt 04)

- Attempt-03 review preserved at `review/attempts/ATTEMPT-03/` (REJECT, 1 residual B-05 with 20 additional bypasses).
- Replaced patch-style negation handling with a fail-closed sentence/target validator covering double-negation polarity inversion and bilingual same-clause positive continuation.
- Regression: **144/144 PASS**; pre-verification `2026-12-29T08:32:06.895260Z` (`5253de55…`) → promotion `2026-12-29T08:32:07.117574Z` → post-verification `2026-12-29T08:32:11.238939Z`; scope fingerprint unchanged `2acb1c00…`.

Main finalization remains blocked until a fresh attempt-04 review reaches blocking 0.
