#!/usr/bin/env python3
"""Build the real Gen1 4+1 GATE experiment assets and receipts."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from swngenie.common import sha256_file, utc_now, write_json  # noqa: E402
from swngenie.gate import (  # noqa: E402
    ACCEPTOR_ID,
    ACCEPTOR_FAMILY,
    CALIBRATION_ID,
    DET_CHECKER_ID,
    DET_MODEL_FAMILY,
    NATIVE_BOUNDED_CHECKER_ID,
    NATIVE_BOUNDED_FAMILY,
    build_g4_receipts,
    build_known_bad_and_holdout,
    calibrate_deterministic_checker,
)


def main() -> int:
    out = ROOT / "evidence" / "gate-real"
    out.mkdir(parents=True, exist_ok=True)
    sets = build_known_bad_and_holdout(out / "sets")
    cal = calibrate_deterministic_checker(out / "calibration", sets, out / "sets")
    g4 = build_g4_receipts(out / "g4")
    roster = {
        "schema": "SWNF-GEN1-CHECKER-ROSTER/1",
        "generated_at_utc": utc_now(),
        "roster": [
            {
                "checker_id": DET_CHECKER_ID,
                "role": "INDEPENDENT_CHECKER",
                "model_family": DET_MODEL_FAMILY,
                "isolation": "fresh_process_read_only_validator_no_network",
                "calibration_id": CALIBRATION_ID,
                "calibrated": cal["calibration"]["calibrated"],
                "sole_release_allowed": cal["calibration"]["calibrated"],
                "audited_n": cal["calibration"]["audited_n"],
                "false_release_count": cal["false_release"],
                "false_release_ci_upper": cal["calibration"]["false_release_ci_upper"],
            },
            {
                "checker_id": NATIVE_BOUNDED_CHECKER_ID,
                "role": "SAME_MODEL_BOUNDED_CHECKER",
                "model_family": NATIVE_BOUNDED_FAMILY,
                "isolation": "fresh_context_read_only_native_subagent",
                "calibrated": False,
                "calibration_id": None,
                "sole_release_allowed": False,
                "bounded_reason": "P1 second-seat checker not ready; native subagent shares model family and is below n>=74 calibration floor.",
            },
            {
                "acceptor_id": ACCEPTOR_ID,
                "role": "ACCEPTOR",
                "model_family": ACCEPTOR_FAMILY,
                "authority_basis": "GATE_RULE_NOT_OWNER",
                "independent_of_maker": True,
                "independent_of_checker": True,
                "owner_acceptance": "NOT_SIGNED_PENDING_OWNER",
            },
        ],
        "role_separation": {
            "maker_not_checker": True,
            "maker_not_acceptor": True,
            "checker_not_acceptor": True,
            "acceptor_is_not_owner": True,
        },
    }
    write_json(out / "roster.json", roster)
    final = {
        "schema": "SWNF-GEN1-GATE-REAL-FINAL/1",
        "generated_at_utc": utc_now(),
        "status": "PASS"
        if sets["status"] == "PASS" and cal["status"] == "PASS" and g4["status"] == "PASS"
        else "FAIL",
        "rosters": {"path": "roster.json", "sha256": sha256_file(out / "roster.json")},
        "sets": {
            "path": "sets/sets-manifest.json",
            "sha256": sha256_file(out / "sets" / "sets-manifest.json"),
            "known_bad_count": sets["known_bad"]["count"],
            "known_bad_missed": sets["known_bad"]["missed"],
            "holdout_count": sets["holdout"]["count"],
            "holdout_missed": sets["holdout"]["missed"],
            "intersection": sets["intersection_count"],
        },
        "calibration": {
            "path": "calibration/calibration.json",
            "sha256": sha256_file(out / "calibration" / "calibration.json"),
            "checker_id": DET_CHECKER_ID,
            "audited_n": cal["calibration"]["audited_n"],
            "false_release": cal["false_release"],
            "false_reject": cal["false_reject"],
            "wilson_upper": cal["calibration"]["false_release_ci_upper"],
            "calibrated": cal["calibration"]["calibrated"],
            "native_bounded_uncalibrated": True,
        },
        "g4": {
            "path": "g4/receipts.json",
            "sha256": sha256_file(out / "g4" / "receipts.json"),
            "raw_verified": f"{g4['raw_verified_count']}/{g4['raw_total']}",
            "mechanisms": g4["metrics"]["mechanisms_total"],
            "no_anchor_downgraded": g4["metrics"]["no_anchor_registered_and_downgraded"],
            "phi_religion_misuse": g4["metrics"]["phi_religion_engineering_misuse"],
            "offline_replay_of_real_fetched_bytes": True,
            "live_network_used": False,
        },
        "claim_ceiling": "TEST_ENV_ONLY",
    }
    write_json(out / "final.json", final)
    print(json.dumps(final, ensure_ascii=False, indent=2))
    return 0 if final["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
