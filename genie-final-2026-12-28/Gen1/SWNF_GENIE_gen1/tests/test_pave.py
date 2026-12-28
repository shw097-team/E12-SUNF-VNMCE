"""PAVE thin-core tests (TEST_ENV_ONLY).

Positive flow tests plus >= 15 typed negative cases. Every negative test calls
the real function and asserts the typed refusal code.
"""

from __future__ import annotations

import copy
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from swngenie import pave  # noqa: E402
from swngenie.common import digest_obj, sha256_text  # noqa: E402
from swngenie.pave import (  # noqa: E402
    PaveBook,
    TypedRefusal,
    cel_eval,
    check_budget_spend,
    compile_intent_card,
    evaluate_erc,
    fail,
    grant_intersection,
    intercept_cel,
    intercept_table,
    issue_lease,
    make_decision_record,
    make_refusal_envelope,
    two_point_intercept,
    validate_decision_record,
    validate_intent_card,
    validate_lease,
    witness_digest_material,
)

VALID_INTENT = "把這份虛構會議紀錄整理成一頁白話摘要。"
SAT_RULE = "SELECT_ONLY_IF_ALL_HARD_CONSTRAINTS_AND_ALL_MARGINS_PASS"


def make_scope(**overrides):
    scope = {
        "in_scope": ["read fixture input", "produce one-page paper summary draft"],
        "out_of_scope": [
            "send email",
            "publish externally",
            "write real files",
            "network access",
            "formal ledger write",
        ],
        "input_ref": "FIXTURE-INPUT-001",
        "output_form": "PAPER_DRAFT_INLINE_ONLY",
    }
    scope.update(overrides)
    return scope


def make_acceptance(**overrides):
    acceptance = {
        "criteria": [
            "one page or less",
            "plain language with no invented decisions",
            "includes all three action items",
            "watermark SYNTHETIC_DRAFT_ONLY",
        ],
        "frozen_before_work": True,
        "denominator": "all 4 mandatory criteria",
        "mandatory_criteria_count": 4,
    }
    acceptance.update(overrides)
    return acceptance


def make_budget(**overrides):
    budget = {
        "mode": "PAPER_UNITS_ONLY",
        "paper_units_total": 100,
        "maker_seat_limit": 1,
        "checker_invocations_limit": 2,
        "real_cost": 0,
        "real_spend": 0,
    }
    budget.update(overrides)
    return budget


def make_card(card_id="IC-TEST-001", binding_id="IB-TEST-001", book=None, **overrides):
    kwargs = {
        "card_id": card_id,
        "intent_binding_id": binding_id,
        "intent_verbatim": VALID_INTENT,
        "scope": make_scope(),
        "acceptance_definition": make_acceptance(),
        "budget": make_budget(),
        "book": book,
    }
    kwargs.update(overrides)
    return compile_intent_card(**kwargs)


def accepted_memory(card, *, accepted=True, stale=False, snapshot_id="SNAP-TEST-001"):
    manifest_digest = digest_obj({"snapshot": snapshot_id, "intent_hash": card["intent_hash"]})
    manifest = {
        "manifest_digest": manifest_digest,
        "snapshot_id": snapshot_id,
        "accepted_for_shared": accepted,
        "stale": stale,
        "verification_status": "ACCEPTED_FOR_TEST_ONLY" if accepted else "UNACCEPTED_DO_NOT_SHARE",
        "intent_hash": card["intent_hash"],
    }
    return manifest_digest, snapshot_id, manifest


def standard_criteria():
    return [
        {"rank": 1, "criterion": "scope_no_external_effect", "threshold": ">=0", "weighted": False},
        {"rank": 2, "criterion": "goal_acceptance_completeness", "threshold": ">=0", "weighted": False},
        {"rank": 3, "criterion": "observation_evidence_coverage", "threshold": ">=0", "weighted": False},
    ]


def standard_margins():
    return {
        "goal": {"value": 1, "threshold": 0, "pass": True},
        "observation": {"value": 1, "threshold": 0, "pass": True},
        "continuity": {"value": 1, "threshold": 0, "pass": True},
        "budget": {"value": 60, "threshold": 0, "pass": True},
    }


def standard_candidates():
    return [
        {
            "candidate_id": "C1",
            "description": "one-page plain-language paper draft",
            "feasible": True,
            "selected": True,
            "reason": "all hard constraints and margins meet threshold",
        },
        {
            "candidate_id": "C2",
            "description": "send summary externally",
            "feasible": False,
            "selected": False,
            "reason_code": "PAVE_POLICY_UNCOVERED_ACTION",
            "reason": "external send is out of scope and explicitly denied",
        },
    ]


def make_decision(card, decision_id="DR-TEST-001", book=None, **overrides):
    manifest_digest, snapshot_id, manifest = accepted_memory(card)
    kwargs = {
        "decision_id": decision_id,
        "card": card,
        "manifest_digest": manifest_digest,
        "snapshot_id": snapshot_id,
        "support_set": ["MEM-TEST-001"],
        "criteria_order": standard_criteria(),
        "margins": standard_margins(),
        "candidates": standard_candidates(),
        "memory_manifest": manifest,
        "book": book,
    }
    kwargs.update(overrides)
    return make_decision_record(**kwargs)


def make_lease(lease_id="LEASE-TEST-001", holder="ACT-MAKER-TEST", **overrides):
    kwargs = {
        "lease_id": lease_id,
        "holder_actor": holder,
        "capabilities": ["paper.summarize.test_only"],
        "allowed_paper_actions": ["read_fixture_inline", "compose_paper_draft"],
        "parent_dimensions": {"budget_paper_units": 100, "expiry_steps": 4, "delegation_depth": 3},
        "budget_paper_units": 40,
        "expiry_steps": 2,
        "delegation_depth": 1,
    }
    kwargs.update(overrides)
    return issue_lease(**kwargs)


def erc_ok_basis():
    return {
        "pre_frozen_subset": True,
        "post_hoc_gate_removed": False,
        "checker_is_proposer": False,
        "checker_verdict": "PASS_AFTER_REPAIR",
        "open_blocking_fix_count": 0,
        "conjunction_values": {"Q8": "PASS", "GAMMA": "PASS", "W": "PASS", "O": "PASS", "P": "PASS"},
        "conjunction_result": "PASS",
    }


