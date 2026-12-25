from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

SCRIPT = Path(__file__).resolve()
SESSION = SCRIPT.parents[1]
REPO = SCRIPT.parents[2]
SESSION_NAME = SESSION.name
GLOBAL_NAME = "global-integration-audit-2026-12-25"
ROOT_MANIFEST = REPO / "MANIFEST.json"
ROOT_README = REPO / "README.md"
ROOT_AGENTS = REPO / "AGENTS.md"
SKIP_PARTS = {".git", "__pycache__", ".pytest_cache"}

DYNAMIC = {
    "assurance/github/remote-readback.json",
    "assurance/github/final-readback.json",
    f"{GLOBAL_NAME}/assurance/github/remote-readback.json",
    f"{GLOBAL_NAME}/assurance/github/final-readback.json",
    f"{SESSION_NAME}/assurance/github/remote-readback.json",
    f"{SESSION_NAME}/assurance/github/final-readback.json",
}

PRIMARY = {
    "deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md",
    "deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md",
}
ANNEX = {
    "deliverables/remediation/SUNF_v4_REMEDIATION_ANNEX.md",
    "deliverables/remediation/E12_v2_REMEDIATION_ANNEX.md",
}
CONTRACT = {"deliverables/contracts/e12-cre-kaf-integration-contract-v2.schema.json"}
REVIEW_V3 = {
    "research/lanes/fresh_review/FRESH_REVIEW_v3.md",
    "research/lanes/fresh_review/fresh_review_v3.json",
}
REVIEW_HISTORY = {
    "research/lanes/fresh_review/FRESH_REVIEW.md",
    "research/lanes/fresh_review/fresh_review.json",
    "research/lanes/fresh_review/FRESH_REVIEW_v2.md",
    "research/lanes/fresh_review/fresh_review_v2.json",
}
VERIFY_RECEIPTS = {
    "assurance/global-audit-verify.json",
    "assurance/redteam-negative-runner.json",
    "assurance/ckrs-manifest-verify.json",
    "assurance/secret-scan.json",
}


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def global_lifecycle(inner: str) -> str:
    if inner in PRIMARY:
        return "ADMITTED_FOR_AMBP_COMPILATION_PRIMARY"
    if inner in ANNEX:
        return "ADMITTED_FOR_AMBP_COMPILATION_NORMATIVE_ANNEX"
    if inner in CONTRACT:
        return "ADMITTED_FOR_AMBP_COMPILATION_CONTRACT"
    if inner.startswith("deliverables/contracts/examples-v2/"):
        return "ADMITTED_FOR_AMBP_COMPILATION_EXAMPLE"
    if inner in REVIEW_V3:
        return "ADMITTED_FOR_AMBP_COMPILATION_REVIEW_EVIDENCE"
    if inner in REVIEW_HISTORY:
        return "HISTORICAL_REJECT_REVIEW_PRESERVED"
    if inner in VERIFY_RECEIPTS:
        return "ADMITTED_FOR_AMBP_COMPILATION_VERIFICATION_EVIDENCE"
    if inner.startswith("harness/") or inner.startswith("evidence/"):
        return "ADMITTED_FOR_AMBP_COMPILATION_VERIFICATION_EVIDENCE"
    if inner.startswith("assurance/toolchain/") or inner.startswith("assurance/github/"):
        return "ADMITTED_FOR_AMBP_COMPILATION_TOOLCHAIN_EVIDENCE"
    if inner == "MANIFEST.json":
        return "ADMITTED_FOR_AMBP_COMPILATION_SESSION_MANIFEST"
    if inner.startswith("research/"):
        return "ADMITTED_FOR_AMBP_COMPILATION_RESEARCH_EVIDENCE"
    if inner.startswith("bundle/"):
        return "ADMITTED_FOR_AMBP_COMPILATION_BUNDLE_EVIDENCE"
    if inner.startswith("deliverables/"):
        return "ADMITTED_FOR_AMBP_COMPILATION_TRACE_EVIDENCE"
    if inner.startswith("control/"):
        return "ADMITTED_FOR_AMBP_COMPILATION_CONTROL_RECORD"
    return "ADMITTED_FOR_AMBP_COMPILATION_SESSION_DOCUMENT"


