from __future__ import annotations

import re
from pathlib import Path

from maker.primitives import prefixed_sha256_file
from pilot.intents import PILOT_CASES
from pilot.run_pilot import evaluate_pilot


def test_pilot_has_ten_meaningful_distinct_intents():
    assert len(PILOT_CASES) == 10
    assert len({case["case_id"] for case in PILOT_CASES}) == 10
    assert len({case["title"] for case in PILOT_CASES}) == 10
    verbatims = [case["intent_input"]["owner_verbatim"] for case in PILOT_CASES]
    assert len(set(verbatims)) == 10
    assert all(re.search(r"[\u4e00-\u9fff]", text) for text in verbatims)
    assert len({case["intent_input"]["budget"]["unit_limit"] for case in PILOT_CASES}) >= 8

    scope_sets = set()
    criterion_sets = set()
    assumption_sets = set()
    for case in PILOT_CASES:
        intent = case["intent_input"]
        scope = intent["scope"]
        acceptance = intent["acceptance"]
        budget = intent["budget"]
        assumptions = intent["assumptions"]
        assert scope["in_scope"] and scope["out_of_scope"] and scope["input_refs"]
        assert scope["output_form"]
        assert acceptance["criteria"] and acceptance["denominator"]
        assert acceptance["mandatory_criteria_count"] >= 1
        assert budget["mode"] == "PILOT_FIXTURE_ONLY"
        assert budget["unit_limit"] > 0
        assert budget["owner_touch_limit"] == 1
        assert assumptions
        scope_sets.add(tuple(scope["in_scope"]))
        criterion_sets.add(tuple(acceptance["criteria"]))
        assumption_sets.add(tuple(item["text"] for item in assumptions))
    assert len(scope_sets) == 10
    assert len(criterion_sets) == 10
    assert len(assumption_sets) == 10


def test_pilot_metrics_labels_wilson_and_real_sbb_receipts(real_registry):
    results = evaluate_pilot(registry=real_registry)

    assert results["status"] == "PILOT_ONLY_NOT_CERTIFIED"
    assert results["evidence_scope"] == "PILOT_ONLY_NOT_CERTIFIED"
    assert results["pilot_only_not_certified"] is True
    assert results["claim_ceiling"] == "TEST_ENV_ONLY"
    assert results["host_authenticity_verified"] is False
    assert results["os_level_artificial_claim"] is False
    assert len(results["cases"]) == 10

    metrics = results["metrics"]
    grouping = metrics["first_attempt_grouping_success"]
    assert grouping["n"] == 10
    assert grouping["successes"] == 10
    assert grouping["failures"] == 0
    assert grouping["point_estimate"] == 1.0
    assert 0.0 < grouping["wilson_95_ci"]["lower"] < 1.0
    assert 0.99 < grouping["wilson_95_ci"]["upper"] <= 1.0
    assert grouping["label"] == "PILOT_ONLY_NOT_CERTIFIED"

    touches = metrics["owner_touches"]
    assert touches["total"] == 10
    assert touches["per_case_mean"] == 1.0
    assert touches["per_case_median"] == 1.0
    assert touches["per_case_min"] == 1
    assert touches["per_case_max"] == 1
    assert touches["follow_up_touches"] == 0
    assert touches["per_case_values"] == [1] * 10

    aes = metrics["aes_return_rate"]
    assert aes["n"] == 10
    assert aes["returned"] == 0
    assert aes["not_returned"] == 10
    assert aes["point_estimate"] == 0.0
    assert aes["wilson_95_ci"]["lower"] == 0.0
    assert 0.0 < aes["wilson_95_ci"]["upper"] < 1.0
    assert "NO_FORMAL_AES_SUBMISSION" in aes["measurement_scope"]

    formal = results["formal_assessment"]
    assert formal["n"] == 10
    assert formal["minimum_formal_sample_size"] == 20
    assert formal["n_lt_20"] is True
    assert formal["formal_promotion"] == "NOT_ELIGIBLE_N_LT_20"
    assert formal["formal_certification"] == "NOT_CERTIFIED"
    assert formal["formal_acceptance_rate"] == "UNKNOWN"
    assert formal["formal_acceptance_ge_80_percent"] == "UNKNOWN"
    assert formal["formal_80_percent_criterion"] == "UNKNOWN"

    admitted_by_source = {
        item["source_id"]: item
        for item in results["admitted_assets_with_real_hashes"]
    }
    assert len(admitted_by_source) == 5
    for item in admitted_by_source.values():
        assert item["sha256"] == prefixed_sha256_file(Path(item["locator"]))

    candidate_ids = set()
    for row in results["cases"]:
        assert row["first_attempt_success"] is True
        assert row["owner_touches"] == 1
        assert row["follow_ups"] == 0
        assert row["aes_returned"] is False
        assert row["intent_status"] == "CANDIDATE_ONLY"
        assert row["sbb_status"] == "CANDIDATE_ONLY"
        assert row["handoff_status"] == "HANDED_OFF"
        assert row["loss_count"] == 0
        assert row["authority_root_count"] == 1
        assert row["second_authority_root_created"] is False
        assert row["wrote_code"] is False
        candidate_ids.add(row["candidate_id"])

        receipt = row["sbb_reuse_receipt"]
        assert receipt["all_hashes_verified_against_current_files"] is True
        assert receipt["new_development_claimed"] is False
        assert receipt["component_count"] == 5
        assert receipt["truth_ref_count"] == 4
        assert receipt["receipt_digest"].startswith("sha256:")
        for source in receipt["reused_source_manifest"]:
            asset = admitted_by_source[source["source_id"]]
            assert source["sha256"] == asset["sha256"]
            assert source["sha256"] == prefixed_sha256_file(Path(source["locator"]))
        assert all(
            value in {item["sha256"] for item in admitted_by_source.values()}
            for value in row["reused_component_hashes"].values()
        )
        assert all(
            value in {item["sha256"] for item in admitted_by_source.values()}
            for value in row["truth_ref_hashes"].values()
        )
    assert len(candidate_ids) == 10
    assert all(item is not None for item in candidate_ids)
