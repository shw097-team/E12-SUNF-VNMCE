#!/usr/bin/env python3
"""Seal the amendment room body (excluding seal/) and run an isolated restore readback."""
from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOM = Path(__file__).resolve().parents[1]
SEAL = ROOM / "seal"
MANIFEST = SEAL / "SEAL-MANIFEST.json"
RESTORE_DIR = SEAL / "restore-drill"
SHARED = ROOM.parent.parent / "SWNF_Workspace" / "SHARED-RECEIPT-ACCOUNT.jsonl"
PREFIX = ROOM / "preflight" / "SHARED-RECEIPT-PREFIX.bin"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def is_body_file(p: Path) -> bool:
    rel = p.relative_to(ROOM)
    if rel.parts and rel.parts[0] == "seal":
        return False
    if "__pycache__" in rel.parts or p.suffix == ".pyc" or p.suffix == ".tmp":
        return False
    return p.is_file()


def body_files() -> list[Path]:
    return sorted((p for p in ROOM.rglob("*") if is_body_file(p)), key=lambda p: p.relative_to(ROOM).as_posix())


def compute_manifest() -> dict:
    files = []
    for p in body_files():
        rel = p.relative_to(ROOM).as_posix()
        files.append({"path": rel, "bytes": p.stat().st_size, "sha256": sha_file(p)})
    lines = [f"{f['path']}\t{f['bytes']}\t{f['sha256']}" for f in files]
    tree = sha_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    return {
        "schema_version": 1,
        "kind": "E12_TRACK2_DUAL_PROMOTION_AMENDMENT_SEAL_MANIFEST",
        "created_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "manifest_scope": "all files under this amendment room except seal/ and caches; seal/ holds manifest/receipt/restore evidence only",
        "file_count": len(files),
        "total_bytes": sum(f["bytes"] for f in files),
        "tree_sha256": tree,
        "digest_formula": "sha256(utf8(join(sorted relpath<TAB>bytes<TAB>sha256 + newline)))",
        "files": files,
    }


