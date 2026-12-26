"""Stable review-subject manifest helpers (TEST_ENV_ONLY)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

EXCLUDE_EXACT = {
    "MANIFEST.json",
    "README.md",
    "GOAL.md",
    "PLAN.md",
    "TASKS.md",
    "CLOSEOUT.md",
    "HANDOFF.md",
    "control/REVIEW_SUBJECT_MANIFEST.json",
    "control/INDEPENDENT_REVIEW_LEDGER.json",
    "control/CLOSEOUT_LEDGER.json",
    "control/HANDOFF_STATE.json",
    "control/HYGIENE_LEDGER.json",
    "deliverables/AMBP_INDEPENDENT_REVIEW.md",
    "assurance/independent-review-receipt.json",
    "assurance/ambp-verify.json",
    "assurance/pre-review-verify.json",
    "assurance/secret-scan.json",
    "research/jit-state.json",
    "research/delivery-manifest.json",
    "research/query-summary.json",
    "evidence/unit-tests-final.txt",
}
EXCLUDE_PREFIXES = (
    "assurance/github/",
)


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def is_excluded(rel: str) -> bool:
    if rel in EXCLUDE_EXACT:
        return True
    if any(rel.startswith(p) for p in EXCLUDE_PREFIXES):
        return True
    parts = Path(rel).parts
    return any(x in ("__pycache__", ".pytest_cache") for x in parts) or rel.endswith(".pyc")


def compute(root: Path) -> dict:
    root = Path(root)
    entries = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if is_excluded(rel):
            continue
        raw = p.read_bytes()
        entries.append({"path": rel, "bytes": len(raw), "sha256": sha_bytes(raw)})
    obj = {
        "schema_version": 1,
        "kind": "AMBP_REVIEW_SUBJECT_MANIFEST",
        "claim_scope": "TEST_ENV_ONLY",
        "excluded_note": "Only packaging, dynamic receipts, closeout/handoff and review outputs are excluded; all substantive AMBP deliverables, requirements, bundles, harness, research, evidence and self-audit are included.",
        "excluded_exact": sorted(EXCLUDE_EXACT),
        "excluded_prefixes": list(EXCLUDE_PREFIXES),
        "file_count": len(entries),
        "total_bytes": sum(e["bytes"] for e in entries),
        "files": entries,
    }
    obj["subject_digest"] = sha_bytes(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8"))
    return obj
