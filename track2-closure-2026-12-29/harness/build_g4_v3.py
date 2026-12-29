#!/usr/bin/env python3
"""Parse the second-seat G4 direct-CLI review and build v3 disposition."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import SESSION_DIR, sha256_file, utc_now, write_json, write_text

G4 = SESSION_DIR / "g4"
RAW = G4 / "G4-SECOND-SEAT-RAW.txt"


def extract_raw(path: Path) -> tuple[dict, dict]:
    raw = path.read_text(encoding="utf-8", errors="ignore")
    top = None
    for line in raw.splitlines():
        s = line.strip()
        if s.startswith("{") and '"type":"result"' in s.replace(" ", ""):
            top = json.loads(s)
            break
    if top is None:
        raise RuntimeError("NO_CLAUDE_RESULT_OBJECT")
    text = top.get("result") or ""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise RuntimeError("NO_EMBEDDED_RESULT_JSON")
    obj = json.loads(text[start : end + 1])
    return obj, top


def main() -> int:
    obj, top = extract_raw(RAW)
    if obj.get("schema") != "SEAT2_G4_ANCHOR_REVIEW_V3/1":
        raise RuntimeError("UNEXPECTED_SCHEMA")
    mechanisms = obj.get("mechanisms", [])
    expected = {"delegation_decay", "permit_interception", "effect_reconciliation", "evolution_eligibility"}
    if {m.get("mechanism_id") for m in mechanisms} != expected or len(mechanisms) != 4:
        raise RuntimeError("MECHANISM_SET_MISMATCH")
    mu = top.get("modelUsage") or {}
    model_gate = sorted(mu.keys()) == ["deepseek-v4.1-flash"] and obj.get("model_id") == "deepseek-v4.1-flash"
    if not model_gate:
        raise RuntimeError("MODEL_GATE_FAIL")
    review = {
        "schema_version": 3,
        "kind": "E12_TRACK2_G4_SECOND_SEAT_REVIEW_V3",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": "PENDING_OWNER",
        "route": "SEAT2_DIRECT_CLI",
        "seat_id": "seat2-claude-code",
        "formal_l3_checker_route": True,
        "second_seat_direct_cli": True,
        "independence_class": "SAME_MODEL_BOUNDED_DIRECT_SEAT",
        "same_model_bounded": True,
        "cross_family_independent": False,
        "model_observed": "deepseek-v4.1-flash",
        "model_usage_keys": sorted(mu.keys()),
        "model_gate_pass": model_gate,
        "raw_path": "g4/G4-SECOND-SEAT-RAW.txt",
        "raw_sha256": sha256_file(RAW),
        "session_id": top.get("session_id"),
        "reported_cost_usd": top.get("total_cost_usd"),
        "usage": top.get("usage"),
        "permission_denials": top.get("permission_denials", []),
        "review": obj,
        "limitations": [
            "Same-model bounded direct seat, not cross-family independent.",
            "Strict original G4 window 2026-11-01..2026-12-28 applied.",
            "Even a qualified anchor is reference-only; no E12 implementation proof, formal qualification, or dual promotion.",
        ],
    }
    write_json(G4 / "G4-SECOND-SEAT-REVIEW.json", review)
    disp_mechs = []
    for m in mechanisms:
        dec = m["anchor_decision"]
        strong = dec == "STRONG_ANCHOR_REFERENCE_ONLY"
        disp_mechs.append({
            "mechanism_id": m["mechanism_id"],
            "second_seat_anchor_decision": dec,
            "qualified_reference_candidates": m.get("qualified_candidates", []),
            "rejected_candidates": m.get("rejected_candidates", []),
            "second_seat_reason": m.get("second_seat_reason"),
            "anchor_status": "STRONG_ANCHOR_REFERENCE_ONLY" if strong else "NO_STRONG_ANCHOR",
            "claim_ceiling": "DESIGN_ONLY",
            "promotion_claim_ceiling": "DESIGN_ONLY",
            "dual_promotion_allowed": False,
            "owner_countersign": "PENDING_OWNER",
            "promotion_decision": "HOLD_DESIGN_ONLY_DUAL_PROMOTION_EXCLUDED_OWNER_COUNTERSIGN_PENDING",
            "reference_only": True,
            "note": "Reference-only adjudication; no E12 implementation or qualification is granted even where a T1/T2 reference is qualified.",
        })
    disposition = {
        "schema_version": 3,
        "kind": "E12_TRACK2_G4_DISPOSITION_V3",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": "PENDING_OWNER",
        "second_seat_review_ref": {
            "path": "g4/G4-SECOND-SEAT-REVIEW.json",
            "sha256": sha256_file(G4 / "G4-SECOND-SEAT-REVIEW.json"),
        },
        "summary": {
            "mechanisms_total": 4,
            "second_seat_reviewed": 4,
            "strong_anchor_reference_only": sum(1 for m in disp_mechs if m["anchor_status"] == "STRONG_ANCHOR_REFERENCE_ONLY"),
            "no_strong_anchor": sum(1 for m in disp_mechs if m["anchor_status"] == "NO_STRONG_ANCHOR"),
            "dual_promotion_allowed_any": False,
            "dual_promotion_excluded_mechanisms": [m["mechanism_id"] for m in disp_mechs],
            "all_claim_ceiling": "DESIGN_ONLY",
            "owner_countersigned": 0,
        },
        "dual_promotion_exclusion": {
            "scope": "all four mechanisms",
            "mechanisms": [m["mechanism_id"] for m in disp_mechs],
            "dual_promotion_allowed": False,
            "reason": "G4 review is reference-only; no E12 implementation proof or Owner countersign. K0/qualification/release remain HOLD.",
        },
        "mechanisms": disp_mechs,
        "boundary": "No supply item re-priced or promoted in this run; anchor status changes only at reference layer; no assembly or qualification.",
    }
    write_json(G4 / "G4-DISPOSITION-V3.json", disposition)
    lines = [
        "# G4 Anchor Disposition v3 (second-seat adjudicated)",
        "",
        "- second-seat: Seat-2 direct CLI, model `deepseek-v4.1-flash`, strict window `2026-11-01..2026-12-28`.",
        "- all four mechanisms remain `DESIGN_ONLY`; `dual_promotion_allowed=false` and `owner_countersign=PENDING_OWNER` for all four.",
        "- even the one qualified T1 reference (`evolution_eligibility`) is reference-only, not E12 proof or promotion.",
        "",
        "| Mechanism | Second-seat decision | Qualified reference | Dual promotion | Promotion decision |",
        "|---|---|---|---|---|",
    ]
    for m in disp_mechs:
        lines.append(f"| `{m['mechanism_id']}` | {m['second_seat_anchor_decision']} | {', '.join(m['qualified_reference_candidates']) or '—'} | false | {m['promotion_decision']} |")
    lines += ["", "## Dual-promotion exclusion", "", disposition["dual_promotion_exclusion"]["reason"], ""]
    write_text(G4 / "G4-DISPOSITION-V3.md", "\n".join(lines))
    print(json.dumps({
        "ok": True,
        "model_gate_pass": model_gate,
        "mechanisms": {m["mechanism_id"]: m["anchor_decision"] for m in mechanisms},
        "dual_promotion_allowed_any": False,
        "reported_cost_usd": top.get("total_cost_usd"),
        "session_id": top.get("session_id"),
        "raw_sha256": review["raw_sha256"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
