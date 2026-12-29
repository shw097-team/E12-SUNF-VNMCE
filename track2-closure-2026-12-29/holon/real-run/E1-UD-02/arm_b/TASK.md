# E1-UD-02 — recursive reverse stale closure

Archetype: `unknown_debug`

Fix stale_closure(graph, changed): graph maps node -> list of dependents. Return sorted list of changed plus all transitively affected dependents (cycles safe).

Constraints:
- Edit only `solution.py` in your arm directory.
- Do not modify `checks.py`, `run_checks.py`, or any other directory.
- Run `python -B run_checks.py` and make all 20 checks pass.
