#!/usr/bin/env python3
"""Evaluate acceptance-layer must-pass items from actual artifacts; never modifies sealed closure."""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

SESS = Path(__file__).resolve().parents[1]
BP = SESS.parent
CLOSURE = BP / "track2-closure-2026-12-29"
STAGE = Path(r"C:\Projects\Agent_Workspace\AES_Workspace\tmp\e12-push-stage")


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def J(p: Path):
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write_json(p: Path, obj) -> None:
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def closure_manifest_now() -> dict:
    m = J(CLOSURE / "seal" / "SEAL-MANIFEST.json")
    missing, mismatches = [], []
    for x in m["files"]:
        p = CLOSURE / x["path"]
        if not p.is_file():
            missing.append(x["path"])
        elif p.stat().st_size != x["bytes"] or sha(p) != x["sha256"]:
            mismatches.append(x["path"])
    listed = {x["path"] for x in m["files"]}
    extras = []
    for p in CLOSURE.rglob("*"):
        if p.is_file():
            rel = p.relative_to(CLOSURE).as_posix()
            if rel.startswith("seal/") or "__pycache__" in rel or rel.endswith(".pyc"):
                continue
            if rel not in listed:
                extras.append(rel)
    h = hashlib.sha256()
    for x in m["files"]:
        h.update((x["path"] + "\x00" + x["sha256"] + "\x00" + str(x["bytes"]) + "\n").encode())
    return {"manifest_sha256": sha(CLOSURE / "seal" / "SEAL-MANIFEST.json"), "tree_sha256": h.hexdigest(), "file_count": len(m["files"]), "total_bytes": sum(x["bytes"] for x in m["files"]), "missing": missing, "mismatches": mismatches, "extras": extras, "unchanged": not missing and not mismatches and not extras and h.hexdigest() == m["tree_sha256"]}


