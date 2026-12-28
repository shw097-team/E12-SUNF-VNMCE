"""LAFE thin-core tests (stdlib + pytest tmp_path only).

Covers: seat roster/role limits, resident/self-hosted budget, quota reserve
lock, trial off-peak, daily trial borrowing + repayment, typed 429s and the
request-count breaker, MeasureFour extra-key refusal, and promotion/retirement
gates returning UNKNOWN instead of PASS when evidence is insufficient.
"""

from __future__ import annotations

import copy
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from swngenie import lafe  # noqa: E402
from swngenie.lafe import (  # noqa: E402
    LafeRefusal,
    MeasureFour,
    QuotaLedger,
    Seat,
    SeatRegistry,
    promotion_gate,
    resident_budget,
    retirement_gate,
)

ENVELOPE_KEYS = {"code", "phase", "subject_ref", "reason", "evidence_ref", "retryable"}


def assert_typed(exc: LafeRefusal, code: str) -> dict:
    assert exc.code == code
    env = exc.envelope()
    assert set(env.keys()) == ENVELOPE_KEYS
    assert isinstance(env["code"], str) and env["code"]
    assert isinstance(env["phase"], str)
    assert isinstance(env["subject_ref"], str)
    assert isinstance(env["reason"], str)
    assert isinstance(env["evidence_ref"], str)
    assert isinstance(env["retryable"], bool)
    return env


def make_records(
    n: int,
    *,
    car: float = 1.05,
    minutes: float = 10.0,
    intercepts: int = 0,
    wall_hits: int = 0,
) -> list[dict]:
    records: list[dict] = []
    for idx in range(n):
        records.append(
            {
                "CAR": car,
                "spawn_load_fee": 0.25,
                "checker_handling_minutes": minutes,
                "wall_hits": wall_hits,
                "intercepted_real_defects": 1 if idx < intercepts else 0,
            }
        )
    return records


def gen_summary(n: int = 20, car: float = 1.2, intercepts: int = 2, median: float = 10.0) -> dict:
    return {
        "n": n,
        "CAR": car,
        "intercepted_real_defects": intercepts,
        "checker_handling_minutes_median": median,
    }


# ---------------------------------------------------------------------------
# SeatRegistry / resident budget
# ---------------------------------------------------------------------------


def test_seat_registry_defaults_caps_and_roles():
    reg = SeatRegistry()
    seats = reg.list_seats()
    assert [s["seat_id"] for s in seats] == ["SEAT-1", "SEAT-2", "SEAT-3"]

    seat1 = reg.get("SEAT-1")
    assert "Codex+AES" in seat1.label
    assert seat1.resident == 1
    assert seat1.activation == "RESIDENT"
    assert seat1.paper_only is False
    assert seat1.on_demand is False

    seat2 = reg.get(2)
    assert seat2.seat_id == "SEAT-2"
    assert seat2.resident == 0
    assert seat2.activation == "ON_DEMAND"
    assert seat2.on_demand is True
    assert seat2.allowed_roles == ("CHECKER", "RCA", "TAKEOVER")

    seat3 = reg.get("SEAT-3")
    assert seat3.resident == 0
    assert seat3.paper_only is True
    assert seat3.activation == "PAPER_ONLY"
    assert "OpenCode" in seat3.label and "DSH" in seat3.label

    # LAFE resident <= 1, total resident <= 4, phase-1 plan = 3, self-hosted = 0.
    assert reg.lafe_resident == 1
    assert reg.total_resident == 1
    assert reg.self_hosted_services == 0
    assert lafe.LAFE_RESIDENT_CAP == 1
    assert lafe.TOTAL_RESIDENT_CAP == 4
    assert lafe.PHASE1_PLAN == 3
    assert lafe.SELF_HOSTED_SERVICES_CAP == 0

    budget = resident_budget()
    assert budget["lafe_resident"] == 1
    assert budget["lafe_resident_cap"] == 1
    assert budget["lafe_resident_ok"] is True
    assert budget["total_resident_cap"] == 4
    assert budget["total_resident_ok"] is True
    assert budget["phase1_plan"] == 3
    assert budget["self_hosted_services"] == 0
    assert budget["self_hosted_services_cap"] == 0
    assert budget["self_hosted_services_ok"] is True
    assert budget["ok"] is True
    assert budget["within_budget"] is True
    assert budget["violations"] == []
    assert budget["claim_ceiling"] == "TEST_ENV_ONLY"
    assert reg.resident_budget() == budget

    # Over-budget probes are reported (never silently ok).
    over_total = resident_budget(other_resident=4)
    assert over_total["ok"] is False
    assert over_total["within_budget"] is False
    assert "LAFE_TOTAL_RESIDENT_CAP_EXCEEDED" in over_total["violations"]
    over_self = resident_budget(self_hosted_services=1)
    assert over_self["ok"] is False
    assert "LAFE_SELF_HOSTED_FORBIDDEN" in over_self["violations"]

    # Registry construction rejects exceeding total resident cap or self-hosted.
    with pytest.raises(LafeRefusal) as ei:
        SeatRegistry(other_resident=4)
    assert_typed(ei.value, "LAFE_TOTAL_RESIDENT_CAP_EXCEEDED")
    with pytest.raises(LafeRefusal) as ei:
        SeatRegistry(self_hosted_services=1)
    assert_typed(ei.value, "LAFE_SELF_HOSTED_FORBIDDEN")
    with pytest.raises(LafeRefusal) as ei:
        reg.register_self_hosted_service("local-dashboard")
    assert_typed(ei.value, "LAFE_SELF_HOSTED_FORBIDDEN")
    assert reg.self_hosted_services == 0

    snapshot = reg.snapshot()
    assert snapshot["claim_ceiling"] == "TEST_ENV_ONLY"
    assert snapshot["lafe_resident"] == 1
    assert snapshot["total_resident_cap"] == 4
    assert snapshot["phase1_plan"] == 3
    assert snapshot["self_hosted_services"] == 0
    assert snapshot["schema"] == lafe.SCHEMA_SEAT_REGISTRY


