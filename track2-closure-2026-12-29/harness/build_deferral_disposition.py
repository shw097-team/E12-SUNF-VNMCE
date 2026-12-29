#!/usr/bin/env python3
"""Write explicit 4-cell typed deferral disposition with binding attempts and updated triggers."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import SESSION_DIR, sha256_file, utc_now, write_json

CONT = SESSION_DIR / "decoded-ambp" / "AMBP-CONTINUATION-V3.json"
OUT = SESSION_DIR / "decoded-ambp" / "DEFERRAL-DISPOSITION.json"


def main() -> int:
    cont = json.loads(CONT.read_text(encoding="utf-8"))
    cells = cont["deferral_batch"]["cells"]
    rows = []
    for c in cells:
        rows.append({
            "profile_id": c["profile_id"],
            "profile_name": c["profile_name"],
            "binding_attempts": {
                "canonical_edition_found": False,
                "rights_ref_or_license_found": False,
                "edition_digest_bound": False,
                "verbatim_span_bound": False,
                "local_candidates_checked": c.get("local_candidates_checked", []),
                "result": "UNBOUND",
            },
            "final_status": "TYPED_DEFERRAL",
            "verified_items_generated": 0,
            "denominator_counted": False,
            "updated_trigger": c.get("updated_trigger"),
            "owner_ticket": c.get("owner_ticket"),
            "deadline": c.get("deadline", "2027-01-15"),
            "compensation": c.get("compensation") or "維持 typed deferral；不生成 verified 供件、不混算分母、不以解碼藍圖冒充 canonical edition。",
            "reason": c.get("reason"),
        })
    doc = {
        "schema_version": 1,
        "kind": "E12_TRACK2_V3_DEFERRAL_DISPOSITION",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "source_ref": {"path": "decoded-ambp/AMBP-CONTINUATION-V3.json", "sha256": sha256_file(CONT)},
        "cells_total": 4,
        "bound_to_verified": 0,
        "typed_deferral": len(rows),
        "unprocessed": 0,
        "all_cells_dispositioned": len(rows) == 4,
        "rows": rows,
        "summary": "All four cells were checked against pinned local source candidates; none has canonical edition/rights/edition digest/verbatim binding in the authorized source set. They remain typed deferral with updated trigger, owner ticket and compensation; D2 NO_MAPPING=4/12 is truthful.",
    }
    write_json(OUT, doc)
    print(json.dumps({"ok": doc["all_cells_dispositioned"], "typed_deferral": len(rows), "bound": 0}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
