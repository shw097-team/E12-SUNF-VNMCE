from __future__ import annotations

import copy
from pathlib import Path

import pytest

from maker.intent import compile_intent_card
from maker.primitives import MakerRefusal, prefixed_sha256_file
from maker.sbb import (
    REQUIRED_TRUTH_REF_TYPES,
    build_sbb_envelope,
    validate_sbb_envelope,
)


def _code(fn) -> str:
    with pytest.raises(MakerRefusal) as excinfo:
        fn()
    return excinfo.value.code


def test_sbb_envelope_reuses_real_assets_with_real_hashes(
    real_registry,
    sample_intent_input,
    component_specs,
    truth_specs,
):
    card = compile_intent_card(sample_intent_input)
    envelope = build_sbb_envelope(
        card,
        registry=real_registry,
        component_specs=component_specs,
        truth_specs=truth_specs,
    )

    assert envelope["status"] == "CANDIDATE_ONLY"
    assert envelope["claim_ceiling"] == "TEST_ENV_ONLY"
    assert envelope["reuse_only"] is True
    assert envelope["new_development_claimed"] is False
    assert envelope["newly_developed_components"] == []
    assert len(envelope["reused_components"]) == 5
    assert len(envelope["truth_refs"]) == 4
    assert envelope["authority"]["second_authority_root_created"] is False
    assert envelope["authority"]["authority_root_count"] == 1

    for comp in envelope["reused_components"]:
        locator = Path(comp["locator"])
        assert locator.is_absolute()
        assert locator.is_file()
        assert comp["new_development"] is False
        assert comp["reused_from_existing_asset"] is True
        assert comp["sha256"] == prefixed_sha256_file(locator)
        assert comp["sha256"].startswith("sha256:")
        assert len(comp["sha256"]) == 71
    for ref in envelope["truth_refs"]:
        locator = Path(ref["locator"])
        assert locator.is_absolute()
        assert locator.is_file()
        assert ref["admitted"] is True
        assert ref["sha256"] == prefixed_sha256_file(locator)

    present_types = {ref["truth_type"] for ref in envelope["truth_refs"]}
    assert set(REQUIRED_TRUTH_REF_TYPES).issubset(present_types)

    receipt = envelope["reuse_receipt"]
    assert receipt["schema"] == "MAKER-SBB-REUSE-RECEIPT/1"
    assert receipt["component_count"] == len(envelope["reused_components"])
    assert receipt["truth_ref_count"] == len(envelope["truth_refs"])
    assert receipt["all_sources_admitted"] is True
    assert receipt["all_hashes_verified_against_current_files"] is True
    assert receipt["all_reused_components_existing_assets"] is True
    assert receipt["new_development_claimed"] is False
    assert receipt["newly_developed_components"] == []
    assert receipt["verification_method"] == "SOURCE_REGISTRY_RESOLVE_AND_SHA256_RECOMPUTE"
    assert receipt["receipt_id"].startswith("RR-")
    assert receipt["receipt_digest"].startswith("sha256:")
    assert len(receipt["reused_source_manifest"]) == 5

    rights = envelope["rights_gate"]
    assert rights["gate_status"] == "ALLOWED_INTERNAL_READ_ONLY_CANDIDATE_ONLY"
    assert rights["all_sources_admitted"] is True
    assert rights["all_rights_decisions_allow_readonly_reuse"] is True
    assert rights["external_publish_allowed"] is False
    assert rights["credential_content_read"] is False

    # Deterministic same-input replay.
    again = build_sbb_envelope(
        card,
        registry=real_registry,
        component_specs=copy.deepcopy(component_specs),
        truth_specs=copy.deepcopy(truth_specs),
    )
    assert again["candidate_id"] == envelope["candidate_id"]
    assert again["candidate_identity"] == envelope["candidate_identity"]
    assert again["envelope_digest"] == envelope["envelope_digest"]
    assert validate_sbb_envelope(envelope, registry=real_registry)["envelope_digest"] == envelope["envelope_digest"]


def test_sbb_refuses_new_development_claim(
    real_registry,
    sample_intent_input,
    component_specs,
    truth_specs,
):
    card = compile_intent_card(sample_intent_input)
    bad = copy.deepcopy(component_specs)
    bad[0]["new_development"] = True
    assert _code(
        lambda: build_sbb_envelope(
            card,
            registry=real_registry,
            component_specs=bad,
            truth_specs=truth_specs,
        )
    ) == "SBB_NEW_DEVELOPMENT_CLAIM_FORBIDDEN"

    bad = copy.deepcopy(component_specs)
    bad[0]["reuse_mode"] = "NEW_CODE_DEVELOPED"
    assert _code(
        lambda: build_sbb_envelope(
            card,
            registry=real_registry,
            component_specs=bad,
            truth_specs=truth_specs,
        )
    ) == "SBB_NEW_DEVELOPMENT_CLAIM_FORBIDDEN"


def test_sbb_missing_required_truth_ref_refused(
    real_registry,
    sample_intent_input,
    component_specs,
    truth_specs,
):
    card = compile_intent_card(sample_intent_input)
    incomplete = [
        spec for spec in truth_specs if spec["truth_type"] != "MODULE_CONTRACT"
    ]
    assert _code(
        lambda: build_sbb_envelope(
            card,
            registry=real_registry,
            component_specs=component_specs,
            truth_specs=incomplete,
        )
    ) == "SBB_TRUTH_REF_INCOMPLETE"


def test_sbb_unadmitted_source_refused(
    real_registry,
    sample_intent_input,
    component_specs,
    truth_specs,
):
    card = compile_intent_card(sample_intent_input)
    bad = copy.deepcopy(component_specs)
    bad[0]["source_id"] = "SRC-NOT-REGISTERED"
    assert _code(
        lambda: build_sbb_envelope(
            card,
            registry=real_registry,
            component_specs=bad,
            truth_specs=truth_specs,
        )
    ) == "SOURCE_NOT_ADMITTED"


def test_sbb_tampered_component_hash_rejected(
    real_registry,
    sample_intent_input,
    component_specs,
    truth_specs,
):
    card = compile_intent_card(sample_intent_input)
    envelope = build_sbb_envelope(
        card,
        registry=real_registry,
        component_specs=component_specs,
        truth_specs=truth_specs,
    )
    tampered = copy.deepcopy(envelope)
    tampered["reused_components"][0]["sha256"] = "sha256:" + "a" * 64
    assert _code(
        lambda: validate_sbb_envelope(tampered, registry=real_registry)
    ) == "SOURCE_HASH_MISMATCH"
