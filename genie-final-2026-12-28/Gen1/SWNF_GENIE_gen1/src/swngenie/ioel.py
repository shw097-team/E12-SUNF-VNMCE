"""IOEL thin core: append-only SQLite execution journal (TEST_ENV_ONLY).

IOEL owns execution events only.  It deliberately has no ERC/TASK_DONE/RELEASE
verdict field: execution states are limited to STARTED, EXITED, INTERRUPTED,
NOT_APPLIED and UNKNOWN.  Replaying an idempotency key never charges twice.
The journal event table, charge table and handoff table are append-only and
protected by SQLite triggers that abort UPDATE/DELETE attempts.
"""

from __future__ import annotations

import json
import os
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from .common import CLAIM_CEILING, DIGEST_RE, canonical_json, digest_obj, utc_now

SCHEMA_VERSION = "IOEL-JOURNAL/1"
EXECUTION_STATES = ("STARTED", "EXITED", "INTERRUPTED", "NOT_APPLIED", "UNKNOWN")
SETTLED_OUTCOMES = ("EXITED", "INTERRUPTED", "NOT_APPLIED")
RECONCILE_STATUSES = ("EXITED", "INTERRUPTED", "NOT_APPLIED")

FORBIDDEN_VERDICT_PAYLOAD_KEYS = frozenset(
    {
        "erc",
        "erc_state",
        "erc_status",
        "erc_result",
        "completion",
        "completed",
        "completion_verdict",
        "verdict",
        "task_done",
        "release",
        "evolution_accepted",
        "accepted_completion",
        "acceptance",
    }
)

FORBIDDEN_VERDICT_OUTCOMES = (
    "ERC",
    "TASK_DONE",
    "RELEASE",
    "EVOLUTION_ACCEPTED",
    "COMPLETED",
    "COMPLETE",
    "DONE",
    "SUCCESS",
    "ACCEPTED",
    "PASS",
    "VERDICT",
)

GENESIS_DIGEST = digest_obj({"ioel": "genesis"})

_REQUIRED_REFUSAL_KEYS = (
    "code",
    "phase",
    "subject_ref",
    "reason",
    "evidence_ref",
    "retryable",
)


class TypedRefusal(dict):
    """Typed refusal envelope with the six G0-03 keys and no extras."""

    def __init__(
        self,
        code: str,
        phase: str,
        subject_ref: str,
        reason: str,
        evidence_ref: str = "",
        retryable: bool = False,
    ) -> None:
        super().__init__(
            code=str(code),
            phase=str(phase),
            subject_ref=str(subject_ref),
            reason=str(reason),
            evidence_ref=str(evidence_ref),
            retryable=bool(retryable),
        )

    @property
    def code(self) -> str:
        return str(self["code"])

    def to_dict(self) -> dict[str, Any]:
        return dict(self)


class _RefusalSignal(Exception):
    def __init__(self, envelope: TypedRefusal) -> None:
        super().__init__(envelope["code"])
        self.envelope = envelope


def _refusal(
    code: str,
    phase: str,
    subject_ref: Any,
    reason: str,
    retryable: bool = False,
) -> TypedRefusal:
    return TypedRefusal(
        code=code,
        phase=phase,
        subject_ref="" if subject_ref is None else str(subject_ref),
        reason=reason,
        evidence_ref="ioel:sqlite_journal",
        retryable=retryable,
    )


def _abort(
    code: str,
    phase: str,
    subject_ref: Any,
    reason: str,
    retryable: bool = False,
) -> None:
    raise _RefusalSignal(_refusal(code, phase, subject_ref, reason, retryable))


def _is_nonempty_str(value: Any, *, max_len: int = 512) -> bool:
    return (
        isinstance(value, str)
        and bool(value.strip())
        and len(value) <= max_len
        and not any(ord(ch) < 32 for ch in value)
    )


def _validate_key_arg(
    value: Any, field: str, phase: str, subject_ref: Any
) -> TypedRefusal | None:
    if not _is_nonempty_str(value):
        return _refusal(
            "IOEL_INVALID_ARGUMENT",
            phase,
            subject_ref if isinstance(subject_ref, str) else "",
            f"{field} must be a non-empty printable string (max 512 chars)",
        )
    return None


def _find_forbidden_payload_key(obj: Any) -> str | None:
    if isinstance(obj, dict):
        for key, value in obj.items():
            if isinstance(key, str) and key.lower() in FORBIDDEN_VERDICT_PAYLOAD_KEYS:
                return key
            found = _find_forbidden_payload_key(value)
            if found is not None:
                return found
    elif isinstance(obj, (list, tuple)):
        for item in obj:
            found = _find_forbidden_payload_key(item)
            if found is not None:
                return found
    return None


def _validate_payload(
    payload: Any, phase: str, subject_ref: str
) -> tuple[str | None, Any, TypedRefusal | None]:
    if payload is None:
        return None, None, None
    forbidden_key = _find_forbidden_payload_key(payload)
    if forbidden_key is not None:
        return (
            None,
            None,
            _refusal(
                "IOEL_COMPLETION_VERDICT_FORBIDDEN",
                phase,
                subject_ref,
                f"payload key {forbidden_key!r} would store an ERC/completion verdict; IOEL stores execution data only",
            ),
        )
    try:
        encoded = canonical_json(payload)
        decoded = json.loads(encoded)
    except (TypeError, ValueError) as exc:
        return (
            None,
            None,
            _refusal(
                "IOEL_INVALID_PAYLOAD",
                phase,
                subject_ref,
                f"payload must be canonical-JSON serializable: {exc}",
            ),
        )
    return encoded, decoded, None


