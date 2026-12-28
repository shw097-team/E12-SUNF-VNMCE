"""LAFE — thin execution-fleet core (first seat only, stdlib only).

This module implements the Gen1 LAFE thin core exactly at the paper boundary:

* :class:`SeatRegistry` — one resident seat (Codex+AES), one on-demand seat
  restricted to CHECKER / RCA / TAKEOVER, one paper-only seat (OpenCode+DSH),
  zero self-hosted services, LAFE resident <= 1, total resident <= 4 and a
  first-phase plan of 3 (owned by IOEL/LAFE planning, not a runtime claim).
* :class:`QuotaLedger` — weekly pools 55/20/15/10 (daily / checker+RCA /
  trial+RSI / closing reserve).  Reserve is hard-locked and unborrowable.
  Trial is off-peak only.  Daily may borrow trial off-peak, recorded as debt
  with repayment entries.  Over-limit is a typed 429, never a silent pass.
  A per-workorder request-count circuit breaker also emits a typed 429.
* :class:`MeasureFour` — only four numbers are ever accepted:
  ``CAR``, ``spawn_load_fee``, ``checker_handling_minutes``, ``wall_hits``.
  Any extra field is a typed refusal.
* :func:`promotion_gate` / :func:`retirement_gate` — deterministic gates that
  return ``UNKNOWN`` (never ``PASS``) when samples are missing/insufficient or
  promotion criteria are not met.

All outputs are ``TEST_ENV_ONLY``.  No network, no UAC, no credentials.
"""

from __future__ import annotations

import copy
import math
import statistics
from dataclasses import dataclass
from typing import Any, Iterable, Mapping, Sequence

from .common import CLAIM_CEILING

# ---------------------------------------------------------------------------
# Constants / invariants
# ---------------------------------------------------------------------------

SCHEMA_SEAT_REGISTRY = "LAFE-SEAT-REGISTRY/1"
SCHEMA_QUOTA_LEDGER = "LAFE-QUOTA-LEDGER/1"
SCHEMA_MEASURE_FOUR = "LAFE-MEASURE-FOUR/1"
SCHEMA_PROMOTION_GATE = "LAFE-PROMOTION-GATE/1"
SCHEMA_RETIREMENT_GATE = "LAFE-RETIREMENT-GATE/1"

LAFE_RESIDENT_CAP = 1
TOTAL_RESIDENT_CAP = 4
PHASE1_PLAN = 3
SELF_HOSTED_SERVICES_CAP = 0

WEEKLY_POOL: dict[str, int] = {
    "daily": 55,
    "checker": 20,
    "trial": 15,
    "reserve": 10,
}
WEEKLY_POOL_TOTAL = 100

MEASURE_FOUR_KEYS: tuple[str, ...] = (
    "CAR",
    "spawn_load_fee",
    "checker_handling_minutes",
    "wall_hits",
)

PROMOTION_MIN_N = 20
PROMOTION_MIN_INTERCEPTS = 3
PROMOTION_MAX_CAR = 1.15
PROMOTION_MAX_MEDIAN_MINUTES = 15.0

RETIREMENT_MAX_CAR = 1.15
RETIREMENT_MAX_INTERCEPTS_PER_20 = 3.0

SECOND_SEAT_ALLOWED_ROLES: tuple[str, ...] = ("CHECKER", "RCA", "TAKEOVER")

HTTP_TOO_MANY_REQUESTS = 429

# ---------------------------------------------------------------------------
# Typed refusal
# ---------------------------------------------------------------------------


class LafeRefusal(Exception):
    """Typed refusal envelope ``{code, phase, subject_ref, reason, evidence_ref, retryable}``.

    Optional HTTP-style metadata (``http_status`` / ``resets_at``) is exposed as
    attributes and in :meth:`to_dict`; :meth:`envelope` is always the exact
    six-field G0-03 shape.
    """

    def __init__(
        self,
        code: str,
        *,
        phase: str = "LAFE",
        subject_ref: str = "",
        reason: str = "",
        evidence_ref: str = "",
        retryable: bool = False,
        http_status: int | None = None,
        resets_at: str | None = None,
        details: Mapping[str, Any] | None = None,
    ) -> None:
        self.code = str(code)
        self.phase = str(phase)
        self.subject_ref = str(subject_ref)
        self.reason = str(reason)
        self.evidence_ref = str(evidence_ref)
        self.retryable = bool(retryable)
        self.http_status = http_status
        self.status_code = http_status
        self.resets_at = resets_at
        self.details = dict(details) if isinstance(details, Mapping) else {}
        super().__init__(f"{self.code}: {self.reason}")

    @property
    def status(self) -> int | None:
        return self.http_status

    def envelope(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "phase": self.phase,
            "subject_ref": self.subject_ref,
            "reason": self.reason,
            "evidence_ref": self.evidence_ref,
            "retryable": self.retryable,
        }

    as_envelope = envelope

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = self.envelope()
        if self.http_status is not None:
            out["http_status"] = self.http_status
        if self.resets_at is not None:
            out["resets_at"] = self.resets_at
        if self.details:
            out["details"] = dict(self.details)
        return out

    def __repr__(self) -> str:  # pragma: no cover - debugging helper
        return (
            f"LafeRefusal(code={self.code!r}, phase={self.phase!r}, "
            f"subject_ref={self.subject_ref!r}, http_status={self.http_status!r})"
        )


# ---------------------------------------------------------------------------
# Roles
# ---------------------------------------------------------------------------

ROLE_ALIASES: dict[str, str] = {
    "CHECKER": "CHECKER",
    "CHECK": "CHECKER",
    "REVIEWER": "CHECKER",
    "檢查": "CHECKER",
    "審查": "CHECKER",
    "RCA": "RCA",
    "ROOT_CAUSE_ANALYSIS": "RCA",
    "TAKEOVER": "TAKEOVER",
    "TAKE_OVER": "TAKEOVER",
    "HANDOFF": "TAKEOVER",
    "HANDOFF_TAKEOVER": "TAKEOVER",
    "接手": "TAKEOVER",
    "MAKER": "MAKER",
    "IMPLEMENT": "MAKER",
    "IMPLEMENTER": "MAKER",
    "BUILD": "MAKER",
    "BUILDER": "MAKER",
    "EXECUTE": "MAKER",
    "EXECUTOR": "MAKER",
    "施工": "MAKER",
    "ORCHESTRATOR": "ORCHESTRATOR",
    "ORCHESTRATE": "ORCHESTRATOR",
    "PLANNER": "PLANNER",
    "PLAN": "PLANNER",
    "BACKUP": "BACKUP",
    "RESEARCH": "RESEARCH",
    "AMBP": "AMBP",
    "BID": "BID",
}


def normalize_role(role: Any) -> str:
    """Canonicalise a role name; return ``""`` when unknown."""
    if not isinstance(role, str):
        return ""
    key = role.strip().upper().replace("-", "_").replace(" ", "_")
    return ROLE_ALIASES.get(key, "")


# ---------------------------------------------------------------------------
# Seat registry / resident budget
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Seat:
    seat_id: str
    label: str
    harness: str
    activation: str  # RESIDENT | ON_DEMAND | PAPER_ONLY
    resident: int
    allowed_roles: tuple[str, ...]
    paper_only: bool = False
    on_demand: bool = False
    notes: str = ""

    def as_dict(self) -> dict[str, Any]:
        return {
            "seat_id": self.seat_id,
            "label": self.label,
            "harness": self.harness,
            "activation": self.activation,
            "resident": self.resident,
            "allowed_roles": list(self.allowed_roles),
            "paper_only": self.paper_only,
            "on_demand": self.on_demand,
            "notes": self.notes,
            "real_token": False,
            "credential_material": "NONE",
        }


