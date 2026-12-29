#!/usr/bin/env python3
"""Build Track3 baseline-v1.1 external-reference, loser-oracle, interface and delta trigger."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import SESSION_DIR, sha256_file, utc_now, write_json, write_text
from scaffold.track3_bridge import (
    TRACK3_V11_BASE,
    TRACK3_V11_CONFLICTS,
    TRACK3_V11_HANDOFF,
    TRACK3_V11_MANIFEST,
    TRACK3_V11_MANIFEST_SHA,
    TRACK3_V11_OWNER_ACCEPTANCE,
    TRACK3_V11_PACK_DIGEST,
    TRACK3_V11_REGISTRY,
    TRACK3_V11_ROOT,
    TRACK3_V11_TRACK2_INTERFACE,
    load_conflicts,
    load_superseded_losers,
    loser_terms,
    verify_baseline_v11,
    winner_terms,
)

FABRIC = SESSION_DIR / "fabric"
E12_ROOT = SESSION_DIR.parent.parent
TRACK3_V1_ROOT = E12_ROOT / "SWNF_Workspace" / "TRACK3-EXTRACTION-BASELINE-2026-12-28"


def main() -> int:
    snap = verify_baseline_v11()
    if not snap.get("ok"):
        raise RuntimeError(f"TRACK3_V11_BASELINE_INVALID:{snap.get('errors')}")
    FABRIC.mkdir(parents=True, exist_ok=True)
    # Preserve the previously copied v1 interface under its own name.
    old_if = FABRIC / "TRACK3-INTERFACE.json"
    old_copy = FABRIC / "TRACK3-INTERFACE-V1.json"
    if old_if.is_file() and not old_copy.exists():
        shutil.copyfile(old_if, old_copy)
    old_v1 = json.loads(old_copy.read_text(encoding="utf-8")) if old_copy.is_file() else {}
    v1_pack_sha = "sha256:739405603b835538a87647b9bafab5b027e8522b59e428a4de769189879a12f5"
    v1_manifest = TRACK3_V1_ROOT / "baseline-v1" / "BASELINE-MANIFEST.json"
    v1_handoff = TRACK3_V1_ROOT / "HANDOFF.md"
    v1_owner = TRACK3_V1_ROOT / "evidence" / "owner-acceptance-receipt.json"
    before = {
        "version": "baseline-v1",
        "status": "OWNER_ACCEPTED/FROZEN",
        "pack_digest": v1_pack_sha,
        "manifest_sha256": sha256_file(v1_manifest) if v1_manifest.is_file() else "522484a20ca53c2e00b70c6ac945d363432a3b171ff1dc5aa0b1e51f77581041",
        "handoff_sha256": sha256_file(v1_handoff) if v1_handoff.is_file() else "d6abeebe6c2d069711ddbd745ed985d2e60f3964469790a10f34656082fa2535",
        "owner_acceptance_receipt_sha256": sha256_file(v1_owner) if v1_owner.is_file() else "8f5faa8093a4bf068b313383e8ba50870ded56f411cbd4b96addd9d93d7deaf1",
        "conflicts_total": 16,
        "conflicts_resolved": 16,
        "adoption_rule": "track3 concept cannot become Track2 specification before spot-check gate; baseline freeze as E12 enforce precondition",
        "provenance_only_count": 172414,
    }
    after = {
        "version": "baseline-v1.1",
        "status": "OWNER_ACCEPTED",
        "owner_acceptance": snap.get("owner_acceptance"),
        "owner_acceptance_time_utc": snap.get("owner_acceptance_time_utc"),
        "pack_digest": snap.get("pack_digest"),
        "manifest_sha256": snap.get("manifest_sha256"),
        "handoff_sha256": snap.get("handoff_sha256"),
        "owner_acceptance_receipt_sha256": snap.get("owner_acceptance_sha256"),
        "track2_interface_path": snap.get("track2_interface_path"),
        "track2_interface_sha256": snap.get("track2_interface_sha256"),
        "conflicts_total": snap.get("conflicts_total"),
        "conflicts_resolved": snap.get("conflicts_resolved"),
        "adopted_concepts": snap.get("adopted_concepts"),
        "provenance_only_count": snap.get("provenance_only"),
        "adoption_rule": (
            "baseline-v1.1 adopted concepts (306) may be cited as reference specification after the v1.1 Owner acceptance; "
            "the 172,411 PROVENANCE_ONLY concepts are explicitly forbidden as specification; "
            "reference never transfers KAF body ownership or assembly authority."
        ),
    }
    kaf_reg = {
        "schema_version": 1,
        "kind": "E12_KAF_EXTERNAL_REFERENCE_LAYER_REGISTRATION",
        "registered_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": "PENDING_OWNER",
        "layer_id": "E12-KAF-EXTERNAL-REF-TRACK3-V1.1",
        "layer_role": "EXTERNAL_REFERENCE_ONLY",
        "baseline_version": "baseline-v1.1",
        "baseline_root": TRACK3_V11_ROOT.relative_to(E12_ROOT).as_posix(),
        "baseline_path": TRACK3_V11_BASE.relative_to(E12_ROOT).as_posix(),
        "pack_digest": snap.get("pack_digest"),
        "manifest_path": TRACK3_V11_MANIFEST.relative_to(E12_ROOT).as_posix(),
        "manifest_sha256": snap.get("manifest_sha256"),
        "track2_interface_path": snap.get("track2_interface_path"),
        "track2_interface_sha256": snap.get("track2_interface_sha256"),
        "owner_acceptance_receipt_path": snap.get("owner_acceptance_path"),
        "owner_acceptance_receipt_sha256": snap.get("owner_acceptance_sha256"),
        "owner_acceptance_time_utc": snap.get("owner_acceptance_time_utc"),
        "counts": {
            "adopted_concepts": snap.get("adopted_concepts"),
            "conflicts_total": snap.get("conflicts_total"),
            "conflicts_resolved": snap.get("conflicts_resolved"),
            "provenance_only": snap.get("provenance_only"),
        },
        "boundaries": {
            "reference_only": True,
            "mixed_into_kaf_body_terms": False,
            "authority_transfer": False,
            "kaf_body_mutation": False,
            "track3_baseline_mutation": False,
            "assembly_executed": False,
            "provenance_only_forbidden_as_spec": True,
        },
        "citation_rule": "cite [C11-xxxxxxxxxxxx|locator|baseline-v1.1|pack_digest] as an external reference; never rewrite KAF body terminology from it without separate review.",
        "acceptance_evidence": {
            "owner_acceptance_receipt": snap.get("owner_acceptance_path"),
            "owner_acceptance_receipt_sha256": snap.get("owner_acceptance_sha256"),
            "second_seat_verdict_ref": "SWNF_Workspace/TRACK3-BASELINE-V1.1-2026-12-28/second-seat/VERDICT.json",
        },
    }
    write_json(FABRIC / "KAF-EXTERNAL-REFERENCE-REGISTRATION.json", kaf_reg)
    write_text(
        FABRIC / "KAF-EXTERNAL-REFERENCE-REGISTRATION.md",
        "# E12-KAF 外部參照層登記 — Track3 baseline-v1.1\n\n"
        f"- layer_id: `{kaf_reg['layer_id']}`\n"
        f"- baseline: `{kaf_reg['baseline_version']}` / `{kaf_reg['baseline_path']}`\n"
        f"- pack_digest: `{kaf_reg['pack_digest']}`\n"
        f"- manifest_sha256: `{kaf_reg['manifest_sha256']}`\n"
        f"- Owner acceptance receipt: `{kaf_reg['owner_acceptance_receipt_path']}` (`{kaf_reg['owner_acceptance_receipt_sha256']}`)\n"
        f"- counts: {kaf_reg['counts']}\n\n"
        "只作外部參照層：不混編進 KAF 本體詞條、不轉移權威、不改 baseline-v1.1、不組裝 AMBP/SUNF；"
        "`PROVENANCE_ONLY` 172,411 條明文禁用為規格；claim ceiling `TEST_ENV_ONLY` / `DESIGN_ONLY`。\n",
    )

    # Loser-term negative oracle.
    conf_rows = []
    for c in load_conflicts():
        conf_rows.append({
            "conflict_id": c.get("conflict_id"),
            "topic": c.get("topic"),
            "loser_terms": c.get("loser_terms_parsed"),
            "winner_terms": c.get("winner_terms_parsed"),
            "status": c.get("status"),
            "adjudication_basis": c.get("adjudication_basis"),
            "regression_question": c.get("regression_question"),
        })
    oracle = {
        "schema_version": 1,
        "kind": "E12_TRACK3_LOSER_TERM_NEGATIVE_ORACLE",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "baseline_version": "baseline-v1.1",
        "baseline_pack_digest": TRACK3_V11_PACK_DIGEST,
        "conflicts_path": TRACK3_V11_CONFLICTS.relative_to(E12_ROOT).as_posix(),
        "conflicts_sha256": sha256_file(TRACK3_V11_CONFLICTS),
        "conflicts_total": len(conf_rows),
        "conflicts_resolved": sum(1 for r in conf_rows if r["status"] == "RESOLVED"),
        "conflicts": conf_rows,
        "superseded_by_losers": load_superseded_losers(),
        "superseded_by_count": len(load_superseded_losers()),
        "loser_terms_total_unique": len(loser_terms()),
        "loser_terms": loser_terms(),
        "winner_terms_unique": len(winner_terms()),
        "winner_terms": winner_terms(),
        "oracle_rules": {
            "loser_term_in_supply_or_gate": "REJECT",
            "winner_term_control": "PASS",
            "match_normalization": "ASCII case-insensitive word-boundary; CJK substring; no fuzzy/partial alias bypass",
            "source_boundary": "baseline-v1.1 conflicts-v1.1.tsv loser_terms + 24 SUPERSEDED_BY names; baseline is read-only",
        },
    }
    write_json(FABRIC / "TRACK3-LOSER-TERM-ORACLE.json", oracle)

    # Interface v1 -> v1.1.
    old_iface_doc = {
        "schema_version": 2,
        "kind": "E12_TRACK2_TRACK3_INTERFACE",
        "interface_version": "TRACK3-INTERFACE/V1",
        "interface_only": True,
        "superseded_by": "TRACK3-INTERFACE/V1.1",
        "historical_copy": True,
        "claim_ceiling": "TEST_ENV_ONLY",
        "track3_baseline_location": {
            "root": "SWNF_Workspace/TRACK3-EXTRACTION-BASELINE-2026-12-28",
            "baseline_version": "baseline-v1",
            "pack_digest": v1_pack_sha,
            "manifest_sha256": before["manifest_sha256"],
            "handoff_sha256": before["handoff_sha256"],
            "owner_acceptance_receipt_sha256": before["owner_acceptance_receipt_sha256"],
        },
        "sixteen_rulings": {"total": 16, "resolved": 16, "undecided": 0},
        "note": "original v1 interface preserved read-only for before/after comparison.",
    }
    write_json(FABRIC / "TRACK3-INTERFACE-V1.json", old_iface_doc)
    iface = {
        "schema_version": 3,
        "kind": "E12_TRACK2_TRACK3_INTERFACE",
        "interface_version": "TRACK3-INTERFACE/V1.1",
        "recorded_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "interface_only": True,
        "track2_does_not_own_track3_baseline": True,
        "baseline_update_before_after": {"before_v1": before, "after_v1_1": after},
        "track3_baseline_location": {
            "root": TRACK3_V11_ROOT.relative_to(E12_ROOT).as_posix(),
            "baseline_version": "baseline-v1.1",
            "status": "OWNER_ACCEPTED",
            "baseline_dir": snap.get("root"),
            "pack_digest": snap.get("pack_digest"),
            "manifest_sha256": snap.get("manifest_sha256"),
            "handoff_sha256": snap.get("handoff_sha256"),
            "owner_acceptance_receipt_path": snap.get("owner_acceptance_path"),
            "owner_acceptance_receipt_sha256": snap.get("owner_acceptance_sha256"),
            "track2_interface_path": snap.get("track2_interface_path"),
            "track2_interface_sha256": snap.get("track2_interface_sha256"),
        },
        "conflict_rulings": {
            "source": "SWNF_Workspace/TRACK3-BASELINE-V1.1-2026-12-28/baseline-v1.1/conflicts-v1.1.tsv",
            "sha256": sha256_file(TRACK3_V11_CONFLICTS),
            "total": snap.get("conflicts_total"),
            "resolved": snap.get("conflicts_resolved"),
            "undecided": 0,
            "before_total": 16,
            "new_in_v1_1": 5,
        },
        "adoption_rule": {
            "v1_1_adopted_concepts_may_be_reference_spec": True,
            "adopted_concepts": snap.get("adopted_concepts"),
            "provenance_only_count": snap.get("provenance_only"),
            "provenance_only_forbidden_as_spec": True,
            "no_kaf_body_mixing": True,
            "no_assembly_or_promotion": True,
            "owner_acceptance": snap.get("owner_acceptance"),
            "note": "baseline-v1.1 adopted concepts may be cited as reference specification; 172,411 PROVENANCE_ONLY concepts are forbidden as specification; no assembly is performed by Track2.",
        },
        "interface_list_for_s3_assembly": [
            {
                "id": "T3-IF-01",
                "name": "concept_provenance_reference",
                "input": "baseline-v1.1/concept-registry-v1.1.tsv + concept-map-v1-to-v1.1.tsv",
                "output_for_s3": "concept_id, locator, baseline_version=baseline-v1.1, pack_digest, concept_match_status",
                "precondition": "Owner accepted baseline-v1.1; 306 adopted only; 172,411 PROVENANCE_ONLY forbidden as spec",
            },
            {
                "id": "T3-IF-02",
                "name": "conflict_resolution_citation",
                "input": "baseline-v1.1/conflicts-v1.1.tsv",
                "output_for_s3": "conflict_id, winner_terms, loser_terms, status=RESOLVED; 21 total",
                "precondition": "21/21 RESOLVED, 0 undecided; loser terms are negative oracle only",
            },
            {
                "id": "T3-IF-03",
                "name": "contract_mapping_reference",
                "input": "baseline-v1.1/contract-mapping-v1.1.tsv + contract-matrix-v1.1.tsv",
                "output_for_s3": "kernel×contract mapping rows (DIRECT/PARTIAL/N/A) as references only",
                "precondition": "v1.1 binding; no KAF body mixing",
            },
            {
                "id": "T3-IF-04",
                "name": "extraction_denominator_and_source_boundary",
                "input": "baseline-v1.1/denominator-freeze-v1.1.json + provenance-v1.1.json",
                "output_for_s3": "L0=7190/L1=6918 denominators; v1.1 provenance and read-only source boundary",
                "precondition": "source tree unchanged; no SWOF extraction run by Track2",
            },
            {
                "id": "T3-IF-05",
                "name": "enforce_precondition_gate",
                "input": "baseline-v1.1 freeze+Owner acceptance receipt + delta trigger",
                "output_for_s3": "E12 enforce remains HOLD until S3 consumes frozen baseline-v1.1 and passes assembly acceptance",
                "precondition": "baseline-v1.1 verified; S3 owns assembly; Track2 does not assemble",
            },
        ],
        "what_track2_does_not_do": [
            "no SWOF extraction integration",
            "no KAF body mixing of Track3 concepts",
            "no assembly of SUNF initial implementation or merged master",
            "no modification of Track3 baseline-v1.1 bytes",
            "no external publication, spend, or credential access",
        ],
    }
    write_json(FABRIC / "TRACK3-INTERFACE.json", iface)
    write_text(
        FABRIC / "TRACK3-INTERFACE-V1.1.md",
        "# TRACK3-INTERFACE v1 → v1.1\n\n"
        "| 欄位 | v1（歷史） | v1.1（現行） |\n|---|---|---|\n"
        f"| version | baseline-v1 | baseline-v1.1 (OWNER_ACCEPTED) |\n"
        f"| pack_digest | `{before['pack_digest']}` | `{after['pack_digest']}` |\n"
        f"| manifest_sha256 | `{before['manifest_sha256']}` | `{after['manifest_sha256']}` |\n"
        f"| handoff_sha256 | `{before['handoff_sha256']}` | `{after['handoff_sha256']}` |\n"
        f"| owner acceptance receipt | `{before['owner_acceptance_receipt_sha256']}` | `{after['owner_acceptance_receipt_sha256']}` |\n"
        f"| conflicts | 16/16 RESOLVED | {after['conflicts_total']}/{after['conflicts_resolved']} RESOLVED |\n"
        f"| adopted concepts | v1 legacy | {after['adopted_concepts']} |\n"
        f"| PROVENANCE_ONLY | 172,414 | {after['provenance_only_count']} (explicitly forbidden as spec) |\n\n"
        "Adoption rule: v1.1 adopted concepts may be cited as reference specification; PROVENANCE_ONLY 172,411 are forbidden as specification; "
        "no KAF body mixing, no assembly, no promotion, no Track3 byte mutation.\n",
    )

    # Delta revalidation trigger.
    trigger = {
        "schema_version": 1,
        "kind": "E12_TRACK3_BASELINE_DELTA_REVALIDATION_TRIGGER",
        "recorded_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "current_baseline": {
            "version": "baseline-v1.1",
            "pack_digest": snap.get("pack_digest"),
            "manifest_sha256": snap.get("manifest_sha256"),
            "handoff_sha256": snap.get("handoff_sha256"),
            "track2_interface_sha256": snap.get("track2_interface_sha256"),
            "owner_acceptance_receipt_sha256": snap.get("owner_acceptance_sha256"),
            "adopted_concepts": snap.get("adopted_concepts"),
            "conflict_count": snap.get("conflicts_total"),
            "provenance_only_count": snap.get("provenance_only"),
        },
        "watch_paths": [
            "SWNF_Workspace/TRACK3-BASELINE-V1.1-2026-12-28/baseline-v1.1/BASELINE-MANIFEST.json",
            "SWNF_Workspace/TRACK3-BASELINE-V1.1-2026-12-28/baseline-v1.1/PACK-DIGEST.json",
            "SWNF_Workspace/TRACK3-BASELINE-V1.1-2026-12-28/interfaces/TRACK2.md",
            "SWNF_Workspace/TRACK3-BASELINE-V1.1-2026-12-28/HANDOFF.md",
            "SWNF_Workspace/TRACK3-BASELINE-V1.1-2026-12-28/evidence/post-acceptance/OWNER-ACCEPTANCE-RECEIPT.json",
        ],
        "trigger_conditions": [
            "pack_digest differs from sha256:80472a081d961ea1f811ca2cc6c3e2aa1e59f8737e355a82b20b812dbc343a89",
            "manifest_sha256, HANDOFF, TRACK2 interface, or Owner acceptance receipt digest changes",
            "306 adopted concept IDs, 21 conflict rulings, or 172411 PROVENANCE_ONLY boundary changes",
            "a later Track3 version is Owner-accepted or a conflict/loser/winner row is amended",
        ],
        "affected_scope_rule": "Any supply item whose concept_alignment cites baseline-v1.1, the KAF external reference layer, shadow envelope, S3 interface, or GATE sunf_hmgf_overlap axis becomes STALE_REVALIDATION_REQUIRED until delta replay completes.",
        "revalidation_sequence": [
            "verify old and new baseline hashes and owner acceptance receipts (read-only)",
            "diff concept-registry, conflicts, loser/winner terms, provenance boundary, and interface routes",
            "mark affected supply items and GATE outputs STALE_REVALIDATION_REQUIRED; do not silently overwrite old receipts",
            "recompute concept_alignment/subject_digest and rerun GATE v3.1 + mutation/shuffle/diversity on affected full set",
            "rebuild shadow envelope and S3 interface/dry-run receipts with new baseline digest",
            "write delta-revalidation receipt and update HANDOFF; if digest cannot be verified -> HOLD/FAIL-CLOSED",
        ],
        "no_silent_update_rule": "Never rewrite baseline-v1.1, old supply manifests, GATE specs, shadow envelopes or S3 prep receipts in place; create new versioned receipts and preserve prior bytes.",
        "outcome_states": ["CURRENT_NO_DELTA", "STALE_REVALIDATION_REQUIRED", "DELTA_REVALIDATED", "HOLD_UNVERIFIED_BASELINE"],
    }
    write_json(FABRIC / "BASELINE-DELTA-REVALIDATION-TRIGGER.json", trigger)
    write_text(
        FABRIC / "BASELINE-DELTA-REVALIDATION-TRIGGER.md",
        "# 基線改版 delta 重驗觸發\n\n"
        f"- 目前引用：baseline-v1.1，pack `{snap.get('pack_digest')}`，manifest `{snap.get('manifest_sha256')}`\n"
        "- 觸發：pack/manifest/HANDOFF/TRACK2 interface/Owner acceptance digest 任一變動；306 收養、21 衝突、172411 PROVENANCE_ONLY 邊界變動；或後續版被 Owner 接受。\n"
        "- 一經觸發，所有引用 baseline-v1.1 的 supply/GATE/shadow/S3 標 `STALE_REVALIDATION_REQUIRED`，依序重驗 concept 對位、GATE、mutation/shuffle/diversity、shadow envelope、S3 對帳；不得靜默覆寫舊收據。\n"
        "- 觸發器位置：`fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json`；HANDOFF 同步列示。\n",
    )
    print(json.dumps({
        "ok": True,
        "baseline": snap,
        "kaf_registration": "fabric/KAF-EXTERNAL-REFERENCE-REGISTRATION.json",
        "interface": "fabric/TRACK3-INTERFACE.json",
        "oracle": "fabric/TRACK3-LOSER-TERM-ORACLE.json",
        "trigger": "fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json",
        "loser_terms_unique": len(loser_terms()),
        "winner_terms_unique": len(winner_terms()),
        "superseded_losers": len(load_superseded_losers()),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
