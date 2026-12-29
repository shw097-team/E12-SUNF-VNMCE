#!/usr/bin/env python3
"""Create G4 disposition from anchor research; never self-promotes."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import (  # noqa: E402
    CLAIM_CEILING,
    OWNER_ACCEPTANCE,
    SESSION_DIR,
    local_now,
    sha256_file,
    utc_now,
    write_json,
    write_text,
)

G4 = SESSION_DIR / "g4"
RESEARCH = G4 / "G4-ANCHOR-RESEARCH.json"
PRIOR_G4 = SESSION_DIR.parent / "track2-e12-decode-2026-12-28" / "g4" / "G4-DISPOSITION.json"


def main() -> int:
    research = json.loads(RESEARCH.read_text(encoding="utf-8"))
    prior = json.loads(PRIOR_G4.read_text(encoding="utf-8"))
    mechanisms = []
    for m in research["mechanisms"]:
        mid = m["mechanism_id"]
        candidates = m.get("candidates", [])
        strong = [c for c in candidates if c.get("meets_strong_anchor_standard") is True]
        weak_or_counter = [c for c in candidates if c.get("meets_strong_anchor_standard") is not True]
        strict = m.get("strict_original_g4_window_view", "")
        mechanisms.append({
            "mechanism_id": mid,
            "title_zh": m.get("title_zh"),
            "claim_text": m.get("claim_text"),
            "anchor_status_before_this_run": "NO_EXTERNAL_ANCHOR",
            "anchor_status_now": "STRONG_ANCHOR_CANDIDATE_PENDING_SECOND_SEAT_COUNTERSIGN" if strong else "NO_EXTERNAL_ANCHOR",
            "strong_anchor_candidate_count": len(strong),
            "strong_anchor_candidate_ids": [c.get("candidate_id") for c in strong],
            "strong_anchor_candidates": [
                {
                    "candidate_id": c.get("candidate_id"),
                    "source_type": c.get("source_type"),
                    "g4_grade": c.get("g4_grade"),
                    "title": c.get("title"),
                    "authors_or_org": c.get("authors_or_org"),
                    "year": c.get("year"),
                    "date_status": c.get("date_status"),
                    "stable_locator": c.get("stable_locator"),
                    "claim_alignment": c.get("claim_alignment"),
                    "countercheck_done": c.get("countercheck_done"),
                    "counterchecks": c.get("counterchecks", []),
                    "quotes": c.get("quotes", []),
                }
                for c in strong
            ],
            "counter_or_non_strong_candidates": [
                {
                    "candidate_id": c.get("candidate_id"),
                    "support_role": c.get("support_role"),
                    "g4_grade": c.get("g4_grade"),
                    "title": c.get("title"),
                    "stable_locator": c.get("stable_locator"),
                }
                for c in weak_or_counter
            ],
            "strict_original_g4_window_view": strict,
            "second_seat_anchor_quality_review": "PENDING",
            "owner_countersign": "PENDING_OWNER",
            "claim_ceiling_after": "DESIGN_ONLY",
            "dual_promotion_allowed": False,
            "promotion_decision": "HOLD_DESIGN_ONLY_PENDING_SECOND_SEAT_AND_OWNER_COUNTERSIGN",
            "reopen_trigger": "Second seat validates anchor quality and Owner countersigns; even then only anchor status changes, not formal qualification.",
            "deadline": "2027-01-15",
            "supply_items_not_repriced_in_this_run": True,
        })
    out = {
        "schema_version": 2,
        "kind": "E12_TRACK2_V2_G4_DISPOSITION",
        "generated_at_utc": utc_now(),
        "generated_at_local": local_now(),
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": OWNER_ACCEPTANCE,
        "anchor_research_ref": {"path": "g4/G4-ANCHOR-RESEARCH.json", "sha256": sha256_file(RESEARCH)},
        "prior_g4_ref": {
            "path": "../track2-e12-decode-2026-12-28/g4/G4-DISPOSITION.json",
            "sha256": sha256_file(PRIOR_G4),
            "prior_anchor_status": prior.get("g4_live_anchor_status"),
        },
        "summary": {
            "mechanism_count": len(mechanisms),
            "strong_anchor_candidates": sum(m["strong_anchor_candidate_count"] for m in mechanisms),
            "second_seat_reviewed": 0,
            "owner_countersigned": 0,
            "dual_promotion_allowed_any": False,
            "all_claim_ceiling": "DESIGN_ONLY",
            "live_external_access": research.get("network_status", {}),
        },
        "mechanisms": mechanisms,
        "promotion_policy": "補到只改錨點狀態入帳；升格判定停等 Owner 或第二席 countersign；本輪第二席尚未核之前全部維持 DESIGN_ONLY，雙升格一律 false。",
    }
    write_json(G4 / "G4-DISPOSITION.json", out)
    md = [
        "# G4 Anchor Disposition (v2)",
        "",
        f"- claim_ceiling: `{CLAIM_CEILING}`; declared promotion ceiling: `DESIGN_ONLY`; owner acceptance: `{OWNER_ACCEPTANCE}`.",
        "- Second-seat anchor quality review: PENDING. No self-promotion. dual_promotion_allowed=false for all four.",
        "",
        "| Mechanism | Anchor status now | Strong candidates | Second seat | Promotion |",
        "|---|---|---:|---|---|",
    ]
    for m in mechanisms:
        md.append(f"| `{m['mechanism_id']}` | {m['anchor_status_now']} | {m['strong_anchor_candidate_count']} | {m['second_seat_anchor_quality_review']} | {m['promotion_decision']} |")
    md += ["", "## Strict original-window view", ""]
    for m in mechanisms:
        md.append(f"- **{m['mechanism_id']}**: {m['strict_original_g4_window_view']}")
    md += ["", "No supply item was re-priced or promoted in this run; anchor status update only."]
    write_text(G4 / "G4-DISPOSITION.md", "\n".join(md) + "\n")
    print(json.dumps({
        "ok": True,
        "mechanisms": len(mechanisms),
        "strong_anchor_candidates": out["summary"]["strong_anchor_candidates"],
        "second_seat_reviewed": 0,
        "disposition_sha256": sha256_file(G4 / "G4-DISPOSITION.json"),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
