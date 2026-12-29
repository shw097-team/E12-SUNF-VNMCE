#!/usr/bin/env python3
"""List and validate value-field-applicable supply v3 items."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import SESSION_DIR, sha256_file, utc_now, write_json
from scaffold.profile_policy_kernel import enforce_value_field

ITEMS_DIR = SESSION_DIR / "supply-v3" / "items"
OUT = SESSION_DIR / "supply-v3" / "VALUE-FIELD-ITEMS.json"


def main() -> int:
    items = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(ITEMS_DIR.glob("SUP-V3-E12-*.json"))]
    applicable = [it for it in items if it.get("value_field_guard", {}).get("applicable") is True]
    rows = []
    violations = []
    for it in applicable:
        guard = enforce_value_field(it)
        if not guard["ok"]:
            violations.append({"candidate_id": it["candidate_id"], "code": guard["code"], "detail": guard["detail"]})
        vf = it["value_field_guard"]
        cw = vf.get("dynamics_crosswalk") or {}
        rows.append({
            "candidate_id": it["candidate_id"],
            "profile_id": it["profile_id"],
            "mechanism": it["mechanism"],
            "locator": it["quote"]["locator"],
            "quote_sha256": it["quote"]["quote_sha256"],
            "value_field_guard": vf,
            "crosswalk_fields_present": {k: bool(cw.get(k)) for k in ("source", "scope", "value_flow", "decay_or_dissipation", "observability", "counterexample")},
            "guard_result": guard,
        })
    doc = {
        "schema_version": 1,
        "kind": "E12_TRACK2_V3_VALUE_FIELD_SUPPLY_ITEMS",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "total_supply_items": len(items),
        "value_field_applicable_count": len(applicable),
        "value_field_applicable_ratio": len(applicable) / len(items) if items else 0,
        "candidate_ids": [x["candidate_id"] for x in applicable],
        "violations": violations,
        "all_guards_pass": len(violations) == 0 and len(applicable) >= 1,
        "philosophy_religion_authority_weight": 0,
        "items": rows,
        "boundary": "Value-field/德勢 terms are compiled into guard/gate/deduction/reviewer-fail rules; they are not philosophical authority and do not authorize K0 override or promotion.",
    }
    write_json(OUT, doc)
    print(json.dumps({
        "ok": doc["all_guards_pass"],
        "applicable": len(applicable),
        "total": len(items),
        "candidate_ids": [x["candidate_id"] for x in applicable],
        "violations": len(violations),
    }, ensure_ascii=False, indent=2))
    return 0 if doc["all_guards_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
