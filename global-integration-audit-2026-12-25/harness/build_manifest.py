from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP = {".git", "__pycache__", ".pytest_cache"}
DYNAMIC = {"assurance/github/remote-readback.json", "assurance/github/final-readback.json"}


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> int:
    entries = []
    for p in sorted(ROOT.rglob("*")):
        if any(part in SKIP for part in p.parts) or not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        if rel == "MANIFEST.json" or rel in DYNAMIC:
            continue
        b = p.read_bytes()
        entries.append({"path": rel, "bytes": len(b), "sha256": sha(b)})
    out = {
        "schema_version": 1,
        "kind": "GLOBAL_AUDIT_MAIN_MANIFEST",
        "mission_id": "e12-sunf-global-audit-20261225",
        "claim_scope": "TEST_ENV_ONLY",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "file_count": len(entries),
        "total_bytes": sum(x["bytes"] for x in entries),
        "files": entries,
        "dynamic_receipts": [
            {"path": "assurance/github/remote-readback.json", "reason": "post-push content-commit readback; excluded from self-referential manifest"},
            {"path": "assurance/github/final-readback.json", "reason": "post-push final readback; excluded from self-referential manifest"},
        ],
    }
    (ROOT / "MANIFEST.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"files": len(entries), "total_bytes": out["total_bytes"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
