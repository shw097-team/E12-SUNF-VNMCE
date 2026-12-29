"""Interface-only adapter toward Track 1 GENIE/fabric.

No write to Track 1 GENIE/fabric; emits a typed local handoff envelope.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .common import CLAIM_CEILING, OWNER_ACCEPTANCE, SESSION_DIR, sha256_text, utc_now


@dataclass(frozen=True)
class FabricAdapter:
    adapter_id: str = "E12-TRACK2-FABRIC-ADAPTER/1"
    writes_external_fabric: bool = False
    creates_second_registry: bool = False

    def to_handoff(self, supply_manifest: dict[str, Any], subject_sha256: str) -> dict[str, Any]:
        item_count = supply_manifest.get("effective_count")
        if item_count is None:
            item_count = supply_manifest.get("raw_valid_count")
        if item_count is None:
            item_count = len(supply_manifest.get("entries", []))
        return {
            "schema_version": 1,
            "kind": "E12_TRACK2_TO_TRACK1_HANDOFF_ENVELOPE",
            "ontology_version": "GEN2_ONTOLOGY_V3",
            "adapter_id": self.adapter_id,
            "from_domain": "E12_TRACK2_DECODE",
            "to_domain": "TRACK1_SHADOW_INTAKE",
            "created_at_utc": utc_now(),
            "subject_sha256": subject_sha256,
            "supply_manifest_ref": "supply-v2/SUPPLY-MANIFEST.json",
            "supply_manifest_sha256": supply_manifest.get("manifest_sha256", subject_sha256),
            "item_count": int(item_count),
            "effective_count": supply_manifest.get("effective_count"),
            "raw_valid_count": supply_manifest.get("raw_valid_count"),
            "manifest_entry_count": len(supply_manifest.get("entries", [])),
            "mapped_types": ["E12_DECODE_CANDIDATE", "E12_SPAN_RECEIPT", "E12_SEMANTIC_GATE_RECEIPT"],
            "ttl_seconds": 86400,
            "authority_granted": False,
            "track2_does_not_run_shadow": True,
            "track2_shadow_measurement": "NOT_RUN_BY_TRACK2",
            "track2_interception": "NOT_RUN_BY_TRACK2",
            "claim_ceiling": CLAIM_CEILING,
            "declared_claim_ceiling": "DESIGN_ONLY",
            "owner_acceptance": OWNER_ACCEPTANCE,
            "external_writes": 0,
            "adapter_digest": sha256_text(f"{subject_sha256}:{int(item_count)}"),
        }

    def write_local_envelope(self, supply_manifest: dict[str, Any], subject_sha256: str):
        import json
        out = SESSION_DIR / "supply-v2" / "TRACK1-HANDOFF-ENVELOPE.json"
        env = self.to_handoff(supply_manifest, subject_sha256)
        out.write_text(json.dumps(env, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        return out, env
