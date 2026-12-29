#!/usr/bin/env python3
"""Build read-only digest oracle for second-seat spot check (no answer labels)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import (  # noqa: E402
    CLAIM_CEILING,
    E12_ROOT,
    SESSION_DIR,
    sha256_file,
    sha256_text,
    utc_now,
    write_json,
)


def main() -> int:
    cases = json.loads((SESSION_DIR / "checker" / "SPOT-SAMPLE.json").read_text(encoding="utf-8"))["cases"]
    source_pin = json.loads((SESSION_DIR / "preflight" / "SOURCE-PIN.json").read_text(encoding="utf-8"))
    pinned = {e["path"]: e["sha256"] for e in source_pin["all_source_files"]["files"]}
    aid = []
    for case in cases:
        it = case["item"]
        q = it["quote"]
        p = E12_ROOT / q["source_file"]
        lines = p.read_text(encoding="utf-8-sig").splitlines() if p.is_file() else []
        s, e = int(q["start_line"]), int(q["end_line"])
        actual_span = "\n".join(lines[s - 1:e]) if p.is_file() and 1 <= s <= e <= len(lines) else ""
        aid.append({
            "blind_id": case["blind_id"],
            "source_file": q["source_file"],
            "start_line": s,
            "end_line": e,
            "declared_quote_sha256": q.get("quote_sha256"),
            "actual_span_sha256": sha256_text(actual_span) if actual_span else None,
            "declared_source_sha256": q.get("source_sha256"),
            "pinned_source_sha256": pinned.get(q["source_file"]),
            "actual_source_file_sha256": sha256_file(p) if p.is_file() else None,
        })
    doc = {
        "schema_version": 2,
        "kind": "E12_TRACK2_SPOT_HASH_AID",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "purpose": "Read-only hash comparison aid because second seat tools are Read/Glob/Grep only.",
        "note": "Contains hash values only; no expected PASS/REJECT labels.",
        "cases": aid,
    }
    out = SESSION_DIR / "checker" / "SPOT-HASH-AID.json"
    write_json(out, doc)
    print(json.dumps({"ok": True, "cases": len(aid), "sha256": sha256_file(out)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
