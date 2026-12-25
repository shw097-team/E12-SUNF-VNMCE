from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache"}
PATTERNS = {
    "github_token": re.compile(r"(?:gh" + r"p_|gh" + r"o_|gh" + r"u_|gh" + r"s_|github_" + r"pat_)[A-Za-z0-9_]{20,}"),
    "private_key_block": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "credential_filename_marker": re.compile(r"GITHUB-REPO_" + r"SHW097-4"),
    "bearer_header": re.compile(r"Authorization\s*:\s*Bearer\s+[A-Za-z0-9_.\-]{12,}", re.I),
    "aws_secret_key_assignment": re.compile(r"AWS_" + r"SECRET_ACCESS_KEY\s*[=:]\s*[A-Za-z0-9/+=]{16,}"),
}


def scan(path: Path, rel: str) -> tuple[int, int, list[dict]]:
    b = path.read_bytes()
    if b"\x00" in b[:4096]:
        return 0, 1, []
    try:
        text = b.decode("utf-8-sig")
    except UnicodeDecodeError:
        return 0, 1, []
    findings = []
    for name, rx in PATTERNS.items():
        for m in rx.finditer(text):
            findings.append(
                {
                    "file": rel,
                    "line": text.count("\n", 0, m.start()) + 1,
                    "pattern": name,
                    "match_sha256_prefix": hashlib.sha256(m.group(0).encode()).hexdigest()[:12],
                }
            )
    return 1, 0, findings


def main() -> int:
    findings = []
    scanned = 0
    skipped = 0
    targets = []
    for p in sorted(ROOT.rglob("*")):
        if any(part in SKIP_DIRS for part in p.parts) or not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        if rel == "assurance/secret-scan.json":
            continue
        targets.append((p, f"{ROOT.name}/{rel}"))
    for name in ("README.md", "AGENTS.md"):
        p = REPO / name
        if p.is_file():
            targets.append((p, name))
    for p, rel in targets:
        s, k, f = scan(p, rel)
        scanned += s
        skipped += k
        findings.extend(f)
    out = {
        "schema_version": 1,
        "kind": "SecretScanReceipt",
        "claim_scope": "LOCAL_PRE_PUSH_SCAN_ONLY",
        "ok": not findings,
        "scanned_text_files": scanned,
        "skipped_binary_or_nonutf8_files": skipped,
        "findings": findings,
        "limitations": [
            "Pattern scan only; does not prove absence of secrets or replace platform push protection."
        ],
    }
    (ROOT / "assurance" / "secret-scan.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"ok": out["ok"], "scanned": scanned, "findings": len(findings)}, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
