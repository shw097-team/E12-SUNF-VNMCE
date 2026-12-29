"""Temporary E12 decode pipeline: pinned span -> candidate -> semantic GATE -> receipt."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .common import (
    CLAIM_CEILING,
    OWNER_ACCEPTANCE,
    SESSION_DIR,
    SUPPLY_CEILING,
    canonical_json,
    load_json,
    resolve_e12_source,
    sha256_file,
    sha256_text,
    utc_now,
)
from .receipt_ledger import append_receipt
from .semantic_decoder import (
    MECHANISM_MODELS,
    PROFILES,
    build_consumer_input_projection,
    decode_mechanism,
)
from .semantic_gate import GATE_VERSION, gate_item
from .span_semantics import verify_quote_span
from .overlap_axes import (
    E12_CROSS_BOOK_NOTES,
    PRIOR_COVERAGE,
    SUNF_OVERLAP_MAP,
    clause_index,
)
from .track3_bridge import (
    TRACK3_V11_PACK_DIGEST,
    align_concepts,
    subject_digest,
    verify_baseline_v11,
)

CLAUSE_LIBRARY_PATH = SESSION_DIR.parent / "track2-e12-decode-2026-12-28" / "clause-library" / "CLAUSE_LIBRARY.json"


def clause_titles() -> dict[str, str]:
    return {cid: r.get("title", "") for cid, r in clause_index(include_additive=True).items()}


def build_item(
    *,
    sequence: int,
    profile_id: str,
    mechanism_id: str,
    source_file: str,
    start_line: int,
    end_line: int | None = None,
) -> dict[str, Any]:
    end_line = end_line or start_line
    if profile_id not in PROFILES:
        raise ValueError(f"PROFILE_NOT_VERIFIED_OR_UNKNOWN:{profile_id}")
    if mechanism_id not in MECHANISM_MODELS:
        raise ValueError(f"UNKNOWN_MECHANISM:{mechanism_id}")
    path = resolve_e12_source(source_file)
    raw = path.read_text(encoding="utf-8-sig").splitlines()
    if not (1 <= start_line <= end_line <= len(raw)):
        raise IndexError("SPAN_OUT_OF_RANGE")
    quote_text = "\n".join(raw[start_line - 1:end_line])
    if len(quote_text.strip()) < 12:
        raise ValueError("SPAN_TOO_SHORT")
    titles = clause_titles()
    decoded = decode_mechanism(quote_text, profile_id, mechanism_id, titles)
    cid = f"CAND-E12V3-{sequence:03d}"
    sid = f"SUP-V3-E12-{sequence:03d}"
    quote = {
        "source_file": source_file,
        "start_line": start_line,
        "end_line": end_line,
        "quote_text": quote_text,
        "quote_sha256": sha256_text(quote_text),
        "source_sha256": sha256_file(path),
        "locator": f"{source_file}:L{start_line}-L{end_line}",
        "anchor_text": decoded["quote_evidence_terms"][0] if decoded["quote_evidence_terms"] else f"L{start_line}",
    }
    model = MECHANISM_MODELS[mechanism_id]
    consumer_ref = {
        **model["consumer"],
        "consumer_id": model["consumer"]["symbol"],
        "capability": mechanism_id,
        "adapter_boundary": "local_scaffold_only_no_track1_write",
        "component_slot": "SCAFFOLD_POLICY_KERNEL" if model["consumer"]["module"].endswith("profile_policy_kernel") else "SCAFFOLD_INTERFACE",
        "part_name": Path(model["consumer"]["path"]).stem,
        "interface": f"{model['consumer']['module']}.{model['consumer']['symbol']}",
        "component_version": "E12-TRACK2-SCAFFOLD/3.0.0",
        "component_pin_sha256": sha256_file(SESSION_DIR / model["consumer"]["path"]),
    }
    prior = load_json(PRIOR_COVERAGE)
    cell = next((c for c in prior.get("cells", []) if c.get("profile_id") == profile_id), None)
    if not cell or cell.get("cell_status") != "VERIFIED":
        raise ValueError(f"PROFILE_CELL_NOT_VERIFIED:{profile_id}")
    cross_book_binding = {
        "profile_cell": profile_id,
        "profile_cell_status": cell.get("cell_status"),
        "profile_cell_quote_sha256": cell.get("quote_sha256"),
        "profile_cell_source_line": cell.get("source_line"),
        "e12_products": ["E12_CRE_DECODE_IR", "E12_KAF_TYPED_CANDIDATE", "E12_AMBP_CONTINUATION"],
        "cross_book_note": E12_CROSS_BOOK_NOTES[mechanism_id],
    }
    cidx = clause_index(include_additive=True)
    sunf_ids = [x for x in SUNF_OVERLAP_MAP[mechanism_id] if x in cidx]
    sunf_binding = {
        "sunf_requirement_ids": sunf_ids,
        "overlap_reasons": {
            x: f"{model['title']} → {cidx[x].get('title', '')[:160]}" for x in sunf_ids
        },
        "boundary_assertions": {
            "authority_granted": False,
            "runtime_effect_granted": False,
            "creates_second_runtime": False,
            "external_publication": False,
            "claim_ceiling": CLAIM_CEILING,
            "track1_shadow_measurement": "NOT_RUN_BY_TRACK2",
        },
        "handoff_contract": {
            "ontology_version": "GEN2_ONTOLOGY_V3",
            "ttl_seconds": 86400,
            "mapped_types": ["E12_DECODE_CANDIDATE", "E12_SPAN_RECEIPT", "E12_SEMANTIC_GATE_RECEIPT"],
            "authority_granted": False,
            "track2_does_not_run_shadow": True,
        },
        "baseline_v1_1_ref": {
            "baseline_version": "baseline-v1.1",
            "pack_digest": TRACK3_V11_PACK_DIGEST,
            "manifest_sha256": verify_baseline_v11().get("manifest_sha256"),
            "track2_interface_path": verify_baseline_v11().get("track2_interface_path"),
            "track2_interface_sha256": verify_baseline_v11().get("track2_interface_sha256"),
            "owner_acceptance_path": verify_baseline_v11().get("owner_acceptance_path"),
            "owner_acceptance_sha256": verify_baseline_v11().get("owner_acceptance_sha256"),
            "reference_only": True,
            "must_not_be_mixed_into_kaf_body": True,
            "provenance_only_172411_forbidden_as_spec": True,
        },
    }
    concept_alignment = align_concepts(
        "\n".join([quote_text, decoded.get("mechanism_title", ""), decoded.get("decoded_rule", "")])
    )
    concept_alignment["subject_digest"] = subject_digest(
        cid, quote["quote_sha256"], concept_alignment["concept_ids"]
    )
    concept_alignment["subject_digest_formula"] = (
        "sha256(canonical_json({baseline_version, baseline_pack_digest, candidate_id, quote_sha256, concept_ids}))"
    )
    value_applicable = mechanism_id == "VALUE_FIELD_GOVERNANCE" or any(
        t in quote_text for t in (
            "Φ_德", "價值協議", "ValueAgreement", "value field", "德勢", "勢場",
            "utility", "價值流", "多方效用", "hard risk", "future value",
        )
    )
    value_field_guard = {
        "applicable": value_applicable,
        "clause_refs": ["AMBP-E12-ADD-R001", "AMBP-E12-ADD-R002", "AMBP-E12-ADD-R003"] if value_applicable else [],
        "k0_floor": "K0/Owner hard constraints and fail-closed ceiling cannot be overridden by utility or aggregate score" if value_applicable else None,
        "utility_override_forbidden": True if value_applicable else None,
        "authority_backing_forbidden": True if value_applicable else None,
        "philosophy_religion_authority_weight": 0,
        "dynamics_crosswalk_checked": True if value_applicable else None,
        "names_are_not_dynamics": True,
        "dynamics_crosswalk": {
            "source": quote["locator"],
            "scope": f"{profile_id} verified route cell / track2 candidate only",
            "value_flow": f"quote-grounded reading only: {decoded['quote_evidence_fragments'][0][:120]}",
            "decay_or_dissipation": f"condition/scope in quote must hold: {decoded['quote_evidence_fragments'][-1][:120]}",
            "observability": f"semantic GATE + receipt + independent review on pinned span {quote['locator']}",
            "counterexample": "utility gain cannot override K0; missing evidence or rights makes the claim invalid",
        } if value_applicable else None,
        "deduction_rules": [
            {"id": "VF-DEDUCT-1", "condition": "missing K0 floor or utility override allowed", "deduction": 100, "disposition": "FAIL"},
            {"id": "VF-DEDUCT-2", "condition": "philosophy/religion used as authority", "deduction": 100, "disposition": "FAIL"},
            {"id": "VF-DEDUCT-3", "condition": "name continuity without dynamics crosswalk", "deduction": 60, "disposition": "FAIL_PENDING_REPAIR"},
        ] if value_applicable else [],
        "gate_fail_on_absence": True if value_applicable else True,
        "reviewer_fail_rule": "Reviewer must fail any supply item that uses value-field/德勢 terms without this guard or uses them as authority/promotion.",
    }
    projection = build_consumer_input_projection(mechanism_id, profile_id, cid, quote_text)
    required_modes = [m for m in decoded["normative_mode"] if m in {"MUST", "PROHIBIT", "FAIL_CLOSED"}]
    if not required_modes:
        required_modes = []
    terms = decoded["quote_evidence_terms"] or [model["falsifier_terms"][0]]
    conds = [
        {
            "id": "FC01",
            "check_type": "EXACT_SPAN_MATCH",
            "params": {"source_file": source_file, "start_line": start_line, "end_line": end_line},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["QUOTE_MUTATION", "DIGEST_MUTATION"],
        },
        {
            "id": "FC02",
            "check_type": "ENTAILMENT_FRAGMENTS_IN_QUOTE",
            "params": {"fragments": decoded["quote_evidence_fragments"]},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["QUOTE_MUTATION", "MECHANISM_SWAP"],
        },
        {
            "id": "FC03",
            "check_type": "ENTAILMENT_TERMS_IN_QUOTE",
            "params": {"terms": terms},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["QUOTE_MUTATION", "MECHANISM_SWAP"],
        },
        {
            "id": "FC04",
            "check_type": "MECHANISM_COMPATIBLE_WITH_QUOTE",
            "params": {"mechanism_id": mechanism_id},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["MECHANISM_SWAP", "QUOTE_MUTATION"],
        },
        {
            "id": "FC05",
            "check_type": "NORMATIVE_BOUNDARY_PRESENT",
            "params": {"required_modes": required_modes},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["MECHANISM_SWAP"],
        },
        {
            "id": "FC06",
            "check_type": "CONSUMER_CAPABILITY",
            "params": {"module": consumer_ref["module"], "symbol": consumer_ref["symbol"], "mechanism_id": mechanism_id},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["CONSUMER_MUTATION", "MECHANISM_SWAP"],
        },
        {
            "id": "FC07",
            "check_type": "CONSUMER_INVOCATION",
            "params": {"module": consumer_ref["module"], "symbol": consumer_ref["symbol"]},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["CONSUMER_MUTATION", "MECHANISM_SWAP"],
        },
        {
            "id": "FC08",
            "check_type": "FAILURE_MODE_GROUNDED",
            "params": {"terms": terms},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["MECHANISM_SWAP", "FALSIFIER_MUTATION"],
        },
        {
            "id": "FC09",
            "check_type": "CLAUSE_REFS_RESOLVE",
            "params": {},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["CLAUSE_MUTATION"],
        },
        {
            "id": "FC10",
            "check_type": "CEILING_CHECK",
            "params": {},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["CEILING_MUTATION", "PROMOTION_MUTATION"],
        },
    ]
    item: dict[str, Any] = {
        "schema_version": 3,
        "kind": "E12_TRACK2_SEMANTIC_SUPPLY_ITEM_V3",
        "supply_format_version": "E12-TRACK2-SEMANTIC-SUPPLY/3.0.0",
        "supersedes_format": "E12-TRACK2-SEMANTIC-SUPPLY/2.0.0",
        "delivery_seq": sequence,
        "supply_id": sid,
        "candidate_id": cid,
        "profile_id": profile_id,
        "profile_name": PROFILES[profile_id]["name"],
        "mechanism": mechanism_id,
        "mechanism_title": decoded["mechanism_title"],
        "quote": quote,
        "source_primary": {
            "source_file": source_file,
            "start_line": start_line,
            "end_line": end_line,
            "anchor_text": quote["anchor_text"],
            "sha256": quote["source_sha256"],
        },
        "decoded_mechanism": decoded,
        "consumer": consumer_ref,
        "failure_modes": decoded["failure_modes"],
        "falsifiable_conditions": conds,
        "clause_refs": [x["clause_id"] for x in decoded["clause_alignment"]],
        "clause_alignment": decoded["clause_alignment"],
        "profile_application": decoded["profile_application"],
        "cross_book_binding": cross_book_binding,
        "sunf_hmgf_binding": sunf_binding,
        "concept_alignment": concept_alignment,
        "kaf_external_reference": {
            "layer_id": "E12-KAF-EXTERNAL-REF-TRACK3-V1.1",
            "baseline_version": "baseline-v1.1",
            "pack_digest": TRACK3_V11_PACK_DIGEST,
            "manifest_sha256": verify_baseline_v11().get("manifest_sha256"),
            "registration_path": "fabric/KAF-EXTERNAL-REFERENCE-REGISTRATION.json",
            "reference_only": True,
            "not_mixed_into_kaf_body": True,
            "authority_transfer": False,
            "owner_acceptance_receipt_sha256": verify_baseline_v11().get("owner_acceptance_sha256"),
        },
        "track3_loser_oracle_ref": "fabric/TRACK3-LOSER-TERM-ORACLE.json",
        "baseline_delta_trigger_ref": "fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json",
        "value_field_guard": value_field_guard,
        "trace": {
            "source_to_mechanism": {
                "source_locator": quote["locator"],
                "quote_sha256": quote["quote_sha256"],
                "fragments": decoded["quote_evidence_fragments"],
                "mechanism_id": mechanism_id,
                "consumer_id": consumer_ref["consumer_id"],
            },
            "mechanism_to_consumer": {
                "consumer_module": consumer_ref["module"],
                "consumer_symbol": consumer_ref["symbol"],
                "capability": mechanism_id,
            },
            "consumer_to_receipt": "ledger/RECEIPTS.jsonl#GATE-V2-" + cid,
        },
        "oracle_frozen_before_run": True,
        "self_proof_forbidden": True,
        "revision": 1,
        "epistemic_state": "CANDIDATE",
        "promotion_state": "CANDIDATE_ONLY",
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": SUPPLY_CEILING,
        "promotion_claim_ceiling": SUPPLY_CEILING,
        "owner_acceptance": OWNER_ACCEPTANCE,
        "dual_promotion_allowed": False,
        "authority_granted": False,
        "release_eligible": False,
        "formal_qualification": False,
        "production_release": False,
        "shadow_only": True,
        "track2_shadow_measurement": "NOT_RUN_BY_TRACK2",
        "track2_interception": "NOT_RUN_BY_TRACK2",
        "g4_anchor_status": "DESIGN_ONLY_PENDING_SECOND_SEAT_OR_NO_EXTERNAL_ANCHOR",
        "consumer_input_projection": projection,
        "gate_version": GATE_VERSION,
        "supersedes": {
            "prior_supply_manifest": "../track2-full-2026-12-28/supply-v2/SUPPLY-MANIFEST.json",
            "prior_supply_manifest_sha256": "f3e304067b339aaa6bbb5c031dfda36620bce154755aa24f0e38baab4099f1c1",
            "prior_supply_receipt_sha256": "25456c2ea21016e631e743504e3886d6e47293376ebfd611284990016a68d992",
            "v2_preserved": True,
            "v2_status_after_supersede": "SUPERSEDED_BY_V3",
            "v1_preserved": True,
            "v1_status_after_supersede": "SUPERSEDED_BY_V2_THEN_V3",
        },
    }
    return item


def run_item(item: dict[str, Any], *, record_ledger: bool = True) -> dict[str, Any]:
    gate = gate_item(item)
    gate["claim_ceiling"] = CLAIM_CEILING
    if record_ledger:
        receipt = append_receipt(
            "SEMANTIC_GATE_V2_RESULT",
            item["candidate_id"],
            {
                "candidate_id": item["candidate_id"],
                "verdict": gate["verdict"],
                "core_verdict": gate.get("core_verdict"),
                "final_verdict": gate.get("final_verdict"),
                "overlap_axes": {
                    k: gate.get("overlap_axes", {}).get(k, {}).get("status")
                    for k in ("book_self_consistent", "e12_cross_book", "sunf_hmgf_overlap")
                },
                "plus1_status": gate.get("plus1", {}).get("status"),
                "codes": gate["codes"],
                "gate_version": gate["gate_version"],
                "criteria_sha256": gate["criteria_sha256"],
                "input_digest": gate["input_digest"],
                "output_digest": gate["output_digest"],
                "quote_sha256": item["quote"]["quote_sha256"],
                "mechanism": item["mechanism"],
                "consumer": item["consumer"]["consumer_id"],
            },
        )
        gate["receipt_digest"] = receipt["entry_digest"]
    return gate


def decode_and_gate(
    *,
    sequence: int,
    profile_id: str,
    mechanism_id: str,
    source_file: str,
    start_line: int,
    end_line: int | None = None,
    record_ledger: bool = True,
) -> tuple[dict[str, Any], dict[str, Any]]:
    item = build_item(
        sequence=sequence,
        profile_id=profile_id,
        mechanism_id=mechanism_id,
        source_file=source_file,
        start_line=start_line,
        end_line=end_line,
    )
    gate = run_item(item, record_ledger=record_ledger)
    return item, gate