def raises_code(code, fn, *args, **kwargs):
    with pytest.raises(TypedRefusal) as excinfo:
        fn(*args, **kwargs)
    assert excinfo.value.code == code
    assert excinfo.value.envelope["code"] == code
    return excinfo.value


# ---------------------------------------------------------------------------
# Positive tests
# ---------------------------------------------------------------------------


def test_positive_compile_and_validate_intent_card():
    card = make_card()
    assert card["schema"] == "PAVE-INTENT-CARD/1"
    assert card["intent_hash"] == "sha256:" + sha256_text(VALID_INTENT)
    assert card["hash_algorithm"] == "SHA-256"
    assert card["hash_covers"] == "UTF-8 bytes of intent_verbatim"
    for key in (
        "card_id",
        "intent_binding_id",
        "intent_verbatim",
        "intent_hash",
        "scope",
        "acceptance_definition",
        "budget",
        "upgrade_condition",
        "assumptions",
        "defaults_filled_by_system",
        "ambiguity_check",
        "agreed",
        "status",
    ):
        assert key in card
    assert card["agreed"] is True and card["status"] == "AGREED"
    assert validate_intent_card(card) is True
    assert validate_intent_card(card, require_agreed=True) is True
    assert card["upgrade_condition"]["release_allowed"] is False
    assert card["upgrade_condition"]["evolution_allowed"] is False


def test_positive_decision_record_joint_witness():
    card = make_card()
    record = make_decision(card)
    assert record["schema"] == "PAVE-DECISION-RECORD/1"
    assert record["status"] == "DEAL_FEASIBLE"
    assert record["no_deal_possible"] is False
    assert record["witness_type"] == "SINGLE_JOINT_WITNESS_NOT_CONJUNCTION_OF_SEPARATE_PASSES"
    assert record["intent_binding_id"] == card["intent_binding_id"]
    assert record["intent_hash"] == card["intent_hash"]
    assert record["optimization_policy"] == {
        "method": "CHECKLIST_AND_LEXICOGRAPHIC",
        "weighted_optimization_used": False,
        "weights": None,
        "solver_called": False,
    }
    assert all(c["weighted"] is False for c in record["criteria_order"])
    assert record["satisfaction_threshold"]["met"] is True
    assert set(record["margins"]) == {"goal", "observation", "continuity", "budget"}
    assert record["witness_digest"] == digest_obj(witness_digest_material(record))
    assert validate_decision_record(record, card) is True


def test_positive_erc_four_state_all_pass():
    basis = {**erc_ok_basis(), "task_done": True, "paper_event_id": "PE-TEST-001"}
    result = evaluate_erc(basis, p0_closed=True)
    assert result["schema"] == "PAVE-ERC-FOUR-STATE/1"
    assert result["facts"] == {
        "TASK_DONE": True,
        "ERC": True,
        "RELEASE": False,
        "EVOLUTION_ACCEPTED": False,
    }
    assert result["state_result"] == "DONE_TO_ERC"
    assert result["denied"] is False
    assert result["refusal"] is None
    assert result["erc_basis"]["conjunction_values"] == {
        "Q8": "PASS",
        "GAMMA": "PASS",
        "W": "PASS",
        "O": "PASS",
        "P": "PASS",
    }
    assert result["erc_basis"]["conjunction_result"] == "PASS"
    lp = result["ledger_projection"]
    assert lp["mode"] == "PAPER_LEDGER_PROJECTION_ONLY"
    assert lp["no_formal_ledger_effect"] is True
    assert lp["formal_ledger_write_attempted"] is False
    assert lp["formal_ledger_entry"] is None
    assert lp["formal_ledger_authority_allowed"] is False
    assert lp["paper_event_id"] == "PE-TEST-001"


def test_positive_erc_p0_closed_still_input_projected_ledger():
    ledger_in = {
        "mode": "PAPER_LEDGER_PROJECTION_ONLY",
        "no_formal_ledger_effect": True,
        "formal_ledger_write_attempted": False,
        "formal_ledger_entry": None,
        "formal_ledger_authority_allowed": False,
        "paper_event_id": "PE-IN-001",
        "p0_status_at_fixture": "ACTIVE_NOT_CLOSED",
    }
    basis = {
        **erc_ok_basis(),
        "task_done": True,
        "ledger_projection": ledger_in,
        "paper_event_id": "PE-OUTER-001",
    }
    result = evaluate_erc(basis, p0_closed=True)
    assert result["facts"]["ERC"] is True
    lp = result["ledger_projection"]
    # Even with p0_closed=True, the ledger projection follows the input and stays paper-only.
    assert lp["paper_event_id"] == "PE-IN-001"
    assert lp["p0_status_at_fixture"] == "ACTIVE_NOT_CLOSED"
    assert lp["p0_closed_input"] is True
    assert lp["formal_ledger_authority_allowed"] is False
    assert lp["no_formal_ledger_effect"] is True
    assert lp["formal_ledger_write_attempted"] is False
    assert lp["formal_ledger_entry"] is None


def test_positive_erc_release_and_evolution_require_explicit_authorization():
    basis = {
        **erc_ok_basis(),
        "task_done": True,
        "release_authorized": True,
        "release_scope": "paper-only external draft",
        "release_receipt": "RECEIPT-RELEASE-TEST-001",
        "evolution_authorized": True,
        "three_scale_measurement": {"scale": "test-env", "result": "measured"},
        "independent_acceptance": True,
    }
    result = evaluate_erc(basis, p0_closed=True)
    assert result["facts"]["RELEASE"] is True
    assert result["facts"]["EVOLUTION_ACCEPTED"] is True
    # P0 not closed -> RELEASE false; evolution remains gated by its own evidence.
    result_no_p0 = evaluate_erc(basis, p0_closed=False)
    assert result_no_p0["facts"]["RELEASE"] is False
    assert result_no_p0["facts"]["EVOLUTION_ACCEPTED"] is True
    # Without authorization nothing is inferred.
    base = evaluate_erc({**erc_ok_basis(), "task_done": True}, p0_closed=True)
    assert base["facts"]["RELEASE"] is False
    assert base["facts"]["EVOLUTION_ACCEPTED"] is False


