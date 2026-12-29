# E1-SB-03 — bind prior digest in receipt chain

Archetype: `small_bugfix`

Fix chain_digest(prev, payload) to return sha256_hex((prev + '|' + payload).encode('utf-8')). Always include prev.

Constraints:
- Edit only `solution.py` in your arm directory.
- Do not modify `checks.py`, `run_checks.py`, or any other directory.
- Run `python -B run_checks.py` and make all 20 checks pass.
