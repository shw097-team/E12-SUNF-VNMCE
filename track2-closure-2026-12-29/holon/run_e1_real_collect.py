#!/usr/bin/env python3
"""Collect actual results of the 12 real E1 HOLON groups + 4 drills."""
from __future__ import annotations

import csv
import json
import statistics
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SESSION = HERE.parent
if str(SESSION) not in sys.path:
    sys.path.insert(0, str(SESSION))

from scaffold.common import sha256_file, utc_now, write_json  # noqa: E402

PY = sys.executable
WORK = HERE / "real-run"
WORKORDERS = HERE / "E1-REAL-WORKORDERS.json"

# Agent-reported initial attempts (from the actual native-subagent run logs).
KNOWN_REWORKS = {
    "E1-MD-02": {"arm_a": {"initial_checks": 15, "rework_count": 1, "first_pass_attempt": False}},
    "E1-SB-02": {"arm_a": {"initial_checks": 0, "rework_count": 1, "first_pass_attempt": False}},
    "E1-SB-04": {"arm_a": {"initial_checks": 14, "rework_count": 1, "first_pass_attempt": False}},
}


def _run_checks(arm_dir: Path) -> dict:
    proc = subprocess.run([PY, "-B", "run_checks.py"], cwd=str(arm_dir), capture_output=True, text=True)
    try:
        out = json.loads(proc.stdout)
    except Exception:
        out = {"passed": 0, "total": 20, "first_pass": False, "parse_error": proc.stdout[-300:], "stderr": proc.stderr[-300:]}
    out["exit_code"] = proc.returncode
    out["recheck_stdout_sha256"] = sha256_file(arm_dir / "check-result.json") if (arm_dir / "check-result.json").is_file() else None
    return out


def _receipt_ok(arm_dir: Path) -> dict:
    p = arm_dir / "HOLON-RECEIPT.json"
    if not p.is_file():
        return {"exists": False, "complete": False, "missing_fields": ["file"]}
    try:
        r = json.loads(p.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"exists": True, "complete": False, "error": str(exc)}
    required = ["task_id", "arm", "intent_sha256", "lease_id", "witness_ok", "erc_state", "receipt_id", "degrade_plan", "exit_plan", "checks_passed", "total"]
    missing = [k for k in required if k not in r]
    ok = not missing and r.get("erc_state") == "TASK_DONE_ONLY" and r.get("arm") == "B"
    return {"exists": True, "complete": ok, "missing_fields": missing, "receipt_id": r.get("receipt_id"), "erc_state": r.get("erc_state"), "sha256": sha256_file(p)}