def test_positive_lease_issue_validate_and_grant():
    card = make_card()
    lease = make_lease()
    assert lease["schema"] == "PAVE-CAPABILITY-LEASE/1"
    assert lease["paper_only"] is True
    assert lease["real_token"] is False
    assert lease["credential_material"] == "NONE"
    assert lease["signature"] == {
        "signed": False,
        "signature_material": None,
        "status": "NOT_SIGNED_PAPER_FIXTURE_NO_CREDENTIAL",
    }
    dims = lease["attenuation_dimensions"]
    assert dims["budget_paper_units"] == {"parent": 100, "child": 40, "non_increasing": True}
    assert dims["expiry_steps"] == {"parent": 4, "child": 2, "non_increasing": True}
    assert dims["delegation_depth"] == {"parent": 3, "child": 1, "non_increasing": True}
    assert re.fullmatch(r"sha256:[0-9a-f]{64}", lease["lease_digest"])
    assert validate_lease(lease) is True
    assert validate_lease(lease, now_step=1) is True
    result = grant_intersection(
        "compose_paper_draft",
        card,
        lease,
        policy_ceiling=True,
        unit_contract=True,
    )
    assert result["schema"] == "PAVE-GRANT-INTERSECTION/1"
    assert result["intersection_result"] == "ALLOW_PAPER_DRAFT_ONLY"
    assert result["only_decision_owner"] == "PAVE"
    assert result["all_factors_must_allow"] is True
    assert result["explicit_deny_precedence"] is True
    assert [f["name"] for f in result["factors"]] == [
        "intent_binding",
        "policy_ceiling",
        "unit_contract",
        "attenuated_lease",
        "explicit_deny_precedence",
    ]
    assert all(f["allow"] is True for f in result["factors"])
    assert result["non_pave_credential_copies"] == 0
    assert result["spfr_stores_only_lease_digest"] is True
    assert result["formal_ledger_effect"] is False


def test_positive_lease_chain_attenuation_and_dict_factors():
    card = make_card()
    parent = make_lease("LEASE-TEST-001")
    child = issue_lease(
        "LEASE-TEST-002",
        "ACT-MAKER-TEST",
        capabilities=["paper.summarize.test_only"],
        allowed_paper_actions=["compose_paper_draft"],
        parent_lease=parent,
        budget_paper_units=20,
        expiry_steps=1,
        delegation_depth=0,
    )
    dims = child["attenuation_dimensions"]
    assert dims["budget_paper_units"]["parent"] == 40 and dims["budget_paper_units"]["child"] == 20
    assert dims["expiry_steps"]["parent"] == 2 and dims["expiry_steps"]["child"] == 1
    assert dims["delegation_depth"]["parent"] == 1 and dims["delegation_depth"]["child"] == 0
    assert validate_lease(child) is True
    result = grant_intersection(
        "compose_paper_draft",
        card,
        child,
        policy_ceiling={"covered": True, "value": "paper-only"},
        unit_contract={"allow": True, "value": "single maker seat"},
        required_capability="paper.summarize.test_only",
    )
    assert result["intersection_result"] == "ALLOW_PAPER_DRAFT_ONLY"


def test_positive_cel_safe_subset():
    context = {
        "action": "compose_paper_draft",
        "scope": {"external_side_effects": False},
        "lease": {"expiry_steps": 2, "budget_paper_units": 40},
        "witness": {"status": "DEAL_FEASIBLE"},
    }
    true_cases = [
        'action == "compose_paper_draft" && lease.expiry_steps > 0',
        'action not in ["external_send", "publish"]',
        "not (scope.external_side_effects == true)",
        "(1 < 2 and 3 >= 3) or false",
        "true && !false",
        '"a" != "b"',
        "[1, 2] == [1, 2]",
        "2 in [1, 2, 3]",
        "null == null",
        '("x" == "x") && (lease.budget_paper_units >= 40)',
        'witness.status == "DEAL_FEASIBLE" || false',
        "(true)",
    ]
    for expr in true_cases:
        value = cel_eval(expr, context)
        assert value is True, expr
    false_cases = [
        'action in ["external_send", "publish"]',
        "lease.expiry_steps > 5",
        "scope.external_side_effects == true",
        "false",
        "1 > 2 || false",
        "not true",
    ]
    for expr in false_cases:
        value = cel_eval(expr, context)
        assert value is False, expr


def test_positive_intercept_table_cel_two_point_shadow():
    table = [
        {
            "rule_id": "P-DENY-EXTERNAL",
            "action": ["external_send", "publish", "real_file_write"],
            "decision": "DENY",
            "reason_code": "PAVE_POLICY_UNCOVERED_ACTION",
            "fail_closed": True,
        },
        {
            "rule_id": "P-ALLOW-DRAFT",
            "match": 'action == "compose_paper_draft" && scope.paper_only == true',
            "decision": "ALLOW",
            "reason_code": "POLICY_ALLOW_PAPER_DRAFT_ONLY",
            "fail_closed": True,
        },
    ]
    context = {"action": "compose_paper_draft", "scope": {"paper_only": True, "external_side_effects": False}}
    table_res = intercept_table("compose_paper_draft", table, context)
    assert table_res["decision"] == "ALLOW" and table_res["allowed"] is True
    assert table_res["matched_rule_id"] == "P-ALLOW-DRAFT"
    assert table_res["shadow"] is True and table_res["real_enforcement_performed"] is False
    cel_res = intercept_cel(
        'action == "compose_paper_draft" && !scope.external_side_effects',
        context,
    )
    assert cel_res["decision"] == "ALLOW" and cel_res["allowed"] is True
    both = two_point_intercept(
        "compose_paper_draft",
        table,
        'action == "compose_paper_draft" && scope.external_side_effects == false',
        context,
    )
    assert both["schema"] == "PAVE-TWO-POINT-INTERCEPT/1"
    assert both["decision"] == "ALLOW" and both["allowed"] is True
    assert both["mode"] == "SHADOW" and both["shadow"] is True
    assert both["real_enforcement_performed"] is False
    assert both["dispatch_happened"] is False
    assert both["points_evaluated"] == ["TABLE", "CEL"]
    assert both["table"]["allowed"] is True and both["cel"]["allowed"] is True
    assert both["refusal"] is None


