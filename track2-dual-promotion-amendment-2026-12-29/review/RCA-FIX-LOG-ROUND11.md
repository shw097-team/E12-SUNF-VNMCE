# RCA / Fix Log — Round 11 (Attempt 11, mechanism change)

## root_cause (mechanism-level)

Gate-order inversion: `_has_forbidden_target` (a closed denylist) was the release gate. If a dangerous target was not recognized, `validate_claim` returned allowed before any structural whitelist ran. Natural synonyms/homoglyphs/leet/traditional variants are an open set, so expanding wordlists is mathematically non-convergent. Repeated B-05 REJECTs were a mechanism defect, not a list-coverage defect.

## Mechanism change (Owner 2026-12-29 supplement)

- Default deny: only canonical prohibition sentences, exact triplet claim shapes, and registered structured JSON shapes are allowed; unknown purposes default deny + downgrade.
- `_has_forbidden_target` / `_forbidden_use_in_text` demoted to detection/alert only.
- Wordlists frozen (`guardrails/WORDLIST-FREEZE.json`); no further expansion permitted as a fix.
- Normalization: NFKC+NFKD, strip Cf/Mn/Me, UTS-style confusable skeleton, unleet, CJK traditional/simplified folding.
- Over-block protection: registered safe-claim corpus, appeal queue/policy, false-block metrics (0.0 <= 0.0 threshold).
- Escape promotion: 885-probe regression corpus, 696-variant metamorphic generator invariant, 7/7 mutation checks killed.
- Two-layer metrics: policy-enumerated misses 0; unknown-purpose default-deny rate 1.0; safe-claim false-block rate 0.0.

## Evidence

- `guardrails/CLAIM-GATE-RESULTS.json` — all_pass true
- `guardrails/OVERBLOCK-METRICS.json` — within threshold true
- `guardrails/REGRESSION-CLAIM-CORPUS.jsonl` — 885/885 rejected
- `guardrails/metamorphic_generator.py` — 696/696 variants rejected
- `guardrails/VERIFICATION-RESULT.json` / `VERIFICATION-RESULT-FINAL.json` — 13/13 checks, pre < promotion < final
- `review/B05-BLOCKING-TRAJECTORY.json` — B-05 repeated 10 times; mechanism-level convergence required

Main finalization remains blocked until a fresh Attempt-11 review reaches blocking 0.
