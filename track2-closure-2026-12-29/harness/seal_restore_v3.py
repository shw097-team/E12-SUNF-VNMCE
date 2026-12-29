#!/usr/bin/env python3
"""Seal closure session, restore to fresh temp layout, rerun checks/tests, verify archive read-only."""
from __future__ import annotations

import argparse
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

from scaffold.common import CLAIM_CEILING, OWNER_ACCEPTANCE, SESSION_DIR, load_json, local_now, utc_now, write_json

SEAL = SESSION_DIR / "seal"
BP_ROOT = SESSION_DIR.parent
E12_ROOT = BP_ROOT.parent
ARCHIVE_ROOT = BP_ROOT / "track2-full-2026-12-28"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def clean_pycache() -> int:
    removed = 0
    root = SESSION_DIR.resolve()
    for p in sorted(root.rglob("__pycache__"), reverse=True):
        rp = p.resolve()
        if not str(rp).startswith(str(root) + os.sep):
            raise RuntimeError("UNSAFE_PYCACHE_PATH")
        shutil.rmtree(rp)
        removed += 1
    for p in root.rglob("*.pyc"):
        rp = p.resolve()
        if not str(rp).startswith(str(root) + os.sep):
            raise RuntimeError("UNSAFE_PYC_PATH")
        p.unlink()
        removed += 1
    return removed


def verify_source_archive() -> dict:
    pre = load_json(SESSION_DIR / "preflight" / "ARCHIVE-HASH-VERIFICATION.json")
    manifest_path = ARCHIVE_ROOT / "seal" / "SEAL-MANIFEST.json"
    manifest = load_json(manifest_path)
    mismatches = []
    missing = []
    total = 0
    h = hashlib.sha256()
    for x in manifest["files"]:
        p = ARCHIVE_ROOT / x["path"]
        if not p.is_file():
            missing.append(x["path"])
            continue
        data = p.read_bytes()
        total += len(data)
        sha = hashlib.sha256(data).hexdigest()
        if len(data) != x["bytes"] or sha != x["sha256"]:
            mismatches.append(x["path"])
        h.update((x["path"] + "\x00" + sha + "\x00" + str(len(data)) + "\n").encode("utf-8"))
    tree = h.hexdigest()
    manifest_sha = sha256_file(manifest_path)
    ok = (not missing and not mismatches and manifest_sha == pre.get("manifest_sha256") and tree == pre.get("tree_sha256_expected") and len(manifest["files"]) == pre.get("file_count_expected") and total == pre.get("total_bytes_expected"))
    doc = {
        "schema_version": 1,
        "kind": "E12_TRACK2_CLOSURE_ARCHIVE_HASH_FINAL",
        "verified_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "source_archive": str(ARCHIVE_ROOT).replace("\\", "/"),
        "source_archive_mode": "READ_ONLY_NEVER_MODIFIED",
        "manifest_path": "seal/SEAL-MANIFEST.json",
        "manifest_sha256": manifest_sha,
        "manifest_sha256_expected": pre.get("manifest_sha256"),
        "manifest_sha_match": manifest_sha == pre.get("manifest_sha256"),
        "file_count_expected": pre.get("file_count_expected"),
        "file_count_actual": len(manifest["files"]),
        "total_bytes_expected": pre.get("total_bytes_expected"),
        "total_bytes_actual": total,
        "tree_sha256_computed": tree,
        "tree_sha256_expected": pre.get("tree_sha256_expected"),
        "tree_match": tree == pre.get("tree_sha256_expected"),
        "missing": missing,
        "mismatches": mismatches,
        "all_files_verified": ok,
        "preflight_unchanged": ok and pre.get("all_files_verified") is True,
        "note": "Final read-only recheck of the archived first-pass session; no writes to archive.",
    }
    write_json(SESSION_DIR / "preflight" / "ARCHIVE-HASH-FINAL.json", doc)
    return doc