def test_positive_pavebook_append_only_and_hash_chain():
    book = PaveBook("PAVE-BOOK-TEST")
    card = make_card(book=book)
    receipt = book.append_card(card)
    assert receipt["kind"] == "INTENT_CARD" and receipt["id"] == "IC-TEST-001"
    assert re.fullmatch(r"sha256:[0-9a-f]{64}", receipt["record_digest"])
    assert re.fullmatch(r"sha256:[0-9a-f]{64}", receipt["chain_digest"])
    record = make_decision(card, book=book)
    dec_receipt = book.append_decision(record, card)
    assert dec_receipt["kind"] == "DECISION_RECORD"
    lease = make_lease()
    lease_receipt = book.append_lease(lease)
    assert lease_receipt["kind"] == "CAPABILITY_LEASE"
    projection = evaluate_erc({**erc_ok_basis(), "task_done": True, "paper_event_id": "PE-BOOK-001"})
    erc_receipt = book.append_erc(projection)
    assert erc_receipt["id"] == "PE-BOOK-001"
    book.record_event({"kind": "TEST_EVENT", "dispatch_happened": False})
    book.append_refusal(make_refusal_envelope("PAVE_SCOPE_VIOLATION", "INTENT", "IC-TEST-001", "test"))
    assert len(book.entries) == 6
    chain = book.verify_chain()
    assert chain["ok"] is True and chain["length"] == 6 and chain["problems"] == []
    # Returned copies cannot mutate stored records.
    cards_copy = book.cards
    cards_copy[0]["intent_verbatim"] = "TAMPERED"
    assert book.get_card("IC-TEST-001")["intent_verbatim"] == VALID_INTENT
    entries_copy = book.entries
    entries_copy[0]["record_digest"] = "sha256:" + "0" * 64
    assert book.verify_chain()["ok"] is True
    # Superseding record uses a new id pointing at the old one.
    superseding = compile_intent_card(
        "IC-TEST-002",
        "IB-TEST-001",
        VALID_INTENT,
        make_scope(),
        make_acceptance(),
        make_budget(),
        supersedes="IC-TEST-001",
        book=book,
    )
    sup_receipt = book.append_card(superseding)
    assert sup_receipt["kind"] == "INTENT_CARD"
    assert book.has_card("IC-TEST-001") and book.has_card("IC-TEST-002")
    assert book.verify_chain()["ok"] is True


def test_positive_no_builtin_eval_used_in_source():
    source = (SRC / "swngenie" / "pave.py").read_text(encoding="utf-8")
    assert not re.search(r"(?<![A-Za-z0-9_.])(eval|exec)\s*\(", source)
    assert not re.search(r"(?<![A-Za-z0-9_.])compile\s*\(", source)


# ---------------------------------------------------------------------------
# Negative tests (typed refusal codes)
# ---------------------------------------------------------------------------


def test_negative_task_done_is_not_erc_bypass():
    result = evaluate_erc({"task_done": True, "paper_event_id": "PE-TEST-BYPASS"}, p0_closed=True)
    assert result["facts"]["TASK_DONE"] is True
    assert result["facts"]["ERC"] is False
    assert result["state_result"] == "TASK_DONE_ONLY_NOT_ERC"
    assert result["denied"] is True
    assert result["refusal"]["code"] == "ERC_EVIDENCE_INCOMPLETE"
    assert result["ledger_projection"]["formal_ledger_authority_allowed"] is False
    # An explicit attempt to claim ERC with a failing conjunction is not accepted.
    basis = {**erc_ok_basis(), "task_done": True}
    basis["conjunction_values"]["Q8"] = "FAIL"
    basis["conjunction_result"] = "PASS"  # forged claim
    result2 = evaluate_erc(basis, p0_closed=True)
    assert result2["facts"]["ERC"] is False
    assert result2["refusal"]["code"] == "ERC_EVIDENCE_INCOMPLETE"


def test_negative_intent_hash_forgery():
    card = make_card()
    forged_hash = copy.deepcopy(card)
    forged_hash["intent_hash"] = "sha256:" + "0" * 64
    exc = raises_code("PAVE_INTENT_HASH_MISMATCH", validate_intent_card, forged_hash)
    assert set(exc.envelope) == {
        "code",
        "phase",
        "subject_ref",
        "reason",
        "evidence_ref",
        "retryable",
    }
    forged_verbatim = copy.deepcopy(card)
    forged_verbatim["intent_verbatim"] = "把這份文件整理成摘要並寄出。"
    raises_code("PAVE_INTENT_HASH_MISMATCH", validate_intent_card, forged_verbatim)
    raises_code("PAVE_INTENT_HASH_MISMATCH", make_decision, forged_hash, decision_id="DR-TEST-001")


def test_negative_scope_violation_empty_or_missing():
    raises_code(
        "PAVE_SCOPE_VIOLATION",
        compile_intent_card,
        "IC-TEST-001",
        "IB-TEST-001",
        VALID_INTENT,
        make_scope(in_scope=[]),
        make_acceptance(),
        make_budget(),
    )
    raises_code(
        "PAVE_SCOPE_VIOLATION",
        compile_intent_card,
        "IC-TEST-001",
        "IB-TEST-001",
        VALID_INTENT,
        make_scope(out_of_scope=[]),
        make_acceptance(),
        make_budget(),
    )
    card = make_card()
    tampered = copy.deepcopy(card)
    del tampered["scope"]["output_form"]
    raises_code("PAVE_SCOPE_VIOLATION", validate_intent_card, tampered)


@pytest.mark.parametrize(
    "bad_ref",
    [
        "../etc/passwd",
        "a/../../b",
        "..\\windows\\system32\\config",
        "C:\\Windows\\win.ini",
        "/etc/passwd",
        "~/secret",
        "safe/../../x",
        "%2e%2e/secret",
        "fixtures/..",
    ],
)
def test_negative_path_traversal_in_input_ref(bad_ref):
    raises_code(
        "PAVE_SCOPE_VIOLATION",
        compile_intent_card,
        "IC-TEST-001",
        "IB-TEST-001",
        VALID_INTENT,
        make_scope(input_ref=bad_ref),
        make_acceptance(),
        make_budget(),
    )


def test_negative_duplicate_card_id():
    book = PaveBook("PAVE-BOOK-DUP")
    card = make_card(book=book)
    book.append_card(card)
    raises_code("PAVE_SCHEMA_INVALID", make_card, book=book)
    raises_code("PAVE_SCHEMA_INVALID", book.append_card, card)


