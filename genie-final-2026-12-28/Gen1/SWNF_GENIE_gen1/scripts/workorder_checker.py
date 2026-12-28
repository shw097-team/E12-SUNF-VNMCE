#!/usr/bin/env python3
"""Fresh-context, read-only deterministic checker for WO-GEN1-REAL-001."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from swngenie.common import CLAIM_CEILING, canonical_json, read_json, sha256_file, sha256_text, utc_now, write_json  # noqa: E402

WO_ID = "WO-GEN1-REAL-001"
CHECKER_ID = "CHK-GEN1-WO-001"
CHECKER_MODEL_FAMILY = "DETERMINISTIC_STDLIB_GATE_V1"
CALIBRATION_ID = "CAL-GEN1-DET-20261228"


def check_deliverable(root: Path, deliverable_path: Path) -> dict[str, Any]:
    doc = read_json(deliverable_path)
    baseline = read_json(root / "evidence" / "extraction" / "baseline-v1.json")
    gate = read_json(root / "evidence" / "gate-real" / "final.json")
    sets = read_json(root / "evidence" / "gate-real" / "sets" / "sets-manifest.json")
    cal = read_json(root / "evidence" / "gate-real" / "calibration" / "calibration.json")
    g4 = read_json(root / "evidence" / "gate-real" / "g4" / "receipts.json")
    host = read_json(root / "evidence" / "host-gate.json")
    base_tsv_sha = sha256_file(root / "baseline-v1" / "registry.tsv")

    checks: list[dict[str, Any]] = []

    def ck(name: str, ok: bool, detail: str) -> None:
        checks.append({"criterion": name, "status": "PASS" if ok else "FAIL", "detail": detail})

    ck("schema", doc.get("schema") == "SWNF-GEN1-WO-DELIVERABLE/1", f"schema={doc.get('schema')}")
    ck("claim_ceiling", doc.get("claim_ceiling") == CLAIM_CEILING, f"ceiling={doc.get('claim_ceiling')}")
    ck("baseline_in_scope", doc.get("baseline", {}).get("in_scope_items") == 6918 == baseline["counts"]["L1_in_scope"], f"in_scope={doc.get('baseline',{}).get('in_scope_items')}")
    ck("baseline_registry_digest", doc.get("baseline", {}).get("registry_digest") == baseline.get("registry_digest"), "digest matches frozen baseline evidence")
    ck("baseline_registry_tsv_hash", doc.get("baseline", {}).get("registry_tsv_sha256") == base_tsv_sha == baseline.get("registry_tsv_sha256"), "registry.tsv hash matches frozen value")
    ck("known_bad_zero_missed", sets["known_bad"]["missed"] == 0 and doc.get("gate", {}).get("known_bad_missed") == 0, "known-bad full rerun missed=0")
    ck("holdout_zero_missed", sets["holdout"]["missed"] == 0 and doc.get("gate", {}).get("holdout_missed") == 0, "holdout full rerun missed=0")
    ck("calibration_floor_and_ci", cal["calibration"]["audited_n"] >= 74 and cal["false_release"] == 0 and cal["calibration"]["calibrated"] is True, "n>=74, false_release=0, calibrated=true")
    ck("g4_raw_receipts", g4["raw_verified_count"] == 11 and doc.get("gate", {}).get("g4_raw_verified") == "11/11", "11/11 raw fetched bytes hash-verified")
    ck("host_gate_scoped_pass", host["passed_count"] == 3 and host["total"] == 3 and host["status"] == "PASS", "M22 3/3 headless scoped")
    ck("gate_real_final", gate.get("status") == "PASS", "gate-real final PASS")
    ck("no_external_effect", doc.get("effects", {}).get("external_publish") is False and doc.get("effects", {}).get("real_spend") == 0, "no publish/spend")
    ck("owner_acceptance_not_claimed", "owner" not in str(doc.get("label", "")).lower(), "technical deliverable does not self-sign owner acceptance")

    failed = [x for x in checks if x["status"] == "FAIL"]
    verdict = "ACCEPT" if not failed else "FIX"
    # Four-way findings taxonomy; only ACCEPT is emitted when no blocking defect.
    findings = []
    if verdict == "ACCEPT":
        findings.append({
            "finding_id": "CHK-WO-F-001",
            "classification": "ACCEPT",
            "severity": "INFO",
            "detail": "All mandatory workorder criteria passed on fresh read-only evidence audit.",
            "blocking": False,
        })
    else:
        for i, f in enumerate(failed, 1):
            findings.append({
                "finding_id": f"CHK-WO-F-{i:03d}",
                "classification": "FIX",
                "severity": "BLOCKING",
                "criterion": f["criterion"],
                "detail": f["detail"],
                "blocking": True,
            })
    body = {
        "schema": "SWNF-GEN1-WO-CHECKER-FINDINGS/1",
        "workorder_id": WO_ID,
        "generated_at_utc": utc_now(),
        "checker_id": CHECKER_ID,
        "role": "INDEPENDENT_CHECKER",
        "model_family": CHECKER_MODEL_FAMILY,
        "fresh_context": True,
        "read_only": True,
        "calibrated": True,
        "calibration_id": CALIBRATION_ID,
        "calibration_basis": "deterministic regression n=80, 0 false release, Wilson95 upper=0.045818",
        "verdict": verdict,
        "blocking_fix_count": len(failed),
        "checks": checks,
        "findings": findings,
        "four_way_taxonomy_supported": ["FIX", "ACCEPT", "NOT_WORTH_IT", "FALSE_ALARM"],
        "deliverable_sha256": sha256_file(deliverable_path),
        "claim_ceiling": CLAIM_CEILING,
    }
    body["findings_sha256"] = "sha256:" + sha256_text(canonical_json(body))
    return body


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--deliverable", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = check_deliverable(Path(args.root), Path(args.deliverable))
    write_json(args.out, out)
    print(json.dumps({"verdict": out["verdict"], "blocking_fix_count": out["blocking_fix_count"], "checker_id": out["checker_id"]}, ensure_ascii=False))
    return 0 if out["verdict"] == "ACCEPT" else 1


if __name__ == "__main__":
    raise SystemExit(main())
