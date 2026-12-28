#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build/verify Gen0 delivery manifest (stdlib only)."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

GEN0 = Path(__file__).resolve().parents[1]
MANIFEST = GEN0 / "DELIVERY-MANIFEST-GEN0.json"
VERIFY = GEN0 / "DELIVERY-MANIFEST-GEN0-VERIFY.json"
EXCLUDED = {
    "DELIVERY-MANIFEST-GEN0.json",
    "DELIVERY-MANIFEST-GEN0-VERIFY.json",
    "GEN0-GITHUB-READBACK.json",
}


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def scan():
    out = {}
    for p in sorted(GEN0.rglob("*"), key=lambda x: str(x).lower()):
        if not p.is_file():
            continue
        rel = p.relative_to(GEN0).as_posix()
        if rel in EXCLUDED:
            continue
        out[rel] = p
    return out


def build():
    files = scan()
    rows = []
    for rel, p in files.items():
        rows.append({"path": rel, "bytes": p.stat().st_size, "sha256": sha256(p)})
    doc = {
        "schema": "GEN0-DELIVERY-MANIFEST/1",
        "root": "Gen0",
        "generated_at_utc": now_utc(),
        "excluded_mutable_receipts": sorted(EXCLUDED),
        "file_count": len(rows),
        "total_bytes": sum(r["bytes"] for r in rows),
        "files": rows,
    }
    MANIFEST.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8", newline="\n")
    return {"ok": True, "kind": "GEN0_MANIFEST_BUILD", "path": MANIFEST.name,
            "file_count": doc["file_count"], "total_bytes": doc["total_bytes"],
            "manifest_sha256": sha256(MANIFEST), "excluded": sorted(EXCLUDED)}


def verify():
    doc = json.loads(MANIFEST.read_text(encoding="utf-8"))
    actual = scan()
    listed = {r["path"]: r for r in doc.get("files", [])}
    missing = sorted(set(listed) - set(actual))
    unlisted = sorted(set(actual) - set(listed))
    hash_bad = []
    bytes_bad = []
    for rel in sorted(set(listed) & set(actual)):
        p = actual[rel]
        if p.stat().st_size != listed[rel].get("bytes"):
            bytes_bad.append(rel)
        if sha256(p) != listed[rel].get("sha256"):
            hash_bad.append(rel)
    errors = []
    if doc.get("file_count") != len(listed): errors.append("FILE_COUNT_MISMATCH")
    if doc.get("total_bytes") != sum(r.get("bytes", 0) for r in listed.values()): errors.append("TOTAL_BYTES_MISMATCH")
    if missing: errors.append("MISSING")
    if unlisted: errors.append("UNLISTED")
    if hash_bad: errors.append("HASH_MISMATCH")
    if bytes_bad: errors.append("BYTES_MISMATCH")
    res = {
        "schema": "GEN0-MANIFEST-VERIFY/1",
        "verified_at_utc": now_utc(),
        "manifest_sha256": sha256(MANIFEST),
        "file_count": doc.get("file_count"),
        "actual_file_count": len(actual),
        "missing": missing,
        "unlisted": unlisted,
        "hash_mismatch": hash_bad,
        "bytes_mismatch": bytes_bad,
        "errors": errors,
        "ok": not errors,
    }
    VERIFY.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8", newline="\n")
    return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["build", "verify"])
    ns = ap.parse_args()
    res = build() if ns.mode == "build" else verify()
    print(json.dumps(res, ensure_ascii=False))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
