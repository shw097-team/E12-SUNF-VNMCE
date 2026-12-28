"""Tests for E12 decode supply candidates, 4+1 gate wiring, and ACC-0 boundary.

All tests are deterministic, local, TEST_ENV_ONLY, no network, no UAC.
"""

from __future__ import annotations

import copy
import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from swngenie import e12, gate  # noqa: E402


@pytest.fixture(scope="module")
def real_results():
    return [e12.run_candidate(spec) for spec in e12.CANDIDATE_SPECS]


@pytest.fixture(scope="module")
def result_by_id(real_results):
    return {r["candidate_id"]: r for r in real_results}


@pytest.fixture(scope="module")
def valid_contract():
    return e12.materialize_contract(e12.CANDIDATE_SPECS[0])


@pytest.fixture(scope="module")
def valid_case(result_by_id):
    return copy.deepcopy(
        result_by_id["CAND-E12-DELEGATION-DECAY-001"]["case"]
    )


def _codes(audit: dict) -> set[str]:
    return set(audit.get("fail_codes") or [])


# ---------------------------------------------------------------------------
# Real candidates: all 5 complete real 4+1 and final PASS
# ---------------------------------------------------------------------------


def test_real_candidates_complete_four_plus_one(real_results):
    assert len(real_results) >= 5
    for r in real_results:
        assert r["contract_validation"]["ok"] is True
        assert r["contract_validation"]["contract_four_complete"] is True
        assert r["four_gates_ok"] is True
        assert r["gate_by_layer"] == {
            "G1": "PASS",
            "G2": "PASS",
            "G3": "PASS",
            "G4": "PASS",
        }
        assert r["plus1_status"] == "PASS"
        assert r["final_verdict"] == "FINAL_PASS"
        assert r["final_audit"]["status"] == "PASS"
        assert r["final_audit"]["fail_codes"] == []
        # Re-run the frozen Gen0 validator independently on the final case.
        fresh = gate.audit_gate_case(r["case"])
        assert fresh["status"] == "PASS"
        assert fresh["fail_codes"] == []
        # +1 experiment receipt and independent acceptance exist.
        exp = r["experiment_receipt"]
        assert exp["executed"] is True
        assert exp["result"] == "PASS"
        assert exp["falsification_condition_met"] is False
        acc = r["case"]["plus1"]["independent_acceptance"]
        assert acc["acceptor_id"] == gate.ACCEPTOR_ID
        assert acc["acceptor_id"] != e12.MAKER_ID
        assert acc["acceptor_id"] != gate.DET_CHECKER_ID
        assert acc["decision"] == "PASS"
        # Claim ceiling is explicitly downgraded to DESIGN_ONLY after G4 no-anchor.
        assert r["case"]["candidate"]["declared_claim_ceiling"] == "DESIGN_ONLY"


def test_all_candidates_are_different_mechanisms(real_results):
    mechanisms = [r["mechanism"] for r in real_results]
    assert len(set(mechanisms)) >= 5
    assert {
        "delegation_decay",
        "permit_interception",
        "effect_reconciliation",
        "evolution_eligibility",
        "swndf_reuse_entry",
    }.issubset(set(mechanisms))


# ---------------------------------------------------------------------------
# E12 unit contract: four pieces complete, missing rejected/supplemented
# ---------------------------------------------------------------------------


def test_contract_four_pieces_missing_rejected_and_supplemented(valid_contract):
    for piece in e12.CONTRACT_PIECES:
        broken = copy.deepcopy(valid_contract)
        removed = broken.pop(piece)
        res = e12.validate_unit_contract(broken)
        assert res["ok"] is False
        assert res["code"] == "E12_CONTRACT_PIECE_MISSING"
        assert res["missing"] == [piece]
        # Supplement the missing piece -> accepted again.
        broken[piece] = removed
        assert e12.validate_unit_contract(broken)["ok"] is True


def test_contract_empty_statement_rejected(valid_contract):
    broken = copy.deepcopy(valid_contract)
    broken["intent"]["statement"] = "   "
    res = e12.validate_unit_contract(broken)
    assert res["ok"] is False
    assert res["code"] == "E12_CONTRACT_PIECE_EMPTY"


# ---------------------------------------------------------------------------
# Source hash tamper detection and locator bounds
# ---------------------------------------------------------------------------


def test_source_hash_tamper_detected_in_contract(valid_contract):
    tampered = copy.deepcopy(valid_contract)
    tampered["acceptance"]["source_ref"]["sha256"] = "0" * 64
    res = e12.validate_unit_contract(tampered)
    assert res["ok"] is False
    assert res["code"] == "E12_SOURCE_HASH_MISMATCH"


