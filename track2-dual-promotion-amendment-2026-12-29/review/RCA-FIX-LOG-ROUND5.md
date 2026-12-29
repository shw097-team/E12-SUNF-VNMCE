# RCA / Fix Log — Round 5 (Attempt 06)

- Attempt-05 review preserved at `review/attempts/ATTEMPT-05/` (REJECT, 1 residual B-05: 68 raw / 60 combined fail-open).
- Fixed target coverage (NFKC/zero-width normalization, policy synonyms/translations, compact Latin/Chinese obfuscation matching) and removed arbitrary canonical-prefix content.
- Regression: **224/224 PASS**; pre-verification `2026-12-29T09:19:12.200741Z` (`6737c44c…`) → promotion `2026-12-29T09:19:12.504116Z` → post-verification `2026-12-29T09:19:17.463533Z`; scope fingerprint unchanged `2acb1c00…`.

Main finalization remains blocked until a fresh attempt-06 review reaches blocking 0.
