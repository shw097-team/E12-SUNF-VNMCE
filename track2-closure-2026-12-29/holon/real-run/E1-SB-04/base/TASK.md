# E1-SB-04 — dedupe quotes without reordering

Archetype: `small_bugfix`

Fix dedupe_preserve(lines) to return unique strings in first-seen order, preserving exact text. Do not sort.

Constraints:
- Edit only `solution.py` in your arm directory.
- Do not modify `checks.py`, `run_checks.py`, or any other directory.
- Run `python -B run_checks.py` and make all 20 checks pass.
