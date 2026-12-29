#!/usr/bin/env python3
"""Build an additive overlay on the existing public repo clone and write PUSH-MANIFEST.json.

Never modifies sealed closure/full trees; preserves existing repo files and history.
No credentials are read here: the initial clone is unauthenticated/public.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

SESS = Path(__file__).resolve().parents[1]
BP = SESS.parent
STAGE = Path(r"C:\Projects\Agent_Workspace\AES_Workspace\tmp\e12-push-stage")
STAGE_PARENT = Path(r"C:\Projects\Agent_Workspace\AES_Workspace\tmp")
REPO_URL_HTTPS = "https://github.com/shw097-team/E12-SUNF-VNMCE"
CLONE_URL = REPO_URL_HTTPS + ".git"
BASE_COMMIT_EXPECTED = "547153cf6ed7ee6be2bc14a252a86b6c08dd05ce"
TREES = ["track2-full-2026-12-28", "track2-closure-2026-12-29", "track2-acceptance-2026-12-29"]
LOCAL_ONLY_NAMES = {
    "PUSH-RECEIPT.json",
    "PUSH-READBACK-RECEIPT.json",
    "REMOTE-REPO-METADATA.json",
    "ACCEPTANCE-SEAL-ADDENDUM.json",
    "CLOSEOUT-ACCEPTED.md",
    "ACCEPTANCE-MUST-PASS-RESULTS.json",
}
PRESERVED_MARKER = "<!-- BEGIN PRESERVED PRIOR REPOSITORY README (byte-preserved below; historical context) -->"


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(p: Path) -> str:
    return sha_bytes(p.read_bytes())


def rmtree_force(path: Path) -> None:
    def _onerr(func, p, exc):
        os.chmod(p, stat.S_IWRITE)
        func(p)
    shutil.rmtree(path, onexc=_onerr)


def git(args: list[str], cwd: Path, timeout: int = 600) -> str:
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "PYTHONDONTWRITEBYTECODE": "1"}
    p = subprocess.run(["git", *args], cwd=str(cwd), env=env, text=True, encoding="utf-8", errors="replace", capture_output=True, timeout=timeout)
    if p.returncode != 0:
        raise RuntimeError(f"GIT_FAILED:{args[:3]}:{p.stderr[-800:]}")
    return p.stdout


def copy_tree(src: Path, dst: Path, acceptance_scope: bool = False) -> None:
    for p in sorted(src.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(src).as_posix()
        if "__pycache__" in rel or rel.endswith(".pyc"):
            continue
        if acceptance_scope and (
            rel.startswith("push/") or rel.startswith("scan/") or rel.startswith("review/") or p.name in LOCAL_ONLY_NAMES
        ):
            continue
        out = dst / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, out)


def tree_digest(files: list[dict]) -> str:
    h = hashlib.sha256()
    for x in files:
        h.update((x["path"] + "\x00" + x["sha256"] + "\x00" + str(x["bytes"]) + "\n").encode("utf-8"))
    return h.hexdigest()


def main() -> int:
    rp = STAGE.resolve()
    parent = STAGE_PARENT.resolve()
    if rp.parent != parent or rp.name != "e12-push-stage":
        raise RuntimeError(f"UNSAFE_STAGE_PATH:{rp}")
    if rp.exists():
        rmtree_force(rp)
    parent.mkdir(parents=True, exist_ok=True)
    # Unauthenticated public clone of the existing repo: preserves all prior files and history.
    git(["-c", "core.autocrlf=false", "clone", "--depth", "1", "--branch", "main", CLONE_URL, str(rp)], parent, timeout=900)
    base_commit = git(["rev-parse", "HEAD"], rp).strip()
    if base_commit != BASE_COMMIT_EXPECTED:
        raise RuntimeError(f"REMOTE_MAIN_CHANGED_UNEXPECTEDLY:{base_commit}")
    git(["config", "core.quotepath", "false"], rp)
    base_tracked = [x for x in git(["ls-files"], rp).splitlines() if x.strip()]
    base_set = set(base_tracked)
    base_sha = {rel: sha_file(rp / rel) for rel in base_tracked}
    base_readme_bytes = (rp / "README.md").read_bytes()
    base_readme_sha = sha_bytes(base_readme_bytes)

    # Copy our additive trees; assert none collides with an existing remote path except README handled below.
    for tree in TREES:
        src = BP / tree
        if not src.is_dir():
            raise RuntimeError(f"MISSING_SOURCE_TREE:{src}")
        for p in src.rglob("*"):
            if not p.is_file():
                continue
            rel = p.relative_to(src).as_posix()
            if "__pycache__" in rel or rel.endswith(".pyc"):
                continue
            if tree == SESS.name and (rel.startswith("push/") or rel.startswith("scan/") or rel.startswith("review/") or p.name in LOCAL_ONLY_NAMES):
                continue
            full_rel = f"{tree}/{rel}"
            if full_rel in base_set:
                raise RuntimeError(f"COLLISION_WITH_EXISTING_REPO_PATH:{full_rel}")
        copy_tree(src, rp / tree, acceptance_scope=(tree == SESS.name))

    # Also publish the Track2 acceptance README inside the acceptance tree.
    root_readme_src = SESS / "push" / "README.md"
    if not root_readme_src.is_file():
        raise RuntimeError("MISSING_ROOT_README_SOURCE")
    track2_readme_bytes = root_readme_src.read_bytes()
    (rp / SESS.name / "ROOT-README-TRACK2-ACCEPTANCE.md").write_bytes(track2_readme_bytes)
    # Root README: Track2 status section on top, then prior repo README preserved byte-for-byte after marker.
    overlay_note = (
        "\n\n---\n\n"
        + PRESERVED_MARKER
        + "\n\n以下保留既有 repo README 原文（byte-for-byte；先前狀態屬歷史）；"
        + "最新軌二 closure／Owner 接受狀態以本檔上方 Track2 區塊與 "
        + "`track2-acceptance-2026-12-29/` 為準。\n\n"
    ).encode("utf-8")
    new_readme_bytes = track2_readme_bytes + overlay_note + base_readme_bytes
    (rp / "README.md").write_bytes(new_readme_bytes)
    if not new_readme_bytes.endswith(base_readme_bytes) or new_readme_bytes[-(len(base_readme_bytes)):] != base_readme_bytes:
        raise RuntimeError("BASE_README_NOT_PRESERVED_AT_TAIL")

    # Verify all pre-existing non-README files unchanged.
    changed_base = []
    for rel, old_sha in base_sha.items():
        if rel == "README.md":
            continue
        if not (rp / rel).is_file() or sha_file(rp / rel) != old_sha:
            changed_base.append(rel)
    if changed_base:
        raise RuntimeError(f"UNEXPECTED_PREEXISTING_FILE_CHANGES:{changed_base[:10]}")

    # Overlay payload = all files under our added trees + modified root README; exclude PUSH-MANIFEST itself.
    payload = []
    for p in sorted(rp.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(rp).as_posix()
        if rel.startswith(".git/") or rel == "PUSH-MANIFEST.json":
            continue
        if rel == "README.md" or any(rel.startswith(t + "/") for t in TREES):
            b = p.read_bytes()
            payload.append({"path": rel, "bytes": len(b), "sha256": sha_bytes(b)})
    payload.sort(key=lambda x: x["path"])
    new_files = [x for x in payload if x["path"] not in base_set]
    modified_existing = [x for x in payload if x["path"] in base_set]
    if [x["path"] for x in modified_existing] != ["README.md"]:
        raise RuntimeError(f"UNEXPECTED_MODIFIED_EXISTING_SET:{[x['path'] for x in modified_existing]}")
    payload_total_bytes = sum(x["bytes"] for x in payload)
    tree_sha = tree_digest(payload)
    repo_tracked_after = len(base_tracked) + len(new_files) + 1  # +1 for PUSH-MANIFEST.json new file; README was already tracked
    readme_text = new_readme_bytes.decode("utf-8", errors="replace")
    readme_status_line = next((ln.strip() for ln in readme_text.splitlines() if "STATUS / 狀態" in ln), "")
    required_readme_tokens = [
        "TRACK2_CLOSURE_OWNER_ACCEPTED_2026-12-29",
        "TEST_ENV_ONLY",
        "DESIGN_ONLY",
        "ACCEPTED_2026-12-29",
        "G4",
        "166",
        "shadow",
        "deferral",
    ]
    readme_checks = {t: (t in readme_text) for t in required_readme_tokens}
    if not all(readme_checks.values()):
        raise RuntimeError(f"README_STATUS_TOKENS_MISSING:{readme_checks}")

    # Boundary checks over overlay payload.
    forbidden_hits = []
    for x in payload:
        low = x["path"].lower()
        if low.startswith("source/") or "/source/" in low:
            forbidden_hits.append(("SOURCE_DIR", x["path"]))
        if low.endswith((".env", ".pem", ".key", ".p12", ".pfx")) or low.split("/")[-1] in {"id_rsa", "id_ed25519", ".netrc", ".npmrc"}:
            forbidden_hits.append(("SENSITIVE_FILENAME", x["path"]))
        if "api key" in low or low.startswith("c:/projects/agent_workspace/api"):
            forbidden_hits.append(("CREDENTIAL_PATH", x["path"]))
    if forbidden_hits:
        raise RuntimeError(f"FORBIDDEN_PAYLOAD_PATH:{forbidden_hits[:10]}")

    manifest = {
        "schema_version": 2,
        "kind": "E12_TRACK2_PUBLIC_PUSH_MANIFEST",
        "generated_at_utc": now_utc(),
        "repo": REPO_URL_HTTPS,
        "branch": "main",
        "push_mode": "ADDITIVE_OVERLAY_ON_EXISTING_PUBLIC_REPO_PRESERVING_HISTORY_AND_PRIOR_FILES",
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": "ACCEPTED_2026-12-29",
        "base_main_commit_sha": base_commit,
        "base_tracked_file_count": len(base_tracked),
        "base_readme_sha256": base_readme_sha,
        "base_readme_bytes": len(base_readme_bytes),
        "base_readme_preserved_at_tail_of_root_readme": True,
        "payload_file_count": len(payload),
        "payload_new_files_count": len(new_files),
        "payload_modified_existing_files_count": len(modified_existing),
        "payload_total_bytes": payload_total_bytes,
        "repo_tracked_file_count_expected_after_push": repo_tracked_after,
        "manifest_file_counted_separately": "PUSH-MANIFEST.json",
        "tree_digest_algorithm": "sha256 over sorted overlay payload files of (path + NUL + sha256 + NUL + bytes + LF)",
        "tree_sha256": tree_sha,
        "readme_status_line": readme_status_line,
        "readme_status_checks": readme_checks,
        "included_roots": TREES,
        "included_root_files": ["README.md", "PUSH-MANIFEST.json"],
        "excluded": [
            "Owner-supplied local credential file (path withheld from public repo; never copied or committed)",
            "source/ commercial-course originals (not included)",
            "acceptance local-only post-push receipts (PUSH-RECEIPT.json, PUSH-READBACK-RECEIPT.json, REMOTE-REPO-METADATA.json, ACCEPTANCE-SEAL-ADDENDUM.json, CLOSEOUT-ACCEPTED.md, ACCEPTANCE-MUST-PASS-RESULTS.json)",
            "acceptance local-only scan/audit evidence (track2-acceptance-2026-12-29/scan/ and review/)",
        ],
        "files": payload,
    }
    manifest_path = rp / "PUSH-MANIFEST.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    manifest_sha = sha_file(manifest_path)

    # Verify manifest set vs actual overlay and computed digests.
    actual_overlay = []
    for p in sorted(rp.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(rp).as_posix()
        if rel.startswith(".git/") or rel == "PUSH-MANIFEST.json":
            continue
        if rel == "README.md" or any(rel.startswith(t + "/") for t in TREES):
            b = p.read_bytes()
            actual_overlay.append({"path": rel, "bytes": len(b), "sha256": sha_bytes(b)})
    actual_overlay.sort(key=lambda x: x["path"])
    if actual_overlay != payload or tree_digest(actual_overlay) != tree_sha:
        raise RuntimeError("OVERLAY_PAYLOAD_VERIFY_FAILED")
    # Git status check: only expected overlay new/modified files + manifest.
    porcelain = git(["status", "--porcelain", "--untracked-files=all"], rp)
    changed_paths = sorted(line[3:].strip().strip('"') for line in porcelain.splitlines() if line.strip())
    expected_changed = sorted([x["path"] for x in payload] + ["PUSH-MANIFEST.json"])
    # git status quotes paths with spaces? None in our payload; allow compare direct.
    if changed_paths != expected_changed:
        # fall back to comparing sets after normalizing possible quoting
        if sorted(set(changed_paths)) != sorted(set(expected_changed)):
            raise RuntimeError(f"GIT_STATUS_UNEXPECTED:got={len(changed_paths)} expected={len(expected_changed)} diff={sorted(set(changed_paths)^set(expected_changed))[:10]}")
    report = {
        "schema_version": 2,
        "kind": "E12_TRACK2_PUSH_STAGE_BUILD_REPORT",
        "built_at_utc": now_utc(),
        "stage_path": str(rp),
        "repo_url": REPO_URL_HTTPS,
        "base_main_commit_sha": base_commit,
        "base_tracked_file_count": len(base_tracked),
        "repo_tracked_file_count_expected_after_push": repo_tracked_after,
        "payload_file_count": len(payload),
        "payload_new_files_count": len(new_files),
        "payload_modified_existing_files_count": len(modified_existing),
        "payload_total_bytes": payload_total_bytes,
        "tree_sha256": tree_sha,
        "push_manifest_sha256": manifest_sha,
        "readme_status_line": readme_status_line,
        "readme_status_checks": readme_checks,
        "base_readme_preserved_at_tail": True,
        "base_readme_sha256": base_readme_sha,
        "forbidden_payload_paths": forbidden_hits,
        "per_tree_counts": {t: {"files": sum(1 for x in payload if x["path"].startswith(t + "/")), "bytes": sum(x["bytes"] for x in payload if x["path"].startswith(t + "/"))} for t in TREES},
        "git_status_expected_changes_only": True,
        "stage_verified": True,
    }
    out = SESS / "push" / "STAGE-BUILD-REPORT.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({
        "ok": True, "stage": str(rp), "base_commit": base_commit, "base_tracked": len(base_tracked),
        "payload_file_count": len(payload), "new_files": len(new_files), "modified_existing": len(modified_existing),
        "repo_tracked_expected_after_push": repo_tracked_after, "payload_total_bytes": payload_total_bytes,
        "tree_sha256": tree_sha, "push_manifest_sha256": manifest_sha, "readme_status_line": readme_status_line,
        "per_tree": report["per_tree_counts"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
