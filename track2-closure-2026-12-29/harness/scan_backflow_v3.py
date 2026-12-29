#!/usr/bin/env python3
"""Final read-only scan for Track1 E12_TRACK1_EXPERIMENT_REPORT/1 backflow."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import SESSION_DIR, utc_now, write_json

E12_ROOT = SESSION_DIR.parent.parent


def main() -> int:
    matches = []
    name_hits = []
    for p in E12_ROOT.rglob("*"):
        if not p.is_file():
            continue
        parts = set(p.parts)
        if "source" in parts or "資料庫" in parts or ".git" in parts or "archive" in parts:
            continue
        name = p.name.upper()
        if "EXPERIMENT-REPORT" in name or "BACKFLOW" in name:
            name_hits.append(p.relative_to(E12_ROOT).as_posix())
        if p.suffix.lower() == ".json" and p.stat().st_size < 10_000_000:
            try:
                txt = p.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if "E12_TRACK1_EXPERIMENT_REPORT/1" in txt:
                # Exclude public schema definitions and our own receiver schema
                # from being confused with an actual report.
                try:
                    obj = json.loads(txt)
                    schema = obj.get("schema") if isinstance(obj, dict) else None
                except Exception:
                    schema = None
                matches.append({
                    "path": p.relative_to(E12_ROOT).as_posix(),
                    "schema": schema,
                    "is_actual_report": schema == "E12_TRACK1_EXPERIMENT_REPORT/1",
                })
    actual = [m for m in matches if m["is_actual_report"]]
    out = {
        "schema_version": 1,
        "kind": "E12_TRACK1_BACKFLOW_FINAL_SCAN",
        "scanned_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "workspace_root": E12_ROOT.as_posix(),
        "schema_string_matches": matches,
        "filename_hits": sorted(name_hits),
        "actual_backflow_reports": actual,
        "status": "TARGET_BACKFLOW_FOUND" if actual else "NO_TRACK2_TARGET_BACKFLOW_OBSERVED",
        "track1_reports_received": len(actual),
        "note": "No report is fabricated or reinterpreted. Track1 owns the shadow experiment and independent reviewer owns false_block adjudication.",
    }
    write_json(SESSION_DIR / "shadow" / "BACKFLOW-SCAN-FINAL.json", out)
    print(json.dumps({"ok": True, "status": out["status"], "actual_reports": len(actual), "schema_matches": len(matches)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