def main() -> int:
    old = json.loads(ROOT_MANIFEST.read_text(encoding="utf-8")) if ROOT_MANIFEST.is_file() else {}
    old_map = {e["path"]: e.get("lifecycle", "RESEARCH_SUPPORT") for e in old.get("files", [])}

    session_manifest_path = SESSION / "MANIFEST.json"
    session_manifest = json.loads(session_manifest_path.read_text(encoding="utf-8"))
    session_map = {
        f"{SESSION_NAME}/{e['path']}": e.get("lifecycle", "AMBP_COMPILATION_ADMISSION_SESSION_FILE")
        for e in session_manifest.get("files", [])
    }

    entries = []
    for p in sorted(REPO.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(REPO).as_posix()
        if any(part in SKIP_PARTS for part in p.relative_to(REPO).parts):
            continue
        if rel == "MANIFEST.json" or rel in DYNAMIC:
            continue
        b = p.read_bytes()
        if rel == "README.md":
            lifecycle = "REPO_INDEX_CURRENT"
        elif rel == "AGENTS.md":
            lifecycle = "REPO_AGENT_INSTRUCTIONS_CURRENT"
        elif rel.startswith(SESSION_NAME + "/"):
            if rel == f"{SESSION_NAME}/MANIFEST.json":
                lifecycle = "AMBP_COMPILATION_ADMISSION_SESSION_MANIFEST"
            else:
                lifecycle = session_map.get(rel, "AMBP_COMPILATION_ADMISSION_SESSION_FILE")
        elif rel.startswith(GLOBAL_NAME + "/"):
            inner = rel[len(GLOBAL_NAME) + 1 :]
            lifecycle = global_lifecycle(inner)
        else:
            lifecycle = old_map.get(rel, "REPO_SUPPORT")
        entries.append(
            {"path": rel, "bytes": len(b), "sha256": sha(b), "lifecycle": lifecycle}
        )

    counts: dict[str, int] = {}
    for e in entries:
        counts[e["lifecycle"]] = counts.get(e["lifecycle"], 0) + 1

    included = []
    for x in old.get("included_sessions", []):
        if x.get("path") == f"{SESSION_NAME}/":
            continue
        updated = dict(x)
        manifest_rel = updated.get("manifest")
        if manifest_rel:
            manifest_path = REPO / manifest_rel
            if manifest_path.is_file():
                tracked_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                updated["manifest_sha256"] = sha(manifest_path.read_bytes())
                updated["manifest_file_count"] = tracked_manifest.get("file_count")
        included.append(updated)
    included.append(
        {
            "id": SESSION_NAME,
            "path": f"{SESSION_NAME}/",
            "status": "OWNER_AUTHORIZED_AMBP_COMPILATION_ADMISSION_SESSION",
            "manifest": f"{SESSION_NAME}/MANIFEST.json",
            "manifest_sha256": sha(session_manifest_path.read_bytes()),
            "manifest_file_count": session_manifest.get("file_count"),
        }
    )

    obj = dict(old)
    obj.update(
        {
            "schema_version": 1,
            "kind": "E12_SUNF_VNMCE_MAIN_MANIFEST",
            "manifest_revision": int(old.get("manifest_revision", 10)) + 1,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "repo": "shw097-team/E12-SUNF-VNMCE",
            "branch": "main",
            "scope": (
                "Current canonical repo main after Owner-authorized AMBP compilation admission: "
                f"includes the v3 baseline, master-research-2026-12-24, e12-cre-kaf-blueprint-2026-12-25, "
                f"{GLOBAL_NAME}, and {SESSION_NAME}; root README and AGENTS are the upgraded entry documents."
            ),
            "self_exclusion_note": "Root MANIFEST.json is excluded; dynamic remote/final readback receipts are live objects excluded from static hashes.",
            "dynamic_receipts": [
                {"path": "assurance/github/remote-readback.json", "reason": "root readback; live object."},
                {"path": "assurance/github/final-readback.json", "reason": "root final readback; live object."},
                {"path": f"{GLOBAL_NAME}/assurance/github/remote-readback.json", "reason": "global session content readback; live object."},
                {"path": f"{GLOBAL_NAME}/assurance/github/final-readback.json", "reason": "global session final readback; live object."},
                {"path": f"{SESSION_NAME}/assurance/github/remote-readback.json", "reason": "AMBP admission content readback; live object."},
                {"path": f"{SESSION_NAME}/assurance/github/final-readback.json", "reason": "AMBP admission final readback; live object."},
            ],
            "file_count": len(entries),
            "total_bytes": sum(e["bytes"] for e in entries),
            "lifecycle_counts": dict(sorted(counts.items())),
            "included_sessions": included,
            "files": entries,
        }
    )

    promo = dict(obj.get("promotion_summary") or {})
    promo.update(
        {
            "repo_entry_documents": ["README.md", "AGENTS.md"],
            "current_admission_status": "OWNER_AUTHORIZED_ADMISSION_FOR_AMBP_COMPILATION",
            "current_admission_status_zh": "授權准入AMBP編製",
            "current_admitted_blueprints": [
                {
                    "path": f"{GLOBAL_NAME}/" + x,
                    "lifecycle": "ADMITTED_FOR_AMBP_COMPILATION_PRIMARY",
                }
                for x in sorted(PRIMARY)
            ],
            "ambp_admission_session_path": f"{SESSION_NAME}/",
            "ambp_admission_owner_authorization_ref": f"{SESSION_NAME}/control/OWNER_AUTHORIZATION.json",
            "ambp_admission_promotion_audit_ref": f"{SESSION_NAME}/control/PROMOTION_AUDIT.json",
            "ambp_admission_closeout_ref": f"{SESSION_NAME}/CLOSEOUT.md",
            "ambp_admission_handoff_ref": f"{SESSION_NAME}/HANDOFF.md",
            "ambp_admission_claim_ceiling": (
                "OWNER_AUTHORIZED_ADMISSION_FOR_AMBP_COMPILATION only; "
                "TEST_ENV_ONLY evidence; formal product qualification and production release remain HOLD/FAIL-CLOSED."
            ),
            "approved_items_stranded_in_tmp_or_candidate_layer": False,
            "admission_claim_ceiling_preserved": True,
        }
    )
    obj["promotion_summary"] = promo
    ROOT_MANIFEST.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "ok": True,
                "manifest": "MANIFEST.json",
                "file_count": len(entries),
                "total_bytes": obj["total_bytes"],
                "lifecycle_counts": obj["lifecycle_counts"],
                "session": SESSION_NAME,
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
