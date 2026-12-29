#!/usr/bin/env python3
"""Build the provisional v3 candidate set for fresh-context semantic audit.

This does not write the final receipt ledger or final supply.  It produces a
read-only audit packet containing every provisional quote and decoded field.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import SESSION_DIR, utc_now, write_json  # noqa: E402
from scaffold.corpus_selector_v3 import select_candidates_v3  # noqa: E402
from scaffold.decode_pipeline import build_item  # noqa: E402

OUT = SESSION_DIR / "supply-v3" / "provisional" / "PROVISIONAL-V3.json"


def main() -> int:
    selected, report = select_candidates_v3(target_new=95, total_cap=150)
    rows = []
    for idx, c in enumerate(selected, 1):
        item = build_item(
            sequence=idx,
            profile_id=c["profile_id"],
            mechanism_id=c["mechanism_id"],
            source_file=c["source_file"],
            start_line=c["start_line"],
            end_line=c["end_line"],
        )
        rows.append({
            "provisional_id": item["candidate_id"],
            "profile_id": item["profile_id"],
            "mechanism": item["mechanism"],
            "mechanism_title": item["mechanism_title"],
            "quote": item["quote"],
            "decoded_mechanism": item["decoded_mechanism"],
            "consumer": item["consumer"],
            "failure_modes": item["failure_modes"],
            "clause_refs": item["clause_refs"],
            "value_field_guard_applicable": item["value_field_guard"]["applicable"],
            "is_prior_seed": bool(c.get("is_seed")),
            "selection_score": c.get("selection_score", c.get("confidence")),
        })
    doc = {
        "schema_version": 3,
        "kind": "E12_TRACK2_V3_PROVISIONAL_CANDIDATES",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "count": len(rows),
        "selection_report": report,
        "items": rows,
    }
    write_json(OUT, doc)
    print(json.dumps({
        "ok": True,
        "count": len(rows),
        "path": OUT.as_posix(),
        "selection_report": report,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
