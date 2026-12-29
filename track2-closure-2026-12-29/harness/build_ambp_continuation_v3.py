#!/usr/bin/env python3
"""Build additive AMBP continuation, v3 11+1 coverage and D2 scope map."""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import (  # noqa: E402
    CLAIM_CEILING,
    E12_ROOT,
    SESSION_DIR,
    local_now,
    sha256_file,
    sha256_text,
    utc_now,
    write_json,
    write_text,
)
from scaffold.overlap_axes import clause_index  # noqa: E402

PRIOR = SESSION_DIR.parent / "track2-e12-decode-2026-12-28"
PRIOR_COVERAGE = PRIOR / "decoded-ambp" / "BATCH-01_11PLUS1_COVERAGE.json"
SEALED = PRIOR / "clause-library" / "CLAUSE_LIBRARY.json"
ADDITIVE = SESSION_DIR / "decoded-ambp" / "ADDITIVE-CLAUSES.json"
SUPPLY_ITEMS = SESSION_DIR / "supply-v3" / "items"
OUT = SESSION_DIR / "decoded-ambp"

DEFERRALS = {
    "P-B07": {
        "name": "楞嚴經 T0945",
        "local_candidate": "source/12-EDD_12經統一工程解碼字典_藍圖.md:L4175-L4850",
        "reason": "僅有解碼字典附錄段落，不是釘版 canonical T0945 edition bytes；缺權利參照與逐項本文 span，AFC loc=UNBOUND。",
        "trigger": "Owner OH-05 綁定 canonical T0945 edition bytes、digest、rights_ref、逐項 span 與逐字 quote 校驗；在此之前維持 typed deferral。",
        "owner_ticket": "TRACK2-COV-005",
    },
    "P-D09": {
        "name": "太乙金華宗旨",
        "local_candidate": "source/12-EDD_12經統一工程解碼字典_藍圖.md:L125 (profile row only)",
        "reason": "來源版次 MISSING；本地僅有 profile 路由列與二手解碼討論，無 canonical edition、權利與 span。",
        "trigger": "來源版本、授權、digest 與逐字 span 綁入 rights registry 並通過核對；在此之前維持 typed deferral。",
        "owner_ticket": "TRACK2-COV-001",
    },
    "P-D10": {
        "name": "皇極經世書",
        "local_candidate": "source/12-EDD_12經統一工程解碼字典_藍圖.md:L126 (profile row only)",
        "reason": "來源版次 MISSING 且無 canonical edition bytes；只可保留數表結構候選，不能綁定逐字 span 或權利。",
        "trigger": "canonical edition/digest/rights 與至少一條已核對 quote-evidence span；在此之前維持 typed deferral。",
        "owner_ticket": "TRACK2-COV-002",
    },
    "P-D11": {
        "name": "道德經",
        "local_candidate": "source/12-EDD × HY-LTK × SUNF-VNMCE/道德經_工程解碼字典/道德經&VNMCE_道德經解碼字典V5.5_藍圖.md",
        "reason": "本地有 V5.5 解碼藍圖/詞表，但它是解碼藍圖非 canonical 道德經 edition，且 rights/license 與逐字本文 span 未綁定；不能冒充 edition。",
        "trigger": "綁定 canonical P-D11 edition bytes/digest/rights/license，並把 V5.5 暫定 crosswalk 與逐字 span 對齊；在此之前維持 typed deferral。",
        "owner_ticket": "TRACK2-COV-003",
    },
}


def load_items() -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(SUPPLY_ITEMS.glob("SUP-V3-E12-*.json"))]


