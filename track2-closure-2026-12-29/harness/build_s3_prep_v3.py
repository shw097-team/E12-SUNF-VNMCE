#!/usr/bin/env python3
"""Build/refresh the S3 assembly preparation pack from current closure artifacts."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import SESSION_DIR, sha256_file, utc_now, write_json, write_text
from scaffold.track3_bridge import verify_baseline_v11

S3 = SESSION_DIR / "s3-prep"


def _entry(rel: str, role: str, version: str = "") -> dict:
    p = SESSION_DIR / rel
    return {
        "path": rel,
        "version": version,
        "role": role,
        "lifecycle": "READ_ONLY_REFERENCE",
        "bytes": p.stat().st_size if p.is_file() else None,
        "sha256": sha256_file(p) if p.is_file() else None,
        "exists": p.is_file(),
        "read_only": True,
    }


def main() -> int:
    S3.mkdir(parents=True, exist_ok=True)
    now = utc_now()
    supply_path = SESSION_DIR / "supply-v3" / "SUPPLY-MANIFEST.json"
    supply = json.loads(supply_path.read_text(encoding="utf-8"))
    supply_sha = sha256_file(supply_path)
    supply_rcpt = SESSION_DIR / "supply-v3" / "SUPPLY-RECEIPT.json"
    t3 = verify_baseline_v11()
    if not t3.get("ok"):
        raise RuntimeError(f"TRACK3_V11_INVALID:{t3.get('errors')}")
    core_inputs = [
        ("supply-v3/SUPPLY-MANIFEST.json", "CURRENT_SUPPLY_INTAKE", "E12-TRACK2-SEMANTIC-SUPPLY/3.0.0"),
        ("supply-v3/SUPPLY-RECEIPT.json", "CURRENT_SUPPLY_RECEIPT", "E12-TRACK2-SEMANTIC-SUPPLY/3.0.0"),
        ("supply-v3/MUTATION-REPORT.json", "REGRESSION_EVIDENCE", "gate-3.1"),
        ("supply-v3/SHUFFLE-REPORT.json", "REGRESSION_EVIDENCE", "gate-3.1"),
        ("supply-v3/DIVERSITY-REPORT.json", "EFFECTIVE_N_EVIDENCE", "gate-3.1"),
        ("supply-v3/VALUE-FIELD-ITEMS.json", "VALUE_FIELD_SUPPLY_EVIDENCE", "gate-3.1"),
        ("supply-v3/CONCEPT-ALIGNMENT-REPORT.json", "CONCEPT_ALIGNMENT_EVIDENCE", "baseline-v1.1"),
        ("decoded-ambp/AMBP-CONTINUATION-V3.json", "ADDITIVE_AMBP_CONTINUATION", "v3"),
        ("decoded-ambp/COVERAGE-11PLUS1-V3.json", "COVERAGE_11PLUS1", "v3"),
        ("decoded-ambp/D2-SCOPE-MAP-V3.json", "D2_SCOPE_MAP", "v3"),
        ("decoded-ambp/DEFERRAL-DISPOSITION.json", "DEFERRAL_DISPOSITION", "v3"),
        ("dictionary/TERM-ADJUDICATION.json", "TERM_ADJUDICATION", "v3"),
        ("dictionary/V55-RECONCILIATION.json", "V55_RECONCILIATION", "v3"),
        ("fabric/KAF-EXTERNAL-REFERENCE-REGISTRATION.json", "KAF_EXTERNAL_REFERENCE_ONLY", "baseline-v1.1"),
        ("fabric/TRACK3-INTERFACE.json", "TRACK3_INTERFACE", "TRACK3-INTERFACE/V1.1"),
        ("fabric/TRACK3-LOSER-TERM-ORACLE.json", "LOSER_TERM_ORACLE", "baseline-v1.1"),
        ("fabric/TRACK3-LOSER-ORACLE-RESULT.json", "LOSER_ORACLE_RESULT", "baseline-v1.1"),
        ("fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json", "BASELINE_DELTA_TRIGGER", "baseline-v1.1"),
        ("g4/G4-DISPOSITION-V3.json", "G4_DISPOSITION", "v3"),
        ("g4/G4-SECOND-SEAT-REVIEW.json", "G4_SECOND_SEAT_REVIEW", "v3"),
        ("holon/E1-HOLON-REAL-RESULT.json", "E1_REAL_RUN_RESULT", "v3"),
        ("holon/E1-HOLON-REAL-DRILLS.json", "E1_REAL_DRILLS", "v3"),
        ("shadow/TRACK1-HANDOFF-ENVELOPE-V3.json", "SHADOW_DELIVERY_ENVELOPE", "v3"),
        ("shadow/BACKFLOW-SCAN-FINAL.json", "SHADOW_BACKFLOW_SCAN", "v3"),
        ("shadow/REPAIR-TRANSLATION-SOP.json", "SHADOW_REPAIR_SOP", "v3"),
        ("checker/SEAT2-SPOT-V3-RESULT.json", "SECOND_SEAT_SPOT_RESULT", "v3"),
        ("checker/HIDDEN-SET-ALIGNED-V31-RUN-REVEAL.json", "HIDDEN_SET_DIRECT_RUN", "v3.1"),
        ("acceptance/AC-166-FINAL-SUMMARY.json", "ACCEPTANCE_SUMMARY", "v3"),
        ("acceptance/OPEN-HOLD-INVENTORY.json", "OPEN_HOLD_INVENTORY", "v3"),
        ("ledger/RESIDUAL-LEDGER.json", "RESIDUAL_LEDGER", "v3"),
        ("ledger/COST-LEDGER.json", "COST_LEDGER", "v3"),
    ]
    inputs = [_entry(rel, role, ver) for rel, role, ver in core_inputs]
    # Track3 v1.1 reference files.
    for rel, role in [
        ("../../SWNF_Workspace/TRACK3-BASELINE-V1.1-2026-12-28/baseline-v1.1/BASELINE-MANIFEST.json", "TRACK3_V11_REFERENCE_MANIFEST"),
        ("../../SWNF_Workspace/TRACK3-BASELINE-V1.1-2026-12-28/baseline-v1.1/concept-registry-v1.1.tsv", "TRACK3_V11_ADOPTED_CONCEPTS_306"),
        ("../../SWNF_Workspace/TRACK3-BASELINE-V1.1-2026-12-28/baseline-v1.1/conflicts-v1.1.tsv", "TRACK3_V11_CONFLICTS_21"),
        ("../../SWNF_Workspace/TRACK3-BASELINE-V1.1-2026-12-28/interfaces/TRACK2.md", "TRACK3_V11_TRACK2_INTERFACE"),
        ("../../SWNF_Workspace/TRACK3-BASELINE-V1.1-2026-12-28/evidence/post-acceptance/OWNER-ACCEPTANCE-RECEIPT.json", "TRACK3_V11_OWNER_ACCEPTANCE"),
    ]:
        p = (SESSION_DIR / rel).resolve()
        inputs.append({
            "path": rel,
            "version": "baseline-v1.1",
            "role": role,
            "lifecycle": "READ_ONLY_REFERENCE",
            "bytes": p.stat().st_size if p.is_file() else None,
            "sha256": sha256_file(p) if p.is_file() else None,
            "exists": p.is_file(),
            "read_only": True,
        })
    ext_review = SESSION_DIR / "review" / "EXTERNAL-SECOND-SEAT-REVIEW.json"
    if ext_review.is_file():
        inputs.append(_entry("review/EXTERNAL-SECOND-SEAT-REVIEW.json", "EXTERNAL_REVIEW_RESULT", "v3"))
    excluded = [
        {"path": "../track2-full-2026-12-28/supply-v2/SUPPLY-MANIFEST.json", "reason": "SUPERSEDED_BY_V3_NOT_CURRENT_ASSEMBLY_INPUT"},
        {"path": "../track2-e12-decode-2026-12-28/supply/SUPPLY-MANIFEST.json", "reason": "SUPERSEDED_BY_V2_THEN_V3_NOT_COUNTED"},
        {"path": "../../SWNF_Workspace/TRACK3-EXTRACTION-BASELINE-2026-12-28/baseline-v1/BASELINE-MANIFEST.json", "reason": "HISTORICAL_BASELINE_V1_SUPERSEDED_BY_V1.1_REFERENCE_ONLY"},
    ]
    manifest = {
        "schema_version": 2,
        "kind": "E12_TRACK2_S3_ASSEMBLY_MANIFEST",
        "package_id": "E12-T2-S3-PREP-CLOSURE-2026-12-29",
        "generated_at_utc": now,
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": "PENDING_OWNER",
        "assembly_status": "PREPARED_NOT_EXECUTED",
        "assembly_executed": False,
        "assembly_execution_authorized": False,
        "merged_master_produced": False,
        "sunf_initial_implementation_allowed": False,
        "acc2_gen2_allowed": False,
        "dual_promotion_allowed": False,
        "host_authenticity_verified": False,
        "formal_qualification": False,
        "production_release": False,
        "read_only_boundary": "All inputs are read-only pins; S3 must copy to a new authorized assembly workspace and never write back upstream/archive/source/Track3.",
        "supply_current": {
            "manifest_path": "supply-v3/SUPPLY-MANIFEST.json",
            "manifest_sha256": supply_sha,
            "receipt_sha256": sha256_file(supply_rcpt) if supply_rcpt.is_file() else None,
            "raw_valid_count": supply.get("raw_valid_count"),
            "effective_n": supply.get("effective_n"),
            "value_field_applicable_items": supply.get("value_field_applicable_items"),
            "item_count": len(supply.get("entries", [])),
        },
        "track3_reference": {
            "baseline_version": t3.get("baseline_version"),
            "pack_digest": t3.get("pack_digest"),
            "manifest_sha256": t3.get("manifest_sha256"),
            "owner_acceptance": t3.get("owner_acceptance"),
            "conflicts_total": t3.get("conflicts_total"),
            "conflicts_resolved": t3.get("conflicts_resolved"),
            "adopted_concepts": t3.get("adopted_concepts"),
            "provenance_only": t3.get("provenance_only"),
            "reference_only": True,
            "provenance_only_forbidden_as_spec": True,
        },
        "summary": {
            "input_count": len(inputs),
            "input_bytes": sum(x["bytes"] or 0 for x in inputs),
            "all_inputs_exist": all(x["exists"] for x in inputs),
            "all_inputs_read_only": all(x["read_only"] for x in inputs),
            "excluded_reference_count": len(excluded),
        },
        "inputs": inputs,
        "excluded_inputs": excluded,
        "not_produced": ["MERGED_AMBP_MASTER", "SUNF_INITIAL_IMPLEMENTATION", "ACC2_GEN2", "PRODUCTION_RUNTIME", "PUBLIC_RELEASE"],
    }
    write_json(S3 / "ASSEMBLY-MANIFEST.json", manifest)
    artifacts = {x["path"]: x["sha256"] for x in inputs if x["sha256"]}
    iface = {
        "schema_version": 2,
        "kind": "E12_TRACK2_S3_INTERFACE_LIST",
        "package_id": manifest["package_id"],
        "generated_at_utc": now,
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": "PENDING_OWNER",
        "assembly_executed": False,
        "merged_master_produced": False,
        "dual_promotion_allowed": False,
        "interfaces": [
            {"id": "S2-S3-01", "name": "supply_v3_manifest", "from": "TRACK2", "to": "S3", "path": "supply-v3/SUPPLY-MANIFEST.json", "sha256": artifacts.get("supply-v3/SUPPLY-MANIFEST.json"), "fields": ["candidate_id", "quote", "decoded_mechanism", "consumer", "concept_alignment", "value_field_guard", "gate_final_verdict"], "version": "E12-TRACK2-SEMANTIC-SUPPLY/3.0.0", "state": "DELIVERED_READ_ONLY"},
            {"id": "S2-S3-02", "name": "gate_and_regression_reports", "from": "TRACK2", "to": "S3", "path": "supply-v3/DIVERSITY-REPORT.json", "sha256": artifacts.get("supply-v3/DIVERSITY-REPORT.json"), "fields": ["effective_n", "mutation_kill_rate", "shuffle_pass_rate", "template_shell_residual"], "version": "gate-3.1", "state": "DELIVERED_READ_ONLY"},
            {"id": "S2-S3-03", "name": "amdb_continuation_coverage_d2", "from": "TRACK2", "to": "S3", "path": "decoded-ambp/COVERAGE-11PLUS1-V3.json", "sha256": artifacts.get("decoded-ambp/COVERAGE-11PLUS1-V3.json"), "fields": ["verified_cells", "typed_deferral_cells", "unprocessed_cells", "no_mapping_ratio"], "version": "v3", "state": "DELIVERED_READ_ONLY"},
            {"id": "S2-S3-04", "name": "track3_v11_reference_interface", "from": "TRACK3", "to": "S3", "path": "fabric/TRACK3-INTERFACE.json", "sha256": artifacts.get("fabric/TRACK3-INTERFACE.json"), "fields": ["baseline_version", "pack_digest", "conflicts", "adoption_rule", "concept_id"], "version": "TRACK3-INTERFACE/V1.1", "state": "DELIVERED_REFERENCE_ONLY"},
            {"id": "S2-S3-05", "name": "kaf_external_reference_layer", "from": "TRACK2", "to": "S3", "path": "fabric/KAF-EXTERNAL-REFERENCE-REGISTRATION.json", "sha256": artifacts.get("fabric/KAF-EXTERNAL-REFERENCE-REGISTRATION.json"), "fields": ["layer_id", "baseline_version", "pack_digest", "owner_acceptance_receipt", "reference_only", "mixed_into_kaf_body_terms"], "version": "v1", "state": "REGISTERED_REFERENCE_ONLY"},
            {"id": "S2-S3-06", "name": "shadow_delivery_and_backflow", "from": "TRACK2", "to": "TRACK1", "path": "shadow/TRACK1-HANDOFF-ENVELOPE-V3.json", "sha256": artifacts.get("shadow/TRACK1-HANDOFF-ENVELOPE-V3.json"), "fields": ["intake_ready", "manifest_sha256", "item_count", "expected_backflow_schema", "repair_max_rounds"], "version": "v3", "state": "DELIVERED_WAITING_TRACK1_BACKFLOW"},
            {"id": "S2-S3-07", "name": "g4_disposition", "from": "TRACK2", "to": "S3", "path": "g4/G4-DISPOSITION-V3.json", "sha256": artifacts.get("g4/G4-DISPOSITION-V3.json"), "fields": ["mechanism_id", "second_seat_anchor_decision", "dual_promotion_allowed", "owner_countersign"], "version": "v3", "state": "DELIVERED_DESIGN_ONLY"},
            {"id": "S2-S3-08", "name": "e1_real_result", "from": "TRACK2", "to": "S3", "path": "holon/E1-HOLON-REAL-RESULT.json", "sha256": artifacts.get("holon/E1-HOLON-REAL-RESULT.json"), "fields": ["real_run_status", "groups_run", "drills_passed", "E1_PROMOTION_ELIGIBLE"], "version": "v3", "state": "DELIVERED_TEST_ENV_ONLY_NOT_PROMOTABLE"},
            {"id": "S2-S3-09", "name": "value_field_and_terms", "from": "TRACK2", "to": "S3", "path": "dictionary/TERM-ADJUDICATION.json", "sha256": artifacts.get("dictionary/TERM-ADJUDICATION.json"), "fields": ["prior_summary", "pending_unadjudicated", "value_field_items"], "version": "v3", "state": "DELIVERED_READ_ONLY"},
            {"id": "S2-S3-10", "name": "external_review_result", "from": "SECOND_SEAT", "to": "S3", "path": "review/EXTERNAL-SECOND-SEAT-REVIEW.json", "sha256": artifacts.get("review/EXTERNAL-SECOND-SEAT-REVIEW.json"), "fields": ["verdict", "blocking_finding_count"], "version": "v3", "state": "PRESENT" if ext_review.is_file() else "PENDING_EXTERNAL_REVIEW"},
            {"id": "S3-S4-01", "name": "assembly_input_manifest", "from": "S3", "to": "S4", "path": "s3-prep/ASSEMBLY-MANIFEST.json", "sha256": sha256_file(S3 / "ASSEMBLY-MANIFEST.json"), "fields": ["inputs", "excluded_inputs", "excluded scope"], "version": "v2", "state": "READY_FOR_AUTHORIZED_ASSEMBLY"},
            {"id": "S3-S4-02", "name": "assembly_acceptance_draft", "from": "S3", "to": "S4", "path": "s3-prep/ACCEPTANCE-CLAUSES-DRAFT.json", "sha256": sha256_file(S3 / "ACCEPTANCE-CLAUSES-DRAFT.json") if (S3 / "ACCEPTANCE-CLAUSES-DRAFT.json").exists() else None, "fields": ["clauses", "draft status", "owner acceptance"], "version": "v2", "state": "DRAFT_DESIGN_ONLY"},
            {"id": "S3-S4-03", "name": "conflict_gap_register", "from": "S3", "to": "S4", "path": "s3-prep/CONFLICT-GAP-LIST.json", "sha256": sha256_file(S3 / "CONFLICT-GAP-LIST.json") if (S3 / "CONFLICT-GAP-LIST.json").exists() else None, "fields": ["items", "closed_count", "blocking_for_actual_assembly"], "version": "v2", "state": "OPEN_TYPED_GAPS_PRESERVED"},
        ],
        "unresolved_interface_conditions": [
            "Owner authorization required before actual assembly/ACC2/Gen2/SUNF initial implementation.",
            "Track1 shadow experiment report not yet received (0 actual reports).",
            "G4 Owner countersign pending and dual promotion excluded.",
            "E1 real run completed but formal independent checker/calibration and token cost remain unavailable.",
            "Four typed deferrals and 12 OPEN_HOLD remain open.",
        ],
        "boundary": "Interface list is DESIGN_ONLY; no merged master and no assembly executed.",
    }
    write_json(S3 / "INTERFACE-LIST.json", iface)
    gaps = [
        ("CG-01", "TYPED_DEFERRAL", "P-B07/P-D09/P-D10/P-D11 remain typed deferral; D2 NO_MAPPING=4/12", "decoded-ambp/DEFERRAL-DISPOSITION.json"),
        ("CG-02", "NO_STRONG_ANCHOR", "G4: 3 mechanisms no strong anchor; 1 reference-only; all DESIGN_ONLY dual_promotion=false", "g4/G4-DISPOSITION-V3.json"),
        ("CG-03", "INHERITED_OPEN_HOLD", "12 OPEN_HOLD remain open; 0 closed", "acceptance/OPEN-HOLD-INVENTORY.json"),
        ("CG-04", "ENV_LIMITATION", "166 formal AMBP AC baseline remains NOT_RUN; 35 Track2 local checks separated", "acceptance/AC-166-FINAL-SUMMARY.json"),
        ("CG-05", "ENV_LIMITATION", "V5.5 actual 356 rows vs declared 360; delta 4 not fabricated", "dictionary/V55-RECONCILIATION.json"),
        ("CG-06", "POLICY_BOUNDARY", "172,411 PROVENANCE_ONLY Track3 concepts are forbidden as specification; 306 adopted are reference only", "fabric/TRACK3-INTERFACE.json"),
        ("CG-07", "DEPENDENCY", "Track1 shadow backflow report count = 0; receiver awaiting E12_TRACK1_EXPERIMENT_REPORT/1", "shadow/BACKFLOW-SCAN-FINAL.json"),
        ("CG-08", "NOT_RUN_RESOURCE", "E1 real 12+4 done but formal independent calibrated cross-family checker and token cost unavailable; promotion ineligible", "holon/E1-HOLON-REAL-RESULT.json"),
        ("CG-09", "POLICY_BOUNDARY", "Actual assembly requires explicit Owner authorization; merged master not produced", "s3-prep/ASSEMBLY-MANIFEST.json"),
        ("CG-10", "POLICY_BOUNDARY", "Local deterministic +1 rule acceptor is not external independent and not Owner acceptance", "supply-v3/SUPPLY-MANIFEST.json"),
    ]
    conflict_doc = {
        "schema_version": 2,
        "kind": "E12_TRACK2_S3_CONFLICT_GAP_LIST",
        "package_id": manifest["package_id"],
        "generated_at_utc": now,
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": "PENDING_OWNER",
        "assembly_executed": False,
        "merged_master_produced": False,
        "summary": {
            "total_items": len(gaps),
            "closed_count": 0,
            "blocking_for_s3_prep_count": 0,
            "blocking_for_actual_assembly_execution_count": 1,
            "note": "All skipped closures are typed/declared and evidence-bound; actual assembly remains blocked on Owner authorization.",
        },
        "items": [
            {
                "id": gid,
                "type": typ,
                "title": title,
                "closed": False,
                "blocking_for_s3_prep": False,
                "blocking_for_actual_assembly_execution": gid == "CG-09",
                "evidence_ref": ref,
                "disposition": "KEEP_OPEN_TYPED_NO_FALSE_CLOSURE",
            }
            for gid, typ, title, ref in gaps
        ],
        "boundary": "No conflict is silently closed; no assembly result is fabricated.",
    }
    write_json(S3 / "CONFLICT-GAP-LIST.json", conflict_doc)
    clauses = [
        ("S3-AC-01", "Assembly inputs hash and count", "verify every ASSEMBLY-MANIFEST input exists, bytes/sha match, and all read_only=true"),
        ("S3-AC-02", "Supply v3 gate and effective_n", "verify supply-v3 manifest/receipt hashes, raw>=74, effective_n>=74, all items FINAL_PASS, unique quotes"),
        ("S3-AC-03", "Track3 v1.1 concept alignment and loser ban", "verify concept ids/subject digests and loser oracle result all rejected/winner pass"),
        ("S3-AC-04", "Track3 interface v1.1", "verify pack digest 80472..., 21/21 conflicts resolved, provenance_only forbidden as spec"),
        ("S3-AC-05", "Shadow envelope and backflow boundary", "verify envelope intake_ready, manifest hash matches supply-v3, 0 Track1 reports or real received report, Track2 not self-adjudicating false blocks"),
        ("S3-AC-06", "G4 four mechanisms", "verify all 4 second-seat adjudicated, dual_promotion_allowed=false, Owner countersign pending"),
        ("S3-AC-07", "E1 real run", "verify 12 groups + 4 drills real, local_simulation_used=false, E1_PROMOTION_ELIGIBLE=false"),
        ("S3-AC-08", "Value-field/terms/V5.5/deferrals", "verify VF items>=1 guard pass, prior 39 adjudicated with 0 unadjudicated, V5.5 356/360, 4 typed deferral dispositioned"),
        ("S3-AC-09", "Acceptance and OPEN_HOLD", "verify 166 baseline NOT_RUN preserved, Track2 local counts separate, 12 OPEN_HOLD open"),
        ("S3-AC-10", "Claim ceilings and forbidden actions", "verify claim_ceiling=TEST_ENV_ONLY, declared=DESIGN_ONLY, owner=PENDING_OWNER, assembly_executed=false, merged_master_produced=false, no dual promotion"),
        ("S3-AC-11", "External review", "verify external second-seat review exists with verdict ACCEPT and blocking_finding_count=0 (or explicit pending block)"),
        ("S3-AC-12", "Dry-run reconciliation", "verify all dry-run structural checks true and all typed gaps preserved without false closure"),
    ]
    acc = {
        "schema_version": 2,
        "kind": "E12_TRACK2_S3_ACCEPTANCE_CLAUSES_DRAFT",
        "package_id": manifest["package_id"],
        "generated_at_utc": now,
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": "PENDING_OWNER",
        "document_status": "DESIGN_ONLY_DRAFT_NOT_ADOPTED",
        "adopted": False,
        "formal_acceptance_claimed": False,
        "assembly_executed": False,
        "merged_master_produced": False,
        "dual_promotion_allowed": False,
        "clause_count": len(clauses),
        "clauses": [
            {
                "clause_id": cid,
                "title": title,
                "status": "DRAFT_DESIGN_ONLY",
                "adopted": False,
                "owner_acceptance": "PENDING_OWNER",
                "check": check,
                "pass_condition": "deterministic check returns pass=true / exit 0 on final sealed package",
                "fail_condition": "any missing/hash-mismatched artifact, false claim, overclaim, or unverified gate -> HOLD/FAIL-CLOSED; no assembly",
            }
            for cid, title, check in clauses
        ],
        "boundary": "This is an assembly acceptance clause draft, not product qualification or Owner acceptance.",
    }
    write_json(S3 / "ACCEPTANCE-CLAUSES-DRAFT.json", acc)
    # Dry-run checks against actual state.
    e1 = json.loads((SESSION_DIR / "holon" / "E1-HOLON-REAL-RESULT.json").read_text(encoding="utf-8")) if (SESSION_DIR / "holon" / "E1-HOLON-REAL-RESULT.json").is_file() else {}
    g4 = json.loads((SESSION_DIR / "g4" / "G4-DISPOSITION-V3.json").read_text(encoding="utf-8")) if (SESSION_DIR / "g4" / "G4-DISPOSITION-V3.json").is_file() else {}
    spot = json.loads((SESSION_DIR / "checker" / "SEAT2-SPOT-V3-RESULT.json").read_text(encoding="utf-8")) if (SESSION_DIR / "checker" / "SEAT2-SPOT-V3-RESULT.json").is_file() else {}
    hidden = json.loads((SESSION_DIR / "checker" / "HIDDEN-SET-ALIGNED-V31-RUN-REVEAL.json").read_text(encoding="utf-8")) if (SESSION_DIR / "checker" / "HIDDEN-SET-ALIGNED-V31-RUN-REVEAL.json").is_file() else {}
    env = json.loads((SESSION_DIR / "shadow" / "TRACK1-HANDOFF-ENVELOPE-V3.json").read_text(encoding="utf-8")) if (SESSION_DIR / "shadow" / "TRACK1-HANDOFF-ENVELOPE-V3.json").is_file() else {}
    vf = json.loads((SESSION_DIR / "supply-v3" / "VALUE-FIELD-ITEMS.json").read_text(encoding="utf-8")) if (SESSION_DIR / "supply-v3" / "VALUE-FIELD-ITEMS.json").is_file() else {}
    terms = json.loads((SESSION_DIR / "dictionary" / "TERM-ADJUDICATION.json").read_text(encoding="utf-8")) if (SESSION_DIR / "dictionary" / "TERM-ADJUDICATION.json").is_file() else {}
    v55 = json.loads((SESSION_DIR / "dictionary" / "V55-RECONCILIATION.json").read_text(encoding="utf-8")) if (SESSION_DIR / "dictionary" / "V55-RECONCILIATION.json").is_file() else {}
    defr = json.loads((SESSION_DIR / "decoded-ambp" / "DEFERRAL-DISPOSITION.json").read_text(encoding="utf-8")) if (SESSION_DIR / "decoded-ambp" / "DEFERRAL-DISPOSITION.json").is_file() else {}
    accs = json.loads((SESSION_DIR / "acceptance" / "AC-166-FINAL-SUMMARY.json").read_text(encoding="utf-8")) if (SESSION_DIR / "acceptance" / "AC-166-FINAL-SUMMARY.json").is_file() else {}
    holds = json.loads((SESSION_DIR / "acceptance" / "OPEN-HOLD-INVENTORY.json").read_text(encoding="utf-8")) if (SESSION_DIR / "acceptance" / "OPEN-HOLD-INVENTORY.json").is_file() else {}
    review = json.loads(ext_review.read_text(encoding="utf-8")) if ext_review.is_file() else {}
    checks = [
        {"id": "DR-01", "name": "all assembly manifest inputs exist and are read-only", "pass": manifest["summary"]["all_inputs_exist"] and manifest["summary"]["all_inputs_read_only"]},
        {"id": "DR-02", "name": "supply raw>=74 and effective_n>=74", "pass": supply.get("raw_valid_count", 0) >= 74 and supply.get("effective_n", 0) >= 74},
        {"id": "DR-03", "name": "all supply items FINAL_PASS", "pass": supply.get("triple_axis_summary", {}).get("all_three_pass_items") == supply.get("effective_count")},
        {"id": "DR-04", "name": "mutation kill 1.0 and shuffle all rejected", "pass": json.loads((SESSION_DIR / "supply-v3" / "MUTATION-REPORT.json").read_text(encoding="utf-8")).get("all_killed") is True and json.loads((SESSION_DIR / "supply-v3" / "SHUFFLE-REPORT.json").read_text(encoding="utf-8")).get("all_rejected") is True},
        {"id": "DR-05", "name": "second-seat spot clean pass (20 real + 12 bad)", "pass": bool(spot.get("clean_pass")) and spot.get("counts", {}).get("real_passed") == 20 and spot.get("counts", {}).get("bad_rejected") == 12},
        {"id": "DR-06", "name": "hidden aligned direct run 30/30", "pass": bool(hidden.get("all_correct")) and hidden.get("summary", {}).get("matched") == 30},
        {"id": "DR-07", "name": "G4 four mechanisms adjudicated, dual promotion false", "pass": g4.get("summary", {}).get("second_seat_reviewed") == 4 and g4.get("summary", {}).get("dual_promotion_allowed_any") is False},
        {"id": "DR-08", "name": "E1 real 12 groups + 4 drills, not simulated", "pass": e1.get("real_run_status") == "REAL_RUN_COMPLETED_12_GROUPS_4_DRILLS" and e1.get("local_simulation_used") is False},
        {"id": "DR-09", "name": "value-field applicable supply items >=1 with guards pass", "pass": vf.get("value_field_applicable_count", 0) >= 1 and vf.get("all_guards_pass") is True},
        {"id": "DR-10", "name": "prior 39 term items adjudicated, 0 unadjudicated", "pass": terms.get("prior_summary", {}).get("items_total") == 39 and terms.get("prior_summary", {}).get("pending_unadjudicated") == 0},
        {"id": "DR-11", "name": "V5.5 356/360 reconciliation honest 4-row delta", "pass": v55.get("actual_count") == 356 and v55.get("delta_declared_minus_actual") == 4},
        {"id": "DR-12", "name": "four deferrals dispositioned, zero forced verified", "pass": defr.get("typed_deferral") == 4 and defr.get("bound_to_verified") == 0 and defr.get("unprocessed") == 0},
        {"id": "DR-13", "name": "shadow envelope bound and intake_ready true", "pass": env.get("intake_ready") is True and env.get("manifest_sha256") == supply_sha},
        {"id": "DR-14", "name": "Track1 backflow scan truthful (0 reports = NO_TRACK2_TARGET_BACKFLOW_OBSERVED)", "pass": (lambda b: b.get("track1_reports_received") == 0 and b.get("status") == "NO_TRACK2_TARGET_BACKFLOW_OBSERVED" if b.get("track1_reports_received") == 0 else b.get("track1_reports_received", 0) > 0)(json.loads((SESSION_DIR / "shadow" / "BACKFLOW-SCAN-FINAL.json").read_text(encoding="utf-8")))},
        {"id": "DR-15", "name": "166 baseline NOT_RUN preserved and 12 OPEN_HOLD open", "pass": accs.get("full_ambp_product_acceptance_claimed") is False and all(not h.get("closed", False) for h in holds.get("holds", [])) and len(holds.get("holds", [])) == 12},
        {"id": "DR-16", "name": "no merged master, assembly not executed, dual promotion false, owner pending", "pass": manifest["assembly_executed"] is False and manifest["merged_master_produced"] is False and manifest["dual_promotion_allowed"] is False and manifest["owner_acceptance"] == "PENDING_OWNER"},
        {"id": "DR-17", "name": "external review blocking 0 (if present; otherwise pending-not-claimed)", "pass": (review.get("verdict") == "ACCEPT" and review.get("blocking_finding_count") == 0) if ext_review.is_file() else True},
    ]
    dry = {
        "schema_version": 2,
        "kind": "E12_TRACK2_S3_DRY_RUN_RECONCILIATION",
        "package_id": manifest["package_id"],
        "generated_at_utc": now,
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": "PENDING_OWNER",
        "dry_run_mode": "READ_ONLY_INPUT_HASH_AND_CONTRACT_RECONCILIATION",
        "assembly_executed": False,
        "merged_master_produced": False,
        "sunf_initial_implementation_executed": False,
        "dual_promotion_allowed": False,
        "dry_run_verdict": "COMPLETE_WITH_DECLARED_TYPED_GAPS_DESIGN_ONLY" if all(c["pass"] for c in checks) else "DRY_RUN_CHECK_FAILED",
        "summary": {"checks_total": len(checks), "checks_passed": sum(1 for c in checks if c["pass"]), "checks_failed": sum(1 for c in checks if not c["pass"]), "all_checks_pass": all(c["pass"] for c in checks), "declared_gaps_preserved": len(gaps), "merged_master_produced": False},
        "checks": checks,
        "gaps_preserved": [g[0] for g in gaps],
        "external_review_status": "ACCEPT_BLOCKING_0" if ext_review.is_file() and review.get("blocking_finding_count") == 0 else ("PRESENT" if ext_review.is_file() else "PENDING_EXTERNAL_REVIEW"),
        "not_produced": manifest["not_produced"],
        "boundary": "Dry-run only; no assembly, merged master, SUNF initial implementation, ACC2/Gen2, promotion, publication, spend, or credential access.",
    }
    write_json(S3 / "DRY-RUN-RECONCILIATION.json", dry)
    write_text(S3 / "README.md", f"""# S3 組裝準備包（closure 2026-12-29）

