#!/usr/bin/env python3
"""Build Track-3 extraction baseline v1 candidate (read-only source mine)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from swngenie.extraction import build_baseline  # noqa: E402


def main() -> int:
    out = ROOT / "baseline-v1"
    ev = ROOT / "evidence" / "extraction"
    ev.mkdir(parents=True, exist_ok=True)
    body = build_baseline(out, verify_hashes=True)
    (ev / "baseline-v1.json").write_text(json.dumps(body, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    summary = {
        "status": body["status"],
        "counts": body["counts"],
        "assertions": body["assertions"],
        "registry_digest": body["registry_digest"],
        "trial_pool": body["trial_pool"],
        "completeness_gate": {k: body["completeness_gate"][k] for k in ("pass", "expected_count", "actual_count", "missing_count", "extra_count", "out_of_scope_leak_count")},
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if body["status"] == "FROZEN_CANDIDATE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