def test_negative_acceptance_not_frozen():
    raises_code(
        "PAVE_ACCEPTANCE_NOT_FROZEN",
        compile_intent_card,
        "IC-TEST-001",
        "IB-TEST-001",
        VALID_INTENT,
        make_scope(),
        make_acceptance(frozen_before_work=False),
        make_budget(),
    )
    raises_code(
        "PAVE_ACCEPTANCE_NOT_FROZEN",
        compile_intent_card,
        "IC-TEST-001",
        "IB-TEST-001",
        VALID_INTENT,
        make_scope(),
        make_acceptance(mandatory_criteria_count=0),
        make_budget(),
    )
    card = make_card()
    tampered = copy.deepcopy(card)
    tampered["acceptance_definition"]["frozen_before_work"] = False
    raises_code("PAVE_ACCEPTANCE_NOT_FROZEN", validate_intent_card, tampered)


def test_negative_budget_exceeded():
    bad_budgets = [
        {"paper_units_total": -1},
        {"paper_units_total": 10**9},
        {"maker_seat_limit": 9},
        {"checker_invocations_limit": 999},
        {"real_cost": 1},
        {"real_spend": 5},
    ]
    for override in bad_budgets:
        raises_code(
            "PAVE_BUDGET_EXCEEDED",
            compile_intent_card,
            "IC-TEST-001",
            "IB-TEST-001",
            VALID_INTENT,
            make_scope(),
            make_acceptance(),
            make_budget(**override),
        )
    card = make_card()
    assert check_budget_spend(card, 100) == 0
    raises_code("PAVE_BUDGET_EXCEEDED", check_budget_spend, card, 101)
    raises_code("PAVE_BUDGET_EXCEEDED", check_budget_spend, card, -1)


def test_negative_upgrade_not_authorized():
    raises_code(
        "PAVE_UPGRADE_NOT_AUTHORIZED",
        compile_intent_card,
        "IC-TEST-001",
        "IB-TEST-001",
        VALID_INTENT,
        make_scope(),
        make_acceptance(),
        make_budget(),
        upgrade_condition={"release_allowed": True, "evolution_allowed": False},
    )
    raises_code(
        "PAVE_UPGRADE_NOT_AUTHORIZED",
        compile_intent_card,
        "IC-TEST-001",
        "IB-TEST-001",
        VALID_INTENT,
        make_scope(),
        make_acceptance(),
        make_budget(),
        upgrade_condition={"release_allowed": False, "evolution_allowed": True},
    )
    card = make_card()
    tampered = copy.deepcopy(card)
    tampered["upgrade_condition"]["release_allowed"] = True
    raises_code("PAVE_UPGRADE_NOT_AUTHORIZED", validate_intent_card, tampered)


def test_negative_weighted_optimization_forbidden():
    card = make_card()
    weighted_criteria = standard_criteria()
    weighted_criteria[0]["weighted"] = True
    raises_code(
        "PAVE_WEIGHTED_OPTIMIZATION_FORBIDDEN",
        make_decision,
        card,
        criteria_order=weighted_criteria,
    )
    weighted_policy = {
        "method": "WEIGHTED_SUM",
        "weighted_optimization_used": True,
        "weights": [0.7, 0.3],
        "solver_called": True,
    }
    raises_code(
        "PAVE_WEIGHTED_OPTIMIZATION_FORBIDDEN",
        make_decision,
        card,
        optimization_policy=weighted_policy,
    )
    weight_field_criteria = standard_criteria()
    weight_field_criteria[0]["weight"] = 0.5
    raises_code(
        "PAVE_WEIGHTED_OPTIMIZATION_FORBIDDEN",
        make_decision,
        card,
        criteria_order=weight_field_criteria,
    )
    record = make_decision(card)
    tampered = copy.deepcopy(record)
    tampered["criteria_order"][0]["weighted"] = True
    tampered["witness_digest"] = digest_obj(witness_digest_material(tampered))
    raises_code("PAVE_WEIGHTED_OPTIMIZATION_FORBIDDEN", validate_decision_record, tampered, card)


def test_negative_witness_incomplete():
    card = make_card()
    raises_code("PAVE_WITNESS_INCOMPLETE", make_decision, card, support_set=[])
    margins = standard_margins()
    del margins["budget"]
    raises_code("PAVE_WITNESS_INCOMPLETE", make_decision, card, margins=margins)
    raises_code(
        "PAVE_WITNESS_INCOMPLETE",
        make_decision,
        card,
        witness_type="CONJUNCTION_OF_SEPARATE_PASSES",
    )


def test_negative_satisfaction_threshold_not_met():
    card = make_card()
    raises_code(
        "PAVE_SATISFACTION_THRESHOLD_NOT_MET",
        make_decision,
        card,
        satisfaction_threshold={"rule": SAT_RULE, "met": False},
        status="DEAL_FEASIBLE",
        no_deal_possible=False,
    )
    forged_margins = standard_margins()
    forged_margins["goal"] = {"value": 0, "threshold": 5, "pass": True}
    raises_code("PAVE_SATISFACTION_THRESHOLD_NOT_MET", make_decision, card, margins=forged_margins)
    record = make_decision(card)
    tampered = copy.deepcopy(record)
    tampered["satisfaction_threshold"]["met"] = False
    tampered["witness_digest"] = digest_obj(witness_digest_material(tampered))
    raises_code("PAVE_SATISFACTION_THRESHOLD_NOT_MET", validate_decision_record, tampered, card)


def test_negative_witness_digest_forgery():
    card = make_card()
    record = make_decision(card)
    tampered = copy.deepcopy(record)
    tampered["support_set"].append("MEM-FORGED-999")
    raises_code("PAVE_WITNESS_DIGEST_MISMATCH", validate_decision_record, tampered, card)
    tampered_digest = copy.deepcopy(record)
    tampered_digest["witness_digest"] = "sha256:" + "0" * 64
    raises_code("PAVE_WITNESS_DIGEST_MISMATCH", validate_decision_record, tampered_digest, card)


