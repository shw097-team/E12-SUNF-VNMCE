from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
GLOBAL = REPO / "global-integration-audit-2026-12-25"
RECEIPT = ROOT / "assurance" / "admission-verify.json"
CHECK_ONLY = "--check-only" in sys.argv


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(p: Path) -> str:
    return sha_bytes(p.read_bytes())


def load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def main() -> int:
    checks: list[dict] = []

    def add(name: str, ok: bool, detail) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    auth = load(ROOT / "control" / "OWNER_AUTHORIZATION.json")
    promo = load(ROOT / "control" / "PROMOTION_AUDIT.json")
    session_manifest = load(ROOT / "MANIFEST.json")
    global_manifest = load(GLOBAL / "MANIFEST.json")
    root_manifest = load(REPO / "MANIFEST.json")
    review = load(GLOBAL / "research/lanes/fresh_review/fresh_review_v3.json")

    add(
        "owner_authorization_explicit",
        auth.get("status") == "OWNER_AUTHORIZED_ADMISSION_FOR_AMBP_COMPILATION"
        and auth.get("status_zh") == "授權准入AMBP編製"
        and auth.get("authority", {}).get("mode") == "OWNER_DIRECT_EXPLICIT"
        and auth.get("authority", {}).get("ai_inferred") is False
        and bool(auth.get("authority", {}).get("verbatim_authorization_zh")),
        {
            "status": auth.get("status"),
            "status_zh": auth.get("status_zh"),
            "authority_mode": auth.get("authority", {}).get("mode"),
        },
    )

    blueprints = auth.get("admitted_blueprints", [])
    bp_results = []
    for item in blueprints:
        p = REPO / item["path"]
        actual_bytes = p.stat().st_size if p.is_file() else -1
        actual_sha = sha_file(p) if p.is_file() else None
        bp_results.append(
            {
                "id": item.get("id"),
                "path": item.get("path"),
                "bytes_match": actual_bytes == item.get("bytes"),
                "sha256_match": actual_sha == item.get("sha256"),
                "sha256": actual_sha,
            }
        )
    add(
        "admitted_blueprint_hashes_preserved",
        len(blueprints) == 2
        and all(x["bytes_match"] and x["sha256_match"] for x in bp_results),
        bp_results,
    )

    related_ok = True
    related_details = []
    for item in auth.get("admitted_related_evidence", []):
        p = REPO / item["path"]
        actual = sha_file(p) if p.is_file() else None
        ok = p.is_file() and p.stat().st_size == item.get("bytes") and actual == item.get("sha256")
        related_ok = related_ok and ok
        related_details.append({"path": item.get("path"), "ok": ok, "sha256": actual})
    add("admitted_related_evidence_hashes", related_ok, related_details)

    global_map = {e["path"]: e for e in global_manifest.get("files", [])}
    root_map = {e["path"]: e for e in root_manifest.get("files", [])}
    placement_results = []
    placement_ok = True
    for item in blueprints:
        rel = item["path"]
        gm = global_map.get(rel[len("global-integration-audit-2026-12-25/") :])
        rm = root_map.get(rel)
        ok = (
            gm is not None
            and gm.get("sha256") == item["sha256"]
            and rm is not None
            and rm.get("sha256") == item["sha256"]
            and rm.get("lifecycle") == "ADMITTED_FOR_AMBP_COMPILATION_PRIMARY"
        )
        placement_ok = placement_ok and ok
        placement_results.append(
            {
                "path": rel,
                "in_global_manifest": gm is not None,
                "in_root_manifest": rm is not None,
                "root_lifecycle": rm.get("lifecycle") if rm else None,
                "root_sha_matches": rm.get("sha256") == item["sha256"] if rm else False,
            }
        )
    add("promotion_placement_main_manifest_and_primary_lifecycle", placement_ok, placement_results)

    add(
        "fresh_review_v3_accept_zero_blocking",
        review.get("verdict") == "ACCEPT" and len(review.get("blocking_findings", [])) == 0,
        {
            "verdict": review.get("verdict"),
            "blocking_findings": len(review.get("blocking_findings", [])),
            "reviewed_at": review.get("reviewed_at"),
        },
    )

    old_reviews = review.get("boundary_confirmations", {}).get("v1_v2_unchanged_sha256", {})
    preserved = []
    for name, expected in old_reviews.items():
        p = GLOBAL / "research/lanes/fresh_review" / name
        actual = sha_file(p).upper() if p.is_file() else None
        preserved.append({"file": name, "preserved": actual == str(expected).upper()})
    add(
        "v1_v2_reject_history_preserved",
        bool(preserved) and all(x["preserved"] for x in preserved),
        preserved,
    )

    global_verify = load(GLOBAL / "assurance/global-audit-verify.json")
    add(
        "global_audit_verifier_19_of_19",
        global_verify.get("ok") is True
        and global_verify.get("checks_total") == 19
        and global_verify.get("checks_passed") == 19
        and global_verify.get("checks_failed") == [],
        {
            "ok": global_verify.get("ok"),
            "passed": global_verify.get("checks_passed"),
            "total": global_verify.get("checks_total"),
            "failed": global_verify.get("checks_failed"),
        },
    )
    red = load(GLOBAL / "assurance/redteam-negative-runner.json")
    add(
        "redteam_47_of_47_mutations_caught",
        red.get("total") == 47 and red.get("caught") == 47 and red.get("missed") == [],
        {"total": red.get("total"), "caught": red.get("caught"), "missed": red.get("missed")},
    )
    scan = load(GLOBAL / "assurance/secret-scan.json")
    add(
        "global_secret_scan_zero_findings",
        scan.get("ok") is True and scan.get("findings") == [],
        {"ok": scan.get("ok"), "findings": len(scan.get("findings", []))},
    )
    mverify = load(GLOBAL / "assurance/ckrs-manifest-verify.json")
    add(
        "ckrs_delivery_manifest_verify",
        mverify.get("ok") is True and mverify.get("errors") in ([], 0),
        {
            "ok": mverify.get("ok"),
            "file_count_manifest": mverify.get("file_count_manifest"),
            "file_count_actual": mverify.get("file_count_actual"),
            "errors": mverify.get("errors"),
        },
    )

    schema = load(GLOBAL / "deliverables/contracts/e12-cre-kaf-integration-contract-v2.schema.json")
    examples = sorted((GLOBAL / "deliverables/contracts/examples-v2").glob("*.json"))
    add(
        "strict_contract_v2_18_definitions_18_examples",
        len(schema.get("$defs", {})) == 18 and len(examples) == 18,
        {"definitions": len(schema.get("$defs", {})), "examples": len(examples)},
    )

    ledger = load(GLOBAL / "deliverables/GAP_REMEDIATION_LEDGER.json")
    holds = load(GLOBAL / "deliverables/remediation/OPEN_HOLD_REGISTER.json")
    disp = ledger.get("counts_by_disposition", {})
    add(
        "gap_ledger_98_and_open_holds_12",
        ledger.get("raw_gap_total") == 98
        and len(ledger.get("gaps", [])) == 98
        and disp.get("CLOSED_IN_REMEDIATED_DOCUMENT_SCHEMA_OR_HARNESS_SCOPE") == 68
        and disp.get("PARTIALLY_CLOSED_DOCUMENT_SCHEMA_HARNESS_RESIDUAL_OWNER_RUNTIME_HOLD") == 30
        and holds.get("status") == "HOLD"
        and len(holds.get("holds", [])) == 12,
        {
            "raw_gap_total": ledger.get("raw_gap_total"),
            "gaps_len": len(ledger.get("gaps", [])),
            "counts_by_disposition": disp,
            "holds_len": len(holds.get("holds", [])),
            "holds_status": holds.get("status"),
        },
    )

    c16 = load(GLOBAL / "deliverables/remediation/sunf-16-contract-traceability.json")
    i24 = load(GLOBAL / "deliverables/remediation/sunf-24-invariant-traceability.json")
    e12 = load(GLOBAL / "deliverables/remediation/SUNF-12-EVENT-TRACEABILITY.json")
    add(
        "traceability_16_contracts_24_invariants_12_events",
        len(c16.get("contracts", [])) == 16
        and len(i24.get("invariants", [])) == 24
        and len(e12.get("events", [])) == 12,
        {
            "contracts": len(c16.get("contracts", [])),
            "invariants": len(i24.get("invariants", [])),
            "events": len(e12.get("events", [])),
        },
    )
    tools = load(GLOBAL / "deliverables/remediation/tool-technology-coverage-matrix.json")
    add(
        "tool_matrix_167_rows",
        len(tools.get("tools", [])) == 167,
        {"tools": len(tools.get("tools", []))},
    )

    report_audit = load(GLOBAL / "research/report-audit.json")
    jit = load(GLOBAL / "research/jit-state.json")
    delivery = load(GLOBAL / "research/delivery-manifest.json")
    add(
        "research_report_audit_jit_delivery_manifest",
        report_audit.get("ok") is True
        and report_audit.get("missing_dimensions") == []
        and jit.get("status") == "COMPLETE"
        and jit.get("triggered") is True
        and jit.get("required_missing") == []
        and delivery.get("ok") is True
        and delivery.get("file_count") == 56,
        {
            "report_audit_ok": report_audit.get("ok"),
            "report_missing_dimensions": report_audit.get("missing_dimensions"),
            "jit_status": jit.get("status"),
            "jit_triggered": jit.get("triggered"),
            "jit_required_missing": jit.get("required_missing"),
            "delivery_manifest_ok": delivery.get("ok"),
            "delivery_file_count": delivery.get("file_count"),
        },
    )

    evidence_files = sorted((ROOT / "evidence").glob("*.txt"))
    evidence_details = []
    evidence_ok = len(evidence_files) >= 4
    for p in evidence_files:
        rel = p.relative_to(REPO).as_posix()
        rm = root_map.get(rel)
        ok = rm is not None and rm.get("sha256") == sha_file(p)
        evidence_ok = evidence_ok and ok
        evidence_details.append({"path": rel, "in_root_manifest": rm is not None, "ok": ok})
    add("admission_test_evidence_in_root_manifest", evidence_ok, evidence_details)

    inc = [
        x
        for x in root_manifest.get("included_sessions", [])
        if x.get("path") == f"{ROOT.name}/"
    ]
    inc_ok = (
        len(inc) == 1
        and inc[0].get("manifest_sha256") == sha_file(ROOT / "MANIFEST.json")
        and inc[0].get("manifest_file_count") == session_manifest.get("file_count")
    )
    add(
        "root_manifest_includes_admission_session",
        inc_ok,
        {
            "entry": inc[0] if inc else None,
            "session_manifest_file_count": session_manifest.get("file_count"),
        },
    )

    bad_layer = [
        x["path"]
        for x in blueprints
        if any(seg in x["path"].lower() for seg in ("/tmp/", "/scratch/", "/discard/", "/candidate_layer/"))
    ]
    add(
        "no_admitted_blueprint_in_discard_or_candidate_layer",
        not bad_layer,
        {"bad_layer_paths": bad_layer},
    )

    if RECEIPT.exists():
        rel = RECEIPT.relative_to(REPO).as_posix()
        receipt_hash = sha_file(RECEIPT)
        session_map = {e["path"]: e for e in session_manifest.get("files", [])}
        receipt_ok = (
            session_map.get("assurance/admission-verify.json", {}).get("sha256") == receipt_hash
            and root_map.get(rel, {}).get("sha256") == receipt_hash
        )
        add(
            "admission_verification_receipt_in_both_manifests",
            receipt_ok,
            {"path": rel, "sha256": receipt_hash},
        )
    elif CHECK_ONLY:
        add(
            "admission_verification_receipt_in_both_manifests",
            False,
            "receipt missing under --check-only",
        )

    ok = all(c["ok"] for c in checks)
    failed = [c["name"] for c in checks if not c["ok"]]
    out = {
        "schema_version": 1,
        "kind": "AMBP_COMPILATION_ADMISSION_VERIFICATION",
        "claim_scope": "LOCAL_STRUCTURAL_VERIFICATION_ONLY / TEST_ENV_ONLY",
        "host_authenticity_verified": False,
        "formal_qualification": False,
        "production_release": False,
        "admission_status": "OWNER_AUTHORIZED_ADMISSION_FOR_AMBP_COMPILATION",
        "checked_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "ok": ok,
        "checks_total": len(checks),
        "checks_passed": sum(1 for c in checks if c["ok"]),
        "checks_failed": failed,
        "subject": {
            "admitted_blueprints": bp_results,
            "promotion_audit_ref": "control/PROMOTION_AUDIT.json",
            "owner_authorization_ref": "control/OWNER_AUTHORIZATION.json",
        },
        "checks": checks,
        "limitations": [
            "Structural/local verification only; no Owner product qualification, J5, host attestation, runtime effect/readback or production release.",
            "Reviewed blueprint bytes were not modified; residual OPEN_HOLD items remain unsettled unless separately decided by Owner.",
        ],
    }
    if not CHECK_ONLY:
        RECEIPT.parent.mkdir(parents=True, exist_ok=True)
        RECEIPT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "ok": ok,
                "passed": out["checks_passed"],
                "total": out["checks_total"],
                "failed": failed,
                "mode": "check_only" if CHECK_ONLY else "write_receipt",
            },
            ensure_ascii=False,
        )
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
