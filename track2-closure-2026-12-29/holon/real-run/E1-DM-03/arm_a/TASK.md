# E1-DM-03 — typed item validator

Archetype: `decomposable_medium`

Fix validate_item(obj): required keys quote, mechanism, consumer, clause_refs; any unknown key is rejected; claim_ceiling must be TEST_ENV_ONLY; owner_acceptance must be PENDING_OWNER. Return {'ok': bool, 'codes': sorted list}, codes in {MISSING,UNKNOWN,BAD_CEILING,BAD_OWNER}.

Constraints:
- Edit only `solution.py` in your arm directory.
- Do not modify `checks.py`, `run_checks.py`, or any other directory.
- Run `python -B run_checks.py` and make all 20 checks pass.