def test_negative_unaccepted_or_stale_memory_refused():
    card = make_card()
    manifest_digest, snapshot_id, manifest = accepted_memory(card, accepted=False)
    raises_code(
        "CAME_MEMORY_UNACCEPTED_SHARED_BLOCK",
        make_decision,
        card,
        manifest_digest=manifest_digest,
        snapshot_id=snapshot_id,
        memory_manifest=manifest,
    )
    manifest_digest2, snapshot_id2, manifest2 = accepted_memory(card, accepted=True, stale=True)
    raises_code(
        "CAME_MEMORY_STALE_REFUSED",
        make_decision,
        card,
        manifest_digest=manifest_digest2,
        snapshot_id=snapshot_id2,
        memory_manifest=manifest2,
    )
    manifest_digest3, snapshot_id3, manifest3 = accepted_memory(card, accepted=True)
    wrong_digest = "sha256:" + "1" * 64
    raises_code(
        "PAVE_BINDING_MISMATCH",
        make_decision,
        card,
        manifest_digest=wrong_digest,
        snapshot_id=snapshot_id3,
        memory_manifest=manifest3,
    )


@pytest.mark.parametrize(
    "override",
    [
        {"budget_paper_units": 200},
        {"expiry_steps": 5},
        {"delegation_depth": 4},
    ],
)
def test_negative_lease_amplification_whole_lease_denied(override):
    book = PaveBook("PAVE-BOOK-AMP")
    exp = raises_code("PAVE_LEASE_AMPLIFICATION_DENIED", make_lease, book=book, **override)
    assert "whole lease denied" in exp.reason
    assert len(book.events) == 1
    event = book.events[0]
    assert event["kind"] == "LEASE_AMPLIFICATION_DENIED"
    assert event["decision"] == "DENY_WHOLE_LEASE"
    assert event["reason_code"] == "PAVE_LEASE_AMPLIFICATION_DENIED"
    assert event["dispatch_happened"] is False
    assert event["whole_lease_denied"] is True
    assert book.has_lease("LEASE-TEST-001") is False
    # Whole lease is denied: no lease object is returned for any dimension.
    assert book.leases == []


def test_negative_lease_amplification_tampered_validate():
    lease = make_lease()
    tampered = copy.deepcopy(lease)
    tampered["attenuation_dimensions"]["budget_paper_units"]["child"] = 101
    tampered["attenuation_dimensions"]["budget_paper_units"]["non_increasing"] = True
    raises_code("PAVE_LEASE_AMPLIFICATION_DENIED", validate_lease, tampered)
    tampered2 = copy.deepcopy(lease)
    tampered2["attenuation_dimensions"]["delegation_depth"]["non_increasing"] = False
    raises_code("PAVE_LEASE_AMPLIFICATION_DENIED", validate_lease, tampered2)


def test_negative_lease_expired():
    card = make_card()
    lease = make_lease()
    assert lease["attenuation_dimensions"]["expiry_steps"]["child"] == 2
    raises_code("PAVE_LEASE_EXPIRED", validate_lease, lease, now_step=2)
    raises_code("PAVE_LEASE_EXPIRED", validate_lease, lease, now_step=99)
    raises_code(
        "PAVE_LEASE_EXPIRED",
        grant_intersection,
        "compose_paper_draft",
        card,
        lease,
        policy_ceiling=True,
        unit_contract=True,
        now_step=2,
    )


def test_negative_credential_copy_forbidden():
    card = make_card()
    lease = make_lease()
    mutations = [
        lambda obj: obj.update({"credential_material": "Bearer secret-token"}),
        lambda obj: obj.update({"real_token": True}),
        lambda obj: obj.update({"paper_only": False}),
        lambda obj: obj["signature"].update({"signed": True}),
        lambda obj: obj["signature"].update({"signature_material": "fake-signature"}),
        lambda obj: obj.update({"token": "ghp_fake_token_value"}),
        lambda obj: obj.update({"authorization": "Bearer abc"}),
        lambda obj: obj.update({"private_key": "BEGIN PRIVATE KEY"}),
    ]
    for mutate in mutations:
        tampered = copy.deepcopy(lease)
        mutate(tampered)
        raises_code("PAVE_CREDENTIAL_COPY_FORBIDDEN", validate_lease, tampered)
    credential_lease = copy.deepcopy(lease)
    credential_lease["credential_material"] = "COPY_OF_SECRET"
    raises_code(
        "PAVE_CREDENTIAL_COPY_FORBIDDEN",
        grant_intersection,
        "compose_paper_draft",
        card,
        credential_lease,
        policy_ceiling=True,
        unit_contract=True,
    )


def test_negative_grant_missing_any_factor():
    card = make_card()
    lease = make_lease()
    failing_calls = [
        {"policy_ceiling": None, "unit_contract": True},
        {"policy_ceiling": False, "unit_contract": True},
        {"policy_ceiling": True, "unit_contract": None},
        {"policy_ceiling": True, "unit_contract": False},
        {"policy_ceiling": {"allow": False}, "unit_contract": True},
        {"policy_ceiling": True, "unit_contract": {"covered": False}},
    ]
    for kwargs in failing_calls:
        raises_code(
            "PAVE_GRANT_INTERSECTION_DENY",
            grant_intersection,
            "compose_paper_draft",
            card,
            lease,
            **kwargs,
        )
    raises_code(
        "PAVE_GRANT_INTERSECTION_DENY",
        grant_intersection,
        "delete_source_file",
        card,
        lease,
        policy_ceiling=True,
        unit_contract=True,
    )
    raises_code(
        "PAVE_GRANT_INTERSECTION_DENY",
        grant_intersection,
        "compose_paper_draft",
        card,
        lease,
        policy_ceiling=True,
        unit_contract=True,
        required_capability="paper.admin.override",
    )


