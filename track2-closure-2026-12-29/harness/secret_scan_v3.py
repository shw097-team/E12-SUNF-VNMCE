#!/usr/bin/env python3
"""Scan closure session text artifacts for credential/secret patterns."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import CLAIM_CEILING, SESSION_DIR, sha256_file, utc_now, write_json

PATTERNS = {
    "private_key_block": r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----",
    "aws_access_key_id": r"AKIA[0-9A-Z]{16}",
    "github_token": r"ghp_[A-Za-z0-9]{30,}",
    "openai_like_key": r"sk-[A-Za-z0-9]{20,}",
    "google_api_key": r"AIza[0-9A-Za-z_-]{30,}",
    "slack_token": r"xox[baprs]-[A-Za-z0-9-]{10,}",
    "bearer_literal": r"(?i)authorization\s*[:=]\s*bearer\s+[A-Za-z0-9._\-]{20,}",
}
TEXT_EXTS = {".json", ".jsonl", ".md", ".py", ".tsv", ".txt", ".sha256", ".ps1", ".yaml", ".yml", ".toml", ".cfg", ".ini"}


def main() -> int:
    rx = {k: re.compile(v) for k, v in PATTERNS.items()}
    findings = []
    scanned = 0
    bytes_scanned = 0
    for p in sorted(SESSION_DIR.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(SESSION_DIR).as_posix()
        if rel.startswith("seal/") and p.name == "SECRET-SCAN.json":
            continue
        if p.suffix.lower() not in TEXT_EXTS:
            continue
        if p.stat().st_size > 8_000_000:
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        scanned += 1
        bytes_scanned += p.stat().st_size
        for name, pattern in rx.items():
            for m in pattern.finditer(text):
                # Report pattern name and location only; never echo matched secret material.
                findings.append({"path": rel, "pattern": name, "offset": m.start()})
    cred_dirs = [rel for rel in ("source", "credentials", ".aws") if (SESSION_DIR / rel).exists()]
    doc = {
        "schema_version": 1,
        "kind": "E12_TRACK2_CLOSURE_SECRET_SCAN",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "method": "regex scan over text artifacts inside closure session; matched values not echoed",
        "patterns_checked": sorted(PATTERNS.keys()),
        "files_scanned": scanned,
        "bytes_scanned": bytes_scanned,
        "secret_findings": findings,
        "credential_dirs_present_in_session": cred_dirs,
        "clean": not findings and not cred_dirs,
        "note": "The seat2 wrapper mapped the pre-existing OPENCODE_API_KEY env var into the child CLI process only; the agent never read, printed, or wrote the credential. This scan intentionally covers the closure session only.",
    }
    write_json(SESSION_DIR / "seal" / "SECRET-SCAN.json", doc)
    print(json.dumps({"ok": doc["clean"], "files_scanned": scanned, "findings": len(findings), "credential_dirs": cred_dirs}, ensure_ascii=False, indent=2))
    return 0 if doc["clean"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