- 狀態：`S3_ASSEMBLY_PREP_COMPLETE_DESIGN_ONLY`｜`claim_ceiling=TEST_ENV_ONLY`｜`declared_claim_ceiling=DESIGN_ONLY`｜`owner_acceptance=PENDING_OWNER`
- `assembly_executed=false`；`merged_master_produced=false`；不組裝完整 AMBP、不做 SUNF 初步實作、不開 ACC-2/Gen2、不雙升格。
- 當前 supply：`supply-v3/SUPPLY-MANIFEST.json` sha256 `{supply_sha}`，raw `{supply.get('raw_valid_count')}`，effective_n `{supply.get('effective_n')}`，VF-applicable `{supply.get('value_field_applicable_items')}`。
- Track3 引用面：`baseline-v1.1`，Owner ACCEPTED，pack `{t3.get('pack_digest')}`，306 adopted / 21 conflicts / 172,411 PROVENANCE_ONLY 明文禁用為規格；只作外部參照，不混編 KAF。
- 五件：`ASSEMBLY-MANIFEST.json`、`INTERFACE-LIST.json`、`CONFLICT-GAP-LIST.json`、`ACCEPTANCE-CLAUSES-DRAFT.json`、`DRY-RUN-RECONCILIATION.json`。
- dry-run：`{dry['summary']['checks_passed']}/{dry['summary']['checks_total']}` pass；`{dry['external_review_status']}`；所有 typed gaps 保留，0 假關閉。
""")
    write_text(S3 / "S3-HANDOFF.md", f"""# S3-HANDOFF — 軌二 closure → S3

