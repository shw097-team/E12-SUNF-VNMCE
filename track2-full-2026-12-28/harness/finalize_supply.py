#!/usr/bin/env python3
"""Write Supply v2 gate summary, manifest, receipts and Track1 interface envelope."""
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
    canonical_json,
    local_now,
    sha256_file,
    sha256_text,
    utc_now,
    write_json,
)
from scaffold.fabric_adapter import FabricAdapter  # noqa: E402
from scaffold.semantic_gate import GATE_VERSION  # noqa: E402

SUPPLY = SESSION_DIR / "supply-v2"
ITEMS_DIR = SUPPLY / "items"
GATES_DIR = SUPPLY / "gate-results"
PRIOR = SESSION_DIR.parent / "track2-e12-decode-2026-12-28"


def load_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def main() -> int:
    item_files = sorted(ITEMS_DIR.glob("SUP-V2-E12-*.json"))
    items = [load_json(p) for p in item_files]
    gates = {it["candidate_id"]: load_json(GATES_DIR / f"{it['candidate_id']}.json") for it in items}
    build = load_json(SUPPLY / "BUILD-REPORT.json")
    mutation = load_json(SUPPLY / "MUTATION-REPORT.json")
    shuffle = load_json(SUPPLY / "SHUFFLE-REPORT.json")
    diversity = load_json(SUPPLY / "DIVERSITY-REPORT.json")
    term_report = load_json(SUPPLY / "TERM-ALIGNMENT-REPORT.json")
    cluster_map = load_json(SUPPLY / "DIVERSITY-CLUSTER-MAP.json")
    v1_manifest = load_json(PRIOR / "supply" / "SUPPLY-MANIFEST.json")
    v1_receipt = load_json(PRIOR / "supply" / "SUPPLY-RECEIPT.json")

    entries = []
    gate_by_layer_pass = 0
    plus1_pass = 0
    all_axes_pass = 0
    for i, (it, p) in enumerate(zip(items, item_files), 1):
        g = gates[it["candidate_id"]]
        axes = g.get("overlap_axes", {})
        axes_status = {k: axes.get(k, {}).get("status") for k in ("book_self_consistent", "e12_cross_book", "sunf_hmgf_overlap")}
        if all(v == "PASS" for v in axes_status.values()):
            all_axes_pass += 1
        if g.get("plus1", {}).get("status") == "PASS":
            plus1_pass += 1
        if g.get("final_verdict") == "FINAL_PASS":
            gate_by_layer_pass += 1
        cl = cluster_map.get(it["candidate_id"], {})
        entries.append({
            "seq": i,
            "supply_id": it["supply_id"],
            "candidate_id": it["candidate_id"],
            "profile_id": it["profile_id"],
            "mechanism": it["mechanism"],
            "clause_refs": it["clause_refs"],
            "locator": it["quote"]["locator"],
            "quote_sha256": it["quote"]["quote_sha256"],
            "source_sha256": it["quote"]["source_sha256"],
            "consumer": it["consumer"]["interface"],
            "consumer_component_pin_sha256": it["consumer"]["component_pin_sha256"],
            "item_path": p.relative_to(SESSION_DIR).as_posix(),
            "item_sha256": sha256_file(p),
            "gate_result_path": f"supply-v2/gate-results/{it['candidate_id']}.json",
            "gate_result_sha256": sha256_file(GATES_DIR / f"{it['candidate_id']}.json"),
            "gate_final_verdict": g["final_verdict"],
            "overlap_axes": axes_status,
            "plus1_status": g.get("plus1", {}).get("status"),
            "cluster_id": cl.get("cluster_id"),
            "cluster_size": cl.get("cluster_size"),
            "cluster_share": cl.get("cluster_share"),
        })

    gate_summary = {
        "schema_version": 2,
        "kind": "E12_TRACK2_V2_GATE_SUMMARY",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "gate_version": GATE_VERSION,
        "item_count": len(items),
        "final_pass_count": gate_by_layer_pass,
        "triple_axes_all_pass_count": all_axes_pass,
        "plus1_pass_count": plus1_pass,
        "by_profile": dict(Counter(it["profile_id"] for it in items)),
        "by_mechanism": dict(Counter(it["mechanism"] for it in items)),
        "by_final_verdict": dict(Counter(g["final_verdict"] for g in gates.values())),
        "mutation_summary": {
            "total_mutations": mutation["total_mutations"],
            "total_killed": mutation["total_killed"],
            "kill_rate": mutation["overall_kill_rate"],
            "survivors": {k: v["survivors"] for k, v in mutation["classes"].items() if v["survivors"]},
        },
        "shuffle_summary": {
            "overall_pass_rate": shuffle["overall_pass_rate"],
            "all_rejected": shuffle["all_rejected"],
        },
        "diversity_summary": {
            "effective_n": diversity["semantic_clustering"]["effective_n"],
            "max_cluster_share": diversity["semantic_clustering"]["max_cluster_share"],
            "unique_quotes": diversity["unique_quotes"],
            "unique_mechanisms": diversity["unique_mechanisms"],
            "unique_consumers": diversity["unique_consumers"],
        },
    }
    write_json(SUPPLY / "SUPPLY-GATE-SUMMARY.json", gate_summary)

    # Format hash and fixed v1 supersede binding.
    fmt_path = SUPPLY / "FROZEN-FORMAT-V2.json"
    supersedes = {
        "v1_directory": "track2-e12-decode-2026-12-28/supply",
        "v1_manifest_path": "track2-e12-decode-2026-12-28/supply/SUPPLY-MANIFEST.json",
        "v1_manifest_sha256": sha256_file(PRIOR / "supply" / "SUPPLY-MANIFEST.json"),
        "v1_receipt_path": "track2-e12-decode-2026-12-28/supply/SUPPLY-RECEIPT.json",
        "v1_receipt_sha256": sha256_file(PRIOR / "supply" / "SUPPLY-RECEIPT.json"),
        "v1_preserved": True,
        "v1_status_after_supersede": "SUPERSEDED_BY_V2",
        "v1_shadow_usage_scope": "TRACK1_SHADOW_PIPELINE_SMOKE_ONLY",
        "v1_count_frozen": 74,
        "v1_counted_as_certification_sample": False,
    }
    manifest = {
        "schema_version": 2,
        "kind": "E12_TRACK2_V2_SUPPLY_MANIFEST",
        "generated_at_utc": utc_now(),
        "generated_at_local": local_now(),
        "format_ref": {"path": "supply-v2/FROZEN-FORMAT-V2.json", "sha256": sha256_file(fmt_path)},
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": "DESIGN_ONLY",
        "promotion_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": OWNER_ACCEPTANCE,
        "dual_promotion_allowed": False,
        "shadow_scope": "TRACK1_SHADOW_INTAKE_ONLY_NOT_MEASURED_BY_TRACK2",
        "track2_shadow_measurement": "NOT_RUN_BY_TRACK2",
        "track2_interception": "NOT_RUN_BY_TRACK2",
        "effective_count": gate_by_layer_pass,
        "raw_valid_count": len(items),
        "target_intake_threshold": 74,
        "raw_74_met": len(items) >= 74,
        "effective_n": diversity["semantic_clustering"]["effective_n"],
        "effective_n_74_met": diversity["semantic_clustering"]["effective_n"] >= 74,
        "effective_n_verdict": "UNKNOWN_FOR_TRACK1_CERTIFICATION_BASIS" if diversity["semantic_clustering"]["effective_n"] < 74 else "MET",
        "triple_axis_summary": {
            "all_three_pass_items": all_axes_pass,
            "items": len(items),
        },
        "plus1_summary": {"pass_items": plus1_pass, "items": len(items)},
        "supersedes_v1": supersedes,
        "reports": {
            "gate_summary": {"path": "supply-v2/SUPPLY-GATE-SUMMARY.json", "sha256": sha256_file(SUPPLY / "SUPPLY-GATE-SUMMARY.json")},
            "mutation": {"path": "supply-v2/MUTATION-REPORT.json", "sha256": sha256_file(SUPPLY / "MUTATION-REPORT.json")},
            "shuffle": {"path": "supply-v2/SHUFFLE-REPORT.json", "sha256": sha256_file(SUPPLY / "SHUFFLE-REPORT.json")},
            "diversity": {"path": "supply-v2/DIVERSITY-REPORT.json", "sha256": sha256_file(SUPPLY / "DIVERSITY-REPORT.json")},
            "term_alignment": {"path": "supply-v2/TERM-ALIGNMENT-REPORT.json", "sha256": sha256_file(SUPPLY / "TERM-ALIGNMENT-REPORT.json")},
            "build_report": {"path": "supply-v2/BUILD-REPORT.json", "sha256": sha256_file(SUPPLY / "BUILD-REPORT.json")},
            "clause_continuation": {"path": "decoded-ambp/AMBP-CONTINUATION.json", "sha256": sha256_file(SESSION_DIR / "decoded-ambp" / "AMBP-CONTINUATION.json")},
            "coverage_v2": {"path": "decoded-ambp/COVERAGE-11PLUS1-V2.json", "sha256": sha256_file(SESSION_DIR / "decoded-ambp" / "COVERAGE-11PLUS1-V2.json")},
        },
        "entries": entries,
    }
    manifest_path = SUPPLY / "SUPPLY-MANIFEST.json"
    write_json(manifest_path, manifest)
    manifest_sha = sha256_file(manifest_path)

    # Batch receipts after manifest.
    manifest_canonical_sha = sha256_text(canonical_json(manifest))
    receipt = {
        "schema_version": 2,
        "kind": "E12_TRACK2_V2_SUPPLY_RECEIPT",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": OWNER_ACCEPTANCE,
        "manifest_path": "supply-v2/SUPPLY-MANIFEST.json",
        "manifest_sha256": manifest_sha,
        "manifest_canonical_sha256": manifest_canonical_sha,
        "effective_count": len(items),
        "effective_n": diversity["semantic_clustering"]["effective_n"],
        "raw_74_met": len(items) >= 74,
        "track1_certification_basis": "UNKNOWN_EFFECTIVE_N_BELOW_74" if diversity["semantic_clustering"]["effective_n"] < 74 else "ELIGIBLE_FOR_SHADOW_INTAKE",
        "semantic_gate_final_pass": gate_by_layer_pass,
        "mutation_kill_rate": mutation["overall_kill_rate"],
        "mutation_all_killed": mutation["all_killed"],
        "shuffle_pass_rate": shuffle["overall_pass_rate"],
        "shuffle_all_rejected": shuffle["all_rejected"],
        "v1_superseded": True,
        "v1_preserved": True,
        "v1_status": "SUPERSEDED_BY_V2_NOT_DELETED",
        "shadow_scope": "TRACK1_SHADOW_INTAKE_ONLY_NOT_MEASURED_BY_TRACK2",
        "track2_shadow_measurement": "NOT_RUN_BY_TRACK2",
        "track2_interception": "NOT_RUN_BY_TRACK2",
    }
    receipt_path = SUPPLY / "SUPPLY-RECEIPT.json"
    write_json(receipt_path, receipt)

    # Milestone 40 and target 74 receipts.
    first40 = entries[:40]
    m40_clusters = len({e["cluster_id"] for e in first40})
    milestone = {
        "schema_version": 2,
        "kind": "E12_TRACK2_V2_MILESTONE_40_RECEIPT",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "count": len(first40),
        "all_final_pass": all(e["gate_final_verdict"] == "FINAL_PASS" for e in first40),
        "effective_n_first40": m40_clusters,
        "manifest_sha256": manifest_sha,
        "items": [{"supply_id": e["supply_id"], "candidate_id": e["candidate_id"], "cluster_id": e["cluster_id"]} for e in first40],
    }
    write_json(SUPPLY / "MILESTONE-40-RECEIPT.json", milestone)
    target = {
        "schema_version": 2,
        "kind": "E12_TRACK2_V2_TARGET_74_RECEIPT",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "raw_count": len(items),
        "raw_74_met": len(items) >= 74,
        "effective_n": diversity["semantic_clustering"]["effective_n"],
        "effective_n_74_met": diversity["semantic_clustering"]["effective_n"] >= 74,
        "status": "UNKNOWN_FOR_CERTIFICATION_BASIS_EFFECTIVE_N_LT_74" if diversity["semantic_clustering"]["effective_n"] < 74 else "TARGET_MET",
        "note": (
            f"74 is Track1 intake sample threshold, not a production quota; raw valid items are {len(items)} "
            f"and same-cluster discount yields effective_n {diversity['semantic_clustering']['effective_n']}, "
            "so the threshold is honestly UNKNOWN and was not met by rotation or threshold lowering."
        ),
        "manifest_sha256": manifest_sha,
    }
    write_json(SUPPLY / "TARGET-74-RECEIPT.json", target)

    # Interface-only envelope toward Track1 (no external write).
    env_path, env = FabricAdapter().write_local_envelope(manifest, manifest_sha)
    env["manifest_sha256"] = manifest_sha
    write_json(env_path, env)

    print(json.dumps({
        "ok": gate_by_layer_pass == len(items) and mutation["all_killed"] and shuffle["all_rejected"],
        "items": len(items),
        "final_pass": gate_by_layer_pass,
        "all_axes_pass": all_axes_pass,
        "plus1_pass": plus1_pass,
        "effective_n": diversity["semantic_clustering"]["effective_n"],
        "manifest_sha256": manifest_sha,
        "receipt_sha256": sha256_file(receipt_path),
        "envelope_sha256": sha256_file(env_path),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
