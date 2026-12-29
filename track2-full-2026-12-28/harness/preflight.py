#!/usr/bin/env python3
"""T00/T01 preflight: verify prior closeout, pin sources, AES and toolchain.

Read-only outside this session directory; writes only under preflight/.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
BP_ROOT = HERE.parent
E12_ROOT = BP_ROOT.parent
WORKSPACE = E12_ROOT.parent
PRIOR = BP_ROOT / "track2-e12-decode-2026-12-28"
OUT = HERE / "preflight"

AES_PLUGIN = Path(r"C:\Users\user\.codex\plugins\cache\aes-fullstack-v112-20261226")
AES_PKG = AES_PLUGIN / "aes" / "1.1.2"
AES_CLI = AES_PKG / "scripts" / "aes_cli.py"


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def write_json(p: Path, obj) -> str:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return sha256_file(p)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def tree_digest(root: Path) -> dict:
    files = sorted(p for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    rows = []
    h = hashlib.sha256()
    total = 0
    for p in files:
        rel = p.relative_to(root).as_posix()
        digest = sha256_file(p)
        size = p.stat().st_size
        rows.append({"path": rel, "bytes": size, "sha256": digest})
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update(digest.encode("ascii"))
        h.update(b"\n")
        total += size
    return {
        "root": root.as_posix(),
        "file_count": len(files),
        "total_bytes": total,
        "tree_sha256": h.hexdigest(),
        "files": rows,
    }


def parse_handoff_table(text: str) -> list[dict]:
    out = []
    for line in text.splitlines():
        if not line.strip().startswith("|"):
            continue
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cols) < 2:
            continue
        mpath = re.search(r"`([^`]+)`", cols[0])
        msha = re.search(r"\b([0-9a-f]{64})\b", cols[1])
        if mpath and msha:
            out.append({"path": mpath.group(1), "expected_sha256": msha.group(1)})
    # Keep order, drop duplicate path entries.
    seen = set()
    dedup = []
    for row in out:
        if row["path"] not in seen:
            seen.add(row["path"])
            dedup.append(row)
    return dedup


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    errors = []
    warnings = []

    # 1. Verify CLOSEOUT-RECEIPT.json and its listed active/immutable files.
    receipt_path = PRIOR / "CLOSEOUT-RECEIPT.json"
    receipt = load_json(receipt_path)
    immutable_checks = []
    for rel, expected in receipt.get("immutable_receipt_hashes", {}).items():
        p = PRIOR / rel
        actual = sha256_file(p) if p.is_file() else None
        ok = actual == expected
        immutable_checks.append({"path": rel, "expected": expected, "actual": actual, "ok": ok})
        if not ok:
            errors.append(f"IMMUTABLE_MISMATCH:{rel}")

    active_checks = []
    for rel, meta in receipt.get("active_files_sha256", {}).items():
        expected = meta.get("sha256") if isinstance(meta, dict) else meta
        p = PRIOR / rel
        actual = sha256_file(p) if p.is_file() else None
        ok = actual == expected
        active_checks.append({"path": rel, "expected": expected, "actual": actual, "ok": ok})
        if not ok:
            errors.append(f"ACTIVE_MISMATCH:{rel}")

    # 2. Verify all hashes in HANDOFF-S2-S3 section 3.1 table.
    handoff_path = PRIOR / "HANDOFF-S2-S3.md"
    handoff_text = handoff_path.read_text(encoding="utf-8-sig")
    handoff_checks = []
    for row in parse_handoff_table(handoff_text):
        p = PRIOR / row["path"]
        actual = sha256_file(p) if p.is_file() else None
        ok = actual == row["expected_sha256"]
        handoff_checks.append({**row, "actual_sha256": actual, "ok": ok})
        if not ok:
            errors.append(f"HANDOFF_MISMATCH:{row['path']}")

    # 3. Keep prior directory tree fingerprint for read-only proof.
    prior_files = sorted(p for p in PRIOR.rglob("*") if p.is_file())
    prior_tree_h = hashlib.sha256()
    for p in prior_files:
        rel = p.relative_to(PRIOR).as_posix()
        prior_tree_h.update(rel.encode("utf-8") + b"\0" + sha256_file(p).encode("ascii") + b"\n")
    prior_tree = {
        "path": PRIOR.as_posix(),
        "file_count": len(prior_files),
        "tree_sha256": prior_tree_h.hexdigest(),
    }

    # 4. Pin source originals (every file under read-only source/).
    source_root = E12_ROOT / "source"
    source_pin = tree_digest(source_root)
    clause_lib = load_json(PRIOR / "clause-library" / "CLAUSE_LIBRARY.json")
    referenced_set = set()
    for req in clause_lib.get("requirements", []):
        for x in re.findall(r"source/[^；;|]+", req.get("source_locator", "")):
            rel = re.sub(r"\s+L\d+(?:[–-]L?\d+)?(?:\s*,.*)?$", "", x).strip()
            referenced_set.add(rel)
    referenced = sorted(referenced_set)
    ref_checks = []
    for rel in referenced:
        rel = rel.strip()
        p = E12_ROOT / rel
        exists = p.is_file()
        ref_checks.append({"locator": rel, "exists": exists, "sha256": sha256_file(p) if exists else None})
        if not exists:
            warnings.append(f"CLAUSE_SOURCE_LOCATOR_UNRESOLVED:{rel}")

    core_sources = {}
    for rel in [
        "source/E12-CRE V2.0 x E12-KAF_討論.md",
        "source/SUNF-VNMCE V2.0-HMGF_討論.md",
        "source/12-EDD_12經統一工程解碼字典_藍圖.md",
        "source/12-EDD × HY-LTK × SUNF-VNMCE/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md",
    ]:
        p = E12_ROOT / rel
        core_sources[rel] = {"sha256": sha256_file(p), "bytes": p.stat().st_size}

    # 5. AES version + tree fingerprint.
    version_out = subprocess.run(
        [sys.executable, "-B", str(AES_CLI), "version"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60,
    )
    try:
        version_json = json.loads(version_out.stdout)
    except Exception:
        version_json = {"raw_stdout": version_out.stdout, "raw_stderr": version_out.stderr}
    aes_tree = tree_digest(AES_PKG)
    for extra in (AES_PKG / "runtime",):
        pass
    toolchain = {
        "aes_plugin_root": AES_PKG.as_posix(),
        "aes_version_command_exit": version_out.returncode,
        "aes_version": version_json,
        "aes_tree_digest": aes_tree,
        "python_executable": Path(sys.executable).as_posix(),
        "python_version": sys.version.split()[0],
        "opencode_cli": None,
        "opencode_cli_note": "No opencode executable on PATH; native subagents declared deepseek-v4.1-flash via OpenCode Go Responses direct are SAME_MODEL_BOUNDED and not an external direct CLI unless validated separately.",
    }

    # 6. Verify prior closeout status semantics.
    status = {
        "final_status": receipt.get("final_status"),
        "semantic_decode_proven": receipt.get("semantic_decode_proven"),
        "v1_frozen_count": receipt.get("v1_frozen_count"),
        "shadow_usage_scope": receipt.get("shadow_usage_scope"),
        "s3_track2_cell_status": receipt.get("s3_track2_cell_status"),
        "read_only_after_closeout": receipt.get("read_only_after_closeout"),
    }
    expected_status = {
        "final_status": "TRACK2_STRUCTURAL_SUPPLY_DELIVERED_SEMANTIC_DECODE_UNPROVEN",
        "semantic_decode_proven": False,
        "v1_frozen_count": 74,
        "shadow_usage_scope": "TRACK1_SHADOW_PIPELINE_SMOKE_ONLY",
        "s3_track2_cell_status": "UNKNOWN",
        "read_only_after_closeout": True,
    }
    if status != expected_status:
        errors.append("PRIOR_STATUS_NOT_AS_EXPECTED")

    result = {
        "schema_version": 1,
        "kind": "E12_TRACK2_FULL_PREFLIGHT",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "prior_dir": PRIOR.as_posix(),
        "prior_closeout_receipt": {
            "path": receipt_path.as_posix(),
            "sha256": sha256_file(receipt_path),
            "immutable_checks_total": len(immutable_checks),
            "immutable_checks_passed": sum(1 for x in immutable_checks if x["ok"]),
            "active_checks_total": len(active_checks),
            "active_checks_passed": sum(1 for x in active_checks if x["ok"]),
            "immutable_checks": immutable_checks,
            "active_checks": active_checks,
        },
        "handoff": {
            "path": handoff_path.as_posix(),
            "sha256": sha256_file(handoff_path),
            "table_checks_total": len(handoff_checks),
            "table_checks_passed": sum(1 for x in handoff_checks if x["ok"]),
            "table_checks": handoff_checks,
        },
        "prior_tree_fingerprint": prior_tree,
        "status_verified": status,
        "errors": errors,
        "warnings": warnings,
        "ok": not errors,
    }
    write_json(OUT / "HASH-VERIFICATION.json", result)

    # Source pin document.
    source_doc = {
        "schema_version": 1,
        "kind": "E12_TRACK2_FULL_SOURCE_PIN",
        "generated_at_utc": utc_now(),
        "source_root": source_root.as_posix(),
        "read_only": True,
        "core_sources": core_sources,
        "all_source_files": {
            "file_count": source_pin["file_count"],
            "total_bytes": source_pin["total_bytes"],
            "tree_sha256": source_pin["tree_sha256"],
            "files": source_pin["files"],
        },
        "clause_library_referenced_locators": ref_checks,
        "unresolved_locator_warnings": [w for w in warnings if w.startswith("CLAUSE_SOURCE")],
    }
    write_json(OUT / "SOURCE-PIN.json", source_doc)
    write_json(OUT / "AES-FINGERPRINT.json", toolchain)

    print(json.dumps({
        "ok": result["ok"],
        "immutable": f"{result['prior_closeout_receipt']['immutable_checks_passed']}/{len(immutable_checks)}",
        "active": f"{result['prior_closeout_receipt']['active_checks_passed']}/{len(active_checks)}",
        "handoff_table": f"{result['handoff']['table_checks_passed']}/{len(handoff_checks)}",
        "source_files": source_pin["file_count"],
        "source_tree_sha256": source_pin["tree_sha256"],
        "aes_tree_sha256": aes_tree["tree_sha256"],
        "errors": errors,
        "warnings": warnings[:10],
        "warning_count": len(warnings),
    }, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
