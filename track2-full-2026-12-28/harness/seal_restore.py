#!/usr/bin/env python3
"""Seal the full session by manifest, restore it to temp, and rerun read-only checks."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import (  # noqa: E402
    BP_ROOT,
    CLAIM_CEILING,
    E12_ROOT,
    PRIOR_TRACK2,
    SESSION_DIR,
    local_now,
    sha256_file,
    sha256_text,
    utc_now,
    write_json,
)

SEAL_DIR = SESSION_DIR / "seal"
MANIFEST_PATH = SEAL_DIR / "SEAL-MANIFEST.json"
RESTORE_PATH = SEAL_DIR / "RESTORE-RERUN.json"
RECEIPT_PATH = SEAL_DIR / "SEAL-RECEIPT.json"


def session_files() -> list[Path]:
    out = []
    for p in SESSION_DIR.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(SESSION_DIR).as_posix()
        parts = rel.split("/")
        if parts[0] == "seal" or "__pycache__" in parts or p.suffix == ".pyc":
            continue
        out.append(p)
    return sorted(out, key=lambda p: p.relative_to(SESSION_DIR).as_posix())


def build_manifest() -> tuple[dict, str]:
    entries = []
    tree = hashlib.sha256()
    total = 0
    for p in session_files():
        rel = p.relative_to(SESSION_DIR).as_posix()
        b = p.stat().st_size
        h = sha256_file(p)
        entries.append({"path": rel, "bytes": b, "sha256": h})
        tree.update((rel + "\0" + h + "\0" + str(b) + "\n").encode("utf-8"))
        total += b
    doc = {
        "schema_version": 1,
        "kind": "E12_TRACK2_V2_SEAL_MANIFEST",
        "created_at_utc": utc_now(),
        "created_at_local": local_now(),
        "claim_ceiling": CLAIM_CEILING,
        "session_dir_name": SESSION_DIR.name,
        "manifest_scope": "all files under the session directory except seal/ (which holds this manifest, its receipt and restore evidence); no symlinks required",
        "file_count": len(entries),
        "total_bytes": total,
        "tree_sha256": tree.hexdigest(),
        "files": entries,
    }
    write_json(MANIFEST_PATH, doc)
    return doc, sha256_file(MANIFEST_PATH)


def verify_against_manifest(manifest: dict, root: Path) -> dict:
    mismatches = []
    missing = []
    for e in manifest["files"]:
        p = root / e["path"]
        if not p.is_file():
            missing.append(e["path"])
        elif p.stat().st_size != e["bytes"] or sha256_file(p) != e["sha256"]:
            mismatches.append(e["path"])
    return {"ok": not missing and not mismatches, "missing": missing, "mismatches": mismatches}


def run(cmd: list[str], cwd: Path, env: dict[str, str], timeout: int = 300) -> dict:
    t0 = time.time()
    p = subprocess.run(cmd, cwd=str(cwd), env=env, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    return {
        "args": ["<PY>" if c == sys.executable else c for c in cmd],
        "exit": p.returncode,
        "elapsed_s": round(time.time() - t0, 3),
        "stdout_tail": p.stdout[-3000:],
        "stderr_tail": p.stderr[-1500:],
    }


def main() -> int:
    SEAL_DIR.mkdir(parents=True, exist_ok=True)
    manifest, manifest_sha = build_manifest()
    immediate = verify_against_manifest(manifest, SESSION_DIR)
    if not immediate["ok"]:
        print(json.dumps({"ok": False, "stage": "post_manifest_verify", **immediate}, ensure_ascii=False, indent=2))
        return 1

    temp_root = Path(tempfile.mkdtemp(prefix="e12_t2_restore_"))
    bp = temp_root / SESSION_DIR.parent.name
    restored_session = bp / SESSION_DIR.name
    restored_prior = bp / PRIOR_TRACK2.name
    restored_ambp_audit = bp / "ambp-full-reaudit-2026-12-26"
    restore: dict = {
        "schema_version": 1,
        "kind": "E12_TRACK2_V2_RESTORE_RERUN",
        "started_at_utc": utc_now(),
        "started_at_local": local_now(),
        "claim_ceiling": CLAIM_CEILING,
        "manifest_sha256": manifest_sha,
        "manifest_tree_sha256": manifest["tree_sha256"],
        "temp_root_label": "<TEMP_SEAL_RESTORE>",
        "restore_method": "copy each manifest-listed file from original session into fresh temp session root, copy read-only source/ and prior track2 directory into the expected parent layout, verify every file SHA-256 against manifest, then rerun CLI and unit tests from restored copy",
    }
    try:
        for e in manifest["files"]:
            src = SESSION_DIR / e["path"]
            dst = restored_session / e["path"]
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
        shutil.copytree(E12_ROOT / "source", temp_root / "source", copy_function=shutil.copyfile)
        shutil.copytree(PRIOR_TRACK2, restored_prior, copy_function=shutil.copyfile)
        if (BP_ROOT / "ambp-full-reaudit-2026-12-26").is_dir():
            shutil.copytree(BP_ROOT / "ambp-full-reaudit-2026-12-26", restored_ambp_audit, copy_function=shutil.copyfile)
        restore["restored_file_count"] = len(manifest["files"])
        restore["restored_session_bytes"] = manifest["total_bytes"]
        restore["restored_aux_inputs"] = [
            "source/ (read-only copy)",
            "track2-e12-decode-2026-12-28/ (read-only copy)",
            "ambp-full-reaudit-2026-12-26/ (read-only reference copy for SUNF AMBP provenance hash)",
        ]
        verify = verify_against_manifest(manifest, restored_session)
        restore["restored_copy_manifest_check"] = verify
        env = dict(os.environ)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["PYTHONUTF8"] = "1"
        env["PYTHONPATH"] = str(restored_session)
        cmds = [
            [sys.executable, "-B", "scaffold/cli.py", "version"],
            [sys.executable, "-B", "scaffold/cli.py", "verify-supply", "--manifest", "supply-v2/SUPPLY-MANIFEST.json"],
            [sys.executable, "-B", "scaffold/cli.py", "verify-ledger"],
            [sys.executable, "-B", "scaffold/cli.py", "verify-value-field"],
            [sys.executable, "-B", "-m", "unittest", "discover", "-s", "harness/tests", "-p", "test_*.py", "-q"],
        ]
        results = [run(c, restored_session, env) for c in cmds]
        restore["commands"] = results
        restore["all_commands_exit_zero"] = all(r["exit"] == 0 for r in results)
        restore["restored_copy_manifest_check_ok"] = verify["ok"]
        restore["ok"] = bool(verify["ok"] and restore["all_commands_exit_zero"])
    finally:
        try:
            shutil.rmtree(temp_root)
        except Exception:
            pass
    restore["temp_cleaned"] = not temp_root.exists()
    restore["finished_at_utc"] = utc_now()
    restore["finished_at_local"] = local_now()

    original_after = verify_against_manifest(manifest, SESSION_DIR)
    restore["original_session_unchanged_after_restore"] = original_after["ok"]
    write_json(RESTORE_PATH, restore)
    restore_sha = sha256_file(RESTORE_PATH)

    receipt = {
        "schema_version": 1,
        "kind": "E12_TRACK2_V2_SEAL_RECEIPT",
        "sealed_at_utc": utc_now(),
        "sealed_at_local": local_now(),
        "claim_ceiling": CLAIM_CEILING,
        "manifest_path": "seal/SEAL-MANIFEST.json",
        "manifest_sha256": manifest_sha,
        "manifest_tree_sha256": manifest["tree_sha256"],
        "file_count": manifest["file_count"],
        "total_bytes": manifest["total_bytes"],
        "seal_scope_note": "seal/ is deliberately outside SEAL-MANIFEST.json so the manifest can seal HANDOFF/EXIT-GATE/CLOSEOUT without self-reference; this receipt and RESTORE-RERUN bind the manifest digest.",
        "restore_rerun": {
            "path": "seal/RESTORE-RERUN.json",
            "sha256": restore_sha,
            "ok": restore.get("ok"),
            "all_commands_exit_zero": restore.get("all_commands_exit_zero"),
            "restored_copy_manifest_check_ok": restore.get("restored_copy_manifest_check_ok"),
            "temp_cleaned": restore.get("temp_cleaned"),
        },
        "original_session_unchanged_after_restore": restore["original_session_unchanged_after_restore"],
        "seal_ok": bool(restore.get("ok") and restore["original_session_unchanged_after_restore"]),
        "host_authenticity_verified": False,
        "formal_qualification": False,
        "production_release": False,
        "owner_acceptance": "PENDING_OWNER",
    }
    write_json(RECEIPT_PATH, receipt)
    out = {
        "ok": receipt["seal_ok"],
        "manifest_sha256": manifest_sha,
        "manifest_tree_sha256": manifest["tree_sha256"],
        "file_count": manifest["file_count"],
        "total_bytes": manifest["total_bytes"],
        "restore_ok": restore.get("ok"),
        "restore_sha256": restore_sha,
        "receipt_sha256": sha256_file(RECEIPT_PATH),
        "commands_exit": {r["args"][-2] + ":" + str(r["args"][-1]): r["exit"] for r in restore.get("commands", [])},
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if receipt["seal_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
