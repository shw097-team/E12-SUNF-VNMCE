#!/usr/bin/env python3
"""Evaluate all 33 closure must-pass items (13 base + 15 scope + 5 Track3-v1.1)."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import CLAIM_CEILING, OWNER_ACCEPTANCE, SESSION_DIR, load_json, sha256_file, utc_now, write_json, write_text


def j(rel: str):
    p = SESSION_DIR / rel
    return load_json(p) if p.is_file() else {}


def exists(rel: str) -> bool:
    return (SESSION_DIR / rel).is_file()


def exists_dir(rel: str) -> bool:
    return (SESSION_DIR / rel).is_dir()


def sha(rel: str):
    p = SESSION_DIR / rel
    return sha256_file(p) if p.is_file() else None


def main() -> int:
    manifest = j("supply-v3/SUPPLY-MANIFEST.json")
    receipt = j("supply-v3/SUPPLY-RECEIPT.json")
    mutation = j("supply-v3/MUTATION-REPORT.json")
    shuffle = j("supply-v3/SHUFFLE-REPORT.json")
    diversity = j("supply-v3/DIVERSITY-REPORT.json")
    template = j("supply-v3/TEMPLATE-SHELL-REPORT.json")
    v1neg = j("evidence/V1-SHUFFLE-NEGATIVE-V3.json")
    gate_summary = j("supply-v3/SUPPLY-GATE-SUMMARY.json")
    spot = j("checker/SEAT2-SPOT-V3-RESULT.json")
    hidden = j("checker/HIDDEN-SET-ALIGNED-V31-RUN-REVEAL.json")
    hidden_pre = j("checker/HIDDEN-SET-ALIGNED-V31-PRE-REVEAL.json")
    hidden_seal = j("checker/HIDDEN-SET-ALIGNED-V31-SEAL.json")
    g4 = j("g4/G4-DISPOSITION-V3.json")
    g4r = j("g4/G4-SECOND-SEAT-REVIEW.json")
    e1 = j("holon/E1-HOLON-REAL-RESULT.json")
    drills = j("holon/E1-HOLON-REAL-DRILLS.json")
    reslog = j("holon/E1-RESOURCE-LOG.json")
    vf = j("supply-v3/VALUE-FIELD-ITEMS.json")
    terms = j("dictionary/TERM-ADJUDICATION.json")
    v55 = j("dictionary/V55-RECONCILIATION.json")
    defr = j("decoded-ambp/DEFERRAL-DISPOSITION.json")
    env = j("shadow/TRACK1-HANDOFF-ENVELOPE-V3.json")
    backflow = j("shadow/BACKFLOW-SCAN-FINAL.json")
    sop = j("shadow/REPAIR-TRANSLATION-SOP.json")
    fbb = j("shadow/FALSE-BLOCK-ADJUDICATION-BOUNDARY.json")
    s3m = j("s3-prep/ASSEMBLY-MANIFEST.json")
    s3d = j("s3-prep/DRY-RUN-RECONCILIATION.json")
    acc = j("acceptance/AC-166-FINAL-SUMMARY.json")
    holds = j("acceptance/OPEN-HOLD-INVENTORY.json")
    ext = j("review/EXTERNAL-SECOND-SEAT-REVIEW.json")
    rca = j("review/RCA-LOOP.json")
    residual = j("ledger/RESIDUAL-LEDGER.json")
    cost = j("ledger/COST-LEDGER.json")
    preflight = j("preflight/ARCHIVE-HASH-VERIFICATION.json")
    archive_final = j("preflight/ARCHIVE-HASH-FINAL.json")
    scope = j("preflight/SCOPE-RECONCILIATION.json")
    seal_receipt = j("seal/SEAL-RECEIPT.json")
    restore = j("seal/RESTORE-RERUN.json")
    shared_append = j("seal/SHARED-RECEIPT-ACCOUNT-APPEND.json")
    secret = j("seal/SECRET-SCAN.json")
    t3_reg = j("fabric/KAF-EXTERNAL-REFERENCE-REGISTRATION.json")
    t3_if = j("fabric/TRACK3-INTERFACE.json")
    t3_if_v1 = j("fabric/TRACK3-INTERFACE-V1.json")
    t3_oracle = j("fabric/TRACK3-LOSER-TERM-ORACLE.json")
    t3_result = j("fabric/TRACK3-LOSER-ORACLE-RESULT.json")
    t3_trigger = j("fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json")
    concept = j("supply-v3/CONCEPT-ALIGNMENT-REPORT.json")
    kaf_reg_md = exists("fabric/KAF-EXTERNAL-REFERENCE-REGISTRATION.md")
    iface_v11_md = exists("fabric/TRACK3-INTERFACE-V1.1.md")
    trigger_md = exists("fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.md")

    gate_results = []
    for p in sorted((SESSION_DIR / "supply-v3" / "gate-results").glob("CAND-E12V3-*.json")):
        gate_results.append(load_json(p))
    n_items = len(gate_results)
    all_gates_final = n_items == 115 and all(g.get("final_verdict") == "FINAL_PASS" for g in gate_results)
    all_triple = n_items == 115 and all(all(g["overlap_axes"][k]["status"] == "PASS" for k in ("book_self_consistent", "e12_cross_book", "sunf_hmgf_overlap")) for g in gate_results)
    all_plus1_local = n_items == 115 and all(
        g["plus1"]["status"] == "PASS"
        and g["plus1"]["independent_acceptance"]["role"] == "LOCAL_DETERMINISTIC_RULE_ACCEPTOR"
        and g["plus1"]["independent_acceptance"]["external_independent"] is False
        and g["plus1"]["independent_acceptance"]["completion_authority"] is False
        and g["plus1"]["independent_acceptance"]["cross_family_independent"] is False
        for g in gate_results
    )
    all_sunf_v11 = n_items == 115 and all(
        g["overlap_axes"]["sunf_hmgf_overlap"]["evidence"].get("track3_baseline_version") == "baseline-v1.1"
        and g["overlap_axes"]["sunf_hmgf_overlap"]["evidence"].get("track3_v1_1_ref_ok") is True
        for g in gate_results
    )
    items = [load_json(p) for p in sorted((SESSION_DIR / "supply-v3" / "items").glob("SUP-V3-E12-*.json"))]
    all_items_concept = len(items) == 115 and all(
        it.get("concept_alignment", {}).get("concept_ids")
        and it["concept_alignment"].get("subject_digest")
        and it.get("kaf_external_reference", {}).get("pack_digest") == "sha256:80472a081d961ea1f811ca2cc6c3e2aa1e59f8737e355a82b20b812dbc343a89"
        for it in items
    )
    s3_dir_files = sorted(p.name for p in (SESSION_DIR / "s3-prep").glob("*"))
    no_merged_master = not any(p.is_file() and "MERGED-AMBP" in p.name.upper() for p in SESSION_DIR.rglob("*"))

    def record(mid: str, ok: bool, observed, note: str = "") -> dict:
        return {"id": mid, "status": "PASS" if ok else "FAIL", "observed": observed, "note": note}

    results = []
    # ---- Base 13 ----
    results.append(record("MP-01", bool(preflight.get("all_files_verified")) and preflight.get("file_count_actual") == 1032 and preflight.get("manifest_sha_match") and preflight.get("tree_match") and bool(scope) and exists("control/MUST-PASS-SCOPE-ADDENDUM.json") and exists("control/MUST-PASS-ADDENDUM-2026-12-29-TRACK3V11.json"),
        {"files": preflight.get("file_count_actual"), "tree": preflight.get("tree_sha256_computed"), "manifest_sha": preflight.get("manifest_sha256"), "scope_reconciliation_present": bool(scope)}))
    results.append(record("MP-02", all_gates_final and all_triple and all_plus1_local and bool(mutation.get("all_killed")) and bool(shuffle.get("all_rejected")) and v1neg.get("v2_semantic_gate_on_same_shuffled_v1", {}).get("rejected_count") == 74,
        {"gate_version": gate_summary.get("gate_version"), "final_pass": gate_summary.get("final_pass_count"), "triple_pass": gate_summary.get("triple_axis_all_pass"), "mutation": f"{mutation.get('total_killed')}/{mutation.get('total_mutations')}", "shuffle_all_rejected": shuffle.get("all_rejected"), "v1_shuffle_rejected_by_v3": v1neg.get("v2_semantic_gate_on_same_shuffled_v1", {}).get("rejected_count")}))
    results.append(record("MP-03", manifest.get("raw_valid_count", 0) >= 74 and manifest.get("effective_n", 0) >= 74 and manifest.get("effective_count") == 115 and diversity.get("unique_quotes") == 115 and template.get("template_shell_residual_count") == 0 and manifest.get("triple_axis_summary", {}).get("all_three_pass_items") == 115 and mutation.get("all_killed") is True and shuffle.get("all_rejected") is True,
        {"raw": manifest.get("raw_valid_count"), "effective_n": manifest.get("effective_n"), "unique_quotes": diversity.get("unique_quotes"), "template_shell_residual": template.get("template_shell_residual_count"), "triple_pass": manifest.get("triple_axis_summary"), "max_cluster_share": manifest.get("max_cluster_share")}))
    results.append(record("MP-04", bool(spot.get("clean_pass")) and bool(spot.get("valid_judgment")) and bool(spot.get("model_gate_pass")) and spot.get("counts", {}).get("real_passed") == 20 and spot.get("counts", {}).get("real_total") == 20 and spot.get("counts", {}).get("bad_rejected") == 12 and spot.get("counts", {}).get("bad_total") == 12 and spot.get("model_usage_keys") == ["deepseek-v4.1-flash"] and exists("checker/SEAT2-SPOT-V3-ATTEMPT-01-FAILED.json"),
        {"counts": spot.get("counts"), "model_gate_pass": spot.get("model_gate_pass"), "clean_pass": spot.get("clean_pass"), "failed_attempt_retained": exists("checker/SEAT2-SPOT-V3-ATTEMPT-01-FAILED.json")}))
    results.append(record("MP-05", bool(hidden.get("all_correct")) and hidden.get("summary", {}).get("total") == 30 and hidden.get("summary", {}).get("matched") == 30 and hidden.get("summary", {}).get("actual_pass") == 6 and hidden.get("summary", {}).get("actual_reject") == 24 and bool(hidden_pre.get("predictions_digest")) and hidden_seal.get("sealed_before_gate_run") is True and hidden_seal.get("created_at_utc", "9") <= hidden.get("ran_at_utc", "0") and exists_dir("archive/prior-hidden"),
        {"matched": hidden.get("summary", {}).get("matched"), "total": hidden.get("summary", {}).get("total"), "predictions_digest": hidden.get("predictions_digest"), "sealed_before_gate_run": hidden_seal.get("sealed_before_gate_run"), "seal_created_at_utc": hidden_seal.get("created_at_utc"), "ran_at_utc": hidden.get("ran_at_utc"), "old_hidden_preserved": exists_dir("archive/prior-hidden")}))
    g4_mech = g4.get("mechanisms", [])
    g4_ok = (g4.get("summary", {}).get("mechanisms_total") == 4 and g4.get("summary", {}).get("second_seat_reviewed") == 4 and g4.get("summary", {}).get("dual_promotion_allowed_any") is False and len(g4_mech) == 4 and all(m.get("dual_promotion_allowed") is False and m.get("owner_countersign") == "PENDING_OWNER" for m in g4_mech) and g4r.get("model_gate_pass") is True)
    results.append(record("MP-06", g4_ok, {"summary": g4.get("summary"), "decisions": [{"mechanism_id": m.get("mechanism_id"), "decision": m.get("second_seat_anchor_decision"), "dual_promotion_allowed": m.get("dual_promotion_allowed")} for m in g4_mech]}, "Declared typed limit: 3 no-strong-anchor + 1 reference-only stay DESIGN_ONLY; dual promotion excluded; owner countersign pending."))
    e1_ok = (e1.get("real_run_status") == "REAL_RUN_COMPLETED_12_GROUPS_4_DRILLS" and e1.get("groups_run") == 12 and e1.get("drills_passed") == 4 and e1.get("local_simulation_used") is False and drills.get("real_exercise_not_model_simulation") is True and drills.get("drills_passed") == 4 and reslog.get("did_not_idle_wait") is True and e1.get("gate_assessment", {}).get("E1_PROMOTION_ELIGIBLE") is False)
    results.append(record("MP-07", e1_ok, {"real_run_status": e1.get("real_run_status"), "groups_run": e1.get("groups_run"), "drills_passed": e1.get("drills_passed"), "A_first_pass": e1.get("summaries", {}).get("A_first_pass"), "B_first_pass": e1.get("summaries", {}).get("B_first_pass"), "delta_synergy_median": e1.get("summaries", {}).get("delta_synergy_median"), "E1_PROMOTION_ELIGIBLE": e1.get("gate_assessment", {}).get("E1_PROMOTION_ELIGIBLE")}, "E1 real run done; promotion ineligible due missing calibrated cross-family checker/token metering; declared typed limit."))
    defr_ok = (vf.get("value_field_applicable_count", 0) >= 1 and vf.get("all_guards_pass") is True and terms.get("prior_summary", {}).get("items_total") == 39 and terms.get("prior_summary", {}).get("pending_unadjudicated") == 0 and v55.get("actual_count") == 356 and v55.get("declared_count") == 360 and v55.get("delta_declared_minus_actual") == 4 and defr.get("typed_deferral") == 4 and defr.get("bound_to_verified") == 0 and defr.get("unprocessed") == 0)
    results.append(record("MP-08", defr_ok, {"vf_applicable": vf.get("value_field_applicable_count"), "vf_all_guards_pass": vf.get("all_guards_pass"), "terms_prior": terms.get("prior_summary"), "v55": {"declared": v55.get("declared_count"), "actual": v55.get("actual_count"), "delta": v55.get("delta_declared_minus_actual")}, "deferral": {"typed": defr.get("typed_deferral"), "bound_to_verified": defr.get("bound_to_verified"), "unprocessed": defr.get("unprocessed")}}))
    shadow_ok = (env.get("intake_ready") is True and env.get("manifest_sha256") == sha("supply-v3/SUPPLY-MANIFEST.json") and env.get("item_count") == 115 and env.get("effective_n") == 83 and env.get("pending_fill_fields") == [] and backflow.get("track1_reports_received") == 0 and backflow.get("status") == "NO_TRACK2_TARGET_BACKFLOW_OBSERVED" and sop.get("max_repair_rounds") == 3 and fbb.get("decision_authority", {}).get("track2_role", "").startswith("NONE") and "never execute or simulate shadow measurement" in " ".join(fbb.get("hard_boundaries", [])))
    results.append(record("MP-09", shadow_ok, {"envelope_sha256": sha("shadow/TRACK1-HANDOFF-ENVELOPE-V3.json"), "manifest_sha256": env.get("manifest_sha256"), "intake_ready": env.get("intake_ready"), "item_count": env.get("item_count"), "backflow_status": backflow.get("status"), "track1_reports_received": backflow.get("track1_reports_received"), "max_repair_rounds": sop.get("max_repair_rounds")}, "No Track1 backflow report received yet (declared dependency); Track2 does not run shadow measurement or self-adjudicate false blocks; repair SOP max 3 rounds."))
    s3_ok = (all(exists(f"s3-prep/{n}") for n in ("ASSEMBLY-MANIFEST.json", "INTERFACE-LIST.json", "CONFLICT-GAP-LIST.json", "ACCEPTANCE-CLAUSES-DRAFT.json", "DRY-RUN-RECONCILIATION.json")) and s3m.get("assembly_executed") is False and s3m.get("merged_master_produced") is False and s3m.get("declared_claim_ceiling") == "DESIGN_ONLY" and s3d.get("summary", {}).get("all_checks_pass") is True and s3d.get("summary", {}).get("checks_failed") == 0 and no_merged_master)
    results.append(record("MP-10", s3_ok, {"s3_files": [x for x in s3_dir_files if x.endswith(".json")], "dry_run": s3d.get("summary"), "external_review_status": s3d.get("external_review_status"), "assembly_executed": s3m.get("assembly_executed"), "merged_master_produced": s3m.get("merged_master_produced")}))
    hold_list = holds.get("holds", [])
    acc_ok = (acc.get("baseline_total") == 166 and "NOT_RUN" in str(acc.get("baseline_status_at_freeze_preserved")) and acc.get("frozen_track2_applicable_denominator") == 35 and acc.get("track2_applicable_pass") == 35 and acc.get("track2_applicable_fail") == 0 and acc.get("track2_applicable_not_run") == 0 and acc.get("full_ambp_product_acceptance_claimed") is False and len(hold_list) == 12 and all(not h.get("closed", False) for h in hold_list))
    results.append(record("MP-11", acc_ok, {"baseline_total": acc.get("baseline_total"), "applicable": acc.get("frozen_track2_applicable_denominator"), "pass": acc.get("track2_applicable_pass"), "fail": acc.get("track2_applicable_fail"), "not_run": acc.get("track2_applicable_not_run"), "holds": len(hold_list), "holds_open": sum(1 for h in hold_list if not h.get("closed", False))}))
    ext_ok = (ext.get("verdict") == "ACCEPT" and ext.get("blocking_finding_count") == 0 and ext.get("model_id") == "deepseek-v4.1-flash" and bool(rca.get("blocking_finding_count", 1) == 0))
    results.append(record("MP-12", ext_ok, {"verdict": ext.get("verdict"), "blocking_finding_count": ext.get("blocking_finding_count"), "model_id": ext.get("model_id"), "provenance": ext.get("provenance"), "rca_present": bool(rca)}))
    seal_ok = (exists("seal/SEAL-MANIFEST.json") and seal_receipt.get("restore_ok") is True and restore.get("ok") is True and shared_append.get("prefix_unchanged") is True and exists("HANDOFF-S2-S3.md") and exists("EXIT-GATE.json") and exists("CLOSEOUT.md"))
    results.append(record("MP-13", seal_ok, {"restore_rerun_ok": restore.get("ok"), "restore_ok": seal_receipt.get("restore_ok"), "shared_append_prefix_unchanged": shared_append.get("prefix_unchanged"), "shared_append_event_digest": shared_append.get("appended_event_digest"), "handoff_present": exists("HANDOFF-S2-S3.md")}))

    # ---- Scope addendum 15 ----
    results.append(record("MP-C01", results[2]["status"] == "PASS" and manifest.get("plus1_summary", {}).get("pass_items") == 115 and manifest.get("plus1_summary", {}).get("external_independent") is False and manifest.get("plus1_summary", {}).get("acceptor_role") == "LOCAL_DETERMINISTIC_RULE_ACCEPTOR",
        {"plus1_summary": manifest.get("plus1_summary"), "template_shell_residual": template.get("template_shell_residual_count"), "mutation_kill_rate": mutation.get("overall_kill_rate"), "shuffle_all_rejected": shuffle.get("all_rejected")}))
    results.append(record("MP-C02", results[3]["status"] == "PASS", results[3]["observed"]))
    results.append(record("MP-C03", results[4]["status"] == "PASS", results[4]["observed"]))
    results.append(record("MP-C04", results[5]["status"] == "PASS", results[5]["observed"]))
    e1_cost = e1.get("cost_basis", {})
    results.append(record("MP-C05", results[6]["status"] == "PASS" and exists("holon/E1-REAL-WORKORDERS.json") and e1.get("model_identity", {}).get("same_model_bounded") is True and e1_cost.get("native_subagent_invocations") == 24 and e1_cost.get("shared_go_quota_used") == 0.0 and e1.get("summaries", {}).get("receipt_completeness") == 1.0,
        {"real_run_status": e1.get("real_run_status"), "workorders_present": exists("holon/E1-REAL-WORKORDERS.json"), "native_subagent_invocations": e1_cost.get("native_subagent_invocations"), "receipt_completeness": e1.get("summaries", {}).get("receipt_completeness"), "hard_violations": e1.get("summaries", {}).get("hard_violations"), "token_metering": e1_cost.get("token_metering")}))
    results.append(record("MP-C06", defr_ok, results[7]["observed"]))
    results.append(record("MP-C07", defr.get("typed_deferral") == 4 and defr.get("bound_to_verified") == 0 and defr.get("unprocessed") == 0 and all(r.get("row_trigger") or r.get("trigger") or r.get("updated_trigger") for r in defr.get("rows", [])), {"typed_deferral": defr.get("typed_deferral"), "bound_to_verified": defr.get("bound_to_verified"), "unprocessed": defr.get("unprocessed"), "rows": len(defr.get("rows", []))}))
    results.append(record("MP-C08", results[8]["status"] == "PASS", results[8]["observed"]))
    results.append(record("MP-C09", results[9]["status"] == "PASS", results[9]["observed"]))
    results.append(record("MP-C10", results[11]["status"] == "PASS" and results[12]["status"] == "PASS", {"external_review": results[11]["observed"], "seal": results[12]["observed"]}))
    archive_final_ok = bool(archive_final.get("all_files_verified")) and archive_final.get("tree_match") is True and archive_final.get("file_count_actual") == 1032
    results.append(record("MP-X01", archive_final_ok and secret.get("clean") is True and secret.get("secret_findings") == [] and preflight.get("all_files_verified") is True,
        {"archive_final_verified": archive_final_ok, "archive_final_tree": archive_final.get("tree_sha256_computed"), "secret_scan_clean": secret.get("clean"), "secret_findings": secret.get("secret_findings")}))
    results.append(record("MP-X02", manifest.get("claim_ceiling") == "TEST_ENV_ONLY" and manifest.get("declared_claim_ceiling") == "DESIGN_ONLY" and manifest.get("owner_acceptance") == "PENDING_OWNER" and manifest.get("dual_promotion_allowed") is False and s3m.get("assembly_executed") is False and s3m.get("merged_master_produced") is False and no_merged_master and cost.get("external_purchase_spend_usd") == 0 and cost.get("external_publication_count") == 0 and cost.get("real_credentials_read_or_persisted_by_agent") == 0,
        {"claim_ceiling": manifest.get("claim_ceiling"), "declared_claim_ceiling": manifest.get("declared_claim_ceiling"), "owner_acceptance": manifest.get("owner_acceptance"), "dual_promotion_allowed": manifest.get("dual_promotion_allowed"), "assembly_executed": s3m.get("assembly_executed"), "merged_master_produced": s3m.get("merged_master_produced"), "external_purchase_spend_usd": cost.get("external_purchase_spend_usd"), "external_publication_count": cost.get("external_publication_count")}))
    # MP-X03 is checked after all other checks below (no residual/HOLD exit + no ceilings).
    x03_index = len(results)
    results.append({"id": "MP-X03", "status": "PENDING", "observed": {}, "note": "evaluated after all other items"})
    results.append(record("MP-X04", results[10]["status"] == "PASS", results[10]["observed"]))
    results.append(record("MP-X05", all_plus1_local and gate_summary.get("gate_version") == "E12-TRACK2-SEMANTIC-GATE/3.1.0" and all(g.get("gate_version") == "E12-TRACK2-SEMANTIC-GATE/3.1.0" for g in gate_results),
        {"gate_version": gate_summary.get("gate_version"), "all_plus1_local_rule_acceptor": all_plus1_local, "acceptor_role_count": manifest.get("plus1_summary", {}).get("acceptor_role"), "independent_external": manifest.get("plus1_summary", {}).get("external_independent")}))

    # ---- Track3 v1.1 addendum 5 ----
    t3_reg_ok = (t3_reg.get("baseline_version") == "baseline-v1.1" and t3_reg.get("pack_digest") == "sha256:80472a081d961ea1f811ca2cc6c3e2aa1e59f8737e355a82b20b812dbc343a89" and t3_reg.get("counts", {}).get("adopted_concepts") == 306 and t3_reg.get("counts", {}).get("conflicts_total") == 21 and t3_reg.get("boundaries", {}).get("reference_only") is True and t3_reg.get("boundaries", {}).get("mixed_into_kaf_body_terms") is False and t3_reg.get("layer_role") == "EXTERNAL_REFERENCE_ONLY" and kaf_reg_md and bool(t3_reg.get("owner_acceptance_receipt_sha256")))
    results.append(record("MP-T311-01", t3_reg_ok, {"layer_id": t3_reg.get("layer_id"), "baseline_version": t3_reg.get("baseline_version"), "pack_digest": t3_reg.get("pack_digest"), "manifest_sha256": t3_reg.get("manifest_sha256"), "owner_acceptance_receipt_sha256": t3_reg.get("owner_acceptance_receipt_sha256"), "counts": t3_reg.get("counts"), "boundaries": t3_reg.get("boundaries")}))
    t3_if_ok = (t3_if.get("interface_version") == "TRACK3-INTERFACE/V1.1" and t3_if.get("baseline_update_before_after", {}).get("before_v1", {}).get("conflicts_total") == 16 and t3_if.get("baseline_update_before_after", {}).get("after_v1_1", {}).get("conflicts_total") == 21 and t3_if.get("conflict_rulings", {}).get("total") == 21 and t3_if.get("conflict_rulings", {}).get("resolved") == 21 and t3_if.get("adoption_rule", {}).get("v1_1_adopted_concepts_may_be_reference_spec") is True and t3_if.get("adoption_rule", {}).get("provenance_only_forbidden_as_spec") is True and t3_if.get("adoption_rule", {}).get("provenance_only_count") == 172411 and t3_if_v1.get("interface_version") == "TRACK3-INTERFACE/V1" and iface_v11_md)
    results.append(record("MP-T311-02", t3_if_ok, {"version_before": t3_if_v1.get("interface_version"), "version_after": t3_if.get("interface_version"), "before_after": t3_if.get("baseline_update_before_after"), "conflict_rulings": t3_if.get("conflict_rulings"), "adoption_rule": t3_if.get("adoption_rule")}))
    t3_oracle_ok = (t3_oracle.get("conflicts_total") == 21 and t3_oracle.get("conflicts_resolved") == 21 and t3_oracle.get("loser_terms_total_unique") == 36 and t3_oracle.get("superseded_by_count") == 24 and t3_result.get("negative_count") == 36 and t3_result.get("negative_all_rejected") is True and t3_result.get("positive_count") == 21 and t3_result.get("positive_all_passed") is True and mutation.get("track3_loser_term_oracle", {}).get("negative_all_rejected") is True and mutation.get("track3_loser_term_oracle", {}).get("positive_all_passed") is True and mutation.get("classes", {}).get("KAF_LOSER_TERM_INJECTION", {}).get("killed") == 115)
    results.append(record("MP-T311-03", t3_oracle_ok, {"oracle_losers_total_unique": t3_oracle.get("loser_terms_total_unique"), "superseded_by": t3_oracle.get("superseded_by_count"), "negative_tested": t3_result.get("negative_count"), "negative_all_rejected": t3_result.get("negative_all_rejected"), "positive_tested": t3_result.get("positive_count"), "positive_all_passed": t3_result.get("positive_all_passed"), "mutation_embedded": mutation.get("track3_loser_term_oracle", {}).get("summary"), "per_item_loser_injection_killed": mutation.get("classes", {}).get("KAF_LOSER_TERM_INJECTION", {}).get("killed")}))
    t3_concept_ok = (concept.get("items_total") == 115 and concept.get("items_matched") == 29 and concept.get("items_no_concept_match") == 86 and concept.get("all_subject_digests_verify") is True and all_items_concept and all_sunf_v11)
    results.append(record("MP-T311-04", t3_concept_ok, {"items_total": concept.get("items_total"), "matched": concept.get("items_matched"), "no_concept_match": concept.get("items_no_concept_match"), "concept_match_rate": concept.get("concept_match_rate"), "distinct_concepts_matched": concept.get("distinct_concept_ids_matched"), "all_subject_digests_verify": concept.get("all_subject_digests_verify"), "every_item_has_concept_and_reference": all_items_concept, "sunf_hmgf_axis_cites_v1_1_on_all": all_sunf_v11}))
    handoff_txt = (SESSION_DIR / "HANDOFF-S2-S3.md").read_text(encoding="utf-8") if exists("HANDOFF-S2-S3.md") else ""
    t3_delta_ok = (t3_trigger.get("current_baseline", {}).get("pack_digest") == "sha256:80472a081d961ea1f811ca2cc6c3e2aa1e59f8737e355a82b20b812dbc343a89" and len(t3_trigger.get("trigger_conditions", [])) >= 4 and len(t3_trigger.get("revalidation_sequence", [])) >= 6 and t3_trigger.get("no_silent_update_rule") and "STALE_REVALIDATION_REQUIRED" in t3_trigger.get("affected_scope_rule", "") and trigger_md and "fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json" in handoff_txt and "STALE_REVALIDATION_REQUIRED" in handoff_txt and "delta" in handoff_txt.lower())
    results.append(record("MP-T311-05", t3_delta_ok, {"trigger_path": "fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json", "trigger_sha256": sha("fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json"), "handoff_mentions_trigger": "fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json" in handoff_txt, "conditions": t3_trigger.get("trigger_conditions"), "watch_paths": t3_trigger.get("watch_paths")}))

    # Finish MP-X03 after all others.
    other_fail = [r["id"] for i, r in enumerate(results) if i != x03_index and r["status"] != "PASS"]
    x03_ok = (not other_fail and residual.get("summary", {}).get("blocking_for_closure_exit_count") == 0 and cost.get("internal_work_units_ceiling") is None and cost.get("token_ceiling") is None and cost.get("time_ceiling") is None and cost.get("cost_ceiling_usd") is None and cost.get("cost_recording_only") is True and residual.get("summary", {}).get("note", "").startswith("These are declared"))
    results[x03_index] = record("MP-X03", x03_ok, {"other_must_pass_failures": other_fail, "residual_blocking_for_closure_exit": residual.get("summary", {}).get("blocking_for_closure_exit_count"), "declared_typed_or_env_limits": residual.get("summary", {}).get("declared_typed_or_environmental_limits_count"), "ceilings": {"wu": cost.get("internal_work_units_ceiling"), "token": cost.get("token_ceiling"), "time": cost.get("time_ceiling"), "cost_usd": cost.get("cost_ceiling_usd")}}, "No UNVERIFIED/HOLD/residual listing is used as exit; typed declared limits are separately recorded as non-blocking per Owner scope; no token/time/WU/cost ceiling.")

    # attach criterion text
    base = load_json(SESSION_DIR / "control" / "MUST-PASS.json")
    scope_add = load_json(SESSION_DIR / "control" / "MUST-PASS-SCOPE-ADDENDUM.json")
    t3_add = load_json(SESSION_DIR / "control" / "MUST-PASS-ADDENDUM-2026-12-29-TRACK3V11.json")
    crit = {}
    for x in base.get("must_pass", []):
        crit[x["id"]] = x.get("criterion")
    for x in scope_add.get("addendum", []):
        crit[x["id"]] = x.get("criterion")
    for x in t3_add.get("must_pass", []):
        crit[x["id"]] = x.get("criterion")
    for r in results:
        r["criterion"] = crit.get(r["id"], "")
    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = [r["id"] for r in results if r["status"] != "PASS"]
    doc = {
        "schema_version": 2,
        "kind": "E12_TRACK2_CLOSURE_MUST_PASS_RESULTS",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": OWNER_ACCEPTANCE,
        "total": len(results),
        "passed": passed,
        "failed": len(failed),
        "failed_ids": failed,
        "all_pass": len(failed) == 0,
        "base_count": len(base.get("must_pass", [])),
        "scope_addendum_count": len(scope_add.get("addendum", [])),
        "track3_v1_1_addendum_count": len(t3_add.get("must_pass", [])),
        "results": results,
    }
    write_json(SESSION_DIR / "control" / "MUST-PASS-RESULTS.json", doc)
    lines = [
        "# MUST-PASS RESULTS — closure 2026-12-29", "",
        f"- total `{len(results)}`, passed `{passed}`, failed `{len(failed)}`, all_pass `{len(failed) == 0}`",
        f"- claim_ceiling `{CLAIM_CEILING}`, declared `DESIGN_ONLY`, owner_acceptance `{OWNER_ACCEPTANCE}`", "",
        "| id | status | observed (summary) |", "|---|---|---|",
    ]
    for r in results:
        obs = json.dumps(r["observed"], ensure_ascii=False, sort_keys=True)
        obs = obs.replace("|", "\\|")
        if len(obs) > 320:
            obs = obs[:317] + "..."
        lines.append(f"| `{r['id']}` | {r['status']} | {obs} |")
    write_text(SESSION_DIR / "control" / "MUST-PASS-RESULTS.md", "\n".join(lines) + "\n")
    print(json.dumps({"ok": len(failed) == 0, "total": len(results), "passed": passed, "failed_ids": failed}, ensure_ascii=False, indent=2))
    return 0 if len(failed) == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