class SeatRegistry:
    """LAFE seat roster (catalog of who may be dispatched, not a persistent fleet)."""

    def __init__(self, *, other_resident: int = 0, self_hosted_services: int = 0) -> None:
        if isinstance(other_resident, bool) or not isinstance(other_resident, int) or other_resident < 0:
            raise LafeRefusal(
                "LAFE_BUDGET_INPUT_INVALID",
                phase="SEAT",
                subject_ref="other_resident",
                reason="other_resident must be a non-negative integer",
                http_status=400,
            )
        if isinstance(self_hosted_services, bool) or not isinstance(self_hosted_services, int):
            raise LafeRefusal(
                "LAFE_BUDGET_INPUT_INVALID",
                phase="SEAT",
                subject_ref="self_hosted_services",
                reason="self_hosted_services must be an integer",
                http_status=400,
            )
        if self_hosted_services != SELF_HOSTED_SERVICES_CAP:
            raise LafeRefusal(
                "LAFE_SELF_HOSTED_FORBIDDEN",
                phase="SEAT",
                subject_ref="self_hosted_services",
                reason="LAFE self-hosted services cap is 0; no self-hosted service may be registered",
                http_status=403,
            )
        self._other_resident = other_resident
        self._self_hosted_services = 0
        self._seats: dict[str, Seat] = {}
        self._register_defaults()
        self._validate_budget()

    # -- defaults ---------------------------------------------------------

    def _register_defaults(self) -> None:
        defaults = (
            Seat(
                seat_id="SEAT-1",
                label="Codex+AES",
                harness="Codex+AES",
                activation="RESIDENT",
                resident=1,
                allowed_roles=("MAKER", "ORCHESTRATOR", "PLANNER", "CHECKER", "RCA", "TAKEOVER"),
                paper_only=False,
                on_demand=False,
                notes="first seat; AES ledger-host identity stays with AES, not LAFE",
            ),
            Seat(
                seat_id="SEAT-2",
                label="Claude Code",
                harness="Claude Code via OpenCode Go",
                activation="ON_DEMAND",
                resident=0,
                allowed_roles=("CHECKER", "RCA", "TAKEOVER"),
                paper_only=False,
                on_demand=True,
                notes="on-demand only: checker / RCA / takeover (接手) limited",
            ),
            Seat(
                seat_id="SEAT-3",
                label="OpenCode+DSH",
                harness="OpenCode + DSH",
                activation="PAPER_ONLY",
                resident=0,
                allowed_roles=("BACKUP", "RESEARCH", "AMBP"),
                paper_only=True,
                on_demand=False,
                notes="paper-only seat; never counted as resident, backup or dispatchable",
            ),
        )
        for seat in defaults:
            self._seats[seat.seat_id] = seat

    # -- validation / introspection --------------------------------------

    @property
    def other_resident(self) -> int:
        return self._other_resident

    @property
    def self_hosted_services(self) -> int:
        return 0

    @property
    def lafe_resident(self) -> int:
        return sum(int(seat.resident) for seat in self._seats.values())

    @property
    def total_resident(self) -> int:
        return self.lafe_resident + self._other_resident

    @property
    def seats(self) -> tuple[Seat, ...]:
        return tuple(self._seats.values())

    def list_seats(self) -> list[dict[str, Any]]:
        return [seat.as_dict() for seat in self._seats.values()]

    def get(self, seat_id: str | int) -> Seat:
        if isinstance(seat_id, int) and not isinstance(seat_id, bool):
            key = f"SEAT-{seat_id}"
        else:
            key = str(seat_id).strip()
        if key in self._seats:
            return self._seats[key]
        upper = key.upper()
        for seat in self._seats.values():
            if seat.seat_id.upper() == upper or seat.label.upper() == upper or seat.harness.upper() == upper:
                return seat
        raise LafeRefusal(
            "LAFE_SEAT_UNKNOWN",
            phase="SEAT",
            subject_ref=key,
            reason=f"unknown LAFE seat: {key!r}",
            http_status=404,
        )

    def _validate_budget(self) -> None:
        lafe_resident = self.lafe_resident
        if lafe_resident > LAFE_RESIDENT_CAP:
            raise LafeRefusal(
                "LAFE_RESIDENT_CAP_EXCEEDED",
                phase="SEAT",
                subject_ref="LAFE",
                reason=f"LAFE resident {lafe_resident} exceeds cap {LAFE_RESIDENT_CAP}",
                http_status=409,
            )
        total = lafe_resident + self._other_resident
        if total > TOTAL_RESIDENT_CAP:
            raise LafeRefusal(
                "LAFE_TOTAL_RESIDENT_CAP_EXCEEDED",
                phase="SEAT",
                subject_ref="TOTAL_RESIDENT",
                reason=f"total resident {total} exceeds cap {TOTAL_RESIDENT_CAP}",
                http_status=409,
            )

    def register_seat(self, seat: Seat | Mapping[str, Any] | None = None, **kwargs: Any) -> Seat:
        """Register an additional seat while enforcing all resident/role caps."""
        if seat is None:
            try:
                candidate = Seat(**kwargs)
            except TypeError as exc:
                raise LafeRefusal(
                    "LAFE_SEAT_INVALID",
                    phase="SEAT",
                    subject_ref="new_seat",
                    reason=f"invalid seat definition: {exc}",
                    http_status=400,
                ) from exc
        elif isinstance(seat, Mapping):
            data = dict(seat)
            data.update(kwargs)
            try:
                candidate = Seat(**data)
            except TypeError as exc:
                raise LafeRefusal(
                    "LAFE_SEAT_INVALID",
                    phase="SEAT",
                    subject_ref="new_seat",
                    reason=f"invalid seat definition: {exc}",
                    http_status=400,
                ) from exc
        elif isinstance(seat, Seat):
            if kwargs:
                raise LafeRefusal(
                    "LAFE_SEAT_INVALID",
                    phase="SEAT",
                    subject_ref=seat.seat_id if isinstance(seat.seat_id, str) else "new_seat",
                    reason="kwargs cannot be combined with a Seat instance",
                    http_status=400,
                )
            candidate = seat
        else:
            raise LafeRefusal(
                "LAFE_SEAT_INVALID",
                phase="SEAT",
                subject_ref="new_seat",
                reason="seat must be a Seat or mapping",
                http_status=400,
            )

        sid = str(candidate.seat_id).strip()
        if not sid:
            raise LafeRefusal(
                "LAFE_SEAT_INVALID",
                phase="SEAT",
                subject_ref="new_seat",
                reason="seat_id must be non-empty",
                http_status=400,
            )
        if sid in self._seats:
            raise LafeRefusal(
                "LAFE_SEAT_DUPLICATE",
                phase="SEAT",
                subject_ref=sid,
                reason=f"seat {sid} already registered",
                http_status=409,
            )
        if candidate.activation not in {"RESIDENT", "ON_DEMAND", "PAPER_ONLY"}:
            raise LafeRefusal(
                "LAFE_SEAT_INVALID",
                phase="SEAT",
                subject_ref=sid,
                reason=f"activation must be RESIDENT/ON_DEMAND/PAPER_ONLY, got {candidate.activation!r}",
                http_status=400,
            )
        expected_resident = 1 if candidate.activation == "RESIDENT" else 0
        if isinstance(candidate.resident, bool) or candidate.resident not in (0, 1) or candidate.resident != expected_resident:
            raise LafeRefusal(
                "LAFE_SEAT_ACTIVATION_MISMATCH",
                phase="SEAT",
                subject_ref=sid,
                reason=f"activation {candidate.activation} requires resident={expected_resident}",
                http_status=400,
            )
        if candidate.activation == "PAPER_ONLY" and not candidate.paper_only:
            raise LafeRefusal(
                "LAFE_SEAT_ACTIVATION_MISMATCH",
                phase="SEAT",
                subject_ref=sid,
                reason="PAPER_ONLY seat must set paper_only=true",
                http_status=400,
            )
        if candidate.activation != "PAPER_ONLY" and candidate.paper_only:
            raise LafeRefusal(
                "LAFE_SEAT_ACTIVATION_MISMATCH",
                phase="SEAT",
                subject_ref=sid,
                reason="paper_only seat must use PAPER_ONLY activation",
                http_status=400,
            )
        if candidate.activation == "ON_DEMAND" and not candidate.on_demand:
            raise LafeRefusal(
                "LAFE_SEAT_ACTIVATION_MISMATCH",
                phase="SEAT",
                subject_ref=sid,
                reason="ON_DEMAND seat must set on_demand=true",
                http_status=400,
            )
        if candidate.activation != "ON_DEMAND" and candidate.on_demand:
            raise LafeRefusal(
                "LAFE_SEAT_ACTIVATION_MISMATCH",
                phase="SEAT",
                subject_ref=sid,
                reason="on_demand seat must use ON_DEMAND activation",
                http_status=400,
            )

        canonical_roles: list[str] = []
        for role in candidate.allowed_roles:
            norm = normalize_role(role)
            if not norm:
                raise LafeRefusal(
                    "LAFE_SEAT_ROLE_FORBIDDEN",
                    phase="SEAT",
                    subject_ref=sid,
                    reason=f"unknown role {role!r}",
                    http_status=403,
                )
            canonical_roles.append(norm)
        if candidate.activation == "ON_DEMAND":
            forbidden = [r for r in canonical_roles if r not in SECOND_SEAT_ALLOWED_ROLES]
            if forbidden:
                raise LafeRefusal(
                    "LAFE_SEAT_ROLE_FORBIDDEN",
                    phase="SEAT",
                    subject_ref=sid,
                    reason=f"on-demand seats are restricted to {list(SECOND_SEAT_ALLOWED_ROLES)}; forbidden={forbidden}",
                    http_status=403,
                )

        normalized = Seat(
            seat_id=sid,
            label=str(candidate.label),
            harness=str(candidate.harness),
            activation=candidate.activation,
            resident=expected_resident,
            allowed_roles=tuple(dict.fromkeys(canonical_roles)),
            paper_only=candidate.paper_only,
            on_demand=candidate.on_demand,
            notes=str(candidate.notes),
        )
        self._seats[sid] = normalized
        try:
            self._validate_budget()
        except LafeRefusal:
            self._seats.pop(sid, None)
            raise
        return normalized

    def register_self_hosted_service(self, name: str = "") -> None:
        raise LafeRefusal(
            "LAFE_SELF_HOSTED_FORBIDDEN",
            phase="SEAT",
            subject_ref=str(name) if name else "self_hosted_service",
            reason="LAFE self-hosted services must remain 0; registration refused",
            http_status=403,
        )

    add_self_hosted_service = register_self_hosted_service

    def authorize_dispatch(self, seat_id: str | int, role: str) -> dict[str, Any]:
        """Authorize a dispatch role for a seat, fail-closed with typed refusals."""
        seat = self.get(seat_id)
        role_norm = normalize_role(role)
        role_display = role_norm or (str(role).strip().upper() if role is not None else "")
        if seat.paper_only:
            raise LafeRefusal(
                "LAFE_SEAT_PAPER_ONLY",
                phase="DISPATCH",
                subject_ref=seat.seat_id,
                reason=f"seat {seat.seat_id} ({seat.label}) is paper-only and cannot be dispatched",
                http_status=403,
            )
        if not role_norm or role_norm not in seat.allowed_roles:
            raise LafeRefusal(
                "LAFE_SEAT_ROLE_FORBIDDEN",
                phase="DISPATCH",
                subject_ref=seat.seat_id,
                reason=(
                    f"seat {seat.seat_id} ({seat.activation}) is not authorized for role "
                    f"{role_display or '<empty>'}; allowed={list(seat.allowed_roles)}"
                ),
                http_status=403,
                details={
                    "requested_role": role_display,
                    "allowed_roles": list(seat.allowed_roles),
                },
            )
        return {
            "schema": "LAFE-DISPATCH-AUTHORIZATION/1",
            "claim_ceiling": CLAIM_CEILING,
            "authorized": True,
            "seat_id": seat.seat_id,
            "label": seat.label,
            "harness": seat.harness,
            "role": role_norm,
            "resident": seat.resident,
            "on_demand": seat.on_demand,
            "paper_only": False,
            "real_token": False,
            "credential_material": "NONE",
        }

    authorize = authorize_dispatch

    def is_dispatchable(self, seat_id: str | int, role: str) -> bool:
        try:
            self.authorize_dispatch(seat_id, role)
            return True
        except LafeRefusal:
            return False

    def resident_budget(self) -> dict[str, Any]:
        return resident_budget(self)

    def snapshot(self) -> dict[str, Any]:
        budget = resident_budget(self)
        return {
            "schema": SCHEMA_SEAT_REGISTRY,
            "claim_ceiling": CLAIM_CEILING,
            "seats": self.list_seats(),
            "lafe_resident": self.lafe_resident,
            "lafe_resident_cap": LAFE_RESIDENT_CAP,
            "other_resident": self._other_resident,
            "total_resident": self.total_resident,
            "total_resident_cap": TOTAL_RESIDENT_CAP,
            "phase1_plan": PHASE1_PLAN,
            "self_hosted_services": self._self_hosted_services,
            "self_hosted_services_cap": SELF_HOSTED_SERVICES_CAP,
            "resident_budget": budget,
        }

    to_dict = snapshot


