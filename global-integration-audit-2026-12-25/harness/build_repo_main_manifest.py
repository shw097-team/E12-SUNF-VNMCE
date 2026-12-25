from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

SCRIPT = Path(__file__).resolve()
SESSION = SCRIPT.parents[1]
REPO = SCRIPT.parents[2]
SESSION_NAME = SESSION.name
ROOT_MANIFEST = REPO / "MANIFEST.json"
ROOT_README = REPO / "README.md"
SKIP_PARTS = {".git", "__pycache__", ".pytest_cache"}


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def is_dynamic(rel: str) -> bool:
    return rel in {
        "assurance/github/remote-readback.json",
        "assurance/github/final-readback.json",
        f"{SESSION_NAME}/assurance/github/remote-readback.json",
        f"{SESSION_NAME}/assurance/github/final-readback.json",
    }


def main() -> int:
    old = json.loads(ROOT_MANIFEST.read_text(encoding="utf-8")) if ROOT_MANIFEST.is_file() else {}
    old_map = {e["path"]: e.get("lifecycle", "RESEARCH_SUPPORT") for e in old.get("files", [])}
    session_manifest_path = SESSION / "MANIFEST.json"
    session_manifest = json.loads(session_manifest_path.read_text(encoding="utf-8"))
    session_map = {e["path"]: e.get("lifecycle", "AUDITED_SESSION_ARTIFACT") for e in session_manifest.get("files", [])}

    entries = []
    for p in sorted(REPO.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(REPO).as_posix()
        if any(part in SKIP_PARTS for part in p.relative_to(REPO).parts):
            continue
        if rel == "MANIFEST.json" or is_dynamic(rel):
            continue
        b = p.read_bytes()
        if rel.startswith(SESSION_NAME + "/"):
            inner = rel[len(SESSION_NAME) + 1 :]
            lifecycle = session_map.get(inner, "AUDITED_SESSION_ARTIFACT")
        else:
            lifecycle = old_map.get(rel, "REPO_SUPPORT" if rel != "README.md" else "REPO_INDEX")
        entries.append({"path": rel, "bytes": len(b), "sha256": sha(b), "lifecycle": lifecycle})

    counts: dict[str, int] = {}
    for e in entries:
        counts[e["lifecycle"]] = counts.get(e["lifecycle"], 0) + 1

    included = [x for x in old.get("included_sessions", []) if x.get("path") != f"{SESSION_NAME}/"]
    included.append(
        {
            "id": SESSION_NAME,
            "path": f"{SESSION_NAME}/",
            "status": "PROMOTED_AUDIT_SESSION_PRIMARY",
            "manifest": f"{SESSION_NAME}/MANIFEST.json",
            "manifest_sha256": sha(session_manifest_path.read_bytes()),
            "manifest_file_count": session_manifest.get("file_count"),
        }
    )
    obj = dict(old)
    obj.update(
        {
            "schema_version": 1,
            "kind": old.get("kind", "SUNF_HMGF_V3_MAIN_MANIFEST"),
            "manifest_revision": int(old.get("manifest_revision", 2)) + 1,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "repo": "shw097-team/E12-SUNF-VNMCE",
            "branch": "main",
            "scope": "All files in repo main working tree except root MANIFEST.json and dynamic post-push readback receipts. Additively includes v3 baseline, master-research-2026-12-24, e12-cre-kaf-blueprint-2026-12-25, and global-integration-audit-2026-12-25.",
            "self_exclusion_note": "Root MANIFEST.json is excluded because a file cannot contain its own stable sha256. Dynamic readback receipts are verified live after push.",
            "dynamic_receipts": [
                {"path": "assurance/github/remote-readback.json", "reason": "Root v3 post-push readback; live object."},
                {"path": "assurance/github/final-readback.json", "reason": "Root v3 final readback; live object."},
                {"path": f"{SESSION_NAME}/assurance/github/remote-readback.json", "reason": "Audit content-commit readback; live object."},
                {"path": f"{SESSION_NAME}/assurance/github/final-readback.json", "reason": "Audit final readback; live object."},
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
            "global_audit_session_path": f"{SESSION_NAME}/",
            "global_audit_closeout_ref": f"{SESSION_NAME}/CLOSEOUT.md",
            "global_audit_handoff_ref": f"{SESSION_NAME}/HANDOFF.md",
            "global_audit_formal_product_status_unchanged": "CANDIDATE / HOLD / FAIL-CLOSED",
        }
    )
    obj["promotion_summary"] = promo
    ROOT_MANIFEST.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    marker = f"[`{SESSION_NAME}/`]({SESSION_NAME}/README.md)"
    if marker not in ROOT_README.read_text(encoding="utf-8"):
        block = (
            "> **2026-12-25 新增｜全域工程整合審查與修補 SESSION**  \n"
            f"> 本次交付位於 [`{SESSION_NAME}/`]({SESSION_NAME}/README.md)；結案／交接入口："
            f"[`CLOSEOUT.md`]({SESSION_NAME}/CLOSEOUT.md)、[`HANDOFF.md`]({SESSION_NAME}/HANDOFF.md)。"
            "本次以 CANONICAL PLAN v2.0-upgraded 為主契約骨架、SUNF v3＋E12-CRE×E12-KAF 為審查對象，"
            "完成 98 raw gap 審查、RCA、additive SUNF v4／E12 v2 修補藍圖、contract v2（18 definitions／18 examples）、"
            "167-row tool matrix、JIT/HARNESS/LOOP、fresh review；本地 commit 與 root additive 索引已完成，"
            "GitHub push／remote readback 尚待確切 repo 與 main 分支之明確授權；全部本地收據維持 `TEST_ENV_ONLY`，"
            "正式產品／Owner ACK／production release 仍 `HOLD／FAIL-CLOSED`。Root `MANIFEST.json` 已 additively 收錄本 SESSION，"
            "既有 v3、master-research、e12-cre-kaf-blueprint 內容保留。\n\n"
        )
        text = ROOT_README.read_text(encoding="utf-8")
        # insert after the first title line if present
        lines = text.splitlines(keepends=True)
        if lines and lines[0].startswith("# "):
            new_text = lines[0] + "\n" + block + "".join(lines[1:]).lstrip("\n")
        else:
            new_text = block + text
        ROOT_README.write_text(new_text, encoding="utf-8")
    print(json.dumps({"ok": True, "manifest": "MANIFEST.json", "file_count": len(entries), "total_bytes": obj["total_bytes"], "lifecycle_counts": obj["lifecycle_counts"], "session": SESSION_NAME}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