def test_source_file_tamper_detected_against_declared_hash(tmp_path):
    p = tmp_path / "source.txt"
    p.write_text("line1\nline2\nline3\n", encoding="utf-8")
    digest = hashlib.sha256(p.read_bytes()).hexdigest()
    ref = {
        "source_file": str(p),
        "sha256": digest,
        "start_line": 1,
        "end_line": 2,
        "anchor_text": "line2",
    }
    assert e12.verify_source_locator(ref)["ok"] is True
    # Tamper the file after the declared hash was fixed.
    p.write_text("line1\nline2-changed\nline3\n", encoding="utf-8")
    res = e12.verify_source_locator(ref)
    assert res["ok"] is False
    assert res["code"] == "E12_SOURCE_HASH_MISMATCH"


def test_locator_out_of_range_rejected(valid_contract):
    for bad_start, bad_end in ((0, 2), (5, 4), (1, 10**9)):
        broken = copy.deepcopy(valid_contract)
        broken["scope"]["source_ref"]["start_line"] = bad_start
        broken["scope"]["source_ref"]["end_line"] = bad_end
        res = e12.validate_unit_contract(broken)
        assert res["ok"] is False
        assert res["code"] == "E12_LOCATOR_OUT_OF_RANGE"


def test_anchor_text_not_in_range_rejected(valid_contract):
    broken = copy.deepcopy(valid_contract)
    broken["budget"]["source_ref"]["anchor_text"] = "THIS_TEXT_IS_NOT_IN_THE_REAL_SOURCE"
    res = e12.validate_unit_contract(broken)
    assert res["ok"] is False
    assert res["code"] == "E12_ANCHOR_TEXT_NOT_IN_RANGE"


# ---------------------------------------------------------------------------
# 4/4 not all pass cannot enter +1; 4/4 direct FINAL_PASS rejected
# ---------------------------------------------------------------------------


def test_four_of_four_direct_final_pass_rejected(valid_case):
    # Pre-plus1 case: 4/4 PASS but +1 NOT_RUN.
    pre_case = e12.build_gate_case(e12.CANDIDATE_SPECS[0])
    assert pre_case["plus1"]["status"] == "NOT_RUN"
    pre_case["verdict"] = {
        "decision": "FINAL_PASS",
        "is_final": True,
        "four_gates_all_pass": True,
        "plus1_executed": True,
        "plus1_accepted": True,
        "claim_ceiling": "A_EXPERIMENT_VERIFIED_SYNTHETIC",
        "reason_codes": ["FOUR_PLUS_ONE_FINAL_PASS"],
    }
    audit = gate.audit_gate_case(pre_case)
    assert audit["status"] == "FAIL"
    assert "FOUR_OF_FOUR_NOT_FINAL_PASS" in _codes(audit)
    assert "PLUS1_NOT_RUN" in _codes(audit)


def test_g4_not_pass_cannot_enter_plus1(valid_case):
    broken = copy.deepcopy(valid_case)
    broken["layers"]["G4"]["checks"]["window_enforced"] = False
    broken["layers"]["G4"]["status"] = "FAIL"
    # Declare eligibility/plus1/verdict as if it tried to pass +1 anyway.
    broken["plus1"]["eligibility"]["G4"] = "FAIL"
    broken["plus1"]["eligibility"]["four_gates_all_pass"] = False
    broken["plus1"]["eligibility"]["eligible"] = False
    broken["plus1"]["status"] = "PASS"
    broken["plus1"]["experiment"]["executed"] = True
    broken["plus1"]["experiment"]["result"] = "PASS"
    broken["plus1"]["experiment"]["falsification_condition_met"] = False
    broken["plus1"]["independent_acceptance"]["decision"] = "PASS"
    broken["verdict"] = {
        "decision": "FINAL_PASS",
        "is_final": True,
        "four_gates_all_pass": False,
        "plus1_executed": True,
        "plus1_accepted": True,
        "claim_ceiling": "A_EXPERIMENT_VERIFIED_SYNTHETIC",
        "reason_codes": ["FOUR_PLUS_ONE_FINAL_PASS"],
    }
    audit = gate.audit_gate_case(broken)
    assert audit["status"] == "FAIL"
    assert "G4_OUT_OF_WINDOW_SOURCE" in _codes(audit)
    assert "FOUR_GATES_NOT_ALL_PASS" in _codes(audit)
    assert "FOUR_OF_FOUR_NOT_FINAL_PASS" in _codes(audit)


