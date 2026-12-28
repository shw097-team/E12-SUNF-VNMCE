#!/usr/bin/env python3
"""LAFE seat-1 real workorder build step (writes only the requested output)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from swngenie.common import (  # noqa: E402
    CLAIM_CEILING,
    canonical_json,
    read_json,
    sha256_file,
    sha256_text,
    utc_now,
    write_json,
)

WO_ID = "WO-GEN1-REAL-001"


def build_deliverable(root: Path, intent_hash: str) -> dict[str, Any]:
    baseline = read_json(root / "evidence" / "extraction" / "baseline-v1.json")
    gate = read_json(root / "evidence" / "gate-real" / "final.json")
    host = read_json(root / "evidence" / "host-gate.json")
    baseline_tsv = root / "baseline-v1" / "registry.tsv"
    baseline_actual = sha256_file(baseline_tsv)

    gate_sets = read_json(root / "evidence" / "gate-real" / "sets" / "sets-manifest.json")
    gate_cal = read_json(root / "evidence" / "gate-real" / "calibration" / "calibration.json")
    gate_g4 = read_json(root / "evidence" / "gate-real" / "g4" / "receipts.json")

    assertions = {
        "baseline_in_scope_6918": baseline.get("counts", {}).get("L1_in_scope") == 6918,
        "baseline_registry_tsv_matches_recorded": baseline_actual
        == baseline.get("registry_tsv_sha256"),
        "known_bad_full_rerun_zero_missed": gate_sets.get("known_bad", {}).get("missed") == 0,
        "holdout_full_rerun_zero_missed": gate_sets.get("holdout", {}).get("missed") == 0,
        "known_bad_holdout_intersection_zero": gate_sets.get("intersection_count") == 0,
        "calibration_floor_74_met": gate_cal.get("calibration", {}).get("audited_n", 0) >= 74,
        "calibration_zero_false_release": gate_cal.get("false_release") == 0,
        "g4_raw_hash_verified_11_of_11": gate_g4.get("raw_verified_count") == 11
        and gate_g4.get("raw_total") == 11,
        "host_gate_3_of_3": host.get("passed_count") == 3 and host.get("total") == 3,
        "gate_real_final_pass": gate.get("status") == "PASS",
    }
    if not all(assertions.values()):
        raise SystemExit("BUILD_ASSERTIONS_FAILED: " + ",".join(k for k, v in assertions.items() if not v))

    body: dict[str, Any] = {
        "schema": "SWNF-GEN1-WO-DELIVERABLE/1",
        "workorder_id": WO_ID,
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "label": "GEN1_PRIVATE_STANDARD_THIN_WORKORDER_DELIVERABLE",
        "builder_actor": "LAFE-SEAT-1",
        "intent_hash": intent_hash,
        "baseline": {
            "l0_items": baseline["counts"]["L0_total"],
            "in_scope_items": baseline["counts"]["L1_in_scope"],
            "registry_rows": baseline["counts"]["registry_rows"],
            "registry_digest": baseline["registry_digest"],
            "registry_tsv_sha256": baseline_actual,
            "disposition_counts": baseline["counts"]["disposition_counts"],
            "trial_pool_n": baseline["trial_pool"]["n"],
        },
        "gate": {
            "known_bad_count": gate_sets["known_bad"]["count"],
            "known_bad_missed": gate_sets["known_bad"]["missed"],
            "holdout_count": gate_sets["holdout"]["count"],
            "holdout_missed": gate_sets["holdout"]["missed"],
            "calibration_n": gate_cal["calibration"]["audited_n"],
            "calibration_false_release": gate_cal["false_release"],
            "calibration_wilson_upper": gate_cal["calibration"]["false_release_ci_upper"],
            "g4_raw_verified": f"{gate_g4['raw_verified_count']}/{gate_g4['raw_total']}",
            "g4_mechanisms": gate_g4["metrics"]["mechanisms_total"],
            "g4_no_anchor_downgraded": gate_g4["metrics"]["no_anchor_registered_and_downgraded"],
        },
        "host_gate": {
            "passed": f"{host['passed_count']}/{host['total']}",
            "status": host["status"],
            "scope": host["scope"],
        },
        "assertions": assertions,
        "effects": {
            "external_publish": False,
            "real_spend": 0,
            "source_original_mutated": False,
            "aes_workspace_mutated_by_this_workorder": False,
            "formal_enterprise_claim": False,
        },
    }
    body["deliverable_body_sha256"] = "sha256:" + sha256_text(canonical_json(body))
    return body


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--intent-hash", required=True)
    args = ap.parse_args()
    doc = build_deliverable(Path(args.root), args.intent_hash)
    write_json(args.out, doc)
    print(json.dumps({"ok": True, "out": str(args.out), "deliverable_body_sha256": doc["deliverable_body_sha256"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
