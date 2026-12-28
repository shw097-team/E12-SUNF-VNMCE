"""Tests for IOEL thin core execution journal (TEST_ENV_ONLY)."""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from swngenie.common import DIGEST_RE, digest_obj  # noqa: E402
from swngenie.ioel import EXECUTION_STATES, ExecutionJournal, TypedRefusal  # noqa: E402

MISSION = "MISSION-IOEL-001"
WO = "WO-IOEL-001"
KEY = "IDEM-IOEL-0001"
REFUSAL_KEYS = {
    "code",
    "phase",
    "subject_ref",
    "reason",
    "evidence_ref",
    "retryable",
}


def new_journal(tmp_path: Path, name: str = "journal.sqlite") -> ExecutionJournal:
    return ExecutionJournal(tmp_path / name)


def assert_refusal(result: object, code: str) -> TypedRefusal:
    assert isinstance(result, TypedRefusal), f"expected TypedRefusal, got {result!r}"
    assert set(result.keys()) == REFUSAL_KEYS
    assert result["code"] == code, f"expected {code}, got {result['code']}: {result['reason']}"
    assert result["reason"]
    return result


def test_begin_complete_is_execution_state_only(tmp_path: Path) -> None:
    j = new_journal(tmp_path)
    rec = j.begin_attempt(MISSION, WO, KEY, cost_units=3, payload={"step": "prepare"})
    assert not isinstance(rec, TypedRefusal)
    assert rec["status"] == "STARTED"
    assert rec["status"] in EXECUTION_STATES
    assert rec["charged"] is True
    assert rec["charged_units"] == 3
    assert rec["mission_charged_units"] == 3
    assert rec["payload"] == {"step": "prepare"}
    # No ERC / completion / acceptance verdict field may live in the journal record.
    lowered = {k.lower() for k in rec}
    assert not any(
        token in key
        for key in lowered
        for token in ("erc", "verdict", "completion", "accept")
    ), lowered

    done = j.complete_attempt(KEY, "EXITED", payload={"exit_code": 0})
    assert not isinstance(done, TypedRefusal)
    assert done["status"] == "EXITED"
    assert done["outcome"] == "EXITED"
    assert done["charged_units"] == 3
    assert done["mission_charged_units"] == 3
    assert done["payload"] == {"exit_code": 0}
    assert done["execution_only"] is True
    assert done["claim_ceiling"] == "TEST_ENV_ONLY"
    j.close()


def test_same_idempotency_key_replay_never_double_charges(tmp_path: Path) -> None:
    j = new_journal(tmp_path)
    first = j.begin_attempt(MISSION, WO, KEY, cost_units=7)
    assert first["charged"] is True and first["charged_units"] == 7

    second = j.begin_attempt(MISSION, WO, KEY, cost_units=7, payload={"dup": True})
    assert not isinstance(second, TypedRefusal)
    assert second["replayed"] is True
    assert second["charged"] is False
    assert second["charged_units"] == 7
    assert second["mission_charged_units"] == 7
    # A same-key replay is read-only: a new payload argument does not rewrite it.
    assert second["payload"] is None

    replayed = j.replay(KEY)
    assert not isinstance(replayed, TypedRefusal)
    assert replayed["status"] == "STARTED"
    assert replayed["replayed"] is True
    assert replayed["charged"] is False
    assert replayed["charged_units"] == 7
    assert replayed["mission_charged_units"] == 7
    assert j.ledger_total(MISSION) == 7
    assert j.ledger_total() == 7

    events = j.events(KEY)
    assert [e["event_type"] for e in events] == ["ATTEMPT_STARTED"]

    # Charge ledger really has exactly one row/one charge.
    con = sqlite3.connect(j.db_path)
    try:
        row = con.execute(
            "SELECT COUNT(*), COALESCE(SUM(units), 0) FROM charges WHERE idempotency_key = ?",
            (KEY,),
        ).fetchone()
    finally:
        con.close()
    assert row == (1, 7)

    # Same key cannot be hijacked for another mission/workorder.
    conflict = j.begin_attempt("MISSION-OTHER", WO, KEY, cost_units=7)
    assert_refusal(conflict, "IOEL_KEY_CONFLICT")
    assert_refusal(j.replay("IDEM-MISSING-0001"), "IOEL_ATTEMPT_NOT_FOUND")
    j.close()