def resident_budget(
    registry: SeatRegistry | None = None,
    *,
    other_resident: int = 0,
    self_hosted_services: int = 0,
) -> dict[str, Any]:
    """Report resident/self-hosted budget status.

    Default (no registry) reflects LAFE's first seat: 1 resident, 0 self-hosted.
    ``phase1_plan`` is the paper plan of 3 (IOEL<=2 + LAFE<=1), not a runtime
    claim; total resident cap is 4.
    """
    if registry is not None:
        lafe_resident = registry.lafe_resident
        other = registry.other_resident
    else:
        lafe_resident = 1
        other = int(other_resident) if isinstance(other_resident, int) and not isinstance(other_resident, bool) else 0
    if isinstance(self_hosted_services, bool) or not isinstance(self_hosted_services, int):
        self_hosted = 0
    else:
        self_hosted = self_hosted_services

    violations: list[str] = []
    if lafe_resident > LAFE_RESIDENT_CAP:
        violations.append("LAFE_RESIDENT_CAP_EXCEEDED")
    total_resident = lafe_resident + other
    if total_resident > TOTAL_RESIDENT_CAP:
        violations.append("LAFE_TOTAL_RESIDENT_CAP_EXCEEDED")
    if self_hosted > SELF_HOSTED_SERVICES_CAP:
        violations.append("LAFE_SELF_HOSTED_FORBIDDEN")

    return {
        "schema": "LAFE-RESIDENT-BUDGET/1",
        "claim_ceiling": CLAIM_CEILING,
        "lafe_resident": lafe_resident,
        "lafe_resident_cap": LAFE_RESIDENT_CAP,
        "lafe_resident_ok": lafe_resident <= LAFE_RESIDENT_CAP,
        "other_resident": other,
        "total_resident": total_resident,
        "total_resident_cap": TOTAL_RESIDENT_CAP,
        "total_resident_ok": total_resident <= TOTAL_RESIDENT_CAP,
        "phase1_plan": PHASE1_PLAN,
        "self_hosted_services": self_hosted,
        "self_hosted_services_cap": SELF_HOSTED_SERVICES_CAP,
        "self_hosted_services_ok": self_hosted <= SELF_HOSTED_SERVICES_CAP,
        "ok": not violations,
        "within_budget": not violations,
        "violations": violations,
    }


# ---------------------------------------------------------------------------
# Quota ledger
# ---------------------------------------------------------------------------

POOL_ALIASES: dict[str, str] = {
    "daily": "daily",
    "daily_pool": "daily",
    "日常": "daily",
    "日常工單": "daily",
    "日常工单": "daily",
    "checker": "checker",
    "checker_rca": "checker",
    "checker_pool": "checker",
    "checker+rcs": "checker",
    "checker_rca_pool": "checker",
    "trial": "trial",
    "trial_rsi": "trial",
    "trial_pool": "trial",
    "trial_rsi_pool": "trial",
    "試驗": "trial",
    "试验": "trial",
    "reserve": "reserve",
    "closing": "reserve",
    "closing_reserve": "reserve",
    "reserve_pool": "reserve",
    "close_reserve": "reserve",
    "結案": "reserve",
    "结案": "reserve",
}


def _canonical_pool(pool: Any) -> str:
    if not isinstance(pool, str) or not pool.strip():
        raise LafeRefusal(
            "LAFE_POOL_UNKNOWN",
            phase="QUOTA",
            subject_ref=str(pool),
            reason="pool must be one of daily/checker/trial/reserve",
            http_status=400,
        )
    key = pool.strip().lower().replace("-", "_").replace(" ", "_").replace("/", "_")
    if key in POOL_ALIASES:
        return POOL_ALIASES[key]
    raise LafeRefusal(
        "LAFE_POOL_UNKNOWN",
        phase="QUOTA",
        subject_ref=pool,
        reason=f"unknown quota pool {pool!r}; expected daily/checker/trial/reserve",
        http_status=400,
    )


