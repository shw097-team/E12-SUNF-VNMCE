#!/usr/bin/env python3
"""Read-only full rehash (long-path safe) of the source archive manifest; writes a recheck receipt.

Addresses whole-delivery second-seat advisory ADV-07 (independent full rehash of all 5,985 files).
Does not modify the source archive; only writes preflight/SOURCE-ARCHIVE-REHASH-RECHECK.json.
"""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace")
SWNF = BASE / "SWNF_Workspace"
OUT = SWNF / "E12-ROUND2-TICKET57-2026-12-29"
T3EXT = SWNF / "TRACK3-EXTRACTION-BASELINE-2026-12-28"
SRC_ROOT = BASE / "資料庫"


def utc_now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def long_path(p: Path) -> str:
    raw = str(p)
    if os.name == "nt" and not raw.startswith("\\\\?\\"):
        raw = "\\\\?\\" + os.path.abspath(raw)
    return raw


def sha_file_long(p: str) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    man = json.loads((T3EXT / "source-archive" / "SOURCE-ARCHIVE-MANIFEST.json").read_text(encoding="utf-8"))
    rec = json.loads((T3EXT / "source-archive" / "SOURCE-ARCHIVE-RECEIPT.json").read_text(encoding="utf-8"))
    files = man.get("files", [])
    missing = []
    mismatch = []
    rehashed = 0
    total_bytes = 0
    tree_h = hashlib.sha256()
    for e in files:
        lp = long_path(SRC_ROOT / e["path"])
        if not os.path.isfile(lp):
            missing.append(e["path"])
            continue
        got = sha_file_long(lp)
        size = os.stat(lp).st_size
        rehashed += 1
        total_bytes += size
        if got != e["sha256"] or size != int(e["bytes"]):
            mismatch.append({"path": e["path"], "expected": e["sha256"], "got": got, "bytes_expected": e["bytes"], "bytes_got": size})
        tree_h.update(f"{e['item_id']}\t{e['path']}\t{got}\t{e['bytes']}\n".encode("utf-8"))
    tree_recomputed = "sha256:" + tree_h.hexdigest()
    ok = (
        man.get("files_count") == 5985
        and rehashed == 5985
        and not missing
        and not mismatch
        and tree_recomputed == man.get("tree_digest") == rec.get("tree_digest")
        and man.get("source_mutated") is False
    )
    out = {
        "schema": "TICKET57-SOURCE-ARCHIVE-REHASH-RECHECK/1",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "manifest_ref": "TRACK3-EXTRACTION-BASELINE-2026-12-28/source-archive/SOURCE-ARCHIVE-MANIFEST.json",
        "manifest_files_count": man.get("files_count"),
        "rehashed": rehashed,
        "missing_count": len(missing),
        "mismatch_count": len(mismatch),
        "bytes_total_rehashed": total_bytes,
        "tree_digest_manifest": man.get("tree_digest"),
        "tree_digest_recomputed": tree_recomputed,
        "tree_digest_matches": tree_recomputed == man.get("tree_digest"),
        "source_mutated": man.get("source_mutated"),
        "full_5985_ok": ok,
        "note": "Independent long-path read-only rehash executed after whole-delivery second-seat advisory ADV-07; source archive not modified.",
    }
    (OUT / "preflight" / "SOURCE-ARCHIVE-REHASH-RECHECK.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"ok": ok, "rehashed": rehashed, "missing": len(missing), "mismatch": len(mismatch), "tree_digest_matches": out["tree_digest_matches"]}, ensure_ascii=False))
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())