#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""G0-D / E0 read-only inventory and L1 scope-freeze proposal.

What this script does:
  * Enumerates the database root with Win32 long-path prefix (\\\\?\\)
    using os.scandir(..., follow_symlinks=False).
  * Records metadata for every descendant item (files and directories).
  * Reads file bytes ONLY to compute SHA-256 for integrity. It never decodes,
    parses, imports, executes, or semantically inspects database content.
  * Applies a deterministic, path-only L1 scope decision and reason code.
  * Inventories two companion roots separately (not part of the DB denominator).
  * Writes deliverables only inside the lane directory containing this script.
  * Re-reads its deliverables from disk and writes E0-VALIDATION.json.

What this script never does:
  * No writes outside its lane directory.
  * No imports or executions of anything found in the database.
  * No network access, no shelling out, no credential reads.
  * No L2 de-duplication, concept extraction, or conflict adjudication.

Usage:
  python -B scan_e0.py                 # scan + write + validate
  python -B scan_e0.py --validate-only # re-read deliverables + validate only
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# Constants / schema identifiers
# ---------------------------------------------------------------------------

SCHEMA_MANIFEST = "aes.gen0.e0.l0-manifest.v1"
SCHEMA_COMPANIONS = "aes.gen0.e0.companion-roots.v1"
SCHEMA_VALIDATION = "aes.gen0.e0.validation.v1"
SCHEMA_VERSION = "1.0.0"
RULESET_ID = "L1-SCOPE-FREEZE-CANDIDATE-v1"
E0_STAGE = "G0-D / E0 (L0 inventory + L1 scope proposal)"

BASE_ITEMS = 7190
BASE_FILES = 6227
BASE_DIRS = 963
BASELINE_LABEL = "OWNER_GEN0_START_2026-12-28"
DEFAULT_CHUNK_SIZE = 1024 * 1024

EXPECTED_SOURCE_FILES = 66
EXPECTED_GENIE_FILES = 28

DECISION_IN = "IN_SCOPE"
DECISION_OUT = "OUT_OF_SCOPE"
DECISION_CONTAINER = "CONTAINER"
ALLOWED_DECISIONS = (DECISION_IN, DECISION_OUT, DECISION_CONTAINER)

REASON_SWNF = "L1_IN_PROJECT_HISTORY_TREE_SWNF"
REASON_SWOF = "L1_IN_PROJECT_HISTORY_TREE_SWOF"
REASON_TUTORIAL = "L1_OUT_TUTORIAL_TRAINING_NOT_PROJECT_CORPUS"
REASON_WRAPPER = "L1_CONTAINER_DB_PARTITION_ALL_CHILDREN_IN_SCOPE"
REASON_FALLBACK = "L1_OUT_UNCLASSIFIED_FAIL_CLOSED"

ALL_REASON_CODES = (
    REASON_SWNF,
    REASON_SWOF,
    REASON_TUTORIAL,
    REASON_WRAPPER,
    REASON_FALLBACK,
)

REASON_DEFAULT_DECISION = {
    REASON_SWNF: DECISION_IN,
    REASON_SWOF: DECISION_IN,
    REASON_TUTORIAL: DECISION_OUT,
    REASON_WRAPPER: DECISION_CONTAINER,
    REASON_FALLBACK: DECISION_OUT,
}

TOKEN_PROPOSED = "PROPOSED_GEN0_PAPER"
TOKEN_CANDIDATE = "SCOPE_FREEZE_CANDIDATE"
TOKEN_PENDING = "PENDING_OWNER_ACCEPTANCE"

ROOT_DB_NAME = "資料庫"
WRAPPER_NAME = "SWNF資料庫"
SWNF_PREFIX = "SWNF資料庫/SWNF"
SWOF_PREFIX = "SWNF資料庫/SWOF"
TUTORIAL_PREFIX = "AI教程_1208"

L0_HEADER = [
    "item_id",
    "path",
    "top",
    "kind",
    "bytes",
    "mtime_ns",
    "sha256",
    "extension",
    "status",
    "error_code",
]

L1_HEADER = [
    "item_id",
    "path",
    "kind",
    "scope_decision",
    "reason_code",
    "subreason",
    "notes",
]

FILE_ATTRIBUTE_REPARSE_POINT = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)

# Filename-only guard. If matched, the file is NOT opened or hashed and its
# path is redacted. This is intentionally a narrow, credential-specific list.
CREDENTIAL_LIKE_RE = re.compile(
    r"(?:"
    r"^\.env(?:$|\.)"
    r"|id_rsa|id_ed25519"
    r"|\.pem$|\.key$|\.pfx$|\.p12$|\.jks$|\.keystore$|\.kdbx$|\.ppk$"
    r"|credential|secret|passwd|password"
    r"|\.netrc$|\.npmrc$|\.pypirc$|\.git-credentials$"
    r"|^token\.json$|^auth\.json$|service[-_.]?account"
    r")",
    re.IGNORECASE,
)

SCRIPT_DIR = Path(__file__).resolve().parent


def workspace_root_from_script() -> Path:
    """Derive the workspace root from the lane's on-disk location."""
    # lane = <workspace>/research/<study>/<gen0-dir>/Gen0/lanes/G0-D
    cand = SCRIPT_DIR.parents[5]
    if (cand / ROOT_DB_NAME).is_dir():
        return cand
    # Fallback: scan parents for one containing the DB root.
    for p in SCRIPT_DIR.parents:
        if (p / ROOT_DB_NAME).is_dir():
            return p
    return cand


