#!/usr/bin/env python3
"""Record actual Gen1 cost ledger (goal telemetry + work-unit ledgers + wall clock)."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from swngenie.common import CLAIM_CEILING, local_now, read_json, utc_now, write_json  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tokens-used", type=int, default=None)
    ap.add_argument("--time-used-seconds", type=int, default=None)
    args = ap.parse_args()
    pre = read_json(ROOT / "evidence" / "preflight.json")
    wo = read_json(ROOT / "evidence" / "workorder" / "result.json")
    e12_cost = read_json(ROOT / "evidence" / "e12" / "cost-funnel.json")
    base = read_json(ROOT / "evidence" / "extraction" / "baseline-v1.json")
    started = pre["captured_at_local"]
    start_dt = datetime.fromisoformat(started)
    end_dt = datetime.fromisoformat(local_now())
    wall_seconds = max(0, int((end_dt - start_dt).total_seconds()))
    body = {
        "schema": "SWNF-GEN1-COST-LEDGER/1",
        "generated_at_utc": utc_now(),
        "generated_at_local": local_now(),
        "claim_ceiling": CLAIM_CEILING,
        "session_wall_clock": {
            "started_local": started,
            "finished_local": local_now(),
            "wall_seconds": wall_seconds,
            "wall_hours": round(wall_seconds / 3600.0, 4),
        },
        "goal_telemetry": {
            "source": "native Codex Goal tool goals_get_goal",
            "tokens_used": args.tokens_used,
            "time_used_seconds": args.time_used_seconds,
            "time_used_minutes": round(args.time_used_seconds / 60.0, 2) if args.time_used_seconds is not None else None,
            "note": "Thread-level goal telemetry includes tool outputs and construction turns; not a per-module token meter.",
        },
        "work_unit_ledgers": {
            "unit": "work_unit_TEST_ENV_ONLY_NOT_MONETARY",
            "track2_e12": {
                "used": e12_cost.get("total_cost_units"),
                "quota": e12_cost.get("track_2_quota_units"),
                "within_quota": e12_cost.get("within_track_2_quota"),
                "token_meter": "UNKNOWN",
                "path": "evidence/e12/cost-funnel.json",
            },
            "real_workorder": {
                "used": wo.get("metrics", {}).get("actual_cost_units"),
                "baseline_units": wo.get("metrics", {}).get("single_seat_baseline_units"),
                "CAR": wo.get("metrics", {}).get("values", {}).get("CAR"),
                "path": "evidence/workorder/result.json",
            },
            "track3_extraction_trial_pool": {
                "selected_items": base.get("trial_pool", {}).get("n"),
                "off_peak": True,
                "content_extracted": False,
                "path": "evidence/extraction/baseline-v1.json",
            },
        },
        "quota_policy": {
            "weekly_split": {"daily": 55, "checker": 20, "trial": 15, "reserve": 10},
            "reserve_untouched": True,
            "real_spend": 0,
            "external_publish": False,
            "token_meter_status": "GOAL_TELEMETRY_AVAILABLE_WORK_UNIT_LEDGERS_AVAILABLE",
        },
        "claim": "Costs reported from native goal telemetry and deterministic work-unit ledgers; no monetary spend incurred.",
    }
    write_json(ROOT / "evidence" / "cost-ledger.json", body)
    print(json.dumps({"wall_seconds": wall_seconds, "tokens_used": args.tokens_used, "time_used_seconds": args.time_used_seconds, "track2": body["work_unit_ledgers"]["track2_e12"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