def test_second_seat_role_overreach_and_paper_third_seat_refused():
    reg = SeatRegistry()

    # Second seat is strictly checker / RCA / takeover.
    for allowed in ("CHECKER", "RCA", "TAKEOVER", "接手"):
        auth = reg.authorize_dispatch("SEAT-2", allowed)
        assert auth["authorized"] is True
        assert auth["seat_id"] == "SEAT-2"
        assert auth["resident"] == 0
        assert auth["on_demand"] is True
        assert auth["real_token"] is False
        assert auth["claim_ceiling"] == "TEST_ENV_ONLY"
    assert reg.authorize_dispatch("SEAT-2", "接手")["role"] == "TAKEOVER"

    for forbidden_role in ("MAKER", "IMPLEMENT", "BUILD", "ORCHESTRATOR", "PLANNER", "施工"):
        with pytest.raises(LafeRefusal) as ei:
            reg.authorize_dispatch("SEAT-2", forbidden_role)
        env = assert_typed(ei.value, "LAFE_SEAT_ROLE_FORBIDDEN")
        assert env["phase"] == "DISPATCH"
        assert ei.value.http_status == 403
        assert reg.is_dispatchable("SEAT-2", forbidden_role) is False

    # Unknown role also fails closed.
    with pytest.raises(LafeRefusal) as ei:
        reg.authorize_dispatch("SEAT-2", "root-shell")
    assert_typed(ei.value, "LAFE_SEAT_ROLE_FORBIDDEN")

    # Third seat is paper-only: cannot be dispatched at all.
    for role in ("BACKUP", "RESEARCH", "AMBP"):
        with pytest.raises(LafeRefusal) as ei:
            reg.authorize_dispatch("SEAT-3", role)
        assert_typed(ei.value, "LAFE_SEAT_PAPER_ONLY")
        assert ei.value.http_status == 403

    # First seat is the resident executor.
    assert reg.authorize_dispatch("SEAT-1", "MAKER")["resident"] == 1

    # Registering another resident seat exceeds LAFE resident cap (<=1) and rolls back.
    extra_resident = Seat(
        seat_id="SEAT-X",
        label="Extra",
        harness="Extra",
        activation="RESIDENT",
        resident=1,
        allowed_roles=("MAKER",),
    )
    with pytest.raises(LafeRefusal) as ei:
        reg.register_seat(extra_resident)
    assert_typed(ei.value, "LAFE_RESIDENT_CAP_EXCEEDED")
    with pytest.raises(LafeRefusal) as ei:
        reg.get("SEAT-X")
    assert_typed(ei.value, "LAFE_SEAT_UNKNOWN")
    assert len(reg.seats) == 3

    # Registering an on-demand seat with maker-like role is refused.
    overreach = Seat(
        seat_id="SEAT-Y",
        label="OnDemandMaker",
        harness="X",
        activation="ON_DEMAND",
        resident=0,
        allowed_roles=("MAKER",),
        on_demand=True,
    )
    with pytest.raises(LafeRefusal) as ei:
        reg.register_seat(overreach)
    assert_typed(ei.value, "LAFE_SEAT_ROLE_FORBIDDEN")