def test_pipeline_blocks_plus1_when_four_gates_fail(monkeypatch):
    orig_build = e12.build_gate_case

    def broken_build(spec):
        c = orig_build(spec)
        c["layers"]["G3"]["status"] = "FAIL"
        return c

    monkeypatch.setattr(e12, "build_gate_case", broken_build)
    r = e12.run_candidate(e12.CANDIDATE_SPECS[0])
    assert r["four_gates_ok"] is False
    assert r["plus1_run"] is None
    assert r["plus1_status"] == "BLOCKED_BY_FOUR_GATES"
    assert r["final_verdict"] != "FINAL_PASS"
    assert r["final_verdict"] == "FINAL_FAIL"


# ---------------------------------------------------------------------------
# +1 self acceptance refused
# ---------------------------------------------------------------------------


def test_plus1_self_acceptance_refused_by_gate_runner():
    def exp():
        return {
            "executed": True,
            "result": "PASS",
            "falsification_condition_met": False,
        }

    r_maker = gate.run_plus1_experiment(
        "CAND-E12-SELF-ACC-001",
        maker_id="MAKER-X",
        checker_ids=["CHK-X"],
        experiment_fn=exp,
        acceptor_id="MAKER-X",
    )
    assert r_maker["status"] == "FAIL"
    assert r_maker["role_separation_violation"] is True
    assert "PLUS1_SELF_ACCEPT" in r_maker["fail_codes"]

    r_checker = gate.run_plus1_experiment(
        "CAND-E12-SELF-ACC-001",
        maker_id="MAKER-X",
        checker_ids=["CHK-X"],
        experiment_fn=exp,
        acceptor_id="CHK-X",
    )
    assert r_checker["status"] == "FAIL"
    assert r_checker["role_separation_violation"] is True
    assert "PLUS1_SELF_ACCEPT" in r_checker["fail_codes"]


def test_plus1_self_acceptance_refused_by_case_audit(valid_case):
    # Maker as acceptor -> PLUS1_SELF_ACCEPT.
    broken = copy.deepcopy(valid_case)
    broken["plus1"]["independent_acceptance"]["acceptor_id"] = broken["candidate"][
        "checker_signature"
    ]["author_id"]
    audit = gate.audit_gate_case(broken)
    assert audit["status"] == "FAIL"
    assert "PLUS1_SELF_ACCEPT" in _codes(audit)

    # Checker as acceptor -> role separation violation.
    broken2 = copy.deepcopy(valid_case)
    broken2["plus1"]["independent_acceptance"]["acceptor_id"] = broken2["candidate"][
        "checker_signature"
    ]["checker_id"]
    audit2 = gate.audit_gate_case(broken2)
    assert audit2["status"] == "FAIL"
    assert "ROLE_SEPARATION_VIOLATION" in _codes(audit2)


def test_plus1_fail_requires_rca_and_full_4plus1_rerun():
    spec = e12.CANDIDATE_SPECS[0]
    case = e12.build_gate_case(spec)
    pre = gate.audit_gate_case(case)
    assert e12._four_gate_audit_passed(pre) is True
    fake_plus1 = {
        "status": "FAIL",
        "experiment": {
            "executed": True,
            "result": "FAIL",
            "falsification_condition_met": True,
        },
        "rca": {
            "failure_attribution": "IMPLEMENTATION",
            "root_cause": "deterministic experiment check failed",
            "repair_plan_ref": "REPAIR-E12-TEST-001",
            "calibration_feedback_ref": "CAL-FEEDBACK-E12-TEST-001",
            "known_bad_entry_ref": "KB-E12-TEST-FAIL",
            "reentry_version": "1.0.1",
        },
    }
    failed_case = e12._assemble_final_case(
        case,
        spec,
        fake_plus1,
        {"receipt_id": "EXP-RCPT-E12-TEST-001"},
        version="1.0.1",
        reentry_count=1,
        prior_failure_codes=["PLUS1_FAILED_RCA"],
        rca_ref="RCA-E12-TEST-001",
    )
    assert failed_case["plus1"]["status"] == "FAIL"
    rca = failed_case["plus1"]["rca"]
    assert rca["required"] is True
    assert rca["performed"] is True
    assert rca["failure_attribution"] == "IMPLEMENTATION"
    assert rca["full_rerun_required"] is True
    assert rca["reentry_version"] == "1.0.1"
    assert failed_case["verdict"]["decision"] == "FINAL_FAIL"
    assert failed_case["candidate"]["version_chain"]["reentry_count"] == 1
    assert failed_case["candidate"]["version_chain"]["prior_failure_codes"] == [
        "PLUS1_FAILED_RCA"
    ]
    assert failed_case["candidate"]["version_chain"]["rca_ref"] == "RCA-E12-TEST-001"
    audit = gate.audit_gate_case(failed_case)
    assert audit["status"] == "FAIL"
    assert "PLUS1_NOT_PASSED" in _codes(audit)
    assert "PLUS1_FAILED_RCA" not in _codes(audit)


