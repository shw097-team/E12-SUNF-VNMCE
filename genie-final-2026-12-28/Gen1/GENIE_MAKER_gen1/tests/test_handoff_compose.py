from __future__ import annotations

import copy

import pytest

from maker.compose import compose_candidate, validate_artifact_candidate
from maker.handoff import b_check_handoff, build_handoff, validate_handoff
from maker.intent import compile_intent_card
from maker.primitives import MakerRefusal
from pilot.intents import PILOT_CASES


def _code(fn) -> str:
    with pytest.raises(MakerRefusal) as excinfo:
        fn()
    return excinfo.value.code


def _candidate(real_registry, component_specs, truth_specs):
    return compose_candidate(
        copy.deepcopy(PILOT_CASES[0]["intent_input"]),
        registry=real_registry,
        component_specs=component_specs,
        truth_specs=truth_specs,
    )


def test_compose_and_handoff_same_identity_only_candidate_and_handed_off(
    real_registry,
    component_specs,
    truth_specs,
):
    candidate = _candidate(real_registry, component_specs, truth_specs)
    card = candidate["intent_card"]
    envelope = candidate["sbb_candidate_envelope"]
    handoff = candidate["handoff"]

    assert candidate["status"] == "CANDIDATE_ONLY"
    assert candidate["claim_ceiling"] == "TEST_ENV_ONLY"
    assert candidate["candidate_only"] is True
    assert candidate["accepted"] is False
    assert candidate["completed"] is False
    assert candidate["wrote_code"] is False
    assert candidate["maker_is_acceptor"] is False
    assert candidate["maker_is_verifier"] is False
    assert candidate["mode"] == "COMPOSE"
    assert candidate["handoff_terminal_status"] == "HANDED_OFF"

    assert card["status"] == "CANDIDATE_ONLY"
    assert envelope["status"] == "CANDIDATE_ONLY"
    assert handoff["status"] == "HANDED_OFF"
    assert handoff["terminal_state"] == "HANDED_OFF"
    assert candidate["candidate_id"] == envelope["candidate_id"] == handoff["candidate_id"]
    assert (
        candidate["candidate_identity"]
        == envelope["candidate_identity"]
        == handoff["candidate_identity"]
    )
    assert handoff["loss_check"]["loss_count"] == 0
    assert handoff["loss_check"]["status"] == "NO_LOSS_DETECTED_CANDIDATE_ONLY"
    assert handoff["authority_root"]["authority_root_count"] == 1
    assert handoff["authority_root"]["second_authority_root_created"] is False
    assert handoff["acceptance"]["maker_is_acceptor"] is False
    assert handoff["acceptance"]["candidate_accepted"] is False
    assert handoff["acceptance"]["release_created"] is False
    assert handoff["acceptance"]["completion_created"] is False
    assert candidate["compose_receipt"]["file_writes_performed_by_compose"] == 0
    assert validate_handoff(handoff, intent_card=card, sbb_envelope=envelope)["handoff_digest"] == handoff["handoff_digest"]
    assert validate_artifact_candidate(candidate, registry=real_registry)["candidate_id"] == candidate["candidate_id"]

    b_refs = {ref["truth_ref_id"]: ref["sha256"] for ref in handoff["truth_refs"]}
    ack = b_check_handoff(
        handoff,
        b_refs,
        intent_card=card,
        sbb_envelope=envelope,
    )
    assert ack["decision"] == "ACK"
    assert ack["status"] == "HANDED_OFF"
    assert ack["candidate_accepted"] is False
    assert ack["maker_is_acceptor"] is False
    assert ack["second_authority_root_created"] is False
    assert ack["truth_ref_count"] == 4