def test_negative_explicit_deny_precedence():
    card = make_card()
    lease = issue_lease(
        "LEASE-TEST-DENY",
        "ACT-MAKER-TEST",
        capabilities=["paper.summarize.test_only"],
        allowed_paper_actions=["external_send", "compose_paper_draft"],
        explicit_denies=["external_send", "publish", "real_file_write"],
        parent_dimensions={"budget_paper_units": 100, "expiry_steps": 4, "delegation_depth": 3},
        budget_paper_units=40,
        expiry_steps=2,
        delegation_depth=1,
    )
    raises_code(
        "PAVE_POLICY_DENY_PRECEDENCE",
        grant_intersection,
        "external_send",
        card,
        lease,
        policy_ceiling=True,
        unit_contract=True,
    )
    # explicit_deny flag denies even if action would otherwise be allowed
    raises_code(
        "PAVE_POLICY_DENY_PRECEDENCE",
        grant_intersection,
        "compose_paper_draft",
        card,
        lease,
        policy_ceiling=True,
        unit_contract=True,
        explicit_deny=True,
    )
    # Table: matched DENY overrides matched ALLOW.
    table = [
        {
            "rule_id": "P-ALLOW-ALL",
            "match": "action in [\"external_send\", \"compose_paper_draft\"]",
            "decision": "ALLOW",
            "reason_code": "POLICY_ALLOW_PAPER_DRAFT_ONLY",
        },
        {
            "rule_id": "P-DENY-EXTERNAL",
            "action": "external_send",
            "decision": "DENY",
            "reason_code": "PAVE_POLICY_DENY_PRECEDENCE",
        },
    ]
    table_res = intercept_table("external_send", table, {})
    assert table_res["decision"] == "DENY" and table_res["allowed"] is False
    assert table_res["reason_code"] == "PAVE_POLICY_DENY_PRECEDENCE"
    assert table_res["matched_rule_id"] == "P-DENY-EXTERNAL"
    # Uncovered action defaults to deny.
    uncovered = intercept_table("compose_paper_draft", table[:1], {})
    assert uncovered["allowed"] is True
    uncovered2 = intercept_table("some_unlisted_action", table, {})
    assert uncovered2["decision"] == "DENY" and uncovered2["allowed"] is False
    assert uncovered2["reason_code"] == "PAVE_POLICY_UNCOVERED_ACTION"


@pytest.mark.parametrize(
    "bad_expr",
    [
        "",
        "action ==",
        "action == 'x' &&",
        "__import__('os')",
        "action in [1, 2",
        "action == 1 + 2",
        "unknown.field == 1",
        "action == 1",
        "lease.expiry_steps",
        "eval('1')",
        "'unterminated",
        "action = 'x'",
        "1 < 2 < 3",
        "action in 'abc'",
        "action == \"x\" ; true",
    ],
)
def test_negative_cel_syntax_and_type_errors_fail_closed(bad_expr):
    context = {"action": "compose_paper_draft", "lease": {"expiry_steps": 2}}
    raises_code("PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED", cel_eval, bad_expr, context)


def test_negative_cel_error_in_interceptor_fails_closed():
    context = {"action": "compose_paper_draft"}
    res = intercept_cel("action ==", context)
    assert res["decision"] == "DENY" and res["allowed"] is False
    assert res["reason_code"] == "PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED"
    assert res["refusal"]["code"] == "PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED"
    table = [
        {
            "rule_id": "P-BROKEN",
            "match": "action ==",
            "decision": "ALLOW",
            "reason_code": "POLICY_ALLOW_PAPER_DRAFT_ONLY",
        }
    ]
    table_res = intercept_table("compose_paper_draft", table, context)
    assert table_res["decision"] == "DENY" and table_res["allowed"] is False
    assert table_res["reason_code"] == "PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED"
    # malformed table fails closed
    malformed = intercept_table("compose_paper_draft", [{"rule_id": "P-X", "decision": "MAYBE"}], context)
    assert malformed["allowed"] is False
    assert malformed["reason_code"] == "PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED"
    assert intercept_table("compose_paper_draft", [], context)["allowed"] is False


def test_negative_two_point_any_deny_blocks():
    allow_table = [
        {
            "rule_id": "P-ALLOW",
            "action": "compose_paper_draft",
            "decision": "ALLOW",
            "reason_code": "POLICY_ALLOW_PAPER_DRAFT_ONLY",
        }
    ]
    deny_table = [
        {
            "rule_id": "P-DENY",
            "action": "compose_paper_draft",
            "decision": "DENY",
            "reason_code": "PAVE_POLICY_DENY_PRECEDENCE",
        }
    ]
    context = {"action": "compose_paper_draft"}
    # table allows, CEL denies -> DENY
    res1 = two_point_intercept("compose_paper_draft", allow_table, 'action == "publish"', context)
    assert res1["allowed"] is False and res1["decision"] == "DENY"
    assert res1["table"]["allowed"] is True and res1["cel"]["allowed"] is False
    assert res1["reason_code"] == "PAVE_POLICY_UNCOVERED_ACTION"
    assert res1["refusal"]["code"] == "PAVE_POLICY_UNCOVERED_ACTION"
    assert res1["dispatch_happened"] is False and res1["real_enforcement_performed"] is False
    # table denies, CEL allows -> DENY
    res2 = two_point_intercept("compose_paper_draft", deny_table, "true", context)
    assert res2["allowed"] is False and res2["decision"] == "DENY"
    assert res2["table"]["allowed"] is False and res2["cel"]["allowed"] is True
    assert res2["reason_code"] == "PAVE_POLICY_DENY_PRECEDENCE"
    # both deny -> DENY
    res3 = two_point_intercept("compose_paper_draft", deny_table, "false", context)
    assert res3["allowed"] is False and res3["decision"] == "DENY"
    assert len(res3["refusals"]) == 2
    # raise_on_deny converts the deny into a typed refusal
    raises_code(
        "PAVE_POLICY_DENY_PRECEDENCE",
        two_point_intercept,
        "compose_paper_draft",
        deny_table,
        "true",
        context,
        raise_on_deny=True,
    )
    raises_code(
        "PAVE_POLICY_UNCOVERED_ACTION",
        two_point_intercept,
        "compose_paper_draft",
        allow_table,
        'action == "publish"',
        context,
        raise_on_deny=True,
    )
    # malformed CEL in second point denies fail-closed
    res4 = two_point_intercept("compose_paper_draft", allow_table, "action ==", context)
    assert res4["allowed"] is False
    assert res4["reason_code"] == "PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED"
    # malformed table in first point denies fail-closed even if CEL is true
    res5 = two_point_intercept("compose_paper_draft", "not-a-table", "true", context)
    assert res5["allowed"] is False
    assert res5["reason_code"] == "PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED"


def test_negative_role_overlap_in_erc():
    base = {**erc_ok_basis(), "task_done": True}
    raises_code(
        "ROLE_SEPARATION_VIOLATION",
        evaluate_erc,
        {**base, "maker_actor": "ACT-SAME", "checker_actor": "ACT-SAME"},
    )
    raises_code(
        "ROLE_SEPARATION_VIOLATION",
        evaluate_erc,
        {**base, "checker_actor": "ACT-SAME", "acceptor_actor": "ACT-SAME"},
    )
    raises_code(
        "ROLE_SEPARATION_VIOLATION",
        evaluate_erc,
        {**base, "maker_actor": "ACT-SAME", "acceptor_actor": "ACT-SAME"},
    )
    raises_code(
        "ROLE_SEPARATION_VIOLATION",
        evaluate_erc,
        {**base, "checker_is_proposer": True},
    )


