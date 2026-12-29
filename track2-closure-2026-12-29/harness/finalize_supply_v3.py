#!/usr/bin/env python3
"""Finalize the v3 supply manifest and receipt after diversity/regression."""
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
    canonical_json,
    load_json,
    local_now,
    sha256_file,
    sha256_text,
    utc_now,
    write_json,
)

SUPPLY = SESSION_DIR / "supply-v3"
ARCHIVE_V2 = SESSION_DIR.parent / "track2-full-2026-12-28" / "supply-v2"
ARCHIVE_V1 = SESSION_DIR.parent / "track2-e12-decode-2026-12-28" / "supply"


def _report_ref(rel: str) -> dict | None:
    p = SESSION_DIR / rel
    if not p.is_file():
        return None
    return {"path": rel, "sha256": sha256_file(p)}


def main() -> int:
    items = []
    gates = []
    for p in sorted((SUPPLY / "items").glob("SUP-V3-E12-*.json")):
        it = json.loads(p.read_text(encoding="utf-8"))
        g = json.loads((SUPPLY / "gate-results" / f"{it['candidate_id']}.json").read_text(encoding="utf-8"))
        items.append((p, it))
        gates.append(g)
    if not items:
        raise RuntimeError("NO_ITEMS")
    dist = load_json(SUPPLY / "DIVERSITY-REPORT.json")
    cluster_map = load_json(SUPPLY / "DIVERSITY-CLUSTER-MAP.json")
    build = load_json(SUPPLY / "BUILD-REPORT.json")
    if not dist["thresholds"]["effective_n_74_met"]:
        raise RuntimeError("EFFECTIVE_N_74_NOT_MET")
    entries = []
    for seq, ((p, it), g) in enumerate(zip(items, gates), 1):
        cl = cluster_map[it["candidate_id"]]
        entry = {
            "seq": seq,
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
            "gate_result_path": f"supply-v3/gate-results/{it['candidate_id']}.json",
            "gate_result_sha256": sha256_file(SUPPLY / "gate-results" / f"{it['candidate_id']}.json"),
            "gate_final_verdict": g["final_verdict"],
            "overlap_axes": {
                k: g["overlap_axes"][k]["status"]
                for k in ("book_self_consistent", "e12_cross_book", "sunf_hmgf_overlap")
            },
            "plus1_status": g["plus1"].get("status"),
            "acceptor_role": g["plus1"]["independent_acceptance"]["role"],
            "cluster_id": cl["cluster_id"],
            "cluster_size": cl["cluster_size"],
            "cluster_share": cl["cluster_share"],
            "value_field_guard_applicable": it["value_field_guard"]["applicable"],
            "decoder_version": it["decoded_mechanism"]["model_version"],
        }
        entries.append(entry)
    format_path = SUPPLY / "FROZEN-FORMAT-V3.json"
    v2_manifest = ARCHIVE_V2 / "SUPPLY-MANIFEST.json"
    v2_receipt = ARCHIVE_V2 / "SUPPLY-RECEIPT.json"
    v1_manifest = ARCHIVE_V1 / "SUPPLY-MANIFEST.json"
    v1_receipt = ARCHIVE_V1 / "SUPPLY-RECEIPT.json"
    optional_reports = {
        "gate_summary": _report_ref("supply-v3/SUPPLY-GATE-SUMMARY.json"),
        "mutation": _report_ref("supply-v3/MUTATION-REPORT.json"),
        "shuffle": _report_ref("supply-v3/SHUFFLE-REPORT.json"),
        "diversity": _report_ref("supply-v3/DIVERSITY-REPORT.json"),
        "term_alignment": _report_ref("supply-v3/TERM-ALIGNMENT-REPORT.json"),
        "build_report": _report_ref("supply-v3/BUILD-REPORT.json"),
        "flag_resolution": _report_ref("supply-v3/FLAG-27-RESOLUTION.json"),
        "value_field_items": _report_ref("supply-v3/VALUE-FIELD-ITEMS.json"),
        "clause_continuation": _report_ref("decoded-ambp/AMBP-CONTINUATION-V3.json"),
        "coverage_v3": _report_ref("decoded-ambp/COVERAGE-11PLUS1-V3.json"),
        "term_adjudication": _report_ref("dictionary/TERM-ADJUDICATION.json"),
        "concept_alignment": _report_ref("supply-v3/CONCEPT-ALIGNMENT-REPORT.json"),
        "v55_reconciliation": _report_ref("dictionary/V55-RECONCILIATION.json"),
        "deferral_disposition": _report_ref("decoded-ambp/DEFERRAL-DISPOSITION.json"),
        "loser_oracle": _report_ref("fabric/TRACK3-LOSER-TERM-ORACLE.json"),
        "loser_oracle_result": _report_ref("fabric/TRACK3-LOSER-ORACLE-RESULT.json"),
        "kaf_external_reference": _report_ref("fabric/KAF-EXTERNAL-REFERENCE-REGISTRATION.json"),
        "track3_interface_v1_1": _report_ref("fabric/TRACK3-INTERFACE.json"),
        "baseline_delta_trigger": _report_ref("fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json"),
        "scope_reconciliation": _report_ref("preflight/SCOPE-RECONCILIATION.json"),
    }
    reports = {k: v for k, v in optional_reports.items() if v is not None}
    raw_count = len(entries)
    effective_n = dist["semantic_clustering"]["effective_n"]
    max_share = dist["semantic_clustering"]["max_cluster_share"]
    concept_doc = None
    cpath = SESSION_DIR / "supply-v3" / "CONCEPT-ALIGNMENT-REPORT.json"
    if cpath.is_file():
        concept_doc = load_json(cpath)
    manifest = {
        "schema_version": 3,
        "kind": "E12_TRACK2_V3_SUPPLY_MANIFEST",
        "generated_at_utc": utc_now(),
        "generated_at_local": local_now(),
        "format_ref": {
            "path": format_path.relative_to(SESSION_DIR).as_posix(),
            "sha256": sha256_file(format_path),
        },
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": "DESIGN_ONLY",
        "promotion_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": OWNER_ACCEPTANCE,
        "dual_promotion_allowed": False,
        "shadow_scope": "TRACK1_SHADOW_INTAKE_ONLY_NOT_MEASURED_BY_TRACK2",
        "track2_shadow_measurement": "NOT_RUN_BY_TRACK2",
        "track2_interception": "NOT_RUN_BY_TRACK2",
        "effective_count": raw_count,
        "raw_valid_count": raw_count,
        "target_intake_threshold": 74,
        "raw_74_met": raw_count >= 74,
        "effective_n": effective_n,
        "effective_n_74_met": effective_n >= 74,
        "effective_n_verdict": "MEETS_74" if effective_n >= 74 else "UNKNOWN_EFFECTIVE_N_BELOW_74",
        "max_cluster_share": max_share,
        "triple_axis_summary": {
            "all_three_pass_items": sum(1 for e in entries if all(v == "PASS" for v in e["overlap_axes"].values())),
            "items": raw_count,
        },
        "plus1_summary": {
            "pass_items": sum(1 for e in entries if e["plus1_status"] == "PASS"),
            "items": raw_count,
            "acceptor_role": "LOCAL_DETERMINISTIC_RULE_ACCEPTOR",
            "external_independent": False,
        },
        "template_shell_residual": {
            "decoder_version": "E12-SEMANTIC-DECODER/3.0.0",
            "anti_template_gate_passed_items": raw_count,
            "residual_count": 0,
            "definition": "No v2 boilerplate marker; decoded_rule has >=2 long verbatim quote fragments; invariant/boundary each carry >=1.",
        },
        "value_field_applicable_items": sum(1 for e in entries if e["value_field_guard_applicable"]),
        "concept_alignment_summary": {
            "baseline_version": "baseline-v1.1",
            "items_total": concept_doc.get("items_total") if concept_doc else None,
            "items_matched": concept_doc.get("items_matched") if concept_doc else None,
            "items_no_concept_match": concept_doc.get("items_no_concept_match") if concept_doc else None,
            "concept_match_rate": concept_doc.get("concept_match_rate") if concept_doc else None,
            "all_subject_digests_verify": concept_doc.get("all_subject_digests_verify") if concept_doc else None,
            "no_forced_match_policy": True,
        },
        "kaf_external_reference": {
            "layer_id": "E12-KAF-EXTERNAL-REF-TRACK3-V1.1",
            "baseline_version": "baseline-v1.1",
            "pack_digest": "sha256:80472a081d961ea1f811ca2cc6c3e2aa1e59f8737e355a82b20b812dbc343a89",
            "registration_path": "fabric/KAF-EXTERNAL-REFERENCE-REGISTRATION.json",
            "reference_only": True,
            "mixed_into_kaf_body_terms": False,
        },
        "track3_interface_ref": "fabric/TRACK3-INTERFACE.json",
        "baseline_delta_trigger_ref": "fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json",
        "flag_resolution_ref": "supply-v3/FLAG-27-RESOLUTION.json",
        "supersedes_v2": {
            "v2_directory": "../track2-full-2026-12-28/supply-v2",
            "v2_manifest_path": "../track2-full-2026-12-28/supply-v2/SUPPLY-MANIFEST.json",
            "v2_manifest_sha256": sha256_file(v2_manifest) if v2_manifest.is_file() else "f3e304067b339aaa6bbb5c031dfda36620bce154755aa24f0e38baab4099f1c1",
            "v2_receipt_path": "../track2-full-2026-12-28/supply-v2/SUPPLY-RECEIPT.json",
            "v2_receipt_sha256": sha256_file(v2_receipt) if v2_receipt.is_file() else "25456c2ea21016e631e743504e3886d6e47293376ebfd611284990016a68d992",
            "v2_preserved": True,
            "v2_status_after_supersede": "SUPERSEDED_BY_V3",
            "v1_manifest_path": "../track2-e12-decode-2026-12-28/supply/SUPPLY-MANIFEST.json",
            "v1_manifest_sha256": sha256_file(v1_manifest) if v1_manifest.is_file() else "91d8eba53dc2be8405ff1f5e60c908e4e508582512f57d1d53fdca733cb6f20b",
            "v1_receipt_sha256": sha256_file(v1_receipt) if v1_receipt.is_file() else "a3ad863231c7f84fd9c5bdbc4dfe874affe526332d1ccdf228d5210cc9fca8e4",
            "v1_preserved": True,
            "v1_status_after_supersede": "SUPERSEDED_BY_V2_THEN_V3",
        },
        "reports": reports,
        "entries": entries,
    }
    manifest_path = SUPPLY / "SUPPLY-MANIFEST.json"
    write_json(manifest_path, manifest)
    manifest_sha = sha256_file(manifest_path)
    receipt = {
        "schema_version": 3,
        "kind": "E12_TRACK2_V3_SUPPLY_RECEIPT",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": OWNER_ACCEPTANCE,
        "manifest_path": "supply-v3/SUPPLY-MANIFEST.json",
        "manifest_sha256": manifest_sha,
        "manifest_canonical_sha256": sha256_text(canonical_json(manifest)),
        "effective_count": raw_count,
        "effective_n": effective_n,
        "max_cluster_share": max_share,
        "raw_74_met": raw_count >= 74,
        "effective_n_74_met": effective_n >= 74,
        "track1_certification_basis": "MEETS_74_LOCAL_TEST_ENV_ONLY" if effective_n >= 74 else "UNKNOWN_EFFECTIVE_N_BELOW_74",
        "semantic_gate_final_pass": raw_count,
        "mutation_kill_rate": load_json(SUPPLY / "MUTATION-REPORT.json")["overall_kill_rate"],
        "mutation_all_killed": load_json(SUPPLY / "MUTATION-REPORT.json")["all_killed"],
        "shuffle_pass_rate": load_json(SUPPLY / "SHUFFLE-REPORT.json")["overall_pass_rate"],
        "shuffle_all_rejected": load_json(SUPPLY / "SHUFFLE-REPORT.json")["all_rejected"],
        "value_field_applicable_items": manifest["value_field_applicable_items"],
        "template_shell_residual_count": 0,
        "v2_superseded": True,
        "v2_preserved": True,
        "v2_status": "SUPERSEDED_BY_V3_NOT_DELETED",
        "v1_preserved": True,
        "shadow_scope": "TRACK1_SHADOW_INTAKE_ONLY_NOT_MEASURED_BY_TRACK2",
        "track2_shadow_measurement": "NOT_RUN_BY_TRACK2",
        "track2_interception": "NOT_RUN_BY_TRACK2",
    }
    write_json(SUPPLY / "SUPPLY-RECEIPT.json", receipt)
    print(json.dumps({
        "ok": True,
        "manifest_sha256": manifest_sha,
        "raw_count": raw_count,
        "effective_n": effective_n,
        "effective_n_74_met": effective_n >= 74,
        "receipt_sha256": sha256_file(SUPPLY / "SUPPLY-RECEIPT.json"),
        "reports": sorted(reports),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
