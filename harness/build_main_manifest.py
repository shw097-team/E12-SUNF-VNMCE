from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "MANIFEST.json"
DYNAMIC_RECEIPTS = [
    {
        "path": "assurance/github/remote-readback.json",
        "reason": "Refreshed by a post-push metadata commit; verify with the live Git object and file hash.",
    },
    {
        "path": "assurance/github/final-readback.json",
        "reason": "Created by the post-push closeout readback; verify with the live Git object and file hash.",
    },
]
SKIP_PARTS = {".git", "__pycache__", ".pytest_cache"}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_head() -> str | None:
    try:
        return subprocess.check_output(
            ["git", "-C", str(ROOT), "rev-parse", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except Exception:
        return None


def lifecycle(rel: str) -> str:
    if rel in (".gitattributes", ".gitignore"):
        return "REPOSITORY_CONFIG"
    if rel.startswith("deliverables/contracts/legacy/"):
        return "LEGACY_REFERENCE"
    if rel.startswith("deliverables/"):
        return "PROMOTED_SESSION_PRIMARY"
    if rel.startswith("bundle/"):
        return "PROMOTED_SESSION_PRIMARY"
    if rel.startswith("harness/"):
        return "PROMOTED_CURRENT_VERIFICATION_HARNESS"
    if rel.startswith("control/"):
        return "CONTROL_RECORD_OR_LEDGER"
    if rel in ("README.md", "PLAN.md", "CLOSEOUT.md", "HANDOFF.md"):
        return "SESSION_DOCUMENT"
    if rel == "assurance/fresh-review-v2.md":
        return "PROMOTED_CURRENT_INDEPENDENT_REVIEW"
    if rel in (
        "assurance/fresh-review-v1.md",
        "assurance/github/final-readback-pre-hygiene.json",
    ):
        return "HISTORICAL_ARCHIVE"
    if rel in (
        "assurance/sunf-verify.json",
        "assurance/secret-scan.json",
        "assurance/source-snapshot-drift.json",
        "assurance/closeout-integrity-check.json",
        "assurance/github/repo-relocation.json",
    ):
        return "CURRENT_ACCEPTANCE_OR_RECEIPT"
    if rel.startswith("assurance/toolchain/"):
        return "CURRENT_TOOLCHAIN_RECEIPT"
    if rel.startswith("assurance/"):
        return "CURRENT_ASSURANCE_SUPPORT"
    if rel.startswith("evidence/"):
        if rel in ("evidence/unit-tests-initial.txt", "evidence/jit-initial-status.json"):
            return "HISTORICAL_ARCHIVE"
        return "CURRENT_COMMAND_RECEIPT"
    if rel.startswith("research/lanes/"):
        return "SUPPORTING_READ_TIME_EVIDENCE"
    if rel.startswith("research/searches/"):
        return "SUPPORTING_RETRIEVAL_EVIDENCE"
    if rel.startswith("research/inputs/"):
        return "SUPPORTING_INPUT_RELOCATED"
    if rel in (
        "research/research-report.md",
        "research/jit-state.json",
        "research/report-audit.json",
        "research/evidence-ledger.json",
    ):
        return "PROMOTED_CURRENT_RESEARCH_RECORD"
    return "RESEARCH_SUPPORT"


def main() -> int:
    dynamic = {x["path"] for x in DYNAMIC_RECEIPTS}
    entries = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        if any(part in SKIP_PARTS for part in p.relative_to(ROOT).parts):
            continue
        if rel in ("MANIFEST.json",) or rel in dynamic:
            continue
        b = p.read_bytes()
        entries.append(
            {
                "path": rel,
                "bytes": len(b),
                "sha256": sha256(b),
                "lifecycle": lifecycle(rel),
            }
        )
    counts = {}
    for e in entries:
        counts[e["lifecycle"]] = counts.get(e["lifecycle"], 0) + 1
    scan = json.loads((ROOT / "assurance/secret-scan.json").read_text(encoding="utf-8"))
    obj = {
        "schema_version": 1,
        "kind": "SUNF_HMGF_V3_MAIN_MANIFEST",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "repo": "shw097-team/E12-SUNF-VNMCE",
        "branch": "main",
        "local_designated_folder": "AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24",
        "base_head_before_closeout_commit": git_head(),
        "scope": "All files in this run directory except MANIFEST.json itself and the two dynamic GitHub readback receipts listed below.",
        "self_exclusion_note": "MANIFEST.json is excluded because a file cannot contain its own stable SHA-256. Dynamic receipts are verified by the post-push readback chain.",
        "dynamic_receipts": DYNAMIC_RECEIPTS,
        "file_count": len(entries),
        "total_bytes": sum(e["bytes"] for e in entries),
        "lifecycle_counts": dict(sorted(counts.items())),
        "secret_scan": {
            "ok": scan.get("ok"),
            "claim_scope": scan.get("claim_scope"),
            "findings": len(scan.get("findings", [])),
            "receipt": "assurance/secret-scan.json",
        },
        "promotion_summary": {
            "ref": "control/output-promotion-ledger.json",
            "hygiene_ref": "control/hygiene-ledger.json",
            "closeout_ref": "CLOSEOUT.md",
            "handoff_ref": "HANDOFF.md",
            "accepted_session_deliverables_promoted": True,
            "accepted_items_stranded_in_tmp_or_candidate_layer": False,
            "formal_product_status_unchanged": "CANDIDATE / HOLD / FAIL-CLOSED",
        },
        "open_items_ref": "control/handoff-state.json",
        "files": entries,
    }
    OUT.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "ok": True,
                "manifest": "MANIFEST.json",
                "file_count": obj["file_count"],
                "total_bytes": obj["total_bytes"],
                "lifecycle_counts": obj["lifecycle_counts"],
                "manifest_sha256": sha256(OUT.read_bytes()),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
