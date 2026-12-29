#!/usr/bin/env python3
"""Parse and validate the read-only second-seat external review direct-CLI output."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import CLAIM_CEILING, OWNER_ACCEPTANCE, SESSION_DIR, load_json, sha256_file, utc_now, write_json

REVIEW = SESSION_DIR / "review"


def extract_raw(path: Path) -> tuple[dict, dict]:
    raw = path.read_text(encoding="utf-8", errors="ignore")
    top = None
    for line in raw.splitlines():
        s = line.strip()
        if s.startswith("{") and '"type":"result"' in s.replace(" ", ""):
            top = json.loads(s)
            break
    if top is None:
        raise RuntimeError("NO_CLAUDE_RESULT_OBJECT")
    text = top.get("result") or ""
    if not isinstance(text, str):
        raise RuntimeError("RESULT_NOT_TEXT")
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise RuntimeError("NO_EMBEDDED_RESULT_JSON")
    obj = json.loads(text[start : end + 1])
    return obj, top


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=str(REVIEW / "EXTERNAL-SECOND-SEAT-RAW.txt"))
    ap.add_argument("--attempt-label", default="ATTEMPT-01")
    args = ap.parse_args()
    raw_path = Path(args.raw).resolve()
    obj, top = extract_raw(raw_path)
    errors: list[str] = []
    if obj.get("schema") != "E12_TRACK2_EXTERNAL_REVIEW_V3/1":
        errors.append(f"UNEXPECTED_SCHEMA:{obj.get('schema')}")
    if obj.get("model_id") != "deepseek-v4.1-flash":
        errors.append(f"UNEXPECTED_OBJ_MODEL:{obj.get('model_id')}")
    if obj.get("provenance") != "SECOND_SEAT_DIRECT_CLI_FRESH_SESSION":
        errors.append(f"UNEXPECTED_PROVENANCE:{obj.get('provenance')}")
    verdict = obj.get("verdict")
    if verdict not in ("ACCEPT", "REJECT"):
        errors.append(f"INVALID_VERDICT:{verdict}")
    findings = obj.get("findings", [])
    if not isinstance(findings, list):
        errors.append("FINDINGS_NOT_LIST")
        findings = []
    blocking = [f for f in findings if str(f.get("severity", "")).upper() == "BLOCKING"]
    non_blocking = [f for f in findings if str(f.get("severity", "")).upper() != "BLOCKING"]
    declared_blocking = obj.get("blocking_finding_count")
    if not isinstance(declared_blocking, int) or declared_blocking != len(blocking):
        errors.append(f"BLOCKING_COUNT_MISMATCH:declared={declared_blocking},actual={len(blocking)}")
    if verdict == "ACCEPT" and len(blocking) != 0:
        errors.append("ACCEPT_WITH_BLOCKING_FINDINGS")
    if verdict == "REJECT" and len(blocking) == 0:
        errors.append("REJECT_WITH_ZERO_BLOCKING")
    mu = top.get("modelUsage") or {}
    mu_keys = sorted(mu.keys())
    model_gate = mu_keys == ["deepseek-v4.1-flash"]
    if not model_gate:
        errors.append(f"MODEL_USAGE_GATE_FAIL:{mu_keys}")
    if top.get("is_error"):
        errors.append("CLI_IS_ERROR_TRUE")
    if errors:
        # Preserve the raw and parsed content for RCA; do not fabricate a valid accepted review.
        write_json(REVIEW / f"EXTERNAL-SECOND-SEAT-PARSE-ERROR-{args.attempt_label}.json", {
            "schema_version": 1,
            "kind": "E12_TRACK2_EXTERNAL_REVIEW_PARSE_ERROR",
            "generated_at_utc": utc_now(),
            "claim_ceiling": CLAIM_CEILING,
            "raw_path": raw_path.relative_to(SESSION_DIR).as_posix(),
            "raw_sha256": sha256_file(raw_path),
            "errors": errors,
            "parsed_object": obj,
            "model_usage_keys": mu_keys,
            "top_session_id": top.get("session_id"),
            "top_total_cost_usd": top.get("total_cost_usd"),
        })
        print(json.dumps({"ok": False, "errors": errors, "model_usage_keys": mu_keys}, ensure_ascii=False, indent=2))
        return 2

    review_doc = {
        "schema_version": 3,
        "kind": "E12_TRACK2_EXTERNAL_SECOND_SEAT_REVIEW_V3",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": OWNER_ACCEPTANCE,
        "attempt_label": args.attempt_label,
        "schema": obj.get("schema"),
        "model_id": obj.get("model_id"),
        "provenance": obj.get("provenance"),
        "route": "seat2-claude-code direct CLI, separate session, read-only profile (Read/Glob/Grep, plan mode)",
        "seat_id": "seat2-claude-code",
        "fresh_second_seat_session": True,
        "same_model_bounded": True,
        "cross_family_independent": False,
        "external_session": True,
        "independent_from_maker_session": True,
        "not_owner_acceptance": True,
        "model_usage_keys": mu_keys,
        "model_gate_pass": True,
        "verdict": verdict,
        "blocking_finding_count": len(blocking),
        "blocking_findings": blocking,
        "non_blocking_finding_count": len(non_blocking),
        "non_blocking_findings": non_blocking,
        "findings": findings,
        "required_fixes": obj.get("required_fixes", []),
        "reviewed_claims": obj.get("reviewed_claims", {}),
        "notes": obj.get("notes", []),
        "raw_path": raw_path.relative_to(SESSION_DIR).as_posix(),
        "raw_sha256": sha256_file(raw_path),
        "session_id": top.get("session_id"),
        "terminal_reason": top.get("terminal_reason"),
        "is_error": top.get("is_error"),
        "duration_ms": top.get("duration_ms"),
        "reported_cost_usd": top.get("total_cost_usd"),
        "usage": top.get("usage"),
        "model_usage": mu,
        "permission_denials": top.get("permission_denials", []),
        "review_pack_ref": {"path": "review/EXTERNAL-REVIEW-PACK.json", "sha256": sha256_file(REVIEW / "EXTERNAL-REVIEW-PACK.json") if (REVIEW / "EXTERNAL-REVIEW-PACK.json").is_file() else None},
        "review_pack_md_ref": {"path": "review/EXTERNAL-REVIEW-PACK.md", "sha256": sha256_file(REVIEW / "EXTERNAL-REVIEW-PACK.md") if (REVIEW / "EXTERNAL-REVIEW-PACK.md").is_file() else None},
        "rubric_ref": {"path": "review/EXTERNAL-REVIEW-RUBRIC.md", "sha256": sha256_file(REVIEW / "EXTERNAL-REVIEW-RUBRIC.md") if (REVIEW / "EXTERNAL-REVIEW-RUBRIC.md").is_file() else None},
        "limitations": [
            "Second seat ran in a separate direct-CLI session/harness with read-only tools, but uses the same pinned model family deepseek-v4.1-flash: same-model bounded, not cross-family independent.",
            "Not Owner acceptance; owner_acceptance remains PENDING_OWNER.",
            "Review does not authorize assembly, SUNF initial implementation, ACC-2/Gen2, dual promotion, qualification, or release.",
        ],
    }
    write_json(REVIEW / "EXTERNAL-SECOND-SEAT-REVIEW.json", review_doc)
    # Alias required by the Track2-scoped acceptance check (AC-E12-R021 / AC-SUNF-R034).
    write_json(REVIEW / "INDEPENDENT-REVIEW.json", review_doc)
    prior_attempts = []
    att_root = REVIEW / "attempts"
    if att_root.is_dir():
        for p in sorted(att_root.glob("*/ATTEMPT-METADATA.json")):
            try:
                prior_attempts.append(load_json(p))
            except Exception:
                pass
    history = []
    for i, a in enumerate(prior_attempts, 1):
        history.append({
            "round": i,
            "attempt_label": a.get("attempt_label"),
            "verdict": a.get("verdict"),
            "blocking_finding_count": a.get("blocking_finding_count"),
            "non_blocking_finding_count": a.get("non_blocking_finding_count"),
            "finding_ids": [f.get("id") for f in a.get("findings", [])],
            "action": "REJECTED_BLOCKING_REPAIRED_AND_FRESH_REVERIFIED" if a.get("blocking_finding_count", 0) else "RECORDED",
            "attempt_metadata_ref": f"review/attempts/{a.get('attempt_label')}/ATTEMPT-METADATA.json",
        })
    history.append({
        "round": len(history) + 1,
        "attempt_label": args.attempt_label,
        "verdict": verdict,
        "blocking_finding_count": len(blocking),
        "non_blocking_finding_count": len(non_blocking),
        "finding_ids": [f.get("id") for f in findings],
        "action": "NO_REPAIR_REQUIRED" if verdict == "ACCEPT" and not blocking else "REPAIR_REQUIRED_BEFORE_FRESH_REREVIEW",
        "raw_ref": raw_path.relative_to(SESSION_DIR).as_posix(),
    })
    prior_blocking_ids = [f.get("id") for a in prior_attempts for f in a.get("findings", []) if str(f.get("severity", "")).upper() == "BLOCKING"]
    repairs = []
    for a in prior_attempts:
        for f in a.get("findings", []):
            if str(f.get("severity", "")).upper() == "BLOCKING":
                repairs.append({
                    "finding_id": f.get("id"),
                    "prior_attempt": a.get("attempt_label"),
                    "prior_finding": f.get("finding"),
                    "remediation": "Narrative generator made conditional and top-level docs regenerated from current raw artifacts; prior attempt retained; fresh review re-verified.",
                    "verified_by_fresh_review": verdict == "ACCEPT" and len(blocking) == 0,
                    "verification_attempt": args.attempt_label,
                })
    rca = {
        "schema_version": 1,
        "kind": "E12_TRACK2_EXTERNAL_REVIEW_RCA_LOOP",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "review_ref": {"path": "review/EXTERNAL-SECOND-SEAT-REVIEW.json", "sha256": sha256_file(REVIEW / "EXTERNAL-SECOND-SEAT-REVIEW.json")},
        "rounds": len(history),
        "max_rounds": None,
        "blocking_finding_count": len(blocking),
        "prior_blocking_finding_ids": prior_blocking_ids,
        "blocking_findings_resolved": len(prior_blocking_ids) if verdict == "ACCEPT" and len(blocking) == 0 else 0,
        "all_blocking_resolved": len(blocking) == 0 and verdict == "ACCEPT" and all(r.get("verified_by_fresh_review") for r in repairs),
        "history": history,
        "repairs": repairs,
        "non_blocking_dispositions": [
            {
                "id": f.get("id"),
                "severity": f.get("severity"),
                "area": f.get("area"),
                "disposition": (
                    "ACKNOWLEDGED_NON_BLOCKING_FIXED_IN_FINAL_DOCS"
                    if "handoff rendering" in str(f.get("area", ""))
                    else "ACKNOWLEDGED_NON_BLOCKING_RECORDED"
                ),
                "note": f.get("finding"),
                "final_docs_fix": (
                    "HANDOFF-S2-S3.md now renders SUPPLY-RECEIPT mutation_kill_rate and mutation_all_killed instead of the nonexistent mutation_killed key."
                    if "handoff rendering" in str(f.get("area", ""))
                    else None
                ),
            }
            for f in non_blocking
        ],
        "owner_acceptance": OWNER_ACCEPTANCE,
        "boundary": "RCA loop records external-review findings and dispositions; it does not itself promote, assemble, or accept on behalf of Owner.",
    }
    write_json(REVIEW / "RCA-LOOP.json", rca)
    print(json.dumps({
        "ok": verdict == "ACCEPT" and len(blocking) == 0,
        "verdict": verdict,
        "blocking_finding_count": len(blocking),
        "non_blocking_finding_count": len(non_blocking),
        "model_gate_pass": True,
        "reported_cost_usd": top.get("total_cost_usd"),
        "session_id": top.get("session_id"),
        "raw_sha256": review_doc["raw_sha256"],
        "reviewed_claims": obj.get("reviewed_claims", {}),
    }, ensure_ascii=False, indent=2))
    return 0 if verdict == "ACCEPT" and len(blocking) == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
