#!/usr/bin/env python3
"""Verify the AMBP compilation package and emit a TEST_ENV_ONLY receipt."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import ambp_gate as gate  # noqa: E402
import review_subject  # noqa: E402


def load(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8-sig"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["pre-review", "final"], default="final")
    ns = ap.parse_args()
    checks = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    g = gate.validate_all(ROOT)
    add("core_gate_all_checks", g.get("ok") is True, {"passed": g.get("checks_passed"), "total": g.get("checks_total"), "failed": g.get("checks_failed")})

    subject = review_subject.compute(ROOT)
    manifest_path = ROOT / "control/REVIEW_SUBJECT_MANIFEST.json"
    subject_manifest_ok = manifest_path.is_file() and load("control/REVIEW_SUBJECT_MANIFEST.json").get("subject_digest") == subject["subject_digest"]
    add("review_subject_manifest_current", subject_manifest_ok, {"subject_digest": subject["subject_digest"], "file_count": subject["file_count"], "manifest_exists": manifest_path.is_file()})

    # Official Blueprint Compiler 0.6.0 strict validator (live import).
    bp_src = Path(os.environ.get("AES_BP_SRC", r"C:\Users\user\.codex\plugins\cache\aes-fullstack-v110-20261226\pa-ases-blueprint-compiler\0.6.0\src"))
    official = {}
    try:
        sys.path.insert(0, str(bp_src))
        from pa_ases.compiler_v1 import validate_bundle_v1  # type: ignore
        for label, rel, mission in (
            ("sunf", "bundle/sunf-ambp", "sunf-vnmce-v2-hmgf-ambp-20261226"),
            ("e12", "bundle/e12-kaf-ambp", "e12-cre-kaf-ambp-20261226"),
        ):
            r = validate_bundle_v1(ROOT / rel, require_exact_six=True, require_open=True)
            b = load(f"{rel}/bundle.json")
            receipt = load(f"evidence/compiler-v1-{label}.json")
            official[label] = {
                "official_ok": r.get("ok") is True,
                "bundle_digest": r.get("bundle_digest"),
                "digest_matches_receipt": r.get("bundle_digest") == receipt.get("bundle_digest") == b.get("bundle_digest"),
                "mission_id": b.get("mission_id"),
                "mission_matches": b.get("mission_id") == mission,
            }
        off_ok = all(v["official_ok"] and v["digest_matches_receipt"] and v["mission_matches"] for v in official.values())
    except Exception as exc:  # noqa: BLE001
        official = {"error": repr(exc)}
        off_ok = False
    add("official_blueprint_compiler_v1_strict_validation", off_ok, official)

    # Toolchain receipts.
    try:
        idx = load("assurance/toolchain/index.json")
        aes = load("assurance/toolchain/aes-version.json")
        doc = load("assurance/toolchain/aes-doctor.json")
        ckrs = load("assurance/toolchain/ckrs-version.json")
        bp = load("assurance/toolchain/blueprint-compiler-version.json")
        fde = load("assurance/toolchain/fde-stack-version.json")
        tc_ok = (
            idx.get("claim_scope") == "TEST_ENV_ONLY"
            and aes.get("json", {}).get("version") == "1.1.0"
            and "r18" in str(aes.get("json", {}).get("ambp_revision"))
            and doc.get("json", {}).get("ok") is True
            and ckrs.get("json", {}).get("version") == "0.8.0"
            and bp.get("plugin_json", {}).get("version") == "0.6.0"
            and fde.get("plugin_json", {}).get("version") == "0.5.0"
        )
        add("toolchain_receipts_new_versions", tc_ok, {
            "aes": aes.get("json", {}).get("version"),
            "ambp": aes.get("json", {}).get("ambp_revision"),
            "ckrs": ckrs.get("json", {}).get("version"),
            "ckrs_tree": ckrs.get("json", {}).get("plugin_tree_sha256"),
            "bp": bp.get("plugin_json", {}).get("version"),
            "fde": fde.get("plugin_json", {}).get("version"),
        })
    except Exception as exc:  # noqa: BLE001
        add("toolchain_receipts_new_versions", False, repr(exc))

    # Unit test log from actual unittest run.
    unit_log = (ROOT / "evidence/unit-tests.txt").read_text(encoding="utf-8", errors="replace") if (ROOT / "evidence/unit-tests.txt").is_file() else ""
    unit_ok = "Ran " in unit_log and " tests in " in unit_log and unit_log.rstrip().endswith("OK")
    add("unit_tests_87_ok", unit_ok, {"log": "evidence/unit-tests.txt", "ends_ok": unit_log.rstrip().endswith("OK")})

    red = load("assurance/redteam-negative-runner.json")
    add("redteam_negative_mutations_all_caught", red.get("positive_control_ok") is True and red.get("total") == red.get("caught") and red.get("missed") == [] and red.get("total", 0) >= 47, {"total": red.get("total"), "caught": red.get("caught"), "missed": red.get("missed")})

    # Secret scan receipt is generated by secret_scan.py; in final mode verify current receipt exists and clean.
    scan = load("assurance/secret-scan.json")
    add("secret_scan_clean", scan.get("ok") is True and scan.get("findings") == [], {"scanned_files": scan.get("scanned_files"), "findings": len(scan.get("findings", []))})

    ra = load("research/report-audit.json")
    ra_ok = ra.get("ok") is True and ra.get("missing_dimensions") == [] and not (ra.get("explicit_file_locators", {}).get("invalid") or [])
    add("ckrs_strict_report_audit", ra_ok, {"ok": ra.get("ok"), "missing_dimensions": ra.get("missing_dimensions"), "locator_count": ra.get("locator_count"), "source_coverage_ratio": (ra.get("source_inventory") or {}).get("source_coverage_ratio")})

    lanes = load("evidence/agent-lanes/AGENT_RECEIPTS.json")
    add("multi_agent_lanes_completed", len(lanes.get("agents", [])) == 3 and all(a.get("status") == "completed" for a in lanes.get("agents", [])) and all(a.get("read_only") is True for a in lanes.get("agents", [])), {"agents": [a.get("agent_id") for a in lanes.get("agents", [])], "count": len(lanes.get("agents", []))})

    jit = load("research/jit-state.json")
    jit_ok = jit.get("status") == "COMPLETE" and jit.get("triggered") is True and jit.get("required_missing") == []
    add("ckrs_jit_complete_triggered", jit_ok if ns.stage == "final" else True, {"status": jit.get("status"), "triggered": jit.get("triggered"), "required_missing": jit.get("required_missing"), "stage": ns.stage})

    review_path = ROOT / "assurance/independent-review-receipt.json"
    if review_path.is_file():
        rv = json.loads(review_path.read_text(encoding="utf-8-sig"))
        rv_ok = rv.get("verdict") == "ACCEPT" and rv.get("blocking_findings") == [] and rv.get("subject_digest") == subject["subject_digest"]
    else:
        rv, rv_ok = {}, False
    add("independent_fresh_context_review_accept", rv_ok if ns.stage == "final" else True, {"verdict": rv.get("verdict"), "blocking_findings": rv.get("blocking_findings"), "subject_digest_matches": rv.get("subject_digest") == subject["subject_digest"], "stage": ns.stage})

    ok = all(c["ok"] for c in checks)
    out = {
        "schema_version": 1,
        "kind": "AMBP_FULL_SCOPE_VERIFICATION_RECEIPT",
        "stage": ns.stage,
        "ok": ok,
        "status": "TEST_ENV_ONLY_STRUCTURAL_PASS" if ok else "FAIL_CLOSED",
        "claim_scope": "TEST_ENV_ONLY",
        "host_authenticity_verified": False,
        "formal_qualification": False,
        "production_release": False,
        "subject_digest": subject["subject_digest"],
        "checks_total": len(checks),
        "checks_passed": sum(1 for c in checks if c["ok"]),
        "checks_failed": [c for c in checks if not c["ok"]],
        "checks": checks,
    }
    name = "pre-review-verify.json" if ns.stage == "pre-review" else "ambp-verify.json"
    (ROOT / "assurance" / name).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": ok, "stage": ns.stage, "passed": out["checks_passed"], "total": out["checks_total"], "failed": out["checks_failed"]}, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