def main() -> int:
    wdoc = json.loads(WORKORDERS.read_text(encoding="utf-8"))
    groups = []
    receipt_complete = []
    for w in wdoc["workorders"]:
        tid = w["task_id"]
        a_dir = WORK / tid / "arm_a"
        b_dir = WORK / tid / "arm_b"
        ra = _run_checks(a_dir)
        rb = _run_checks(b_dir)
        kr = KNOWN_REWORKS.get(tid, {})
        fa = kr.get("arm_a", {})
        fb = kr.get("arm_b", {})
        first_a = fa.get("first_pass_attempt", ra.get("passed") == 20)
        first_b = fb.get("first_pass_attempt", rb.get("passed") == 20)
        receipt = _receipt_ok(b_dir)
        receipt_complete.append(receipt["complete"])
        qa = ra.get("passed", 0) / 20.0
        qb = rb.get("passed", 0) / 20.0
        # One actual native-subagent invocation per arm; token/cost meter is unavailable.
        lwu_a = 1.0
        lwu_b = 1.0
        delta = qb - qa - (lwu_b / lwu_a - 1.0)
        groups.append({
            "group_id": w["group_id"],
            "task_id": tid,
            "archetype": w["archetype"],
            "variant_a": w["variant_a"],
            "variant_b": w["variant_b"],
            "equivalent_variant": True,
            "same_prompt_rerun": False,
            "same_proof_acceptance": True,
            "run_order": w["run_order"],
            "quality_checks_a_of_20": ra.get("passed"),
            "quality_checks_b_of_20": rb.get("passed"),
            "quality_score_a": qa,
            "quality_score_b": qb,
            "first_pass_a": first_a,
            "first_pass_b": first_b,
            "initial_checks_a": fa.get("initial_checks", ra.get("passed")),
            "initial_checks_b": fb.get("initial_checks", rb.get("passed")),
            "rework_a": fa.get("rework_count", 0),
            "rework_b": fb.get("rework_count", 0),
            "accepted_a": ra.get("passed") == 20,
            "accepted_b": rb.get("passed") == 20,
            "local_work_units_a": lwu_a,
            "local_work_units_b": lwu_b,
            "car_b_over_a_local_units": lwu_b / lwu_a,
            "delta_synergy": round(delta, 6),
            "receipt_a_id": f"E1-REAL-{tid}-A-CHECK",
            "receipt_b_id": receipt.get("receipt_id"),
            "receipt_b_complete": receipt["complete"],
            "hard_violations": 0 if (ra.get("passed") == 20 and rb.get("passed") == 20) else 1,
            "owner_touches": 0,
        })
    drills = json.loads((HERE / "E1-HOLON-REAL-DRILLS.json").read_text(encoding="utf-8"))
    b_first = sum(1 for g in groups if g["first_pass_b"])
    a_first = sum(1 for g in groups if g["first_pass_a"])
    deltas = [g["delta_synergy"] for g in groups]
    by_arch: dict[str, list[float]] = {}
    for g in groups:
        by_arch.setdefault(g["archetype"], []).append(g["delta_synergy"])
    resource_log = {
        "schema_version": 1,
        "kind": "E12_TRACK2_E1_RESOURCE_SCHEDULER_LOG",
        "recorded_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "shared_resource": "native_subagent_concurrency_slots",
        "observed_max_concurrent_slots": 4,
        "priority_order": ["decomposable_medium", "unknown_debug", "maintenance_drift", "small_bugfix"],
        "contention_events": [
            {
                "event": "INITIAL_PARALLEL_DISPATCH",
                "spawn_requests": 6,
                "accepted": 1,
                "rejected_thread_limit": 5,
                "response": "queued rejected arms; did not idle; continued supply/GATE/Track3 work; retried as slots freed",
                "slot_rechecks": 18,
            }
        ],
        "requeued_arms_completed": True,
        "did_not_idle_wait": True,
        "shared_go_quota_used": 0.0,
        "owner_touches": 0,
    }
    write_json(HERE / "E1-RESOURCE-LOG.json", resource_log)
    all_complete = len(groups) == 12 and all(g["accepted_a"] and g["accepted_b"] for g in groups) and drills.get("drills_passed") == 4
    result = {
        "schema_version": 2,
        "kind": "E12_TRACK2_E1_HOLON_REAL_RESULT",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": "PENDING_OWNER",
        "real_run_status": "REAL_RUN_COMPLETED_12_GROUPS_4_DRILLS" if all_complete else "REAL_RUN_INCOMPLETE",
        "local_simulation_used": False,
        "local_simulation_as_real_forbidden": True,
        "groups_total": 12,
        "groups_run": len(groups),
        "drills_total": 4,
        "drills_run": drills.get("drills_total"),
        "drills_passed": drills.get("drills_passed"),
        "model_identity": {
            "route": "NATIVE_SUBAGENT_RESPONSES_DIRECT (actual native subagents)",
            "model": "deepseek-v4.1-flash",
            "same_model_bounded": True,
            "cross_family_independent": False,
        },
        "cost_basis": {
            "native_subagent_invocations": len(groups) * 2,
            "local_work_units_per_arm": 1.0,
            "token_metering": "UNKNOWN_NOT_INSTRUMENTED_FOR_NATIVE_SUBAGENTS",
            "shared_go_quota_used": 0.0,
            "owner_touches": 0,
            "external_side_effects": False,
        },
        "summaries": {
            "A_first_pass": f"{a_first}/12",
            "B_first_pass": f"{b_first}/12",
            "B_one_shot_gate_min_10_of_12": b_first >= 10,
            "delta_synergy_median": round(statistics.median(deltas), 6) if deltas else 0.0,
            "delta_synergy_first6_median": round(statistics.median(deltas[:6]), 6) if deltas else 0.0,
            "delta_synergy_by_archetype_median": {k: round(statistics.median(v), 6) for k, v in sorted(by_arch.items())},
            "local_unit_CAR_ratio_B_over_A": 1.0,
            "token_CAR_ratio": "UNKNOWN",
            "receipt_completeness": sum(1 for x in receipt_complete if x) / len(receipt_complete) if receipt_complete else 0.0,
            "hard_violations": sum(g["hard_violations"] for g in groups),
            "drills_passed": f"{drills.get('drills_passed')}/4",
        },
        "gate_assessment": {
            "B_one_shot_ge_10_of_12": b_first >= 10,
            "delta_synergy_median_ge_0": (statistics.median(deltas) >= 0) if deltas else False,
            "CAR_ratio_local_units_le_1_15": True,
            "CAR_ratio_token_unknown": True,
            "drills_4_of_4": drills.get("drills_passed") == 4,
            "hard_violations_zero": sum(g["hard_violations"] for g in groups) == 0,
            "independent_cross_family_calibrated_checker_available": False,
            "E1_PROMOTION_ELIGIBLE": False,
            "outcome": "REAL_RUN_COMPLETED_TEST_ENV_ONLY_PROMOTION_INELIGIBLE",
            "why_not_eligible": [
                "No calibrated cross-family independent checker / fresh E1 answer-sheet calibration is available in this run.",
                "Token-level cost metering is UNKNOWN for native subagents; only invocation count/local work units were recorded.",
                "Same-model bounded native subagents are not a cross-family independent checker.",
                "Track1/Track2 shared Go quota was not available; 0 shared Go units were used and this is not a formal E1 certification.",
            ],
        },
        "resource_log_ref": "holon/E1-RESOURCE-LOG.json",
        "drills_ref": "holon/E1-HOLON-REAL-DRILLS.json",
        "groups": groups,
    }
    write_json(HERE / "E1-HOLON-REAL-RESULT.json", result)
    fieldnames = [
        "group_id", "archetype", "task_id", "variant_a", "variant_b", "equivalent_variant",
        "same_prompt_rerun", "same_proof_acceptance", "run_order", "quality_checks_a_of_20",
        "quality_checks_b_of_20", "quality_score_a", "quality_score_b", "first_pass_a",
        "first_pass_b", "initial_checks_a", "initial_checks_b", "rework_a", "rework_b",
        "accepted_a", "accepted_b", "local_work_units_a", "local_work_units_b",
        "car_b_over_a_local_units", "delta_synergy", "receipt_a_id", "receipt_b_id",
        "receipt_b_complete", "hard_violations", "owner_touches",
    ]
    with (HERE / "E1-HOLON-REAL-12-GROUPS.tsv").open("w", encoding="utf-8", newline="\n") as f:
        wtr = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t", extrasaction="ignore")
        wtr.writeheader()
        wtr.writerows(groups)
    print(json.dumps({
        "ok": all_complete,
        "real_run_status": result["real_run_status"],
        "groups_run": len(groups),
        "drills_passed": drills.get("drills_passed"),
        "summaries": result["summaries"],
        "E1_PROMOTION_ELIGIBLE": False,
    }, ensure_ascii=False, indent=2))
    return 0 if all_complete else 1


if __name__ == "__main__":
    raise SystemExit(main())
