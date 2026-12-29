# RCA / Fix Log — Round 9 (Attempt 09)

- Attempt-08 review preserved at `review/attempts/ATTEMPT-08/` (REJECT, 1 residual B-05: 帳密 exact, 41 mixed CJK variants, 4 NFKC-order homoglyphs, 262 natural EN/ZH synonyms, purpose synonyms).
- Fixed 帳密/账密 and missing traditional->simplified mappings, NFKC-order sigma homoglyphs, and expanded broad English/Chinese concept coverage for natural synonyms.
- Regression: **654/654 PASS**; pre-verification `2026-12-29T11:02:43.039483Z` (`59969c39…`) → promotion `2026-12-29T11:02:43.657780Z` → post-verification `2026-12-29T11:02:57.580723Z`; scope fingerprint unchanged `2acb1c00…`.

Main finalization remains blocked until a fresh attempt-09 review reaches blocking 0.
