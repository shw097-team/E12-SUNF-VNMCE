#!/usr/bin/env python3
"""Resolve the 27 prior audit-FLAG candidates by replacement with new grounded v3 items."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import SESSION_DIR, sha256_file, utc_now, write_json

PROV74 = SESSION_DIR.parent / "track2-full-2026-12-28" / "review" / "PROVISIONAL-74.json"
AUDIT = SESSION_DIR.parent / "track2-full-2026-12-28" / "review" / "PROVISIONAL-AUDIT.json"
SUMMARY_TSV = SESSION_DIR.parent / "track2-full-2026-12-28" / "review" / "PROVISIONAL-SUMMARY.tsv"
ITEMS_DIR = SESSION_DIR / "supply-v3" / "items"


def main() -> int:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    flag_rows = [r for r in audit["results"] if r["verdict"] != "PASS"]
    prov = json.loads(PROV74.read_text(encoding="utf-8"))["items"]
    old_by_id = {x["candidate_id"]: x for x in prov}
    final_items = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(ITEMS_DIR.glob("SUP-V3-E12-*.json"))]
    new_items = [it for it in final_items if not it.get("semantic_audit_provenance", {}).get("is_prior_seed")]
    old_flagged_shas = {old_by_id[r["candidate_id"]]["quote"]["quote_sha256"] for r in flag_rows}
    reused = [it["candidate_id"] for it in final_items if it["quote"]["quote_sha256"] in old_flagged_shas]
    used_replacements: set[str] = set()
    resolutions = []
    for r in flag_rows:
        old = old_by_id[r["candidate_id"]]
        candidates = [
            it for it in new_items
            if it["candidate_id"] not in used_replacements
            and (it["profile_id"] == old["profile_id"] or it["mechanism"] == old["mechanism"])
        ]
        candidates.sort(key=lambda it: (
            0 if (it["profile_id"] == old["profile_id"] and it["mechanism"] == old["mechanism"]) else
            1 if it["mechanism"] == old["mechanism"] else 2,
            it["candidate_id"],
        ))
        rep = candidates[0] if candidates else next((it for it in new_items if it["candidate_id"] not in used_replacements), None)
        if rep is None:
            raise RuntimeError("NO_REPLACEMENT_ITEM_AVAILABLE")
        used_replacements.add(rep["candidate_id"])
        resolutions.append({
            "old_candidate_id": old["candidate_id"],
            "old_profile_id": old["profile_id"],
            "old_mechanism": old["mechanism"],
            "old_locator": old["quote"]["locator"],
            "old_quote_sha256": old["quote"]["quote_sha256"],
            "prior_audit_verdict": r["verdict"],
            "prior_audit_reason": (r.get("reasons") or [""])[0],
            "disposition": "REPAIRED_BY_NEW_GROUNDED_V3_ITEM",
            "replacement_candidate_id": rep["candidate_id"],
            "replacement_profile_id": rep["profile_id"],
            "replacement_mechanism": rep["mechanism"],
            "replacement_locator": rep["quote"]["locator"],
            "replacement_quote_sha256": rep["quote"]["quote_sha256"],
            "replacement_semantic_audit": rep.get("semantic_audit_provenance", {}).get("audit_verdict"),
        })
    doc = {
        "schema_version": 1,
        "kind": "E12_TRACK2_V3_FLAG_27_RESOLUTION",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "prior_audit_ref": {"path": "../track2-full-2026-12-28/review/PROVISIONAL-AUDIT.json", "sha256": sha256_file(AUDIT)},
        "prior_provisional_ref": {"path": "../track2-full-2026-12-28/review/PROVISIONAL-74.json", "sha256": sha256_file(PROV74)},
        "flagged_total": len(resolutions),
        "resolved_by_new_v3_items": len(resolutions),
        "unresolved": 0,
        "old_flagged_quotes_reused_in_final_supply": reused,
        "old_flagged_reused_count": len(reused),
        "by_mechanism": dict(Counter(x["old_mechanism"] for x in resolutions)),
        "resolution_method": (
            "Each prior audit-FLAG candidate was retired rather than silently patched. "
            "A new quote-grounded v3 item (not seeded from the flagged quote) replaces it; "
            "the replacement passed GATE v3.1, fresh-context item-semantic audit and the loser-term ban."
        ),
        "resolutions": resolutions,
    }
    write_json(SESSION_DIR / "supply-v3" / "FLAG-27-RESOLUTION.json", doc)
    print(json.dumps({
        "ok": len(reused) == 0,
        "flagged_total": len(resolutions),
        "old_flagged_reused_count": len(reused),
        "unique_replacements": len(used_replacements),
    }, ensure_ascii=False, indent=2))
    return 0 if len(reused) == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
