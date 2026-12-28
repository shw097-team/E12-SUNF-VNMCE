#!/usr/bin/env python3
"""Local seal -> push to local bare remote -> readback -> restore drill + P1 delta.

No external network / no external publish. Git remote is a local bare repo.
"""

from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from swngenie.common import (  # noqa: E402
    CLAIM_CEILING,
    canonical_json,
    read_json,
    sha256_bytes,
    sha256_file,
    sha256_text,
    tree_manifest,
    utc_now,
    write_json,
)
AES_WS = Path(r"C:\Projects\Agent_Workspace\AES_Workspace")
AES_REPO = AES_WS / "AES"
P1_DIR = AES_WS / "construction" / "AES-P1-UPGRADE-2026-12-28-01"
FLEET_DIR = AES_WS / "fleet"
MAKER_ROOT = ROOT.parent.parent / "GENIE MAKER_Workspace" / "gen1"
PLUGINS = Path(r"C:\Users\user\.codex\plugins\cache\aes-fullstack-v112-20261226")


def force_rmtree(path: Path) -> None:
    def onexc(func, p, exc):
        try:
            os.chmod(p, stat.S_IWRITE)
        except Exception:
            pass
        func(p)

    shutil.rmtree(path, onexc=onexc)


def git(args: list[str], cwd: Path) -> dict[str, Any]:
    p = subprocess.run(
        ["git", "-c", "safe.directory=*", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return {"args": args, "cwd": str(cwd), "exit_code": p.returncode, "stdout": p.stdout, "stderr": p.stderr}


def safe_tree(root: Path) -> dict[str, Any]:
    if not root.exists():
        return {"root": str(root), "exists": False, "tree_digest": None, "file_count": 0}
    m = tree_manifest(root, exclude_dir_names=("__pycache__",))
    files = [f for f in m["files"] if not f["path"].endswith(".pyc")]
    return {
        "root": str(root),
        "exists": True,
        "tree_digest": "sha256:" + sha256_text(
            canonical_json([{"path": f["path"], "sha256": f["sha256"]} for f in files])
        ),
        "file_count": len(files),
        "total_bytes": sum(f["bytes"] for f in files),
    }


def installed_aes_fingerprint() -> dict[str, Any]:
    root = PLUGINS / "aes" / "1.1.2"
    files = [
        p
        for p in sorted(root.rglob("*"))
        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"
    ]
    rel_hashes = [(p.relative_to(root).as_posix(), sha256_file(p)) for p in files]
    m = {rel: sha for rel, sha in rel_hashes}
    return {
        "root": str(root),
        "file_count": len(files),
        "fingerprint_sha256": sha256_bytes(
            ("\n".join(f"{sha}  {rel}" for rel, sha in rel_hashes) + "\n").encode("utf-8")
        ),
        "canonical_tree_sha256": sha256_text(canonical_json(m)),
    }


def snapshot_p1() -> dict[str, Any]:
    return {
        "captured_at_utc": utc_now(),
        "trees": {
            "p1_construction": safe_tree(P1_DIR),
            "fleet": safe_tree(FLEET_DIR),
            "aes_src": safe_tree(AES_REPO / "src"),
            "aes_tests": safe_tree(AES_REPO / "tests"),
            "aes_ambp": safe_tree(AES_REPO / "AMBP"),
        },
        "p1_adapter_pins": {
            "path": str(FLEET_DIR / "seat2-claude-code" / "aes-adapter" / "pins.json"),
            "exists": (FLEET_DIR / "seat2-claude-code" / "aes-adapter" / "pins.json").exists(),
            "sha256": sha256_file(FLEET_DIR / "seat2-claude-code" / "aes-adapter" / "pins.json")
            if (FLEET_DIR / "seat2-claude-code" / "aes-adapter" / "pins.json").exists()
            else None,
        },
        "installed_aes": installed_aes_fingerprint(),
    }


def stage_delivery(staging: Path) -> dict[str, Any]:
    if staging.exists():
        force_rmtree(staging)
    staging.mkdir(parents=True)
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache", ".git")

    def copy_tree(src: Path, dst: Path, extra_ignore: tuple[str, ...] = ()) -> None:
        def ign(dirpath: str, names: list[str]) -> set[str]:
            out = set(ignore(dirpath, names))
            rel = Path(dirpath).resolve().relative_to(src.resolve()) if Path(dirpath).resolve() != src.resolve() else Path(".")
            if rel.as_posix() == ".":
                out.update(extra_ignore)
                if src.resolve() == ROOT.resolve():
                    out.add("EXIT-REPORT.md")
            if src.resolve() == ROOT.resolve() and rel.as_posix() == "artifacts":
                out.update({"seal", "github-publish"})
            if src.resolve() == ROOT.resolve() and rel.as_posix() == "evidence":
                out.add("seal")
            return out

        shutil.copytree(src, dst, ignore=ign)

    copy_tree(ROOT, staging / "SWNF_GENIE_gen1")
    copy_tree(MAKER_ROOT, staging / "GENIE_MAKER_gen1")
    (staging / ".gitattributes").write_text("* -text\n", encoding="utf-8", newline="\n")
    # deterministic manifest
    files = []
    for p in sorted(staging.rglob("*")):
        if p.is_file():
            files.append({
                "path": p.relative_to(staging).as_posix(),
                "bytes": p.stat().st_size,
                "sha256": sha256_file(p),
            })
    manifest = {
        "schema": "SWNF-GEN1-SEAL-MANIFEST/1",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "file_count": len(files),
        "total_bytes": sum(f["bytes"] for f in files),
        "files": files,
        "manifest_digest": "sha256:" + sha256_text(
            canonical_json([{"path": f["path"], "bytes": f["bytes"], "sha256": f["sha256"]} for f in files])
        ),
    }
    write_json(staging / "SEAL-MANIFEST.json", manifest)
    return manifest


def main() -> int:
    seal_dir = ROOT / "artifacts" / "seal"
    if seal_dir.exists():
        force_rmtree(seal_dir)
    seal_dir.mkdir(parents=True)
    staging = seal_dir / "staging"
    pre = read_json(ROOT / "evidence" / "preflight.json")
    p1_before = read_json(ROOT / "evidence" / "p1-before.json")
    p1_at_exit = snapshot_p1()
    write_json(ROOT / "evidence" / "p1-exit-snapshot.json", p1_at_exit)
    # delta revalidation at exit (against start snapshot and installed pin)
    delta = {
        "schema": "SWNF-GEN1-P1-DELTA/1",
        "generated_at_utc": utc_now(),
        "scope": "one exit-time delta revalidation; do not chase a moving target",
        "pinned_installed_aes": pre["installed_aes"]["fingerprint"],
        "exit_installed_aes": p1_at_exit["installed_aes"],
        "installed_aes_pin_unchanged": pre["installed_aes"]["fingerprint"]["fingerprint_sha256"]
        == p1_at_exit["installed_aes"]["fingerprint_sha256"]
        and pre["installed_aes"]["fingerprint"]["file_count"] == p1_at_exit["installed_aes"]["file_count"],
        "start_trees": p1_before.get("trees"),
        "exit_trees": p1_at_exit["trees"],
        "changed_trees": [],
        "start_git_status_sha256": p1_before.get("git_status_sha256"),
        "note": "AES_Workspace is owned by P1; Gen1 does not write it. Changes are recorded as delta, not errors.",
    }
    for k, v in p1_at_exit["trees"].items():
        old = (p1_before.get("trees") or {}).get(k, {})
        if old.get("tree_digest") != v.get("tree_digest"):
            delta["changed_trees"].append({"tree": k, "before": old.get("tree_digest"), "after": v.get("tree_digest")})
    delta["status"] = "PIN_OK_DELTA_RECORDED" if delta["installed_aes_pin_unchanged"] else "PIN_DRIFT_STOP_RCA"
    write_json(ROOT / "evidence" / "p1-delta.json", delta)
    if not delta["installed_aes_pin_unchanged"]:
        print(json.dumps({"status": "PIN_DRIFT_STOP_RCA", "p1_delta": delta}, ensure_ascii=False, indent=2))
        return 1

    t0 = time.perf_counter()
    manifest = stage_delivery(staging)
    # git init + commit
    init = git(["init", "-q", "-b", "main"], staging)
    git(["config", "core.autocrlf", "false"], staging)
    git(["config", "core.eol", "lf"], staging)
    git(["config", "core.safecrlf", "false"], staging)
    add = git(["add", "-A"], staging)
    commit = git(
        ["-c", "user.name=SWNF Gen1 Builder", "-c", "user.email=gen1@local.invalid", "commit", "-q", "-m", "Seal Gen1 private-standard convergence delivery"],
        staging,
    )
    tag = git(
        ["-c", "user.name=SWNF Gen1 Builder", "-c", "user.email=gen1@local.invalid", "tag", "-a", "gen1-private-20261228", "-m", "Gen1 private-standard convergence delivery (TEST_ENV_ONLY)"],
        staging,
    )
    commit_hash = git(["rev-parse", "HEAD"], staging)["stdout"].strip()
    tree_hash = git(["rev-parse", "HEAD^{tree}"], staging)["stdout"].strip()
    tag_obj = git(["rev-parse", "gen1-private-20261228"], staging)["stdout"].strip()
    tag_target = git(["rev-parse", "gen1-private-20261228^{}"], staging)["stdout"].strip()
    remote = seal_dir / "remote.git"
    remote_init = git(["init", "-q", "--bare", str(remote)], seal_dir)
    remote_add = git(["remote", "add", "origin", str(remote)], staging)
    push = git(["push", "-q", "origin", "main", "--tags"], staging)
    ls_remote = git(["ls-remote", "--heads", "--tags", "origin"], staging)

    # readback clone
    readback = seal_dir / "readback"
    clone_rb = subprocess.run(
        ["git", "-c", "safe.directory=*", "-c", "core.autocrlf=false", "-c", "core.eol=lf", "clone", "-q", "--branch", "gen1-private-20261228", str(remote), str(readback)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    rb_head = git(["rev-parse", "HEAD"], readback)["stdout"].strip()
    rb_tree = git(["rev-parse", "HEAD^{tree}"], readback)["stdout"].strip()
    rb_manifest_mismatches = []
    for f in manifest["files"]:
        p = readback / f["path"]
        if not p.exists() or sha256_file(p) != f["sha256"]:
            rb_manifest_mismatches.append(f["path"])
    readback_ok = clone_rb.returncode == 0 and rb_head == commit_hash and rb_tree == tree_hash and not rb_manifest_mismatches

    # restore drill from bare remote into separate temp dir
    restore = seal_dir / "restore-drill"
    t_restore0 = time.perf_counter()
    clone_rs = subprocess.run(
        ["git", "-c", "safe.directory=*", "-c", "core.autocrlf=false", "-c", "core.eol=lf", "clone", "-q", "--branch", "gen1-private-20261228", str(remote), str(restore)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    restore_ok = clone_rs.returncode == 0
    restore_checked = []
    for f in manifest["files"]:
        if f["path"].endswith((".py", ".json", ".tsv", ".md")) and len(restore_checked) < 40:
            p = restore / f["path"]
            ok = p.exists() and sha256_file(p) == f["sha256"]
            restore_checked.append({"path": f["path"], "sha256": f["sha256"], "verified": ok})
            if not ok:
                restore_ok = False
    # import smoke from restored copy
    restored_src = restore / "SWNF_GENIE_gen1" / "src"
    import_probe = subprocess.run(
        [sys.executable, "-B", "-c", "import sys; sys.path.insert(0, r'" + str(restored_src) + "'); import swngenie; print(swngenie.__version__)"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    restore_ok = restore_ok and import_probe.returncode == 0 and import_probe.stdout.strip().startswith("gen1-")
    restore_secs = round(time.perf_counter() - t_restore0, 3)
    seal_secs = round(time.perf_counter() - t0, 3)

    receipt = {
        "schema": "SWNF-GEN1-SEAL-RECEIPT/1",
        "generated_at_utc": utc_now(),
        "label": "Gen1 私人標準收斂交付",
        "claim_ceiling": CLAIM_CEILING,
        "host_authenticity_verified": False,
        "manifest": {
            "path": "artifacts/seal/staging/SEAL-MANIFEST.json",
            "file_count": manifest["file_count"],
            "total_bytes": manifest["total_bytes"],
            "manifest_digest": manifest["manifest_digest"],
            "manifest_sha256": sha256_file(staging / "SEAL-MANIFEST.json"),
        },
        "git": {
            "local_remote_only": True,
            "external_publish": False,
            "commit": commit_hash,
            "tree": tree_hash,
            "tag": "gen1-private-20261228",
            "tag_object": tag_obj,
            "tag_target": tag_target,
            "remote": str(remote),
            "ls_remote_stdout": ls_remote["stdout"],
            "push_exit_code": push["exit_code"],
        },
        "readback": {
            "clone_exit_code": clone_rb.returncode,
            "head": rb_head,
            "tree": rb_tree,
            "manifest_mismatches": rb_manifest_mismatches[:20],
            "ok": readback_ok,
        },
        "restore_drill": {
            "clone_exit_code": clone_rs.returncode,
            "checked_files": len(restore_checked),
            "all_checked_hashes_ok": all(x["verified"] for x in restore_checked),
            "import_probe_exit": import_probe.returncode,
            "import_probe_stdout": import_probe.stdout.strip(),
            "rto_seconds": restore_secs,
            "rto_limit_seconds": 4 * 3600,
            "rpo_seconds": seal_secs,
            "rpo_limit_seconds": 24 * 3600,
            "ok": restore_ok and restore_secs <= 4 * 3600 and seal_secs <= 24 * 3600,
        },
        "p1_delta": {
            "path": "evidence/p1-delta.json",
            "sha256": sha256_file(ROOT / "evidence" / "p1-delta.json"),
            "status": delta["status"],
            "installed_aes_pin_unchanged": delta["installed_aes_pin_unchanged"],
            "changed_trees": delta["changed_trees"],
        },
        "ok": readback_ok
        and restore_ok
        and push["exit_code"] == 0
        and delta["installed_aes_pin_unchanged"],
        "errors": [],
    }
    write_json(ROOT / "evidence" / "seal" / "SEAL-RECEIPT.json", receipt)
    write_json(ROOT / "evidence" / "seal" / "readback-verified.json", {"manifest_mismatches": rb_manifest_mismatches, "ok": readback_ok, "head": rb_head, "tree": rb_tree})
    write_json(ROOT / "evidence" / "seal" / "restore-drill.json", receipt["restore_drill"])
    print(json.dumps({
        "ok": receipt["ok"],
        "manifest_digest": manifest["manifest_digest"],
        "manifest_sha256": receipt["manifest"]["manifest_sha256"],
        "commit": commit_hash,
        "tree": tree_hash,
        "tag": "gen1-private-20261228",
        "readback_ok": readback_ok,
        "restore_ok": receipt["restore_drill"]["ok"],
        "p1_delta": delta["status"],
        "changed_trees": [x["tree"] for x in delta["changed_trees"]],
    }, ensure_ascii=False, indent=2))
    return 0 if receipt["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
