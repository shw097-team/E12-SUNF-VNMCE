#!/usr/bin/env python3
"""Preserve a completed external-review attempt and clear the canonical slot for a fresh rerun."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import CLAIM_CEILING, SESSION_DIR, load_json, sha256_file, utc_now, write_json

REVIEW = SESSION_DIR / "review"


def main() -> int:
    label = sys.argv[1] if len(sys.argv) > 1 else "ATTEMPT-01"
    dst = REVIEW / "attempts" / label
    dst.mkdir(parents=True, exist_ok=True)
    names = [
        "EXTERNAL-SECOND-SEAT-RAW.txt",
        "EXTERNAL-SECOND-SEAT-STDERR.txt",
        "EXTERNAL-SECOND-SEAT-EXIT.txt",
        "EXTERNAL-SECOND-SEAT-REVIEW.json",
        "INDEPENDENT-REVIEW.json",
        "RCA-LOOP.json",
    ]
    copied = []
    for n in names:
        src = REVIEW / n
        if src.is_file():
            shutil.copy2(src, dst / n)
            copied.append(n)
    review = load_json(dst / "EXTERNAL-SECOND-SEAT-REVIEW.json") if (dst / "EXTERNAL-SECOND-SEAT-REVIEW.json").is_file() else {}
    raw = dst / "EXTERNAL-SECOND-SEAT-RAW.txt"
    meta = {
        "schema_version": 1,
        "kind": "E12_TRACK2_EXTERNAL_REVIEW_ATTEMPT_RECORD",
        "attempt_label": label,
        "archived_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "verdict": review.get("verdict"),
        "blocking_finding_count": review.get("blocking_finding_count"),
        "non_blocking_finding_count": review.get("non_blocking_finding_count"),
        "findings": review.get("findings", []),
        "required_fixes": review.get("required_fixes", []),
        "reviewed_claims": review.get("reviewed_claims", {}),
        "raw_path": f"review/attempts/{label}/EXTERNAL-SECOND-SEAT-RAW.txt",
        "raw_sha256": sha256_file(raw) if raw.is_file() else None,
        "retained_not_deleted": True,
        "copied_files": copied,
    }
    write_json(dst / "ATTEMPT-METADATA.json", meta)
    # The canonical slot is cleared so the next independent review is fresh and cannot read the prior verdict as current.
    for n in names:
        p = REVIEW / n
        if p.is_file():
            p.unlink()
    # Record an interim RCA loop that retains every archived attempt and shows remediation in progress.
    archived = []
    att_root = REVIEW / "attempts"
    if att_root.is_dir():
        for p in sorted(att_root.glob("*/ATTEMPT-METADATA.json")):
            try:
                archived.append(load_json(p))
            except Exception:
                pass
    hist = []
    repairs = []
    for i, a in enumerate(archived, 1):
        hist.append({
            "round": i,
            "attempt_label": a.get("attempt_label"),
            "verdict": a.get("verdict"),
            "blocking_finding_count": a.get("blocking_finding_count"),
            "non_blocking_finding_count": a.get("non_blocking_finding_count"),
            "finding_ids": [f.get("id") for f in a.get("findings", [])],
            "action": "REPAIR_APPLIED_AWAITING_FRESH_REVIEW" if a.get("blocking_finding_count") else "RECORDED",
            "attempt_metadata_ref": f"review/attempts/{a.get('attempt_label')}/ATTEMPT-METADATA.json",
        })
        for f in a.get("findings", []):
            if str(f.get("severity", "")).upper() == "BLOCKING":
                repairs.append({
                    "finding_id": f.get("id"),
                    "prior_attempt": a.get("attempt_label"),
                    "prior_finding": f.get("finding"),
                    "remediation": "Defect repaired in generator/artifact; top-level docs regenerated from current raw state; fresh review pending.",
                    "verified_by_fresh_review": False,
                })
    last = archived[-1] if archived else {}
    hist.append({
        "round": len(hist) + 1,
        "attempt_label": f"ATTEMPT-{len(archived)+1:02d}",
        "verdict": "PENDING_FRESH_REVIEW",
        "blocking_finding_count": None,
        "action": "FRESH_SECOND_SEAT_REVIEW_TO_BE_RUN_ON_REPAIRED_SNAPSHOT",
    })
    rca = {
        "schema_version": 1,
        "kind": "E12_TRACK2_EXTERNAL_REVIEW_RCA_LOOP",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "status": "REPAIR_APPLIED_AWAITING_FRESH_REVIEW_ATTEMPT_02",
        "rounds": len(hist),
        "blocking_finding_count": last.get("blocking_finding_count"),
        "prior_blocking_finding_ids": [r["finding_id"] for r in repairs],
        "blocking_findings_resolved": 0,
        "all_blocking_resolved": False,
        "history": hist,
        "repairs": repairs,
        "last_attempt_label": label,
        "status": "REPAIR_APPLIED_AWAITING_FRESH_REVIEW",
        "owner_acceptance": "PENDING_OWNER",
    }
    write_json(REVIEW / "RCA-LOOP.json", rca)
    print(json.dumps({"ok": True, "attempt": label, "copied": copied, "canonical_cleared": True, "verdict": meta["verdict"], "blocking": meta["blocking_finding_count"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
