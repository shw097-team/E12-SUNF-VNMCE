from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
SKIP_PARTS = {".git", "__pycache__", ".pytest_cache"}
DYNAMIC = {
    "assurance/github/remote-readback.json",
    "assurance/github/final-readback.json",
}


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def lifecycle_for(rel: str) -> str:
    if rel in {"control/OWNER_AUTHORIZATION.json", "control/OWNER_AUTHORIZATION.md"}:
        return "OWNER_AUTHORIZATION_RECORD"
    if rel == "control/PROMOTION_AUDIT.json":
        return "PROMOTION_AUDIT_RECORD"
    if rel == "control/HYGIENE_LEDGER.json":
        return "HYGIENE_LEDGER"
    if rel in {"control/CLOSEOUT_LEDGER.json", "control/HANDOFF_STATE.json"}:
        return "CLOSEOUT_AND_HANDOFF_STATE"
    if rel == "assurance/admission-verify.json":
        return "CURRENT_ASSURANCE_RECEIPT"
    if rel == "assurance/secret-scan.json":
        return "CURRENT_ASSURANCE_RECEIPT"
    if rel.startswith("assurance/github/"):
        return "CURRENT_GITHUB_RECEIPT"
    if rel.startswith("evidence/"):
        return "CURRENT_VERIFICATION_EVIDENCE"
    if rel.startswith("harness/"):
        return "CURRENT_VERIFICATION_HARNESS"
    if rel in {"README.md", "PLAN.md", "TASKS.md", "CLOSEOUT.md", "HANDOFF.md"}:
        return "CURRENT_SESSION_DOCUMENT"
    return "AMBP_COMPILATION_ADMISSION_SESSION_FILE"


def main() -> int:
    entries = []
    for p in sorted(ROOT.rglob("*")):
        if any(part in SKIP_PARTS for part in p.parts) or not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        if rel == "MANIFEST.json" or rel in DYNAMIC:
            continue
        b = p.read_bytes()
        entries.append(
            {
                "path": rel,
                "bytes": len(b),
                "sha256": sha(b),
                "lifecycle": lifecycle_for(rel),
            }
        )
    out = {
        "schema_version": 1,
        "kind": "AMBP_COMPILATION_ADMISSION_SESSION_MANIFEST",
        "mission_id": "ambp-compilation-admission-20261225",
        "claim_scope": "TEST_ENV_ONLY",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "file_count": len(entries),
        "total_bytes": sum(x["bytes"] for x in entries),
        "dynamic_receipts": [
            {
                "path": "assurance/github/remote-readback.json",
                "reason": "post-push content-commit readback; excluded from manifest self-hash",
            },
            {
                "path": "assurance/github/final-readback.json",
                "reason": "post-push final readback; excluded from manifest self-hash",
            },
        ],
        "files": entries,
    }
    (ROOT / "MANIFEST.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"files": len(entries), "total_bytes": out["total_bytes"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