# ---------------------------------------------------------------------------
# QuotaLedger
# ---------------------------------------------------------------------------


def test_quota_weekly_pool_split_reserve_lock_and_typed_429():
    ledger = QuotaLedger()
    assert lafe.WEEKLY_POOL == {"daily": 55, "checker": 20, "trial": 15, "reserve": 10}
    assert sum(lafe.WEEKLY_POOL.values()) == 100
    assert ledger.allocations == {"daily": 55.0, "checker": 20.0, "trial": 15.0, "reserve": 10.0}
    assert ledger.remaining() == {"daily": 55.0, "checker": 20.0, "trial": 15.0, "reserve": 10.0}
    assert ledger.pools["reserve"]["locked"] is True
    assert ledger.reserve_untouched is True

    # Reserve (10) is hard-locked: spending or borrowing it is refused.
    with pytest.raises(LafeRefusal) as ei:
        ledger.charge("reserve", 1)
    env = assert_typed(ei.value, "LAFE_RESERVE_UNTOUCHABLE")
    assert env["phase"] == "QUOTA"
    assert ei.value.http_status == 403
    assert ei.value.retryable is False
    assert ledger.remaining() == {"daily": 55.0, "checker": 20.0, "trial": 15.0, "reserve": 10.0}
    assert ledger.reserve_untouched is True
    assert ledger.entries == []

    # Even an over-large off-peak daily draw cannot dip into reserve; it is a 429.
    with pytest.raises(LafeRefusal) as ei:
        ledger.charge("daily", 80, off_peak=True)
    env = assert_typed(ei.value, "LAFE_QUOTA_EXCEEDED_429")
    assert ei.value.http_status == 429
    assert ei.value.status_code == 429
    assert ei.value.status == 429
    assert ei.value.retryable is False
    assert ei.value.resets_at == "WEEK_WINDOW_RESET"
    assert env["phase"] == "QUOTA"
    assert ei.value.to_dict()["http_status"] == 429
    assert ledger.reserve_untouched is True
    assert ledger.remaining()["reserve"] == 10.0
    assert ledger.remaining()["daily"] == 55.0
    assert ledger.remaining()["trial"] == 15.0
    assert ledger.entries == []
    assert ledger.debt_outstanding == 0.0

    # Checker pool overrun is also a typed 429 with no partial mutation.
    ledger.charge("checker", 15)
    with pytest.raises(LafeRefusal) as ei:
        ledger.charge("checker", 6)
    env = assert_typed(ei.value, "LAFE_QUOTA_EXCEEDED_429")
    assert env["subject_ref"] == "checker"
    assert ei.value.http_status == 429
    assert ledger.remaining()["checker"] == 5.0
    assert len(ledger.entries) == 1
    assert ledger.pools["reserve"]["remaining"] == 10.0
    assert ledger.pools["reserve"]["spent"] == 0.0


