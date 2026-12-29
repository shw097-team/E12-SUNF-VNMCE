# E1-MD-01 — upgrade receipt digest to v3 without changing old format

Archetype: `maintenance_drift`

The receipt format moved from v2 to v3. Fix v3_receipt_digest(prev, task_id, payload) to sha256_hex((prev + '|' + task_id + '|3.0.0|' + payload).encode('utf-8')); old v2 files remain untouched and read-only.

Constraints:
- Edit only `solution.py` in your arm directory.
- Do not modify `checks.py`, `run_checks.py`, or any other directory.
- Run `python -B run_checks.py` and make all 20 checks pass.