def test_unknown_requires_reconcile_before_retry(tmp_path: Path) -> None:
    j = new_journal(tmp_path)
    j.begin_attempt(MISSION, WO, KEY, cost_units=2)
    unknown = j.mark_unknown(KEY, "network outcome unknown")
    assert not isinstance(unknown, TypedRefusal)
    assert unknown["status"] == "UNKNOWN"
    assert unknown["reason"] == "network outcome unknown"

    # UNKNOWN must be reconciled before retry or completion.
    assert_refusal(j.retry(KEY, "IDEM-RETRY-1"), "IOEL_UNKNOWN_REQUIRES_RECONCILE")
    assert_refusal(j.retry(KEY), "IOEL_UNKNOWN_REQUIRES_RECONCILE")
    assert_refusal(j.complete_attempt(KEY, "EXITED"), "IOEL_UNKNOWN_REQUIRES_RECONCILE")

    reconciled = j.reconcile(KEY, "NOT_APPLIED", reason="confirmed no side effect")
    assert not isinstance(reconciled, TypedRefusal)
    assert reconciled["status"] == "NOT_APPLIED"
    assert reconciled["reconciled"] is True
    assert_refusal(j.reconcile(KEY, "EXITED"), "IOEL_RECONCILE_NOT_REQUIRED")

    retried = j.retry(KEY, "IDEM-RETRY-1")
    assert not isinstance(retried, TypedRefusal)
    assert retried["idempotency_key"] == "IDEM-RETRY-1"
    assert retried["status"] == "STARTED"
    assert retried["retry_of"] == KEY
    assert retried["charged"] is True
    assert retried["charged_units"] == 2
    assert retried["mission_charged_units"] == 4

    # Repeating retry on the same parent returns the existing child, no extra charge.
    retried_again = j.retry(KEY)
    assert retried_again["replayed"] is True
    assert retried_again["idempotency_key"] == "IDEM-RETRY-1"
    assert j.ledger_total(MISSION) == 4

    event_types = [e["event_type"] for e in j.events(KEY)]
    assert event_types == [
        "ATTEMPT_STARTED",
        "ATTEMPT_UNKNOWN",
        "ATTEMPT_RECONCILED",
        "ATTEMPT_RETRIED",
    ]
    assert j.verify_chain() is True
    j.close()


def test_not_applied_may_retry_and_generated_key_is_unique(tmp_path: Path) -> None:
    j = new_journal(tmp_path)
    j.begin_attempt(MISSION, WO, KEY, cost_units=5)
    done = j.complete_attempt(KEY, "NOT_APPLIED")
    assert done["status"] == "NOT_APPLIED"
    assert done["outcome"] == "NOT_APPLIED"

    retried = j.retry(KEY)
    assert not isinstance(retried, TypedRefusal)
    assert retried["idempotency_key"] == f"{KEY}:R1"
    assert retried["retry_of"] == KEY
    assert retried["status"] == "STARTED"
    assert retried["charged_units"] == 5
    assert retried["mission_charged_units"] == 10

    # Retrying a STARTED or EXITED attempt is refused.
    assert_refusal(j.retry(retried["idempotency_key"]), "IOEL_RETRY_NOT_ALLOWED")
    j.complete_attempt(retried["idempotency_key"], "EXITED")
    assert_refusal(j.retry(retried["idempotency_key"]), "IOEL_RETRY_NOT_ALLOWED")

    # Explicit key collisions are refused.
    j.begin_attempt(MISSION, WO, "IDEM-EXISTING-9", cost_units=1)
    j.begin_attempt(MISSION, WO, "IDEM-NOT-APPLIED-2", cost_units=1)
    j.complete_attempt("IDEM-NOT-APPLIED-2", "NOT_APPLIED")
    assert_refusal(
        j.retry("IDEM-NOT-APPLIED-2", "IDEM-EXISTING-9"), "IOEL_RETRY_KEY_COLLISION"
    )
    assert_refusal(
        j.retry("IDEM-NOT-APPLIED-2", "IDEM-NOT-APPLIED-2"), "IOEL_RETRY_KEY_COLLISION"
    )
    j.close()


