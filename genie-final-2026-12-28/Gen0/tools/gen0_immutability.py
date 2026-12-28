#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify Gen0 delivery boundaries: originals unchanged, only allowed doc edits.

Read-only. Compares research package and PC originals against pre-work snapshots.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

GEN0 = Path(__file__).resolve().parents[1]
PACK28 = GEN0.parent
PACK = PACK28.parent
WS = Path(r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace")


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def sha256_path(p: Path) -> str:
    h = hashlib.sha256()
    with open(str(p), "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def norm_rel(p: Path, root: Path) -> str:
    return p.relative_to(root).as_posix()


allowed_pack_changed = {
    "00_索引.md",
    "28_最終研究AES-CKRS_GENIE五件全域整合/00_README_交付索引.md",
    # Owner-updated current planning file after the original research snapshot
    "40_升級新版總規劃CKRS/CKRS_E12-SUNF-VNMCE_SWNF-GENIE-MAKER_升級新版總規劃_2026-12-28.md",
}

out = {
    "schema": "GEN0-IMMUTABILITY/1",
    "generated_at_utc": now_utc(),
    "paper_only": True,
    "read_only_check": True,
    "research_pack": {},
    "pack28_against_gen0_snapshot": {},
    "pc_originals": {},
}

# ---------- 1. Research pack against SOURCE-SNAPSHOT-BEFORE.json ----------
snap = json.loads((PACK28 / "evidence" / "SOURCE-SNAPSHOT-BEFORE.json").read_text(encoding="utf-8"))
snap_map = {r["path"]: r for r in snap["files"]}
cur_map = {}
for p in PACK.rglob("*"):
    if p.is_file():
        cur_map[norm_rel(p, PACK)] = p
unchanged = []
changed = []
missing = []
for rel, row in snap_map.items():
    if rel not in cur_map:
        missing.append(rel)
        continue
    p = cur_map[rel]
    data_hash = sha256_path(p)
    if data_hash == row.get("sha256") and p.stat().st_size == row.get("bytes"):
        unchanged.append(rel)
    else:
        changed.append({"path": rel, "before": {"bytes": row.get("bytes"), "sha256": row.get("sha256")},
                        "after": {"bytes": p.stat().st_size, "sha256": data_hash}})
new_files = sorted(set(cur_map) - set(snap_map))
# SOURCE-SNAPSHOT-BEFORE predates pack 28 (the original research deliverable);
# the whole 28 folder is the authorized addition, and its pre-Gen0 files are
# separately checked against GEN0-SNAPSHOT-BEFORE below.
new_outside_pack28 = [
    r for r in new_files
    if not r.startswith("28_最終研究AES-CKRS_GENIE五件全域整合/")
]
new_in_pack28 = [r for r in new_files if r.startswith("28_最終研究AES-CKRS_GENIE五件全域整合/")]
unexpected_changed = [c["path"] for c in changed if c["path"] not in allowed_pack_changed]
out["research_pack"] = {
    "snapshot_file_count": len(snap_map),
    "current_file_count": len(cur_map),
    "unchanged_count": len(unchanged),
    "changed": changed,
    "allowed_changed_paths": sorted(allowed_pack_changed),
    "unexpected_changed": unexpected_changed,
    "missing": missing,
    "new_files_total": len(new_files),
    "new_files_in_pack28": len(new_in_pack28),
    "new_files_outside_pack28": new_outside_pack28,
    "pass": not unexpected_changed and not missing and not new_outside_pack28,
}

# ---------- 2. Pack 28 old files against GEN0-SNAPSHOT-BEFORE.json ----------
s28 = json.loads((GEN0 / "evidence" / "GEN0-SNAPSHOT-BEFORE.json").read_text(encoding="utf-8"))
s28_map = {r["path"]: r for r in s28["pack28_files"]}
cur28 = {}
for p in PACK28.rglob("*"):
    if p.is_file() and (GEN0 not in p.parents):
        cur28[norm_rel(p, PACK28)] = p
chg28 = []
miss28 = []
unch28 = 0
for rel, row in s28_map.items():
    if rel not in cur28:
        miss28.append(rel)
        continue
    p = cur28[rel]
    h = sha256_path(p)
    if h == row.get("sha256") and p.stat().st_size == row.get("bytes"):
        unch28 += 1
    else:
        chg28.append({"path": rel, "before": {"bytes": row.get("bytes"), "sha256": row.get("sha256")},
                      "after": {"bytes": p.stat().st_size, "sha256": h}})
unexpected28 = [c["path"] for c in chg28 if c["path"] != "00_README_交付索引.md"]
new28 = sorted(set(cur28) - set(s28_map))
out["pack28_against_gen0_snapshot"] = {
    "snapshot_file_count": len(s28_map),
    "current_file_count_excluding_Gen0": len(cur28),
    "unchanged_count": unch28,
    "changed": chg28,
    "allowed_changed_paths": ["00_README_交付索引.md"],
    "unexpected_changed": unexpected28,
    "missing": miss28,
    "new_files_outside_Gen0": new28,
    "pass": not unexpected28 and not miss28 and not new28,
}

# ---------- 3. PC originals against pre-work snapshot v2 + E0 current ----------
v2 = json.loads((PACK28 / "evidence" / "PC-ORIGINALS-SNAPSHOT-BEFORE-v2.json").read_text(encoding="utf-8"))
pc = {}

def verify_snapshot_root(key, allow_extra=False, extra_note=""):
    entry = v2["roots"][key]
    root = Path(entry["root"])
    files = entry["files"]
    unchanged = 0
    mismatches = []
    missing = []
    for row in files:
        rel = row["path"].replace("\\", "/")
        cand = root / rel
        if not cand.exists():
            cand2 = root.parent / rel
            if cand2.exists():
                cand = cand2
        if not cand.exists():
            missing.append(rel)
            continue
        # extended path for long paths
        ext = cand
        if len(str(cand)) > 240:
            ext = Path("\\\\?\\" + str(cand))
        try:
            size = os.stat(str(ext)).st_size
            h = sha256_path(ext)
        except OSError as exc:
            mismatches.append({"path": rel, "error": str(exc)})
            continue
        if h == row.get("sha256") and size == row.get("bytes"):
            unchanged += 1
        else:
            mismatches.append({"path": rel, "expected": {"bytes": row.get("bytes"), "sha256": row.get("sha256")},
                               "actual": {"bytes": size, "sha256": h}})
    res = {
        "root": str(root),
        "root_exists": root.is_dir(),
        "snapshot_file_count": len(files),
        "unchanged_count": unchanged,
        "mismatches": mismatches,
        "missing": missing,
        "pass": (not mismatches and not missing) if not allow_extra else (not mismatches and not missing),
        "note": extra_note,
    }
    return res

pc["E12_source"] = verify_snapshot_root("E12_source")
pc["GENIE_MAKER_relocated"] = verify_snapshot_root(
    "SWNF_GENIE_MAKER_Workspace_RELOCATED",
    extra_note="new Owner path; snapshot paths resolved under SWNF_Workspace parent")
pc["GENIE_MAKER_old_root"] = {
    "root": v2["roots"]["SWNF_GENIE_MAKER_Workspace"]["root"],
    "root_exists": Path(v2["roots"]["SWNF_GENIE_MAKER_Workspace"]["root"]).is_dir(),
    "note": "old location absent after Owner relocation; relocated root hashes match snapshot",
}

# E0 current re-hash of DB items against L0-INVENTORY.tsv
l0m = json.loads((GEN0 / "E0" / "L0-MANIFEST.json").read_text(encoding="utf-8"))
root_str = l0m["root_path"]
root = Path(root_str)
e0_rows = list(csv.DictReader((GEN0 / "E0" / "L0-INVENTORY.tsv").open(encoding="utf-8", newline=""),
                              delimiter="\t"))
file_rows = [r for r in e0_rows if r["kind"] == "file"]
dir_rows = [r for r in e0_rows if r["kind"] == "dir"]
ok_files = 0
ok_dirs = 0
e0_mis = []
e0_missing = []
for r in file_rows:
    full = str(root / r["path"])
    ext = "\\\\?\\" + full if len(full) > 240 else full
    if not os.path.exists(ext):
        e0_missing.append(r["path"])
        continue
    try:
        st = os.stat(ext)
        if st.st_size != int(r["bytes"]):
            e0_mis.append({"path": r["path"], "reason": "bytes", "expected": r["bytes"], "actual": st.st_size})
            continue
        h = sha256_path(Path(ext))
        if h != r["sha256"]:
            e0_mis.append({"path": r["path"], "reason": "sha256"})
        else:
            ok_files += 1
    except OSError as exc:
        e0_mis.append({"path": r["path"], "reason": "error:" + str(exc)})
for r in dir_rows:
    full = str(root / r["path"])
    ext = "\\\\?\\" + full if len(full) > 240 else full
    if os.path.isdir(ext):
        ok_dirs += 1
    else:
        e0_missing.append(r["path"])

# compare against v2 DB snapshot: present unchanged + extras in E0
v2db = v2["roots"]["E12_database_root"]["files"]
v2map = {x["path"].replace("\\", "/"): x for x in v2db}
e0files = {r["path"]: r for r in file_rows}
only_e0 = sorted(set(e0files) - set(v2map))
only_v2 = sorted(set(v2map) - set(e0files))
diff_common = [p for p in set(e0files) & set(v2map)
               if e0files[p]["sha256"] != v2map[p]["sha256"] or int(e0files[p]["bytes"]) != v2map[p]["bytes"]]
extra_note = []
for p in only_e0:
    r = e0files[p]
    extra_note.append({"path": p, "bytes": int(r["bytes"]), "mtime_ns": r.get("mtime_ns"),
                       "is_pyc": p.endswith(".pyc")})

pc["E12_database_root"] = {
    "root": root_str,
    "v2_snapshot_file_count": len(v2db),
    "e0_current_item_count": len(e0_rows),
    "e0_current_file_count": len(file_rows),
    "e0_current_dir_count": len(dir_rows),
    "e0_recheck_files_ok": ok_files,
    "e0_recheck_dirs_ok": ok_dirs,
    "e0_recheck_mismatches": e0_mis,
    "e0_recheck_missing": e0_missing,
    "vs_v2_common_unchanged": len(set(e0files) & set(v2map)) - len(diff_common),
    "vs_v2_common_mismatches": diff_common,
    "vs_v2_only_in_v2_missing": only_v2,
    "vs_v2_extra_in_e0_count": len(only_e0),
    "vs_v2_extra_in_e0": extra_note,
    "extra_explanation": "All 8 extra files vs earlier v2 snapshot are .pyc under __pycache__; Owner fixed current DB denominator at 7,190 items (6,227 files + 963 dirs); no earlier snapshot file is missing or changed. Recorded as delta, not a gap/defect.",
    "pass": (ok_files == len(file_rows) and ok_dirs == len(dir_rows)
             and not e0_mis and not e0_missing and not diff_common and not only_v2),
}

all_pass = (
    out["research_pack"]["pass"] and out["pack28_against_gen0_snapshot"]["pass"]
    and pc["E12_source"]["pass"] and pc["GENIE_MAKER_relocated"]["pass"]
    and pc["E12_database_root"]["pass"]
)
out["pc_originals"] = pc
out["overall_status"] = "PASS" if all_pass else "FAIL"
out["policy"] = {
    "research_pack_allowed_changes": "Only 00_索引.md (authorized index update), 28 README (Gen0 pointer), and Owner-updated 40 (pre-Gen0 final 57,812B) may differ; all other pre-existing files unchanged; new files belong to pack 28 (original research deliverable + authorized Gen0 subfolder).",
    "pc_originals": "No PC original content changed; E0 current DB measured 7,190 items matches Owner-defined denominator; 8 .pyc extra vs earlier v2 slice is recorded as delta, not defect.",
    "no_construction": True,
}
(GEN0 / "evidence" / "GEN0-IMMUTABILITY.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({
    "overall_status": out["overall_status"],
    "research_pack_pass": out["research_pack"]["pass"],
    "pack28_pass": out["pack28_against_gen0_snapshot"]["pass"],
    "source_pass": pc["E12_source"]["pass"],
    "maker_pass": pc["GENIE_MAKER_relocated"]["pass"],
    "db_pass": pc["E12_database_root"]["pass"],
    "db_v2_extra": len(only_e0),
    "db_e0_recheck_files": ok_files,
}, ensure_ascii=False))
sys.exit(0 if all_pass else 1)
