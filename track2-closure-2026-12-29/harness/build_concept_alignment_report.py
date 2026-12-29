#!/usr/bin/env python3
"""Summarize concept_id/subject_digest alignment against Track3 baseline-v1.1."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import SESSION_DIR, sha256_file, utc_now, write_json
from scaffold.track3_bridge import (
    TRACK3_V11_PACK_DIGEST,
    load_concept_registry,
    verify_baseline_v11,
    verify_item_bridge,
)

ITEMS_DIR = SESSION_DIR / "supply-v3" / "items"
OUT = SESSION_DIR / "supply-v3" / "CONCEPT-ALIGNMENT-REPORT.json"


def main() -> int:
    snap = verify_baseline_v11()
    if not snap.get("ok"):
        raise RuntimeError(f"BASELINE_INVALID:{snap.get('errors')}")
    items = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(ITEMS_DIR.glob("SUP-V3-E12-*.json"))]
    valid_ids = {r["concept_id"] for r in load_concept_registry()}
    rows = []
    match_status = Counter()
    concept_hist = Counter()
    for it in items:
        ca = it["concept_alignment"]
        status = ca["concept_match_status"]
        match_status[status] += 1
        for cid in ca["concept_ids"]:
            concept_hist[cid] += 1
        br = verify_item_bridge(it)
        rows.append({
            "candidate_id": it["candidate_id"],
            "profile_id": it["profile_id"],
            "mechanism": it["mechanism"],
            "concept_match_status": status,
            "concept_ids": ca["concept_ids"],
            "matched_concepts": ca.get("matched_concepts", []),
            "subject_digest": ca["subject_digest"],
            "baseline_version": ca["baseline_version"],
            "baseline_pack_digest": ca["pack_digest"],
            "bridge_ok": br["ok"],
            "bridge_errors": br["errors"],
        })
    total = len(items)
    matched = match_status.get("MATCHED", 0)
    no_match = match_status.get("NO_CONCEPT_MATCH", 0)
    doc = {
        "schema_version": 1,
        "kind": "E12_TRACK2_V3_CONCEPT_ALIGNMENT_REPORT",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "baseline_version": "baseline-v1.1",
        "baseline_pack_digest": TRACK3_V11_PACK_DIGEST,
        "baseline_manifest_sha256": snap.get("manifest_sha256"),
        "concept_registry_ref": "SWNF_Workspace/TRACK3-BASELINE-V1.1-2026-12-28/baseline-v1.1/concept-registry-v1.1.tsv",
        "concept_registry_sha256": sha256_file(
            SESSION_DIR.parent.parent / "SWNF_Workspace" / "TRACK3-BASELINE-V1.1-2026-12-28" / "baseline-v1.1" / "concept-registry-v1.1.tsv"
        ),
        "adopted_concepts_total": len(valid_ids),
        "items_total": total,
        "items_matched": matched,
        "items_no_concept_match": no_match,
        "concept_match_rate": matched / total if total else 0.0,
        "no_match_rate": no_match / total if total else 0.0,
        "match_status_counts": dict(match_status),
        "distinct_concept_ids_matched": len([k for k in concept_hist if k != "NO_CONCEPT_MATCH"]),
        "concept_id_histogram_top": dict(concept_hist.most_common(20)),
        "all_subject_digests_verify": all(r["bridge_ok"] for r in rows),
        "no_forced_match_policy": "No lexical match -> explicit NO_CONCEPT_MATCH; no arbitrary C11 id is assigned.",
        "subject_digest_formula": "sha256(canonical_json({baseline_version, baseline_pack_digest, candidate_id, quote_sha256, concept_ids}))",
        "items": rows,
    }
    write_json(OUT, doc)
    print(json.dumps({
        "ok": doc["all_subject_digests_verify"],
        "items_total": total,
        "items_matched": matched,
        "items_no_concept_match": no_match,
        "concept_match_rate": round(matched / total, 4) if total else 0,
        "distinct_concepts": doc["distinct_concept_ids_matched"],
        "out_sha256": sha256_file(OUT),
    }, ensure_ascii=False, indent=2))
    return 0 if doc["all_subject_digests_verify"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