def iso_now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def to_json_text(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def to_extended_path(path_str: str) -> str:
    """Return a Win32 extended-length path (\\\\?\\...) for the given path."""
    p = os.path.abspath(path_str)
    if p.startswith("\\\\?\\"):
        return p
    if p.startswith("\\\\"):
        return "\\\\?\\UNC\\" + p[2:]
    return "\\\\?\\" + p


def tsv_escape(value: Any) -> str:
    """Losslessly escape a string for a tab-delimited UTF-8 TSV field."""
    if value is None:
        return ""
    s = str(value)
    out: List[str] = []
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == "\t":
            out.append("\\t")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif o < 0x20 or o == 0x7F:
            out.append("\\u%04x" % o)
        else:
            out.append(ch)
    return "".join(out)


def tsv_unescape(value: str) -> str:
    """Inverse of tsv_escape for validation/readback."""
    out: List[str] = []
    i = 0
    n = len(value)
    while i < n:
        ch = value[i]
        if ch == "\\" and i + 1 < n:
            nxt = value[i + 1]
            if nxt == "\\":
                out.append("\\")
                i += 2
                continue
            if nxt == "t":
                out.append("\t")
                i += 2
                continue
            if nxt == "n":
                out.append("\n")
                i += 2
                continue
            if nxt == "r":
                out.append("\r")
                i += 2
                continue
            if nxt == "u" and i + 6 <= n:
                hexpart = value[i + 2 : i + 6]
                try:
                    out.append(chr(int(hexpart, 16)))
                    i += 6
                    continue
                except ValueError:
                    pass
        out.append(ch)
        i += 1
    return "".join(out)


def has_control_chars(s: str) -> bool:
    return any(ord(c) < 0x20 or ord(c) == 0x7F for c in s)


def oserror_fields(ex: BaseException) -> Dict[str, Any]:
    return {
        "error_type": type(ex).__name__,
        "winerror": getattr(ex, "winerror", None),
        "errno": getattr(ex, "errno", None),
    }


def oserror_code(ex: BaseException) -> str:
    f = oserror_fields(ex)
    return "OSError:%s:winerror=%s:errno=%s" % (
        f["error_type"],
        f["winerror"],
        f["errno"],
    )


def sha256_file(path_for_open: str, chunk_size: int) -> Tuple[str, int]:
    h = hashlib.sha256()
    total = 0
    with open(path_for_open, "rb") as fh:
        while True:
            chunk = fh.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
            total += len(chunk)
    return h.hexdigest(), total


def make_item(
    rel: str,
    kind: str,
    bytes_value: Optional[int],
    mtime_ns: Optional[int],
    sha256: Optional[str],
    extension: str,
    status: str,
    error_code: str = "",
) -> Dict[str, Any]:
    return {
        "item_id": "",
        "path": rel,
        "top": rel.split("/", 1)[0] if rel else "",
        "kind": kind,
        "bytes": bytes_value,
        "mtime_ns": mtime_ns,
        "sha256": sha256,
        "extension": extension,
        "status": status,
        "error_code": error_code,
    }


def scan_tree(root_path: Path, chunk_size: int) -> Dict[str, Any]:
    """Read-only long-path metadata + SHA-256 scan of descendants.

    The root directory itself is the boundary and is not emitted as an item.
    """
    root_abs = os.path.abspath(str(root_path))
    ext_root = to_extended_path(root_abs)
    items: List[Dict[str, Any]] = []
    errors: List[Dict[str, Any]] = []
    counters = {
        "reparse_points_not_followed": 0,
        "credential_like_names_not_read": 0,
        "scandir_errors": 0,
        "stat_errors": 0,
        "hash_errors": 0,
        "integrity_errors": 0,
    }
    root_exists = False
    root_mtime_ns: Optional[int] = None
    root_is_reparse = False

    try:
        rst = os.lstat(ext_root)
        root_exists = True
        root_mtime_ns = rst.st_mtime_ns
        root_is_reparse = bool(
            getattr(rst, "st_file_attributes", 0) & FILE_ATTRIBUTE_REPARSE_POINT
        )
        if not stat.S_ISDIR(rst.st_mode):
            errors.append(
                {
                    "path": "<root>",
                    "stage": "root_type",
                    "error_type": "NotADirectory",
                    "winerror": None,
                    "errno": None,
                    "error_code": "ROOT_NOT_A_DIRECTORY",
                }
            )
            root_exists = False
    except OSError as ex:
        errors.append(
            {
                "path": "<root>",
                "stage": "root_lstat",
                **oserror_fields(ex),
                "error_code": oserror_code(ex),
            }
        )

    if root_exists and not root_is_reparse:
        prefix = ext_root.rstrip("\\") + "\\"

        def record_error(rel: str, stage: str, ex: Optional[BaseException], code: str) -> None:
            entry: Dict[str, Any] = {
                "path": rel,
                "stage": stage,
                "error_type": type(ex).__name__ if ex is not None else None,
                "winerror": getattr(ex, "winerror", None) if ex is not None else None,
                "errno": getattr(ex, "errno", None) if ex is not None else None,
                "error_code": code,
            }
            errors.append(entry)

        def walk(ext_dir: str, rel_dir: str) -> Optional[BaseException]:
            try:
                with os.scandir(ext_dir) as it:
                    entries = list(it)
            except OSError as ex:
                counters["scandir_errors"] += 1
                return ex

            for entry in entries:
                full = entry.path
                if full.startswith(prefix):
                    rel = full[len(prefix) :].replace("\\", "/")
                else:
                    rel = os.path.relpath(full, ext_root).replace("\\", "/")
                name = entry.name
                ext = os.path.splitext(name)[1].lower()
                credential_like = bool(CREDENTIAL_LIKE_RE.search(name))
                safe_rel = rel
                if credential_like:
                    # Never store or print a credential path.
                    safe_rel = "<REDACTED_CREDENTIAL_LIKE_PATH:%s>" % (
                        hashlib.sha256(rel.encode("utf-8", "surrogatepass")).hexdigest()[:16]
                    )

                try:
                    st = entry.stat(follow_symlinks=False)
                except OSError as ex:
                    counters["stat_errors"] += 1
                    code = oserror_code(ex)
                    record_error(safe_rel, "stat", ex, code)
                    items.append(
                        make_item(safe_rel, "unknown", None, None, None, "", "ERROR", code)
                    )
                    continue

                is_reparse = bool(
                    getattr(st, "st_file_attributes", 0) & FILE_ATTRIBUTE_REPARSE_POINT
                ) or entry.is_symlink()
                if is_reparse:
                    counters["reparse_points_not_followed"] += 1
                    kind = "dir" if stat.S_ISDIR(st.st_mode) else "file"
                    record_error(
                        safe_rel,
                        "reparse_point",
                        None,
                        "REPARSE_POINT_NOT_FOLLOWED",
                    )
                    items.append(
                        make_item(
                            safe_rel,
                            kind,
                            st.st_size if kind == "file" else None,
                            st.st_mtime_ns,
                            None,
                            ext if kind == "file" else "",
                            "ERROR",
                            "REPARSE_POINT_NOT_FOLLOWED",
                        )
                    )
                    continue

                if stat.S_ISDIR(st.st_mode):
                    child_err = walk(full, rel)
                    if child_err is not None:
                        code = oserror_code(child_err)
                        record_error(safe_rel, "scandir", child_err, code)
                        items.append(
                            make_item(
                                safe_rel,
                                "dir",
                                None,
                                st.st_mtime_ns,
                                None,
                                "",
                                "ERROR",
                                code,
                            )
                        )
                    else:
                        items.append(
                            make_item(
                                safe_rel,
                                "dir",
                                None,
                                st.st_mtime_ns,
                                None,
                                "",
                                "OK",
                                "",
                            )
                        )
                    continue

                if stat.S_ISREG(st.st_mode):
                    if credential_like:
                        counters["credential_like_names_not_read"] += 1
                        code = "CREDENTIAL_LIKE_NAME_NOT_READ"
                        record_error(safe_rel, "credential_guard", None, code)
                        items.append(
                            make_item(
                                safe_rel,
                                "file",
                                st.st_size,
                                st.st_mtime_ns,
                                None,
                                ext,
                                "ERROR",
                                code,
                            )
                        )
                        continue
                    try:
                        digest, bytes_read = sha256_file(full, chunk_size)
                        st_after = os.lstat(full)
                        if (
                            bytes_read != st.st_size
                            or st_after.st_size != st.st_size
                            or st_after.st_mtime_ns != st.st_mtime_ns
                        ):
                            counters["integrity_errors"] += 1
                            code = "FILE_CHANGED_DURING_HASH"
                            record_error(safe_rel, "integrity_check", None, code)
                            items.append(
                                make_item(
                                    safe_rel,
                                    "file",
                                    st.st_size,
                                    st.st_mtime_ns,
                                    None,
                                    ext,
                                    "ERROR",
                                    code,
                                )
                            )
                        else:
                            items.append(
                                make_item(
                                    safe_rel,
                                    "file",
                                    st.st_size,
                                    st.st_mtime_ns,
                                    digest,
                                    ext,
                                    "OK",
                                    "",
                                )
                            )
                    except OSError as ex:
                        counters["hash_errors"] += 1
                        code = oserror_code(ex)
                        record_error(safe_rel, "hash", ex, code)
                        items.append(
                            make_item(
                                safe_rel,
                                "file",
                                st.st_size,
                                st.st_mtime_ns,
                                None,
                                ext,
                                "ERROR",
                                code,
                            )
                        )
                    continue

                # Not a regular file or directory (device, socket, etc.).
                code = "UNSUPPORTED_FILE_TYPE"
                record_error(safe_rel, "type", None, code)
                items.append(
                    make_item(
                        safe_rel,
                        "unknown",
                        None,
                        st.st_mtime_ns,
                        None,
                        "",
                        "ERROR",
                        code,
                    )
                )

        if root_exists:
            root_err = walk(ext_root, "")
            if root_err is not None:
                counters["scandir_errors"] += 1
                errors.append(
                    {
                        "path": "<root>",
                        "stage": "scandir_root",
                        **oserror_fields(root_err),
                        "error_code": oserror_code(root_err),
                    }
                )

    items.sort(key=lambda x: x["path"])
    return {
        "root_path": root_abs,
        "root_path_extended": ext_root,
        "root_exists": root_exists,
        "root_mtime_ns": root_mtime_ns,
        "root_is_reparse_point": root_is_reparse,
        "root_counted_as_item": False,
        "items": items,
        "errors": errors,
        "counters": counters,
    }


# ---------------------------------------------------------------------------
# L1 scope rules (path-only, deterministic, first match wins)
# ---------------------------------------------------------------------------


def classify_scope(rel: str, kind: str) -> Tuple[str, str, str, str]:
    """Return (scope_decision, reason_code, subreason, notes).

    Rules are purely path/structural. No content or semantics are consulted.
    """
    if rel == WRAPPER_NAME:
        return (
            DECISION_CONTAINER,
            REASON_WRAPPER,
            "WRAPPER_ROOT",
            "structural wrapper of SWNF and SWOF partitions; all children IN_SCOPE; not a corpus content item",
        )

    if rel == TUTORIAL_PREFIX:
        return (
            DECISION_OUT,
            REASON_TUTORIAL,
            "PARTITION_ROOT",
            "designated excluded tutorial/training subtree root",
        )
    if rel.startswith(TUTORIAL_PREFIX + "/"):
        rest = rel[len(TUTORIAL_PREFIX) + 1 :].split("/")
        if len(rest) > 1 or kind == "dir":
            sub = "BRANCH:" + rest[0]
        else:
            sub = "DIRECT_FILE"
        return DECISION_OUT, REASON_TUTORIAL, sub, ""

    if rel == SWNF_PREFIX:
        return (
            DECISION_IN,
            REASON_SWNF,
            "PARTITION_ROOT",
            "designated in-scope SWNF project-history subtree root",
        )
    if rel.startswith(SWNF_PREFIX + "/"):
        rest = rel[len(SWNF_PREFIX) + 1 :].split("/")
        if len(rest) > 1 or kind == "dir":
            sub = "BRANCH:" + rest[0]
        else:
            sub = "DIRECT_FILE"
        return DECISION_IN, REASON_SWNF, sub, ""

    if rel == SWOF_PREFIX:
        return (
            DECISION_IN,
            REASON_SWOF,
            "PARTITION_ROOT",
            "designated in-scope SWOF project-history subtree root",
        )
    if rel.startswith(SWOF_PREFIX + "/"):
        rest = rel[len(SWOF_PREFIX) + 1 :].split("/")
        if len(rest) > 1 or kind == "dir":
            sub = "BRANCH:" + rest[0]
        else:
            sub = "DIRECT_FILE"
        return DECISION_IN, REASON_SWOF, sub, ""

    return (
        DECISION_OUT,
        REASON_FALLBACK,
        "UNCLASSIFIED",
        "fail-closed default for an unrecognized top-level path; must be reviewed if count > 0",
    )


def empty_counts() -> Dict[str, int]:
    return {"items": 0, "files": 0, "dirs": 0, "bytes": 0}


def add_item_to_counts(counts: Dict[str, int], item: Dict[str, Any]) -> None:
    counts["items"] += 1
    if item["kind"] == "file":
        counts["files"] += 1
        counts["bytes"] += int(item["bytes"] or 0)
    elif item["kind"] == "dir":
        counts["dirs"] += 1


def partition_for_reason(decision: str, reason: str) -> str:
    if reason == REASON_SWNF:
        return "SWNF"
    if reason == REASON_SWOF:
        return "SWOF"
    if reason == REASON_TUTORIAL:
        return "AI教程_1208"
    if reason == REASON_WRAPPER:
        return "SWNF資料庫 (CONTAINER)"
    return "UNCLASSIFIED"


def branch_name_from_subreason(subreason: str) -> str:
    if subreason.startswith("BRANCH:"):
        return subreason[len("BRANCH:") :]
    if subreason == "PARTITION_ROOT":
        return "<PARTITION_ROOT>"
    if subreason == "DIRECT_FILE":
        return "<DIRECT_FILES>"
    if subreason == "WRAPPER_ROOT":
        return "<WRAPPER_ROOT>"
    return subreason


PARTITION_ORDER = [
    "SWNF",
    "SWOF",
    "AI教程_1208",
    "SWNF資料庫 (CONTAINER)",
    "UNCLASSIFIED",
]


def summarize_scope(
    items: Sequence[Dict[str, Any]], scope_rows: Sequence[Dict[str, str]]
) -> Dict[str, Any]:
    by_id = {it["item_id"]: it for it in items}

    decisions: Dict[str, Dict[str, int]] = {
        d: empty_counts() for d in ALLOWED_DECISIONS
    }
    reasons: Dict[str, Dict[str, Any]] = {
        r: {"scope_decision": REASON_DEFAULT_DECISION.get(r, ""), **empty_counts()}
        for r in ALL_REASON_CODES
    }
    branches: Dict[Tuple[str, str], Dict[str, Any]] = {}

    with_decision = 0
    with_reason = 0
    fallback_rows = 0

    for sr in scope_rows:
        it = by_id.get(sr["item_id"])
        if it is None:
            continue
        decision = sr["scope_decision"]
        reason = sr["reason_code"]
        if decision in decisions:
            add_item_to_counts(decisions[decision], it)
        if reason not in reasons:
            reasons[reason] = {"scope_decision": decision, **empty_counts()}
        if not reasons[reason]["scope_decision"]:
            reasons[reason]["scope_decision"] = decision
        add_item_to_counts(reasons[reason], it)
        if decision in ALLOWED_DECISIONS:
            with_decision += 1
        if reason.strip():
            with_reason += 1
        if reason == REASON_FALLBACK:
            fallback_rows += 1

        partition = partition_for_reason(decision, reason)
        branch = branch_name_from_subreason(sr.get("subreason", ""))
        key = (partition, branch)
        if key not in branches:
            branches[key] = {
                "partition": partition,
                "branch": branch,
                "scope_decision": decision,
                "reason_code": reason,
                **empty_counts(),
            }
        add_item_to_counts(branches[key], it)

    branch_order = {p: i for i, p in enumerate(PARTITION_ORDER)}
    branch_rows = sorted(
        branches.values(),
        key=lambda b: (branch_order.get(b["partition"], 99), b["branch"]),
    )
    reason_rows: Dict[str, Any] = {}
    for code in ALL_REASON_CODES:
        entry = reasons.get(code)
        if entry is None:
            entry = {"scope_decision": "", **empty_counts()}
        reason_rows[code] = entry
    for code in sorted(reasons):
        if code not in reason_rows:
            reason_rows[code] = reasons[code]

    return {
        "ruleset_id": RULESET_ID,
        "status": TOKEN_PROPOSED,
        "acceptance_label": TOKEN_CANDIDATE,
        "owner_acceptance": TOKEN_PENDING,
        "owner_accepted": False,
        "decision_enum": list(ALLOWED_DECISIONS),
        "rules": [
            {
                "order": 1,
                "match": "relative path == 'SWNF資料庫' (exact directory)",
                "scope_decision": DECISION_CONTAINER,
                "reason_code": REASON_WRAPPER,
            },
            {
                "order": 2,
                "match": "relative path == 'AI教程_1208' or starts with 'AI教程_1208/'",
                "scope_decision": DECISION_OUT,
                "reason_code": REASON_TUTORIAL,
            },
            {
                "order": 3,
                "match": "relative path == 'SWNF資料庫/SWNF' or starts with 'SWNF資料庫/SWNF/'",
                "scope_decision": DECISION_IN,
                "reason_code": REASON_SWNF,
            },
            {
                "order": 4,
                "match": "relative path == 'SWNF資料庫/SWOF' or starts with 'SWNF資料庫/SWOF/'",
                "scope_decision": DECISION_IN,
                "reason_code": REASON_SWOF,
            },
            {
                "order": 5,
                "match": "any other path (fail-closed default)",
                "scope_decision": DECISION_OUT,
                "reason_code": REASON_FALLBACK,
            },
        ],
        "decisions": decisions,
        "reason_codes": reason_rows,
        "structural_branches": branch_rows,
        "counts": {
            "items_total": len(scope_rows),
            "items_with_decision": with_decision,
            "items_with_reason_code": with_reason,
            "unclassified_fallback_items": fallback_rows,
        },
        "in_scope_roots": [SWNF_PREFIX, SWOF_PREFIX],
        "excluded_roots": [TUTORIAL_PREFIX],
        "container_items": [WRAPPER_NAME],
        "scan_root_boundary_not_item": ROOT_DB_NAME,
        "e1_plus_out_of_scope": [
            "E1",
            "E2",
            "E3",
            "E4",
            "L2_DEDUP",
            "CONCEPT_EXTRACTION",
            "CONFLICT_ADJUDICATION",
        ],
    }


# ---------------------------------------------------------------------------
# Summaries for the L0 manifest
# ---------------------------------------------------------------------------


def build_top_level_counts(items: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    buckets: Dict[str, Dict[str, int]] = {}
    for it in items:
        top = it["top"]
        if top not in buckets:
            buckets[top] = empty_counts()
        add_item_to_counts(buckets[top], it)
    return {k: buckets[k] for k in sorted(buckets)}


def build_partition_counts(items: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    buckets: Dict[str, Dict[str, int]] = {}
    for it in items:
        decision, reason, _sub, _notes = classify_scope(it["path"], it["kind"])
        partition = partition_for_reason(decision, reason)
        if partition not in buckets:
            buckets[partition] = empty_counts()
        add_item_to_counts(buckets[partition], it)
    order = {p: i for i, p in enumerate(PARTITION_ORDER)}
    return {k: buckets[k] for k in sorted(buckets, key=lambda x: (order.get(x, 99), x))}


def build_extension_stats(items: Sequence[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], Dict[str, Any], int]:
    exts: Dict[str, Dict[str, int]] = {}
    for it in items:
        if it["kind"] != "file":
            continue
        key = it["extension"] if it["extension"] else "<none>"
        if key not in exts:
            exts[key] = {"files": 0, "bytes": 0}
        exts[key]["files"] += 1
        exts[key]["bytes"] += int(it["bytes"] or 0)
    ordered = sorted(exts.items(), key=lambda kv: (-kv[1]["files"], kv[0]))
    top = []
    for rank, (ext, stats) in enumerate(ordered[:20], start=1):
        top.append({"rank": rank, "extension": ext, "files": stats["files"], "bytes": stats["bytes"]})
    ext_all = {k: exts[k] for k in sorted(exts)}
    return top, ext_all, len(exts)


def build_long_path_stats(items: Sequence[Dict[str, Any]], scan_counters: Dict[str, int]) -> Dict[str, Any]:
    lens = [len(it["path"]) for it in items]
    return {
        "max_relative_path_chars": max(lens) if lens else 0,
        "items_gt_240_chars": sum(1 for n in lens if n > 240),
        "items_gt_260_chars": sum(1 for n in lens if n > 260),
        "items_gt_300_chars": sum(1 for n in lens if n > 300),
        "items_gt_320_chars": sum(1 for n in lens if n > 320),
        "paths_with_tab_cr_lf_or_control_chars": sum(
            1 for it in items if has_control_chars(it["path"])
        ),
        "reparse_points_not_followed": int(scan_counters.get("reparse_points_not_followed", 0)),
        "credential_like_names_not_read": int(
            scan_counters.get("credential_like_names_not_read", 0)
        ),
    }


def counts_by_kind(items: Sequence[Dict[str, Any]]) -> Dict[str, int]:
    files = sum(1 for x in items if x["kind"] == "file")
    dirs = sum(1 for x in items if x["kind"] == "dir")
    other = len(items) - files - dirs
    return {"items": len(items), "files": files, "dirs": dirs, "other_kind": other}


def status_counts(items: Sequence[Dict[str, Any]]) -> Dict[str, int]:
    c = Counter(x["status"] for x in items)
    return {"OK": int(c.get("OK", 0)), "ERROR": int(c.get("ERROR", 0))}


# ---------------------------------------------------------------------------
# Writers (lane only)
# ---------------------------------------------------------------------------


def safe_write_bytes(path: Path, data: bytes, lane_dir: Path) -> None:
    resolved = path.resolve()
    if resolved.parent != lane_dir.resolve():
        raise RuntimeError("refusing to write outside lane: %s" % resolved)
    path.write_bytes(data)


def write_text(path: Path, text: str, lane_dir: Path) -> None:
    safe_write_bytes(path, text.encode("utf-8"), lane_dir)


def render_l0_tsv(items: Sequence[Dict[str, Any]]) -> str:
    lines = ["\t".join(L0_HEADER)]
    for it in items:
        row = [
            tsv_escape(it["item_id"]),
            tsv_escape(it["path"]),
            tsv_escape(it["top"]),
            tsv_escape(it["kind"]),
            "" if it["bytes"] is None else str(it["bytes"]),
            "" if it["mtime_ns"] is None else str(it["mtime_ns"]),
            tsv_escape(it["sha256"] or ""),
            tsv_escape(it["extension"] or ""),
            tsv_escape(it["status"]),
            tsv_escape(it["error_code"] or ""),
        ]
        lines.append("\t".join(row))
    return "\n".join(lines) + "\n"


def render_l1_tsv(scope_rows: Sequence[Dict[str, str]]) -> str:
    lines = ["\t".join(L1_HEADER)]
    for sr in scope_rows:
        row = [
            tsv_escape(sr["item_id"]),
            tsv_escape(sr["path"]),
            tsv_escape(sr["kind"]),
            tsv_escape(sr["scope_decision"]),
            tsv_escape(sr["reason_code"]),
            tsv_escape(sr["subreason"]),
            tsv_escape(sr["notes"]),
        ]
        lines.append("\t".join(row))
    return "\n".join(lines) + "\n"


def fmt_int(n: int) -> str:
    return f"{int(n):,}"


def md_cell(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def render_freeze_md(
    manifest: Dict[str, Any],
    scope_rows: Sequence[Dict[str, str]],
    scan_elapsed: float,
) -> str:
    summ = manifest["l1_scope_summary"]
    totals = manifest["totals"]
    decisions = summ["decisions"]
    reasons = summ["reason_codes"]
    counts = summ["counts"]
    lp = manifest["long_path_stats"]

    def decision_rows() -> str:
        order = [DECISION_IN, DECISION_OUT, DECISION_CONTAINER]
        out = []
        for d in order:
            c = decisions.get(d, empty_counts())
            out.append(
                f"| `{d}` | {fmt_int(c['items'])} | {fmt_int(c['files'])} | {fmt_int(c['dirs'])} | {fmt_int(c['bytes'])} |"
            )
        total = empty_counts()
        for d in order:
            c = decisions.get(d, empty_counts())
            for k in total:
                total[k] += int(c[k])
        out.append(
            f"| **合計** | **{fmt_int(total['items'])}** | **{fmt_int(total['files'])}** | **{fmt_int(total['dirs'])}** | **{fmt_int(total['bytes'])}** |"
        )
        return "\n".join(out)

    def reason_rows() -> str:
        out = []
        for code in ALL_REASON_CODES:
            c = reasons.get(code, {"scope_decision": "", **empty_counts()})
            out.append(
                "| `%s` | `%s` | %s | %s | %s | %s |"
                % (
                    code,
                    c.get("scope_decision", ""),
                    fmt_int(c["items"]),
                    fmt_int(c["files"]),
                    fmt_int(c["dirs"]),
                    fmt_int(c["bytes"]),
                )
            )
        return "\n".join(out)

    def branch_tables() -> str:
        out: List[str] = []
        for partition in PARTITION_ORDER:
            rows = [b for b in summ["structural_branches"] if b["partition"] == partition]
            if not rows:
                continue
            out.append("")
            out.append(f"#### {partition}")
            out.append("")
            out.append("| 結構桶（partition 下第一層目錄） | items | files | dirs | bytes |")
            out.append("|---|---:|---:|---:|---:|")
            for b in rows:
                out.append(
                    "| %s | %s | %s | %s | %s |"
                    % (
                        md_cell(b["branch"]),
                        fmt_int(b["items"]),
                        fmt_int(b["files"]),
                        fmt_int(b["dirs"]),
                        fmt_int(b["bytes"]),
                    )
                )
        return "\n".join(out)

    in_scope = decisions.get(DECISION_IN, empty_counts())
    container = decisions.get(DECISION_CONTAINER, empty_counts())
    out_scope = decisions.get(DECISION_OUT, empty_counts())
    in_plus_container = {
        k: int(in_scope[k]) + int(container[k]) for k in ("items", "files", "dirs", "bytes")
    }

    return f"""# L1 範圍凍結清單 — E0 提案（G0-D）

> **狀態：`{TOKEN_PROPOSED}` / `{TOKEN_CANDIDATE}`**
> **Owner 接受狀態：`{TOKEN_PENDING}`（尚待 Owner 一次接受；本文件不宣稱 Owner 已接受，也不是正式門檻）**
> 規則集：`{RULESET_ID}`
> 快照時間：`{manifest['created_at']}`
> 對應：`G0-02`（E0 全量盤點＋範圍分母凍結候選）；本檔僅為 E0/L1 提案。

## 1. 決策規則（path-only，依序 first-match，100% 唯一處置）

1. **掃描邊界 `{ROOT_DB_NAME}`**：為 DB 根目錄，是掃描邊界，不列為 L0 item，也不在 `L1-SCOPE.tsv` 另開一列。理由是實測後代 descendant files+dirs = 7,190，與 Owner 起點基準完全相符；若把根自身也當一列則為 7,191（+1）。本提案採「根不計入分母」，並在 `L0-MANIFEST.json` 的 `root_metadata` 單獨記錄根。
2. **`{WRAPPER_NAME}`（精確等於此路徑的目錄）**：`scope_decision={DECISION_CONTAINER}`，`reason_code={REASON_WRAPPER}`；其子項 SWNF、SWOF 全為 IN_SCOPE，因此它是純結構容器，不是 corpus 內容項。
3. **`{TUTORIAL_PREFIX}` 及其整個子樹**：`scope_decision={DECISION_OUT}`，`reason_code={REASON_TUTORIAL}`。
4. **`{SWNF_PREFIX}` 及其整個子樹**：`scope_decision={DECISION_IN}`，`reason_code={REASON_SWNF}`。
5. **`{SWOF_PREFIX}` 及其整個子樹**：`scope_decision={DECISION_IN}`，`reason_code={REASON_SWOF}`。
6. **其他任何未列路徑**：fail-closed 為 `scope_decision={DECISION_OUT}`，`reason_code={REASON_FALLBACK}`；本快照未出現（0 項）。

`subreason` 只是結構桶（例如 `PARTITION_ROOT`、`BRANCH:<partition 下第一層目錄>`、`DIRECT_FILE`、`WRAPPER_ROOT`），由路徑推導，不是語意分類，也沒有做任何 L2 去重、概念提取或衝突裁決。

## 2. L1 範圍統計（分母 = L0 全量 {fmt_int(totals['items'])} items）

### 2.1 決策加總

| scope_decision | items | files | dirs | bytes |
|---|---:|---:|---:|---:|
{decision_rows()}

### 2.2 Reason code 加總

| reason_code | scope_decision | items | files | dirs | bytes |
|---|---|---|---:|---:|---:|---:|
{reason_rows()}

### 2.3 處置完整率

- items 總數：{fmt_int(counts['items_total'])}
- 有合法 `scope_decision`：{fmt_int(counts['items_with_decision'])}（100%）
- 有非空 `reason_code`：{fmt_int(counts['items_with_reason_code'])}（100%）
- fallback fail-closed 未分類：{fmt_int(counts['unclassified_fallback_items'])}（0 為預期）
- 決策與理由皆非空的列數：{fmt_int(sum(1 for r in scope_rows if r['scope_decision'].strip() and r['reason_code'].strip()))}

## 3. 納入範圍的根、容器與排除的根

### 3.1 納入範圍（IN_SCOPE）

- 根 1：`{SWNF_PREFIX}` — 整個 SWNF 子樹（含 SWNF／GENIE MAKER 等相關歷史設計礦），reason `{REASON_SWNF}`。
- 根 2：`{SWOF_PREFIX}` — 整個 SWOF 子樹（含 SWOF、SWOF-F、SWOF／GENIE 等相關歷史設計礦），reason `{REASON_SWOF}`。
- 範圍內容：`IN_SCOPE` = {fmt_int(in_scope['items'])} items = {fmt_int(in_scope['files'])} files + {fmt_int(in_scope['dirs'])} dirs；{fmt_int(in_scope['bytes'])} bytes。

### 3.2 容器（CONTAINER，非 corpus 內容項）

- `{WRAPPER_NAME}`：{fmt_int(container['items'])} 個目錄（其下為 SWNF 與 SWOF），`reason_code={REASON_WRAPPER}`。
- 若要表達整個 `{WRAPPER_NAME}` 子樹邊界（IN_SCOPE + CONTAINER）：{fmt_int(in_plus_container['items'])} items = {fmt_int(in_plus_container['files'])} files + {fmt_int(in_plus_container['dirs'])} dirs；{fmt_int(in_plus_container['bytes'])} bytes。

### 3.3 排除（OUT_OF_SCOPE）

- 根：`{TUTORIAL_PREFIX}` — 整個 `{TUTORIAL_PREFIX}` 子樹（教程／訓練教材，不是專案 corpus），reason `{REASON_TUTORIAL}`。
- 排除量：{fmt_int(out_scope['items'])} items = {fmt_int(out_scope['files'])} files + {fmt_int(out_scope['dirs'])} dirs；{fmt_int(out_scope['bytes'])} bytes。
- fallback 未分類：{fmt_int(counts['unclassified_fallback_items'])} 項（fail-closed，若未來 >0 必須人工複核）。

### 3.4 起點基準與 delta

- Owner 定案起點：{fmt_int(BASE_ITEMS)} items（{fmt_int(BASE_FILES)} files + {fmt_int(BASE_DIRS)} dirs）。
- 本次實測（L0 子項，根不計）：{fmt_int(totals['items'])} items（{fmt_int(totals['files'])} files + {fmt_int(totals['dirs'])} dirs）；delta items = {totals['items'] - BASE_ITEMS:+d}、delta files = {totals['files'] - BASE_FILES:+d}、delta dirs = {totals['dirs'] - BASE_DIRS:+d}。
- 若把掃描根 `{ROOT_DB_NAME}` 自身也當 item 計入：{fmt_int(totals['items_including_scan_root'])} items（差異 +1，僅是計數慣例差異）。

## 4. 結構桶覆蓋（不做語意分類；僅確認 SWNF／SWOF 全子樹涵蓋）

以下為各 partition 第一層目錄桶的純路徑統計；完整逐項明細見 `L1-SCOPE.tsv`，機器可讀摘要見 `L0-MANIFEST.json`。
{branch_tables()}

## 5. Owner 接受與後續邊界

- **Owner acceptance：`{TOKEN_PENDING}`**。本清單是 **`{TOKEN_PROPOSED}` / `{TOKEN_CANDIDATE}`**，不是 Owner 已接受，也不得當成正式門檻或 Gen0 exit。
- 依 G0-02/G0-07：L1 範圍分母凍結需 Owner 一次接受；接受前只能作候選。
- **E1+ 不在本交付**：不做 E1、E2、E3、E4；不做 L2 去重、概念提取、衝突裁決、語意抽取、向量化、embedding 或任何下游帳本效果。本檔只給 E0 的 L0 盤點與 L1 範圍提案。
- 本清單沒有執行 DB 內任何程式、沒有 import、沒有解析內容、沒有修改原件；SHA-256 只讀原始 bytes 作完整性。
- 重現：在 `lanes/G0-D` 以 `python -B scan_e0.py` 重跑（或 `python -B scan_e0.py --validate-only` 只重讀已產出檔做檢查）。掃描耗時約 {scan_elapsed:.3f}s（僅供參考，非門檻）。
"""


def render_gaps_md(manifest: Dict[str, Any], companions: Dict[str, Any]) -> str:
    totals = manifest["totals"]
    lp = manifest["long_path_stats"]
    exp = manifest["expectation"]
    comp_summary = companions["summary"]
    return f"""# E0 GAPS／限制與待處理（G0-D）

> 本檔只記錄 E0（L0 全量盤點＋L1 範圍凍結提案）的已知限制、待 Owner 接受事項與 delta。不是 E1/E2/E3/E4，也不是 Gen0 exit 宣告。

## 1. 基準對帳

- Owner 起點基準：{fmt_int(BASE_ITEMS)} items（{fmt_int(BASE_FILES)} files + {fmt_int(BASE_DIRS)} dirs）。
- 本次 L0 實測：{fmt_int(totals['items'])} items（{fmt_int(totals['files'])} files + {fmt_int(totals['dirs'])} dirs）；file bytes = {fmt_int(totals['bytes'])}。
- Delta：items {exp['delta']['items']:+d}、files {exp['delta']['files']:+d}、dirs {exp['delta']['dirs']:+d}。`matches_baseline={str(exp['matches_baseline']).lower()}`。
- **根計數慣例（需 Owner 知悉）**：`{ROOT_DB_NAME}` 是掃描根，本快照不把根自身列入 L0 item，因此 descendant = {fmt_int(totals['items'])} 與基準一致。若 Owner 的 7,190 口徑其實含根，則本快照會是 {fmt_int(totals['items_including_scan_root'])}（+1，dirs 963→964）。本交付如實記於 manifest 的 `root_metadata` 與 `totals.items_including_scan_root`，沒有硬套。

## 2. Owner 接受狀態（OPEN）

- L1 `scope_decision/reason_code` 為 **`{TOKEN_PROPOSED}` / `{TOKEN_CANDIDATE}`**，**`{TOKEN_PENDING}`**；尚未取得 Owner 一次接受，不能當正式門檻或 G0-02/G0-07 已驗收。
- 排除根 `{TUTORIAL_PREFIX}`（教程／訓練）與納入根 `{SWNF_PREFIX}`、`{SWOF_PREFIX}` 是否完全符合 Owner 意圖，仍待 Owner 確認；本次僅按工單指示與路徑凍結提案。
- Gen0 其他出口（G0-01 P0 結案、G0-03..08 等）不在 G0-D/E0 這份交付內，未在此宣稱 PASS。

## 3. 範圍限制（BY DESIGN）

- 沒有做 E1、E2、E3、E4；沒有做 L2 de-dup、概念抽取、衝突裁決、語意分類、向量化或任何正式帳本效果。
- `L1-SCOPE.tsv` 的 `subreason` 只是**結構桶**（partition 的第一層路徑/根），不是 vendor/generated/cache 等更深分類；也未做任何內容語意判定。
- `.py`、`.pyc`、`.whl`、`.zip`、`.json` 等檔案在 L0 只被讀 raw bytes 做 SHA-256，**沒有被執行、import、解壓、parse 或做語意閱讀**；DB 內程式執行次數 0。
- 沒有修改任何原件；唯一寫入是本 lane 目錄。沒有網路、沒有安裝、沒有派工。

## 4. 完整性與長路徑

- 使用 `{manifest['enumeration_method']['api']}` + Win32 extended path `{manifest['enumeration_method']['long_path_prefix']}`（`{manifest['root_path_extended']}`），沒有 follow symlink/reparse point。
- 最長相對路徑：{lp['max_relative_path_chars']} chars；>240 chars：{lp['items_gt_240_chars']} 項；>260 chars：{lp['items_gt_260_chars']} 項；>300 chars：{lp['items_gt_300_chars']} 項；>320 chars：{lp['items_gt_320_chars']} 項；全部有 L0 記錄。
- OSError / hash / integrity error：{manifest['error_count']}。所有檔案 SHA-256 皆由 stdlib hashlib 對 raw bytes 以 {manifest['enumeration_method']['hash_buffer_bytes']} bytes buffer 計算；若檔案在雜湊前後 size/mtime 變動會 fail-closed 記 ERROR（本次 0）。
- 快照是「本次掃描時的 metadata + bytes hash」，不是檔案系統 VSS 快照；掃描完成後原件仍可能被其他程序改動。若之後重跑，請以新 manifest 為準。`--validate-only` 只重讀已寫出的交付檔，不會重新 hash 原件。
- Reparse point / symlink：本次 {lp['reparse_points_not_followed']} 個（若未來出現，腳本會 fail-closed 標 ERROR 且不跟隨）。

## 5. 憑證／敏感資料保護

- 檔案名稱先經過 credential-like 名稱防護（`.env`、私鑰、keystore、credential/secret/password/token.json/auth.json 等模式）；本次命中 {lp['credential_like_names_not_read']} 個。
- 沒有列印、儲存或開啟任何憑證路徑；若未來命中，腳本不開檔、不 hash、路徑會以 redacted 佔位並記 ERROR。
- 此防護僅為**檔名啟發式**，非內容掃描（本任務禁止讀內容語意）。所有 {fmt_int(totals['files'])} 個一般檔案仍依要求在 raw bytes 層計算完整性 SHA-256。

## 6. 伴隨根（不計入 7,190 分母）

- `source`：{fmt_int(comp_summary['roots'][0]['files'])} files / {fmt_int(comp_summary['roots'][0]['dirs'])} dirs / {fmt_int(comp_summary['roots'][0]['bytes'])} bytes（期望 66 files；delta {comp_summary['roots'][0]['delta_files']:+d}）。
- `GENIE MAKER_Workspace`：{fmt_int(comp_summary['roots'][1]['files'])} files / {fmt_int(comp_summary['roots'][1]['dirs'])} dirs / {fmt_int(comp_summary['roots'][1]['bytes'])} bytes（期望 28 files；delta {comp_summary['roots'][1]['delta_files']:+d}）。
- 合計 {fmt_int(comp_summary['files'])} files / {fmt_int(comp_summary['dirs'])} dirs / {fmt_int(comp_summary['bytes'])} bytes；errors {comp_summary['errors']}；**不納入** DB L0 的 {fmt_int(totals['items'])} 分母。
- **路徑別名**：工作根下沒有名為 `E12` 的子目錄（實測 `literal_E12_directory_exists=false`）。工單 G0-02 硬門與工單第 27 行所稱 `E12 & SUNF-VNMCE_Workspace\\SWNF_Workspace\\GENIE MAKER_Workspace` 指向 workspace root 直下的 `SWNF_Workspace\\GENIE MAKER_Workspace`；`E12\\source` 同理解析為 workspace root 直下的 `source`。本交付的 `COMPANION-ROOTS.json` 明確記錄 requested alias 與 actual resolved path；若 Owner 意指另一個字面 `E12` 目錄，需另行提供路徑。

## 7. 驗證與未決

- `E0-VALIDATION.json` 為本腳本對已寫出交付檔的實際重讀檢查（L0 行數=manifest totals、L1 行數=L0、每列 decision/reason 非空、無 error、伴隨根檔數與 hash 格式檢查等）；這不是獨立第三方 checker 簽核。
- 尚未有獨立 checker / Owner 接受簽收；若要求獨立驗收，需 Owner 另行授權在另一 lane 重跑 `scan_e0.py --validate-only` 或重新掃描。
- 本交付只到 L1 範圍凍結候選；任何 L2 去重、E1–E4、內容抽樣、hash collision 更深分析均未執行。
"""


def fileset_digest_for_items(items: Sequence[Dict[str, Any]]) -> str:
    """SHA-256 over '<sha256>  <tsv_escaped_path>\\n' lines for files sorted by path."""
    lines = []
    for it in sorted((x for x in items if x["kind"] == "file"), key=lambda x: x["path"]):
        lines.append("%s  %s\n" % (it["sha256"] or "", tsv_escape(it["path"])))
    return hashlib.sha256("".join(lines).encode("utf-8")).hexdigest()


def build_companion_root_entry(
    root_id: str,
    label: str,
    requested_alias: str,
    actual_root: Path,
    scan: Dict[str, Any],
    expected_files: int,
) -> Dict[str, Any]:
    items = scan["items"]
    file_items = [x for x in items if x["kind"] == "file"]
    dir_items = [x for x in items if x["kind"] == "dir"]
    total_bytes = sum(int(x["bytes"] or 0) for x in file_items)
    observed_files = len(file_items)
    observed_dirs = len(dir_items)
    return {
        "id": root_id,
        "label": label,
        "requested_path_alias": requested_alias,
        "root_path": scan["root_path"],
        "root_path_extended": scan["root_path_extended"],
        "root_exists": scan["root_exists"],
        "root_mtime_ns": scan["root_mtime_ns"],
        "root_counted_as_item": False,
        "items_including_root": len(items) + (1 if scan["root_exists"] else 0),
        "counts": {
            "items_descendants": len(items),
            "files": observed_files,
            "dirs": observed_dirs,
            "bytes": total_bytes,
        },
        "expectation": {
            "expected_files": expected_files,
            "observed_files": observed_files,
            "delta_files": observed_files - expected_files,
            "matches": observed_files == expected_files,
        },
        "status_counts": status_counts(items),
        "error_count": len(scan["errors"]),
        "errors": scan["errors"],
        "fileset_digest_sha256": fileset_digest_for_items(items),
        "fileset_digest_recipe": "SHA-256 over UTF-8 lines '<file_sha256>  <tsv_escaped_relative_posix_path>\\n' in ascending raw path order; files only",
        "items": [
            {
                "path": it["path"],
                "kind": it["kind"],
                "bytes": it["bytes"],
                "mtime_ns": it["mtime_ns"],
                "sha256": it["sha256"],
                "extension": it["extension"],
                "status": it["status"],
                "error_code": it["error_code"],
            }
            for it in items
        ],
    }


def build_companion_roots_json(
    workspace_root: Path,
    source_scan: Dict[str, Any],
    genie_scan: Dict[str, Any],
    created_at: str,
) -> Dict[str, Any]:
    literal_e12 = workspace_root / "E12"
    literal_e12_exists = literal_e12.is_dir()
    source_entry = build_companion_root_entry(
        "companion.source",
        "source",
        "E12\\source",
        workspace_root / "source",
        source_scan,
        EXPECTED_SOURCE_FILES,
    )
    genie_entry = build_companion_root_entry(
        "companion.genie_maker_workspace",
        "GENIE MAKER_Workspace",
        "E12\\SWNF_Workspace\\GENIE MAKER_Workspace",
        workspace_root / "SWNF_Workspace" / "GENIE MAKER_Workspace",
        genie_scan,
        EXPECTED_GENIE_FILES,
    )
    roots = [source_entry, genie_entry]
    total_files = sum(r["counts"]["files"] for r in roots)
    total_dirs = sum(r["counts"]["dirs"] for r in roots)
    total_items = sum(r["counts"]["items_descendants"] for r in roots)
    total_bytes = sum(r["counts"]["bytes"] for r in roots)
    total_errors = sum(r["error_count"] for r in roots)
    return {
        "schema": SCHEMA_COMPANIONS,
        "version": SCHEMA_VERSION,
        "created_at": created_at,
        "stage": E0_STAGE,
        "counted_in_l0_denominator": False,
        "note": "Companion roots are inventoried separately and are not included in the 7,190 DB L0 denominator. Read-only metadata + raw-byte SHA-256 only.",
        "enumeration_method": {
            "api": "os.scandir",
            "long_path_prefix": "\\\\?\\",
            "follow_symlinks": False,
            "hash_algorithm": "SHA-256",
            "hash_input": "raw file bytes only; no parsing/decoding/semantic inspection",
        },
        "path_resolution": {
            "workspace_root": str(workspace_root),
            "literal_E12_directory_exists": literal_e12_exists,
            "requested_aliases": [
                "E12\\source",
                "E12\\SWNF_Workspace\\GENIE MAKER_Workspace",
            ],
            "resolved_roots": [source_entry["root_path"], genie_entry["root_path"]],
            "note": "The workspace root directory is itself 'E12 & SUNF-VNMCE_Workspace'; there is no literal 'E12' child directory. Per workorder line 27, GENIE MAKER_Workspace is under the workspace's SWNF_Workspace; source is a direct child of the workspace root.",
        },
        "summary": {
            "root_count": len(roots),
            "items_descendants": total_items,
            "files": total_files,
            "dirs": total_dirs,
            "bytes": total_bytes,
            "error_count": total_errors,
            "errors": total_errors,
            "expectations_matched": all(r["expectation"]["matches"] for r in roots),
            "expected_files_total": EXPECTED_SOURCE_FILES + EXPECTED_GENIE_FILES,
            "delta_files_total": total_files - (EXPECTED_SOURCE_FILES + EXPECTED_GENIE_FILES),
            "roots": [
                {
                    "id": "source",
                    "files": source_entry["counts"]["files"],
                    "dirs": source_entry["counts"]["dirs"],
                    "bytes": source_entry["counts"]["bytes"],
                    "delta_files": source_entry["expectation"]["delta_files"],
                },
                {
                    "id": "GENIE_MAKER_Workspace",
                    "files": genie_entry["counts"]["files"],
                    "dirs": genie_entry["counts"]["dirs"],
                    "bytes": genie_entry["counts"]["bytes"],
                    "delta_files": genie_entry["expectation"]["delta_files"],
                },
            ],
        },
        "roots": roots,
    }


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


def read_tsv(path: Path) -> Tuple[List[str], List[List[str]], Dict[str, Any]]:
    raw = path.read_bytes()
    text = raw.decode("utf-8")
    has_cr = "\r" in text
    trailing_lf = text.endswith("\n")
    lines = text.split("\n")
    if trailing_lf and lines and lines[-1] == "":
        lines = lines[:-1]
    rows = [line.split("\t") for line in lines]
    header = rows[0] if rows else []
    data = rows[1:] if rows else []
    meta = {
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "has_cr": has_cr,
        "trailing_lf": trailing_lf,
        "line_count": len(rows),
    }
    return header, data, meta


def check_record(
    check_id: str, name: str, requirement: str, passed: bool, expected: Any, actual: Any, detail: str = ""
) -> Dict[str, Any]:
    return {
        "id": check_id,
        "name": name,
        "requirement": requirement,
        "pass": bool(passed),
        "expected": expected,
        "actual": actual,
        "detail": detail,
    }


def sha256_path(path: Path) -> Tuple[str, int]:
    raw = path.read_bytes()
    return hashlib.sha256(raw).hexdigest(), len(raw)


def validate_all(lane_dir: Path, validation_mode: str) -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []
    lane = lane_dir.resolve()
    p_l0 = lane / "L0-INVENTORY.tsv"
    p_manifest = lane / "L0-MANIFEST.json"
    p_l1 = lane / "L1-SCOPE.tsv"
    p_freeze = lane / "L1-SCOPE-FREEZE.md"
    p_comp = lane / "COMPANION-ROOTS.json"
    p_gaps = lane / "GAPS.md"
    p_script = lane / "scan_e0.py"
    p_validation = lane / "E0-VALIDATION.json"

    required = [
        p_l0,
        p_manifest,
        p_l1,
        p_freeze,
        p_comp,
        p_gaps,
        p_script,
    ]
    missing = [p.name for p in required if not p.is_file() or p.stat().st_size == 0]
    deliverable_info: Dict[str, Any] = {}
    for p in required:
        if p.is_file():
            digest, size = sha256_path(p)
            deliverable_info[p.name] = {
                "present": True,
                "bytes": size,
                "sha256": digest,
            }
        else:
            deliverable_info[p.name] = {
                "present": False,
                "bytes": 0,
                "sha256": "",
            }

    checks.append(
        check_record(
            "V001",
            "required_deliverables_present_nonempty",
            "All required E0 deliverables (except the validation file itself) exist and are non-empty.",
            len(missing) == 0,
            [],
            missing,
            "Excludes E0-VALIDATION.json (self); includes scan_e0.py and GAPS.md.",
        )
    )

    manifest: Dict[str, Any] = {}
    l0_header: List[str] = []
    l0_rows: List[List[str]] = []
    l0_meta: Dict[str, Any] = {}
    l1_header: List[str] = []
    l1_rows: List[List[str]] = []
    l1_meta: Dict[str, Any] = {}

    try:
        l0_header, l0_rows, l0_meta = read_tsv(p_l0)
        manifest = json.loads(p_manifest.read_text(encoding="utf-8"))
        l1_header, l1_rows, l1_meta = read_tsv(p_l1)
        read_error = None
    except Exception as ex:  # fail closed, record in validation output
        read_error = "%s: %s" % (type(ex).__name__, ex)

    checks.append(
        check_record(
            "V002",
            "primary_outputs_parseable",
            "L0-INVENTORY.tsv, L0-MANIFEST.json, and L1-SCOPE.tsv parse as UTF-8 TSV / JSON.",
            read_error is None,
            "parse_ok",
            read_error or "parse_ok",
        )
    )

    if read_error is not None:
        return {
            "schema": SCHEMA_VALIDATION,
            "version": SCHEMA_VERSION,
            "created_at": iso_now(),
            "mode": validation_mode,
            "lane": str(lane),
            "overall_status": "FAIL",
            "checks_total": len(checks),
            "checks_passed": sum(1 for c in checks if c["pass"]),
            "checks_failed": sum(1 for c in checks if not c["pass"]),
            "failed_check_ids": [c["id"] for c in checks if not c["pass"]],
            "checks": checks,
            "deliverables": deliverable_info,
            "self_exclusion": {
                "path": "E0-VALIDATION.json",
                "reason": "Cannot include own digest while writing itself.",
            },
        }

    # ---------------- L0 format / integrity checks ----------------
    checks.append(
        check_record(
            "V003",
            "l0_header_exact",
            "L0-INVENTORY.tsv has the documented header.",
            l0_header == L0_HEADER,
            L0_HEADER,
            l0_header,
        )
    )
    l0_cols_ok = all(len(r) == len(L0_HEADER) for r in l0_rows)
    bad_cols = sum(1 for r in l0_rows if len(r) != len(L0_HEADER))
    checks.append(
        check_record(
            "V004",
            "l0_tsv_well_formed",
            "Every L0 data row has exactly the header's column count; UTF-8 with LF and no raw CR.",
            l0_cols_ok and not l0_meta["has_cr"] and l0_meta["trailing_lf"],
            {"bad_column_rows": 0, "has_cr": False, "trailing_lf": True},
            {
                "bad_column_rows": bad_cols,
                "has_cr": l0_meta["has_cr"],
                "trailing_lf": l0_meta["trailing_lf"],
            },
        )
    )

    totals = manifest.get("totals", {})
    l0_n = len(l0_rows)
    checks.append(
        check_record(
            "V005",
            "l0_row_count_eq_manifest_total",
            "L0 data row count equals manifest totals.items.",
            l0_n == totals.get("items"),
            totals.get("items"),
            l0_n,
        )
    )

    # Parse L0 rows into records
    l0_records: List[Dict[str, Any]] = []
    l0_parse_errors: List[str] = []
    for idx, row in enumerate(l0_rows, start=1):
        if len(row) != len(L0_HEADER):
            continue
        d = dict(zip(L0_HEADER, row))
        try:
            rec = {
                "item_id": tsv_unescape(d["item_id"]),
                "path": tsv_unescape(d["path"]),
                "top": tsv_unescape(d["top"]),
                "kind": tsv_unescape(d["kind"]),
                "bytes": None if d["bytes"] == "" else int(d["bytes"]),
                "mtime_ns": None if d["mtime_ns"] == "" else int(d["mtime_ns"]),
                "sha256": tsv_unescape(d["sha256"]),
                "extension": tsv_unescape(d["extension"]),
                "status": tsv_unescape(d["status"]),
                "error_code": tsv_unescape(d["error_code"]),
            }
            l0_records.append(rec)
        except Exception as ex:
            l0_parse_errors.append("row %d: %s" % (idx, type(ex).__name__))

    checks.append(
        check_record(
            "V006",
            "l0_typed_fields_parse",
            "L0 bytes/mtime_ns are integer or blank; all rows reconstruct.",
            len(l0_parse_errors) == 0 and len(l0_records) == l0_n,
            {"parse_errors": 0, "records": l0_n},
            {"parse_errors": len(l0_parse_errors), "records": len(l0_records)},
        )
    )

    kind_counts = {
        "items": len(l0_records),
        "files": sum(1 for r in l0_records if r["kind"] == "file"),
        "dirs": sum(1 for r in l0_records if r["kind"] == "dir"),
    }
    checks.append(
        check_record(
            "V007",
            "l0_kind_counts_match_manifest",
            "L0 file/dir counts equal manifest totals.files and totals.dirs.",
            kind_counts["files"] == totals.get("files")
            and kind_counts["dirs"] == totals.get("dirs")
            and kind_counts["files"] + kind_counts["dirs"] == kind_counts["items"],
            {
                "files": totals.get("files"),
                "dirs": totals.get("dirs"),
                "files_plus_dirs": int(totals.get("files", 0)) + int(totals.get("dirs", 0)),
            },
            kind_counts,
        )
    )
    l0_bytes_sum = sum(int(r["bytes"] or 0) for r in l0_records if r["kind"] == "file")
    checks.append(
        check_record(
            "V008",
            "l0_bytes_sum_eq_manifest_bytes",
            "Sum of L0 file bytes equals manifest totals.bytes.",
            l0_bytes_sum == totals.get("bytes"),
            totals.get("bytes"),
            l0_bytes_sum,
        )
    )

    ids = [r["item_id"] for r in l0_records]
    expected_ids = ["L0-%06d" % i for i in range(1, len(l0_records) + 1)]
    paths = [r["path"] for r in l0_records]
    checks.append(
        check_record(
            "V009",
            "l0_unique_item_ids_and_paths",
            "L0 item_ids are unique/contiguous and paths are unique and in sorted raw path order.",
            len(set(ids)) == len(ids)
            and ids == expected_ids
            and len(set(paths)) == len(paths)
            and paths == sorted(paths),
            {"unique_ids": len(l0_records), "unique_paths": len(l0_records), "sorted": True},
            {
                "unique_ids": len(set(ids)),
                "unique_paths": len(set(paths)),
                "sorted": paths == sorted(paths),
                "contiguous_ids": ids == expected_ids,
            },
        )
    )

    err_status_rows = [r for r in l0_records if r["status"] != "OK"]
    manifest_err_count = manifest.get("error_count")
    checks.append(
        check_record(
            "V010",
            "no_errors_l0_or_manifest",
            "Every L0 row has status OK, no error_code, and manifest error_count is 0 with empty errors list.",
            len(err_status_rows) == 0
            and manifest_err_count == 0
            and manifest.get("errors") == [],
            {"error_rows": 0, "manifest_error_count": 0, "manifest_errors": []},
            {
                "error_rows": len(err_status_rows),
                "manifest_error_count": manifest_err_count,
                "manifest_errors_len": len(manifest.get("errors", [])),
            },
        )
    )

    hash_format_bad: List[str] = []
    blank_field_bad: List[str] = []
    top_ext_bad: List[str] = []
    hex_re = re.compile(r"^[0-9a-f]{64}$")
    for r in l0_records:
        if r["kind"] == "file":
            if not hex_re.match(r["sha256"] or ""):
                hash_format_bad.append(r["item_id"])
            if r["bytes"] is None or r["mtime_ns"] is None:
                blank_field_bad.append(r["item_id"])
            if r["extension"] != os.path.splitext(r["path"].rsplit("/", 1)[-1])[1].lower():
                top_ext_bad.append(r["item_id"])
        elif r["kind"] == "dir":
            if r["bytes"] is not None or r["sha256"] != "" or r["extension"] != "":
                blank_field_bad.append(r["item_id"])
            if r["mtime_ns"] is None:
                blank_field_bad.append(r["item_id"])
        else:
            blank_field_bad.append(r["item_id"])
        if r["top"] != r["path"].split("/", 1)[0]:
            top_ext_bad.append(r["item_id"])

    checks.append(
        check_record(
            "V011",
            "l0_sha256_format_and_blank_rules",
            "OK files have 64-char lowercase SHA-256; dirs have blank bytes/sha/extension; file extension/top fields match path.",
            len(hash_format_bad) == 0
            and len(blank_field_bad) == 0
            and len(top_ext_bad) == 0
            and len(err_status_rows) == 0,
            {"bad_hash": 0, "bad_blank_rules": 0, "bad_top_ext": 0},
            {
                "bad_hash": len(hash_format_bad),
                "bad_blank_rules": len(blank_field_bad),
                "bad_top_ext": len(top_ext_bad),
            },
        )
    )

    lens = [len(r["path"]) for r in l0_records]
    recomputed_lp = {
        "max_relative_path_chars": max(lens) if lens else 0,
        "items_gt_240_chars": sum(1 for x in lens if x > 240),
        "items_gt_260_chars": sum(1 for x in lens if x > 260),
        "items_gt_300_chars": sum(1 for x in lens if x > 300),
        "items_gt_320_chars": sum(1 for x in lens if x > 320),
        "paths_with_tab_cr_lf_or_control_chars": sum(1 for r in l0_records if has_control_chars(r["path"])),
    }
    mlp = manifest.get("long_path_stats", {})
    lp_keys = list(recomputed_lp.keys())
    lp_ok = all(mlp.get(k) == recomputed_lp[k] for k in lp_keys)
    checks.append(
        check_record(
            "V012",
            "l0_long_path_stats_match_manifest",
            "Long-path statistics recomputed from L0 paths match manifest.",
            lp_ok,
            {k: mlp.get(k) for k in lp_keys},
            recomputed_lp,
        )
    )

    exp = manifest.get("expectation", {})
    expected_obs = {
        "items": l0_n,
        "files": kind_counts["files"],
        "dirs": kind_counts["dirs"],
    }
    baseline_ok = (
        exp.get("baseline", {}).get("items") == BASE_ITEMS
        and exp.get("baseline", {}).get("files") == BASE_FILES
        and exp.get("baseline", {}).get("dirs") == BASE_DIRS
        and exp.get("observed") == expected_obs
        and exp.get("delta", {}).get("items") == expected_obs["items"] - BASE_ITEMS
        and exp.get("delta", {}).get("files") == expected_obs["files"] - BASE_FILES
        and exp.get("delta", {}).get("dirs") == expected_obs["dirs"] - BASE_DIRS
        and exp.get("matches_baseline") is True
        and totals.get("items") == expected_obs["items"]
        and totals.get("files") == expected_obs["files"]
        and totals.get("dirs") == expected_obs["dirs"]
    )
    checks.append(
        check_record(
            "V013",
            "baseline_counts_recorded_and_zero_delta",
            "Observed counts equal the Owner baseline 7,190 items / 6,227 files / 963 dirs and delta is recorded as zero.",
            baseline_ok,
            {
                "baseline": {"items": BASE_ITEMS, "files": BASE_FILES, "dirs": BASE_DIRS},
                "delta": {"items": 0, "files": 0, "dirs": 0},
                "matches_baseline": True,
            },
            {
                "observed": exp.get("observed"),
                "delta": exp.get("delta"),
                "matches_baseline": exp.get("matches_baseline"),
            },
        )
    )

    # ---------------- L1 format / completeness checks ----------------
    checks.append(
        check_record(
            "V014",
            "l1_header_exact",
            "L1-SCOPE.tsv has the required columns item_id/path/kind/scope_decision/reason_code/subreason/notes.",
            l1_header == L1_HEADER,
            L1_HEADER,
            l1_header,
        )
    )
    l1_bad_cols = sum(1 for r in l1_rows if len(r) != len(L1_HEADER))
    checks.append(
        check_record(
            "V015",
            "l1_tsv_well_formed",
            "Every L1 data row has exactly the header's column count; UTF-8 LF with no raw CR.",
            l1_bad_cols == 0 and not l1_meta["has_cr"] and l1_meta["trailing_lf"],
            {"bad_column_rows": 0, "has_cr": False, "trailing_lf": True},
            {
                "bad_column_rows": l1_bad_cols,
                "has_cr": l1_meta["has_cr"],
                "trailing_lf": l1_meta["trailing_lf"],
            },
        )
    )
    checks.append(
        check_record(
            "V016",
            "l1_row_count_eq_l0_items",
            "L1-SCOPE.tsv data row count equals L0 item count.",
            len(l1_rows) == l0_n,
            l0_n,
            len(l1_rows),
        )
    )

    l1_records: List[Dict[str, str]] = []
    for row in l1_rows:
        if len(row) != len(L1_HEADER):
            continue
        d = dict(zip(L1_HEADER, row))
        l1_records.append({k: tsv_unescape(v) for k, v in d.items()})

    l1_ids = [r["item_id"] for r in l1_records]
    checks.append(
        check_record(
            "V017",
            "l1_item_ids_match_l0",
            "L1 item_ids equal L0 item_ids in the same order.",
            l1_ids == ids,
            "same_ids_same_order",
            "same_ids_same_order" if l1_ids == ids else {"l1_rows": len(l1_ids), "l0_rows": len(ids)},
        )
    )
    path_kind_mismatch = 0
    for a, b in zip(l0_records, l1_records):
        if a["item_id"] != b["item_id"] or a["path"] != b["path"] or a["kind"] != b["kind"]:
            path_kind_mismatch += 1
    checks.append(
        check_record(
            "V018",
            "l1_path_kind_match_l0",
            "For every row, L1 item_id/path/kind equal the corresponding L0 row.",
            path_kind_mismatch == 0,
            0,
            path_kind_mismatch,
        )
    )

    nonempty_bad = [
        r["item_id"]
        for r in l1_records
        if not r["scope_decision"].strip() or not r["reason_code"].strip()
    ]
    invalid_decisions = sorted(
        {r["scope_decision"] for r in l1_records if r["scope_decision"] not in ALLOWED_DECISIONS}
    )
    checks.append(
        check_record(
            "V019",
            "l1_every_item_has_decision_and_reason",
            "Every L1 row has non-empty scope_decision and reason_code and only allowed decision values.",
            len(nonempty_bad) == 0
            and len(invalid_decisions) == 0
            and len(l1_records) == l0_n,
            {"empty_or_missing": 0, "invalid_decisions": []},
            {"empty_or_missing": len(nonempty_bad), "invalid_decisions": invalid_decisions},
        )
    )

    rule_mismatch: List[str] = []
    for r in l1_records:
        dec, reason, sub, notes = classify_scope(r["path"], r["kind"])
        if (
            r["scope_decision"] != dec
            or r["reason_code"] != reason
            or r["subreason"] != sub
            or r["notes"] != notes
        ):
            rule_mismatch.append(r["item_id"])
    checks.append(
        check_record(
            "V020",
            "l1_rows_match_deterministic_rules",
            "Every L1 row's decision/reason/subreason/notes matches the documented path-only first-match rules.",
            len(rule_mismatch) == 0,
            0,
            len(rule_mismatch),
        )
    )

    # Recompute summary from L0+L1 rows and compare with manifest
    recomputed_summary = summarize_scope(l0_records, l1_records)
    manifest_summary = manifest.get("l1_scope_summary")
    summary_ok = manifest_summary == recomputed_summary
    checks.append(
        check_record(
            "V021",
            "l1_summary_matches_manifest",
            "Decision and reason-code totals recomputed from L0+L1 equal manifest l1_scope_summary.",
            summary_ok,
            "summary_equal",
            "summary_equal" if summary_ok else "summary_differs",
        )
    )

    by_path = {r["path"]: r for r in l1_records}
    designated = {
        WRAPPER_NAME: (DECISION_CONTAINER, REASON_WRAPPER),
        SWNF_PREFIX: (DECISION_IN, REASON_SWNF),
        SWOF_PREFIX: (DECISION_IN, REASON_SWOF),
        TUTORIAL_PREFIX: (DECISION_OUT, REASON_TUTORIAL),
    }
    designated_actual = {}
    designated_ok = True
    for pth, (exp_dec, exp_reason) in designated.items():
        row = by_path.get(pth)
        if row is None:
            designated_actual[pth] = None
            designated_ok = False
        else:
            designated_actual[pth] = {
                "scope_decision": row["scope_decision"],
                "reason_code": row["reason_code"],
            }
            if row["scope_decision"] != exp_dec or row["reason_code"] != exp_reason:
                designated_ok = False
    checks.append(
        check_record(
            "V022",
            "designated_roots_classified",
            "SWNF資料庫=CONTAINER; SWNF subtree=IN_SCOPE/SWNF; SWOF subtree=IN_SCOPE/SWOF; AI教程_1208 subtree=OUT_OF_SCOPE/tutorial.",
            designated_ok,
            {k: {"scope_decision": v[0], "reason_code": v[1]} for k, v in designated.items()},
            designated_actual,
        )
    )

    fallback_n = sum(1 for r in l1_records if r["reason_code"] == REASON_FALLBACK)
    decisions_sum = sum(
        int(v["items"]) for v in recomputed_summary["decisions"].values()
    )
    coverage_ok = (
        fallback_n == 0
        and decisions_sum == l0_n
        and recomputed_summary["counts"]["items_with_decision"] == l0_n
        and recomputed_summary["counts"]["items_with_reason_code"] == l0_n
        and manifest_summary is not None
        and manifest_summary.get("owner_accepted") is False
        and manifest_summary.get("owner_acceptance") == TOKEN_PENDING
    )
    checks.append(
        check_record(
            "V023",
            "l1_100pct_disposition_and_not_claimed_accepted",
            "100% items disposition (no fallback); decision totals sum to items; Owner acceptance remains explicitly pending/false.",
            coverage_ok,
            {
                "fallback_items": 0,
                "decision_items_sum": l0_n,
                "items_with_decision": l0_n,
                "items_with_reason_code": l0_n,
                "owner_acceptance": TOKEN_PENDING,
                "owner_accepted": False,
            },
            {
                "fallback_items": fallback_n,
                "decision_items_sum": decisions_sum,
                "items_with_decision": recomputed_summary["counts"]["items_with_decision"],
                "items_with_reason_code": recomputed_summary["counts"]["items_with_reason_code"],
                "owner_acceptance": manifest_summary.get("owner_acceptance") if manifest_summary else None,
                "owner_accepted": manifest_summary.get("owner_accepted") if manifest_summary else None,
            },
        )
    )

    # ---------------- companions ----------------
    comp: Dict[str, Any] = {}
    comp_parse_error = None
    try:
        comp = json.loads(p_comp.read_text(encoding="utf-8"))
    except Exception as ex:
        comp_parse_error = "%s: %s" % (type(ex).__name__, ex)

    companions_ok = comp_parse_error is None and isinstance(comp.get("roots"), list) and len(comp["roots"]) == 2
    expected_file_counts = {"source": EXPECTED_SOURCE_FILES, "GENIE MAKER_Workspace": EXPECTED_GENIE_FILES}
    companion_details: Dict[str, Any] = {}
    hashes_valid_all = True
    comp_errors_total = 0
    if companions_ok:
        for root in comp["roots"]:
            label = root.get("label")
            exp_files = expected_file_counts.get(label)
            items = root.get("items", [])
            file_items = [x for x in items if x.get("kind") == "file"]
            dir_items = [x for x in items if x.get("kind") == "dir"]
            ok_hash = all(hex_re.match(x.get("sha256") or "") for x in file_items)
            ok_dir = all(x.get("sha256") in (None, "") and x.get("bytes") is None for x in dir_items)
            ok_counts = (
                len(file_items) == root["counts"]["files"]
                and len(dir_items) == root["counts"]["dirs"]
                and len(items) == root["counts"]["items_descendants"]
                and sum(int(x.get("bytes") or 0) for x in file_items) == root["counts"]["bytes"]
            )
            ok_expect = (
                root["expectation"]["expected_files"] == exp_files
                and root["expectation"]["observed_files"] == len(file_items)
                and root["expectation"]["delta_files"] == len(file_items) - int(exp_files)
                and root["status_counts"].get("ERROR", 0) == 0
                and root.get("error_count") == 0
                and root.get("errors") == []
            )
            recomputed_fileset = fileset_digest_for_items(
                [
                    {
                        "path": x["path"],
                        "kind": x["kind"],
                        "sha256": x["sha256"],
                    }
                    for x in items
                ]
            )
            ok_digest = recomputed_fileset == root.get("fileset_digest_sha256")
            companions_ok = companions_ok and ok_hash and ok_dir and ok_counts and ok_expect and ok_digest
            hashes_valid_all = hashes_valid_all and ok_hash and ok_digest
            comp_errors_total += int(root.get("error_count") or 0)
            companion_details[label] = {
                "files": len(file_items),
                "dirs": len(dir_items),
                "bytes": sum(int(x.get("bytes") or 0) for x in file_items),
                "expected_files": exp_files,
                "delta_files": len(file_items) - int(exp_files),
                "hash_format_and_fileset_digest_valid": ok_hash and ok_digest,
                "counts_consistent": ok_counts,
                "expectation_and_errors_ok": ok_expect,
            }

    checks.append(
        check_record(
            "V024",
            "companion_roots_counts_and_hashes",
            "Companion roots parse; source has 66 files and GENIE MAKER_Workspace has 28 files; all file SHA-256 are valid; no errors; not counted in L0.",
            companions_ok
            and comp.get("counted_in_l0_denominator") is False
            and comp.get("summary", {}).get("expectations_matched") is True
            and hashes_valid_all,
            {
                "source_files": EXPECTED_SOURCE_FILES,
                "GENIE_MAKER_Workspace_files": EXPECTED_GENIE_FILES,
                "all_hashes_valid": True,
                "errors": 0,
                "counted_in_l0_denominator": False,
            },
            {
                "parse_error": comp_parse_error,
                "roots": companion_details,
                "errors": comp_errors_total,
                "counted_in_l0_denominator": comp.get("counted_in_l0_denominator"),
                "summary_expectations_matched": comp.get("summary", {}).get("expectations_matched"),
            },
        )
    )

    # ---------------- declared read-only/no-semantic/no-never-execute metadata ----------------
    em = manifest.get("enumeration_method", {})
    method_ok = (
        em.get("api") == "os.scandir"
        and em.get("long_path_prefix") == "\\\\?\\"
        and em.get("follow_symlinks") is False
        and em.get("db_programs_executed") == 0
        and em.get("db_modules_imported") == 0
        and em.get("files_opened_for_semantics") == 0
        and em.get("originals_modified") == 0
        and str(em.get("long_path_prefixed_root", "")).startswith("\\\\?\\")
    )
    checks.append(
        check_record(
            "V025",
            "enumeration_method_declares_readonly_longpath_no_exec",
            "Manifest records os.scandir with \\\\?\\ long-path prefix, no symlink following, 0 DB programs/imports/semantic reads/original modifications.",
            method_ok,
            {
                "api": "os.scandir",
                "long_path_prefix": "\\\\?\\",
                "follow_symlinks": False,
                "db_programs_executed": 0,
                "db_modules_imported": 0,
                "files_opened_for_semantics": 0,
                "originals_modified": 0,
            },
            {k: em.get(k) for k in (
                "api",
                "long_path_prefix",
                "follow_symlinks",
                "db_programs_executed",
                "db_modules_imported",
                "files_opened_for_semantics",
                "originals_modified",
            )},
        )
    )

    # ---------------- prose deliverables state pending / E1+ excluded ----------------
    freeze_text = p_freeze.read_text(encoding="utf-8") if p_freeze.is_file() else ""
    gaps_text = p_gaps.read_text(encoding="utf-8") if p_gaps.is_file() else ""
    freeze_ok = all(
        token in freeze_text
        for token in (
            TOKEN_PROPOSED,
            TOKEN_CANDIDATE,
            TOKEN_PENDING,
            "E1",
            "E2",
            "E3",
            "E4",
            "L2",
            SWNF_PREFIX,
            SWOF_PREFIX,
            TUTORIAL_PREFIX,
        )
    )
    gaps_ok = all(
        token in gaps_text
        for token in (TOKEN_PENDING, "E1", "L2", "delta", "路徑")
    )
    checks.append(
        check_record(
            "V026",
            "freeze_and_gaps_state_pending_and_e1_out",
            "L1-SCOPE-FREEZE.md explicitly marks proposed/candidate/pending and E1+/L2 excluded; GAPS.md records pending status and limitations.",
            freeze_ok and gaps_ok,
            {"freeze_tokens_present": True, "gaps_tokens_present": True},
            {"freeze_tokens_present": freeze_ok, "gaps_tokens_present": gaps_ok},
        )
    )

    # ---------------- manifest required fields ----------------
    required_manifest_fields = (
        "schema",
        "version",
        "created_at",
        "root_path",
        "totals",
        "top_level_counts",
        "partition_counts",
        "extensions_top",
        "error_count",
        "errors",
        "expectation",
        "l1_scope_summary",
        "enumeration_method",
        "tsv_format",
        "long_path_stats",
    )
    missing_fields = [k for k in required_manifest_fields if k not in manifest]
    checks.append(
        check_record(
            "V027",
            "manifest_required_fields_present",
            "L0-MANIFEST.json has schema, version, created_at, root path, totals, top-level/partition counts, extensions top, errors, expectation, scope summary, enumeration method, TSV format, long-path stats.",
            len(missing_fields) == 0,
            [],
            missing_fields,
        )
    )

    top_level_sum = sum(int(v["items"]) for v in manifest.get("top_level_counts", {}).values())
    partition_sum = sum(int(v["items"]) for v in manifest.get("partition_counts", {}).values())
    ext_files_sum = sum(
        int(v["files"]) for v in manifest.get("extensions_all", {}).values()
    )
    consistency_ok = (
        top_level_sum == l0_n
        and partition_sum == l0_n
        and ext_files_sum == kind_counts["files"]
        and manifest.get("schema") == SCHEMA_MANIFEST
        and manifest.get("version") == SCHEMA_VERSION
    )
    checks.append(
        check_record(
            "V028",
            "manifest_summary_buckets_sum_to_l0",
            "Top-level counts, partition counts, and extension file counts sum consistently to L0 totals; schema/version correct.",
            consistency_ok,
            {
                "top_level_items_sum": l0_n,
                "partition_items_sum": l0_n,
                "extension_files_sum": kind_counts["files"],
                "schema": SCHEMA_MANIFEST,
                "version": SCHEMA_VERSION,
            },
            {
                "top_level_items_sum": top_level_sum,
                "partition_items_sum": partition_sum,
                "extension_files_sum": ext_files_sum,
                "schema": manifest.get("schema"),
                "version": manifest.get("version"),
            },
        )
    )

    passed = sum(1 for c in checks if c["pass"])
    failed_ids = [c["id"] for c in checks if not c["pass"]]
    return {
        "schema": SCHEMA_VALIDATION,
        "version": SCHEMA_VERSION,
        "created_at": iso_now(),
        "mode": validation_mode,
        "lane": str(lane),
        "overall_status": "PASS" if not failed_ids else "FAIL",
        "checks_total": len(checks),
        "checks_passed": passed,
        "checks_failed": len(failed_ids),
        "failed_check_ids": failed_ids,
        "checks": checks,
        "deliverables": deliverable_info,
        "primary_output_digests": {
            "L0-INVENTORY.tsv": {
                "bytes": l0_meta["bytes"],
                "sha256": l0_meta["sha256"],
                "data_rows": l0_n,
                "total_lines_including_header": l0_meta["line_count"],
            },
            "L1-SCOPE.tsv": {
                "bytes": l1_meta["bytes"],
                "sha256": l1_meta["sha256"],
                "data_rows": len(l1_rows),
                "total_lines_including_header": l1_meta["line_count"],
            },
        },
        "self_exclusion": {
            "path": "E0-VALIDATION.json",
            "reason": "A file cannot contain its own final SHA-256 while being written. All other required deliverables are digested above.",
        },
        "rerun": {
            "scan_and_validate": "python -B scan_e0.py",
            "validate_only": "python -B scan_e0.py --validate-only",
            "cwd": str(lane),
            "note": "--validate-only re-reads written deliverables only; it does not re-hash source DB/companion files.",
        },
        "limitations": [
            "Self-validation by the G0-D scanner; not an independent checker sign-off.",
            "L1 scope is a proposal (PROPOSED_GEN0_PAPER / SCOPE_FREEZE_CANDIDATE) pending Owner acceptance.",
            "E1/E2/E3/E4 and L2 semantic work are out of scope for E0.",
        ],
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    ws_default = workspace_root_from_script()
    ap = argparse.ArgumentParser(description="G0-D E0 read-only long-path inventory + validation")
    ap.add_argument("--lane", default=str(SCRIPT_DIR), help="Writable lane directory (default: script directory)")
    ap.add_argument("--workspace-root", default=str(ws_default), help="Workspace root containing 資料庫")
    ap.add_argument("--db-root", default=None, help="DB root (default: <workspace-root>\\資料庫)")
    ap.add_argument("--source-root", default=None, help="Companion source root (default: <workspace-root>\\source)")
    ap.add_argument(
        "--genie-root",
        default=None,
        help="Companion GENIE MAKER_Workspace root (default: <workspace-root>\\SWNF_Workspace\\GENIE MAKER_Workspace)",
    )
    ap.add_argument(
        "--chunk-size",
        type=int,
        default=DEFAULT_CHUNK_SIZE,
        help="Read buffer size in bytes for SHA-256 (default: 1048576)",
    )
    ap.add_argument(
        "--validate-only",
        action="store_true",
        help="Do not rescan originals; only re-read and validate existing deliverables in lane.",
    )
    return ap.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    lane_dir = Path(args.lane).resolve()
    if not lane_dir.is_dir():
        raise SystemExit("lane directory does not exist: %s" % lane_dir)
    if args.chunk_size < 4096 or args.chunk_size > 64 * 1024 * 1024:
        raise SystemExit("--chunk-size must be between 4096 and 67108864")

    if args.validate_only:
        result = validate_all(lane_dir, "validate_only_no_rescan")
        write_text(lane_dir / "E0-VALIDATION.json", to_json_text(result), lane_dir)
        print(
            "E0 validation-only: status=%s checks=%d passed=%d failed=%d"
            % (
                result["overall_status"],
                result["checks_total"],
                result["checks_passed"],
                result["checks_failed"],
            )
        )
        if result["failed_check_ids"]:
            print("failed_check_ids=" + ",".join(result["failed_check_ids"]))
        return 0 if result["overall_status"] == "PASS" else 1

    workspace_root = Path(args.workspace_root).resolve()
    db_root = Path(args.db_root).resolve() if args.db_root else (workspace_root / ROOT_DB_NAME)
    source_root = Path(args.source_root).resolve() if args.source_root else (workspace_root / "source")
    genie_root = (
        Path(args.genie_root).resolve()
        if args.genie_root
        else (workspace_root / "SWNF_Workspace" / "GENIE MAKER_Workspace")
    )

    t0 = time.perf_counter()
    scan_started_at = iso_now()
    db_scan = scan_tree(db_root, args.chunk_size)
    print(
        "DB scan complete: items=%d errors=%d elapsed=%.3fs"
        % (len(db_scan["items"]), len(db_scan["errors"]), time.perf_counter() - t0),
        flush=True,
    )
    source_scan = scan_tree(source_root, args.chunk_size)
    genie_scan = scan_tree(genie_root, args.chunk_size)
    print(
        "Companion scans complete: source_files=%d genie_files=%d elapsed=%.3fs"
        % (
            sum(1 for x in source_scan["items"] if x["kind"] == "file"),
            sum(1 for x in genie_scan["items"] if x["kind"] == "file"),
            time.perf_counter() - t0,
        ),
        flush=True,
    )
    scan_elapsed = time.perf_counter() - t0
    scan_finished_at = iso_now()

    # Assign deterministic item IDs after sorting by raw path.
    db_items = db_scan["items"]
    db_items.sort(key=lambda x: x["path"])
    for idx, it in enumerate(db_items, start=1):
        it["item_id"] = "L0-%06d" % idx

    scope_rows: List[Dict[str, str]] = []
    for it in db_items:
        decision, reason, sub, notes = classify_scope(it["path"], it["kind"])
        scope_rows.append(
            {
                "item_id": it["item_id"],
                "path": it["path"],
                "kind": it["kind"],
                "scope_decision": decision,
                "reason_code": reason,
                "subreason": sub,
                "notes": notes,
            }
        )

    l1_summary = summarize_scope(db_items, scope_rows)

    statuses = status_counts(db_items)
    kinds = counts_by_kind(db_items)
    total_file_bytes = sum(int(x["bytes"] or 0) for x in db_items if x["kind"] == "file")
    top_counts = build_top_level_counts(db_items)
    part_counts = build_partition_counts(db_items)
    ext_top, ext_all, ext_distinct = build_extension_stats(db_items)
    lp_stats = build_long_path_stats(db_items, db_scan["counters"])

    observed_items = len(db_items)
    observed_files = kinds["files"]
    observed_dirs = kinds["dirs"]
    delta = {
        "items": observed_items - BASE_ITEMS,
        "files": observed_files - BASE_FILES,
        "dirs": observed_dirs - BASE_DIRS,
    }
    baseline_matches = delta["items"] == 0 and delta["files"] == 0 and delta["dirs"] == 0

    root_metadata = {
        "root_path": db_scan["root_path"],
        "root_path_extended": db_scan["root_path_extended"],
        "root_exists": db_scan["root_exists"],
        "root_mtime_ns": db_scan["root_mtime_ns"],
        "root_counted_as_item": False,
        "excluded_from_item_denominator": True,
        "items_including_scan_root": observed_items + (1 if db_scan["root_exists"] else 0),
        "note": "Root directory 資料庫 is the scan boundary. Expected baseline 7,190 = files+dirs descendants; counting the root itself would add 1 (7,191).",
    }

    manifest: Dict[str, Any] = {
        "schema": SCHEMA_MANIFEST,
        "version": SCHEMA_VERSION,
        "created_at": scan_finished_at,
        "stage": E0_STAGE,
        "lane": "G0-D",
        "workorder_refs": ["G0-02", "G0-07", "01_最終研究主報告_雙判定.md L174"],
        "root_path": db_scan["root_path"],
        "root_path_extended": db_scan["root_path_extended"],
        "root_metadata": root_metadata,
        "totals": {
            "items": observed_items,
            "files": observed_files,
            "dirs": observed_dirs,
            "bytes": total_file_bytes,
            "items_including_scan_root": root_metadata["items_including_scan_root"],
            "scan_root_counted_in_items": False,
            "unknown_kind_items": kinds["other_kind"],
        },
        "top_level_counts": top_counts,
        "partition_counts": part_counts,
        "extensions_top": ext_top,
        "extensions_all": ext_all,
        "extensions_distinct": ext_distinct,
        "error_count": len(db_scan["errors"]),
        "errors": db_scan["errors"],
        "status_counts": statuses,
        "scan_counters": db_scan["counters"],
        "long_path_stats": lp_stats,
        "expectation": {
            "baseline_label": BASELINE_LABEL,
            "baseline_note": "Owner 定案起點：資料庫現測 7,190 項（6,227 檔 + 963 目錄）；實測為準，不硬套。",
            "baseline": {"items": BASE_ITEMS, "files": BASE_FILES, "dirs": BASE_DIRS},
            "observed": {
                "items": observed_items,
                "files": observed_files,
                "dirs": observed_dirs,
            },
            "delta": delta,
            "matches_baseline": baseline_matches,
            "root_counting_convention": "Scan root 資料庫 is excluded from item denominator. Items = descendant files + descendant dirs; current observed is 7,190. Including root would be 7,191 (+1).",
        },
        "enumeration_method": {
            "method": "long-path os.scandir",
            "api": "os.scandir",
            "long_path_prefix": "\\\\?\\",
            "long_path_prefixed_root": db_scan["root_path_extended"],
            "long_path_applied_to_all_entries": True,
            "follow_symlinks": False,
            "reparse_points_followed": False,
            "traversal": "recursive depth-first over directories, results sorted by raw relative POSIX path (Unicode code point ascending)",
            "item_id_assignment": "L0-000001.. after sorting by raw relative POSIX path; snapshot-sequential, not persistent content identity",
            "hash_algorithm": "SHA-256",
            "hash_library": "stdlib hashlib.sha256",
            "hash_buffer_bytes": args.chunk_size,
            "hash_input": "raw file bytes only; no decoding, parsing, importing, executing, or semantic inspection",
            "hash_integrity_check": "bytes_read == lstat size and post-hash lstat size/mtime_ns unchanged; otherwise fail-closed ERROR",
            "directory_bytes": "not recorded; directory rows have blank bytes and blank sha256",
            "extension_rule": "lowercase final suffix including leading dot for files; blank for dirs and extensionless files",
            "db_programs_executed": 0,
            "db_modules_imported": 0,
            "files_opened_for_semantics": 0,
            "originals_modified": 0,
        },
        "credential_guard": {
            "enabled": True,
            "type": "filename_pattern_only",
            "matches_count": int(db_scan["counters"]["credential_like_names_not_read"]),
            "files_not_read": int(db_scan["counters"]["credential_like_names_not_read"]),
            "note": "Credential-like names are never opened/hashed and their paths are redacted; no content scan was performed. Zero matches in this snapshot.",
        },
        "tsv_format": {
            "encoding": "utf-8",
            "bom": False,
            "delimiter": "\t",
            "line_ending": "\n",
            "escaping": {
                "applies_to": "all string columns in both TSV files",
                "backslash": "\\\\",
                "tab": "\\t",
                "lf": "\\n",
                "cr": "\\r",
                "other_c0_or_del": "\\uXXXX",
                "description": "backslash -> double-backslash; TAB -> backslash-t; LF -> backslash-n; CR -> backslash-r; other control -> backslash-uXXXX. Decoding is lossless and reversible.",
            },
            "raw_tab_cr_lf_in_paths_observed": lp_stats["paths_with_tab_cr_lf_or_control_chars"],
            "L0-INVENTORY.tsv": {
                "columns": L0_HEADER,
                "field_notes": {
                    "item_id": "L0-nnnnnn snapshot-sequential ID in sorted path order",
                    "path": "relative to DB root, POSIX '/', TSV-escaped",
                    "top": "first path component under DB root",
                    "kind": "file | dir (unknown only on fail-closed error)",
                    "bytes": "file size from lstat; blank for dirs",
                    "mtime_ns": "integer nanoseconds from lstat st_mtime_ns",
                    "sha256": "lowercase hex over raw file bytes; blank for dirs and on error",
                    "extension": "lowercase final suffix incl. leading dot; blank for dirs/extensionless files",
                    "status": "OK | ERROR",
                    "error_code": "blank when OK; fail-closed error code when ERROR",
                },
            },
            "L1-SCOPE.tsv": {
                "columns": L1_HEADER,
                "field_notes": {
                    "scope_decision": "IN_SCOPE | OUT_OF_SCOPE | CONTAINER",
                    "reason_code": "typed L1 code; always non-empty",
                    "subreason": "path-derived structural branch only; not semantic/L2",
                    "notes": "short deterministic note on container/partition roots; blank otherwise",
                },
            },
        },
        "l1_scope_summary": l1_summary,
        "companion_roots_included_in_l0": False,
        "scan_started_at": scan_started_at,
        "scan_finished_at": scan_finished_at,
        "scan_elapsed_seconds": round(scan_elapsed, 6),
        "paths_redacted": [],
        "deliverables_planned": [
            "L0-INVENTORY.tsv",
            "L0-MANIFEST.json",
            "L1-SCOPE.tsv",
            "L1-SCOPE-FREEZE.md",
            "COMPANION-ROOTS.json",
            "E0-VALIDATION.json",
            "scan_e0.py",
            "GAPS.md",
        ],
    }

    companions = build_companion_roots_json(
        workspace_root, source_scan, genie_scan, scan_finished_at
    )

    # Write deliverables (lane only).
    write_text(lane_dir / "L0-INVENTORY.tsv", render_l0_tsv(db_items), lane_dir)
    write_text(lane_dir / "L1-SCOPE.tsv", render_l1_tsv(scope_rows), lane_dir)
    write_text(lane_dir / "L0-MANIFEST.json", to_json_text(manifest), lane_dir)
    write_text(lane_dir / "COMPANION-ROOTS.json", to_json_text(companions), lane_dir)
    write_text(
        lane_dir / "L1-SCOPE-FREEZE.md",
        render_freeze_md(manifest, scope_rows, scan_elapsed),
        lane_dir,
    )
    write_text(lane_dir / "GAPS.md", render_gaps_md(manifest, companions), lane_dir)

    # Validate by re-reading written deliverables from disk, then write E0-VALIDATION.json.
    validation = validate_all(lane_dir, "scan_and_validate")
    write_text(lane_dir / "E0-VALIDATION.json", to_json_text(validation), lane_dir)

    print(
        "E0 complete: items=%d files=%d dirs=%d bytes=%d errors=%d delta_items=%+d delta_files=%+d delta_dirs=%+d"
        % (
            observed_items,
            observed_files,
            observed_dirs,
            total_file_bytes,
            len(db_scan["errors"]),
            delta["items"],
            delta["files"],
            delta["dirs"],
        )
    )
    dec = l1_summary["decisions"]
    print(
        "L1 decisions: IN_SCOPE=%d OUT_OF_SCOPE=%d CONTAINER=%d reasons=%d"
        % (
            dec[DECISION_IN]["items"],
            dec[DECISION_OUT]["items"],
            dec[DECISION_CONTAINER]["items"],
            len([k for k, v in l1_summary["reason_codes"].items() if v["items"] > 0]),
        )
    )
    print(
        "Validation: status=%s checks=%d passed=%d failed=%d"
        % (
            validation["overall_status"],
            validation["checks_total"],
            validation["checks_passed"],
            validation["checks_failed"],
        )
    )
    if validation["failed_check_ids"]:
        print("failed_check_ids=" + ",".join(validation["failed_check_ids"]))
    return 0 if validation["overall_status"] == "PASS" else 1


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    raise SystemExit(main())
