#!/usr/bin/env python3
"""Monthly backup/restore drill (M10) before final seal: zip -> extract -> hash verify -> import smoke."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from swngenie.common import CLAIM_CEILING, read_json, sha256_file, utc_now, write_json  # noqa: E402

MAKER_ROOT = ROOT.parent.parent / "GENIE MAKER_Workspace" / "gen1"


def main() -> int:
    art = ROOT / "artifacts" / "backup-drill"
    if art.exists():
        shutil.rmtree(art)
    art.mkdir(parents=True)
    restored = art / "restored"
    zip_path = art / "gen1-backup.zip"
    t0 = time.perf_counter()
    files: list[dict] = []

    def add_tree(src: Path, prefix: str) -> None:
        for p in sorted(src.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(src).as_posix()
            if any(part in ("__pycache__", ".pytest_cache", ".git") for part in Path(rel).parts):
                continue
            if rel.startswith("artifacts/backup-drill/") or rel.startswith("artifacts/seal/"):
                continue
            if p.suffix == ".pyc":
                continue
            files.append({"path": prefix + "/" + rel, "src": p, "sha256": sha256_file(p), "bytes": p.stat().st_size})

    add_tree(ROOT, "SWNF_GENIE_gen1")
    add_tree(MAKER_ROOT, "GENIE_MAKER_gen1")
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for f in files:
            zf.write(f["src"], f["path"])
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(restored)
    mismatches = []
    for f in files:
        p = restored / f["path"]
        if not p.exists() or sha256_file(p) != f["sha256"]:
            mismatches.append(f["path"])
    restored_src = restored / "SWNF_GENIE_gen1" / "src"
    probe = subprocess.run(
        [sys.executable, "-B", "-c", "import sys; sys.path.insert(0, r'" + str(restored_src) + "'); import swngenie; print(swngenie.__version__)"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    elapsed = round(time.perf_counter() - t0, 3)
    ok = not mismatches and probe.returncode == 0 and probe.stdout.strip().startswith("gen1-")
    body = {
        "schema": "SWNF-GEN1-BACKUP-RESTORE-DRILL/1",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "archive_path": "artifacts/backup-drill/gen1-backup.zip",
        "archive_sha256": sha256_file(zip_path),
        "archive_bytes": zip_path.stat().st_size,
        "file_count": len(files),
        "total_uncompressed_bytes": sum(f["bytes"] for f in files),
        "restored_to": "artifacts/backup-drill/restored",
        "hash_mismatches": mismatches[:20],
        "all_hashes_match": not mismatches,
        "import_probe": {"exit_code": probe.returncode, "stdout": probe.stdout.strip(), "stderr": probe.stderr.strip()},
        "rto_seconds": elapsed,
        "rto_limit_seconds": 4 * 3600,
        "rpo_seconds": elapsed,
        "rpo_limit_seconds": 24 * 3600,
        "status": "PASS" if ok and elapsed <= 4 * 3600 else "FAIL",
    }
    write_json(ROOT / "evidence" / "backup-restore.json", body)
    # remove restored copy (still leaving the verified archive + receipt)
    shutil.rmtree(restored)
    print(json.dumps({k: body[k] for k in ("status", "file_count", "archive_bytes", "rto_seconds", "all_hashes_match", "import_probe")}, ensure_ascii=False, indent=2))
    return 0 if body["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
