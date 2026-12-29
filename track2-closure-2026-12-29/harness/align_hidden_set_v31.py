#!/usr/bin/env python3
"""Align the hidden set to final GATE v3.1 Track3-v1.1 bridge schema and seal."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import SESSION_DIR, sha256_file, utc_now, write_json
from scaffold.track3_bridge import (
    TRACK3_V11_PACK_DIGEST,
    align_concepts,
    subject_digest,
    verify_baseline_v11,
)

SRC = SESSION_DIR / "checker" / "HIDDEN-SET-ALIGNED.json"
OUT = SESSION_DIR / "checker" / "HIDDEN-SET-ALIGNED-V31.json"
SEAL = SESSION_DIR / "checker" / "HIDDEN-SET-ALIGNED-V31-SEAL.json"


def main() -> int:
    snap = verify_baseline_v11()
    if not snap["ok"]:
        raise RuntimeError(f"BASELINE_INVALID:{snap['errors']}")
    data = json.loads(SRC.read_text(encoding="utf-8"))
    cases = data if isinstance(data, list) else data["cases"]
    aligned = []
    for c in cases:
        item = copy.deepcopy(c["item"])
        q = item["quote"]
        dm = item["decoded_mechanism"]
        ca = align_concepts("\n".join([q["quote_text"], dm.get("mechanism_title", ""), dm.get("decoded_rule", "")]))
        ca["subject_digest"] = subject_digest(item["candidate_id"], q["quote_sha256"], ca["concept_ids"])
        ca["subject_digest_formula"] = (
            "sha256(canonical_json({baseline_version, baseline_pack_digest, candidate_id, quote_sha256, concept_ids}))"
        )
        item["concept_alignment"] = ca
        item["kaf_external_reference"] = {
            "layer_id": "E12-KAF-EXTERNAL-REF-TRACK3-V1.1",
            "baseline_version": "baseline-v1.1",
            "pack_digest": TRACK3_V11_PACK_DIGEST,
            "manifest_sha256": snap.get("manifest_sha256"),
            "registration_path": "fabric/KAF-EXTERNAL-REFERENCE-REGISTRATION.json",
            "reference_only": True,
            "not_mixed_into_kaf_body": True,
            "authority_transfer": False,
            "owner_acceptance_receipt_sha256": snap.get("owner_acceptance_sha256"),
        }
        item["track3_loser_oracle_ref"] = "fabric/TRACK3-LOSER-TERM-ORACLE.json"
        item["baseline_delta_trigger_ref"] = "fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json"
        sb = item.setdefault("sunf_hmgf_binding", {})
        sb["baseline_v1_1_ref"] = {
            "baseline_version": "baseline-v1.1",
            "pack_digest": TRACK3_V11_PACK_DIGEST,
            "manifest_sha256": snap.get("manifest_sha256"),
            "track2_interface_path": snap.get("track2_interface_path"),
            "track2_interface_sha256": snap.get("track2_interface_sha256"),
            "owner_acceptance_path": snap.get("owner_acceptance_path"),
            "owner_acceptance_sha256": snap.get("owner_acceptance_sha256"),
            "reference_only": True,
            "must_not_be_mixed_into_kaf_body": True,
            "provenance_only_172411_forbidden_as_spec": True,
        }
        if "value_field_guard" in item:
            vf = item["value_field_guard"]
            # Preserve the defect for negative controls that intentionally break
            # the value-field guard; only ensure non-applicable fields exist.
            if vf.get("applicable") is False:
                vf.setdefault("k0_floor", None)
                vf.setdefault("utility_override_forbidden", True)
                vf.setdefault("authority_backing_forbidden", True)
                vf.setdefault("dynamics_crosswalk_checked", True)
                vf.setdefault("names_are_not_dynamics", True)
                vf.setdefault("philosophy_religion_authority_weight", 0)
                vf.setdefault("gate_fail_on_absence", True)
                vf.setdefault("deduction_rules", [])
        nc = dict(c)
        nc["item"] = item
        aligned.append(nc)
    write_json(OUT, aligned)
    seal = {
        "schema_version": 3,
        "kind": "E12_TRACK2_HIDDEN_SET_ALIGNED_V31_SEAL",
        "created_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "hidden_set_path": "checker/HIDDEN-SET-ALIGNED-V31.json",
        "hidden_set_sha256": sha256_file(OUT),
        "hidden_set_bytes": OUT.stat().st_size,
        "counts": {
            "total": len(aligned),
            "positive_controls": sum(1 for c in aligned if c.get("expected_verdict") == "PASS"),
            "known_bad": sum(1 for c in aligned if c.get("expected_verdict") == "REJECT"),
        },
        "sealed_before_gate_run": True,
        "baseline_version": "baseline-v1.1",
        "baseline_pack_digest": TRACK3_V11_PACK_DIGEST,
        "gate_version_expected": "E12-TRACK2-SEMANTIC-GATE/3.1.0",
        "note": "Track3 v1.1 bridge fields added to every case while preserving each negative-control defect. Old HIDDEN-SET.json and HIDDEN-SET-ALIGNED.json remain preserved.",
    }
    write_json(SEAL, seal)
    print(json.dumps({"ok": True, "total": len(aligned), "hidden_set_sha256": seal["hidden_set_sha256"], "seal_sha256": sha256_file(SEAL)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
