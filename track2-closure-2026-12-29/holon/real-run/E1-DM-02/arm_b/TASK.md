# E1-DM-02 — effect reconciliation state machine

Archetype: `decomposable_medium`

Fix effect_action(state, readback): APPLIED requires readback -> DONE else HOLD; UNKNOWN -> HOLD_RECONCILE (never RETRY); NOT_APPLIED -> RETRY_ONCE only when readback is True else HOLD.

Constraints:
- Edit only `solution.py` in your arm directory.
- Do not modify `checks.py`, `run_checks.py`, or any other directory.
- Run `python -B run_checks.py` and make all 20 checks pass.