@pytest.mark.parametrize(
    "bad_outcome",
    [
        "ERC",
        "TASK_DONE",
        "RELEASE",
        "EVOLUTION_ACCEPTED",
        "COMPLETED",
        "SUCCESS",
        "DONE",
        "PASS",
    ],
)
def test_completion_or_erc_verdict_outcome_is_forbidden(
    tmp_path: Path, bad_outcome: str
) -> None:
    j = new_journal(tmp_path, name=f"journal-{bad_outcome.lower()}.sqlite")
    j.begin_attempt(MISSION, WO, KEY, cost_units=1)
    result = j.complete_attempt(KEY, bad_outcome)
    assert_refusal(result, "IOEL_COMPLETION_VERDICT_FORBIDDEN")
    assert j.replay(KEY)["status"] == "STARTED"
    j.close()


def test_invalid_outcome_and_reconcile_status_refused(tmp_path: Path) -> None:
    j = new_journal(tmp_path)
    j.begin_attempt(MISSION, WO, KEY, cost_units=1)
    assert_refusal(j.complete_attempt(KEY, "SOMETHING_ELSE"), "IOEL_INVALID_OUTCOME")
    assert_refusal(j.complete_attempt(KEY, ""), "IOEL_INVALID_OUTCOME")
    j.mark_unknown(KEY, "ambiguous")
    assert_refusal(j.reconcile(KEY, "STARTED"), "IOEL_INVALID_RECONCILE_STATUS")
    assert_refusal(j.reconcile(KEY, "FROBNICATE"), "IOEL_INVALID_RECONCILE_STATUS")
    assert_refusal(j.reconcile(KEY, "ERC"), "IOEL_COMPLETION_VERDICT_FORBIDDEN")
    assert j.replay(KEY)["status"] == "UNKNOWN"
    j.close()


def test_payload_cannot_carry_erc_or_completion_verdict(tmp_path: Path) -> None:
    j = new_journal(tmp_path)
    assert_refusal(
        j.begin_attempt(MISSION, WO, KEY, payload={"erc": {"status": "PASS"}}),
        "IOEL_COMPLETION_VERDICT_FORBIDDEN",
    )
    assert_refusal(
        j.begin_attempt(MISSION, WO, KEY, payload={"verdict": "ACCEPTED"}),
        "IOEL_COMPLETION_VERDICT_FORBIDDEN",
    )
    assert_refusal(
        j.begin_attempt(MISSION, WO, KEY, payload={"nested": [{"task_done": True}]}),
        "IOEL_COMPLETION_VERDICT_FORBIDDEN",
    )
    assert_refusal(
        j.begin_attempt(MISSION, WO, KEY, payload={"x": object()}),
        "IOEL_INVALID_PAYLOAD",
    )
    assert_refusal(j.replay(KEY), "IOEL_ATTEMPT_NOT_FOUND")
    j.close()


def test_invalid_cost_and_missing_args_refused(tmp_path: Path) -> None:
    j = new_journal(tmp_path)
    assert_refusal(j.begin_attempt(MISSION, WO, KEY, cost_units=-1), "IOEL_INVALID_COST")
    assert_refusal(j.begin_attempt(MISSION, WO, KEY, cost_units=True), "IOEL_INVALID_COST")
    assert_refusal(j.begin_attempt("", WO, KEY), "IOEL_INVALID_ARGUMENT")
    assert_refusal(j.begin_attempt(MISSION, WO, "   "), "IOEL_INVALID_ARGUMENT")
    assert_refusal(j.mark_unknown(KEY, ""), "IOEL_REASON_REQUIRED")
    assert_refusal(j.complete_attempt("", "EXITED"), "IOEL_INVALID_ARGUMENT")
    j.close()


def test_invalid_state_transitions_refused(tmp_path: Path) -> None:
    j = new_journal(tmp_path)
    j.begin_attempt(MISSION, WO, KEY, cost_units=1)
    assert_refusal(j.retry(KEY), "IOEL_RETRY_NOT_ALLOWED")
    assert_refusal(j.reconcile(KEY, "NOT_APPLIED"), "IOEL_RECONCILE_NOT_REQUIRED")
    j.complete_attempt(KEY, "EXITED")
    assert_refusal(j.complete_attempt(KEY, "EXITED"), "IOEL_INVALID_TRANSITION")
    assert_refusal(j.mark_unknown(KEY, "late"), "IOEL_INVALID_TRANSITION")
    assert_refusal(j.retry(KEY), "IOEL_RETRY_NOT_ALLOWED")
    assert_refusal(j.complete_attempt("NO-SUCH-KEY", "EXITED"), "IOEL_ATTEMPT_NOT_FOUND")
    assert_refusal(j.mark_unknown("NO-SUCH-KEY", "x"), "IOEL_ATTEMPT_NOT_FOUND")
    assert_refusal(j.reconcile("NO-SUCH-KEY", "EXITED"), "IOEL_ATTEMPT_NOT_FOUND")
    assert_refusal(j.retry("NO-SUCH-KEY"), "IOEL_ATTEMPT_NOT_FOUND")
    j.close()


