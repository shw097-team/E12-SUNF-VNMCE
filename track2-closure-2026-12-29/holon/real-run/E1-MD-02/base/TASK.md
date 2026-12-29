# E1-MD-02 — profile router updated for verified+deferred closure

Archetype: `maintenance_drift`

Fix route_status(profile_id): P-B01..P-B06, P-B08, P-S12 -> ('VERIFIED', True); P-B07, P-D09, P-D10, P-D11 -> ('TYPED_DEFERRAL', False); anything else -> ('UNKNOWN', False).

Constraints:
- Edit only `solution.py` in your arm directory.
- Do not modify `checks.py`, `run_checks.py`, or any other directory.
- Run `python -B run_checks.py` and make all 20 checks pass.