def test_trial_off_peak_only_and_daily_borrows_trial_with_repayment():
    ledger = QuotaLedger()

    # Trial/RSI 15 is off-peak only.
    with pytest.raises(LafeRefusal) as ei:
        ledger.charge("trial", 5, off_peak=False)
    assert_typed(ei.value, "LAFE_TRIAL_OFF_PEAK_ONLY")
    assert ei.value.http_status == 403
    assert ei.value.retryable is True
    assert ledger.remaining()["trial"] == 15.0
    assert ledger.entries == []

    receipt = ledger.charge("trial", 5, off_peak=True)
    assert receipt["ok"] is True
    assert receipt["pool"] == "trial"
    assert receipt["off_peak"] is True
    assert ledger.remaining()["trial"] == 10.0
    assert ledger.pools["trial"]["spent"] == 5.0

    # Fresh ledger: daily 55, then a 5 shortfall during peak is refused
    # (trial borrowing is off-peak only) without touching trial.
    daily_ledger = QuotaLedger()
    daily_ledger.charge("daily", 55)
    assert daily_ledger.remaining()["daily"] == 0.0
    with pytest.raises(LafeRefusal) as ei:
        daily_ledger.charge("daily", 5, off_peak=False)
    assert_typed(ei.value, "LAFE_TRIAL_OFF_PEAK_ONLY")
    assert daily_ledger.remaining()["trial"] == 15.0
    assert daily_ledger.debt_outstanding == 0.0
    assert daily_ledger.borrow_events == []

    # Off-peak daily can borrow trial; the loan is booked as debt to repay.
    borrow = daily_ledger.charge("daily", 10, off_peak=True, workorder_id="WO-D1")
    assert borrow["borrowed_from_trial"] == 10.0
    assert borrow["debt_outstanding"] == 10.0
    assert daily_ledger.remaining()["daily"] == 0.0
    assert daily_ledger.remaining()["trial"] == 5.0
    assert daily_ledger.pools["trial"]["lent_out"] == 10.0
    assert daily_ledger.debt_outstanding == 10.0
    assert len(daily_ledger.borrow_events) == 1
    assert daily_ledger.borrow_events[0]["amount"] == 10.0
    assert daily_ledger.borrow_events[0]["off_peak"] is True
    assert daily_ledger.reserve_untouched is True

    # Exhausted trial cannot cover more: typed 429, reserve still untouched.
    with pytest.raises(LafeRefusal) as ei:
        daily_ledger.charge("daily", 5.0001, off_peak=True)
    assert_typed(ei.value, "LAFE_QUOTA_EXCEEDED_429")
    assert ei.value.http_status == 429
    assert daily_ledger.remaining()["reserve"] == 10.0
    assert daily_ledger.debt_outstanding == 10.0

    # Partial repayment is recorded; the remainder is settled from the next
    # weekly daily allocation.
    receipt_repay = daily_ledger.repay_trial(4, workorder_id="WO-D1")
    assert receipt_repay["repaid"] == 4.0
    assert receipt_repay["from_next_weekly_allocation"] == 4.0
    assert receipt_repay["debt_outstanding"] == 6.0
    assert receipt_repay["deferred_daily_repayment"] == 4.0
    assert daily_ledger.debt_outstanding == 6.0
    assert daily_ledger.remaining()["trial"] == 9.0
    assert len(daily_ledger.repayments) == 1
    assert daily_ledger.repayments[0]["source"] == "NEXT_WEEKLY_ALLOCATION"

    rolled = daily_ledger.rollover_week()
    assert rolled["repaid_from_deferred"] == 4.0
    assert rolled["repaid_from_daily_allocation"] == 6.0
    assert rolled["debt_outstanding"] == 0.0
    assert daily_ledger.debt_outstanding == 0.0
    assert daily_ledger.remaining()["daily"] == 45.0
    assert daily_ledger.remaining()["trial"] == 15.0
    assert daily_ledger.remaining()["checker"] == 20.0
    assert daily_ledger.remaining()["reserve"] == 10.0
    assert daily_ledger.reserve_untouched is True
    assert len(daily_ledger.repayments) == 2

    with pytest.raises(LafeRefusal) as ei:
        daily_ledger.repay_trial(1)
    assert_typed(ei.value, "LAFE_NO_TRIAL_DEBT")

    snap = daily_ledger.snapshot()
    assert snap["claim_ceiling"] == "TEST_ENV_ONLY"
    assert snap["reserve_locked"] is True
    assert snap["reserve_untouched"] is True
    assert snap["daily_to_trial_debt"] == 0.0
    assert snap["weekly_pool"]["reserve"] == 10