- 交付包：`s3-prep/`（5 件 + README + 本交接），全部 `DESIGN_ONLY`、`owner_acceptance=PENDING_OWNER`。
- 組裝前置：Owner 明確授權；`CG-09` 仍 blocking actual assembly；不得把本包當成已組裝。
- 必讀限制：
  1. 166 AMBP product AC 基線仍 `NOT_RUN`，Track2 局部檢查另計，不是產品 qualification。
  2. 12 OPEN_HOLD 全開；4 個 typed deferral 未綁 canonical edition/rights/span。
  3. G4 4/4 第二席核定：3 no strong anchor、1 reference-only、全部 `dual_promotion_allowed=false` 且 Owner countersign pending。
  4. E1 real 12+4 已完成但 `E1_PROMOTION_ELIGIBLE=false`（無 calibrated cross-family checker、token cost UNKNOWN）。
  5. Track1 shadow 回流 0 筆；誤擋判定只由 Track1/independent，不由 Track2 自判。
  6. Track3 baseline-v1.1 只能作外部參照；172,411 PROVENANCE_ONLY 禁用為規格；後續 digest 變動觸發 delta 重驗。
- 下一步：Owner 審閱本包與外部審查結果後，才可決定是否授權 S3 實際組裝。
""")
    print(json.dumps({"ok": dry["summary"]["all_checks_pass"], "dry_run": dry["summary"], "external_review": dry["external_review_status"], "supply_sha": supply_sha, "inputs": len(inputs)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
