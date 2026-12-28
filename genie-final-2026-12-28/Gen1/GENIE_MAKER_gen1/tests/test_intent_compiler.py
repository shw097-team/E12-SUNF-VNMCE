from __future__ import annotations

import copy

import pytest

from maker.intent import compile_intent_card, validate_intent_card
from maker.primitives import MakerRefusal, prefixed_sha256_text


def _code(fn) -> str:
    with pytest.raises(MakerRefusal) as excinfo:
        fn()
    envelope = excinfo.value.envelope()
    assert set(envelope) == {
        "code",
        "phase",
        "subject_ref",
        "reason",
        "evidence_ref",
        "retryable",
    }
    return excinfo.value.code


def test_intent_card_preserves_verbatim_hash_and_candidate_only(sample_intent_input):
    payload = copy.deepcopy(sample_intent_input)
    card = compile_intent_card(payload)

    assert card["status"] == "CANDIDATE_ONLY"
    assert card["claim_ceiling"] == "TEST_ENV_ONLY"
    assert card["artifact_level"] == "APPLICATION_LEVEL_ARTIFICIAL_NOT_OS_LEVEL"
    assert card["os_level_artificial_claim"] is False
    assert card["intent_verbatim"] == payload["owner_verbatim"]
    assert card["intent_hash"] == prefixed_sha256_text(payload["owner_verbatim"])
    assert card["hash_algorithm"] == "SHA-256"
    assert payload["owner_verbatim"] in card["readback"]["plain_language"]
    assert "CANDIDATE_ONLY" in card["readback"]["plain_language"]
    assert card["assumption_lock"]["locked"] is True
    assert all(
        item["lock_status"] == "LOCKED_UNVERIFIED_ASSUMPTION"
        and item["owner_confirmed"] is False
        for item in card["assumptions"]
    )
    assert card["acceptance_definition"]["frozen_before_work"] is True
    assert card["acceptance_definition"]["frozen"] is True
    assert card["authority"]["maker_is_acceptor"] is False
    assert card["authority"]["maker_is_verifier"] is False
    assert card["ambiguity_check"]["fail_closed"] is True

    second = compile_intent_card(copy.deepcopy(payload))
    assert second["card_digest"] == card["card_digest"]
    assert validate_intent_card(card)["card_digest"] == card["card_digest"]


def test_intent_verbatim_is_not_stripped_or_rewritten(sample_intent_input):
    payload = copy.deepcopy(sample_intent_input)
    payload["owner_verbatim"] = "  請保留這段原話前後空白，不要自動改寫。  "
    card = compile_intent_card(payload)
    assert card["intent_verbatim"] == payload["owner_verbatim"]
    assert card["intent_hash"] == prefixed_sha256_text(payload["owner_verbatim"])


def test_intent_ambiguous_fails_closed(sample_intent_input):
    payload = copy.deepcopy(sample_intent_input)
    payload["owner_verbatim"] = "幫我弄一下，隨便做個好東西"
    assert _code(lambda: compile_intent_card(payload)) == "MAKER_INTENT_AMBIGUOUS"


def test_intent_blocking_ambiguity_and_blocking_assumption_fail_closed(sample_intent_input):
    payload = copy.deepcopy(sample_intent_input)
    payload["blocking_ambiguities"] = ["交付格式尚未決定"]
    assert _code(lambda: compile_intent_card(payload)) == "MAKER_INTENT_AMBIGUOUS"

    payload = copy.deepcopy(sample_intent_input)
    payload["assumptions"][0]["blocking"] = True
    assert _code(lambda: compile_intent_card(payload)) == "MAKER_INTENT_AMBIGUOUS"


def test_intent_missing_acceptance_refused(sample_intent_input):
    payload = copy.deepcopy(sample_intent_input)
    del payload["acceptance"]
    assert _code(lambda: compile_intent_card(payload)) == "MAKER_ACCEPTANCE_MISSING"

    payload = copy.deepcopy(sample_intent_input)
    payload["acceptance"]["criteria"] = []
    assert _code(lambda: compile_intent_card(payload)) == "MAKER_ACCEPTANCE_MISSING"


def test_intent_unfrozen_acceptance_refused(sample_intent_input):
    payload = copy.deepcopy(sample_intent_input)
    payload["acceptance"]["frozen_before_work"] = False
    assert _code(lambda: compile_intent_card(payload)) == "MAKER_ACCEPTANCE_NOT_FROZEN"

    payload = copy.deepcopy(sample_intent_input)
    payload["acceptance"]["post_hoc_changes_allowed"] = True
    assert _code(lambda: compile_intent_card(payload)) == "MAKER_ACCEPTANCE_NOT_FROZEN"


def test_intent_budget_negative_or_real_spend_refused(sample_intent_input):
    payload = copy.deepcopy(sample_intent_input)
    payload["budget"]["unit_limit"] = -1
    assert _code(lambda: compile_intent_card(payload)) == "MAKER_BUDGET_EXCEEDED"

    payload = copy.deepcopy(sample_intent_input)
    payload["budget"]["real_spend"] = 1
    assert _code(lambda: compile_intent_card(payload)) == "MAKER_BUDGET_EXCEEDED"


def test_intent_self_acceptance_refused(sample_intent_input):
    payload = copy.deepcopy(sample_intent_input)
    payload["acceptance"]["maker_can_accept"] = True
    assert _code(lambda: compile_intent_card(payload)) == "MAKER_SELF_ACCEPTANCE_FORBIDDEN"

    payload = copy.deepcopy(sample_intent_input)
    payload["maker_is_acceptor"] = True
    assert _code(lambda: compile_intent_card(payload)) == "MAKER_SELF_ACCEPTANCE_FORBIDDEN"

    payload = copy.deepcopy(sample_intent_input)
    payload["status"] = "ACCEPTED"
    assert _code(lambda: compile_intent_card(payload)) == "MAKER_SELF_ACCEPTANCE_FORBIDDEN"


def test_intent_os_level_claim_refused(sample_intent_input):
    payload = copy.deepcopy(sample_intent_input)
    payload["os_level_artificial_claim"] = True
    assert _code(lambda: compile_intent_card(payload)) == "MAKER_OS_LEVEL_CLAIM_FORBIDDEN"


def test_intent_assumption_overclaim_refused(sample_intent_input):
    payload = copy.deepcopy(sample_intent_input)
    payload["assumptions"][0]["status"] = "VERIFIED"
    # A nested status=VERIFIED is intercepted by the general self-verification guard.
    assert _code(lambda: compile_intent_card(payload)) == "MAKER_SELF_ACCEPTANCE_FORBIDDEN"

    payload = copy.deepcopy(sample_intent_input)
    payload["assumptions"][0]["owner_confirmed"] = True
    assert _code(lambda: compile_intent_card(payload)) == "MAKER_ASSUMPTION_OVERCLAIM"


def test_intent_validation_detects_hash_and_digest_tamper(sample_intent_input):
    card = compile_intent_card(sample_intent_input)

    bad_verbatim = copy.deepcopy(card)
    bad_verbatim["intent_verbatim"] = bad_verbatim["intent_verbatim"] + "改寫"
    assert _code(lambda: validate_intent_card(bad_verbatim)) == "MAKER_INTENT_HASH_MISMATCH"

    bad_digest = copy.deepcopy(card)
    bad_digest["readback"]["plain_language"] += "（被竄改）"
    assert _code(lambda: validate_intent_card(bad_digest)) == "MAKER_INTENT_CARD_INVALID"