def test_request_count_circuit_breaker_typed_429():
    ledger = QuotaLedger(breaker_request_limit=3)
    for _ in range(3):
        assert ledger.charge("checker", 1, workorder_id="WO-B")["ok"] is True
    assert ledger.requests["WO-B"] == 3
    assert ledger.breaker_state("WO-B")["open"] is True
    checker_remaining_before = ledger.remaining()["checker"]
    entries_before = len(ledger.entries)

    with pytest.raises(LafeRefusal) as ei:
        ledger.charge("checker", 1, workorder_id="WO-B")
    env = assert_typed(ei.value, "LAFE_BREAKER_OPEN_429")
    assert env["phase"] == "QUOTA"
    assert env["subject_ref"] == "WO-B"
    assert ei.value.http_status == 429
    assert ei.value.status_code == 429
    assert ei.value.retryable is False
    assert ei.value.to_dict()["http_status"] == 429
    assert ledger.requests["WO-B"] == 3
    assert ledger.remaining()["checker"] == checker_remaining_before
    assert len(ledger.entries) == entries_before

    # Breaker is per workorder; a different workorder is still allowed.
    assert ledger.charge("checker", 1, workorder_id="WO-C")["ok"] is True
    assert ledger.requests["WO-C"] == 1

    # Explicit manual reset re-opens the workorder path.
    ledger.reset_breaker("WO-B")
    assert ledger.breaker_state("WO-B")["open"] is False
    assert ledger.charge("checker", 1, workorder_id="WO-B")["ok"] is True

    with pytest.raises(LafeRefusal) as ei:
        QuotaLedger(breaker_request_limit=0)
    assert_typed(ei.value, "LAFE_BREAKER_CONFIG_INVALID")


# ---------------------------------------------------------------------------
# MeasureFour
# ---------------------------------------------------------------------------


def test_measure_four_accepts_exact_four_and_refuses_extra_fields():
    assert MeasureFour.KEYS == (
        "CAR",
        "spawn_load_fee",
        "checker_handling_minutes",
        "wall_hits",
    )
    values = {
        "CAR": 1.05,
        "spawn_load_fee": 0.4,
        "checker_handling_minutes": 12,
        "wall_hits": 1,
    }
    measure = MeasureFour(values)
    assert measure.as_dict() == values
    assert set(measure.as_dict().keys()) == set(lafe.MEASURE_FOUR_KEYS)
    assert measure["CAR"] == 1.05
    assert MeasureFour.validate_mapping(values) == values

    # Returned dict is a copy (record is immutable).
    copy_out = measure.as_dict()
    copy_out["CAR"] = 999
    assert measure["CAR"] == 1.05

    # Extra field (e.g. SAF / COR / lambda / any fifth metric) is a typed refusal.
    for extra_key, extra_value in (("SAF", 0.1), ("COR", 0.2), ("lambda", 0.3), ("notes", "x")):
        payload = dict(values)
        payload[extra_key] = extra_value
        with pytest.raises(LafeRefusal) as ei:
            MeasureFour(payload)
        env = assert_typed(ei.value, "LAFE_MEASURE_FOUR_EXTRA_FIELD")
        assert env["phase"] == "MEASURE"
        assert extra_key in env["reason"]
        assert ei.value.http_status == 400
        assert extra_key in ei.value.details["extra_fields"]

    # Extra via kwargs is also refused.
    with pytest.raises(LafeRefusal) as ei:
        MeasureFour(CAR=1.0, spawn_load_fee=0.1, checker_handling_minutes=5, wall_hits=0, SAF=0.1)
    assert_typed(ei.value, "LAFE_MEASURE_FOUR_EXTRA_FIELD")

    # Missing / invalid values fail closed too.
    missing = dict(values)
    missing.pop("wall_hits")
    with pytest.raises(LafeRefusal) as ei:
        MeasureFour(missing)
    assert_typed(ei.value, "LAFE_MEASURE_FOUR_MISSING_FIELD")

    for bad in (
        {**values, "CAR": -1},
        {**values, "CAR": math.nan},
        {**values, "CAR": math.inf},
        {**values, "CAR": True},
        {**values, "wall_hits": 1.5},
        {**values, "checker_handling_minutes": "12"},
    ):
        with pytest.raises(LafeRefusal) as ei:
            MeasureFour(bad)
        assert_typed(ei.value, "LAFE_MEASURE_FOUR_VALUE_INVALID")


# ---------------------------------------------------------------------------
# Promotion / retirement gates
# ---------------------------------------------------------------------------


