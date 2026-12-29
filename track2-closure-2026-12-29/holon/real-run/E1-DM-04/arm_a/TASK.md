# E1-DM-04 — handoff envelope count and digest

Archetype: `decomposable_medium`

Fix envelope_counts(entries) to return raw=len(entries), unique_quotes=len(set(q)), effective_n=unique_quotes; and envelope_digest(manifest_sha,item_count)=sha256_hex((manifest_sha + ':' + str(item_count)).encode('utf-8')).

Constraints:
- Edit only `solution.py` in your arm directory.
- Do not modify `checks.py`, `run_checks.py`, or any other directory.
- Run `python -B run_checks.py` and make all 20 checks pass.
