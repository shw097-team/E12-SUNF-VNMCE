#!/usr/bin/env python3
"""Run Track3 v1.1 loser-term negative oracle and winner positive controls."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import SESSION_DIR, sha256_file, utc_now, write_json
from scaffold.semantic_gate import gate_item
from scaffold.track3_bridge import (
    load_conflicts,
    load_superseded_losers,
    loser_terms,
    verify_baseline_v11,
)

ITEMS_DIR = SESSION_DIR / "supply-v3" / "items"
OUT = SESSION_DIR / "fabric" / "TRACK3-LOSER-ORACLE-RESULT.json"
ORACLE = SESSION_DIR / "fabric" / "TRACK3-LOSER-TERM-ORACLE.json"


def main() -> int:
    snap = verify_baseline_v11()
    if not snap.get("ok"):
        raise RuntimeError(f"BASELINE_INVALID:{snap.get('errors')}")
    items = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(ITEMS_DIR.glob("SUP-V3-E12-*.json"))]
    if not items:
        raise RuntimeError("NO_SUPPLY_ITEMS")
    base = next(
        (it for it in items if gate_item(it)["final_verdict"] == "FINAL_PASS" and not any(
            x["term"].lower() in json.dumps(it, ensure_ascii=False).lower() for x in loser_terms()
        )),
        items[0],
    )
    negative = []
    for x in loser_terms():
        mutated = copy.deepcopy(base)
        mutated["decoded_mechanism"]["decoded_rule"] += f" [LOSER_ORACLE_INJECTION:{x['term']}]"
        g = gate_item(mutated)
        codes = g.get("codes", [])
        negative.append({
            "injected_term": x["term"],
            "source": x["source"],
            "kind": x["kind"],
            "base_candidate_id": base["candidate_id"],
            "final_verdict": g["final_verdict"],
            "rejected": g["final_verdict"] != "FINAL_PASS",
            "caught_by_loser_code": "KAF_LOSER_TERM_REJECT" in codes,
            "codes": codes,
        })
    positive = []
    for c in load_conflicts():
        winners = c.get("winner_terms_parsed") or []
        if not winners:
            continue
        term = winners[0]
        mutated = copy.deepcopy(base)
        mutated["decoded_mechanism"]["decoded_rule"] += f" [WINNER_CONTROL:{term}]"
        g = gate_item(mutated)
        positive.append({
            "conflict_id": c["conflict_id"],
            "winner_term": term,
            "base_candidate_id": base["candidate_id"],
            "final_verdict": g["final_verdict"],
            "passed": g["final_verdict"] == "FINAL_PASS",
            "codes": g.get("codes", []),
        })
    all_neg_rejected = all(x["rejected"] and x["caught_by_loser_code"] for x in negative)
    all_pos_passed = all(x["passed"] for x in positive)
    report = {
        "schema_version": 1,
        "kind": "E12_TRACK3_V1_1_LOSER_TERM_ORACLE_RESULT",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "baseline_version": "baseline-v1.1",
        "baseline_pack_digest": snap.get("pack_digest"),
        "baseline_manifest_sha256": snap.get("manifest_sha256"),
        "oracle_ref": {
            "path": "fabric/TRACK3-LOSER-TERM-ORACLE.json",
            "sha256": sha256_file(ORACLE) if ORACLE.is_file() else None,
        },
        "base_candidate_id": base["candidate_id"],
        "negative_loser_tests": negative,
        "negative_count": len(negative),
        "negative_all_rejected": all_neg_rejected,
        "superseded_by_controls": [
            {
                "term": s["v1_canonical_name"],
                "v1_concept_id": s["v1_concept_id"],
                "replacement_concept_id": s["replacement_concept_id"],
                "covered_by_negative": any(x["injected_term"] == s["v1_canonical_name"] for x in negative),
            }
            for s in load_superseded_losers()
        ],
        "positive_winner_controls": positive,
        "positive_count": len(positive),
        "positive_all_passed": all_pos_passed,
        "summary": {
            "conflicts": len(load_conflicts()),
            "loser_terms_tested": len(negative),
            "winner_controls_tested": len(positive),
            "all_losers_rejected_by_KAF_LOSER_TERM_REJECT": all_neg_rejected,
            "all_winners_passed": all_pos_passed,
            "oracle_ok": all_neg_rejected and all_pos_passed,
        },
        "claim_note": "These are local GATE negative/positive controls on baseline-v1.1 loser/winner terms; they do not grant KAF body mixing or assembly.",
    }
    write_json(OUT, report)
    print(json.dumps({
        "ok": report["summary"]["oracle_ok"],
        "loser_terms_tested": len(negative),
        "all_losers_rejected": all_neg_rejected,
        "winner_controls_tested": len(positive),
        "all_winners_passed": all_pos_passed,
        "report_sha256": sha256_file(OUT),
    }, ensure_ascii=False, indent=2))
    return 0 if report["summary"]["oracle_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