def _positive_amount(value: Any, *, phase: str, subject_ref: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise LafeRefusal(
            "LAFE_AMOUNT_INVALID",
            phase=phase,
            subject_ref=subject_ref,
            reason="amount must be a positive finite number",
            http_status=400,
        )
    amount = float(value)
    if not math.isfinite(amount) or amount <= 0:
        raise LafeRefusal(
            "LAFE_AMOUNT_INVALID",
            phase=phase,
            subject_ref=subject_ref,
            reason="amount must be a positive finite number",
            http_status=400,
        )
    return amount


def _r(value: float) -> float:
    return round(float(value), 9)


class QuotaLedger:
    """Weekly quota pools with hard reserve, off-peak trial and typed 429s.

    Pools (weekly, sum 100):
      * daily   55 — may borrow from trial off-peak, recorded as repayable debt
      * checker 20 — checker / RCA
      * trial   15 — trial / RSI, off-peak only, never borrows reserve
      * reserve 10 — closing reserve, hard-locked, never spendable or borrowable
    """

    def __init__(
        self,
        allocations: Mapping[str, Any] | None = None,
        *,
        breaker_request_limit: int = 12,
    ) -> None:
        if (
            isinstance(breaker_request_limit, bool)
            or not isinstance(breaker_request_limit, int)
            or breaker_request_limit < 1
        ):
            raise LafeRefusal(
                "LAFE_BREAKER_CONFIG_INVALID",
                phase="QUOTA",
                subject_ref="breaker_request_limit",
                reason="breaker_request_limit must be a positive integer",
                http_status=400,
            )
        base: dict[str, float] = {name: float(limit) for name, limit in WEEKLY_POOL.items()}
        if allocations is not None:
            if not isinstance(allocations, Mapping):
                raise LafeRefusal(
                    "LAFE_POOL_CONFIG_INVALID",
                    phase="QUOTA",
                    subject_ref="allocations",
                    reason="allocations must be a mapping",
                    http_status=400,
                )
            for raw_name, raw_value in allocations.items():
                canon = _canonical_pool(raw_name)
                amt = _positive_amount(raw_value, phase="QUOTA", subject_ref="allocations")
                base[canon] = amt
        self.allocations: dict[str, float] = dict(base)
        self.pools: dict[str, dict[str, Any]] = {
            name: {
                "limit": base[name],
                "remaining": base[name],
                "spent": 0.0,
                "lent_out": 0.0,
                "locked": name == "reserve",
            }
            for name in ("daily", "checker", "trial", "reserve")
        }
        self.breaker_request_limit = breaker_request_limit
        self.requests: dict[str, int] = {}
        self.breaker_open: dict[str, bool] = {}
        self.daily_to_trial_debt: float = 0.0
        self.entries: list[dict[str, Any]] = []
        self.borrow_events: list[dict[str, Any]] = []
        self.repayments: list[dict[str, Any]] = []
        self.deferred_daily_repayment: float = 0.0
        self._seq = 0

    # -- properties / helpers --------------------------------------------

    @property
    def reserve_untouched(self) -> bool:
        reserve = self.pools["reserve"]
        return (
            reserve["spent"] == 0
            and reserve["lent_out"] == 0
            and reserve["remaining"] == reserve["limit"]
        )

    @property
    def debt_outstanding(self) -> float:
        return _r(self.daily_to_trial_debt)

    def _next_seq(self) -> int:
        self._seq += 1
        return self._seq

    def remaining(self, pool: str | None = None) -> Any:
        if pool is None:
            return {name: _r(data["remaining"]) for name, data in self.pools.items()}
        canon = _canonical_pool(pool)
        return _r(self.pools[canon]["remaining"])

    def _raise_quota_429(self, pool: str, requested: float, available: float) -> None:
        raise LafeRefusal(
            "LAFE_QUOTA_EXCEEDED_429",
            phase="QUOTA",
            subject_ref=pool,
            reason=(
                f"weekly pool '{pool}' cannot cover requested {_r(requested)} "
                f"(available {_r(available)}); typed 429 stops dispatch until reset"
            ),
            retryable=False,
            http_status=HTTP_TOO_MANY_REQUESTS,
            resets_at="WEEK_WINDOW_RESET",
            details={
                "pool": pool,
                "requested": _r(requested),
                "available": _r(available),
                "shortfall": _r(max(0.0, requested - available)),
            },
        )

    def _check_breaker(self, workorder_id: Any) -> str | None:
        if workorder_id is None:
            return None
        key = str(workorder_id)
        used = self.requests.get(key, 0)
        limit = self.breaker_request_limit
        if used >= limit:
            self.breaker_open[key] = True
            raise LafeRefusal(
                "LAFE_BREAKER_OPEN_429",
                phase="QUOTA",
                subject_ref=key,
                reason=(
                    f"request-count circuit breaker open for workorder {key}: "
                    f"{used}/{limit} requests already issued"
                ),
                retryable=False,
                http_status=HTTP_TOO_MANY_REQUESTS,
                resets_at="BREAKER_MANUAL_RESET_OR_NEW_WORKORDER",
                details={"workorder_id": key, "requests": used, "limit": limit},
            )
        self.requests[key] = used + 1
        return key

    # -- charging ---------------------------------------------------------

    def charge(
        self,
        pool: str,
        amount: int | float,
        *,
        off_peak: bool = False,
        workorder_id: str | None = None,
        subject_ref: str = "",
        request_id: str | None = None,
    ) -> dict[str, Any]:
        """Charge ``amount`` against ``pool`` or raise a typed refusal/429.

        All checks are performed before balances mutate, so a refused charge
        leaves quota balances untouched (the request-count breaker still counts
        the attempt when ``workorder_id`` is given).
        """
        canonical = _canonical_pool(pool)
        amt = _positive_amount(amount, phase="QUOTA", subject_ref=canonical)
        key = self._check_breaker(workorder_id)

        if canonical == "reserve":
            raise LafeRefusal(
                "LAFE_RESERVE_UNTOUCHABLE",
                phase="QUOTA",
                subject_ref="reserve",
                reason="closing reserve (10) is hard-reserved; it cannot be spent or borrowed",
                retryable=False,
                http_status=403,
                details={"requested": _r(amt), "reserve": _r(self.pools["reserve"]["remaining"])},
            )

        daily = self.pools["daily"]
        trial = self.pools["trial"]
        target = self.pools[canonical]
        borrow = 0.0
        daily_draw = 0.0

        if canonical == "trial":
            if off_peak is not True:
                raise LafeRefusal(
                    "LAFE_TRIAL_OFF_PEAK_ONLY",
                    phase="QUOTA",
                    subject_ref="trial",
                    reason="trial/RSI pool (15) may only be used off-peak",
                    retryable=True,
                    http_status=403,
                    details={"requested": _r(amt), "off_peak": False},
                )
            if amt > target["remaining"] + 1e-9:
                self._raise_quota_429("trial", amt, target["remaining"])
        elif canonical == "daily":
            if amt <= target["remaining"] + 1e-9:
                pass
            else:
                shortfall = amt - target["remaining"]
                if shortfall > trial["remaining"] + 1e-9:
                    self._raise_quota_429("daily", amt, target["remaining"] + trial["remaining"])
                if off_peak is not True:
                    raise LafeRefusal(
                        "LAFE_TRIAL_OFF_PEAK_ONLY",
                        phase="QUOTA",
                        subject_ref="daily",
                        reason=(
                            "daily pool shortfall requires borrowing the trial pool, "
                            "which is allowed off-peak only"
                        ),
                        retryable=True,
                        http_status=403,
                        details={
                            "requested": _r(amt),
                            "daily_remaining": _r(target["remaining"]),
                            "shortfall": _r(shortfall),
                        },
                    )
                borrow = shortfall
        else:  # checker
            if amt > target["remaining"] + 1e-9:
                self._raise_quota_429(canonical, amt, target["remaining"])

        seq = self._next_seq()
        if canonical == "daily":
            daily_draw = min(target["remaining"], amt)
            target["remaining"] = _r(max(0.0, target["remaining"] - daily_draw))
            target["spent"] = _r(target["spent"] + daily_draw)
            if borrow > 1e-9:
                trial["remaining"] = _r(max(0.0, trial["remaining"] - borrow))
                trial["lent_out"] = _r(float(trial.get("lent_out", 0.0)) + borrow)
                self.daily_to_trial_debt = _r(self.daily_to_trial_debt + borrow)
                self.borrow_events.append(
                    {
                        "seq": seq,
                        "workorder_id": key,
                        "subject_ref": subject_ref,
                        "request_id": request_id,
                        "amount": _r(borrow),
                        "off_peak": True,
                        "debt_outstanding_after": _r(self.daily_to_trial_debt),
                    }
                )
        else:
            target["remaining"] = _r(max(0.0, target["remaining"] - amt))
            target["spent"] = _r(target["spent"] + amt)

        entry = {
            "seq": seq,
            "type": "CHARGE",
            "pool": canonical,
            "amount": _r(amt),
            "daily_draw": _r(daily_draw),
            "borrowed_from_trial": _r(borrow),
            "off_peak": off_peak is True,
            "workorder_id": key,
            "subject_ref": subject_ref,
            "request_id": request_id,
        }
        self.entries.append(entry)
        return {
            "schema": "LAFE-QUOTA-CHARGE/1",
            "claim_ceiling": CLAIM_CEILING,
            "ok": True,
            "pool": canonical,
            "amount": _r(amt),
            "off_peak": off_peak is True,
            "daily_draw": _r(daily_draw),
            "borrowed_from_trial": _r(borrow),
            "debt_outstanding": _r(self.daily_to_trial_debt),
            "remaining": self.remaining(),
            "reserve_untouched": self.reserve_untouched,
            "workorder_id": key,
            "subject_ref": subject_ref,
            "request_id": request_id,
        }

    def spend(self, pool: str, amount: int | float, **kwargs: Any) -> dict[str, Any]:
        return self.charge(pool, amount, **kwargs)

    def consume(self, pool: str, amount: int | float, **kwargs: Any) -> dict[str, Any]:
        return self.charge(pool, amount, **kwargs)

    def draw(self, pool: str, amount: int | float, **kwargs: Any) -> dict[str, Any]:
        return self.charge(pool, amount, **kwargs)

    # -- debt repayment ---------------------------------------------------

    def repay_trial(self, amount: int | float, *, workorder_id: str | None = None) -> dict[str, Any]:
        """Repay outstanding daily->trial debt.

        Unspent daily units are used first; any remainder is scheduled against
        the next weekly daily allocation (tracked as ``deferred_daily_repayment``
        and deducted by :meth:`rollover_week`).  The repayment is always booked
        in ``repayments`` and the trial pool's lent capacity is restored.
        """
        amt = _positive_amount(amount, phase="QUOTA", subject_ref="trial_repayment")
        debt = self.daily_to_trial_debt
        if debt <= 1e-9:
            raise LafeRefusal(
                "LAFE_NO_TRIAL_DEBT",
                phase="QUOTA",
                subject_ref="daily",
                reason="no outstanding daily->trial debt to repay",
                http_status=409,
            )
        if amt > debt + 1e-9:
            raise LafeRefusal(
                "LAFE_REPAYMENT_EXCEEDS_DEBT",
                phase="QUOTA",
                subject_ref="daily",
                reason=f"repayment {_r(amt)} exceeds outstanding debt {_r(debt)}",
                http_status=409,
            )
        daily = self.pools["daily"]
        trial = self.pools["trial"]
        from_current = min(amt, float(daily["remaining"]))
        from_next = amt - from_current
        if from_current > 1e-9:
            daily["remaining"] = _r(max(0.0, daily["remaining"] - from_current))
        if from_next > 1e-9:
            self.deferred_daily_repayment = _r(self.deferred_daily_repayment + from_next)
        cap = _r(trial["limit"] - trial["spent"])
        trial["remaining"] = _r(min(cap, trial["remaining"] + amt))
        trial["lent_out"] = _r(max(0.0, float(trial.get("lent_out", 0.0)) - amt))
        self.daily_to_trial_debt = _r(max(0.0, self.daily_to_trial_debt - amt))
        seq = self._next_seq()
        repayment = {
            "seq": seq,
            "source": "DAILY_UNSPENT" if from_next <= 1e-9 else ("NEXT_WEEKLY_ALLOCATION" if from_current <= 1e-9 else "DAILY_UNSPENT+NEXT_WEEKLY_ALLOCATION"),
            "amount": _r(amt),
            "from_daily_unspent": _r(from_current),
            "from_next_weekly_allocation": _r(from_next),
            "workorder_id": str(workorder_id) if workorder_id is not None else None,
            "debt_outstanding_after": _r(self.daily_to_trial_debt),
        }
        self.repayments.append(repayment)
        self.entries.append({"type": "REPAY_TRIAL", **repayment})
        return {
            "schema": "LAFE-QUOTA-REPAY/1",
            "claim_ceiling": CLAIM_CEILING,
            "ok": True,
            "repaid": _r(amt),
            "from_daily_unspent": _r(from_current),
            "from_next_weekly_allocation": _r(from_next),
            "deferred_daily_repayment": _r(self.deferred_daily_repayment),
            "debt_outstanding": _r(self.daily_to_trial_debt),
            "remaining": self.remaining(),
            "reserve_untouched": self.reserve_untouched,
        }

    def rollover_week(self) -> dict[str, Any]:
        """Reset weekly pools; settle any outstanding debt from new daily allocation."""
        old_debt = self.daily_to_trial_debt
        deferred = self.deferred_daily_repayment
        for data in self.pools.values():
            data["remaining"] = data["limit"]
            data["spent"] = 0.0
            data["lent_out"] = 0.0
        self.deferred_daily_repayment = 0.0
        daily = self.pools["daily"]
        if deferred > 1e-9:
            paid_now = min(deferred, daily["limit"])
            daily["remaining"] = _r(daily["remaining"] - paid_now)
            daily["spent"] = _r(daily["spent"] + paid_now)
        repaid = 0.0
        if old_debt > 1e-9:
            repaid = min(old_debt, daily["limit"])
            daily["remaining"] = _r(daily["remaining"] - repaid)
            daily["spent"] = _r(daily["spent"] + repaid)
            self.daily_to_trial_debt = 0.0
            seq = self._next_seq()
            repayment = {
                "seq": seq,
                "source": "WEEKLY_DAILY_ALLOCATION",
                "amount": _r(repaid),
                "workorder_id": None,
                "debt_outstanding_after": 0.0,
            }
            self.repayments.append(repayment)
            self.entries.append({"type": "REPAY_TRIAL", **repayment})
        return {
            "schema": "LAFE-QUOTA-ROLLOVER/1",
            "claim_ceiling": CLAIM_CEILING,
            "ok": True,
            "repaid_from_daily_allocation": _r(repaid),
            "repaid_from_deferred": _r(deferred),
            "debt_outstanding": _r(self.daily_to_trial_debt),
            "remaining": self.remaining(),
            "reserve_untouched": self.reserve_untouched,
        }

    def reset_breaker(self, workorder_id: str | None = None) -> None:
        """Explicit breaker reset (manual/operator action; not automatic)."""
        if workorder_id is None:
            self.requests.clear()
            self.breaker_open.clear()
            return
        key = str(workorder_id)
        self.requests.pop(key, None)
        self.breaker_open.pop(key, None)

    def breaker_state(self, workorder_id: str) -> dict[str, Any]:
        key = str(workorder_id)
        used = self.requests.get(key, 0)
        return {
            "workorder_id": key,
            "requests": used,
            "limit": self.breaker_request_limit,
            "open": used >= self.breaker_request_limit or bool(self.breaker_open.get(key)),
        }

    def snapshot(self) -> dict[str, Any]:
        return {
            "schema": SCHEMA_QUOTA_LEDGER,
            "claim_ceiling": CLAIM_CEILING,
            "weekly_pool": dict(WEEKLY_POOL),
            "allocations": dict(self.allocations),
            "pools": copy.deepcopy(self.pools),
            "reserve_locked": True,
            "reserve_untouched": self.reserve_untouched,
            "daily_to_trial_debt": _r(self.daily_to_trial_debt),
            "debt_outstanding": _r(self.daily_to_trial_debt),
            "deferred_daily_repayment": _r(self.deferred_daily_repayment),
            "entries": copy.deepcopy(self.entries),
            "borrow_events": copy.deepcopy(self.borrow_events),
            "repayments": copy.deepcopy(self.repayments),
            "breaker": {
                "request_limit": self.breaker_request_limit,
                "requests": dict(self.requests),
                "open": sorted([key for key, val in self.breaker_open.items() if val]),
            },
        }

    to_dict = snapshot


# ---------------------------------------------------------------------------
# MeasureFour
# ---------------------------------------------------------------------------


class MeasureFour:
    """The only allowed measurement record: exactly four numeric fields.

    Extra keys (e.g. SAF, COR, lambda, tokens, ...) are refused with a typed
    ``LAFE_MEASURE_FOUR_EXTRA_FIELD`` refusal; missing/invalid values also fail
    closed.  Instances are immutable snapshots.
    """

    KEYS = MEASURE_FOUR_KEYS

    def __init__(self, values: Mapping[str, Any] | None = None, **kwargs: Any) -> None:
        if values is None:
            data: dict[str, Any] = dict(kwargs)
        else:
            if not isinstance(values, Mapping):
                raise LafeRefusal(
                    "LAFE_MEASURE_FOUR_INVALID",
                    phase="MEASURE",
                    subject_ref="MEASURE_FOUR",
                    reason="measurement payload must be a mapping of the four allowed keys",
                    http_status=400,
                )
            data = dict(values)
            if kwargs:
                data.update(kwargs)

        extra = sorted(str(key) for key in data.keys() if key not in MEASURE_FOUR_KEYS)
        if extra:
            raise LafeRefusal(
                "LAFE_MEASURE_FOUR_EXTRA_FIELD",
                phase="MEASURE",
                subject_ref="MEASURE_FOUR",
                reason=f"only {list(MEASURE_FOUR_KEYS)} are allowed; extra fields refused: {extra}",
                retryable=False,
                http_status=400,
                details={"extra_fields": extra},
            )
        missing = [key for key in MEASURE_FOUR_KEYS if key not in data]
        if missing:
            raise LafeRefusal(
                "LAFE_MEASURE_FOUR_MISSING_FIELD",
                phase="MEASURE",
                subject_ref="MEASURE_FOUR",
                reason=f"missing required measurement fields: {missing}",
                http_status=400,
                details={"missing_fields": missing},
            )

        cleaned: dict[str, Any] = {}
        for key in MEASURE_FOUR_KEYS:
            raw = data[key]
            if isinstance(raw, bool) or not isinstance(raw, (int, float)):
                raise LafeRefusal(
                    "LAFE_MEASURE_FOUR_VALUE_INVALID",
                    phase="MEASURE",
                    subject_ref="MEASURE_FOUR",
                    reason=f"field {key!r} must be a non-negative finite number",
                    http_status=400,
                )
            number = float(raw)
            if not math.isfinite(number) or number < 0:
                raise LafeRefusal(
                    "LAFE_MEASURE_FOUR_VALUE_INVALID",
                    phase="MEASURE",
                    subject_ref="MEASURE_FOUR",
                    reason=f"field {key!r} must be a non-negative finite number",
                    http_status=400,
                )
            if key == "wall_hits":
                if not number.is_integer():
                    raise LafeRefusal(
                        "LAFE_MEASURE_FOUR_VALUE_INVALID",
                        phase="MEASURE",
                        subject_ref="MEASURE_FOUR",
                        reason="wall_hits must be a whole non-negative count",
                        http_status=400,
                    )
                cleaned[key] = int(number)
            else:
                cleaned[key] = int(raw) if isinstance(raw, int) else float(raw)
        self._values = cleaned

    @property
    def values(self) -> dict[str, Any]:
        return dict(self._values)

    def as_dict(self) -> dict[str, Any]:
        return dict(self._values)

    to_dict = as_dict

    def __getitem__(self, key: str) -> Any:
        return self._values[key]

    def get(self, key: str, default: Any = None) -> Any:
        return self._values.get(key, default)

    def items(self) -> Any:
        return self._values.items()

    def keys(self) -> Any:
        return self._values.keys()

    def values_view(self) -> Any:
        return self._values.values()

    def __eq__(self, other: object) -> bool:
        if isinstance(other, MeasureFour):
            return self._values == other._values
        if isinstance(other, Mapping):
            return self._values == dict(other)
        return NotImplemented

    def __repr__(self) -> str:  # pragma: no cover - debugging helper
        return f"MeasureFour({self._values!r})"

    @classmethod
    def validate_mapping(cls, values: Mapping[str, Any]) -> dict[str, Any]:
        return cls(values).as_dict()


# ---------------------------------------------------------------------------
# Promotion / retirement gates (UNKNOWN is first-class; never auto-PASS)
# ---------------------------------------------------------------------------

_CAR_KEYS = ("CAR", "car", "car_ratio", "cost_amplification_ratio", "CAR_ratio")
_HANDLING_KEYS = (
    "checker_handling_minutes",
    "checker_minutes",
    "handling_minutes",
    "checker_handling_min",
    "checker_handling_minutes_value",
)
_INTERCEPT_KEYS = (
    "intercepted_real_defects",
    "real_defects_intercepted",
    "true_defects_intercepted",
    "defects_intercepted",
    "intercepted_defects",
    "real_defect_intercepts",
    "checker_intercepted_real_defects",
    "blocked_real_defects",
    "real_defects_blocked",
    "intercepts",
)
_INTERCEPT_BOOL_KEYS = ("real_defect_detected", "is_real_defect", "real_defect", "blocked_real_defect")
_INTERCEPT_VERDICT_KEYS = (
    "checker_verdict",
    "checker_finding",
    "finding",
    "verdict",
    "checker_outcome",
    "outcome",
)
_TRUE_DEFECT_TOKENS = {
    "REAL_DEFECT",
    "TRUE_DEFECT",
    "INTERCEPTED",
    "INTERCEPTED_REAL_DEFECT",
    "BLOCKED_REAL_DEFECT",
    "CONFIRMED_REAL_DEFECT",
    "REAL_DEFECT_INTERCEPTED",
}
_NO_DEFECT_TOKENS = {
    "NO_DEFECT",
    "NO_REAL_DEFECT",
    "FALSE_ALARM",
    "NOT_A_DEFECT",
    "NONE",
    "PASS",
    "CLEAN",
}
_RECORD_LIST_KEYS = ("records", "metrics", "items", "measurements", "workorders", "samples", "entries")
_SUMMARY_N_KEYS = ("n", "N", "sample_size", "count", "samples")
_SUMMARY_CAR_KEYS = ("CAR", "car", "car_mean", "mean_CAR", "mean_car", "car_ratio")
_SUMMARY_MEDIAN_KEYS = (
    "checker_handling_minutes_median",
    "median_checker_handling_minutes",
    "handling_minutes_median",
    "median_handling_minutes",
    "checker_median_minutes",
    "checker_handling_minutes",
)
_SUMMARY_INTERCEPT_KEYS = _INTERCEPT_KEYS + ("intercepted_real_defect_count", "real_defects_blocked")


def _is_number(value: Any) -> bool:
    return (
        not isinstance(value, bool)
        and isinstance(value, (int, float))
        and math.isfinite(float(value))
    )


def _as_count(value: Any) -> int | None:
    if isinstance(value, bool):
        return int(value)
    if _is_number(value):
        number = float(value)
        if number >= 0 and number.is_integer():
            return int(number)
        return None
    if isinstance(value, (list, tuple)):
        return len(value)
    return None


def _record_intercept(record: Mapping[str, Any]) -> int | None:
    for key in _INTERCEPT_KEYS:
        if key in record:
            count = _as_count(record.get(key))
            if count is not None:
                return count
    for key in _INTERCEPT_BOOL_KEYS:
        if key in record and isinstance(record.get(key), bool):
            return 1 if record.get(key) else 0
    for key in _INTERCEPT_VERDICT_KEYS:
        val = record.get(key)
        if isinstance(val, str):
            token = val.strip().upper().replace("-", "_").replace(" ", "_")
            if token in _TRUE_DEFECT_TOKENS:
                return 1
            if token in _NO_DEFECT_TOKENS:
                return 0
    return None


def _normalize_record(raw: Any) -> dict[str, Any] | None:
    if isinstance(raw, MeasureFour):
        return raw.as_dict()
    if not isinstance(raw, Mapping):
        return None
    merged = dict(raw)
    for nested_key in ("measure", "metrics", "four", "measure_four", "values"):
        nested = merged.get(nested_key)
        if isinstance(nested, MeasureFour):
            inner = nested.as_dict()
        elif isinstance(nested, Mapping):
            inner = dict(nested)
        else:
            continue
        for key, value in merged.items():
            if key != nested_key and key not in inner:
                inner[key] = value
        merged = inner
        break
    return merged


def _first_present(mapping: Mapping[str, Any], keys: Sequence[str]) -> tuple[Any, str | None]:
    for key in keys:
        if key in mapping and mapping[key] is not None:
            return mapping[key], key
    return None, None


def _summary_value(summary: Mapping[str, Any], keys: Sequence[str]) -> tuple[Any, str | None]:
    value, key = _first_present(summary, keys)
    if key is not None:
        return value, key
    for nested_key in ("summary", "aggregate", "metrics", "totals"):
        nested = summary.get(nested_key)
        if isinstance(nested, Mapping):
            value, key = _first_present(nested, keys)
            if key is not None:
                return value, f"{nested_key}.{key}"
    return None, None


def _mean_or_none(value: Any) -> float | None:
    if _is_number(value):
        return float(value)
    if isinstance(value, (list, tuple)) and value and all(_is_number(v) for v in value):
        return sum(float(v) for v in value) / len(value)
    return None


def _median_or_none(value: Any) -> float | None:
    if _is_number(value):
        return float(value)
    if isinstance(value, (list, tuple)) and value and all(_is_number(v) for v in value):
        return float(statistics.median(float(v) for v in value))
    return None


def _summarize_generation(source: Any) -> dict[str, Any]:
    """Extract n / CAR / median / intercepts from records or a summary mapping."""
    missing: list[str] = []
    notes: list[str] = []
    records: list[Any] | None = None
    summary: Mapping[str, Any] = {}

    if isinstance(source, MeasureFour):
        records = [source]
    elif isinstance(source, Mapping):
        summary = source
        for key in _RECORD_LIST_KEYS:
            candidate = source.get(key)
            if isinstance(candidate, (list, tuple)):
                records = list(candidate)
                break
    elif isinstance(source, (list, tuple)):
        records = list(source)
    else:
        return {
            "n": None,
            "car": None,
            "median": None,
            "intercepts": None,
            "missing": ["input"],
            "notes": ["unsupported gate input type"],
        }

    normalized_records: list[dict[str, Any]] = []
    if records is not None:
        for idx, raw in enumerate(records):
            rec = _normalize_record(raw)
            if rec is None:
                notes.append(f"record[{idx}] invalid")
                missing.append(f"record[{idx}]")
                continue
            normalized_records.append(rec)

    # n ------------------------------------------------------------------
    explicit_n, n_key = _summary_value(summary, _SUMMARY_N_KEYS) if summary else (None, None)
    n: int | None = None
    if explicit_n is not None:
        n = _as_count(explicit_n)
        if n is None:
            missing.append("n")
        elif notes:
            # invalid records still count toward n only if explicit n is given
            pass
    if records is not None:
        record_count = len(records)
        if n is None and not explicit_n is not None:
            n = record_count
        elif n is not None and n != record_count:
            missing.append("n")
            notes.append(f"explicit n={n} differs from records count={record_count}")
    if n is None and "n" not in missing and not any(item.startswith("record[") for item in missing):
        missing.append("n")
    if n is None and any(item.startswith("record[") for item in missing):
        if "n" not in missing:
            missing.append("n")

    # CAR ----------------------------------------------------------------
    car: float | None = None
    explicit_car, car_key = _summary_value(summary, _SUMMARY_CAR_KEYS) if summary else (None, None)
    if explicit_car is not None:
        car = _mean_or_none(explicit_car)
        if car is None:
            missing.append("CAR")
    elif normalized_records:
        car_values: list[float] = []
        car_ok = bool(normalized_records)
        for rec in normalized_records:
            raw_car, _ = _first_present(rec, _CAR_KEYS)
            if not _is_number(raw_car):
                car_ok = False
                break
            car_values.append(float(raw_car))
        if car_ok and car_values:
            car = sum(car_values) / len(car_values)
        else:
            missing.append("CAR")
    elif "CAR" not in missing:
        missing.append("CAR")

    # Median handling minutes -------------------------------------------
    median: float | None = None
    explicit_median, median_key = _summary_value(summary, _SUMMARY_MEDIAN_KEYS) if summary else (None, None)
    if explicit_median is not None:
        median = _median_or_none(explicit_median)
        if median is None:
            missing.append("checker_handling_minutes_median")
    elif normalized_records:
        handling_values: list[float] = []
        handling_ok = bool(normalized_records)
        for rec in normalized_records:
            raw_handling, _ = _first_present(rec, _HANDLING_KEYS)
            if not _is_number(raw_handling):
                handling_ok = False
                break
            handling_values.append(float(raw_handling))
        if handling_ok and handling_values:
            median = float(statistics.median(handling_values))
        else:
            missing.append("checker_handling_minutes_median")
    elif "checker_handling_minutes_median" not in missing:
        missing.append("checker_handling_minutes_median")

    # Intercepted real defects ------------------------------------------
    intercepts: float | None = None
    explicit_intercepts, intercept_key = (
        _summary_value(summary, _SUMMARY_INTERCEPT_KEYS) if summary else (None, None)
    )
    if explicit_intercepts is not None:
        count = _as_count(explicit_intercepts)
        if count is None:
            missing.append("intercepted_real_defects")
        else:
            intercepts = float(count)
    elif normalized_records:
        per_record = [_record_intercept(rec) for rec in normalized_records]
        if any(value is not None for value in per_record):
            intercepts = float(sum(value or 0 for value in per_record))
        else:
            missing.append("intercepted_real_defects")
    elif "intercepted_real_defects" not in missing:
        missing.append("intercepted_real_defects")

    return {
        "n": n,
        "car": None if car is None else round(car, 9),
        "median": None if median is None else round(median, 9),
        "intercepts": None if intercepts is None else round(intercepts, 9),
        "missing": list(dict.fromkeys(missing)),
        "notes": notes,
    }


def promotion_gate(metrics20: Any) -> dict[str, Any]:
    """Promotion gate: n>=20, real defects intercepted>=3, CAR<=1.15, median<=15.

    All four conditions must hold for ``status == "PASS"`` (``promote=True``).
    Any missing evidence, insufficient sample, or unmet threshold yields
    ``status == "UNKNOWN"`` with ``promote=False`` — never PASS.
    """
    summary = _summarize_generation(metrics20)
    n = summary["n"]
    car = summary["car"]
    median = summary["median"]
    intercepts = summary["intercepts"]
    missing = list(summary["missing"])

    unmet: list[str] = []
    criteria: dict[str, dict[str, Any]] = {
        "n": {"value": n, "threshold": f">={PROMOTION_MIN_N}", "met": n is not None and n >= PROMOTION_MIN_N},
        "intercepted_real_defects": {
            "value": intercepts,
            "threshold": f">={PROMOTION_MIN_INTERCEPTS}",
            "met": intercepts is not None and intercepts >= PROMOTION_MIN_INTERCEPTS,
        },
        "CAR": {
            "value": car,
            "threshold": f"<={PROMOTION_MAX_CAR}",
            "met": car is not None and car <= PROMOTION_MAX_CAR + 1e-12,
        },
        "checker_handling_minutes_median": {
            "value": median,
            "threshold": f"<={PROMOTION_MAX_MEDIAN_MINUTES}",
            "met": median is not None and median <= PROMOTION_MAX_MEDIAN_MINUTES + 1e-12,
        },
    }
    for key, info in criteria.items():
        if info["value"] is None:
            if key not in missing:
                missing.append(key)
        elif not info["met"]:
            unmet.append(f"{key} unmet ({info['value']} not {info['threshold']})")

    missing = list(dict.fromkeys(missing))
    all_met = not missing and not unmet and n is not None and n >= PROMOTION_MIN_N
    status = "PASS" if all_met else "UNKNOWN"
    decision = "PROMOTE" if all_met else "UNKNOWN"
    reasons: list[str] = []
    if missing:
        reasons.append("missing/invalid evidence: " + ", ".join(missing))
    reasons.extend(unmet)
    if not all_met and not reasons:
        reasons.append("promotion criteria not all satisfied")

    return {
        "schema": SCHEMA_PROMOTION_GATE,
        "claim_ceiling": CLAIM_CEILING,
        "gate": "promotion",
        "status": status,
        "decision": decision,
        "promote": all_met,
        "promotion_eligible": all_met,
        "promotion_granted": all_met,
        "unknown": not all_met,
        "run": False,
        "sample_sufficient": n is not None and n >= PROMOTION_MIN_N,
        "n": n,
        "intercepted_real_defects": intercepts,
        "car": car,
        "CAR": car,
        "checker_handling_minutes_median": median,
        "median": median,
        "criteria": criteria,
        "missing": missing,
        "unmet": unmet,
        "reasons": reasons,
        "thresholds": {
            "min_n": PROMOTION_MIN_N,
            "min_intercepted_real_defects": PROMOTION_MIN_INTERCEPTS,
            "max_CAR": PROMOTION_MAX_CAR,
            "max_checker_handling_minutes_median": PROMOTION_MAX_MEDIAN_MINUTES,
        },
    }


def _retirement_sequence(two_gens: Any) -> list[Any] | None:
    if isinstance(two_gens, Mapping):
        for key in ("generations", "gens", "two_gens", "history"):
            value = two_gens.get(key)
            if isinstance(value, (list, tuple)):
                return list(value)
        values = list(two_gens.values())
        if len(values) == 2 and all(isinstance(v, (Mapping, list, tuple, MeasureFour)) for v in values):
            return values
        return None
    if isinstance(two_gens, (list, tuple)):
        return list(two_gens)
    return None


def retention_result_unknown(reason: str) -> dict[str, Any]:
    return {
        "schema": SCHEMA_RETIREMENT_GATE,
        "claim_ceiling": CLAIM_CEILING,
        "gate": "retirement",
        "status": "UNKNOWN",
        "decision": "UNKNOWN",
        "downgrade": False,
        "downgrade_second_seat": False,
        "second_seat_to_paper": False,
        "second_seat_mode_after": "UNCHANGED",
        "second_seat_resident_after": 0,
        "irreversible": False,
        "checker_retained": True,
        "checker_required_for_irreversible": True,
        "sample_sufficient": False,
        "unknown": True,
        "generations": [],
        "missing": [],
        "reasons": [reason],
    }


def retirement_gate(two_gens: Any) -> dict[str, Any]:
    """Retirement gate over two consecutive generations.

    Trigger: in both generations, n>=20 and CAR>1.15 and real-defect
    interception rate < 3/20.  On trigger the second seat is downgraded to
    paper permanently (irreversible) while checker is retained for
    irreversible workorders.  Insufficient samples -> UNKNOWN (never PASS).
    """
    sequence = _retirement_sequence(two_gens)
    if sequence is None or len(sequence) != 2:
        return retention_result_unknown("retirement gate requires exactly two generations")

    gen_details: list[dict[str, Any]] = []
    missing_all: list[str] = []
    sample_ok = True
    all_trigger = True

    for index, gen in enumerate(sequence):
        summary = _summarize_generation(gen)
        n = summary["n"]
        car = summary["car"]
        intercepts = summary["intercepts"]
        relevant_missing = []
        if n is None:
            relevant_missing.append("n")
        if car is None:
            relevant_missing.append("CAR")
        if intercepts is None:
            relevant_missing.append("intercepted_real_defects")
        if n is not None and n < PROMOTION_MIN_N:
            relevant_missing.append(f"n<{PROMOTION_MIN_N}")
        gen_sample_ok = n is not None and n >= PROMOTION_MIN_N and car is not None and intercepts is not None
        if not gen_sample_ok:
            sample_ok = False
        rate_per_20: float | None = None
        if n is not None and n > 0 and intercepts is not None:
            rate_per_20 = intercepts * 20.0 / float(n)
        car_gt = car is not None and car > RETIREMENT_MAX_CAR + 1e-12
        intercept_lt = rate_per_20 is not None and rate_per_20 < RETIREMENT_MAX_INTERCEPTS_PER_20 - 1e-12
        trigger = bool(gen_sample_ok and car_gt and intercept_lt)
        if not trigger:
            all_trigger = False
        if relevant_missing:
            missing_all.extend(f"generation[{index}]:{item}" for item in relevant_missing)
        gen_details.append(
            {
                "index": index,
                "n": n,
                "CAR": car,
                "intercepted_real_defects": intercepts,
                "intercept_rate_per_20": None if rate_per_20 is None else round(rate_per_20, 9),
                "car_gt_1_15": car_gt,
                "intercept_lt_3_per_20": intercept_lt,
                "sample_sufficient": gen_sample_ok,
                "trigger": trigger,
                "missing": relevant_missing,
            }
        )

    reasons: list[str] = []
    if not sample_ok:
        reasons.append(
            "sample insufficient for retirement decision (need both generations n>=20 with CAR and interception evidence)"
        )
        return {
            "schema": SCHEMA_RETIREMENT_GATE,
            "claim_ceiling": CLAIM_CEILING,
            "gate": "retirement",
            "status": "UNKNOWN",
            "decision": "UNKNOWN",
            "downgrade": False,
            "downgrade_second_seat": False,
            "second_seat_to_paper": False,
            "second_seat_mode_after": "UNCHANGED",
            "second_seat_resident_after": 0,
            "irreversible": False,
            "checker_retained": True,
            "checker_required_for_irreversible": True,
            "sample_sufficient": False,
            "unknown": True,
            "generations": gen_details,
            "missing": list(dict.fromkeys(missing_all)),
            "reasons": reasons,
        }

    if all_trigger:
        reasons.append(
            "two consecutive generations with CAR>1.15 and interception <3/20: "
            "second seat downgraded to paper (irreversible); checker retained for irreversible workorders"
        )
        return {
            "schema": SCHEMA_RETIREMENT_GATE,
            "claim_ceiling": CLAIM_CEILING,
            "gate": "retirement",
            "status": "DOWNGRADE",
            "decision": "SECOND_SEAT_TO_PAPER",
            "downgrade": True,
            "downgrade_second_seat": True,
            "second_seat_to_paper": True,
            "second_seat_mode_after": "PAPER_ONLY",
            "second_seat_resident_after": 0,
            "irreversible": True,
            "checker_retained": True,
            "checker_required_for_irreversible": True,
            "sample_sufficient": True,
            "unknown": False,
            "generations": gen_details,
            "missing": [],
            "reasons": reasons,
        }

    reasons.append("retirement trigger not met across both generations; second seat stays available on demand")
    return {
        "schema": SCHEMA_RETIREMENT_GATE,
        "claim_ceiling": CLAIM_CEILING,
        "gate": "retirement",
        "status": "KEEP",
        "decision": "KEEP",
        "downgrade": False,
        "downgrade_second_seat": False,
        "second_seat_to_paper": False,
        "second_seat_mode_after": "UNCHANGED",
        "second_seat_resident_after": 0,
        "irreversible": False,
        "checker_retained": True,
        "checker_required_for_irreversible": True,
        "sample_sufficient": True,
        "unknown": False,
        "generations": gen_details,
        "missing": [],
        "reasons": reasons,
    }


__all__ = [
    "SCHEMA_SEAT_REGISTRY",
    "SCHEMA_QUOTA_LEDGER",
    "SCHEMA_MEASURE_FOUR",
    "SCHEMA_PROMOTION_GATE",
    "SCHEMA_RETIREMENT_GATE",
    "LAFE_RESIDENT_CAP",
    "TOTAL_RESIDENT_CAP",
    "PHASE1_PLAN",
    "SELF_HOSTED_SERVICES_CAP",
    "WEEKLY_POOL",
    "WEEKLY_POOL_TOTAL",
    "MEASURE_FOUR_KEYS",
    "PROMOTION_MIN_N",
    "PROMOTION_MIN_INTERCEPTS",
    "PROMOTION_MAX_CAR",
    "PROMOTION_MAX_MEDIAN_MINUTES",
    "RETIREMENT_MAX_CAR",
    "RETIREMENT_MAX_INTERCEPTS_PER_20",
    "SECOND_SEAT_ALLOWED_ROLES",
    "HTTP_TOO_MANY_REQUESTS",
    "LafeRefusal",
    "normalize_role",
    "Seat",
    "SeatRegistry",
    "resident_budget",
    "QuotaLedger",
    "MeasureFour",
    "promotion_gate",
    "retirement_gate",
]
