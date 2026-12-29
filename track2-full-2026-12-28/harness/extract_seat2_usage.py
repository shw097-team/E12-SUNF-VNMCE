#!/usr/bin/env python3
"""Read-only extraction of second-seat direct CLI model/cost accounting."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import CLAIM_CEILING, SESSION_DIR, utc_now, write_json  # noqa: E402

PROFILE_PROJECTS = Path(r"\\?\C:\Projects\Agent_Workspace\AES_Workspace\fleet\seat2-claude-code\claude\profile-readonly\projects")
CUTOFF_EPOCH = 1798474500  # task-local second-seat calls only (after goal start)


def main() -> int:
    invocations = []
    if PROFILE_PROJECTS.exists():
        for root, dirs, files in os.walk(PROFILE_PROJECTS):
            for f in files:
                if not f.endswith(".jsonl"):
                    continue
                p = Path(root) / f
                try:
                    mt = p.stat().st_mtime
                except OSError:
                    continue
                if mt < CUTOFF_EPOCH:
                    continue
                usage = None
                models = set()
                duration = None
                for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
                    try:
                        o = json.loads(line)
                    except Exception:
                        continue
                    msg = o.get("message") if isinstance(o.get("message"), dict) else {}
                    if msg.get("model"):
                        models.add(msg["model"])
                    if isinstance(o, dict) and "modelUsage" in o:
                        usage = o.get("modelUsage")
                        duration = o.get("totalDuration")
                if not usage:
                    continue
                for model_id, u in usage.items():
                    invocations.append({
                        "session_id": p.stem,
                        "model_observed": model_id,
                        "duration_ms": duration,
                        "input_tokens": u.get("inputTokens"),
                        "output_tokens": u.get("outputTokens"),
                        "cache_read_input_tokens": u.get("cacheReadInputTokens"),
                        "cost_usd_reported": u.get("costUSD"),
                        "models_in_transcript": sorted(models),
                        "transcript_mtime_epoch": round(mt, 3),
                    })
    invocations.sort(key=lambda x: x["transcript_mtime_epoch"])
    total_cost = sum(float(x.get("cost_usd_reported") or 0.0) for x in invocations)
    total_in = sum(int(x.get("input_tokens") or 0) for x in invocations)
    total_out = sum(int(x.get("output_tokens") or 0) for x in invocations)
    doc = {
        "schema_version": 1,
        "kind": "E12_TRACK2_OPENCODE_GO_USAGE",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "route": "seat2-claude-code read-only direct CLI -> OpenCode Go; model pins deepseek-v4.1-flash",
        "invocations": invocations,
        "summary": {
            "invocations": len(invocations),
            "models_observed": sorted({x["model_observed"] for x in invocations}),
            "all_model_gate_pass": all(x["model_observed"] == "deepseek-v4.1-flash" for x in invocations),
            "reported_cost_usd": round(total_cost, 6),
            "input_tokens": total_in,
            "output_tokens": total_out,
            "cost_basis_note": "costUSD as reported by Claude Code CLI/OpenCode Go; may reflect usage accounting or prepaid credits; not a new purchase.",
        },
    }
    write_json(SESSION_DIR / "ledger" / "OPENCODE-GO-USAGE.json", doc)
    print(json.dumps(doc["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