def _validate_cost(cost_units: Any, phase: str, subject_ref: str) -> TypedRefusal | None:
    if (
        isinstance(cost_units, bool)
        or not isinstance(cost_units, int)
        or cost_units < 0
        or cost_units > 1_000_000_000
    ):
        return _refusal(
            "IOEL_INVALID_COST",
            phase,
            subject_ref,
            "cost_units must be an integer between 0 and 1,000,000,000",
        )
    return None


def _classify_settled_outcome(
    outcome: Any,
    phase: str,
    subject_ref: str,
    *,
    allowed: tuple[str, ...] = SETTLED_OUTCOMES,
    invalid_code: str = "IOEL_INVALID_OUTCOME",
) -> tuple[str | None, TypedRefusal | None]:
    if not isinstance(outcome, str) or not outcome.strip():
        return None, _refusal(invalid_code, phase, subject_ref, "outcome must be a non-empty execution state")
    norm = outcome.strip().upper()
    if norm in allowed:
        return norm, None
    upper = norm.replace("-", "_").replace(" ", "_")
    if any(token in upper for token in FORBIDDEN_VERDICT_OUTCOMES):
        return None, _refusal(
            "IOEL_COMPLETION_VERDICT_FORBIDDEN",
            phase,
            subject_ref,
            f"{outcome!r} is an ERC/completion verdict; IOEL only stores execution states {EXECUTION_STATES}",
        )
    return None, _refusal(
        invalid_code,
        phase,
        subject_ref,
        f"{outcome!r} is not one of the execution-only states {allowed}",
    )


_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS ioel_meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS attempts (
    idempotency_key TEXT PRIMARY KEY,
    mission_id TEXT NOT NULL,
    workorder_id TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('STARTED','EXITED','INTERRUPTED','NOT_APPLIED','UNKNOWN')),
    cost_units INTEGER NOT NULL CHECK (cost_units >= 0),
    payload_json TEXT,
    outcome TEXT,
    reason TEXT,
    attempt_no INTEGER NOT NULL CHECK (attempt_no >= 1),
    parent_key TEXT,
    retry_of TEXT,
    instance_id TEXT NOT NULL,
    revision INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS attempts_mission_idx ON attempts(mission_id, workorder_id, attempt_no);
CREATE INDEX IF NOT EXISTS attempts_retry_idx ON attempts(retry_of);

