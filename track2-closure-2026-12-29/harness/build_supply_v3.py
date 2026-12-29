#!/usr/bin/env python3
"""Build the final closure supply v3 from the semantics-audited provisional set."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import (  # noqa: E402
    CLAIM_CEILING,
    OWNER_ACCEPTANCE,
    SESSION_DIR,
    load_json,
    local_now,
    sha256_file,
    utc_now,
    write_json,
    write_text,
)
from scaffold.decode_pipeline import build_item, run_item  # noqa: E402
from scaffold.receipt_ledger import verify_receipt_chain  # noqa: E402
from scaffold.semantic_gate import GATE_VERSION  # noqa: E402

SUPPLY = SESSION_DIR / "supply-v3"
ITEMS = SUPPLY / "items"
GATES = SUPPLY / "gate-results"
PROV = SUPPLY / "provisional" / "PROVISIONAL-V3.json"
AUDIT = SESSION_DIR / "review" / "PROVISIONAL-V3-AUDIT.json"
LEDGER = SESSION_DIR / "ledger" / "RECEIPTS.jsonl"


def main() -> int:
    for d in (SUPPLY, ITEMS, GATES):
        d.mkdir(parents=True, exist_ok=True)
    if LEDGER.exists():
        raise RuntimeError("FINAL_RECEIPT_LEDGER_EXISTS_ARCHIVE_OR_REMOVE_BEFORE_REBUILD")
    prov = load_json(PROV)
    audit_doc = load_json(AUDIT)
    audit_by = {r["provisional_id"]: r for r in audit_doc["results"]}
    passed = []
    flagged = []
    for p in prov["items"]:
        a = audit_by.get(p["provisional_id"], {})
        if a.get("verdict") == "PASS":
            passed.append(p)
        else:
            flagged.append({"provisional_id": p["provisional_id"], "reason": a.get("reasons", ["missing"])})
    if len(passed) < 74:
        raise RuntimeError(f"FINAL_AUDITED_CANDIDATES_BELOW_74_GOT_{len(passed)}")

    items = []
    gates = []
    failures = []
    precheck_excluded = []
    for p in passed:
        q = p["quote"]
        seq = len(items) + 1
        item = build_item(
            sequence=seq,
            profile_id=p["profile_id"],
            mechanism_id=p["mechanism"],
            source_file=q["source_file"],
            start_line=q["start_line"],
            end_line=q["end_line"],
        )
        item["semantic_audit_provenance"] = {
            "source_provisional_id": p["provisional_id"],
            "audit_verdict": "PASS",
            "audit_ref": "review/PROVISIONAL-V3-AUDIT.json",
            "audit_sha256": sha256_file(AUDIT),
            "is_prior_seed": bool(p.get("is_prior_seed")),
            "audit_scope": "ITEM_LOCAL_C1_QUOTE_TO_MECHANISM_NO_OVERCLAIM",
        }
        pre_gate = run_item(item, record_ledger=False)
        if pre_gate["final_verdict"] != "FINAL_PASS":
            precheck_excluded.append({
                "provisional_id": p["provisional_id"],
                "profile_id": p["profile_id"],
                "mechanism": p["mechanism"],
                "locator": q["locator"],
                "codes": pre_gate.get("codes", []),
                "note": "excluded before ledger write; not counted in v3 supply",
            })
            continue
        gate = run_item(item, record_ledger=True)
        gates.append(gate)
        item_file = ITEMS / f"{item['supply_id']}_{item['candidate_id']}.json"
        gate_file = GATES / f"{item['candidate_id']}.json"
        write_json(item_file, item)
        write_json(gate_file, gate)
        items.append({
            "seq": seq,
            "supply_id": item["supply_id"],
            "candidate_id": item["candidate_id"],
            "profile_id": item["profile_id"],
            "mechanism": item["mechanism"],
            "clause_refs": item["clause_refs"],
            "locator": item["quote"]["locator"],
            "quote_sha256": item["quote"]["quote_sha256"],
            "source_sha256": item["quote"]["source_sha256"],
            "consumer": item["consumer"]["interface"],
            "consumer_component_pin_sha256": item["consumer"]["component_pin_sha256"],
            "item_path": f"supply-v3/items/{item_file.name}",
            "item_sha256": sha256_file(item_file),
            "gate_result_path": f"supply-v3/gate-results/{gate_file.name}",
            "gate_result_sha256": sha256_file(gate_file),
            "gate_final_verdict": gate["final_verdict"],
            "core_verdict": gate["core_verdict"],
            "overlap_axes": {
                k: gate["overlap_axes"][k]["status"]
                for k in ("book_self_consistent", "e12_cross_book", "sunf_hmgf_overlap")
            },
            "plus1_status": gate["plus1"].get("status"),
            "acceptor_role": gate["plus1"].get("independent_acceptance", {}).get("role"),
            "value_field_guard_applicable": item["value_field_guard"]["applicable"],
            "decoder_version": item["decoded_mechanism"]["model_version"],
            "template_free_attestation": item["decoded_mechanism"]["template_free_attestation"],
        })
        if gate["final_verdict"] != "FINAL_PASS":
            failures.append({
                "candidate_id": item["candidate_id"],
                "verdict": gate["final_verdict"],
                "codes": gate["codes"],
            })
        print(f"{seq:03d} {item['candidate_id']} {gate['final_verdict']} {item['profile_id']} {item['mechanism']}")
    if failures:
        raise RuntimeError(f"FINAL_SUPPLY_GATE_FAILURES:{len(failures)}")
    # Batches: 40 + remainder.
    chunk_specs = [("BATCH-01", items[:40], "first 40 audited v3 supply items")]
    if items[40:]:
        chunk_specs.append(("BATCH-02", items[40:], "remaining audited v3 supply items"))
    batches = []
    for name, rows, desc in chunk_specs:
        payload = {
            "schema_version": 3,
            "kind": "E12_TRACK2_SUPPLY_V3_BATCH",
            "format_version": "E12-TRACK2-SEMANTIC-SUPPLY/3.0.0",
            "batch_id": name,
            "description": desc,
            "generated_at_utc": utc_now(),
            "claim_ceiling": CLAIM_CEILING,
            "declared_claim_ceiling": "DESIGN_ONLY",
            "owner_acceptance": OWNER_ACCEPTANCE,
            "count": len(rows),
            "items": rows,
            "supersedes_v2": {
                "manifest": "../track2-full-2026-12-28/supply-v2/SUPPLY-MANIFEST.json",
                "manifest_sha256": "f3e304067b339aaa6bbb5c031dfda36620bce154755aa24f0e38baab4099f1c1",
                "v2_preserved": True,
            },
        }
        path = SUPPLY / f"{name}-{len(rows)}.json"
        write_json(path, payload)
        batches.append({
            "name": name,
            "count": len(rows),
            "path": path.relative_to(SESSION_DIR).as_posix(),
            "sha256": sha256_file(path),
        })
    format_doc = {
        "schema_version": 3,
        "kind": "E12_TRACK2_SEMANTIC_SUPPLY_FORMAT_V3",
        "format_version": "E12-TRACK2-SEMANTIC-SUPPLY/3.0.0",
        "frozen_before_production": True,
        "supersedes": "E12-TRACK2-SEMANTIC-SUPPLY/2.0.0",
        "v2_preserved": True,
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": OWNER_ACCEPTANCE,
        "required_item_fields": [
            "supply_id", "candidate_id", "profile_id", "mechanism", "quote",
            "decoded_mechanism", "consumer", "failure_modes", "falsifiable_conditions",
            "clause_refs", "cross_book_binding", "sunf_hmgf_binding", "value_field_guard",
            "claim_ceiling", "declared_claim_ceiling", "owner_acceptance",
            "dual_promotion_allowed", "semantic_audit_provenance",
        ],
        "anti_template_requirements": {
            "decoder_version": "E12-SEMANTIC-DECODER/3.0.0",
            "at_least_two_verbatim_fragments_in_decoded_rule": True,
            "no_v2_boilerplate_shell": True,
        },
        "batch_policy": {
            "target_intake_threshold": 74,
            "only_effective_items_counted": True,
            "effective_n_required": 74,
        },
        "shadow_scope": "TRACK1_SHADOW_INTAKE_ONLY_NOT_MEASURED_BY_TRACK2",
    }
    format_path = SUPPLY / "FROZEN-FORMAT-V3.json"
    write_json(format_path, format_doc)
    build_doc = {
        "schema_version": 3,
        "kind": "E12_TRACK2_V3_SUPPLY_BUILD",
        "generated_at_utc": utc_now(),
        "generated_at_local": local_now(),
        "claim_ceiling": CLAIM_CEILING,
        "audited_candidates": len(prov["items"]),
        "audit_passed": len(passed),
        "audit_flagged": len(flagged),
        "final_item_count": len(items),
        "effective_count": len(items),
        "raw_valid_count": len(items),
        "all_final_pass": all(g["final_verdict"] == "FINAL_PASS" for g in gates),
        "by_profile": dict(Counter(x["profile_id"] for x in items)),
        "by_mechanism": dict(Counter(x["mechanism"] for x in items)),
        "batches": batches,
        "receipt_chain": verify_receipt_chain(LEDGER),
        "target_intake_threshold": 74,
        "supersedes_v2": True,
        "v2_preserved": True,
        "flagged_provisional": flagged,
        "precheck_excluded_before_ledger": precheck_excluded,
        "format_ref": {
            "path": format_path.relative_to(SESSION_DIR).as_posix(),
            "sha256": sha256_file(format_path),
        },
        "draft_entries": items,
    }
    write_json(SUPPLY / "BUILD-REPORT.json", build_doc)
    write_json(SUPPLY / "PRECHECK-EXCLUSIONS.json", {
        "schema_version": 1,
        "kind": "E12_TRACK2_V3_PRECHECK_EXCLUSIONS",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "excluded": precheck_excluded,
    })
    write_json(SUPPLY / "SUPPLY-GATE-SUMMARY.json", {
        "schema_version": 3,
        "kind": "E12_TRACK2_V3_SUPPLY_GATE_SUMMARY",
        "generated_at_utc": utc_now(),
        "gate_version": GATE_VERSION,
        "item_count": len(items),
        "final_pass_count": len(items),
        "core_pass_count": sum(1 for g in gates if g["core_verdict"] == "PASS"),
        "triple_axis_all_pass": sum(1 for g in gates if g["overlap_axes"].get("all_pass")),
        "plus1_pass_count": sum(1 for g in gates if g["plus1"].get("status") == "PASS"),
        "all_final_pass": True,
    })
    print(json.dumps({
        "ok": True,
        "items": len(items),
        "flagged_provisional": len(flagged),
        "receipt_chain": verify_receipt_chain(LEDGER)["ok"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