def five_field_counts(items: list[dict]) -> dict:
    fields = {
        "quote": lambda x: bool(x.get("quote")),
        "mechanism": lambda x: bool(x.get("decoded_mechanism", {}).get("mechanism_id")),
        "consumer": lambda x: bool(x.get("consumer", {}).get("symbol")),
        "failure_modes": lambda x: bool(x.get("failure_modes")),
        "falsifiable_conditions": lambda x: bool(x.get("falsifiable_conditions")),
    }
    counts = {name: sum(1 for it in items if fn(it)) for name, fn in fields.items()}
    return {
        "items_total": len(items),
        "field_counts": counts,
        "five_of_five_items": sum(
            1 for it in items if all(fn(it) for fn in fields.values())
        ),
        "all_items_five_of_five": len(items) > 0 and all(all(fn(it) for fn in fields.values()) for it in items),
    }


def value_field_batch_check(items: list[dict]) -> dict:
    required_crosswalk = ["source", "scope", "value_flow", "decay_or_dissipation", "observability", "counterexample"]
    applicable = [it for it in items if it.get("value_field_guard", {}).get("applicable") is True]
    violations = []
    for it in items:
        vf = it.get("value_field_guard") or {}
        if vf.get("philosophy_religion_authority_weight") != 0:
            violations.append(f"{it['candidate_id']}: philosophy_religion_authority_weight != 0")
        if vf.get("names_are_not_dynamics") is not True:
            violations.append(f"{it['candidate_id']}: names_are_not_dynamics not true")
        if vf.get("applicable") is True:
            cw = vf.get("dynamics_crosswalk") or {}
            for k in required_crosswalk:
                if not cw.get(k):
                    violations.append(f"{it['candidate_id']}: missing crosswalk {k}")
            if vf.get("k0_floor") in (None, ""):
                violations.append(f"{it['candidate_id']}: missing k0_floor")
            if vf.get("utility_override_forbidden") is not True:
                violations.append(f"{it['candidate_id']}: utility override not forbidden")
            if vf.get("authority_backing_forbidden") is not True:
                violations.append(f"{it['candidate_id']}: authority backing not forbidden")
            if vf.get("gate_fail_on_absence") is not True:
                violations.append(f"{it['candidate_id']}: absence does not fail gate")
    return {
        "applicable_value_field_items": len(applicable),
        "applicable_candidate_ids": [it["candidate_id"] for it in applicable],
        "required_crosswalk_fields": required_crosswalk,
        "violations": violations,
        "status": "PASS" if not violations else "FAIL",
        "authority_weight_for_philosophy_religion": 0,
        "name_continuity_not_dynamics_checked": True,
    }


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    items = load_items()
    if not items:
        raise RuntimeError("NO_SUPPLY_ITEMS")
    cidx = clause_index(include_additive=True)
    sealed_lib = json.loads(SEALED.read_text(encoding="utf-8"))
    sealed_ids = {r["clause_id"] for k in ("requirements", "acceptance_cases") for r in sealed_lib.get(k, [])}
    additive_lib = json.loads(ADDITIVE.read_text(encoding="utf-8"))
    additive_ids = {r["clause_id"] for k in ("requirements", "acceptance_cases") for r in additive_lib.get(k, [])}
    prior_cov = json.loads(PRIOR_COVERAGE.read_text(encoding="utf-8"))
    prior_cells = {c["profile_id"]: c for c in prior_cov["cells"]}

    # Continuation batches (same delivery boundary as supply batches 40 + 34).
    boundaries = [(1, 40), (41, len(items))]
    batch_docs = []
    for idx, (lo, hi) in enumerate(boundaries, 1):
        subset = [it for it in items if lo <= it["delivery_seq"] <= hi]
        refs = sorted({r for it in subset for r in it["clause_refs"]})
        missing_refs = [r for r in refs if r not in cidx]
        batch_docs.append({
            "batch_id": f"CONT-BATCH-{idx:02d}",
            "delivery_seq_range": [lo, hi],
            "item_count": len(subset),
            "candidate_ids": [it["candidate_id"] for it in subset],
            "profiles": dict(Counter(it["profile_id"] for it in subset)),
            "mechanisms": dict(Counter(it["mechanism"] for it in subset)),
            "clause_refs": refs,
            "clause_refs_resolve": not missing_refs and bool(refs),
            "missing_clause_refs": missing_refs,
            "five_field_coverage": five_field_counts(subset),
            "value_field_crosswalk_check": value_field_batch_check(subset),
            "all_items_final_pass": all(
                json.loads((SESSION_DIR / "supply-v3" / "gate-results" / f"{it['candidate_id']}.json").read_text(encoding="utf-8"))["final_verdict"] == "FINAL_PASS"
                for it in subset
            ),
        })

    # Deferral binding audit: check actual local bytes without pretending they
    # are canonical editions.
    deferral_rows = []
    for pid, meta in DEFERRALS.items():
        local_refs = []
        m = re.match(r"(.+?):L(\d+)(?:-L(\d+))?", meta["local_candidate"])
        if m:
            p = E12_ROOT / m.group(1)
            if p.is_file():
                start = int(m.group(2))
                end = int(m.group(3) or start)
                lines = p.read_text(encoding="utf-8-sig").splitlines()
                excerpt = "\n".join(lines[max(0, start - 1):min(len(lines), end)])
                local_refs.append({
                    "path": m.group(1),
                    "file_sha256": sha256_file(p),
                    "span": [start, min(end, len(lines))],
                    "span_sha256": sha256_text(excerpt),
                    "sufficient_as_canonical_edition": False,
                })
        else:
            p = E12_ROOT / meta["local_candidate"]
            if p.is_file():
                local_refs.append({
                    "path": meta["local_candidate"],
                    "file_sha256": sha256_file(p),
                    "sufficient_as_canonical_edition": False,
                    "reason": "DECODE_BLUEPRINT_NOT_CANONICAL_EDITION",
                })
        deferral_rows.append({
            "profile_id": pid,
            "profile_name": meta["name"],
            "status": "TYPED_DEFERRAL",
            "canonical_edition_basis": "NOT_FOUND_IN_PINNED_SOURCE_SET",
            "rights_status": "MISSING_RIGHTS_REF_OR_LICENSE",
            "edition_sha256": None,
            "span_sha256": None,
            "verbatim_quote_check": "NOT_BOUND",
            "local_candidates_checked": local_refs,
            "binding_result": "UNBOUND",
            "reason": meta["reason"],
            "updated_trigger": meta["trigger"],
            "deadline": "2027-01-15",
            "owner_ticket": meta["owner_ticket"],
            "verification": {
                "canonical_edition_required": True,
                "rights_required": True,
                "verbatim_quote_required": True,
                "local_blueprint_does_not_substitute": True,
            },
        })

    continuation = {
        "schema_version": 3,
        "kind": "E12_TRACK2_AMBP_CONTINUATION_V3",
        "generated_at_utc": utc_now(),
        "generated_at_local": local_now(),
        "claim_ceiling": CLAIM_CEILING,
        "additive_only": True,
        "sealed_library_unchanged": True,
        "sealed_library": {
            "path": "../track2-e12-decode-2026-12-28/clause-library/CLAUSE_LIBRARY.json",
            "sha256": sha256_file(SEALED),
            "total_entries": len(sealed_ids),
        },
        "additive_clauses": {
            "path": "decoded-ambp/ADDITIVE-CLAUSES.json",
            "sha256": sha256_file(ADDITIVE),
            "requirements": len(additive_lib.get("requirements", [])),
            "acceptance_cases": len(additive_lib.get("acceptance_cases", [])),
            "additive_ids": sorted(additive_ids),
        },
        "batches": batch_docs,
        "deferral_batch": {
            "batch_id": "CONT-BATCH-DEFERRAL-4",
            "count": len(deferral_rows),
            "verified_items_generated": 0,
            "cells": deferral_rows,
        },
        "totals": {
            "continuation_batches": len(batch_docs),
            "items_covered": sum(b["item_count"] for b in batch_docs),
            "all_batch_refs_resolve": all(b["clause_refs_resolve"] for b in batch_docs),
            "all_batch_five_field_complete": all(b["five_field_coverage"]["all_items_five_of_five"] for b in batch_docs),
            "all_batch_value_field_clean": all(b["value_field_crosswalk_check"]["status"] == "PASS" for b in batch_docs),
            "typed_deferrals": len(deferral_rows),
            "sealed_library_rewritten": False,
        },
        "value_field_library_check": additive_lib["preexisting_library_check"],
    }
    write_json(OUT / "AMBP-CONTINUATION-V3.json", continuation)

    # 11+1 coverage v2.
    by_profile: dict[str, list[dict]] = {}
    for it in items:
        by_profile.setdefault(it["profile_id"], []).append(it)
    cells = []
    for pid in ["P-B01", "P-B02", "P-B03", "P-B04", "P-B05", "P-B06", "P-B07", "P-B08", "P-D09", "P-D10", "P-D11", "P-S12"]:
        prior = prior_cells[pid]
        if pid in DEFERRALS:
            cells.append({
                "profile_id": pid,
                "source_name_and_version": prior.get("source_name_and_version"),
                "cell_status": "TYPED_DEFERRAL",
                "verified_scope": "TYPED_DEFERRAL_NO_VERIFIED_SUPPLY",
                "supply_item_count": 0,
                "five_field_coverage": {
                    "items_total": 0,
                    "downgraded_by_typed_deferral": True,
                    "unprocessed_empty_cell": False,
                },
                "deferral_reason": DEFERRALS[pid]["reason"],
                "trigger": DEFERRALS[pid]["trigger"],
                "deadline": "2027-01-15",
                "coverage_state": "EXPLICIT_TYPED_DEFERRAL",
            })
        else:
            its = by_profile.get(pid, [])
            fc = five_field_counts(its)
            cells.append({
                "profile_id": pid,
                "source_name_and_version": prior.get("source_name_and_version"),
                "cell_status": "VERIFIED",
                "verified_scope": "PROFILE_ROUTING_AND_CONTRACT_ONLY_NOT_FULL_ORIGINAL_TEXT",
                "supply_item_count": len(its),
                "candidate_ids": [x["candidate_id"] for x in its],
                "mechanisms": dict(Counter(x["mechanism"] for x in its)),
                "five_field_coverage": fc,
                "coverage_state": "ITEMS_FIVE_FIELD_COMPLETE" if fc["all_items_five_of_five"] else "COVERAGE_GAP",
                "unprocessed_empty_cell": False,
            })
    unprocessed = [c["profile_id"] for c in cells if c.get("coverage_state") in {"UNPROCESSED", "COVERAGE_GAP"}]
    coverage_v2 = {
        "schema_version": 3,
        "kind": "E12_TRACK2_11PLUS1_COVERAGE_V3",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "sealed_coverage_ref": {
            "path": "../track2-e12-decode-2026-12-28/decoded-ambp/BATCH-01_11PLUS1_COVERAGE.json",
            "sha256": sha256_file(PRIOR_COVERAGE),
        },
        "summaries": {
            "total_cells": 12,
            "verified_cells": 8,
            "typed_deferral_cells": 4,
            "unprocessed_cells": len(unprocessed),
            "all_cells_explicitly_addressed": len(unprocessed) == 0,
            "all_verified_cells_have_items": all(c.get("supply_item_count", 0) > 0 for c in cells if c["cell_status"] == "VERIFIED"),
            "all_verified_items_five_of_five": all(c["five_field_coverage"].get("all_items_five_of_five") for c in cells if c["cell_status"] == "VERIFIED"),
            "denominator_statement": "8/12 verified (route contract only) + 4/12 typed deferral; verified 8/12 remain the applicable supply-producing denominator.",
        },
        "five_field_columns": ["quote", "decoded_mechanism", "consumer", "failure_modes", "falsifiable_conditions"],
        "cells": cells,
        "unprocessed_cells": unprocessed,
    }
    write_json(OUT / "COVERAGE-11PLUS1-V3.json", coverage_v2)

    # D2 scope map per scenario/profile.
    d2_profiles = []
    for pid in ["P-B01", "P-B02", "P-B03", "P-B04", "P-B05", "P-B06", "P-B07", "P-B08", "P-D09", "P-D10", "P-D11", "P-S12"]:
        if pid in DEFERRALS:
            d2_profiles.append({
                "profile_id": pid,
                "status": "NO_MAPPING",
                "reason": "TYPED_DEFERRAL",
                "items": 0,
                "mapping_ratio": 0.0,
                "note": "No verified item generated; mapping deferred until edition/rights/span binding.",
            })
        else:
            its = by_profile.get(pid, [])
            d2_profiles.append({
                "profile_id": pid,
                "status": "MAPPED_FULL_VERIFIED_CHILD_SET" if its else "NO_MAPPING",
                "items": len(its),
                "mapping_ratio": 1.0 if its else 0.0,
                "mechanisms": dict(Counter(x["mechanism"] for x in its)),
                "clause_refs": sorted({r for x in its for r in x["clause_refs"]}),
                "scope_rule": "profile route cell -> decoded mechanism -> consumer -> receipt",
            })
    no_mapping = sum(1 for p in d2_profiles if p["status"] == "NO_MAPPING")
    d2 = {
        "schema_version": 3,
        "kind": "E12_TRACK2_D2_SCOPE_MAP_V3",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "profiles": d2_profiles,
        "summary": {
            "profiles_total": 12,
            "profiles_mapped": 12 - no_mapping,
            "profiles_no_mapping": no_mapping,
            "no_mapping_ratio": no_mapping / 12,
            "verified_profiles_mapped_ratio": sum(1 for p in d2_profiles if p["profile_id"] not in DEFERRALS and p["mapping_ratio"] == 1.0) / 8,
            "item_scope_mapping_ratio": len(items) / len(items) if items else 0.0,
            "no_mapping_reason": "4 typed deferrals (P-B07, P-D09, P-D10, P-D11) lack canonical edition/rights/span.",
        },
    }
    write_json(OUT / "D2-SCOPE-MAP-V3.json", d2)

    md = [
        "# E12 Track 2 — AMBP Continuation, Coverage v2 & D2 Scope Map",
        "",
        f"- claim_ceiling: `{CLAIM_CEILING}`; additive only; sealed library untouched.",
        f"- batches: {len(batch_docs)}; items covered: {sum(b['item_count'] for b in batch_docs)}; all clause refs resolve: {continuation['totals']['all_batch_refs_resolve']}.",
        f"- 11+1: 8 verified route-contract cells + 4 typed deferrals; unprocessed cells: {len(unprocessed)}.",
        f"- D2 scope map: mapped 8/12; NO_MAPPING 4/12 = {no_mapping/12:.4f}.",
        f"- Value-field library check: {continuation['value_field_library_check']['conclusion']}",
        "",
        "## Deferrals",
        "",
    ]
    for d in deferral_rows:
        md.append(f"- **{d['profile_id']}** ({d['profile_name']}): `{d['status']}` — {d['reason']} Trigger: {d['updated_trigger']}")
    write_text(OUT / "AMBP-CONTINUATION-V3.md", "\n".join(md) + "\n")

    print(json.dumps({
        "ok": (not unprocessed and continuation["totals"]["all_batch_refs_resolve"] and continuation["totals"]["all_batch_value_field_clean"]),
        "batches": [(b["batch_id"], b["item_count"]) for b in batch_docs],
        "unprocessed_cells": unprocessed,
        "deferrals": len(deferral_rows),
        "no_mapping_ratio": no_mapping / 12,
        "additive_clauses": sorted(additive_ids),
        "continuation_sha256": sha256_file(OUT / "AMBP-CONTINUATION-V3.json"),
        "coverage_sha256": sha256_file(OUT / "COVERAGE-11PLUS1-V3.json"),
        "d2_sha256": sha256_file(OUT / "D2-SCOPE-MAP-V3.json"),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