CREATE TABLE IF NOT EXISTS charges (
    idempotency_key TEXT PRIMARY KEY,
    mission_id TEXT NOT NULL,
    workorder_id TEXT NOT NULL,
    units INTEGER NOT NULL CHECK (units >= 0),
    charged_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS charges_mission_idx ON charges(mission_id, workorder_id);

CREATE TABLE IF NOT EXISTS journal_events (
    seq INTEGER PRIMARY KEY,
    event_id TEXT NOT NULL UNIQUE,
    event_type TEXT NOT NULL,
    mission_id TEXT NOT NULL,
    workorder_id TEXT NOT NULL,
    idempotency_key TEXT,
    from_status TEXT,
    to_status TEXT,
    reason TEXT,
    payload_json TEXT,
    actor_instance TEXT NOT NULL,
    recorded_at TEXT NOT NULL,
    prev_digest TEXT NOT NULL,
    event_digest TEXT NOT NULL UNIQUE
);

CREATE INDEX IF NOT EXISTS events_key_idx ON journal_events(idempotency_key, seq);
CREATE INDEX IF NOT EXISTS events_mission_idx ON journal_events(mission_id, seq);

CREATE TABLE IF NOT EXISTS handoffs (
    handoff_id TEXT PRIMARY KEY,
    mission_id TEXT NOT NULL,
    workorder_id TEXT NOT NULL,
    handoff_digest TEXT NOT NULL UNIQUE,
    envelope_json TEXT NOT NULL,
    recorded_at TEXT NOT NULL
);

CREATE TRIGGER IF NOT EXISTS journal_events_no_update
BEFORE UPDATE ON journal_events
BEGIN
    SELECT RAISE(ABORT, 'IOEL_APPEND_ONLY_VIOLATION: journal_events UPDATE denied');
END;

CREATE TRIGGER IF NOT EXISTS journal_events_no_delete
BEFORE DELETE ON journal_events
BEGIN
    SELECT RAISE(ABORT, 'IOEL_APPEND_ONLY_VIOLATION: journal_events DELETE denied');
END;

CREATE TRIGGER IF NOT EXISTS charges_no_update
BEFORE UPDATE ON charges
BEGIN
    SELECT RAISE(ABORT, 'IOEL_APPEND_ONLY_VIOLATION: charges UPDATE denied');
END;

CREATE TRIGGER IF NOT EXISTS charges_no_delete
BEFORE DELETE ON charges
BEGIN
    SELECT RAISE(ABORT, 'IOEL_APPEND_ONLY_VIOLATION: charges DELETE denied');
END;

CREATE TRIGGER IF NOT EXISTS handoffs_no_update
BEFORE UPDATE ON handoffs
BEGIN
    SELECT RAISE(ABORT, 'IOEL_APPEND_ONLY_VIOLATION: handoffs UPDATE denied');
END;

CREATE TRIGGER IF NOT EXISTS handoffs_no_delete
BEFORE DELETE ON handoffs
BEGIN
    SELECT RAISE(ABORT, 'IOEL_APPEND_ONLY_VIOLATION: handoffs DELETE denied');
END;
"""


class ExecutionJournal:
    """Append-only SQLite execution journal.

    Public methods return either a plain record ``dict`` or a typed refusal
    envelope (:class:`TypedRefusal`).  Domain refusals are never raised as
    exceptions so callers can inspect the envelope fail-closed.
    """

    def __init__(self, db_path: os.PathLike[str] | str) -> None:
        self.db_path = os.fspath(db_path)
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self.db_path, timeout=15.0, isolation_level=None)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._conn.execute("PRAGMA busy_timeout = 15000")
        self.instance_id = f"IOEL-INST-{os.getpid()}-{time.time_ns()}"
        self._conn.executescript(_SCHEMA_SQL)
        self._conn.execute(
            "INSERT OR IGNORE INTO ioel_meta(key, value) VALUES ('schema', ?)",
            (SCHEMA_VERSION,),
        )

    # ------------------------------------------------------------------ plumbing
    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> "ExecutionJournal":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()

    @contextmanager
    def _tx(self) -> Iterator[None]:
        self._conn.execute("BEGIN IMMEDIATE")
        try:
            yield
        except BaseException:
            self._conn.execute("ROLLBACK")
            raise
        else:
            self._conn.execute("COMMIT")

    def _journal_head(self) -> dict[str, Any]:
        row = self._conn.execute(
            "SELECT seq, event_digest FROM journal_events ORDER BY seq DESC LIMIT 1"
        ).fetchone()
        if row is None:
            return {"seq": 0, "event_digest": GENESIS_DIGEST}
        return {"seq": int(row["seq"]), "event_digest": str(row["event_digest"])}

    def journal_head(self) -> dict[str, Any]:
        """Read-only snapshot of the current append-only event chain head."""
        return self._journal_head()

    def _mission_charged_units(self, mission_id: str) -> int:
        row = self._conn.execute(
            "SELECT COALESCE(SUM(units), 0) AS total FROM charges WHERE mission_id = ?",
            (mission_id,),
        ).fetchone()
        return int(row["total"]) if row is not None else 0

    def _global_charged_units(self) -> int:
        row = self._conn.execute(
            "SELECT COALESCE(SUM(units), 0) AS total FROM charges"
        ).fetchone()
        return int(row["total"]) if row is not None else 0

    def ledger_total(self, mission_id: str | None = None) -> int:
        """Read-only ledger total (optionally scoped to one mission)."""
        if mission_id is None:
            return self._global_charged_units()
        return self._mission_charged_units(mission_id)

    def _attempt_record(self, idempotency_key: str) -> dict[str, Any] | None:
        row = self._conn.execute(
            "SELECT * FROM attempts WHERE idempotency_key = ?", (idempotency_key,)
        ).fetchone()
        if row is None:
            return None
        charge = self._conn.execute(
            "SELECT units FROM charges WHERE idempotency_key = ?", (idempotency_key,)
        ).fetchone()
        child = self._conn.execute(
            "SELECT idempotency_key FROM attempts WHERE retry_of = ? ORDER BY rowid LIMIT 1",
            (idempotency_key,),
        ).fetchone()
        record: dict[str, Any] = {
            "schema": "IOEL-EXECUTION-RECORD/1",
            "mission_id": row["mission_id"],
            "workorder_id": row["workorder_id"],
            "idempotency_key": row["idempotency_key"],
            "status": row["status"],
            "cost_units": int(row["cost_units"]),
            "charged_units": int(charge["units"]) if charge is not None else 0,
            "charge_count": 1 if charge is not None else 0,
            "outcome": row["outcome"],
            "reason": row["reason"],
            "attempt_no": int(row["attempt_no"]),
            "retry_of": row["retry_of"],
            "parent_key": row["parent_key"],
            "retry_child": child["idempotency_key"] if child is not None else None,
            "payload": json.loads(row["payload_json"]) if row["payload_json"] is not None else None,
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "revision": int(row["revision"]),
            "instance_id": row["instance_id"],
            "execution_only": True,
            "authority": "EXECUTION_STATE_ONLY",
            "claim_ceiling": CLAIM_CEILING,
        }
        record["mission_charged_units"] = self._mission_charged_units(row["mission_id"])
        record["total_charged_units"] = self._global_charged_units()
        return record

    def _append_event(
        self,
        *,
        event_type: str,
        mission_id: str,
        workorder_id: str,
        idempotency_key: str | None,
        from_status: str | None,
        to_status: str | None,
        reason: str | None,
        payload: Any,
    ) -> dict[str, Any]:
        last = self._conn.execute(
            "SELECT seq, event_digest FROM journal_events ORDER BY seq DESC LIMIT 1"
        ).fetchone()
        seq = int(last["seq"]) + 1 if last is not None else 1
        prev_digest = str(last["event_digest"]) if last is not None else GENESIS_DIGEST
        event_id = f"EVT-{seq:08d}"
        recorded_at = utc_now()
        payload_json = canonical_json(payload) if payload is not None else None
        body = {
            "seq": seq,
            "event_id": event_id,
            "event_type": event_type,
            "mission_id": mission_id,
            "workorder_id": workorder_id,
            "idempotency_key": idempotency_key,
            "from_status": from_status,
            "to_status": to_status,
            "reason": reason,
            "payload": payload,
            "actor_instance": self.instance_id,
            "recorded_at": recorded_at,
            "prev_digest": prev_digest,
        }
        event_digest = digest_obj(body)
        self._conn.execute(
            """
            INSERT INTO journal_events(
                seq, event_id, event_type, mission_id, workorder_id, idempotency_key,
                from_status, to_status, reason, payload_json, actor_instance,
                recorded_at, prev_digest, event_digest
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                seq,
                event_id,
                event_type,
                mission_id,
                workorder_id,
                idempotency_key,
                from_status,
                to_status,
                reason,
                payload_json,
                self.instance_id,
                recorded_at,
                prev_digest,
                event_digest,
            ),
        )
        return {
            "seq": seq,
            "event_id": event_id,
            "event_type": event_type,
            "event_digest": event_digest,
        }

    def events(
        self,
        idempotency_key: str | None = None,
        mission_id: str | None = None,
    ) -> list[dict[str, Any]]:
        """Read-only ordered event list for evidence/replay inspection."""
        clauses: list[str] = []
        params: list[Any] = []
        if idempotency_key is not None:
            clauses.append("idempotency_key = ?")
            params.append(idempotency_key)
        if mission_id is not None:
            clauses.append("mission_id = ?")
            params.append(mission_id)
        where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
        rows = self._conn.execute(
            "SELECT * FROM journal_events" + where + " ORDER BY seq", tuple(params)
        ).fetchall()
        result: list[dict[str, Any]] = []
        for row in rows:
            result.append(
                {
                    "seq": int(row["seq"]),
                    "event_id": row["event_id"],
                    "event_type": row["event_type"],
                    "mission_id": row["mission_id"],
                    "workorder_id": row["workorder_id"],
                    "idempotency_key": row["idempotency_key"],
                    "from_status": row["from_status"],
                    "to_status": row["to_status"],
                    "reason": row["reason"],
                    "payload": json.loads(row["payload_json"])
                    if row["payload_json"] is not None
                    else None,
                    "actor_instance": row["actor_instance"],
                    "recorded_at": row["recorded_at"],
                    "prev_digest": row["prev_digest"],
                    "event_digest": row["event_digest"],
                }
            )
        return result

    def verify_chain(self) -> bool:
        """Verify the append-only event hash chain; never raises."""
        try:
            rows = self._conn.execute(
                "SELECT * FROM journal_events ORDER BY seq"
            ).fetchall()
            prev = GENESIS_DIGEST
            expected_seq = 1
            for row in rows:
                if int(row["seq"]) != expected_seq:
                    return False
                if row["prev_digest"] != prev:
                    return False
                body = {
                    "seq": int(row["seq"]),
                    "event_id": row["event_id"],
                    "event_type": row["event_type"],
                    "mission_id": row["mission_id"],
                    "workorder_id": row["workorder_id"],
                    "idempotency_key": row["idempotency_key"],
                    "from_status": row["from_status"],
                    "to_status": row["to_status"],
                    "reason": row["reason"],
                    "payload": json.loads(row["payload_json"])
                    if row["payload_json"] is not None
                    else None,
                    "actor_instance": row["actor_instance"],
                    "recorded_at": row["recorded_at"],
                    "prev_digest": row["prev_digest"],
                }
                if digest_obj(body) != row["event_digest"]:
                    return False
                prev = str(row["event_digest"])
                expected_seq += 1
            return True
        except Exception:
            return False

    # ------------------------------------------------------------------ public API
    def begin_attempt(
        self,
        mission_id: str,
        workorder_id: str,
        idempotency_key: str,
        cost_units: int = 0,
        payload: Any = None,
    ) -> dict[str, Any]:
        phase = "IOEL.BEGIN_ATTEMPT"
        for field, value in (
            ("mission_id", mission_id),
            ("workorder_id", workorder_id),
            ("idempotency_key", idempotency_key),
        ):
            err = _validate_key_arg(value, field, phase, idempotency_key)
            if err is not None:
                return err
        cost_err = _validate_cost(cost_units, phase, idempotency_key)
        if cost_err is not None:
            return cost_err
        payload_json, payload_obj, payload_err = _validate_payload(
            payload, phase, idempotency_key
        )
        if payload_err is not None:
            return payload_err

        try:
            with self._tx():
                row = self._conn.execute(
                    "SELECT * FROM attempts WHERE idempotency_key = ?",
                    (idempotency_key,),
                ).fetchone()
                if row is not None:
                    if (
                        row["mission_id"] != mission_id
                        or row["workorder_id"] != workorder_id
                    ):
                        _abort(
                            "IOEL_KEY_CONFLICT",
                            phase,
                            idempotency_key,
                            "idempotency_key already belongs to a different mission_id/workorder_id",
                        )
                    if row["status"] == "INTERRUPTED":
                        now = utc_now()
                        self._conn.execute(
                            """
                            UPDATE attempts
                               SET status = 'STARTED', instance_id = ?, reason = 'RESUMED',
                                   updated_at = ?, revision = revision + 1
                             WHERE idempotency_key = ?
                            """,
                            (self.instance_id, now, idempotency_key),
                        )
                        self._append_event(
                            event_type="ATTEMPT_RESUMED",
                            mission_id=mission_id,
                            workorder_id=workorder_id,
                            idempotency_key=idempotency_key,
                            from_status="INTERRUPTED",
                            to_status="STARTED",
                            reason="RESUMED_FROM_INTERRUPTED",
                            payload=None,
                        )
                        record = self._attempt_record(idempotency_key)
                        assert record is not None
                        record["resumed"] = True
                        record["replayed"] = False
                        record["charged"] = False
                        return record
                    # Same key replay of any other state: never charge again and
                    # never mutate the state.
                    record = self._attempt_record(idempotency_key)
                    assert record is not None
                    record["resumed"] = False
                    record["replayed"] = True
                    record["charged"] = False
                    return record

                now = utc_now()
                if payload_obj is not None:
                    # Round-trip through canonical JSON for consistent type shape.
                    payload_json, payload_obj, _ = _validate_payload(
                        payload_obj, phase, idempotency_key
                    )
                max_no = self._conn.execute(
                    """
                    SELECT COALESCE(MAX(attempt_no), 0) AS max_no
                      FROM attempts WHERE mission_id = ? AND workorder_id = ?
                    """,
                    (mission_id, workorder_id),
                ).fetchone()["max_no"]
                attempt_no = int(max_no) + 1
                self._conn.execute(
                    """
                    INSERT INTO attempts(
                        idempotency_key, mission_id, workorder_id, status, cost_units,
                        payload_json, outcome, reason, attempt_no, parent_key, retry_of,
                        instance_id, revision, created_at, updated_at
                    ) VALUES (?, ?, ?, 'STARTED', ?, ?, NULL, NULL, ?, NULL, NULL, ?, 1, ?, ?)
                    """,
                    (
                        idempotency_key,
                        mission_id,
                        workorder_id,
                        cost_units,
                        payload_json,
                        attempt_no,
                        self.instance_id,
                        now,
                        now,
                    ),
                )
                # One-time charge keyed by idempotency_key; PK makes double charge
                # impossible even under a race.
                self._conn.execute(
                    """
                    INSERT INTO charges(idempotency_key, mission_id, workorder_id, units, charged_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (idempotency_key, mission_id, workorder_id, cost_units, now),
                )
                self._append_event(
                    event_type="ATTEMPT_STARTED",
                    mission_id=mission_id,
                    workorder_id=workorder_id,
                    idempotency_key=idempotency_key,
                    from_status=None,
                    to_status="STARTED",
                    reason=None,
                    payload=payload_obj,
                )
                record = self._attempt_record(idempotency_key)
                assert record is not None
                record["resumed"] = False
                record["replayed"] = False
                record["charged"] = True
                return record
        except _RefusalSignal as sig:
            return sig.envelope

    def complete_attempt(
        self,
        idempotency_key: str,
        outcome: str,
        payload: Any = None,
    ) -> dict[str, Any]:
        phase = "IOEL.COMPLETE_ATTEMPT"
        err = _validate_key_arg(idempotency_key, "idempotency_key", phase, idempotency_key)
        if err is not None:
            return err
        norm, out_err = _classify_settled_outcome(outcome, phase, idempotency_key)
        if out_err is not None:
            return out_err
        assert norm is not None
        payload_json, payload_obj, payload_err = _validate_payload(
            payload, phase, idempotency_key
        )
        if payload_err is not None:
            return payload_err

        try:
            with self._tx():
                row = self._conn.execute(
                    "SELECT * FROM attempts WHERE idempotency_key = ?",
                    (idempotency_key,),
                ).fetchone()
                if row is None:
                    _abort(
                        "IOEL_ATTEMPT_NOT_FOUND",
                        phase,
                        idempotency_key,
                        "no execution attempt exists for this idempotency_key",
                    )
                current = row["status"]
                if current == "UNKNOWN":
                    _abort(
                        "IOEL_UNKNOWN_REQUIRES_RECONCILE",
                        phase,
                        idempotency_key,
                        "UNKNOWN attempt must be reconciled before further settlement",
                    )
                if current not in ("STARTED", "INTERRUPTED"):
                    _abort(
                        "IOEL_INVALID_TRANSITION",
                        phase,
                        idempotency_key,
                        f"cannot complete an attempt from execution state {current}",
                    )
                now = utc_now()
                stored_payload_json = (
                    payload_json if payload is not None else row["payload_json"]
                )
                self._conn.execute(
                    """
                    UPDATE attempts
                       SET status = ?, outcome = ?, payload_json = ?, reason = NULL,
                           updated_at = ?, revision = revision + 1
                     WHERE idempotency_key = ?
                    """,
                    (norm, norm, stored_payload_json, now, idempotency_key),
                )
                self._append_event(
                    event_type=f"ATTEMPT_{norm}",
                    mission_id=row["mission_id"],
                    workorder_id=row["workorder_id"],
                    idempotency_key=idempotency_key,
                    from_status=current,
                    to_status=norm,
                    reason=None,
                    payload=payload_obj,
                )
                record = self._attempt_record(idempotency_key)
                assert record is not None
                record["replayed"] = False
                record["charged"] = False
                return record
        except _RefusalSignal as sig:
            return sig.envelope

    def mark_unknown(self, idempotency_key: str, reason: str) -> dict[str, Any]:
        phase = "IOEL.MARK_UNKNOWN"
        err = _validate_key_arg(idempotency_key, "idempotency_key", phase, idempotency_key)
        if err is not None:
            return err
        if not _is_nonempty_str(reason, max_len=2000):
            return _refusal(
                "IOEL_REASON_REQUIRED",
                phase,
                idempotency_key,
                "reason must be a non-empty string for UNKNOWN",
            )
        try:
            with self._tx():
                row = self._conn.execute(
                    "SELECT * FROM attempts WHERE idempotency_key = ?",
                    (idempotency_key,),
                ).fetchone()
                if row is None:
                    _abort(
                        "IOEL_ATTEMPT_NOT_FOUND",
                        phase,
                        idempotency_key,
                        "no execution attempt exists for this idempotency_key",
                    )
                current = row["status"]
                if current == "UNKNOWN":
                    record = self._attempt_record(idempotency_key)
                    assert record is not None
                    record["replayed"] = True
                    record["charged"] = False
                    return record
                if current not in ("STARTED", "INTERRUPTED"):
                    _abort(
                        "IOEL_INVALID_TRANSITION",
                        phase,
                        idempotency_key,
                        f"cannot mark UNKNOWN from execution state {current}",
                    )
                now = utc_now()
                self._conn.execute(
                    """
                    UPDATE attempts
                       SET status = 'UNKNOWN', outcome = NULL, reason = ?,
                           updated_at = ?, revision = revision + 1
                     WHERE idempotency_key = ?
                    """,
                    (reason, now, idempotency_key),
                )
                self._append_event(
                    event_type="ATTEMPT_UNKNOWN",
                    mission_id=row["mission_id"],
                    workorder_id=row["workorder_id"],
                    idempotency_key=idempotency_key,
                    from_status=current,
                    to_status="UNKNOWN",
                    reason=reason,
                    payload=None,
                )
                record = self._attempt_record(idempotency_key)
                assert record is not None
                record["replayed"] = False
                record["charged"] = False
                return record
        except _RefusalSignal as sig:
            return sig.envelope

    def reconcile(
        self,
        idempotency_key: str,
        status: str,
        reason: str | None = None,
    ) -> dict[str, Any]:
        phase = "IOEL.RECONCILE"
        err = _validate_key_arg(idempotency_key, "idempotency_key", phase, idempotency_key)
        if err is not None:
            return err
        norm, status_err = _classify_settled_outcome(
            status,
            phase,
            idempotency_key,
            allowed=RECONCILE_STATUSES,
            invalid_code="IOEL_INVALID_RECONCILE_STATUS",
        )
        if status_err is not None:
            return status_err
        assert norm is not None
        if reason is not None and not isinstance(reason, str):
            return _refusal(
                "IOEL_INVALID_ARGUMENT",
                phase,
                idempotency_key,
                "reason must be a string when provided",
            )
        try:
            with self._tx():
                row = self._conn.execute(
                    "SELECT * FROM attempts WHERE idempotency_key = ?",
                    (idempotency_key,),
                ).fetchone()
                if row is None:
                    _abort(
                        "IOEL_ATTEMPT_NOT_FOUND",
                        phase,
                        idempotency_key,
                        "no execution attempt exists for this idempotency_key",
                    )
                if row["status"] != "UNKNOWN":
                    _abort(
                        "IOEL_RECONCILE_NOT_REQUIRED",
                        phase,
                        idempotency_key,
                        f"reconcile only applies to UNKNOWN attempts (current={row['status']})",
                    )
                now = utc_now()
                reconcile_reason = (
                    reason.strip() if isinstance(reason, str) and reason.strip() else "RECONCILED"
                )
                self._conn.execute(
                    """
                    UPDATE attempts
                       SET status = ?, outcome = ?, reason = ?,
                           updated_at = ?, revision = revision + 1
                     WHERE idempotency_key = ?
                    """,
                    (norm, norm, reconcile_reason, now, idempotency_key),
                )
                self._append_event(
                    event_type="ATTEMPT_RECONCILED",
                    mission_id=row["mission_id"],
                    workorder_id=row["workorder_id"],
                    idempotency_key=idempotency_key,
                    from_status="UNKNOWN",
                    to_status=norm,
                    reason=reconcile_reason,
                    payload=None,
                )
                record = self._attempt_record(idempotency_key)
                assert record is not None
                record["reconciled"] = True
                record["replayed"] = False
                record["charged"] = False
                return record
        except _RefusalSignal as sig:
            return sig.envelope

    def retry(
        self,
        idempotency_key: str,
        new_idempotency_key: str | None = None,
    ) -> dict[str, Any]:
        phase = "IOEL.RETRY"
        err = _validate_key_arg(idempotency_key, "idempotency_key", phase, idempotency_key)
        if err is not None:
            return err
        if new_idempotency_key is not None:
            err = _validate_key_arg(
                new_idempotency_key,
                "new_idempotency_key",
                phase,
                idempotency_key,
            )
            if err is not None:
                return err
        try:
            with self._tx():
                row = self._conn.execute(
                    "SELECT * FROM attempts WHERE idempotency_key = ?",
                    (idempotency_key,),
                ).fetchone()
                if row is None:
                    _abort(
                        "IOEL_ATTEMPT_NOT_FOUND",
                        phase,
                        idempotency_key,
                        "no execution attempt exists for this idempotency_key",
                    )
                current = row["status"]
                if current == "UNKNOWN":
                    _abort(
                        "IOEL_UNKNOWN_REQUIRES_RECONCILE",
                        phase,
                        idempotency_key,
                        "UNKNOWN attempt must be reconciled to NOT_APPLIED before retry",
                    )
                if current != "NOT_APPLIED":
                    _abort(
                        "IOEL_RETRY_NOT_ALLOWED",
                        phase,
                        idempotency_key,
                        f"retry is only allowed from NOT_APPLIED (current={current})",
                    )
                child = self._conn.execute(
                    """
                    SELECT idempotency_key FROM attempts
                     WHERE retry_of = ? ORDER BY rowid LIMIT 1
                    """,
                    (idempotency_key,),
                ).fetchone()
                if child is not None:
                    child_key = child["idempotency_key"]
                    if new_idempotency_key is None or new_idempotency_key == child_key:
                        record = self._attempt_record(child_key)
                        assert record is not None
                        record["replayed"] = True
                        record["charged"] = False
                        return record
                    _abort(
                        "IOEL_RETRY_ALREADY_EXISTS",
                        phase,
                        idempotency_key,
                        f"a retry attempt already exists for this key: {child_key}",
                    )
                if new_idempotency_key is None:
                    n = 1
                    while True:
                        candidate = f"{idempotency_key}:R{n}"
                        exists = self._conn.execute(
                            "SELECT 1 FROM attempts WHERE idempotency_key = ?",
                            (candidate,),
                        ).fetchone()
                        if exists is None:
                            new_key = candidate
                            break
                        n += 1
                else:
                    if new_idempotency_key == idempotency_key:
                        _abort(
                            "IOEL_RETRY_KEY_COLLISION",
                            phase,
                            idempotency_key,
                            "new_idempotency_key must differ from the original key",
                        )
                    exists = self._conn.execute(
                        "SELECT 1 FROM attempts WHERE idempotency_key = ?",
                        (new_idempotency_key,),
                    ).fetchone()
                    if exists is not None:
                        _abort(
                            "IOEL_RETRY_KEY_COLLISION",
                            phase,
                            idempotency_key,
                            "new_idempotency_key already exists in the journal",
                        )
                    new_key = new_idempotency_key

                now = utc_now()
                max_no = self._conn.execute(
                    """
                    SELECT COALESCE(MAX(attempt_no), 0) AS max_no
                      FROM attempts WHERE mission_id = ? AND workorder_id = ?
                    """,
                    (row["mission_id"], row["workorder_id"]),
                ).fetchone()["max_no"]
                attempt_no = int(max_no) + 1
                self._conn.execute(
                    """
                    INSERT INTO attempts(
                        idempotency_key, mission_id, workorder_id, status, cost_units,
                        payload_json, outcome, reason, attempt_no, parent_key, retry_of,
                        instance_id, revision, created_at, updated_at
                    ) VALUES (?, ?, ?, 'STARTED', ?, ?, NULL, NULL, ?, ?, ?, ?, 1, ?, ?)
                    """,
                    (
                        new_key,
                        row["mission_id"],
                        row["workorder_id"],
                        int(row["cost_units"]),
                        row["payload_json"],
                        attempt_no,
                        idempotency_key,
                        idempotency_key,
                        self.instance_id,
                        now,
                        now,
                    ),
                )
                self._conn.execute(
                    """
                    INSERT INTO charges(idempotency_key, mission_id, workorder_id, units, charged_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        new_key,
                        row["mission_id"],
                        row["workorder_id"],
                        int(row["cost_units"]),
                        now,
                    ),
                )
                self._append_event(
                    event_type="ATTEMPT_RETRIED",
                    mission_id=row["mission_id"],
                    workorder_id=row["workorder_id"],
                    idempotency_key=idempotency_key,
                    from_status="NOT_APPLIED",
                    to_status="NOT_APPLIED",
                    reason="RETRY_REQUESTED",
                    payload={"new_idempotency_key": new_key, "new_attempt_no": attempt_no},
                )
                self._append_event(
                    event_type="ATTEMPT_STARTED",
                    mission_id=row["mission_id"],
                    workorder_id=row["workorder_id"],
                    idempotency_key=new_key,
                    from_status=None,
                    to_status="STARTED",
                    reason="RETRY_OF",
                    payload={"retry_of": idempotency_key},
                )
                record = self._attempt_record(new_key)
                assert record is not None
                record["replayed"] = False
                record["charged"] = True
                return record
        except _RefusalSignal as sig:
            return sig.envelope

    def replay(self, idempotency_key: str) -> dict[str, Any]:
        phase = "IOEL.REPLAY"
        err = _validate_key_arg(idempotency_key, "idempotency_key", phase, idempotency_key)
        if err is not None:
            return err
        record = self._attempt_record(idempotency_key)
        if record is None:
            return _refusal(
                "IOEL_ATTEMPT_NOT_FOUND",
                phase,
                idempotency_key,
                "no execution attempt exists for this idempotency_key",
            )
        record["replayed"] = True
        record["charged"] = False
        return record

    def recover(self, mission_id: str) -> list[dict[str, Any]] | TypedRefusal:
        phase = "IOEL.RECOVER"
        err = _validate_key_arg(mission_id, "mission_id", phase, mission_id)
        if err is not None:
            return err
        try:
            with self._tx():
                rows = self._conn.execute(
                    """
                    SELECT * FROM attempts
                     WHERE mission_id = ?
                       AND status IN ('STARTED','INTERRUPTED','UNKNOWN')
                     ORDER BY rowid
                    """,
                    (mission_id,),
                ).fetchall()
                recovered_records: list[dict[str, Any]] = []
                for row in rows:
                    key = row["idempotency_key"]
                    current = row["status"]
                    if current == "STARTED":
                        now = utc_now()
                        self._conn.execute(
                            """
                            UPDATE attempts
                               SET status = 'INTERRUPTED', reason = 'COLD_START_RECOVERY',
                                   updated_at = ?, revision = revision + 1
                             WHERE idempotency_key = ?
                            """,
                            (now, key),
                        )
                        self._append_event(
                            event_type="ATTEMPT_INTERRUPTED",
                            mission_id=row["mission_id"],
                            workorder_id=row["workorder_id"],
                            idempotency_key=key,
                            from_status="STARTED",
                            to_status="INTERRUPTED",
                            reason="COLD_START_RECOVERY",
                            payload={"recovered": True},
                        )
                        record = self._attempt_record(key)
                        assert record is not None
                        record["recovered"] = True
                        record["resumable"] = True
                        record["required_action"] = "resume"
                        record["recovery_reason"] = "COLD_START_RECOVERY"
                        recovered_records.append(record)
                    elif current == "INTERRUPTED":
                        record = self._attempt_record(key)
                        assert record is not None
                        record["recovered"] = False
                        record["resumable"] = True
                        record["required_action"] = "resume"
                        record["recovery_reason"] = "ALREADY_INTERRUPTED"
                        recovered_records.append(record)
                    else:  # UNKNOWN
                        record = self._attempt_record(key)
                        assert record is not None
                        record["recovered"] = False
                        record["resumable"] = False
                        record["required_action"] = "reconcile"
                        record["recovery_reason"] = "UNKNOWN_REQUIRES_RECONCILE"
                        recovered_records.append(record)
                return recovered_records
        except _RefusalSignal as sig:
            return sig.envelope

    def write_handoff(
        self,
        mission_id: str,
        workorder_id: str,
        from_actor: Any = "MAKER",
        to_actor: str = "CHECKER",
        payload: Any = None,
        *,
        idempotency_key: str | None = None,
    ) -> dict[str, Any]:
        phase = "IOEL.WRITE_HANDOFF"
        # Allow the ergonomic 3-positional-argument form
        # write_handoff(mission_id, workorder_id, payload_dict).
        if not isinstance(from_actor, str) and to_actor == "CHECKER" and payload is None:
            payload = from_actor
            from_actor = "MAKER"
        for field, value in (
            ("mission_id", mission_id),
            ("workorder_id", workorder_id),
            ("from_actor", from_actor),
            ("to_actor", to_actor),
        ):
            err = _validate_key_arg(value, field, phase, mission_id)
            if err is not None:
                return err
        if idempotency_key is not None:
            err = _validate_key_arg(
                idempotency_key, "idempotency_key", phase, mission_id
            )
            if err is not None:
                return err
        payload_json, payload_obj, payload_err = _validate_payload(
            payload, phase, mission_id
        )
        if payload_err is not None:
            return payload_err
        try:
            with self._tx():
                if idempotency_key is not None:
                    key_row = self._conn.execute(
                        "SELECT 1 FROM attempts WHERE idempotency_key = ?",
                        (idempotency_key,),
                    ).fetchone()
                    if key_row is None:
                        _abort(
                            "IOEL_ATTEMPT_NOT_FOUND",
                            phase,
                            idempotency_key,
                            "handoff idempotency_key does not exist in this journal",
                        )
                attempt_rows = self._conn.execute(
                    "SELECT idempotency_key FROM attempts WHERE mission_id = ? ORDER BY rowid",
                    (mission_id,),
                ).fetchall()
                snapshot = []
                for attempt_row in attempt_rows:
                    rec = self._attempt_record(attempt_row["idempotency_key"])
                    if rec is not None:
                        # Snapshot is read-only evidence; drop transient helper flags.
                        snapshot.append(rec)
                core = {
                    "schema": "IOEL-HANDOFF/1",
                    "mission_id": mission_id,
                    "workorder_id": workorder_id,
                    "from_actor": from_actor,
                    "to_actor": to_actor,
                    "idempotency_key": idempotency_key,
                    "payload": payload_obj,
                    "execution_snapshot": snapshot,
                    "journal_head": self._journal_head(),
                    "created_at": utc_now(),
                    "claim_ceiling": CLAIM_CEILING,
                    "authority": "EXECUTION_JOURNAL_ONLY",
                }
                core_digest = digest_obj(core)
                handoff_id = "HO-" + core_digest.split(":", 1)[1][:20].upper()
                body = dict(core)
                body["handoff_id"] = handoff_id
                handoff_digest = digest_obj(body)
                handoff = dict(body)
                handoff["handoff_digest"] = handoff_digest
                self._conn.execute(
                    """
                    INSERT INTO handoffs(handoff_id, mission_id, workorder_id, handoff_digest, envelope_json, recorded_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        handoff_id,
                        mission_id,
                        workorder_id,
                        handoff_digest,
                        canonical_json(handoff),
                        handoff["created_at"],
                    ),
                )
                self._append_event(
                    event_type="HANDOFF_WRITTEN",
                    mission_id=mission_id,
                    workorder_id=workorder_id,
                    idempotency_key=idempotency_key,
                    from_status=None,
                    to_status=None,
                    reason=None,
                    payload={
                        "handoff_id": handoff_id,
                        "handoff_digest": handoff_digest,
                    },
                )
                return handoff
        except _RefusalSignal as sig:
            return sig.envelope

    def verify_handoff(self, handoff: Any) -> bool:
        """Verify canonical digest, derived ID and journal record; never raises."""
        try:
            if isinstance(handoff, str):
                handoff = json.loads(handoff)
            if not isinstance(handoff, dict):
                return False
            expected_keys = {
                "schema",
                "handoff_id",
                "mission_id",
                "workorder_id",
                "from_actor",
                "to_actor",
                "idempotency_key",
                "payload",
                "execution_snapshot",
                "journal_head",
                "created_at",
                "claim_ceiling",
                "authority",
                "handoff_digest",
            }
            if set(handoff.keys()) != expected_keys:
                return False
            if handoff.get("schema") != "IOEL-HANDOFF/1":
                return False
            if handoff.get("claim_ceiling") != CLAIM_CEILING:
                return False
            if handoff.get("authority") != "EXECUTION_JOURNAL_ONLY":
                return False
            digest = handoff.get("handoff_digest")
            if not isinstance(digest, str) or DIGEST_RE.match(digest) is None:
                return False
            body_no_digest = {
                k: v for k, v in handoff.items() if k != "handoff_digest"
            }
            if digest_obj(body_no_digest) != digest:
                return False
            core = {k: v for k, v in body_no_digest.items() if k != "handoff_id"}
            expected_id = "HO-" + digest_obj(core).split(":", 1)[1][:20].upper()
            if handoff.get("handoff_id") != expected_id:
                return False
            row = self._conn.execute(
                "SELECT envelope_json, handoff_digest FROM handoffs WHERE handoff_id = ?",
                (handoff["handoff_id"],),
            ).fetchone()
            if row is None:
                return False
            if row["handoff_digest"] != digest:
                return False
            stored = json.loads(row["envelope_json"])
            if canonical_json(stored) != canonical_json(handoff):
                return False
            if not self.verify_chain():
                return False
            return True
        except Exception:
            return False

    def handoffs(self, mission_id: str | None = None) -> list[dict[str, Any]]:
        """Read-only list of stored handoff envelopes."""
        if mission_id is None:
            rows = self._conn.execute(
                "SELECT envelope_json FROM handoffs ORDER BY rowid"
            ).fetchall()
        else:
            rows = self._conn.execute(
                "SELECT envelope_json FROM handoffs WHERE mission_id = ? ORDER BY rowid",
                (mission_id,),
            ).fetchall()
        return [json.loads(row["envelope_json"]) for row in rows]


__all__ = [
    "ExecutionJournal",
    "TypedRefusal",
    "SCHEMA_VERSION",
    "EXECUTION_STATES",
    "SETTLED_OUTCOMES",
    "RECONCILE_STATUSES",
]
