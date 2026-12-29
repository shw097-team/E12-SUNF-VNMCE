"""Append-only local receipt ledger with hash-chain verification."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .common import CLAIM_CEILING, SESSION_DIR, canonical_json, sha256_text, utc_now

RECEIPT_LOG = SESSION_DIR / "ledger" / "RECEIPTS.jsonl"
COST_LOG = SESSION_DIR / "ledger" / "COST-LEDGER.jsonl"
LOOP_LOG = SESSION_DIR / "ledger" / "LOOP-LOG.jsonl"


def _tail_digest(path: Path) -> str:
    if not path.is_file() or path.stat().st_size == 0:
        return "GENESIS"
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if not lines:
        return "GENESIS"
    return json.loads(lines[-1]).get("entry_digest", "GENESIS")


def append_receipt(kind: str, subject: str, data: dict[str, Any], path: Path | None = None) -> dict[str, Any]:
    path = path or RECEIPT_LOG
    path.parent.mkdir(parents=True, exist_ok=True)
    prev = _tail_digest(path)
    base = {
        "schema_version": 1,
        "kind": kind,
        "subject": subject,
        "recorded_at_utc": utc_now(),
        "prev_digest": prev,
        "claim_ceiling": CLAIM_CEILING,
        "authority_granted": False,
        "release_eligible": False,
        "data": data,
    }
    entry_digest = sha256_text(canonical_json(base))
    entry = {**base, "entry_digest": entry_digest}
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(entry, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")
    return entry


def verify_receipt_chain(path: Path | None = None) -> dict[str, Any]:
    path = path or RECEIPT_LOG
    if not path.is_file():
        return {"ok": False, "code": "RECEIPT_LOG_MISSING", "path": path.as_posix()}
    prev = "GENESIS"
    count = 0
    errors = []
    for idx, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
        except Exception as exc:
            errors.append(f"L{idx}:JSON:{exc}")
            continue
        if entry.get("prev_digest") != prev:
            errors.append(f"L{idx}:PREV_DIGEST_MISMATCH")
        body = {k: v for k, v in entry.items() if k != "entry_digest"}
        actual = sha256_text(canonical_json(body))
        if actual != entry.get("entry_digest"):
            errors.append(f"L{idx}:ENTRY_DIGEST_MISMATCH")
        prev = entry.get("entry_digest", "")
        count += 1
    return {
        "ok": not errors,
        "code": "RECEIPT_CHAIN_OK" if not errors else "RECEIPT_CHAIN_BROKEN",
        "entries": count,
        "tail_digest": prev,
        "errors": errors,
        "path": path.as_posix(),
    }


def append_cost(entry: dict[str, Any]) -> dict[str, Any]:
    body = {
        "recorded_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "real_spend": 0,
        **entry,
    }
    with COST_LOG.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")
    return body


def append_loop(entry: dict[str, Any]) -> None:
    body = {"recorded_at_utc": utc_now(), "claim_ceiling": CLAIM_CEILING, **entry}
    with LOOP_LOG.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")


def summarize_costs() -> dict[str, Any]:
    totals = {"local_work_units": 0.0, "shared_go_units": 0.0, "second_seat_invocations": 0, "real_spend": 0.0}
    entries = 0
    if COST_LOG.is_file():
        for line in COST_LOG.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            e = json.loads(line)
            entries += 1
            totals["local_work_units"] += float(e.get("local_work_units", 0.0))
            totals["shared_go_units"] += float(e.get("shared_go_units", 0.0))
            totals["second_seat_invocations"] += int(e.get("second_seat_invocations", 0))
            totals["real_spend"] += float(e.get("real_spend", 0.0))
    return {"entries": entries, **totals, "claim_ceiling": CLAIM_CEILING}
