#!/usr/bin/env python3
"""Run the complete post-ACCEPT finalization pipeline in dependency order (fail fast)."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
STEPS = [
    ("parse_external_review", ["harness/parse_external_review_v3.py", "--attempt-label", "ATTEMPT-03"]),
    ("usage_ledger", ["harness/build_usage_ledger_v3.py"]),
    ("cost_ledger", ["harness/build_residual_cost_v3.py", "--cost-only"]),
    ("track2_acceptance", ["harness/run_track2_acceptance_v3.py"]),
    ("s3_prep", ["harness/build_s3_prep_v3.py"]),
    ("secret_scan", ["harness/secret_scan_v3.py"]),
    ("shared_receipt_append", ["harness/append_shared_receipt_v3.py"]),
    ("interim_seal_restore", ["harness/seal_restore_v3.py", "--phase", "interim"]),
    ("must_pass_eval", ["harness/evaluate_must_pass_v3.py"]),
    ("final_docs", ["harness/build_docs_v3.py"]),
    ("post_review_refresh", ["harness/build_post_review_refresh_v3.py"]),
    ("final_seal_restore", ["harness/seal_restore_v3.py", "--phase", "final"]),
    ("final_verify", ["harness/verify_final_seal_v3.py"]),
]


def main() -> int:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1"}
    for name, args in STEPS:
        print(f"=== {name}: {' '.join(args)} ===", flush=True)
        p = subprocess.run([sys.executable, "-B", *args], cwd=str(HERE), env=env, text=True, encoding="utf-8", errors="replace", capture_output=True)
        print(p.stdout.strip(), flush=True)
        if p.stderr.strip():
            print("STDERR:", p.stderr.strip()[-1500:], flush=True)
        print(f"exit={p.returncode}", flush=True)
        if p.returncode != 0:
            print(f"FAILED_STEP={name}", flush=True)
            return 1
    print("ALL_FINALIZATION_STEPS_OK", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