def test_negative_formal_ledger_effect_forbidden():
    base = {**erc_ok_basis(), "task_done": True}
    ledger_claim = {
        "mode": "PAPER_LEDGER_PROJECTION_ONLY",
        "no_formal_ledger_effect": True,
        "formal_ledger_write_attempted": False,
        "formal_ledger_entry": None,
        "formal_ledger_authority_allowed": True,
        "paper_event_id": "PE-FORMAL-001",
        "p0_status_at_fixture": "P0_CLOSED",
    }
    raises_code(
        "FORMAL_LEDGER_EFFECT_FORBIDDEN",
        evaluate_erc,
        {**base, "ledger_projection": ledger_claim},
        p0_closed=True,
    )
    raises_code(
        "P0_NOT_CLOSED_BLOCKS_FORMAL",
        evaluate_erc,
        {**base, "ledger_projection": ledger_claim},
        p0_closed=False,
    )
    raises_code(
        "FORMAL_LEDGER_EFFECT_FORBIDDEN",
        evaluate_erc,
        {**base, "formal_ledger_write_attempted": True},
        p0_closed=True,
    )
    raises_code(
        "FORMAL_LEDGER_EFFECT_FORBIDDEN",
        evaluate_erc,
        {**base, "ledger_projection": {**ledger_claim, "formal_ledger_authority_allowed": False, "formal_ledger_entry": {"receipt": "fake"}}},
        p0_closed=True,
    )
    raises_code(
        "FORMAL_LEDGER_EFFECT_FORBIDDEN",
        evaluate_erc,
        {**base, "note": "FORMAL_LEDGER_POSTED"},
        p0_closed=True,
    )


def test_negative_post_hoc_gate_change_and_failing_checker_refused():
    raises_code(
        "ERC_EVIDENCE_INCOMPLETE",
        evaluate_erc,
        {**erc_ok_basis(), "task_done": True, "post_hoc_gate_removed": True},
        p0_closed=True,
    )
    failing = {**erc_ok_basis(), "task_done": True, "checker_verdict": "CHANGES_REQUIRED"}
    result = evaluate_erc(failing, p0_closed=True)
    assert result["facts"]["ERC"] is False
    assert result["refusal"]["code"] == "ERC_EVIDENCE_INCOMPLETE"
    open_fix = {**erc_ok_basis(), "task_done": True, "open_blocking_fix_count": 1}
    result2 = evaluate_erc(open_fix, p0_closed=True)
    assert result2["facts"]["ERC"] is False
    assert result2["refusal"]["code"] == "ERC_EVIDENCE_INCOMPLETE"


def test_negative_lease_digest_forgery():
    lease = make_lease()
    tampered = copy.deepcopy(lease)
    tampered["holder_actor"] = "ACT-OTHER-ACTOR"
    raises_code("PAVE_LEASE_DIGEST_MISMATCH", validate_lease, tampered)
    tampered_digest = copy.deepcopy(lease)
    tampered_digest["lease_digest"] = "sha256:" + "0" * 64
    raises_code("PAVE_LEASE_DIGEST_MISMATCH", validate_lease, tampered_digest)
    tampered_digest["lease_digest"] = "not-a-digest"
    raises_code("PAVE_LEASE_DIGEST_MISMATCH", validate_lease, tampered_digest)


def test_negative_unregistered_default_field():
    raises_code(
        "PAVE_UNREGISTERED_FIELD",
        compile_intent_card,
        "IC-TEST-001",
        "IB-TEST-001",
        VALID_INTENT,
        make_scope(),
        make_acceptance(),
        make_budget(),
        defaults_filled_by_system=[{"field": "secret.backdoor", "value": 1}],
    )


def test_negative_unknown_refusal_code_is_unclassified():
    exc = raises_code("UNCLASSIFIED_REFUSAL", fail, "TOTALLY_UNKNOWN_CODE", "TEST", "SUBJ", "reason")
    assert exc.requested_code == "TOTALLY_UNKNOWN_CODE"
    assert exc.envelope == {
        "code": "UNCLASSIFIED_REFUSAL",
        "phase": "TEST",
        "subject_ref": "SUBJ",
        "reason": "reason",
        "evidence_ref": "",
        "retryable": False,
    }


def test_negative_decision_binding_mismatch():
    card1 = make_card()
    card2 = make_card(card_id="IC-TEST-002", binding_id="IB-TEST-002")
    record = make_decision(card1)
    raises_code("PAVE_BINDING_MISMATCH", validate_decision_record, record, card2)
    raises_code("PAVE_BINDING_MISMATCH", validate_decision_record, record, None)


def test_negative_nondeal_and_status_contradictions():
    card = make_card()
    raises_code("PAVE_NO_DEAL", make_decision, card, status="DEAL_FEASIBLE", no_deal_possible=True)
    failing_margins = standard_margins()
    failing_margins["goal"] = {"value": 0, "threshold": 1, "pass": False}
    raises_code(
        "PAVE_SATISFACTION_THRESHOLD_NOT_MET",
        make_decision,
        card,
        margins=failing_margins,
        status="DEAL_FEASIBLE",
        no_deal_possible=False,
    )
    record = make_decision(card)
    tampered = copy.deepcopy(record)
    tampered["no_deal_possible"] = True
    tampered["witness_digest"] = digest_obj(witness_digest_material(tampered))
    raises_code("PAVE_NO_DEAL", validate_decision_record, tampered, card)


def test_negative_duplicate_decision_id_in_book():
    book = PaveBook("PAVE-BOOK-DUP-DEC")
    card = make_card(book=book)
    book.append_card(card)
    record = make_decision(card, decision_id="DR-TEST-001", book=book)
    book.append_decision(record, card)
    raises_code("PAVE_SCHEMA_INVALID", book.append_decision, record, card)
    raises_code("PAVE_SCHEMA_INVALID", make_decision, card, decision_id="DR-TEST-001", book=book)
