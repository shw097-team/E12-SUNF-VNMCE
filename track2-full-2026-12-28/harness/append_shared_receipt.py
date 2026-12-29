#!/usr/bin/env python3
"""Append only the Track2 segment to the shared append-only receipt account."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import CLAIM_CEILING, SESSION_DIR, local_now, sha256_file, utc_now, write_json  # noqa: E402

SHARED = Path(r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\SWNF_Workspace\SHARED-RECEIPT-ACCOUNT.jsonl")
APPEND_EVIDENCE = SESSION_DIR / "seal" / "SHARED-RECEIPT-ACCOUNT-APPEND.json"
SEGMENT_ID = "E12-TRACK2-FULL-2026-12-28"


def canonical(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def make_row(seq: int, prev: str, event_type: str, task_id: str, payload: dict, ts: str) -> dict:
    row = {
        "actor": "codex-main",
        "claim_ceiling": CLAIM_CEILING,
        "event_type": event_type,
        "host_authenticity_verified": False,
        "payload": payload,
        "schema": "SWNF_SHARED_RECEIPT_EVENT_V1",
        "segment_id": SEGMENT_ID,
        "segment_prev_digest": prev,
        "segment_seq": seq,
        "task_id": task_id,
        "ticket_id": SEGMENT_ID + "-01",
        "track_id": "e12-track2-full",
        "ts_local": local_now(),
        "ts_utc": utc_now(),
    }
    digest = "sha256:" + hashlib.sha256(canonical(row).encode("utf-8")).hexdigest()
    row["event_digest"] = digest
    return row


def main() -> int:
    if not SHARED.is_file():
        raise SystemExit(f"shared receipt account missing: {SHARED}")
    before_bytes = SHARED.read_bytes()
    before_lines = [ln for ln in before_bytes.decode("utf-8").splitlines() if ln.strip()]
    seal_receipt_path = SESSION_DIR / "seal" / "SEAL-RECEIPT.json"
    restore_path = SESSION_DIR / "seal" / "RESTORE-RERUN.json"
    if not seal_receipt_path.is_file() or not restore_path.is_file():
        raise SystemExit("seal receipt/restore rerun must exist before shared receipt append")
    seal_receipt = json.loads(seal_receipt_path.read_text(encoding="utf-8"))
    residual = json.loads((SESSION_DIR / "ledger" / "RESIDUAL-LEDGER.json").read_text(encoding="utf-8"))
    cost = json.loads((SESSION_DIR / "ledger" / "COST-LEDGER.json").read_text(encoding="utf-8"))
    supply = json.loads((SESSION_DIR / "supply-v2" / "SUPPLY-MANIFEST.json").read_text(encoding="utf-8"))
    ac = json.loads((SESSION_DIR / "acceptance" / "AC-166-FINAL-SUMMARY.json").read_text(encoding="utf-8"))
    zero = "sha256:" + "0" * 64
    first = make_row(
        1, zero, "T2_SEGMENT_OPEN", "T16",
        {
            "segment_id": SEGMENT_ID,
            "session_dir": "AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/track2-full-2026-12-28",
            "seal_receipt_sha256": sha256_file(seal_receipt_path),
            "seal_manifest_sha256": seal_receipt["manifest_sha256"],
            "seal_manifest_tree_sha256": seal_receipt["manifest_tree_sha256"],
            "restore_rerun_ok": seal_receipt["restore_rerun"]["ok"],
            "write_scope": "APPEND_ONLY_TRACK2_SEGMENT",
        },
        utc_now(),
    )
    second = make_row(
        2, first["event_digest"], "T2_SESSION_CLOSEOUT", "T17",
        {
            "claim_ceiling": CLAIM_CEILING,
            "declared_claim_ceiling": supply.get("declared_claim_ceiling"),
            "owner_acceptance": "PENDING_OWNER",
            "final_status": "TRACK2_V2_DELIVERED_DOWNGRADED_EFFECTIVE_N_UNKNOWN",
            "supply_manifest_sha256": sha256_file(SESSION_DIR / "supply-v2" / "SUPPLY-MANIFEST.json"),
            "effective_count": supply.get("effective_count"),
            "effective_n": supply.get("effective_n"),
            "acceptance_applicable_pass": ac.get("track2_applicable_pass"),
            "acceptance_applicable_denominator": ac.get("frozen_track2_applicable_denominator"),
            "residual_total": residual.get("summary", {}).get("total_entries"),
            "local_work_units_total": cost.get("local_work_units_total"),
            "second_seat_invocations": cost.get("second_seat_invocations"),
            "second_seat_reported_cost_usd": cost.get("second_seat_direct_cli", {}).get("reported_cost_usd"),
            "external_publication": 0,
            "external_purchase_spend": 0,
            "stop_point": "STOP_AFTER_CLOSEOUT_NO_DUAL_PROMOTION_NO_ACC2_NO_GEN2_NO_SUNF_ASSEMBLY",
        },
        utc_now(),
    )
    appended = [first, second]
    with SHARED.open("a", encoding="utf-8", newline="\n") as f:
        for row in appended:
            f.write(canonical(row) + "\n")
    after_bytes = SHARED.read_bytes()
    prefix_unchanged = after_bytes[:len(before_bytes)] == before_bytes
    after_lines = [ln for ln in after_bytes.decode("utf-8").splitlines() if ln.strip()]
    ev = {
        "schema_version": 1,
        "kind": "E12_TRACK2_SHARED_RECEIPT_ACCOUNT_APPEND",
        "recorded_at_utc": utc_now(),
        "recorded_at_local": local_now(),
        "claim_ceiling": CLAIM_CEILING,
        "shared_path": SHARED.as_posix(),
        "append_only": True,
        "before": {"bytes": len(before_bytes), "lines": len(before_lines), "sha256": hashlib.sha256(before_bytes).hexdigest()},
        "after": {"bytes": len(after_bytes), "lines": len(after_lines), "sha256": hashlib.sha256(after_bytes).hexdigest()},
        "prefix_unchanged": prefix_unchanged,
        "existing_rows_modified": 0,
        "appended_row_count": len(appended),
        "appended_event_digests": [r["event_digest"] for r in appended],
        "segment_id": SEGMENT_ID,
        "appended_rows": appended,
        "ok": prefix_unchanged and len(after_lines) == len(before_lines) + len(appended),
    }
    write_json(APPEND_EVIDENCE, ev)
    print(json.dumps({
        "ok": ev["ok"],
        "before_lines": len(before_lines),
        "after_lines": len(after_lines),
        "prefix_unchanged": prefix_unchanged,
        "appended_event_digests": ev["appended_event_digests"],
        "evidence_sha256": sha256_file(APPEND_EVIDENCE),
    }, ensure_ascii=False, indent=2))
    return 0 if ev["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
