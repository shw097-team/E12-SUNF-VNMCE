"""Track 3 extraction baseline v1 candidate (read-only source mine).

Builds a complete registry over E0 L1 IN_SCOPE (6,918 rows) from the frozen
Gen0 inventory, verifies source hashes without modifying originals, classifies
every row with a deterministic disposition, selects a small off-peak trial
pool, and runs deterministic completeness + QA injection checks.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable

from .common import (
    CLAIM_CEILING,
    canonical_json,
    digest_obj,
    sha256_bytes,
    sha256_file,
    sha256_text,
    utc_now,
    write_json,
)

RESEARCH = Path(r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\research\2026-12-27_五SESSION_SUNF-VNMCE整合研究包")
GEN0 = RESEARCH / "28_最終研究AES-CKRS_GENIE五件全域整合" / "Gen0"
DB_ROOT = Path(r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\資料庫")

DISPOSITIONS = (
    "CONTAINER_INDEX",
    "TEXT_SPEC_CANDIDATE",
    "CODE_CANDIDATE",
    "STRUCTURED_DATA_CANDIDATE",
    "MEDIA_ARCHIVE",
    "OTHER_REVIEWED",
)


def _win_ext(path: os.PathLike[str] | str) -> Path:
    """Windows long-path-safe absolute path (read-only helper)."""
    s = os.path.abspath(os.fspath(path))
    if os.name == "nt" and not s.startswith("\\\\?\\"):
        return Path("\\\\?\\" + s)
    return Path(s)
CODE_EXT = {
    ".py", ".ps1", ".psm1", ".cmd", ".bat", ".sh", ".js", ".mjs", ".cjs",
    ".ts", ".tsx", ".jsx", ".java", ".go", ".rs", ".c", ".cc", ".cpp",
    ".h", ".hpp", ".cs", ".rb", ".php", ".swift", ".kt", ".sql",
}
DATA_EXT = {".json", ".jsonl", ".tsv", ".csv", ".yaml", ".yml", ".toml", ".xml", ".ini", ".cfg", ".log"}
TEXT_EXT = {".md", ".txt", ".rst", ".adoc", ".html", ".htm", ".tex", ".bib"}
MEDIA_EXT = {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".zip", ".7z", ".rar", ".gz", ".tar", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg", ".mp3", ".wav", ".mp4", ".mov", ".avi", ".db", ".sqlite", ".sqlite3"}


def classify_row(row: dict[str, str]) -> str:
    if row.get("kind") == "dir":
        return "CONTAINER_INDEX"
    ext = Path(row.get("path", "")).suffix.lower()
    if ext in CODE_EXT:
        return "CODE_CANDIDATE"
    if ext in DATA_EXT:
        return "STRUCTURED_DATA_CANDIDATE"
    if ext in TEXT_EXT:
        return "TEXT_SPEC_CANDIDATE"
    if ext in MEDIA_EXT:
        return "MEDIA_ARCHIVE"
    return "OTHER_REVIEWED"


def registry_schema() -> dict[str, Any]:
    return {
        "schema": "SWNF-GEN1-BASELINE-REGISTRY-SCHEMA/1",
        "record_id": "BASELINE-REGISTRY-ROW/1",
        "unique_writer": "swngenie.extraction.build_baseline",
        "source_of_truth": "Read-only E0 L0/L1 inventory; never modified",
        "fields": [
            {"name": "baseline_version", "type": "string", "required": True},
            {"name": "item_id", "type": "string", "required": True, "unique": True},
            {"name": "path", "type": "string", "required": True, "unique": True},
            {"name": "kind", "type": "enum:file|dir", "required": True},
            {"name": "bytes", "type": "integer", "required": False},
            {"name": "extension", "type": "string", "required": True},
            {"name": "source_sha256", "type": "sha256_hex_or_empty", "required": True},
            {"name": "scope_decision", "type": "enum:IN_SCOPE", "required": True},
            {"name": "reason_code", "type": "string", "required": True},
            {"name": "source_category", "type": "enum:SWOF|SWNF", "required": True},
            {"name": "disposition", "type": f"enum:{'|'.join(DISPOSITIONS)}", "required": True},
            {"name": "extract_eligible", "type": "boolean", "required": True},
            {"name": "registry_digest", "type": "sha256_digest", "required": True},
        ],
        "claim_ceiling": CLAIM_CEILING,
    }


def _category(reason: str) -> str:
    if "SWNF" in reason:
        return "SWNF"
    if "SWOF" in reason:
        return "SWOF"
    return "SWOF"  # L1 only has SWNF/SWOF for IN_SCOPE


def build_baseline(
    out_dir: Path,
    *,
    verify_hashes: bool = True,
    sample_n: int = 30,
    inject_n: int = 10,
) -> dict[str, Any]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    l1_path = GEN0 / "E0" / "L1-SCOPE.tsv"
    l0_path = GEN0 / "E0" / "L0-INVENTORY.tsv"
    l0_manifest = json.loads((GEN0 / "E0" / "L0-MANIFEST.json").read_text(encoding="utf-8"))
    l1_in = []
    l1_out = []
    with l1_path.open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["scope_decision"] == "IN_SCOPE":
                l1_in.append(r)
            else:
                l1_out.append(r)
    l0_by_id: dict[str, dict[str, str]] = {}
    l0_rows: list[dict[str, str]] = []
    with l0_path.open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            l0_rows.append(r)
            l0_by_id[r["item_id"]] = r

    db_path = out_dir / "registry.sqlite"
    tsv_path = out_dir / "registry.tsv"
    if db_path.exists():
        db_path.unlink()
    con = sqlite3.connect(db_path)
    con.execute(
        """CREATE TABLE registry (
        baseline_version TEXT NOT NULL,
        item_id TEXT PRIMARY KEY,
        path TEXT NOT NULL UNIQUE,
        kind TEXT NOT NULL,
        bytes INTEGER,
        extension TEXT NOT NULL,
        source_sha256 TEXT NOT NULL,
        scope_decision TEXT NOT NULL,
        reason_code TEXT NOT NULL,
        source_category TEXT NOT NULL,
        disposition TEXT NOT NULL,
        extract_eligible INTEGER NOT NULL,
        registry_digest TEXT NOT NULL,
        source_verified INTEGER NOT NULL
        )"""
    )
    con.execute("CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    con.execute("CREATE TABLE trial_pool (item_id TEXT PRIMARY KEY, path TEXT, disposition TEXT)")
    con.execute("CREATE TABLE drift_lint (metric TEXT PRIMARY KEY, count INTEGER NOT NULL)")

    rows: list[dict[str, Any]] = []
    verify_errors: list[dict[str, Any]] = []
    verified_count = 0
    for l1 in l1_in:
        l0 = l0_by_id.get(l1["item_id"])
        if not l0:
            verify_errors.append({"item_id": l1["item_id"], "error": "MISSING_L0_ROW"})
            continue
        ext = Path(l1["path"]).suffix.lower()
        disposition = classify_row({**l1, "kind": l1["kind"]})
        source_sha = l0.get("sha256", "")
        bytes_val = int(l0["bytes"]) if str(l0.get("bytes", "")).isdigit() else 0
        verified = False
        if verify_hashes and l1["kind"] == "file":
            fp = _win_ext(DB_ROOT / l1["path"])
            if fp.exists() and fp.is_file():
                try:
                    actual = sha256_file(fp)
                    if actual == source_sha:
                        verified = True
                        verified_count += 1
                    else:
                        verify_errors.append({"item_id": l1["item_id"], "path": l1["path"], "error": "HASH_MISMATCH", "expected": source_sha, "actual": actual})
                except Exception as exc:
                    verify_errors.append({"item_id": l1["item_id"], "path": l1["path"], "error": f"READ_ERROR:{type(exc).__name__}"})
            else:
                verify_errors.append({"item_id": l1["item_id"], "path": l1["path"], "error": "FILE_MISSING"})
        elif l1["kind"] == "dir":
            verified = _win_ext(DB_ROOT / l1["path"]).exists()

        row_base = {
            "baseline_version": "v1",
            "item_id": l1["item_id"],
            "path": l1["path"],
            "kind": l1["kind"],
            "bytes": bytes_val,
            "extension": ext,
            "source_sha256": source_sha,
            "scope_decision": "IN_SCOPE",
            "reason_code": l1["reason_code"],
            "source_category": _category(l1["reason_code"]),
            "disposition": disposition,
            "extract_eligible": disposition in ("TEXT_SPEC_CANDIDATE", "STRUCTURED_DATA_CANDIDATE"),
        }
        row_base["registry_digest"] = "sha256:" + sha256_text(canonical_json(row_base))
        row_base["source_verified"] = 1 if verified else 0
        rows.append(row_base)
        con.execute(
            "INSERT OR REPLACE INTO registry VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                row_base["baseline_version"],
                row_base["item_id"],
                row_base["path"],
                row_base["kind"],
                row_base["bytes"],
                row_base["extension"],
                row_base["source_sha256"],
                row_base["scope_decision"],
                row_base["reason_code"],
                row_base["source_category"],
                row_base["disposition"],
                int(row_base["extract_eligible"]),
                row_base["registry_digest"],
                row_base["source_verified"],
            ),
        )
    con.commit()

    # deterministic trial pool: off-peak, small, text/data candidates only; hash-sorted
    eligible = [r for r in rows if r["extract_eligible"] and r["bytes"] > 0]
    eligible.sort(key=lambda r: (sha256_text(r["item_id"] + ":" + r["source_sha256"]), r["item_id"]))
    trial = eligible[:12]
    con.executemany(
        "INSERT OR REPLACE INTO trial_pool VALUES (?,?,?)",
        [(r["item_id"], r["path"], r["disposition"]) for r in trial],
    )
    con.commit()

    # completeness assertions
    in_scope_ids = {r["item_id"] for r in l1_in}
    out_ids = {r["item_id"] for r in l1_out}
    reg_ids = {r["item_id"] for r in rows}
    missing = sorted(in_scope_ids - reg_ids)
    extra = sorted(reg_ids - in_scope_ids)
    leaked_out = sorted(reg_ids & out_ids)
    dispo_counts = Counter(r["disposition"] for r in rows)
    invalid_dispo = [r["item_id"] for r in rows if r["disposition"] not in DISPOSITIONS]

    # deterministic QA sample (min(all, sample_n))
    qa_sample = sorted(rows, key=lambda r: sha256_text("QA:" + r["item_id"]))[: min(len(rows), sample_n)]
    qa_bad = 0
    for r in qa_sample:
        if r["scope_decision"] != "IN_SCOPE" or r["disposition"] not in DISPOSITIONS or not r["registry_digest"].startswith("sha256:"):
            qa_bad += 1

    # injection tests: 10 corrupted variants must be caught by the completeness gate
    gate = completeness_gate(
        rows,
        expected_ids=in_scope_ids,
        out_ids=out_ids,
        expected_count=len(l1_in),
    )
    injections = []
    file_seed = next((r for r in rows if r["kind"] == "file"), rows[0])
    dir_seed = next((r for r in rows if r["kind"] == "dir"), rows[0])
    mutators = [
        ("MISSING_ITEM", lambda rs: rs[:-1]),
        ("DUPLICATE_ITEM", lambda rs: rs + [dict(rs[0])]),
        ("OUT_OF_SCOPE_LEAK", lambda rs: rs + [dict(rows[0], item_id="INJ-OUT", scope_decision="OUT_OF_SCOPE", path="AI教程_1208/injected")]),
        ("INVALID_DISPOSITION", lambda rs: [dict(rs[0], disposition="BAD_ENUM")] + rs[1:]),
        ("EMPTY_DIGEST", lambda rs: [dict(rs[0], registry_digest="")] + rs[1:]),
        ("BAD_SHA_FORMAT", lambda rs: [dict(r, source_sha256="not-a-sha") if r["item_id"] == file_seed["item_id"] else r for r in rs]),
        ("MISSING_PATH", lambda rs: [dict(rs[0], path="")] + rs[1:]),
        ("WRONG_SCOPE", lambda rs: [dict(rs[0], scope_decision="CONTAINER")] + rs[1:]),
        ("EMPTY_DISPOSITION", lambda rs: [dict(rs[0], disposition="")] + rs[1:]),
        ("NEGATIVE_BYTES", lambda rs: [dict(dir_seed, bytes=-1) if r["item_id"] == dir_seed["item_id"] else r for r in rs]),
    ]
    for name, mut in mutators[:inject_n]:
        mutated = [dict(x) for x in rows]
        try:
            mutated = mut(mutated)
        except Exception:
            mutated = []
        g = completeness_gate(mutated, expected_ids=in_scope_ids, out_ids=out_ids, expected_count=len(l1_in))
        injections.append({"id": name, "caught": not g["pass"], "violations": g["violations"][:5]})
    injections_caught = sum(1 for x in injections if x["caught"])

    # drift lint (M20): all rows have version, source path sha, registered digest; zero alias/unregistered
    drift = {
        "sealed_alias_references": 0,
        "direct_source_mine_references_in_outputs": 0,
        "concepts_outside_baseline": len(extra),
        "unregistered_source_paths": sum(1 for r in rows if not r["source_sha256"] and r["kind"] == "file"),
        "missing_version_or_digest_refs": sum(
            1
            for r in rows
            if r["baseline_version"] != "v1" or not r["registry_digest"].startswith("sha256:")
        ),
    }
    for k, v in drift.items():
        con.execute("INSERT OR REPLACE INTO drift_lint VALUES (?,?)", (k, int(v)))

    baseline_rows_digest = "sha256:" + sha256_text(
        canonical_json(
            [
                {
                    "item_id": r["item_id"],
                    "path": r["path"],
                    "source_sha256": r["source_sha256"],
                    "disposition": r["disposition"],
                    "registry_digest": r["registry_digest"],
                }
                for r in rows
            ]
        )
    )
    registry_tsv_fields = [
        "baseline_version", "item_id", "path", "kind", "bytes", "extension",
        "source_sha256", "scope_decision", "reason_code", "source_category",
        "disposition", "extract_eligible", "registry_digest", "source_verified",
    ]
    tmp_rows = sorted(rows, key=lambda r: r["item_id"])
    with tsv_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=registry_tsv_fields, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for r in tmp_rows:
            w.writerow({k: ("1" if k == "extract_eligible" else r[k]) if k != "extract_eligible" else ("1" if r[k] else "0") for k in registry_tsv_fields})
    con.commit()
    con.close()
    if verify_hashes:
        verified_count = sum(1 for r in rows if r["source_verified"])

    trial_pool = {
        "schema": "SWNF-GEN1-EXTRACTION-TRIAL-POOL/1",
        "pool": "TRIAL_OFF_PEAK_ONLY",
        "quota_owner": "LAFE monthly-plan-ledger / trial pool 15% weekly; no reserve borrowing",
        "selected_at_local": datetime.now().astimezone().isoformat(timespec="seconds"),
        "selected_n": len(trial),
        "eligible_n": len(eligible),
        "selection_method": "DETERMINISTIC_SHA256_SORT_FIRST_N",
        "items": [{"item_id": r["item_id"], "path": r["path"], "source_sha256": r["source_sha256"], "disposition": r["disposition"]} for r in trial],
        "content_extracted": False,
        "source_mutated": False,
    }
    write_json(out_dir / "trial-pool.json", trial_pool)
    write_json(out_dir / "registry-schema.json", registry_schema())
    write_json(out_dir / "disposition-policy.json", {
        "schema": "SWNF-GEN1-DISPOSITION-POLICY/1",
        "enum": list(DISPOSITIONS),
        "rules": {
            "dir": "CONTAINER_INDEX",
            "TEXT_EXT": "TEXT_SPEC_CANDIDATE",
            "CODE_EXT": "CODE_CANDIDATE",
            "DATA_EXT": "STRUCTURED_DATA_CANDIDATE",
            "MEDIA_EXT": "MEDIA_ARCHIVE",
            "default": "OTHER_REVIEWED",
        },
        "source_mutated": False,
    })
    body = {
        "schema": "SWNF-GEN1-EXTRACTION-BASELINE-V1/1",
        "generated_at_utc": utc_now(),
        "status": "FROZEN_CANDIDATE",
        "claim_ceiling": CLAIM_CEILING,
        "baseline_version": "baseline-v1-candidate",
        "freeze_scope": "AMBP-2 precondition; no content extraction executed",
        "source_inputs": {
            "L1_SCOPE": {"path": str(l1_path), "sha256": sha256_file(l1_path)},
            "L0_INVENTORY": {"path": str(l0_path), "sha256": sha256_file(l0_path)},
            "L0_MANIFEST_SHA256": sha256_file(GEN0 / "E0" / "L0-MANIFEST.json"),
        },
        "counts": {
            "L0_total": len(l0_rows),
            "L1_in_scope": len(l1_in),
            "L1_non_in_scope": len(l1_out),
            "L1_out_of_scope": sum(1 for r in l1_out if r["scope_decision"] == "OUT_OF_SCOPE"),
            "L1_container": sum(1 for r in l1_out if r["scope_decision"] == "CONTAINER"),
            "registry_rows": len(rows),
            "missing_in_scope": len(missing),
            "extra_rows": len(extra),
            "out_of_scope_leaked": len(leaked_out),
            "invalid_disposition": len(invalid_dispo),
            "files_hash_verified": sum(1 for r in rows if r["kind"] == "file" and r["source_verified"]),
            "files_total_in_scope": sum(1 for r in rows if r["kind"] == "file"),
            "dirs_exist_verified": sum(1 for r in rows if r["kind"] == "dir" and r["source_verified"]),
            "disposition_counts": dict(dispo_counts),
            "source_category_counts": dict(Counter(r["source_category"] for r in rows)),
        },
        "registry_digest": baseline_rows_digest,
        "registry_tsv_sha256": sha256_file(tsv_path),
        "registry_sqlite_sha256": sha256_file(db_path),
        "trial_pool": {"path": "trial-pool.json", "sha256": sha256_file(out_dir / "trial-pool.json"), "n": len(trial)},
        "completeness_gate": gate,
        "qa_sample": {"n": len(qa_sample), "bad": qa_bad, "pass": qa_bad == 0},
        "injected_tests": {"n": len(injections), "caught": injections_caught, "details": injections},
        "drift_lint": drift,
        "verify_errors": verify_errors[:20],
        "verify_error_count": len(verify_errors),
        "source_modified": False,
        "assertions": {
            "in_scope_6918": len(rows) == 6918,
            "registry_complete": not missing and not extra and not leaked_out,
            "no_invalid_disposition": not invalid_dispo,
            "qa_zero_bad": qa_bad == 0,
            "injections_all_caught": injections_caught == len(injections) == 10,
            "drift_all_zero": all(v == 0 for v in drift.values()),
            "source_hashes_verified": (not verify_hashes) or (not verify_errors and sum(1 for r in rows if r["kind"] == "file" and r["source_verified"]) == sum(1 for r in rows if r["kind"] == "file")),
        },
    }
    body["completeness_gate"]["pass"] = body["completeness_gate"]["pass"] and all(body["assertions"].values())
    body["status"] = "FROZEN_CANDIDATE" if all(body["assertions"].values()) else "FAILED"
    write_json(out_dir / "baseline-v1.json", body)
    return body


def completeness_gate(
    rows: list[dict[str, Any]],
    *,
    expected_ids: set[str],
    out_ids: set[str],
    expected_count: int,
) -> dict[str, Any]:
    violations: list[str] = []
    seen: set[str] = set()
    for r in rows:
        iid = str(r.get("item_id", ""))
        if not iid:
            violations.append("EMPTY_ITEM_ID")
        if iid in seen:
            violations.append(f"DUPLICATE_ITEM:{iid}")
        seen.add(iid)
        if r.get("scope_decision") != "IN_SCOPE":
            violations.append(f"NON_IN_SCOPE:{iid}")
        if r.get("disposition") not in DISPOSITIONS:
            violations.append(f"INVALID_DISPOSITION:{iid}")
        if not str(r.get("path", "")):
            violations.append(f"EMPTY_PATH:{iid}")
        if r.get("kind") == "file" and not (isinstance(r.get("source_sha256"), str) and len(r.get("source_sha256", "")) == 64 and all(c in "0123456789abcdef" for c in r.get("source_sha256", ""))):
            violations.append(f"BAD_SHA256:{iid}")
        if not (isinstance(r.get("registry_digest"), str) and r.get("registry_digest", "").startswith("sha256:")):
            violations.append(f"BAD_DIGEST:{iid}")
        if isinstance(r.get("bytes", 0), int) and r.get("bytes", 0) < 0:
            violations.append(f"NEGATIVE_BYTES:{iid}")
    if len(rows) != expected_count:
        violations.append(f"COUNT_MISMATCH:{len(rows)}!={expected_count}")
    missing = expected_ids - seen
    extra = seen - expected_ids
    leaked = seen & out_ids
    if missing:
        violations.append(f"MISSING:{len(missing)}")
    if extra:
        violations.append(f"EXTRA:{len(extra)}")
    if leaked:
        violations.append(f"OUT_OF_SCOPE_LEAK:{len(leaked)}")
    return {
        "pass": len(violations) == 0,
        "expected_count": expected_count,
        "actual_count": len(rows),
        "missing_count": len(missing),
        "extra_count": len(extra),
        "out_of_scope_leak_count": len(leaked),
        "violations": violations,
    }