def test_append_only_events_update_delete_denied_by_trigger(tmp_path: Path) -> None:
    j = new_journal(tmp_path)
    j.begin_attempt(MISSION, WO, KEY, cost_units=3)
    j.complete_attempt(KEY, "EXITED")
    before = j.events()
    assert len(before) == 2

    con = sqlite3.connect(j.db_path)
    try:
        with pytest.raises(sqlite3.DatabaseError) as exc_info:
            con.execute("UPDATE journal_events SET event_type = 'TAMPERED' WHERE seq = 1")
        assert "IOEL_APPEND_ONLY_VIOLATION" in str(exc_info.value)
        with pytest.raises(sqlite3.DatabaseError) as exc_info2:
            con.execute("DELETE FROM journal_events WHERE seq = 1")
        assert "IOEL_APPEND_ONLY_VIOLATION" in str(exc_info2.value)
        # Charge rows are append-only too.
        with pytest.raises(sqlite3.DatabaseError) as exc_info3:
            con.execute("UPDATE charges SET units = 999 WHERE idempotency_key = ?", (KEY,))
        assert "IOEL_APPEND_ONLY_VIOLATION" in str(exc_info3.value)
    finally:
        con.close()

    after = j.events()
    assert after == before
    assert j.ledger_total(MISSION) == 3
    assert j.verify_chain() is True
    j.close()


def test_cold_start_new_instance_recovers_and_resumes(tmp_path: Path) -> None:
    db_path = tmp_path / "coldstart.sqlite"
    j1 = ExecutionJournal(db_path)
    j1.begin_attempt(MISSION, WO, KEY, cost_units=4, payload={"step": "work"})
    j1.begin_attempt(MISSION, WO, "IDEM-UNKNOWN-2", cost_units=1)
    j1.mark_unknown("IDEM-UNKNOWN-2", "lost response")
    old_instance = j1.instance_id
    j1.close()

    # Cold start: fresh instance over the same DB.
    j2 = ExecutionJournal(db_path)
    assert j2.instance_id != old_instance
    recovered = j2.recover(MISSION)
    assert isinstance(recovered, list)
    assert len(recovered) == 2
    by_key = {r["idempotency_key"]: r for r in recovered}
    assert by_key[KEY]["status"] == "INTERRUPTED"
    assert by_key[KEY]["recovered"] is True
    assert by_key[KEY]["resumable"] is True
    assert by_key[KEY]["required_action"] == "resume"
    assert by_key[KEY]["instance_id"] == old_instance
    assert by_key["IDEM-UNKNOWN-2"]["status"] == "UNKNOWN"
    assert by_key["IDEM-UNKNOWN-2"]["resumable"] is False
    assert by_key["IDEM-UNKNOWN-2"]["required_action"] == "reconcile"
    assert [e["event_type"] for e in j2.events(KEY)] == [
        "ATTEMPT_STARTED",
        "ATTEMPT_INTERRUPTED",
    ]

    # Resume unfinished attempt via same key: no double charge.
    resumed = j2.begin_attempt(MISSION, WO, KEY, cost_units=4, payload={"step": "work"})
    assert not isinstance(resumed, TypedRefusal)
    assert resumed["resumed"] is True
    assert resumed["status"] == "STARTED"
    assert resumed["charged"] is False
    assert resumed["charged_units"] == 4
    assert resumed["mission_charged_units"] == 5
    assert resumed["instance_id"] == j2.instance_id

    done = j2.complete_attempt(KEY, "EXITED")
    assert done["status"] == "EXITED"
    assert done["mission_charged_units"] == 5
    assert j2.replay(KEY)["status"] == "EXITED"
    assert [e["event_type"] for e in j2.events(KEY)] == [
        "ATTEMPT_STARTED",
        "ATTEMPT_INTERRUPTED",
        "ATTEMPT_RESUMED",
        "ATTEMPT_EXITED",
    ]
    assert j2.verify_chain() is True
    # Recovery is idempotent for resolved attempts; the unresolved UNKNOWN
    # attempt remains visible until reconciled.
    remaining = j2.recover(MISSION)
    assert [r["idempotency_key"] for r in remaining] == ["IDEM-UNKNOWN-2"]
    assert remaining[0]["required_action"] == "reconcile"
    j2.reconcile("IDEM-UNKNOWN-2", "NOT_APPLIED", reason="cold-start audit")
    assert j2.recover(MISSION) == []
    j2.close()


