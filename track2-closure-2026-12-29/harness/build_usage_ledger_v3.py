#!/usr/bin/env python3
"""Extract OpenCode Go direct-CLI usage/cost from captured raw responses."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import SESSION_DIR, sha256_file, utc_now, write_json

SOURCES = [
    ("SPOT_CHECK_V3", SESSION_DIR / "checker" / "SEAT2-SPOT-V3-RAW.txt"),
    ("G4_SECOND_SEAT_V3", SESSION_DIR / "g4" / "G4-SECOND-SEAT-RAW.txt"),
    ("EXTERNAL_REVIEW_V3", SESSION_DIR / "review" / "EXTERNAL-SECOND-SEAT-RAW.txt"),
    ("EXTERNAL_REVIEW_V3_ATTEMPT_01_REJECTED", SESSION_DIR / "review" / "attempts" / "ATTEMPT-01" / "EXTERNAL-SECOND-SEAT-RAW.txt"),
    ("EXTERNAL_REVIEW_V3_ATTEMPT_02_REJECTED", SESSION_DIR / "review" / "attempts" / "ATTEMPT-02" / "EXTERNAL-SECOND-SEAT-RAW.txt"),
]


def parse_raw(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8", errors="ignore")
    top = None
    for line in raw.splitlines():
        s = line.strip()
        if s.startswith("{") and '"type":"result"' in s.replace(" ", ""):
            top = json.loads(s)
            break
    if top is None:
        return {"raw_path": path.relative_to(SESSION_DIR).as_posix(), "parse_ok": False}
    mu = top.get("modelUsage") or {}
    u = top.get("usage") or {}
    return {
        "raw_path": path.relative_to(SESSION_DIR).as_posix(),
        "raw_sha256": sha256_file(path),
        "parse_ok": True,
        "session_id": top.get("session_id"),
        "model_observed": sorted(mu.keys()),
        "model_gate_pass": sorted(mu.keys()) == ["deepseek-v4.1-flash"],
        "terminal_reason": top.get("terminal_reason"),
        "is_error": top.get("is_error"),
        "duration_ms": top.get("duration_ms"),
        "total_cost_usd": top.get("total_cost_usd"),
        "input_tokens": u.get("input_tokens"),
        "output_tokens": u.get("output_tokens"),
        "cache_read_input_tokens": u.get("cache_read_input_tokens"),
        "model_usage": mu,
        "permission_denials": top.get("permission_denials", []),
    }


def main() -> int:
    entries = []
    for label, path in SOURCES:
        if path.is_file():
            e = parse_raw(path)
            entries.append({"purpose": label, **e})
    failed = SESSION_DIR / "checker" / "SEAT2-SPOT-V3-ATTEMPT-01-FAILED.json"
    if failed.is_file():
        entries.insert(0, {
            "purpose": "SPOT_CHECK_V3_ATTEMPT_1_FAILED",
            "parse_ok": True,
            "session_id": json.loads(failed.read_text(encoding="utf-8")).get("session_id"),
            "model_observed": [],
            "model_gate_pass": False,
            "terminal_reason": "api_error",
            "is_error": True,
            "duration_ms": 183722,
            "total_cost_usd": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "cache_read_input_tokens": 0,
            "raw_path": "checker/SEAT2-SPOT-V3-ATTEMPT-01-FAILED.json",
            "retained_failed_attempt": True,
        })
    valid = [e for e in entries if e.get("parse_ok") and not e.get("is_error") and e.get("model_gate_pass")]
    total_cost = sum(float(e.get("total_cost_usd") or 0) for e in entries)
    doc = {
        "schema_version": 3,
        "kind": "E12_TRACK2_V3_OPENCODE_GO_USAGE",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "route": "seat2-claude-code read-only direct CLI -> OpenCode Go; model pinned deepseek-v4.1-flash",
        "invocations": entries,
        "summary": {
            "total_calls_attempted": len(entries),
            "valid_model_gate_calls": len(valid),
            "failed_calls_retained": sum(1 for e in entries if e.get("is_error")),
            "models_observed": sorted({m for e in entries for m in e.get("model_observed", [])}),
            "all_valid_calls_model_gate_pass": all(e.get("model_gate_pass") for e in valid),
            "reported_cost_usd_total": round(total_cost, 6),
            "reported_cost_usd_valid_calls": round(sum(float(e.get("total_cost_usd") or 0) for e in valid), 6),
            "input_tokens_valid_calls": sum(int(e.get("input_tokens") or 0) for e in valid),
            "output_tokens_valid_calls": sum(int(e.get("output_tokens") or 0) for e in valid),
            "cache_read_input_tokens_valid_calls": sum(int(e.get("cache_read_input_tokens") or 0) for e in valid),
            "cost_basis_note": "costUSD reported by Claude Code CLI/OpenCode Go usage accounting; not a new purchase; failed call cost 0.",
        },
    }
    write_json(SESSION_DIR / "ledger" / "OPENCODE-GO-USAGE-V3.json", doc)
    print(json.dumps({"ok": True, **doc["summary"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
