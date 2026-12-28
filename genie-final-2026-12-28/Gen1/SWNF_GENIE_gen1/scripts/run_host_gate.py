#!/usr/bin/env python3
"""Run the host gate M22 and print a compact result."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from swngenie.host_gate import run_host_gate  # noqa: E402


def main() -> int:
    res = run_host_gate(ROOT)
    print(
        json.dumps(
            {
                "status": res["status"],
                "passed": f"{res['passed_count']}/{res['total']}",
                "tests": [
                    {"id": t["id"], "passed": t["passed"], **({"note": t.get("scope_note")} if t.get("scope_note") else {})}
                    for t in res["tests"]
                ],
                "receipt": "evidence/host-gate.json",
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if res["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
