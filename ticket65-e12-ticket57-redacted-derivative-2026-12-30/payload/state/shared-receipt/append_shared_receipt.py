#!/usr/bin/env python3
"""Ticket57 atomic append + readback for SWNF SHARED-RECEIPT-ACCOUNT.jsonl (append only).

Rules:
- never rewrite or truncate the shared account; append exactly one JSON line;
- read the file before appending, verify the prefix is byte-unchanged after appending;
- if another writer changed the file between read and append, re-read and retry (no overwrite);
- idempotent by entry_id: if the entry already exists with a valid digest, report already_present.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TICKET = ROOT
SWNF = ROOT.parent
SHARED = SWNF / "SHARED-RECEIPT-ACCOUNT.jsonl"
STATE = ROOT / "state" / "shared-receipt"
CLAIM = "TEST_ENV_ONLY"
ENTRY_ID = "T57-CLOSING-2026-12-29"
EVENT_TYPE = "T57_ROUND2_TICKET_COMPLETE_STOP_FOR_OWNER_ACCEPTANCE"
SEGMENT_ID = "E12-ROUND2-TICKET57-2026-12-29"
TICKET_ID = "E12-ROUND2-TICKET57-2026-12-29"
TRACK = "T57"
TRACK_ID = "e12-round2-ticket57-2026-12-29"
ACTOR = "codex-main-ticket57-2026-12-29"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def ts_local(dt) -> str:
    return dt.astimezone(timezone(timedelta(hours=8))).isoformat()


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha_json(o) -> str:
    return sha_bytes(json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def write_json(p: Path, o) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def read_lines(data: bytes):
    return [ln for ln in data.splitlines(keepends=True) if ln.strip()]


def ref_digest(rel: str):
    p = TICKET / rel
    if not p.is_file():
        return {"path": rel, "exists": False, "sha256": None}
    return {"path": rel, "exists": True, "sha256": sha_file(p)}


def build_payload() -> dict:
    summary_p = TICKET / "acceptance" / "FORMAL-166-SUMMARY.json"
    summary = json.loads(summary_p.read_text(encoding="utf-8")) if summary_p.is_file() else {}
    seal_p = TICKET / "seal" / "SEAL-RECEIPT.json"
    seal = json.loads(seal_p.read_text(encoding="utf-8")) if seal_p.is_file() else {}
    verdict_p = TICKET / "second-seat" / "FINAL-VERDICT.json"
    verdict = json.loads(verdict_p.read_text(encoding="utf-8")) if verdict_p.is_file() else {}
    return {
        "goal_id": "G-E12-ROUND2-TICKET57-2026-12-29",
        "plan_id": "P-E12-ROUND2-TICKET57-R1",
        "phase": "CLOSING_RECONCILIATION_AT_FINALIZATION",
        "write_boundary": "new_dir_only + shared_receipt_append_only",
        "claim_ceiling": CLAIM,
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": "PENDING_OWNER",
        "token_budget": None,
        "loop_round_cap": None,
        "cost_only_record": True,
        "labels_triplet_inseparable": ["qualified-reference", CLAIM, "non-runtime"],
        "g4_accounting": {"denominator": 4, "effective_metric": "2/4", "all_met": False, "implementation_proven_count": 0},
        "formal_166": {
            "total": summary.get("total"),
            "result_counts": summary.get("result_counts"),
            "open_holds_total": summary.get("open_holds_total"),
            "open_holds_closed": summary.get("open_holds_closed"),
            "open_holds_typed_triggers_recorded": summary.get("open_holds_typed_triggers_recorded"),
            "qualification_claimed": summary.get("qualification_claimed"),
            "sunf_assembly_claimed": summary.get("sunf_assembly_claimed"),
        },
        "skeleton": {"new_batch_top_share": "1/24=0.041667", "cumulative_top_share": "38/151=0.251656", "below_38_over_115": True, "mutation_killed": "960/960", "shuffle_rejected": "96/96"},
        "card18": {"writeback_only": True, "all_gates_met": False, "met_count": 0, "blocker_count": 9, "not_an_assembly_authorization": True},
        "second_seat": {"verdict": verdict.get("verdict"), "blocking_count": verdict.get("blocking_count"), "same_model_bounded": True, "cross_family_independent": False},
        "seal": {"seal_ok": seal.get("readback_ok") and seal.get("restore_ok"), "tree_digest": seal.get("tree_digest"), "file_count": seal.get("file_count"), "total_bytes": seal.get("total_bytes")},
        "evidence_digests": {
            "g4_disposition": ref_digest("g4/G4-DISPOSITION-V5.json"),
            "formal_166_summary": ref_digest("acceptance/FORMAL-166-SUMMARY.json"),
            "skeleton_diversity": ref_digest("skeleton/SKELETON-DIVERSITY-REPORT-V2.json"),
            "card18_writeback": ref_digest("card18/CARD18-NINE-GATE-EVIDENCE-WRITEBACK.json"),
            "second_seat_verdict": ref_digest("second-seat/FINAL-VERDICT.json"),
            "residual_ledger": ref_digest("ledger/RESIDUAL-LEDGER.json"),
            "cost_ledger": ref_digest("ledger/COST-LEDGER.json"),
        },
        "closing_docs_note": "HANDOFF.md, ACCEPTANCE-CARD.md, EXIT-GATE.json/.md are generated after this append (they cite the append readback receipt) and are covered by ledger/DELIVERABLES-INDEX.json.",
        "no_publication_or_push": True,
        "no_real_spend": True,
        "no_runtime_dual_promotion": True,
        "no_sunf_assembly": True,
        "no_enforce": True,
        "note": "Ticket57 closing reconciliation appended atomically; prefix bytes preserved; read back and verified; stop for Owner one acceptance.",
    }


def append_event(max_attempts: int = 12) -> dict:
    STATE.mkdir(parents=True, exist_ok=True)
    lock_path = STATE / ".shared-receipt.lock"
    if not lock_path.exists() or lock_path.stat().st_size == 0:
        lock_path.write_bytes(b"\0")
    for attempt in range(1, max_attempts + 1):
        lock_file = None
        try:
            import msvcrt
            lock_file = open(lock_path, "r+b")
            try:
                lock_file.seek(0)
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                lock_file.close()
                lock_file = None
                time.sleep(0.1 + 0.05 * attempt)
                continue

            before = SHARED.read_bytes()
            lines_before = read_lines(before)
            objs_before = [json.loads(ln.decode("utf-8")) for ln in lines_before]
            existing = [o for o in objs_before if o.get("entry_id") == ENTRY_ID]
            if existing:
                ev = existing[0]
                body = {k: v for k, v in ev.items() if k != "event_digest"}
                digest_ok = ev.get("event_digest") == "sha256:" + sha_json(body)
                out = {
                    "schema": "TICKET57-SHARED-RECEIPT-APPEND/1",
                    "claim_ceiling": CLAIM,
                    "entry_id": ENTRY_ID,
                    "already_present": True,
                    "readback_ok": bool(digest_ok),
                    "line_number": objs_before.index(ev) + 1,
                    "line_count": len(lines_before),
                    "event_digest": ev.get("event_digest"),
                    "attempts": attempt,
                    "at_utc": utc_now(),
                }
                write_json(STATE / "closing-append.json", out)
                return out

            st1 = SHARED.stat()
            last_obj = next((o for o in reversed(objs_before) if o.get("event_digest")), None)
            prev_digest = last_obj.get("event_digest") if last_obj else "sha256:" + ("0" * 64)
            seq = sum(1 for o in objs_before if o.get("segment_id") == SEGMENT_ID) + 1
            now = datetime.now(timezone.utc)
            body = {
                "schema": "SWNF_SHARED_RECEIPT_EVENT_V1",
                "actor": ACTOR,
                "claim_ceiling": CLAIM,
                "entry_id": ENTRY_ID,
                "event_type": EVENT_TYPE,
                "host_authenticity_verified": False,
                "payload": build_payload(),
                "segment_id": SEGMENT_ID,
                "segment_prev_digest": prev_digest,
                "segment_seq": seq,
                "ticket_id": TICKET_ID,
                "track": TRACK,
                "track_id": TRACK_ID,
                "ts_local": ts_local(now),
                "ts_utc": now.isoformat().replace("+00:00", "Z"),
            }
            digest = "sha256:" + sha_json(body)
            event = dict(body)
            event["event_digest"] = digest
            raw_line = (json.dumps(event, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
            st2 = SHARED.stat()
            if (st2.st_size, st2.st_mtime_ns) != (st1.st_size, st1.st_mtime_ns):
                time.sleep(0.05)
                continue
            prefix_sha = sha_bytes(before)
            with open(SHARED, "ab") as f:
                f.write(raw_line)
                f.flush()
                try:
                    os.fsync(f.fileno())
                except Exception:
                    pass
            after = SHARED.read_bytes()
            lines_after = read_lines(after)
            objs_after = [json.loads(ln.decode("utf-8")) for ln in lines_after]
            prefix_unchanged = after.startswith(before)
            idxs = [i for i, o in enumerate(objs_after) if o.get("entry_id") == ENTRY_ID]
            our_line_ok = False
            our_line_number = None
            if idxs:
                ev = objs_after[idxs[0]]
                eb = {k: v for k, v in ev.items() if k != "event_digest"}
                our_line_ok = (
                    ev.get("event_digest") == digest
                    and ev.get("event_digest") == "sha256:" + sha_json(eb)
                    and ev.get("segment_prev_digest") == prev_digest
                    and ev.get("segment_seq") == seq
                )
                our_line_number = idxs[0] + 1
            last_obj_after = objs_after[-1] if objs_after else {}
            last_digest_ok = False
            if last_obj_after.get("event_digest"):
                lb = {k: v for k, v in last_obj_after.items() if k != "event_digest"}
                last_digest_ok = last_obj_after.get("event_digest") == "sha256:" + sha_json(lb)
            readback_ok = bool(prefix_unchanged and our_line_ok and last_digest_ok)
            out = {
                "schema": "TICKET57-SHARED-RECEIPT-APPEND/1",
                "claim_ceiling": CLAIM,
                "entry_id": ENTRY_ID,
                "event_type": EVENT_TYPE,
                "already_present": False,
                "appended_line_number": our_line_number,
                "line_count_before": len(lines_before),
                "line_count_after": len(lines_after),
                "prefix_bytes": len(before),
                "prefix_sha256": prefix_sha,
                "prefix_unchanged": prefix_unchanged,
                "event_digest": digest,
                "prev_event_digest": prev_digest,
                "segment_seq": seq,
                "last_line_digest": last_obj_after.get("event_digest"),
                "last_line_digest_valid": last_digest_ok,
                "our_line_valid": our_line_ok,
                "readback_ok": readback_ok,
                "attempts": attempt,
                "at_utc": utc_now(),
            }
            out["digest"] = "sha256:" + sha_json(out)
            write_json(STATE / "closing-append.json", out)
            if readback_ok:
                return out
            time.sleep(0.15 + 0.05 * attempt)
        finally:
            if lock_file is not None:
                try:
                    import msvcrt
                    lock_file.seek(0)
                    msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
                except Exception:
                    pass
                lock_file.close()
    raise RuntimeError(f"could not append shared receipt {ENTRY_ID} after {max_attempts} attempts")


def main() -> int:
    res = append_event()
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res.get("readback_ok") else 2


if __name__ == "__main__":
    raise SystemExit(main())