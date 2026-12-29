#!/usr/bin/env python3
"""Append one closure segment to the shared SWNF receipt account (prefix-preserving, idempotent)."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import CLAIM_CEILING, OWNER_ACCEPTANCE, SESSION_DIR, canonical_json, local_now, load_json, sha256_file, utc_now, write_json

TARGET = SESSION_DIR.parents[1] / "SWNF_Workspace" / "SHARED-RECEIPT-ACCOUNT.jsonl"
OUT = SESSION_DIR / "seal" / "SHARED-RECEIPT-ACCOUNT-APPEND.json"
SEGMENT_ID = "E12-TRACK2-CLOSURE-2026-12-29"


def _load(rel: str):
    p = SESSION_DIR / rel
    return load_json(p) if p.is_file() else {}


def main() -> int:
    if not TARGET.is_file():
        raise SystemExit(f"MISSING_SHARED_RECEIPT:{TARGET}")
    before_bytes = TARGET.read_bytes()
    before_sha = hashlib.sha256(before_bytes).hexdigest()
    before_lines = before_bytes.count(b"\n") + (0 if before_bytes.endswith(b"\n") or not before_bytes else 1)
    marker = f'"segment_id":"{SEGMENT_ID}"'.encode("utf-8")
    already = marker in before_bytes
    appended_event = None
    if already:
        for raw_line in before_bytes.splitlines():
            if marker in raw_line:
                try:
                    appended_event = json.loads(raw_line.decode("utf-8"))
                except Exception:
                    appended_event = None
                break
        after_bytes = before_bytes
    else:
        supply_manifest = SESSION_DIR / "supply-v3" / "SUPPLY-MANIFEST.json"
        supply = load_json(supply_manifest) if supply_manifest.is_file() else {}
        ext = _load("review/EXTERNAL-SECOND-SEAT-REVIEW.json")
        residual = _load("ledger/RESIDUAL-LEDGER.json")
        event = {
            "schema": "SWNF_SHARED_RECEIPT_EVENT_V1",
            "actor": "codex-main-t2-closure",
            "claim_ceiling": CLAIM_CEILING,
            "host_authenticity_verified": False,
            "segment_id": SEGMENT_ID,
            "segment_seq": 1,
            "segment_prev_digest": "sha256:" + before_sha,
            "track_id": "e12-track2-closure",
            "ticket_id": SEGMENT_ID + "-01",
            "task_id": "T15",
            "event_type": "E12_TRACK2_CLOSURE_DELIVERED_STOP_BEFORE_ASSEMBLY",
            "ts_utc": utc_now(),
            "ts_local": local_now(),
            "payload": {
                "session": SESSION_DIR.name,
                "final_status": "TRACK2_CLOSURE_ALL_EXIT_GATES_PASS_OWNER_REVIEW_PENDING",
                "claim_ceiling": CLAIM_CEILING,
                "declared_claim_ceiling": "DESIGN_ONLY",
                "owner_acceptance": OWNER_ACCEPTANCE,
                "supply_manifest_sha256": sha256_file(supply_manifest) if supply_manifest.is_file() else None,
                "supply_raw_valid_count": supply.get("raw_valid_count"),
                "supply_effective_n": supply.get("effective_n"),
                "must_pass_results_ref": "control/MUST-PASS-RESULTS.json (verified separately in closure exit gate)",
                "external_review_verdict": ext.get("verdict"),
                "external_review_blocking": ext.get("blocking_finding_count"),
                "current_open_typed_residuals": residual.get("summary", {}).get("current_open_typed_entries"),
                "shadow_intake_ready": _load("shadow/TRACK1-HANDOFF-ENVELOPE-V3.json").get("intake_ready"),
                "s3_prep": "DESIGN_ONLY_READY_NOT_ASSEMBLED",
                "track3_baseline_reference": "baseline-v1.1 external reference only; 172411 PROVENANCE_ONLY forbidden as specification",
                "assembly_executed": False,
                "dual_promotion_allowed": False,
                "sunf_initial_implementation_started": False,
                "note": "Closure delivery appended; no assembly, promotion, SUNF initial implementation, ACC-2/Gen2, publication, spend, or credential access. Owner review/authorization pending.",
            },
        }
        digest = hashlib.sha256(canonical_json(event).encode("utf-8")).hexdigest()
        event["event_digest"] = "sha256:" + digest
        line = json.dumps(event, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8") + b"\n"
        prefix = before_bytes if (before_bytes.endswith(b"\n") or not before_bytes) else before_bytes + b"\n"
        with TARGET.open("ab") as f:
            if prefix is not before_bytes:
                f.write(b"\n")
            f.write(line)
        after_bytes = TARGET.read_bytes()
        appended_event = event
    prefix_ok = after_bytes[: len(before_bytes)] == before_bytes
    after_sha = hashlib.sha256(after_bytes).hexdigest()
    after_lines = after_bytes.count(b"\n") + (0 if after_bytes.endswith(b"\n") or not after_bytes else 1)
    if not already:
        new_part = after_bytes[len(before_bytes):]
        line_sha = hashlib.sha256(new_part).hexdigest()
    else:
        marker_line = next((ln for ln in after_bytes.splitlines() if marker in ln), b"")
        line_sha = hashlib.sha256(marker_line + (b"\n" if marker_line else b"")).hexdigest()
    result = {
        "schema_version": 1,
        "kind": "E12_TRACK2_CLOSURE_SHARED_RECEIPT_APPEND",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "target_path": str(TARGET),
        "target_before_bytes": len(before_bytes),
        "target_after_bytes": len(after_bytes),
        "target_before_lines": before_lines,
        "target_after_lines": after_lines,
        "target_before_sha256": before_sha,
        "target_after_sha256": after_sha,
        "prefix_bytes": len(before_bytes),
        "prefix_unchanged": prefix_ok,
        "already_appended": already,
        "appended_segment_id": SEGMENT_ID,
        "appended_event_type": appended_event.get("event_type") if isinstance(appended_event, dict) else None,
        "appended_event_digest": appended_event.get("event_digest") if isinstance(appended_event, dict) else None,
        "appended_line_bytes_sha256": line_sha,
        "appended_event": appended_event,
        "boundary": "Only appends this closure segment; never rewrites or truncates prior shared-receipt bytes.",
    }
    write_json(OUT, result)
    print(json.dumps({"ok": prefix_ok and appended_event is not None, "already_appended": already, "prefix_unchanged": prefix_ok, "before_lines": before_lines, "after_lines": after_lines, "before_sha256": before_sha, "after_sha256": after_sha, "event_digest": result["appended_event_digest"]}, ensure_ascii=False, indent=2))
    return 0 if prefix_ok and appended_event is not None else 1


if __name__ == "__main__":
    raise SystemExit(main())