def test_handoff_canonical_digest_verify_and_tamper(tmp_path: Path) -> None:
    db_path = tmp_path / "handoff.sqlite"
    j = ExecutionJournal(db_path)
    j.begin_attempt(MISSION, WO, KEY, cost_units=2, payload={"task": "handoff"})
    handoff = j.write_handoff(
        MISSION,
        WO,
        "MAKER",
        "CHECKER",
        {"artifact_digest": "sha256:" + "0" * 64},
        idempotency_key=KEY,
    )
    assert not isinstance(handoff, TypedRefusal)
    assert handoff["schema"] == "IOEL-HANDOFF/1"
    assert DIGEST_RE.match(handoff["handoff_digest"])
    assert handoff["claim_ceiling"] == "TEST_ENV_ONLY"
    assert handoff["authority"] == "EXECUTION_JOURNAL_ONLY"
    assert handoff["execution_snapshot"][0]["status"] == "STARTED"
    assert j.verify_handoff(handoff) is True
    assert j.verify_handoff(json.dumps(handoff)) is True

    # Cold-start instance over the same DB still verifies.
    j2 = ExecutionJournal(db_path)
    assert j2.verify_handoff(handoff) is True

    # Tamper payload -> digest mismatch.
    bad_payload = json.loads(json.dumps(handoff))
    bad_payload["payload"]["artifact_digest"] = "sha256:" + "1" * 64
    assert j.verify_handoff(bad_payload) is False

    # Tamper digest directly.
    bad_digest = json.loads(json.dumps(handoff))
    bad_digest["handoff_digest"] = "sha256:" + "f" * 64
    assert j.verify_handoff(bad_digest) is False

    # Tamper derived handoff_id.
    bad_id = json.loads(json.dumps(handoff))
    bad_id["handoff_id"] = "HO-AAAAAAAAAAAAAAAAAAAA"
    assert j.verify_handoff(bad_id) is False

    # Recompute digest after tampering: still rejected because not in journal.
    forged = json.loads(json.dumps(handoff))
    forged["payload"]["artifact_digest"] = "sha256:" + "2" * 64
    forged["handoff_digest"] = digest_obj(
        {k: v for k, v in forged.items() if k != "handoff_digest"}
    )
    assert j.verify_handoff(forged) is False

    # Change id and recompute digest: derived id check rejects.
    forged_id = json.loads(json.dumps(handoff))
    forged_id["handoff_id"] = "HO-BBBBBBBBBBBBBBBBBBBB"
    forged_id["handoff_digest"] = digest_obj(
        {k: v for k, v in forged_id.items() if k != "handoff_digest"}
    )
    assert j.verify_handoff(forged_id) is False

    assert j.verify_handoff({"bad": "shape"}) is False
    assert j.verify_handoff("not-json") is False
    assert j.verify_chain() is True
    assert any(e["event_type"] == "HANDOFF_WRITTEN" for e in j.events())

    # Handoff referencing an unknown attempt key is refused.
    bad_ref = j.write_handoff(
        MISSION, WO, "MAKER", "CHECKER", {"x": 1}, idempotency_key="NO-SUCH-KEY"
    )
    assert_refusal(bad_ref, "IOEL_ATTEMPT_NOT_FOUND")
    # Handoff payload cannot smuggle an ERC verdict.
    bad_verdict = j.write_handoff(
        MISSION, WO, "MAKER", "CHECKER", {"erc": "PASS"}
    )
    assert_refusal(bad_verdict, "IOEL_COMPLETION_VERDICT_FORBIDDEN")
    j2.close()
    j.close()
