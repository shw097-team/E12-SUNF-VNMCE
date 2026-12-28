#!/usr/bin/env python3
"""Write the Gen1 global residual ledger (append-only event + four columns)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from swngenie.residuals import build_residual_ledger  # noqa: E402


def main() -> int:
    ledger_path = ROOT / "ledger" / "residuals.json"
    previous = None
    if ledger_path.exists():
        try:
            previous = json.loads(ledger_path.read_text(encoding="utf-8")).get("events")
        except Exception:
            previous = None
    body = build_residual_ledger(ledger_path, previous_events=previous)
    ev_path = ROOT / "evidence" / "residual-ledger.json"
    ev_path.parent.mkdir(parents=True, exist_ok=True)
    ev_path.write_text(json.dumps(body, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"counts": body["counts"], "events": len(body["events"]), "path": str(ledger_path)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