def main() -> int:
    SEAL.mkdir(parents=True, exist_ok=True)
    manifest = compute_manifest()
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    manifest_sha = sha_file(MANIFEST)

    if RESTORE_DIR.exists():
        resolved = RESTORE_DIR.resolve()
        seal_resolved = SEAL.resolve()
        if seal_resolved not in resolved.parents:
            raise RuntimeError("RESTORE_DIR_OUTSIDE_SEAL")
        shutil.rmtree(RESTORE_DIR)
    RESTORE_DIR.mkdir(parents=True)
    missing, mismatch = [], []
    for f in manifest["files"]:
        src = ROOM / f["path"]
        dst = RESTORE_DIR / f["path"]
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not src.is_file():
            missing.append(f["path"])
            continue
        shutil.copyfile(src, dst)
        if dst.stat().st_size != f["bytes"] or sha_file(dst) != f["sha256"]:
            mismatch.append(f["path"])
    orig_mismatch = []
    for f in manifest["files"]:
        p = ROOM / f["path"]
        if not p.is_file() or p.stat().st_size != f["bytes"] or sha_file(p) != f["sha256"]:
            orig_mismatch.append(f["path"])
    restore_ok = not missing and not mismatch and not orig_mismatch
    restore = {
        "schema_version": 1,
        "kind": "E12_TRACK2_DUAL_PROMOTION_AMENDMENT_RESTORE_RERUN",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "restore_root": "seal/restore-drill",
        "manifest_path": "seal/SEAL-MANIFEST.json",
        "manifest_sha256": manifest_sha,
        "file_count": manifest["file_count"],
        "total_bytes": manifest["total_bytes"],
        "restored_file_count": manifest["file_count"] - len(missing),
        "missing": missing,
        "mismatches": mismatch,
        "original_body_mismatches_after_copy": orig_mismatch,
        "restore_ok": restore_ok,
        "command_failures": 0 if restore_ok else 1,
        "note": "Restore performed on an isolated copy under seal/; original body bytes were not rewritten.",
    }
    (SEAL / "RESTORE-RERUN.json").write_text(json.dumps(restore, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    rb_body_bad = [f["path"] for f in manifest["files"] if not (ROOM / f["path"]).is_file() or sha_file(ROOM / f["path"]) != f["sha256"]]
    rb_restore_bad = [f["path"] for f in manifest["files"] if not (RESTORE_DIR / f["path"]).is_file() or sha_file(RESTORE_DIR / f["path"]) != f["sha256"]]
    readback = {
        "schema_version": 1,
        "kind": "E12_TRACK2_DUAL_PROMOTION_AMENDMENT_SEAL_READBACK",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "manifest_sha256": manifest_sha,
        "tree_sha256": manifest["tree_sha256"],
        "file_count": manifest["file_count"],
        "total_bytes": manifest["total_bytes"],
        "current_body_mismatches": rb_body_bad,
        "restore_copy_mismatches": rb_restore_bad,
        "readback_ok": not rb_body_bad and not rb_restore_bad,
    }
    (SEAL / "READBACK.json").write_text(json.dumps(readback, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    receipt = {
        "schema_version": 1,
        "kind": "E12_TRACK2_DUAL_PROMOTION_AMENDMENT_SEAL_RECEIPT",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": "AMENDED_ACCEPTANCE_RECORDED",
        "seal_manifest_path": "seal/SEAL-MANIFEST.json",
        "seal_manifest_sha256": manifest_sha,
        "tree_sha256": manifest["tree_sha256"],
        "file_count": manifest["file_count"],
        "total_bytes": manifest["total_bytes"],
        "restore_ok": restore_ok,
        "readback_ok": readback["readback_ok"],
        "external_publication": False,
        "sealed_bytes_rewritten_by_restore": False,
        "status": "SEALED_READBACK_RESTORE_PASS" if restore_ok and readback["readback_ok"] else "SEAL_OR_RESTORE_FAILED",
    }
    (SEAL / "SEAL-RECEIPT.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    # Delivery readback: body exactness, extra body files, shared prefix, review/must-pass summary.
    manifest_paths = {f["path"] for f in manifest["files"]}
    current_paths = {p.relative_to(ROOM).as_posix() for p in body_files()}
    extra = sorted(current_paths - manifest_paths)
    shared_now = SHARED.read_bytes()
    prefix = PREFIX.read_bytes()
    review = json.loads((ROOM / "review" / "INDEPENDENT-SECOND-SEAT-REVIEW.json").read_text(encoding="utf-8"))
    must = json.loads((ROOM / "control" / "MUST-PASS-RESULTS.json").read_text(encoding="utf-8")) if (ROOM / "control" / "MUST-PASS-RESULTS.json").is_file() else {}
    delivery = {
        "schema_version": 1,
        "kind": "E12_TRACK2_DUAL_PROMOTION_AMENDMENT_DELIVERY_READBACK",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "seal_manifest_sha256": manifest_sha,
        "tree_sha256": manifest["tree_sha256"],
        "file_count": manifest["file_count"],
        "total_bytes": manifest["total_bytes"],
        "body_missing": [],
        "body_mismatches": rb_body_bad,
        "body_extra_not_in_manifest": extra,
        "restore_copy_mismatches": rb_restore_bad,
        "shared_receipt_prefix_unchanged": shared_now.startswith(prefix),
        "same_model_bounded_review": review.get("verdict"),
        "blocking_count": review.get("blocking_count"),
        "must_pass": f"{must.get('passed')}/{must.get('total')}" if must else "UNKNOWN",
        "seal_receipt_status": receipt["status"],
        "readback_ok": readback["readback_ok"],
        "delivery_readback_ok": not rb_body_bad and not extra and shared_now.startswith(prefix) and restore_ok and readback["readback_ok"],
        "note": "Final body sealed after all docs; seal/ excluded from body manifest. Readback written under seal/ post-seal and not part of body.",
    }
    (SEAL / "DELIVERY-READBACK.json").write_text(json.dumps(delivery, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"ok": restore_ok and readback["readback_ok"] and delivery["delivery_readback_ok"], "files": manifest["file_count"], "bytes": manifest["total_bytes"], "manifest_sha256": manifest_sha, "tree_sha256": manifest["tree_sha256"]}, ensure_ascii=False))
    return 0 if restore_ok and readback["readback_ok"] and delivery["delivery_readback_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