def test_promotion_gate_pass_only_when_all_four_conditions_met():
    # n>=20, intercepted real defects>=3, CAR<=1.15, median<=15 -> PASS.
    records = make_records(20, car=1.05, minutes=10.0, intercepts=3)
    result = promotion_gate(records)
    assert result["status"] == "PASS"
    assert result["decision"] == "PROMOTE"
    assert result["promote"] is True
    assert result["promotion_eligible"] is True
    assert result["unknown"] is False
    assert result["sample_sufficient"] is True
    assert result["n"] == 20
    assert result["car"] == 1.05
    assert result["checker_handling_minutes_median"] == 10.0
    assert result["intercepted_real_defects"] == 3.0
    assert result["missing"] == []
    assert result["unmet"] == []
    assert all(item["met"] for item in result["criteria"].values())
    assert result["claim_ceiling"] == "TEST_ENV_ONLY"

    # Inclusive boundaries (CAR==1.15, median==15) still pass.
    boundary = promotion_gate(make_records(20, car=1.15, minutes=15.0, intercepts=3))
    assert boundary["status"] == "PASS"
    assert boundary["promote"] is True

    # Summary-dict form is accepted as well.
    summary = promotion_gate(
        {
            "n": 24,
            "intercepted_real_defects": 4,
            "CAR": 1.10,
            "checker_handling_minutes_median": 12.5,
        }
    )
    assert summary["status"] == "PASS"
    assert summary["promote"] is True


def test_promotion_gate_unmet_or_insufficient_is_unknown_never_pass():
    # n<20: insufficient sample -> UNKNOWN, never PASS.
    short = promotion_gate(make_records(19, car=1.0, minutes=5.0, intercepts=3))
    assert short["status"] == "UNKNOWN"
    assert short["decision"] == "UNKNOWN"
    assert short["promote"] is False
    assert short["unknown"] is True
    assert short["sample_sufficient"] is False
    assert short["status"] != "PASS"
    assert short["unmet"]

    # n>=20 but only 2 intercepted real defects (<3) -> UNKNOWN.
    few_intercepts = promotion_gate(make_records(20, car=1.0, minutes=5.0, intercepts=2))
    assert few_intercepts["status"] == "UNKNOWN"
    assert few_intercepts["promote"] is False
    assert few_intercepts["unmet"]

    # n>=20, intercepts ok, but CAR>1.15 -> UNKNOWN.
    high_car = promotion_gate(make_records(20, car=1.16, minutes=5.0, intercepts=3))
    assert high_car["status"] == "UNKNOWN"
    assert high_car["promote"] is False
    assert high_car["unmet"]

    # n>=20, intercepts ok, CAR ok, but median handling >15 -> UNKNOWN.
    slow = promotion_gate(make_records(20, car=1.0, minutes=15.5, intercepts=3))
    assert slow["status"] == "UNKNOWN"
    assert slow["promote"] is False
    assert slow["unmet"]

    # MeasureFour records alone carry no interception evidence -> UNKNOWN.
    mf_only = [
        MeasureFour(CAR=1.0, spawn_load_fee=0.1, checker_handling_minutes=5, wall_hits=0)
        for _ in range(20)
    ]
    no_intercepts = promotion_gate(mf_only)
    assert no_intercepts["status"] == "UNKNOWN"
    assert no_intercepts["promote"] is False
    assert "intercepted_real_defects" in no_intercepts["missing"]

    # Empty / missing summary -> UNKNOWN, not crash/PASS.
    empty = promotion_gate({})
    assert empty["status"] == "UNKNOWN"
    assert empty["promote"] is False
    assert set(empty["missing"]) >= {"n", "CAR", "intercepted_real_defects"}


