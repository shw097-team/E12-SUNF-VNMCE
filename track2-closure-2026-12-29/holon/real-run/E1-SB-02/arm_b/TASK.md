# E1-SB-02 — restore claim ceiling fields

Archetype: `small_bugfix`

Fix enforce_ceiling(item) so every item returns claim_ceiling=TEST_ENV_ONLY, declared_claim_ceiling=DESIGN_ONLY, owner_acceptance=PENDING_OWNER, dual_promotion_allowed=False, authority_granted=False, release_eligible=False.

Constraints:
- Edit only `solution.py` in your arm directory.
- Do not modify `checks.py`, `run_checks.py`, or any other directory.
- Run `python -B run_checks.py` and make all 20 checks pass.