def build_seal_manifest() -> dict:
    files = []
    total = 0
    for p in sorted(SESSION_DIR.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(SESSION_DIR).as_posix()
        if rel.startswith("seal/"):
            continue
        if "__pycache__" in rel or rel.endswith(".pyc"):
            continue
        b = p.stat().st_size
        total += b
        files.append({"path": rel, "bytes": b, "sha256": sha256_file(p)})
    h = hashlib.sha256()
    for x in files:
        h.update((x["path"] + "\x00" + x["sha256"] + "\x00" + str(x["bytes"]) + "\n").encode("utf-8"))
    manifest = {
        "schema_version": 1,
        "kind": "E12_TRACK2_V3_SEAL_MANIFEST",
        "created_at_utc": utc_now(),
        "created_at_local": local_now(),
        "claim_ceiling": CLAIM_CEILING,
        "session_dir_name": SESSION_DIR.name,
        "manifest_scope": "all files under the session directory except seal/ (manifest, receipt, restore rerun and shared-receipt append evidence); no symlinks required",
        "file_count": len(files),
        "total_bytes": total,
        "tree_sha256": h.hexdigest(),
        "files": files,
    }
    write_json(SEAL / "SEAL-MANIFEST.json", manifest)
    return manifest


def copy_tree(src: Path, dst: Path) -> None:
    if src.is_dir():
        shutil.copytree(src, dst, dirs_exist_ok=True)


def restore_and_run(manifest: dict, manifest_sha: str, phase: str) -> dict:
    started = utc_now()
    temp = Path(tempfile.mkdtemp(prefix="e12_t2_v3_restore_"))
    temp_label = "<TEMP_SEAL_RESTORE>"
    aux = []
    cmds = []
    check = {"ok": False, "missing": [], "mismatches": []}
    original_check = {"ok": False, "missing": [], "mismatches": [], "extra": []}
    cleanup_ok = False
    try:
        bp = temp / BP_ROOT.name
        sess = bp / SESSION_DIR.name
        sess.mkdir(parents=True, exist_ok=True)
        for x in manifest["files"]:
            dst = sess / x["path"]
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(SESSION_DIR / x["path"], dst)
        missing, mismatches = [], []
        for x in manifest["files"]:
            dst = sess / x["path"]
            if not dst.is_file():
                missing.append(x["path"])
                continue
            if dst.stat().st_size != x["bytes"] or sha256_file(dst) != x["sha256"]:
                mismatches.append(x["path"])
        check = {"ok": not missing and not mismatches, "missing": missing, "mismatches": mismatches}

        # Aux inputs expected by the restored layout (E12_ROOT = temp; BP_ROOT = temp/BP name).
        copy_tree(E12_ROOT / "source", temp / "source")
        aux.append("source/ (read-only copy)")
        copy_tree(BP_ROOT / "track2-e12-decode-2026-12-28", bp / "track2-e12-decode-2026-12-28")
        aux.append("track2-e12-decode-2026-12-28/ (read-only copy; clause library + v1 pins)")
        copy_tree(BP_ROOT / "track2-full-2026-12-28", bp / "track2-full-2026-12-28")
        aux.append("track2-full-2026-12-28/ (read-only archive copy for reference-path checks)")
        copy_tree(BP_ROOT / "ambp-full-reaudit-2026-12-26", bp / "ambp-full-reaudit-2026-12-26")
        aux.append("ambp-full-reaudit-2026-12-26/ (read-only SUNF AMBP provenance reference used by sunf_hmgf_overlap axis hash check)")
        t3src = E12_ROOT / "SWNF_Workspace" / "TRACK3-BASELINE-V1.1-2026-12-28"
        t3dst = temp / "SWNF_Workspace" / "TRACK3-BASELINE-V1.1-2026-12-28"
        copy_tree(t3src / "baseline-v1.1", t3dst / "baseline-v1.1")
        for rel in ("interfaces/TRACK2.md", "HANDOFF.md", "evidence/post-acceptance/OWNER-ACCEPTANCE-RECEIPT.json"):
            src = t3src / rel
            if src.is_file():
                dst = t3dst / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
        aux.append("SWNF_Workspace/TRACK3-BASELINE-V1.1-2026-12-28/ (baseline-v1.1 + interface + HANDOFF + Owner acceptance receipt, read-only copy)")

        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1"}
        run_cmds = [
            [sys.executable, "-B", "scaffold/cli.py", "version"],
            [sys.executable, "-B", "scaffold/cli.py", "verify-supply", "--manifest", "supply-v3/SUPPLY-MANIFEST.json"],
            [sys.executable, "-B", "scaffold/cli.py", "verify-ledger"],
            [sys.executable, "-B", "scaffold/cli.py", "verify-value-field"],
            [sys.executable, "-B", "-m", "unittest", "discover", "-s", "harness/tests", "-p", "test_*.py", "-q"],
        ]
        for args in run_cmds:
            t0 = time.time()
            proc = subprocess.run(args, cwd=str(sess), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
            cmds.append({
                "args": ["<PY>" if i == 0 else a for i, a in enumerate(args)],
                "exit": proc.returncode,
                "elapsed_s": round(time.time() - t0, 3),
                "stdout_tail": proc.stdout[-1500:],
                "stderr_tail": proc.stderr[-1500:],
            })
        # Original closure unchanged after restore rerun.
        om, ox, extra = [], [], []
        man_paths = {x["path"] for x in manifest["files"]}
        for x in manifest["files"]:
            p = SESSION_DIR / x["path"]
            if not p.is_file():
                om.append(x["path"])
            elif p.stat().st_size != x["bytes"] or sha256_file(p) != x["sha256"]:
                ox.append(x["path"])
        for p in SESSION_DIR.rglob("*"):
            if p.is_file():
                rel = p.relative_to(SESSION_DIR).as_posix()
                if not rel.startswith("seal/") and "__pycache__" not in rel and not rel.endswith(".pyc") and rel not in man_paths:
                    extra.append(rel)
        original_check = {"ok": not om and not ox and not extra, "missing": om, "mismatches": ox, "extra": extra}
    finally:
        rp = temp.resolve()
        tmp_base = Path(tempfile.gettempdir()).resolve()
        if str(rp).startswith(str(tmp_base) + os.sep) and rp.name.startswith("e12_t2_v3_restore_"):
            shutil.rmtree(rp, ignore_errors=True)
            cleanup_ok = not rp.exists()
    ok = bool(check["ok"] and original_check["ok"] and cleanup_ok and len(cmds) == 5 and all(c["exit"] == 0 for c in cmds))
    doc = {
        "schema_version": 1,
        "kind": "E12_TRACK2_V3_RESTORE_RERUN",
        "phase": phase,
        "started_at_utc": started,
        "finished_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "ok": ok,
        "manifest_sha256": manifest_sha,
        "manifest_tree_sha256": manifest["tree_sha256"],
        "temp_root_label": temp_label,
        "restore_method": "copy each manifest-listed file into a fresh temp layout; copy read-only source/, prior decode/archive, and Track3 baseline-v1.1 auxiliary inputs into expected parent layout; verify every restored file hash; rerun CLI + unit tests from restored copy; verify original closure unchanged; remove temp.",
        "restored_file_count": len(manifest["files"]),
        "restored_session_bytes": manifest["total_bytes"],
        "restored_aux_inputs": aux,
        "restored_copy_manifest_check": check,
        "commands": cmds,
        "original_after_restore_check": original_check,
        "temp_cleanup_ok": cleanup_ok,
        "all_commands_exit_zero": len(cmds) == 5 and all(c["exit"] == 0 for c in cmds),
    }
    write_json(SEAL / "RESTORE-RERUN.json", doc)
    return doc


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["interim", "final"], default="interim")
    args = ap.parse_args()
    SEAL.mkdir(parents=True, exist_ok=True)
    removed = clean_pycache()
    arch = verify_source_archive()
    if not arch.get("all_files_verified"):
        write_json(SEAL / "SEAL-RECEIPT.json", {"schema_version": 1, "kind": "E12_TRACK2_V3_SEAL_RECEIPT", "generated_at_utc": utc_now(), "claim_ceiling": CLAIM_CEILING, "phase": args.phase, "restore_ok": False, "error": "ARCHIVE_FINAL_VERIFY_FAILED", "archive_final": arch})
        print(json.dumps({"ok": False, "error": "ARCHIVE_FINAL_VERIFY_FAILED"}))
        return 1
    manifest = build_seal_manifest()
    manifest_sha = sha256_file(SEAL / "SEAL-MANIFEST.json")
    restore = restore_and_run(manifest, manifest_sha, args.phase)
    secret_path = SEAL / "SECRET-SCAN.json"
    secret_clean = load_json(secret_path).get("clean") if secret_path.is_file() else None
    receipt = {
        "schema_version": 1,
        "kind": "E12_TRACK2_V3_SEAL_RECEIPT",
        "generated_at_utc": utc_now(),
        "phase": args.phase,
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": OWNER_ACCEPTANCE,
        "seal_manifest_path": "seal/SEAL-MANIFEST.json",
        "seal_manifest_sha256": manifest_sha,
        "seal_manifest_tree_sha256": manifest["tree_sha256"],
        "sealed_file_count": manifest["file_count"],
        "sealed_total_bytes": manifest["total_bytes"],
        "restore_rerun_ok": restore["ok"],
        "restore_ok": restore["ok"],
        "restore_rerun_ref": "seal/RESTORE-RERUN.json",
        "restore_commands_all_exit_zero": restore["all_commands_exit_zero"],
        "original_unchanged_after_restore": restore["original_after_restore_check"]["ok"],
        "archive_final_all_files_verified": arch["all_files_verified"],
        "secret_scan_clean": secret_clean,
        "pycache_removed_before_seal": removed,
        "status": "SEALED_AND_RESTORE_VERIFIED" if restore["ok"] else "SEAL_RESTORE_FAILED",
        "boundary": "Seal covers closure session only; archive/source/Track1/Track3 body untouched. Seal receipt/manifest live under seal/ and are excluded from the manifest by design.",
    }
    write_json(SEAL / "SEAL-RECEIPT.json", receipt)
    print(json.dumps({
        "ok": restore["ok"],
        "phase": args.phase,
        "manifest_sha256": manifest_sha,
        "tree_sha256": manifest["tree_sha256"],
        "file_count": manifest["file_count"],
        "total_bytes": manifest["total_bytes"],
        "restore_ok": restore["ok"],
        "commands_exit": [c["exit"] for c in restore["commands"]],
        "original_unchanged": restore["original_after_restore_check"]["ok"],
        "temp_cleanup_ok": restore["temp_cleanup_ok"],
        "archive_final_verified": arch["all_files_verified"],
    }, ensure_ascii=False, indent=2))
    return 0 if restore["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