def test_b_missing_truth_ref_nacks(
    real_registry,
    component_specs,
    truth_specs,
):
    candidate = _candidate(real_registry, component_specs, truth_specs)
    handoff = candidate["handoff"]
    all_refs = {ref["truth_ref_id"]: ref["sha256"] for ref in handoff["truth_refs"]}
    missing_id = "TR-MODULE-CONTRACT"
    partial_refs = {k: v for k, v in all_refs.items() if k != missing_id}

    nack = b_check_handoff(handoff, partial_refs)
    assert nack["decision"] == "NACK"
    assert nack["status"] == "NACK"
    assert nack["code"] == "HANDOFF_TRUTH_REF_MISSING"
    assert missing_id in nack["missing_truth_refs"]
    assert nack["handed_off"] is False
    assert nack["acceptance_created"] is False
    assert nack["second_authority_root_created"] is False
    assert nack["claim_ceiling"] == "TEST_ENV_ONLY"
    assert nack["phase"] == "B_HANDOFF_CHECK"
    assert nack["subject_ref"] == handoff["handoff_id"]
    assert nack["evidence_ref"] == handoff["handoff_digest"]
    assert nack["retryable"] is False

    bad_hash_refs = dict(all_refs)
    bad_hash_refs["TR-PAVE-SPEC"] = "sha256:" + "b" * 64
    nack2 = b_check_handoff(handoff, bad_hash_refs)
    assert nack2["decision"] == "NACK"
    assert nack2["code"] == "HANDOFF_TRUTH_REF_HASH_MISMATCH"
    assert "TR-PAVE-SPEC" in nack2["hash_mismatch_truth_refs"]


def test_handoff_candidate_identity_mismatch_refused(
    real_registry,
    component_specs,
    truth_specs,
):
    candidate = _candidate(real_registry, component_specs, truth_specs)
    other_card = compile_intent_card(copy.deepcopy(PILOT_CASES[1]["intent_input"]))
    assert _code(
        lambda: build_handoff(other_card, candidate["sbb_candidate_envelope"])
    ) == "HANDOFF_CANDIDATE_IDENTITY_MISMATCH"


def test_handoff_second_authority_root_refused(
    real_registry,
    component_specs,
    truth_specs,
):
    candidate = _candidate(real_registry, component_specs, truth_specs)
    bad = copy.deepcopy(candidate["handoff"])
    bad["authority_root"]["second_authority_root_created"] = True
    assert _code(lambda: validate_handoff(bad)) == "HANDOFF_SECOND_AUTHORITY_ROOT_FORBIDDEN"


def test_handoff_self_acceptance_refused(
    real_registry,
    component_specs,
    truth_specs,
):
    candidate = _candidate(real_registry, component_specs, truth_specs)
    bad = copy.deepcopy(candidate["handoff"])
    bad["acceptance"]["maker_is_acceptor"] = True
    assert _code(lambda: validate_handoff(bad)) == "MAKER_SELF_ACCEPTANCE_FORBIDDEN"

    bad_status = copy.deepcopy(candidate["handoff"])
    bad_status["status"] = "ACCEPTED"
    assert _code(lambda: validate_handoff(bad_status)) == "MAKER_SELF_ACCEPTANCE_FORBIDDEN"


def test_handoff_loss_detected_when_preserved_scope_tampered(
    real_registry,
    component_specs,
    truth_specs,
):
    candidate = _candidate(real_registry, component_specs, truth_specs)
    bad = copy.deepcopy(candidate["handoff"])
    bad["preserved_intent"]["scope"]["in_scope"].append("未經 Owner 同意新增的範圍")
    assert _code(
        lambda: validate_handoff(
            bad,
            intent_card=candidate["intent_card"],
            sbb_envelope=candidate["sbb_candidate_envelope"],
        )
    ) == "HANDOFF_LOSS_DETECTED"


def test_compose_rejects_build_mode_and_code_writing(
    real_registry,
    component_specs,
    truth_specs,
):
    payload = copy.deepcopy(PILOT_CASES[0]["intent_input"])
    payload["mode"] = "BUILD"
    assert _code(
        lambda: compose_candidate(
            payload,
            registry=real_registry,
            component_specs=component_specs,
            truth_specs=truth_specs,
        )
    ) == "COMPOSE_MODE_ONLY"

    payload = copy.deepcopy(PILOT_CASES[0]["intent_input"])
    payload["wrote_code"] = True
    assert _code(
        lambda: compose_candidate(
            payload,
            registry=real_registry,
            component_specs=component_specs,
            truth_specs=truth_specs,
        )
    ) == "COMPOSE_WRITE_CODE_FORBIDDEN"
