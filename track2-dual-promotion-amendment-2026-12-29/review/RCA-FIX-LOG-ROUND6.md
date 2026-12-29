# RCA / Fix Log — Round 6 (Attempt 07)

- Attempt-06 review preserved at `review/attempts/ATTEMPT-06/` (REJECT, 1 residual B-05: 384/1321 raw fail-open).
- Added full Unicode category stripping, NFKC, homoglyph/leet folding, CJK-only Chinese compact matching, expanded policy/natural synonym coverage (traditional + simplified), and original-purpose target checking.
- Regression: **332/332 PASS**; pre-verification `2026-12-29T09:48:14.122765Z` (`1a073ea4…`) → promotion `2026-12-29T09:48:14.396744Z` → post-verification `2026-12-29T09:48:20.629070Z`; scope fingerprint unchanged `2acb1c00…`.

Main finalization remains blocked until a fresh attempt-07 review reaches blocking 0.
