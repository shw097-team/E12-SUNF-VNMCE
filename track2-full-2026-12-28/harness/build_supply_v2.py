#!/usr/bin/env python3
"""Build real decoded Supply v2 from pinned source spans through the scaffold."""
from __future__ import annotations

import csv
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
    canonical_json,
    load_json,
    local_now,
    sha256_file,
    sha256_text,
    utc_now,
    write_json,
    write_text,
)
from scaffold.corpus_selector import select_candidates  # noqa: E402
from scaffold.decode_pipeline import build_item, run_item  # noqa: E402
from scaffold.receipt_ledger import verify_receipt_chain  # noqa: E402
from scaffold.semantic_gate import gate_item  # noqa: E402

SUPPLY = SESSION_DIR / "supply-v2"
ITEMS = SUPPLY / "items"
GATES = SUPPLY / "gate-results"
CONTROL = SESSION_DIR / "control"


def main() -> int:
    for d in (SUPPLY, ITEMS, GATES, CONTROL):
        d.mkdir(parents=True, exist_ok=True)
    # Reset only the *attempt* ledger/log created in this session before final
    # production; archive is not needed if absent. Once produced, never rewrite.
    ledger = SESSION_DIR / "ledger" / "RECEIPTS.jsonl"
    if ledger.exists():
        raise RuntimeError("RECEIPT_LEDGER_ALREADY_EXISTS_ARCHIVE_BEFORE_REBUILD")
    # 74 is the Track1 intake threshold, not a production quota. After the
    # LOOP/RCA semantic audit (PROVISIONAL-AUDIT.json), keep only items that
    # passed the fresh-context semantic audit; do not fill the gap by lowering
    # the standard or template rotation.
    prov_path = SESSION_DIR / "review" / "PROVISIONAL-74.json"
    audit_path = SESSION_DIR / "review" / "PROVISIONAL-AUDIT.json"
    prov_items = load_json(prov_path)["items"] if prov_path.is_file() else []
    audit_rows = load_json(audit_path)["results"] if audit_path.is_file() else []
    audit_by = {r["candidate_id"]: r for r in audit_rows}
    passed_prov = [it for it in prov_items if audit_by.get(it["candidate_id"], {}).get("verdict") == "PASS"]
    if passed_prov:
        selected = [
            {
                "profile_id": it["profile_id"],
                "mechanism_id": it["mechanism"],
                "source_file": it["quote"]["source_file"],
                "start_line": it["quote"]["start_line"],
                "end_line": it["quote"]["end_line"],
                "quote": it["quote"]["quote_text"],
                "source_candidate_id": it["candidate_id"],
                "semantic_audit": "PASS",
            }
            for it in passed_prov
        ]
        selection_report = {
            "mode": "strict_semantic_audit_pass_subset",
            "audited_source_count": len(prov_items),
            "audit_pass_count": len(passed_prov),
            "audit_flag_count": len(prov_items) - len(passed_prov),
            "production_target": len(passed_prov),
            "by_profile": dict(Counter(x["profile_id"] for x in selected)),
            "by_mechanism": dict(Counter(x["mechanism_id"] for x in selected)),
            "note": "74 is an intake threshold not a production quota; 27 flagged items are excluded rather than templated/replaced; Track1 74 claim remains UNKNOWN.",
        }
        production_target = len(passed_prov)
    else:
        production_target = 70
        selected, selection_report = select_candidates(production_target)
    write_json(CONTROL / "SELECTION-V2.json", {
        "schema_version": 1,
        "kind": "E12_TRACK2_V2_SELECTION",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "semantic_audit_ref": {
            "input": "review/PROVISIONAL-74.json",
            "audit": "review/PROVISIONAL-AUDIT.json",
            "audit_sha256": sha256_file(audit_path) if audit_path.is_file() else None,
        },
        "selection_report": selection_report,
        "candidates": selected,
    })
    items = []
    gates = []
    failures = []
    for seq, cand in enumerate(selected, 1):
        item = build_item(
            sequence=seq,
            profile_id=cand["profile_id"],
            mechanism_id=cand.get("mechanism_id") or cand["mechanism"],
            source_file=cand["source_file"],
            start_line=cand["start_line"],
            end_line=cand["end_line"],
        )
        if cand.get("source_candidate_id"):
            item["semantic_audit_provenance"] = {
                "audit_source_candidate_id": cand["source_candidate_id"],
                "audit_verdict": "PASS",
                "audit_ref": "review/PROVISIONAL-AUDIT.json",
                "audit_sha256": sha256_file(audit_path),
            }
        gate = run_item(item, record_ledger=True)
        gates.append(gate)
        item_file = ITEMS / f"{item['supply_id']}_{item['candidate_id']}.json"
        write_json(item_file, item)
        gate_file = GATES / f"{item['candidate_id']}.json"
        write_json(gate_file, gate)
        items.append({
            "supply_id": item["supply_id"],
            "candidate_id": item["candidate_id"],
            "profile_id": item["profile_id"],
            "mechanism": item["mechanism"],
            "clause_refs": item["clause_refs"],
            "locator": item["quote"]["locator"],
            "quote_sha256": item["quote"]["quote_sha256"],
            "item_path": f"supply-v2/items/{item_file.name}",
            "item_sha256": sha256_file(item_file),
            "gate_result_path": f"supply-v2/gate-results/{gate_file.name}",
            "gate_result_sha256": sha256_file(gate_file),
            "final_verdict": gate["final_verdict"],
            "core_verdict": gate["core_verdict"],
            "overlap_axes": {
                k: gate["overlap_axes"][k]["status"]
                for k in ("book_self_consistent", "e12_cross_book", "sunf_hmgf_overlap")
            },
            "plus1_status": gate["plus1"].get("status"),
            "gate_receipt_digest": gate.get("receipt_digest"),
            "consumer": item["consumer"]["interface"],
        })
        if gate["final_verdict"] != "FINAL_PASS":
            failures.append({"candidate_id": item["candidate_id"], "verdict": gate["final_verdict"], "codes": gate["codes"]})
        print(f"{seq:02d} {item['candidate_id']} {gate['final_verdict']} {item['profile_id']} {item['mechanism']}")
    # Split 40 + remaining (34 expected if 74 valid).
    chunks = [("BATCH-01", items[:40], "first 40 effective supply items"),
              ("BATCH-02", items[40:], "remaining effective supply items")]
    batch_files = []
    for name, batch_items, desc in chunks:
        if not batch_items:
            continue
        payload = {
            "schema_version": 2,
            "kind": "E12_TRACK2_SUPPLY_V2_BATCH",
            "format_version": "E12-TRACK2-SEMANTIC-SUPPLY/2.0.0",
            "batch_id": name,
            "description": desc,
            "generated_at_utc": utc_now(),
            "claim_ceiling": CLAIM_CEILING,
            "declared_claim_ceiling": "DESIGN_ONLY",
            "owner_acceptance": OWNER_ACCEPTANCE,
            "count": len(batch_items),
            "items": batch_items,
            "supersedes_v1": {
                "manifest": "track2-e12-decode-2026-12-28/supply/SUPPLY-MANIFEST.json",
                "manifest_sha256": "91d8eba53dc2be8405ff1f5e60c908e4e508582512f57d1d53fdca733cb6f20b",
                "v1_preserved": True,
            },
        }
        # Include only entries for the relevant v1 batch (40 or 34).
        path = SUPPLY / f"{name}-{len(batch_items)}.json"
        write_json(path, payload)
        batch_files.append({"name": name, "count": len(batch_items), "path": path.relative_to(SESSION_DIR).as_posix(), "sha256": sha256_file(path)})
    build_doc = {
        "schema_version": 2,
        "kind": "E12_TRACK2_SUPPLY_V2_BUILD",
        "generated_at_utc": utc_now(),
        "generated_at_local": local_now(),
        "claim_ceiling": CLAIM_CEILING,
        "production_target": production_target,
        "selected_attempted": len(selected),
        "effective_count": sum(1 for g in gates if g["final_verdict"] == "FINAL_PASS"),
        "final_pass_count": sum(1 for g in gates if g["final_verdict"] == "FINAL_PASS"),
        "failures": failures,
        "selection_report": selection_report,
        "batches": batch_files,
        "receipt_chain": verify_receipt_chain(),
        "target_intake_threshold": 74,
        "threshold_met": sum(1 for g in gates if g["final_verdict"] == "FINAL_PASS") >= 74,
        "unknown_if_unmet": True,
        "supersedes_v1": True,
        "v1_preserved": True,
    }
    write_json(SUPPLY / "BUILD-REPORT.json", build_doc)
    print(json.dumps({
        "ok": not failures,
        "effective": build_doc["effective_count"],
        "failures": failures,
        "batches": [(b["name"], b["count"]) for b in batch_files],
        "receipt_chain": build_doc["receipt_chain"]["ok"],
    }, ensure_ascii=False, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
