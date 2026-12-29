#!/usr/bin/env python3
"""Read-only final verification of the sealed closure session (writes only under seal/)."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import CLAIM_CEILING, OWNER_ACCEPTANCE, SESSION_DIR, load_json, sha256_file, utc_now, write_json

SEAL = SESSION_DIR / "seal"


def main() -> int:
    manifest = load_json(SEAL / "SEAL-MANIFEST.json")
    receipt = load_json(SEAL / "SEAL-RECEIPT.json")
    restore = load_json(SEAL / "RESTORE-RERUN.json")
    shared = load_json(SEAL / "SHARED-RECEIPT-ACCOUNT-APPEND.json")
    secret = load_json(SEAL / "SECRET-SCAN.json")
    archive = load_json(SESSION_DIR / "preflight" / "ARCHIVE-HASH-FINAL.json")
    mp = load_json(SESSION_DIR / "control" / "MUST-PASS-RESULTS.json")
    ext = load_json(SESSION_DIR / "review" / "EXTERNAL-SECOND-SEAT-REVIEW.json")
    rca = load_json(SESSION_DIR / "review" / "RCA-LOOP.json")
    exit_doc = load_json(SESSION_DIR / "EXIT-GATE.json")
    refresh = load_json(SESSION_DIR / "review" / "POST-REVIEW-REFRESH.json")
    mismatches, missing, extra = [], [], []
    listed = {x["path"] for x in manifest["files"]}
    for x in manifest["files"]:
        p = SESSION_DIR / x["path"]
        if not p.is_file():
            missing.append(x["path"])
        elif p.stat().st_size != x["bytes"] or sha256_file(p) != x["sha256"]:
            mismatches.append(x["path"])
    for p in SESSION_DIR.rglob("*"):
        if p.is_file():
            rel = p.relative_to(SESSION_DIR).as_posix()
            if rel.startswith("seal/") or "__pycache__" in rel or rel.endswith(".pyc"):
                continue
            if rel not in listed:
                extra.append(rel)
    manifest_sha = sha256_file(SEAL / "SEAL-MANIFEST.json")
    checks = {
        "seal_manifest_integrity": not missing and not mismatches and not extra,
        "seal_receipt_matches_manifest": receipt.get("seal_manifest_sha256") == manifest_sha and receipt.get("seal_manifest_tree_sha256") == manifest["tree_sha256"],
        "restore_rerun_ok": restore.get("ok") is True and all(c.get("exit") == 0 for c in restore.get("commands", [])),
        "restore_original_unchanged": restore.get("original_after_restore_check", {}).get("ok") is True,
        "archive_final_verified": archive.get("all_files_verified") is True,
        "secret_scan_clean": secret.get("clean") is True,
        "shared_receipt_prefix_unchanged": shared.get("prefix_unchanged") is True,
        "external_review_accept_zero_blocking": ext.get("verdict") == "ACCEPT" and ext.get("blocking_finding_count") == 0 and ext.get("model_gate_pass") is True,
        "rca_all_blocking_resolved": rca.get("all_blocking_resolved") is True and rca.get("blocking_finding_count") == 0,
        "post_review_refresh_ok": refresh.get("ok") is True,
        "must_pass_all_pass": mp.get("all_pass") is True and mp.get("passed") == 33 and mp.get("failed") == 0,
        "exit_gate_closed": exit_doc.get("all_exit_gates_pass") is True and "ALL_EXIT_GATES_PASS" in str(exit_doc.get("final_status")),
        "claim_ceilings": exit_doc.get("claim_ceiling") == CLAIM_CEILING and exit_doc.get("declared_claim_ceiling") == "DESIGN_ONLY" and exit_doc.get("owner_acceptance") == OWNER_ACCEPTANCE,
        "no_assembly_or_promotion": exit_doc.get("direct_metrics", {}).get("s3_assembly_executed") is False and exit_doc.get("direct_metrics", {}).get("s3_merged_master_produced") is False and exit_doc.get("direct_metrics", {}).get("g4_dual_promotion_allowed_any") is False,
    }
    ok = all(checks.values())
    doc = {
        "schema_version": 1,
        "kind": "E12_TRACK2_FINAL_SEAL_VERIFICATION",
        "verified_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "ok": ok,
        "checks": checks,
        "failed_checks": [k for k, v in checks.items() if not v],
        "manifest_sha256": manifest_sha,
        "manifest_tree_sha256": manifest["tree_sha256"],
        "file_count": manifest["file_count"],
        "total_bytes": manifest["total_bytes"],
        "missing": missing,
        "mismatches": mismatches,
        "extra": extra,
        "final_status": exit_doc.get("final_status"),
        "must_pass": f"{mp.get('passed')}/{mp.get('total')}",
        "external_review": {"verdict": ext.get("verdict"), "blocking": ext.get("blocking_finding_count"), "model_id": ext.get("model_id"), "provenance": ext.get("provenance")},
        "cost_reported_usd": load_json(SESSION_DIR / "ledger" / "COST-LEDGER.json").get("reported_cost_usd_total"),
        "note": "Read-only final verification of sealed closure; this file lives under seal/ and is excluded from the manifest by design.",
    }
    write_json(SEAL / "FINAL-VERIFICATION.json", doc)
    print(json.dumps({"ok": ok, "checks_failed": doc["failed_checks"], "must_pass": doc["must_pass"], "final_status": doc["final_status"], "external": doc["external_review"], "cost_reported_usd": doc["cost_reported_usd"], "seal_manifest_sha256": manifest_sha}, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
