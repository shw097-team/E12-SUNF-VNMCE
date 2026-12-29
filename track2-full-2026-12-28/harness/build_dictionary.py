#!/usr/bin/env python3
"""Build pinned D1 dictionary layer from V5.5 term rows and E12 dictionary blueprint.

No source writes. Reports the actual row count honestly (56 increment + 300
inherited = 356 rows; the source labels it as the V5.5 360-word seed family,
but only 356 table rows are present in the pinned bytes).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import (  # noqa: E402
    CLAIM_CEILING,
    E12_ROOT,
    SESSION_DIR,
    local_now,
    sha256_file,
    utc_now,
    write_json,
)

OUT_DIR = SESSION_DIR / "dictionary"
UNIFIED = E12_ROOT / "source" / "12-EDD_12經統一工程解碼字典_藍圖.md"
V55 = E12_ROOT / "source" / "12-EDD × HY-LTK × SUNF-VNMCE" / "道德經_工程解碼字典" / "道德經&VNMCE_道德經解碼字典V5.5_藍圖.md"
V55_DISC = E12_ROOT / "source" / "12-EDD × HY-LTK × SUNF-VNMCE" / "道德經_工程解碼字典" / "道德經&VNMCE_道德經解碼字典V5.5_討論.md"
V4 = E12_ROOT / "source" / "12-EDD × HY-LTK × SUNF-VNMCE" / "道德經_工程解碼字典" / "道德經_工程解碼字典V4.0_藍圖.md"

CORE_TERMS = ["緣", "業", "道", "德", "勢", "和", "中", "圓滿", "法界"]


def parse_rows(lines: list[str], start: int, end: int, ncols: int) -> list[dict]:
    out = []
    for i in range(start, end + 1):
        raw = lines[i - 1]
        s = raw.strip()
        if not s.startswith("|") or re.match(r"^\|?[\s:\-|]+\|?$", s):
            continue
        cols = [c.strip() for c in s.strip("|").split("|")]
        if len(cols) < ncols or cols[0] in {"詞", "詞／符號", "---"}:
            continue
        out.append({"line": i, "columns": cols})
    return out


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    lines = V55.read_text(encoding="utf-8").splitlines()
    inc_rows = parse_rows(lines, 990, 1048, 3)
    inherited_rows = parse_rows(lines, 1052, 1352, 4)
    entries = []
    for r in inc_rows:
        entries.append({
            "entry_id": f"V55-A1-{r['line']:05d}",
            "layer": "V5.5_A1_INCREMENT",
            "term": r["columns"][0],
            "engineering_meaning": r["columns"][1],
            "prohibited_conflation": r["columns"][2],
            "source_file": V55.relative_to(E12_ROOT).as_posix(),
            "source_line": r["line"],
            "source_sha256": sha256_file(V55),
            "promotion_state": "CANDIDATE_NOT_OWNER_FROZEN",
        })
    for r in inherited_rows:
        entries.append({
            "entry_id": f"V55-V4-{r['line']:05d}",
            "layer": "V4_INHERITED_300",
            "term": r["columns"][0],
            "engineering_meaning": r["columns"][1],
            "source_locator_note": r["columns"][2],
            "legal_position_note": r["columns"][3],
            "source_file": V55.relative_to(E12_ROOT).as_posix(),
            "source_line": r["line"],
            "source_sha256": sha256_file(V55),
            "promotion_state": "CANDIDATE_NOT_OWNER_FROZEN",
        })

    # Initial core cross-scripture overlay from the unified 11+1 dictionary.
    unified_lines = UNIFIED.read_text(encoding="utf-8").splitlines()
    core_overlay = []
    for term in CORE_TERMS:
        matches = [e for e in entries if term in e["term"] or e["term"] in term]
        # Capture normative root-definition occurrences from unified blueprint.
        source_hits = []
        for idx, line in enumerate(unified_lines, 1):
            if term in line and len(line.strip()) >= 20 and ("|" in line or "必須" in line or "不得" in line):
                source_hits.append({"line": idx, "excerpt": line.strip()[:220]})
            if len(source_hits) >= 3:
                break
        core_overlay.append({
            "term": term,
            "overlay_tier": "CROSS_SCRIPTURE_CORE_PRELIMINARY_AUTHORITY_CANDIDATE",
            "v55_entries": [
                {"entry_id": e["entry_id"], "term": e["term"], "engineering_meaning": e["engineering_meaning"]}
                for e in matches[:5]
            ],
            "unified_dictionary_hits": source_hits,
            "status": "PRELIMINARY_CANDIDATE_NOT_OWNER_APPROVED",
            "note": "Shared across profiles only as candidate overlay; single-scripture mechanism words remain pending until implemented and reviewed.",
        })

    surfaces = sorted({e["term"] for e in entries})
    doc = {
        "schema_version": 1,
        "kind": "E12_TRACK2_DICTIONARY_LAYER_V2",
        "generated_at_utc": utc_now(),
        "generated_at_local": local_now(),
        "claim_ceiling": CLAIM_CEILING,
        "corpus_layer": {
            "pinned_files": [
                {"path": UNIFIED.relative_to(E12_ROOT).as_posix(), "sha256": sha256_file(UNIFIED), "bytes": UNIFIED.stat().st_size, "role": "unified_11plus1_dictionary_blueprint"},
                {"path": V55.relative_to(E12_ROOT).as_posix(), "sha256": sha256_file(V55), "bytes": V55.stat().st_size, "role": "V5.5_360_seed_source_actual_356_rows"},
                {"path": V55_DISC.relative_to(E12_ROOT).as_posix(), "sha256": sha256_file(V55_DISC), "bytes": V55_DISC.stat().st_size, "role": "V5.5_discussion_context_only"},
                {"path": V4.relative_to(E12_ROOT).as_posix(), "sha256": sha256_file(V4), "bytes": V4.stat().st_size, "role": "V4_history_context_only"},
            ],
            "corpus_and_mapping_separated": True,
            "raw_source_readonly": True,
        },
        "seed_inventory": {
            "declared_label": "V5.5 360-word seed",
            "actual_table_rows": len(entries),
            "a1_increment_rows": len(inc_rows),
            "v4_inherited_rows": len(inherited_rows),
            "declared_minus_actual": 360 - len(entries),
            "discrepancy_status": "HONEST_SHORTFALL_4_DO_NOT_FABRICATE",
            "unique_surface_terms": len(surfaces),
        },
        "promotion_policy": {
            "core_terms": CORE_TERMS,
            "core_overlay_state": "PRELIMINARY_CANDIDATE_NOT_OWNER_FROZEN",
            "single_scripture_mechanism_terms": "IMPLEMENTATION_AND_REVIEW_REQUIRED_BEFORE_PROMOTION",
            "hy_ltk": {
                "role": "candidate_source_only",
                "capability_proven": False,
                "decision_basis_allowed": False,
                "note": "HY-LTK is not a decision basis in this run; no capability claim is made.",
            },
            "huangji": {
                "allowed_extraction": "numeric_table_structure_only",
                "avoid": "no full edition/rights claim; deferral P-D10 preserved",
            },
        },
        "core_overlay": core_overlay,
        "entries": entries,
        "surface_index": surfaces,
    }
    write_json(OUT_DIR / "DICTIONARY-LAYER.json", doc)
    # Compact edge table for review.
    tsv = OUT_DIR / "DICTIONARY-TERMS.tsv"
    with tsv.open("w", encoding="utf-8", newline="\n") as f:
        f.write("entry_id\tlayer\tterm\tsource_line\tengineering_meaning\tprohibited_conflation\n")
        for e in entries:
            f.write(
                f"{e['entry_id']}\t{e['layer']}\t{e['term']}\t{e['source_file']}:L{e['source_line']}\t"
                f"{e.get('engineering_meaning','').replace(chr(9),' ')}\t{e.get('prohibited_conflation','').replace(chr(9),' ')}\n"
            )
    print(json.dumps({"ok": True, "actual_rows": len(entries), "a1": len(inc_rows), "v4": len(inherited_rows),
                      "unique_surfaces": len(surfaces), "shortfall_vs_360": 360 - len(entries),
                      "dictionary_sha256": sha256_file(OUT_DIR / "DICTIONARY-LAYER.json")}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
