#!/usr/bin/env python3
"""Run the real thin workorder chain and fake-completion injection suite."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from swngenie.workorder import run_fake_completion_injections, run_real_workorder  # noqa: E402


def main() -> int:
    result = run_real_workorder(ROOT)
    inj = run_fake_completion_injections(ROOT)
    summary = {
        "workorder_status": result["status"],
        "technical_pass": result["technical_pass"],
        "owner_acceptance": result["owner_acceptance"],
        "aes_chain_ok": result["chain"]["aes_chain_verify"].get("ok"),
        "ioel_chain_ok": result["chain"]["ioel"]["chain_ok"],
        "spfr_zero_truth_loss": result["chain"]["spfr"]["zero_truth_loss"],
        "metrics": result["metrics"]["values"],
        "fake_injections": {k: inj[k] for k in ("injected", "intercepted", "missed", "status")},
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if result["technical_pass"] and inj["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