def test_retirement_gate_two_bad_generations_downgrade_irreversible_checker_kept():
    gens = [gen_summary(20, 1.20, 2), gen_summary(20, 1.25, 1)]
    result = retirement_gate(gens)
    assert result["status"] == "DOWNGRADE"
    assert result["decision"] == "SECOND_SEAT_TO_PAPER"
    assert result["downgrade"] is True
    assert result["downgrade_second_seat"] is True
    assert result["second_seat_to_paper"] is True
    assert result["second_seat_mode_after"] == "PAPER_ONLY"
    assert result["second_seat_resident_after"] == 0
    assert result["irreversible"] is True
    assert result["checker_retained"] is True
    assert result["checker_required_for_irreversible"] is True
    assert result["sample_sufficient"] is True
    assert result["unknown"] is False
    assert len(result["generations"]) == 2
    for gen in result["generations"]:
        assert gen["sample_sufficient"] is True
        assert gen["car_gt_1_15"] is True
        assert gen["intercept_lt_3_per_20"] is True
        assert gen["trigger"] is True
    assert result["generations"][0]["intercept_rate_per_20"] == 2.0
    assert result["generations"][1]["intercept_rate_per_20"] == 1.0

    # Records form also works (wrapped under "generations").
    records_form = retirement_gate(
        {
            "generations": [
                make_records(20, car=1.3, minutes=9.0, intercepts=1),
                make_records(20, car=1.4, minutes=9.0, intercepts=2),
            ]
        }
    )
    assert records_form["status"] == "DOWNGRADE"
    assert records_form["downgrade"] is True

    # Rate is normalized per 20: 5 intercepts in 40 workorders = 2.5/20 < 3/20.
    per20 = retirement_gate([gen_summary(40, 1.2, 5), gen_summary(40, 1.2, 5)])
    assert per20["status"] == "DOWNGRADE"
    assert per20["generations"][0]["intercept_rate_per_20"] == 2.5


def test_retirement_gate_insufficient_sample_is_unknown_and_not_downgraded():
    # One generation has only 19 samples -> UNKNOWN, no downgrade.
    short = retirement_gate([gen_summary(19, 1.5, 0), gen_summary(20, 1.5, 0)])
    assert short["status"] == "UNKNOWN"
    assert short["decision"] == "UNKNOWN"
    assert short["downgrade"] is False
    assert short["downgrade_second_seat"] is False
    assert short["second_seat_to_paper"] is False
    assert short["second_seat_mode_after"] == "UNCHANGED"
    assert short["irreversible"] is False
    assert short["sample_sufficient"] is False
    assert short["unknown"] is True
    assert short["status"] != "PASS"
    assert short["reasons"]
    assert short["checker_retained"] is True

    # Missing interception evidence -> UNKNOWN.
    missing_evidence = retirement_gate(
        [{"n": 20, "CAR": 1.5}, {"n": 20, "CAR": 1.5, "intercepted_real_defects": 0}]
    )
    assert missing_evidence["status"] == "UNKNOWN"
    assert missing_evidence["downgrade"] is False

    # Only one generation / malformed input -> UNKNOWN.
    one_gen = retirement_gate([gen_summary(20, 1.5, 0)])
    assert one_gen["status"] == "UNKNOWN"
    assert one_gen["downgrade"] is False
    none_gens = retirement_gate(None)
    assert none_gens["status"] == "UNKNOWN"
    assert none_gens["downgrade"] is False

    # Sufficient sample but trigger conditions not met -> KEEP (no downgrade).
    car_boundary = retirement_gate([gen_summary(20, 1.15, 0), gen_summary(20, 1.2, 0)])
    assert car_boundary["status"] == "KEEP"
    assert car_boundary["downgrade"] is False
    assert car_boundary["irreversible"] is False
    assert car_boundary["sample_sufficient"] is True
    intercept_ok = retirement_gate([gen_summary(20, 1.2, 3), gen_summary(20, 1.2, 3)])
    assert intercept_ok["status"] == "KEEP"
    assert intercept_ok["downgrade"] is False
    assert intercept_ok["generations"][0]["intercept_lt_3_per_20"] is False


def test_snapshots_are_isolated_and_claim_ceiling_is_test_env_only():
    ledger = QuotaLedger()
    ledger.charge("daily", 5, off_peak=True)
    snap = ledger.snapshot()
    snap_copy = copy.deepcopy(snap)
    snap["pools"]["daily"]["remaining"] = 999
    assert ledger.remaining()["daily"] == 50.0
    assert ledger.snapshot() == snap_copy
    assert lafe.SCHEMA_QUOTA_LEDGER == snap["schema"]
    assert lafe.SCHEMA_MEASURE_FOUR == "LAFE-MEASURE-FOUR/1"
    assert lafe.SCHEMA_PROMOTION_GATE == "LAFE-PROMOTION-GATE/1"
    assert lafe.SCHEMA_RETIREMENT_GATE == "LAFE-RETIREMENT-GATE/1"
    assert lafe.HTTP_TOO_MANY_REQUESTS == 429