def main() -> int:
    receipt = J(SESS / "OWNER-ACCEPTANCE-RECEIPT.json")
    ref = J(SESS / "control" / "CLOSURE-SEAL-REFERENCE.json")
    sync = J(SESS / "STATUS-SYNC.json")
    scan = J(SESS / "scan" / "PRE-PUSH-SECRET-SCAN.json")
    boundary = J(SESS / "scan" / "PUSH-CONTENT-BOUNDARY.json")
    meta = J(SESS / "REMOTE-REPO-METADATA.json")
    push = J(SESS / "PUSH-RECEIPT.json")
    readback = J(SESS / "PUSH-READBACK-RECEIPT.json")
    audit = J(SESS / "review" / "ACCEPTANCE-INDEPENDENT-CHECK.json")
    final_scan = J(SESS / "scan" / "FINAL-PRE-PUSH-SECRET-SCAN.json")
    seal_addendum = J(SESS / "ACCEPTANCE-SEAL-ADDENDUM.json")
    cnow = closure_manifest_now()

    check_amp01 = (
        receipt.get("owner_acceptance") == "ACCEPTED_2026-12-29"
        and receipt.get("owner_acceptance_date") == "2026-12-29"
        and receipt.get("previous_owner_acceptance") == "PENDING_OWNER"
        and receipt.get("claim_ceiling") == "TEST_ENV_ONLY"
        and receipt.get("declared_claim_ceiling") == "DESIGN_ONLY"
        and receipt.get("sealed_evidence_body_modified") is False
        and ref.get("closure_sealed_body_unchanged_at_acceptance") is True
        and ref.get("closure_manifest_sha256") == receipt.get("accepted_object", {}).get("closure_manifest_sha256")
        and cnow["unchanged"]
        and cnow["manifest_sha256"] == ref.get("closure_manifest_sha256")
        and cnow["tree_sha256"] == ref.get("closure_tree_sha256")
        and cnow["file_count"] == 698
    )
    # Ensure originals still match hashes recorded at acceptance and synced copies have accepted status.
    targets = sync.get("targets", [])
    targets_ok = len(targets) == 5
    for t in targets:
        orig = BP / t["original"]
        synced = BP / t["synced_copy"]
        if not orig.is_file() or not synced.is_file():
            targets_ok = False
            continue
        if sha(orig) != t["original_sha256"] or sha(synced) != t["synced_sha256"]:
            targets_ok = False
    sr = (BP / "track2-acceptance-2026-12-29" / "status-sync" / "README.md").read_text(encoding="utf-8") if (SESS / "status-sync" / "README.md").is_file() else ""
    sh = (SESS / "status-sync" / "HANDOFF-S2-S3.md").read_text(encoding="utf-8") if (SESS / "status-sync" / "HANDOFF-S2-S3.md").is_file() else ""
    sc = (SESS / "status-sync" / "CLOSEOUT.md").read_text(encoding="utf-8") if (SESS / "status-sync" / "CLOSEOUT.md").is_file() else ""
    se = J(SESS / "status-sync" / "EXIT-GATE.json")
    typed_markers = [
        "G4" in sh and "NO_STRONG_ANCHOR" in sh and "dual_promotion_allowed=false" in sh,
        "166" in sh and "NOT_RUN" in sh,
        "Track1" in sh and "0" in sh,
        "4" in sh and "deferral" in sh,
        "356/360" in sh,
        "TEST_ENV_ONLY" in sh and "DESIGN_ONLY" in sh,
    ]
    check_amp02 = (
        targets_ok
        and "ACCEPTED_2026-12-29" in sh and "TRACK2_CLOSURE_OWNER_ACCEPTED_2026-12-29" in sh and "owner_acceptance：`PENDING_OWNER`" not in sh
        and "ACCEPTED_2026-12-29" in sc and "TRACK2_CLOSURE_OWNER_ACCEPTED_2026-12-29" in sc
        and se.get("owner_acceptance") == "ACCEPTED_2026-12-29" and se.get("final_status") == "TRACK2_CLOSURE_OWNER_ACCEPTED_2026-12-29"
        and se.get("all_exit_gates_pass") is True and se.get("claim_ceiling") == "TEST_ENV_ONLY" and se.get("declared_claim_ceiling") == "DESIGN_ONLY"
        and "ACCEPTED_2026-12-29" in sr
        and all(typed_markers)
        and sync.get("originals_unchanged_after_sync") is True
    )
    early_true_secrets = [f for f in scan.get("secret_findings", []) if f.get("true_secret")]
    final_true_secrets = final_scan.get("true_secret_findings", []) if isinstance(final_scan.get("true_secret_findings", []), list) else []
    final_bound_ok = (
        final_scan.get("push_allowed") is True
        and final_scan.get("scan_set_equals_push_set") is True
        and not final_true_secrets
        and final_scan.get("forbidden_paths") == []
        and final_scan.get("missing_files") == []
        and final_scan.get("mismatched_files") == []
        and final_scan.get("extra_files") == []
        and final_scan.get("payload_file_count_actual") == readback.get("payload_file_count_actual") == push.get("payload_file_count")
        and final_scan.get("repo_tracked_file_count_actual") == readback.get("repo_tracked_file_count_actual") == push.get("repo_tracked_file_count")
        and final_scan.get("push_manifest_sha256_actual") == readback.get("push_manifest_sha256_actual") == push.get("push_manifest_sha256")
        and final_scan.get("tree_sha256_computed_from_actual_files") == readback.get("payload_tree_sha256_computed_from_clone") == push.get("payload_tree_sha256")
    )
    check_amp03 = (
        scan.get("push_allowed") is True
        and not early_true_secrets
        and isinstance(scan.get("credential_file_excluded"), dict)
        and scan["credential_file_excluded"].get("in_verified_push_scope") is False
        and isinstance(scan.get("source_originals_excluded"), dict) and scan["source_originals_excluded"].get("status") == "CLEAN"
        and boundary.get("push_allowed") is True
        and boundary.get("findings") == []
        and boundary.get("credential_boundary", {}).get("in_verified_push_scope") is False
        and not (STAGE / "source").exists()
        and final_bound_ok
    )
    readme_text = (STAGE / "README.md").read_text(encoding="utf-8") if (STAGE / "README.md").is_file() else ""
    readme_req = ["TRACK2_CLOSURE_OWNER_ACCEPTED_2026-12-29", "TEST_ENV_ONLY", "DESIGN_ONLY", "ACCEPTED_2026-12-29", "G4", "166", "shadow", "deferral"]
    check_amp04 = (
        meta.get("is_public") is True
        and meta.get("visibility_after_push") in ("public", "PUBLIC")
        and meta.get("private_after_push") is False
        and push.get("push_succeeded") is True
        and push.get("visibility_public") is True
        and isinstance(push.get("repo_tracked_file_count"), int) and push["repo_tracked_file_count"] > 0
        and all(t in readme_text for t in readme_req)
        and readback.get("readback_ok") is True
        and readback.get("all_required_deliverables_present") is True
    )
    check_amp05 = (
        readback.get("readback_ok") is True
        and readback.get("payload_file_count_actual") == readback.get("payload_file_count_expected")
        and readback.get("repo_tracked_file_count_actual") == readback.get("repo_tracked_file_count_expected")
        and readback.get("payload_tree_sha256_computed_from_clone") == readback.get("payload_tree_sha256_expected")
        and readback.get("push_manifest_sha256_actual") == readback.get("push_manifest_sha256_expected")
        and readback.get("readme_status_line_actual") == readback.get("readme_status_line_expected")
        and all(readback.get("readme_status_checks", {}).values())
        and readback.get("missing_files") == [] and readback.get("mismatched_files") == [] and readback.get("extra_files") == []
        and readback.get("credential_bytes_found_in_remote") is False
        and readback.get("credential_path_strings_found_in_remote") == []
        and readback.get("source_originals_in_remote") is False
        and readback.get("all_required_deliverables_present") is True
    )
    check_amp07 = (
        seal_addendum.get("schema_version") == 1
        and seal_addendum.get("kind") == "E12_TRACK2_ACCEPTANCE_SEAL_ADDENDUM"
        and seal_addendum.get("original_closure_manifest_sha256") == cnow["manifest_sha256"]
        and seal_addendum.get("original_closure_tree_sha256") == cnow["tree_sha256"]
        and seal_addendum.get("sealed_body_unchanged") is True
        and bool(seal_addendum.get("acceptance_files"))
        and readback.get("all_required_deliverables_present") is True
        and all(k in readback.get("required_deliverables_present", {}) for k in readback.get("required_deliverables", []))
    )
    check_amp06 = (
        receipt.get("sealed_evidence_body_modified") is False
        and cnow["unchanged"]
        and readback.get("credential_bytes_found_in_remote") is False
        and readback.get("source_originals_in_remote") is False
        and "AMBP_ASSEMBLY" in receipt.get("not_authorized_by_this_acceptance", [])
        and "SUNF_INITIAL_IMPLEMENTATION" in receipt.get("not_authorized_by_this_acceptance", [])
        and "ACC2_GEN2" in receipt.get("not_authorized_by_this_acceptance", [])
        and "DUAL_PROMOTION" in receipt.get("not_authorized_by_this_acceptance", [])
        and (not audit or audit.get("blocking_count", 1) == 0)
    )

    def _row(mid, ok, obs):
        return {"id": mid, "status": "PASS" if ok else "FAIL", "observed": obs}

    results = [
        _row("AMP-01", check_amp01, {"owner_acceptance": receipt.get("owner_acceptance"), "closure_manifest_sha256": cnow["manifest_sha256"], "closure_tree_sha256": cnow["tree_sha256"], "closure_file_count": cnow["file_count"], "closure_unchanged_now": cnow["unchanged"], "missing": cnow["missing"], "mismatches": cnow["mismatches"], "extras": cnow["extras"]}),
        _row("AMP-02", check_amp02, {"status_sync_targets_ok": targets_ok, "exit_final_status": se.get("final_status"), "exit_owner_acceptance": se.get("owner_acceptance"), "claim_ceiling": se.get("claim_ceiling"), "declared_claim_ceiling": se.get("declared_claim_ceiling"), "typed_markers_present": typed_markers, "originals_unchanged": sync.get("originals_unchanged_after_sync")}),
        _row("AMP-03", check_amp03, {"push_allowed": scan.get("push_allowed"), "early_true_secrets": len(early_true_secrets), "credential_file_excluded": scan.get("credential_file_excluded") if isinstance(scan.get("credential_file_excluded"), bool) else bool(scan.get("credential_file_excluded")), "boundary_push_allowed": boundary.get("push_allowed"), "final_scan_present": bool(final_scan), "final_push_allowed": final_scan.get("push_allowed"), "final_scan_set_equals_push_set": final_scan.get("scan_set_equals_push_set"), "final_true_secrets": len(final_true_secrets), "final_bound_ok": final_bound_ok}),
        _row("AMP-04", check_amp04, {"repo_url": meta.get("repo_url"), "visibility": meta.get("visibility_after_push"), "private": meta.get("private_after_push"), "push_succeeded": push.get("push_succeeded"), "repo_tracked_file_count": push.get("repo_tracked_file_count"), "payload_file_count": push.get("payload_file_count"), "readme_required_tokens_present": all(t in readme_text for t in readme_req), "all_required_deliverables_present": readback.get("all_required_deliverables_present")}),
        _row("AMP-05", check_amp05, {"readback_ok": readback.get("readback_ok"), "remote_head_sha": readback.get("remote_head_sha"), "payload_file_count": readback.get("payload_file_count_actual"), "repo_tracked_file_count": readback.get("repo_tracked_file_count_actual"), "payload_tree_sha256": readback.get("payload_tree_sha256_computed_from_clone"), "manifest_sha256": readback.get("push_manifest_sha256_actual"), "readme_status_line": readback.get("readme_status_line_actual"), "readme_status_checks": readback.get("readme_status_checks"), "credential_path_strings_found": readback.get("credential_path_strings_found_in_remote")}),
        _row("AMP-06", check_amp06, {"closure_unchanged": cnow["unchanged"], "credential_in_remote": readback.get("credential_bytes_found_in_remote"), "source_originals_in_remote": readback.get("source_originals_in_remote"), "audit_blocking": audit.get("blocking_count"), "not_authorized": receipt.get("not_authorized_by_this_acceptance")}),
        _row("AMP-07", check_amp07, {"seal_addendum_present": bool(seal_addendum), "original_closure_manifest_sha256": seal_addendum.get("original_closure_manifest_sha256"), "all_required_deliverables_present": readback.get("all_required_deliverables_present"), "required_deliverable_count": len(readback.get("required_deliverables", []))}),
    ]
    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = [r["id"] for r in results if r["status"] != "PASS"]
    doc = {
        "schema_version": 1,
        "kind": "E12_TRACK2_ACCEPTANCE_MUST_PASS_RESULTS",
        "generated_at_utc": now_utc(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": "ACCEPTED_2026-12-29",
        "total": len(results),
        "passed": passed,
        "failed": len(failed),
        "failed_ids": failed,
        "all_pass": len(failed) == 0,
        "results": results,
    }
    write_json(SESS / "ACCEPTANCE-MUST-PASS-RESULTS.json", doc)
    print(json.dumps({"ok": len(failed) == 0, "passed": passed, "total": len(results), "failed_ids": failed}, ensure_ascii=False, indent=2))
    return 0 if len(failed) == 0 else 1
if __name__ == "__main__":
    raise SystemExit(main())
