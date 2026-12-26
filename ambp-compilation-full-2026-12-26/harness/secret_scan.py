#!/usr/bin/env python3
"""Read-only secret pattern scan for the AMBP session tree."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache"}
PATTERNS = [
    ("github_token", re.compile(r"gh[pousr]_[A-Za-z0-9_]{20,}")),
    ("github_pat", re.compile(r"github_pat_[A-Za-z0-9_]{20,}")),
    ("aws_access_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("private_key_header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("bearer_value", re.compile(r"Authorization:\s*Bearer\s+[A-Za-z0-9._-]{24,}", re.I)),
    ("openai_style_key", re.compile(r"sk-[A-Za-z0-9]{24,}")),
]


def main() -> int:
    findings = []
    scanned = 0
    skipped_binary = 0
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.suffix.lower() in {".pyc", ".pyo", ".zip", ".db", ".sqlite", ".png", ".jpg", ".jpeg", ".gif", ".pdf"}:
            skipped_binary += 1
            continue
        try:
            raw = p.read_bytes()
            if len(raw) > 5_000_000:
                skipped_binary += 1
                continue
            text = raw.decode("utf-8-sig", errors="ignore")
        except OSError:
            continue
        scanned += 1
        for i, line in enumerate(text.splitlines(), 1):
            for rule_id, rx in PATTERNS:
                if rx.search(line):
                    findings.append({
                        "rule": rule_id,
                        "path": p.relative_to(ROOT).as_posix(),
                        "line": i,
                        "note": "matched value intentionally not persisted",
                    })
    out = {
        "schema_version": 1,
        "kind": "AMBP_SECRET_SCAN_RECEIPT",
        "claim_scope": "TEST_ENV_ONLY",
        "ok": len(findings) == 0,
        "scanned_files": scanned,
        "skipped_binary_files": skipped_binary,
        "findings": findings,
        "limitation": "pattern scan only; cannot prove absolute absence of secrets",
    }
    (ROOT / "assurance" / "secret-scan.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": out["ok"], "scanned_files": scanned, "findings": len(findings)}, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