# ---------------------------------------------------------------------------
# ACC-0 register-only: no interception, ACC-1 start hard refused
# ---------------------------------------------------------------------------


def test_acc0_register_does_not_intercept_but_acc1_start_hard_refused(real_results):
    entries = []
    for r in real_results:
        entries.append(
            e12.build_acc0_entry(r, gate_case_sha256=hashlib.sha256(r["candidate_id"].encode()).hexdigest())
        )
    acc0 = e12.register_acc0(entries)
    assert acc0["interception"] == "off"
    assert acc0["interception_enabled"] is False
    assert acc0["blocks_candidate_flow"] is False
    assert acc0["registration_mode"] == "REGISTER_ONLY"
    assert acc0["acc1_started"] is False
    assert acc0["acc2_started"] is False
    assert acc0["blocked_acc1"] is True
    assert acc0["blocked_acc2"] is True
    assert acc0["receipt_completeness"] == 1.0
    assert acc0["contract_four_complete"] is True
    assert acc0["entry_count"] == len(real_results)
    assert e12.acc0_interception_state()["interception"] == "off"

    # ACC-0 registers an incomplete item without blocking anything.
    partial = e12.register_acc0(
        [
            {
                "candidate_id": "CAND-E12-PARTIAL-001",
                "contract_four_complete": False,
                "receipt_completeness": 0.6,
                "gate_by_layer": {"G1": "UNKNOWN", "G2": "UNKNOWN", "G3": "UNKNOWN", "G4": "UNKNOWN"},
                "plus1": {"status": "NOT_RUN"},
                "final_verdict": "NOT_FINAL",
            }
        ]
    )
    assert partial["interception"] == "off"
    assert partial["blocks_candidate_flow"] is False
    assert partial["receipt_completeness"] == pytest.approx(0.6)

    # Starting ACC-1 or ACC-2 is hard-refused and never flips state.
    r1 = e12.attempt_acc1_start(acc0, {"candidate_id": "CAND-E12-PARTIAL-001"})
    assert r1["ok"] is False
    assert r1["code"] == "E12_ACC1_START_FORBIDDEN"
    assert r1["acc1_started"] is False
    assert r1["blocked_acc1"] is True
    assert r1["retryable"] is False
    r2 = e12.attempt_acc2_start(acc0, {"candidate_id": "CAND-E12-PARTIAL-001"})
    assert r2["code"] == "E12_ACC2_START_FORBIDDEN"
    assert acc0["acc1_started"] is False and acc0["acc2_started"] is False


# ---------------------------------------------------------------------------
# Philosophy/religion cannot be engineering evidence
# ---------------------------------------------------------------------------


def test_philosophy_religion_as_engineering_evidence_refused(valid_case):
    assert e12.validate_philosophy_isolation(valid_case["layers"]["G4"])["ok"] is True

    broken = copy.deepcopy(valid_case)
    broken["layers"]["G4"]["mechanisms"][0]["support_source_ids"] = [
        "PHIL-DAO-DEJING-ONTOLOGY"
    ]
    res = e12.validate_philosophy_isolation(broken["layers"]["G4"])
    assert res["ok"] is False
    assert res["code"] == "E12_PHILOSOPHY_AS_ENGINEERING"
    audit = gate.audit_gate_case(broken)
    assert audit["status"] == "FAIL"
    assert "G4_PHILO_RELIGION_MISUSED" in _codes(audit)

    broken2 = copy.deepcopy(valid_case)
    broken2["layers"]["G4"]["philosophy_religion_register"][0][
        "engineering_weight"
    ] = 1
    res2 = e12.validate_philosophy_isolation(broken2["layers"]["G4"])
    assert res2["ok"] is False
    assert res2["code"] == "E12_PHILOSOPHY_AS_ENGINEERING"
    audit2 = gate.audit_gate_case(broken2)
    assert "G4_PHILO_RELIGION_MISUSED" in _codes(audit2)


# ---------------------------------------------------------------------------
# No-anchor must be downgraded and declared
# ---------------------------------------------------------------------------


