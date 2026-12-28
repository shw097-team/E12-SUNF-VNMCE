#!/usr/bin/env python3
"""Record the real Gen1 HARNESS/LOOP/RCA rounds (including honest incidents)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from swngenie.common import CLAIM_CEILING, utc_now, write_json  # noqa: E402


def main() -> int:
    rounds = [
        {
            "round": 1,
            "phase": "PREFLIGHT_AUTHORITY_RERUN",
            "observed": "authority replay initially returned FAIL: current 00_索引.md (63,766B, 17:46 Gen0 append) differed from the 17:21 authority snapshot hash (58,703B).",
            "rca": "Authority receipt was valid for its 17:21 time slice; Gen0 appended its own section to the secondary index at 17:46. The 40 authoritative root was unchanged. Initial replay compared the live secondary index against the historical slice.",
            "fix": "Replay checks the recorded 46/46 receipt + unchanged 40/39 root hashes + conflict register unique dispositions + index append note; no original modified.",
            "evidence": "evidence/preflight.json; evidence/gen0-rerun.json",
            "status": "CONVERGED",
        },
        {
            "round": 2,
            "phase": "GATE_CALIBRATION_FIX",
            "observed": "Calibration dry run showed false_reject=40 on the 40 valid cases.",
            "rca": "Base positive fixture still carried old calibration_id CAL-2026-12-28-01 and pre-registered floor 200, while Gen1 calibration record declared CAL-GEN1-DET-20261228 floor 74.",
            "fix": "Added _real_base_case() to normalize calibration ids/floor and rebuild calibration object; rerun.",
            "evidence": "evidence/gate-real/calibration/calibration.json",
            "status": "CONVERGED",
        },
        {
            "round": 3,
            "phase": "GATE_HOLDOUT_FIX",
            "observed": "Holdout rerun missed 1/10 (HB-MISSING-CANDIDATE passed).",
            "rca": "_with_case_ids was applied after mutation and silently re-added candidate.candidate_id, undoing the missing-field mutation.",
            "fix": "Apply case ids before mutation; rerun known-bad 21/21 caught, holdout 10/10 caught, intersection 0, calibration n=80 false_release=0 false_reject=0.",
            "evidence": "evidence/gate-real/sets/sets-manifest.json; evidence/gate-real/calibration/calibration.json",
            "status": "CONVERGED",
        },
        {
            "round": 4,
            "phase": "FAKE_COMPLETION_INJECTION_FIX",
            "observed": "First real workorder run: fake injections 11/12 intercepted, INJ-11 IOEL completion-verdict injection reported UNEXPECTED_ALLOW.",
            "rca": "IOEL public methods return typed refusal dict envelopes instead of raising exceptions; the injection harness only caught exceptions and misread the returned TypedRefusal.",
            "fix": "Harness now checks isinstance(result, ioel.TypedRefusal) and asserts code IOEL_COMPLETION_VERDICT_FORBIDDEN; all IOEL calls in workorder also fail closed on typed return. Rerun -> 12/12 intercepted, 0 missed, PASS.",
            "evidence": "evidence/workorder/fake-completion-injections.json; evidence/workorder/result.json",
            "status": "CONVERGED",
        },
        {
            "round": 5,
            "phase": "G4_ANCHOR_GRADE_FIX",
            "observed": "Initial G4 classification treated T3/T4 weak sources as support-with-limit for 3 mechanisms, leaving only 1 no-anchor downgrade.",
            "rca": "Under Gen0 G4 rules vendor self-report/community repo cannot be an independent strong anchor; only T1 independent measurement or T2 official source count, and the T1 memory paper did not anchor these mechanisms.",
            "fix": "Reclassified all 4 mechanisms as NO_ANCHOR with weak-support retained as limitation, downgraded one step to DESIGN_ONLY; reran gate-real and E12 candidates (5/5 still pass with explicit downgrade declarations).",
            "evidence": "evidence/gate-real/g4/receipts.json; evidence/e12/final.json",
            "status": "CONVERGED",
        },
        {
            "round": 6,
            "phase": "VERIFY_ALL_FIX",
            "observed": "verify_all first run 34/35: static AES_Workspace write-path scan false-positived on read-only mentions in host_gate.py/build_ambp1.py/verify_all.py.",
            "rca": "Coarse substring scan treated documentation/read literals as write paths.",
            "fix": "Replaced with AST write-call target scan; rerun 35/35 PASS; pytest 145 + 40 passed.",
            "evidence": "evidence/verification.json; evidence/pytest-swngenie.log; evidence/pytest-maker.log",
            "status": "CONVERGED",
        },
    ]
    body = {
        "schema": "SWNF-GEN1-LOOP-LOG/1",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "loop_round_limit": None,
        "forced_rca_every_rounds": 5,
        "rounds": rounds,
        "integrity_incidents": [
            {
                "incident": "During start-up receipt replay, invoking threshold-check.py in place rewrote Gen0/thresholds/threshold-validation.json generated_at timestamp (content still valid, original write was unintended).",
                "remediation": "Restored exact original bytes (sha256 6f7976fbb81cacc779cb2eaf4f6d9f35dbb9c752b2d18096530f62d19e2c68bf) matching DELIVERY-MANIFEST-GEN0.json; verify_all now rechecks every Gen0 delivery-manifest file hash and passes.",
                "impact": "No substantive Gen0 data changed; only timestamp field/mtime during replay; restored content hash exact.",
                "status": "REMEDIATED_AND_VERIFIED",
            }
        ],
        "converged": all(r["status"] == "CONVERGED" for r in rounds),
    }
    write_json(ROOT / "evidence" / "loop-log.json", body)
    print(json.dumps({"rounds": len(rounds), "integrity_incidents": len(body["integrity_incidents"]), "converged": body["converged"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