def test_no_anchor_not_downgraded_refused(valid_case):
    mechs = valid_case["layers"]["G4"]["mechanisms"]
    assert e12.validate_no_anchor_declaration(valid_case["candidate"], mechs)["ok"] is True

    broken = copy.deepcopy(valid_case)
    broken["layers"]["G4"]["mechanisms"][0]["downgrade"]["applied"] = False
    res = e12.validate_no_anchor_declaration(
        broken["candidate"], broken["layers"]["G4"]["mechanisms"]
    )
    assert res["ok"] is False
    assert res["code"] == "E12_NO_ANCHOR_NOT_DOWNGRADED"
    audit = gate.audit_gate_case(broken)
    assert audit["status"] == "FAIL"
    assert "G4_NO_ANCHOR_DOWNGRADE" in _codes(audit)

    broken2 = copy.deepcopy(valid_case)
    broken2["candidate"]["known_no_anchor_declaration"] = {
        "present": False,
        "declarations": [],
    }
    res2 = e12.validate_no_anchor_declaration(
        broken2["candidate"], broken2["layers"]["G4"]["mechanisms"]
    )
    assert res2["ok"] is False
    assert res2["code"] == "E12_NO_ANCHOR_NOT_DOWNGRADED"
    audit2 = gate.audit_gate_case(broken2)
    assert "G4_NO_ANCHOR_DOWNGRADE" in _codes(audit2)


# ---------------------------------------------------------------------------
# Native subagent checker is advisory only, cannot sole release
# ---------------------------------------------------------------------------


def test_native_subagent_checker_uncalibrated_cannot_sole_release(valid_case):
    cal = json.loads(
        (ROOT / "evidence" / "gate-real" / "calibration" / "calibration.json").read_text(
            encoding="utf-8"
        )
    )
    native = cal["native_subagent_checker"]
    assert native["checker_id"] == gate.NATIVE_BOUNDED_CHECKER_ID
    assert native["status"] == "SAME_MODEL_BOUNDED_UNCALIBRATED_ADVISORY_ONLY"
    assert native["calibrated"] is False
    assert native["sole_release_allowed"] is False

    broken = copy.deepcopy(valid_case)
    sig = broken["candidate"]["checker_signature"]
    sig["checker_id"] = gate.NATIVE_BOUNDED_CHECKER_ID
    sig["checker_model_family"] = gate.NATIVE_BOUNDED_FAMILY
    sig["calibrated"] = False
    broken["layers"]["G1"]["checker"]["checker_id"] = gate.NATIVE_BOUNDED_CHECKER_ID
    broken["layers"]["G1"]["checker"]["model_family"] = gate.NATIVE_BOUNDED_FAMILY
    broken["layers"]["G1"]["checker"]["calibrated"] = False
    audit = gate.audit_gate_case(broken)
    assert audit["status"] == "FAIL"
    assert "GATE_UNCALIBRATED_CHECKER" in _codes(audit)


# ---------------------------------------------------------------------------
# G4 raw hashes, cost funnel, and token meter honesty
# ---------------------------------------------------------------------------


def test_g4_raw_hash_receipts_verified():
    v = e12.verify_g4_receipts()
    assert v["ok"] is True
    assert v["raw_verified"] == 11
    assert v["raw_total"] == 11
    assert v["live_network_used"] is False
    summary = e12.g4_receipt_summary()
    assert summary["receipts_sha256"] == v["receipts_sha256"]
    assert summary["phi_religion_engineering_misuse"] == 0
    assert len(summary["included_sources"]) >= 5
    for s in summary["included_sources"]:
        assert s["raw_hash_verified"] is True
        assert len(s["raw_sha256"]) == 64


def test_cost_funnel_within_quota_and_token_meter_unknown(real_results):
    funnel = e12.build_aggregate_cost_funnel(real_results)
    assert funnel["within_track_2_quota"] is True
    assert funnel["total_cost_units"] <= funnel["track_2_quota_units"]
    assert funnel["token_meter"] == "UNKNOWN"
    assert set(funnel["layer_breakdown"].keys()) == {"G1", "G2", "G3", "G4", "+1"}
    for layer in ("G1", "G2", "G3", "G4", "+1"):
        item = funnel["layer_breakdown"][layer]
        assert item["in"] >= 1
        assert item["cost_units"] > 0
        assert item["kill_rate"] == pytest.approx(item["killed"] / item["in"])


def test_receipt_completeness_is_one_for_real_candidates(real_results):
    for r in real_results:
        comp = e12.compute_receipt_completeness(r)
        assert comp["expected"] == 5
        assert comp["present"] == 5
        assert comp["receipt_completeness"] == 1.0
        assert all(comp["components"].values())
