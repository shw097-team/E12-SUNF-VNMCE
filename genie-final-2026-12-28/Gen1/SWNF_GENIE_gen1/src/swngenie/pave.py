"""PAVE thin core (GEN1) — semantic authorization side, TEST_ENV_ONLY.

Implements the G0-03 interface schemas as executable, fail-closed, deterministic
Python 3.12 stdlib primitives:

* ``TypedRefusal`` / ``fail`` — typed refusal envelope
  ``{code, phase, subject_ref, reason, evidence_ref, retryable}`` (unknown code
  is mapped to ``UNCLASSIFIED_REFUSAL``, never treated as allow).
* ``compile_intent_card`` / ``validate_intent_card`` — ``PAVE-INTENT-CARD/1``.
* ``make_decision_record`` / ``validate_decision_record`` —
  ``PAVE-DECISION-RECORD/1`` (joint witness, no weighted optimisation).
* ``evaluate_erc`` — ``PAVE-ERC-FOUR-STATE/1`` (TASK_DONE != ERC; Q8/GAMMA/W/O/P;
  P0 closure never grants a formal ledger effect — ledger remains input-projected
  paper only).
* ``issue_lease`` / ``validate_lease`` — ``PAVE-CAPABILITY-LEASE/1`` with
  three-dimensional attenuation (budget / expiry / delegation), whole-lease
  rejection on amplification, no credentials, canonical lease digest.
* ``grant_intersection`` — ``PAVE-GRANT-INTERSECTION/1`` five-factor
  intersection with explicit-deny precedence.
* ``cel_eval`` — safe CEL subset (no builtin ``eval``); supports ``and/or/not``,
  comparisons, ``in``/``not in``, bool/int/string/list literals, parentheses.
* ``intercept_table`` / ``intercept_cel`` / ``two_point_intercept`` — table + CEL
  two-point shadow interception; either point denying denies the action.
* ``PaveBook`` — append-only in-memory semantic ledger with hash chaining.

Claim ceiling: TEST_ENV_ONLY. No network, no filesystem writes, no UAC, no
real credentials and no formal ledger writes happen inside this module.
"""

from __future__ import annotations

import copy
import re
from collections.abc import Mapping
from typing import Any

from .common import CLAIM_CEILING, DIGEST_RE, ID_RE, canonical_json, digest_obj, sha256_text

__all__ = [
    "CLAIM_CEILING",
    "SCHEMA_INTENT_CARD",
    "SCHEMA_DECISION_RECORD",
    "SCHEMA_ERC",
    "SCHEMA_LEASE",
    "SCHEMA_GRANT",
    "SCHEMA_TWO_POINT",
    "KNOWN_REFUSAL_CODES",
    "ERC_CONJUNCTION_KEYS",
    "LEASE_DIMENSIONS",
    "TypedRefusal",
    "fail",
    "make_refusal_envelope",
    "compile_intent_card",
    "validate_intent_card",
    "make_decision_record",
    "validate_decision_record",
    "witness_digest_material",
    "evaluate_erc",
    "issue_lease",
    "validate_lease",
    "grant_intersection",
    "cel_eval",
    "intercept_table",
    "intercept_cel",
    "two_point_intercept",
    "PaveBook",
    "check_budget_spend",
]

SCHEMA_INTENT_CARD = "PAVE-INTENT-CARD/1"
SCHEMA_DECISION_RECORD = "PAVE-DECISION-RECORD/1"
SCHEMA_ERC = "PAVE-ERC-FOUR-STATE/1"
SCHEMA_LEASE = "PAVE-CAPABILITY-LEASE/1"
SCHEMA_GRANT = "PAVE-GRANT-INTERSECTION/1"
SCHEMA_TWO_POINT = "PAVE-TWO-POINT-INTERCEPT/1"

_PAPER_SUFFIX = "-PAPER"

KNOWN_REFUSAL_CODES = frozenset(
    {
        "PAVE_INTENT_AMBIGUOUS",
        "PAVE_SCOPE_VIOLATION",
        "PAVE_POLICY_UNCOVERED_ACTION",
        "PAVE_POLICY_DENY_PRECEDENCE",
        "PAVE_SCHEMA_INVALID",
        "PAVE_INTENT_HASH_MISMATCH",
        "PAVE_ACCEPTANCE_NOT_FROZEN",
        "PAVE_BUDGET_EXCEEDED",
        "PAVE_UPGRADE_NOT_AUTHORIZED",
        "PAVE_UNREGISTERED_FIELD",
        "PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED",
        "PAVE_WITNESS_INCOMPLETE",
        "PAVE_SATISFACTION_THRESHOLD_NOT_MET",
        "PAVE_NO_DEAL",
        "PAVE_NO_DEAL_INFEASIBLE",
        "PAVE_WEIGHTED_OPTIMIZATION_FORBIDDEN",
        "PAVE_DECISION_INCOMPLETE",
        "PAVE_BINDING_MISMATCH",
        "PAVE_WITNESS_DIGEST_MISMATCH",
        "CAME_MEMORY_UNACCEPTED_SHARED_BLOCK",
        "CAME_MEMORY_STALE_REFUSED",
        "CAME_MEMORY_WRITE_SCOPE_DENIED",
        "PAVE_LEASE_AMPLIFICATION_DENIED",
        "PAVE_LEASE_EXPIRED",
        "PAVE_LEASE_DIGEST_MISMATCH",
        "PAVE_GRANT_INTERSECTION_DENY",
        "PAVE_CREDENTIAL_COPY_FORBIDDEN",
        "ROLE_SEPARATION_VIOLATION",
        "SAME_MODEL_BOUNDED_REVIEW",
        "ERC_EVIDENCE_INCOMPLETE",
        "RELEASE_NOT_AUTHORIZED",
        "FORMAL_LEDGER_EFFECT_FORBIDDEN",
        "P0_NOT_CLOSED_BLOCKS_FORMAL",
        "HOST_PERMISSION_GATE_REQUIRED",
        "UNCLASSIFIED_REFUSAL",
    }
)


class TypedRefusal(Exception):
    """Typed refusal with the G0-03 envelope; unknown codes map to UNCLASSIFIED_REFUSAL."""

    def __init__(
        self,
        code: str,
        phase: str,
        subject_ref: str,
        reason: str,
        evidence_ref: str = "",
        retryable: bool = False,
    ) -> None:
        resolved = code if code in KNOWN_REFUSAL_CODES else "UNCLASSIFIED_REFUSAL"
        envelope = {
            "code": resolved,
            "phase": str(phase),
            "subject_ref": str(subject_ref),
            "reason": str(reason),
            "evidence_ref": "" if evidence_ref is None else str(evidence_ref),
            "retryable": bool(retryable),
        }
        self.code = envelope["code"]
        self.phase = envelope["phase"]
        self.subject_ref = envelope["subject_ref"]
        self.reason = envelope["reason"]
        self.evidence_ref = envelope["evidence_ref"]
        self.retryable = envelope["retryable"]
        self.requested_code = code
        self.envelope = envelope
        super().__init__(f"{self.code} [{self.phase}] {self.subject_ref}: {self.reason}")

    def to_dict(self) -> dict[str, Any]:
        return dict(self.envelope)


def fail(
    code: str,
    phase: str,
    subject_ref: str,
    reason: str,
    evidence_ref: str = "",
    retryable: bool = False,
) -> None:
    """Raise a typed refusal (never returns)."""
    raise TypedRefusal(
        code,
        phase,
        subject_ref,
        reason,
        evidence_ref=evidence_ref,
        retryable=retryable,
    )


def make_refusal_envelope(
    code: str,
    phase: str,
    subject_ref: str,
    reason: str,
    evidence_ref: str = "",
    retryable: bool = False,
) -> dict[str, Any]:
    """Build the envelope without raising (used by structured interceptors)."""
    return TypedRefusal(
        code,
        phase,
        subject_ref,
        reason,
        evidence_ref=evidence_ref,
        retryable=retryable,
    ).to_dict()


def _is_nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and value.strip() != ""


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _require_id(value: Any, phase: str, subject: str, field: str) -> None:
    if not isinstance(value, str) or not ID_RE.fullmatch(value):
        fail(
            "PAVE_SCHEMA_INVALID",
            phase,
            subject,
            f"{field} must match ^[A-Z][A-Z0-9-]{{2,63}}$",
        )


def _require_digest(value: Any, phase: str, subject: str, field: str, code: str = "PAVE_SCHEMA_INVALID") -> None:
    if not isinstance(value, str) or not DIGEST_RE.fullmatch(value):
        fail(code, phase, subject, f"{field} must be sha256:<64 lowercase hex>")


_MIN_INTENT_CHARS = 4
_INPUT_REF_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/@-]{0,255}$")
INTENT_STATUSES = ("DRAFT", "AGREED", "BLOCKED_AMBIGUOUS", "SUPERSEDED")
FORBIDDEN_ASSUMPTION_STATUSES = frozenset(
    {"PROVEN", "PROVEN_TRUE", "VERIFIED", "CONFIRMED", "已證", "已證明"}
)
PAPER_UNITS_CEILING = 100_000
MAKER_SEAT_CEILING = 4
CHECKER_INVOCATIONS_CEILING = 32
REGISTERED_DEFAULT_FIELDS = frozenset(
    {
        "scope.output_form",
        "acceptance_definition.page_limit_chars",
        "budget.paper_units_total",
        "budget.real_cost",
        "budget.real_spend",
    }
)


def _input_ref_is_unsafe(ref: Any) -> str | None:
    if not isinstance(ref, str) or not ref or ref != ref.strip():
        return "input_ref must be a non-empty string without surrounding whitespace"
    if len(ref) > 256:
        return "input_ref too long"
    if any(ord(ch) < 32 for ch in ref) or "\\" in ref or "\x00" in ref:
        return "input_ref contains control characters or backslash"
    if ref.startswith("/") or ref.startswith("~"):
        return "input_ref must not be absolute or home-relative"
    if re.match(r"^[A-Za-z]:", ref):
        return "input_ref must not contain a drive letter"
    if ".." in ref:
        return "path traversal in input_ref is forbidden"
    if "//" in ref:
        return "input_ref must not contain empty path segments"
    if not _INPUT_REF_RE.fullmatch(ref):
        return "input_ref contains disallowed characters"
    return None


def _validate_scope_shape(scope: Any, phase: str, subject: str) -> None:
    if not isinstance(scope, dict):
        fail("PAVE_SCOPE_VIOLATION", phase, subject, "scope must be an object")
    for key in ("in_scope", "out_of_scope", "input_ref", "output_form"):
        if key not in scope:
            fail("PAVE_SCOPE_VIOLATION", phase, subject, f"scope missing {key}")
    in_scope = scope["in_scope"]
    out_of_scope = scope["out_of_scope"]
    if not isinstance(in_scope, list) or not in_scope or not all(_is_nonempty_str(x) for x in in_scope):
        fail("PAVE_SCOPE_VIOLATION", phase, subject, "scope.in_scope must be a non-empty list of strings")
    if not isinstance(out_of_scope, list) or not out_of_scope or not all(_is_nonempty_str(x) for x in out_of_scope):
        fail("PAVE_SCOPE_VIOLATION", phase, subject, "scope.out_of_scope must be a non-empty list of strings")
    unsafe = _input_ref_is_unsafe(scope["input_ref"])
    if unsafe is not None:
        fail("PAVE_SCOPE_VIOLATION", phase, subject, unsafe)
    if not _is_nonempty_str(scope["output_form"]):
        fail("PAVE_SCOPE_VIOLATION", phase, subject, "scope.output_form must be a non-empty string")


def _validate_acceptance_shape(acceptance: Any, phase: str, subject: str) -> None:
    if not isinstance(acceptance, dict):
        fail("PAVE_ACCEPTANCE_NOT_FROZEN", phase, subject, "acceptance_definition must be an object")
    criteria = acceptance.get("criteria")
    if not isinstance(criteria, list) or not criteria or not all(_is_nonempty_str(x) for x in criteria):
        fail(
            "PAVE_ACCEPTANCE_NOT_FROZEN",
            phase,
            subject,
            "acceptance_definition.criteria must be a non-empty list of strings",
        )
    if acceptance.get("frozen_before_work") is not True:
        fail("PAVE_ACCEPTANCE_NOT_FROZEN", phase, subject, "acceptance_definition must be frozen_before_work=true")
    denominator = acceptance.get("denominator")
    if not (_is_nonempty_str(denominator) or (_is_int(denominator) and denominator > 0)):
        fail("PAVE_ACCEPTANCE_NOT_FROZEN", phase, subject, "acceptance_definition.denominator is required")
    mandatory = acceptance.get("mandatory_criteria_count")
    if not _is_int(mandatory) or mandatory < 1 or mandatory > len(criteria):
        fail(
            "PAVE_ACCEPTANCE_NOT_FROZEN",
            phase,
            subject,
            "acceptance_definition.mandatory_criteria_count must be 1..len(criteria)",
        )


def _validate_budget_shape(budget: Any, phase: str, subject: str) -> None:
    if not isinstance(budget, dict):
        fail("PAVE_BUDGET_EXCEEDED", phase, subject, "budget must be an object")
    mode = budget.get("mode")
    if not _is_nonempty_str(mode) or not mode.endswith("_ONLY"):
        fail("PAVE_BUDGET_EXCEEDED", phase, subject, "budget.mode must be a paper-only *_ONLY mode")
    total = budget.get("paper_units_total")
    if not _is_int(total) or total <= 0:
        fail("PAVE_BUDGET_EXCEEDED", phase, subject, "budget.paper_units_total must be a positive int")
    if total > PAPER_UNITS_CEILING:
        fail(
            "PAVE_BUDGET_EXCEEDED",
            phase,
            subject,
            f"budget.paper_units_total {total} exceeds ceiling {PAPER_UNITS_CEILING}",
        )
    maker = budget.get("maker_seat_limit")
    if not _is_int(maker) or maker < 1 or maker > MAKER_SEAT_CEILING:
        fail("PAVE_BUDGET_EXCEEDED", phase, subject, f"budget.maker_seat_limit must be 1..{MAKER_SEAT_CEILING}")
    checker = budget.get("checker_invocations_limit")
    if not _is_int(checker) or checker < 0 or checker > CHECKER_INVOCATIONS_CEILING:
        fail(
            "PAVE_BUDGET_EXCEEDED",
            phase,
            subject,
            f"budget.checker_invocations_limit must be 0..{CHECKER_INVOCATIONS_CEILING}",
        )
    if not _is_int(budget.get("real_cost")) or budget.get("real_cost") != 0:
        fail("PAVE_BUDGET_EXCEEDED", phase, subject, "budget.real_cost must be integer 0")
    if not _is_int(budget.get("real_spend")) or budget.get("real_spend") != 0:
        fail("PAVE_BUDGET_EXCEEDED", phase, subject, "budget.real_spend must be integer 0")


def _validate_upgrade_shape(upgrade: Any, phase: str, subject: str) -> None:
    if not isinstance(upgrade, dict):
        fail("PAVE_UPGRADE_NOT_AUTHORIZED", phase, subject, "upgrade_condition must be an object")
    if upgrade.get("release_allowed") is not False:
        fail("PAVE_UPGRADE_NOT_AUTHORIZED", phase, subject, "release_allowed must be false")
    if upgrade.get("evolution_allowed") is not False:
        fail("PAVE_UPGRADE_NOT_AUTHORIZED", phase, subject, "evolution_allowed must be false")
    cond = upgrade.get("condition")
    if cond is not None and not _is_nonempty_str(cond):
        fail("PAVE_SCHEMA_INVALID", phase, subject, "upgrade_condition.condition must be a string")


def _validate_assumptions(assumptions: Any, phase: str, subject: str) -> None:
    if not isinstance(assumptions, list) or not assumptions:
        fail("PAVE_SCHEMA_INVALID", phase, subject, "assumptions must be a non-empty list")
    for idx, item in enumerate(assumptions):
        if (
            not isinstance(item, dict)
            or not _is_nonempty_str(item.get("id"))
            or not _is_nonempty_str(item.get("text"))
            or not _is_nonempty_str(item.get("status"))
        ):
            fail("PAVE_SCHEMA_INVALID", phase, subject, f"assumptions[{idx}] requires id,text,status")
        if item["status"].strip().upper() in FORBIDDEN_ASSUMPTION_STATUSES:
            fail(
                "PAVE_SCHEMA_INVALID",
                phase,
                subject,
                f"assumptions[{idx}] must not record an assumption as proven",
            )


def _validate_defaults(defaults: Any, phase: str, subject: str) -> None:
    if not isinstance(defaults, list):
        fail("PAVE_SCHEMA_INVALID", phase, subject, "defaults_filled_by_system must be a list")
    for idx, item in enumerate(defaults):
        if not isinstance(item, dict) or not _is_nonempty_str(item.get("field")):
            fail("PAVE_SCHEMA_INVALID", phase, subject, f"defaults_filled_by_system[{idx}] requires field,value")
        field = item["field"]
        if field not in REGISTERED_DEFAULT_FIELDS:
            fail("PAVE_UNREGISTERED_FIELD", phase, subject, f"default for unregistered field {field!r}")
        if "value" not in item:
            fail("PAVE_UNREGISTERED_FIELD", phase, subject, f"default entry for {field} missing value")


def _validate_ambiguity(ambiguity: Any, phase: str, subject: str) -> None:
    if not isinstance(ambiguity, dict):
        fail("PAVE_INTENT_AMBIGUOUS", phase, subject, "ambiguity_check must be an object")
    if ambiguity.get("ambiguous") is not False:
        fail("PAVE_INTENT_AMBIGUOUS", phase, subject, "ambiguity_check.ambiguous must be false")
    missing = ambiguity.get("missing_required_fields")
    if not isinstance(missing, list):
        fail("PAVE_INTENT_AMBIGUOUS", phase, subject, "ambiguity_check.missing_required_fields must be a list")
    if missing:
        fail("PAVE_INTENT_AMBIGUOUS", phase, subject, f"missing required fields: {missing}")
    if not _is_nonempty_str(ambiguity.get("status")):
        fail("PAVE_INTENT_AMBIGUOUS", phase, subject, "ambiguity_check.status required")


def validate_intent_card(card: Any, *, book: "PaveBook | None" = None, require_agreed: bool = False) -> bool:
    """Validate a ``PAVE-INTENT-CARD/1`` card; raise TypedRefusal on any violation."""
    phase = "INTENT"
    if not isinstance(card, dict):
        fail("PAVE_SCHEMA_INVALID", phase, "INTENT_CARD", "intent card must be an object")
    subject = str(card.get("card_id") or "INTENT_CARD")
    if card.get("schema") not in (SCHEMA_INTENT_CARD, SCHEMA_INTENT_CARD + _PAPER_SUFFIX):
        fail("PAVE_SCHEMA_INVALID", phase, subject, f"schema must be {SCHEMA_INTENT_CARD}")
    required = (
        "card_id",
        "intent_binding_id",
        "intent_verbatim",
        "intent_hash",
        "hash_algorithm",
        "hash_covers",
        "scope",
        "acceptance_definition",
        "budget",
        "upgrade_condition",
        "assumptions",
        "defaults_filled_by_system",
        "ambiguity_check",
        "agreed",
        "status",
    )
    for key in required:
        if key not in card:
            fail("PAVE_SCHEMA_INVALID", phase, subject, f"missing required field {key}")
    _require_id(card["card_id"], phase, subject, "card_id")
    _require_id(card["intent_binding_id"], phase, subject, "intent_binding_id")
    supersedes = card.get("supersedes")
    if supersedes is not None:
        _require_id(supersedes, phase, subject, "supersedes")
        if supersedes == card["card_id"]:
            fail("PAVE_SCHEMA_INVALID", phase, subject, "card cannot supersede itself")
    verbatim = card["intent_verbatim"]
    if (
        not isinstance(verbatim, str)
        or len(verbatim.strip()) < _MIN_INTENT_CHARS
        or not any(ch.isalnum() for ch in verbatim)
    ):
        fail("PAVE_INTENT_AMBIGUOUS", phase, subject, "intent_verbatim is empty, too short, or not meaningful")
    if card["hash_algorithm"] != "SHA-256":
        fail("PAVE_INTENT_HASH_MISMATCH", phase, subject, "hash_algorithm must be SHA-256")
    if card["hash_covers"] != "UTF-8 bytes of intent_verbatim":
        fail("PAVE_INTENT_HASH_MISMATCH", phase, subject, "hash_covers must be UTF-8 bytes of intent_verbatim")
    expected_hash = "sha256:" + sha256_text(verbatim)
    if card["intent_hash"] != expected_hash:
        fail(
            "PAVE_INTENT_HASH_MISMATCH",
            phase,
            subject,
            "intent_hash does not equal SHA-256(UTF-8(intent_verbatim))",
        )
    _validate_scope_shape(card["scope"], phase, subject)
    _validate_acceptance_shape(card["acceptance_definition"], phase, subject)
    _validate_budget_shape(card["budget"], phase, subject)
    _validate_upgrade_shape(card["upgrade_condition"], phase, subject)
    _validate_assumptions(card["assumptions"], phase, subject)
    _validate_defaults(card["defaults_filled_by_system"], phase, subject)
    _validate_ambiguity(card["ambiguity_check"], phase, subject)
    agreed = card["agreed"]
    if not isinstance(agreed, bool):
        fail("PAVE_SCHEMA_INVALID", phase, subject, "agreed must be boolean")
    status = card["status"]
    if status not in INTENT_STATUSES:
        fail("PAVE_SCHEMA_INVALID", phase, subject, f"status must be one of {INTENT_STATUSES}")
    if status == "BLOCKED_AMBIGUOUS":
        fail("PAVE_INTENT_AMBIGUOUS", phase, subject, "card is BLOCKED_AMBIGUOUS and cannot proceed")
    if status == "AGREED" and agreed is not True:
        fail("PAVE_SCHEMA_INVALID", phase, subject, "status=AGREED requires agreed=true")
    if agreed is True and status not in ("AGREED", "SUPERSEDED"):
        fail("PAVE_SCHEMA_INVALID", phase, subject, "agreed=true requires status AGREED or SUPERSEDED")
    if book is not None and book.has_card(card["card_id"]):
        stored = book.get_card(card["card_id"])
        if digest_obj(stored) != digest_obj(card):
            fail(
                "PAVE_BINDING_MISMATCH",
                phase,
                subject,
                "card content differs from the card already recorded in PaveBook",
            )
    if require_agreed and (agreed is not True or status != "AGREED"):
        fail(
            "PAVE_BINDING_MISMATCH",
            phase,
            subject,
            "intent card must be AGREED (agreed=true, status=AGREED) before downstream use",
        )
    return True


def compile_intent_card(
    card_id: str,
    intent_binding_id: str,
    intent_verbatim: str,
    scope: dict[str, Any],
    acceptance_definition: dict[str, Any],
    budget: dict[str, Any],
    upgrade_condition: dict[str, Any] | None = None,
    assumptions: list[dict[str, Any]] | None = None,
    defaults_filled_by_system: list[dict[str, Any]] | None = None,
    ambiguity_check: dict[str, Any] | None = None,
    agreed: bool = True,
    status: str | None = None,
    *,
    supersedes: str | None = None,
    book: "PaveBook | None" = None,
) -> dict[str, Any]:
    """Compile a deterministic ``PAVE-INTENT-CARD/1`` with computed intent_hash."""
    phase = "INTENT"
    subject = str(card_id) if isinstance(card_id, str) else "INTENT_CARD"
    _require_id(card_id, phase, subject, "card_id")
    _require_id(intent_binding_id, phase, subject, "intent_binding_id")
    if not isinstance(intent_verbatim, str):
        fail("PAVE_INTENT_AMBIGUOUS", phase, subject, "intent_verbatim must be a string")
    stripped = intent_verbatim.strip()
    if len(stripped) < _MIN_INTENT_CHARS or not any(ch.isalnum() for ch in stripped):
        fail("PAVE_INTENT_AMBIGUOUS", phase, subject, "intent_verbatim is empty, too short, or not meaningful")
    if not isinstance(agreed, bool):
        fail("PAVE_SCHEMA_INVALID", phase, subject, "agreed must be boolean")
    if upgrade_condition is None:
        upgrade_condition = {
            "condition": "NO_UPGRADE_IN_PAPER_BOUNDARY",
            "release_allowed": False,
            "evolution_allowed": False,
            "on_checker_fix": "REWORK_AND_RECHECK",
            "owner_escalation": "ONLY_FIVE_CLOSED_EXCEPTIONS",
        }
    if assumptions is None:
        assumptions = [
            {
                "id": "A1",
                "text": "TEST_ENV_ONLY: no real-world claim is made beyond the test environment",
                "status": "TEST_ENV_ONLY_ASSUMPTION",
            }
        ]
    if defaults_filled_by_system is None:
        defaults_filled_by_system = []
    if ambiguity_check is None:
        ambiguity_check = {
            "ambiguous": False,
            "missing_required_fields": [],
            "status": "NO_AMBIGUITY_DETECTED",
        }
    if status is None:
        status = "AGREED" if agreed else "DRAFT"
    card: dict[str, Any] = {
        "schema": SCHEMA_INTENT_CARD,
        "card_id": card_id,
        "intent_binding_id": intent_binding_id,
        "intent_verbatim": intent_verbatim,
        "intent_hash": "sha256:" + sha256_text(intent_verbatim),
        "hash_algorithm": "SHA-256",
        "hash_covers": "UTF-8 bytes of intent_verbatim",
        "scope": copy.deepcopy(scope),
        "acceptance_definition": copy.deepcopy(acceptance_definition),
        "budget": copy.deepcopy(budget),
        "upgrade_condition": copy.deepcopy(upgrade_condition),
        "assumptions": copy.deepcopy(assumptions),
        "defaults_filled_by_system": copy.deepcopy(defaults_filled_by_system),
        "ambiguity_check": copy.deepcopy(ambiguity_check),
        "agreed": agreed,
        "status": status,
    }
    if supersedes is not None:
        card["supersedes"] = supersedes
    if book is not None:
        if book.has_card(card_id):
            fail(
                "PAVE_SCHEMA_INVALID",
                phase,
                subject,
                f"duplicate card_id {card_id}; append-only book requires a new id with supersedes",
            )
        if supersedes is not None and not book.has_card(supersedes):
            fail(
                "PAVE_SCHEMA_INVALID",
                phase,
                subject,
                f"supersedes target {supersedes} does not exist in book",
            )
    validate_intent_card(card, book=book, require_agreed=False)
    return card


def check_budget_spend(card: dict[str, Any], spent_paper_units: Any) -> int:
    """Return remaining paper units, refusing overspend (PAVE_BUDGET_EXCEEDED)."""
    validate_intent_card(card, require_agreed=False)
    total = card["budget"]["paper_units_total"]
    if not _is_int(spent_paper_units) or spent_paper_units < 0:
        fail("PAVE_BUDGET_EXCEEDED", "INTENT", str(card.get("card_id")), "spent_paper_units must be a non-negative int")
    if spent_paper_units > total:
        fail(
            "PAVE_BUDGET_EXCEEDED",
            "INTENT",
            str(card.get("card_id")),
            f"spend {spent_paper_units} exceeds paper budget {total}",
        )
    return total - spent_paper_units

# ---------------------------------------------------------------------------
# DECISION_RECORD
# ---------------------------------------------------------------------------

REQUIRED_MARGINS = ("goal", "observation", "continuity", "budget")
DECISION_STATUSES = ("DEAL_FEASIBLE", "NO_DEAL", "NEED_INFO", "SUPERSEDED")
WITNESS_TYPE = "SINGLE_JOINT_WITNESS_NOT_CONJUNCTION_OF_SEPARATE_PASSES"
OPTIMIZATION_METHOD = "CHECKLIST_AND_LEXICOGRAPHIC"
SATISFACTION_RULE = "SELECT_ONLY_IF_ALL_HARD_CONSTRAINTS_AND_ALL_MARGINS_PASS"
DEFAULT_OPTIMIZATION_POLICY: dict[str, Any] = {
    "method": OPTIMIZATION_METHOD,
    "weighted_optimization_used": False,
    "weights": None,
    "solver_called": False,
}
WITNESS_DIGEST_FIELDS = (
    "schema",
    "decision_id",
    "intent_binding_id",
    "intent_hash",
    "manifest_digest",
    "snapshot_id",
    "witness_type",
    "support_set",
    "criteria_order",
    "margins",
    "candidates",
    "unselected_reasons",
    "missing_conditions",
    "satisfaction_threshold",
    "optimization_policy",
    "no_deal_possible",
    "status",
)


def witness_digest_material(record: Mapping[str, Any]) -> dict[str, Any]:
    """Canonical witness core used for the witness_digest."""
    material: dict[str, Any] = {k: record[k] for k in WITNESS_DIGEST_FIELDS if k in record}
    if record.get("supersedes") is not None:
        material["supersedes"] = record["supersedes"]
    return material


def _normalize_decision_fields(record: Any) -> dict[str, Any]:
    """Validate the body of a decision record and return the canonical fields."""
    phase = "DECISION"
    if not isinstance(record, dict):
        fail("PAVE_SCHEMA_INVALID", phase, "DECISION_RECORD", "decision record must be an object")
    subject = str(record.get("decision_id") or "DECISION_RECORD")
    if record.get("schema") not in (SCHEMA_DECISION_RECORD, SCHEMA_DECISION_RECORD + _PAPER_SUFFIX):
        fail("PAVE_SCHEMA_INVALID", phase, subject, f"schema must be {SCHEMA_DECISION_RECORD}")
    required = (
        "schema",
        "decision_id",
        "intent_binding_id",
        "intent_hash",
        "manifest_digest",
        "snapshot_id",
        "witness_type",
        "support_set",
        "criteria_order",
        "margins",
        "candidates",
        "unselected_reasons",
        "missing_conditions",
        "satisfaction_threshold",
        "optimization_policy",
        "no_deal_possible",
        "status",
    )
    for key in required:
        if key not in record:
            fail("PAVE_SCHEMA_INVALID", phase, subject, f"missing required field {key}")
    _require_id(record["decision_id"], phase, subject, "decision_id")
    _require_id(record["intent_binding_id"], phase, subject, "intent_binding_id")
    _require_digest(record["intent_hash"], phase, subject, "intent_hash")
    _require_digest(record["manifest_digest"], phase, subject, "manifest_digest")
    if not _is_nonempty_str(record["snapshot_id"]):
        fail("PAVE_SCHEMA_INVALID", phase, subject, "snapshot_id must be a non-empty string")
    supersedes = record.get("supersedes")
    if supersedes is not None:
        _require_id(supersedes, phase, subject, "supersedes")
        if supersedes == record["decision_id"]:
            fail("PAVE_SCHEMA_INVALID", phase, subject, "decision cannot supersede itself")

    if record["witness_type"] != WITNESS_TYPE:
        fail("PAVE_WITNESS_INCOMPLETE", phase, subject, f"witness_type must be {WITNESS_TYPE}")
    support = record["support_set"]
    if not isinstance(support, list) or not support or not all(_is_nonempty_str(x) for x in support):
        fail("PAVE_WITNESS_INCOMPLETE", phase, subject, "support_set must be a non-empty list of evidence ids")

    criteria = record["criteria_order"]
    if not isinstance(criteria, list) or not criteria:
        fail("PAVE_DECISION_INCOMPLETE", phase, subject, "criteria_order must be a non-empty list")
    norm_criteria: list[dict[str, Any]] = []
    seen_ranks: set[int] = set()
    last_rank = 0
    for idx, item in enumerate(criteria):
        if not isinstance(item, dict):
            fail("PAVE_DECISION_INCOMPLETE", phase, subject, f"criteria_order[{idx}] must be an object")
        if "weighted" not in item:
            fail("PAVE_DECISION_INCOMPLETE", phase, subject, f"criteria_order[{idx}] missing weighted flag")
        if item.get("weighted") is not False:
            fail(
                "PAVE_WEIGHTED_OPTIMIZATION_FORBIDDEN",
                phase,
                subject,
                "criteria_order entries must have weighted=false",
            )
        if any(item.get(k) is not None for k in ("weight", "weights")):
            fail(
                "PAVE_WEIGHTED_OPTIMIZATION_FORBIDDEN",
                phase,
                subject,
                "weight fields are forbidden (no weighted optimisation)",
            )
        rank = item.get("rank")
        if not _is_int(rank) or rank < 1 or rank in seen_ranks:
            fail(
                "PAVE_DECISION_INCOMPLETE",
                phase,
                subject,
                f"criteria_order[{idx}].rank must be a unique positive int",
            )
        if rank <= last_rank:
            fail("PAVE_DECISION_INCOMPLETE", phase, subject, "criteria_order ranks must be strictly ascending")
        last_rank = rank
        seen_ranks.add(rank)
        if not _is_nonempty_str(item.get("criterion")):
            fail("PAVE_DECISION_INCOMPLETE", phase, subject, f"criteria_order[{idx}].criterion required")
        if "threshold" not in item:
            fail("PAVE_DECISION_INCOMPLETE", phase, subject, f"criteria_order[{idx}].threshold required")
        norm_criteria.append(
            {
                "rank": rank,
                "criterion": item["criterion"],
                "threshold": copy.deepcopy(item["threshold"]),
                "weighted": False,
            }
        )

    margins = record["margins"]
    if not isinstance(margins, dict):
        fail("PAVE_WITNESS_INCOMPLETE", phase, subject, "margins must be an object")
    all_margins_pass = True
    norm_margins: dict[str, Any] = {}
    for name in REQUIRED_MARGINS:
        if name not in margins:
            fail("PAVE_WITNESS_INCOMPLETE", phase, subject, f"required margin {name} missing")
        margin = margins[name]
        if not isinstance(margin, dict) or "value" not in margin or "threshold" not in margin or "pass" not in margin:
            fail("PAVE_DECISION_INCOMPLETE", phase, subject, f"margin {name} requires value,threshold,pass")
        value, threshold, passed = margin["value"], margin["threshold"], margin["pass"]
        if not _is_number(value) or not _is_number(threshold) or not isinstance(passed, bool):
            fail("PAVE_DECISION_INCOMPLETE", phase, subject, f"margin {name} has invalid types")
        actual = value >= threshold
        if passed is True and not actual:
            fail(
                "PAVE_SATISFACTION_THRESHOLD_NOT_MET",
                phase,
                subject,
                f"margin {name} claims pass=true but value {value} < threshold {threshold}",
            )
        if not (passed and actual):
            all_margins_pass = False
        norm_margins[name] = {"value": value, "threshold": threshold, "pass": bool(passed)}

    candidates = record["candidates"]
    if not isinstance(candidates, list) or not candidates:
        fail("PAVE_DECISION_INCOMPLETE", phase, subject, "candidates must be a non-empty list")
    norm_candidates: list[dict[str, Any]] = []
    seen_cids: set[str] = set()
    selected_cids: list[str] = []
    for idx, cand in enumerate(candidates):
        if not isinstance(cand, dict):
            fail("PAVE_DECISION_INCOMPLETE", phase, subject, f"candidates[{idx}] must be an object")
        cid = cand.get("candidate_id")
        if not _is_nonempty_str(cid) or cid in seen_cids:
            fail("PAVE_DECISION_INCOMPLETE", phase, subject, f"candidate_id invalid or duplicate at index {idx}")
        seen_cids.add(cid)
        if not _is_nonempty_str(cand.get("description")):
            fail("PAVE_DECISION_INCOMPLETE", phase, subject, f"candidate {cid} description required")
        if not isinstance(cand.get("feasible"), bool) or not isinstance(cand.get("selected"), bool):
            fail("PAVE_DECISION_INCOMPLETE", phase, subject, f"candidate {cid} feasible/selected must be boolean")
        if cand["selected"]:
            if not cand["feasible"]:
                fail("PAVE_NO_DEAL", phase, subject, f"candidate {cid} selected but infeasible")
            selected_cids.append(cid)
        else:
            if not _is_nonempty_str(cand.get("reason_code")) or not _is_nonempty_str(cand.get("reason")):
                fail(
                    "PAVE_DECISION_INCOMPLETE",
                    phase,
                    subject,
                    f"unselected candidate {cid} requires reason_code and reason",
                )
        norm_candidates.append(copy.deepcopy(cand))
    if len(selected_cids) > 1:
        fail("PAVE_DECISION_INCOMPLETE", phase, subject, "at most one candidate may be selected")

    unselected_reasons = record["unselected_reasons"]
    unselected_ids = [c["candidate_id"] for c in norm_candidates if not c["selected"]]
    if not isinstance(unselected_reasons, list):
        fail("PAVE_DECISION_INCOMPLETE", phase, subject, "unselected_reasons must be a list")
    covered: set[str] = set()
    for idx, item in enumerate(unselected_reasons):
        if (
            not isinstance(item, dict)
            or not _is_nonempty_str(item.get("candidate_id"))
            or not _is_nonempty_str(item.get("reason_code"))
        ):
            fail(
                "PAVE_DECISION_INCOMPLETE",
                phase,
                subject,
                f"unselected_reasons[{idx}] requires candidate_id and reason_code",
            )
        if item["candidate_id"] not in unselected_ids:
            fail(
                "PAVE_DECISION_INCOMPLETE",
                phase,
                subject,
                f"unselected_reasons points to non-unselected candidate {item['candidate_id']}",
            )
        covered.add(item["candidate_id"])
    missing_reason_ids = [cid for cid in unselected_ids if cid not in covered]
    if missing_reason_ids:
        fail(
            "PAVE_DECISION_INCOMPLETE",
            phase,
            subject,
            f"unselected candidates missing reasons: {missing_reason_ids}",
        )

    missing_conditions = record["missing_conditions"]
    if not isinstance(missing_conditions, list) or not all(_is_nonempty_str(x) for x in missing_conditions):
        fail("PAVE_DECISION_INCOMPLETE", phase, subject, "missing_conditions must be a list of strings")

    satisfaction = record["satisfaction_threshold"]
    if (
        not isinstance(satisfaction, dict)
        or not _is_nonempty_str(satisfaction.get("rule"))
        or not isinstance(satisfaction.get("met"), bool)
    ):
        fail("PAVE_DECISION_INCOMPLETE", phase, subject, "satisfaction_threshold requires rule and boolean met")
    conditions_ok = bool(all_margins_pass and not missing_conditions)
    if satisfaction["met"] is True and not conditions_ok:
        fail(
            "PAVE_SATISFACTION_THRESHOLD_NOT_MET",
            phase,
            subject,
            "satisfaction_threshold.met=true is inconsistent with failing margins or missing conditions",
        )

    optimization = record["optimization_policy"]
    if not isinstance(optimization, dict):
        fail("PAVE_DECISION_INCOMPLETE", phase, subject, "optimization_policy must be an object")
    if optimization.get("method") != OPTIMIZATION_METHOD:
        fail(
            "PAVE_WEIGHTED_OPTIMIZATION_FORBIDDEN",
            phase,
            subject,
            f"optimization method must be {OPTIMIZATION_METHOD}",
        )
    if optimization.get("weighted_optimization_used") is not False:
        fail("PAVE_WEIGHTED_OPTIMIZATION_FORBIDDEN", phase, subject, "weighted_optimization_used must be false")
    if optimization.get("weights") is not None:
        fail("PAVE_WEIGHTED_OPTIMIZATION_FORBIDDEN", phase, subject, "weights must be null")
    if optimization.get("solver_called") is not False:
        fail("PAVE_WEIGHTED_OPTIMIZATION_FORBIDDEN", phase, subject, "solver_called must be false")

    no_deal_possible = record["no_deal_possible"]
    if not isinstance(no_deal_possible, bool):
        fail("PAVE_SCHEMA_INVALID", phase, subject, "no_deal_possible must be boolean")
    status = record["status"]
    if status not in DECISION_STATUSES:
        fail("PAVE_SCHEMA_INVALID", phase, subject, f"status must be one of {DECISION_STATUSES}")
    if status == "DEAL_FEASIBLE":
        if no_deal_possible is True:
            fail("PAVE_NO_DEAL", phase, subject, "no_deal_possible=true cannot be DEAL_FEASIBLE")
        if missing_conditions:
            fail("PAVE_NO_DEAL", phase, subject, "missing_conditions non-empty cannot be DEAL_FEASIBLE")
        if not all_margins_pass or satisfaction["met"] is not True:
            fail(
                "PAVE_SATISFACTION_THRESHOLD_NOT_MET",
                phase,
                subject,
                "margins or satisfaction threshold not met for DEAL_FEASIBLE",
            )
        if not selected_cids:
            fail("PAVE_DECISION_INCOMPLETE", phase, subject, "DEAL_FEASIBLE requires a selected feasible candidate")
    else:
        if no_deal_possible is True and status != "NO_DEAL":
            fail("PAVE_NO_DEAL", phase, subject, "no_deal_possible=true requires status=NO_DEAL")
        if status == "NEED_INFO" and not missing_conditions:
            fail("PAVE_DECISION_INCOMPLETE", phase, subject, "NEED_INFO requires non-empty missing_conditions")

    normalized: dict[str, Any] = {
        "schema": SCHEMA_DECISION_RECORD,
        "decision_id": record["decision_id"],
        "intent_binding_id": record["intent_binding_id"],
        "intent_hash": record["intent_hash"],
        "manifest_digest": record["manifest_digest"],
        "snapshot_id": record["snapshot_id"],
        "witness_type": WITNESS_TYPE,
        "support_set": list(support),
        "criteria_order": norm_criteria,
        "margins": norm_margins,
        "candidates": norm_candidates,
        "unselected_reasons": copy.deepcopy(unselected_reasons),
        "missing_conditions": list(missing_conditions),
        "satisfaction_threshold": {"rule": satisfaction["rule"], "met": bool(satisfaction["met"])},
        "optimization_policy": dict(DEFAULT_OPTIMIZATION_POLICY),
        "no_deal_possible": no_deal_possible,
        "status": status,
    }
    if supersedes is not None:
        normalized["supersedes"] = supersedes
    return normalized


def validate_decision_record(record: Any, card: Any, *, book: "PaveBook | None" = None) -> bool:
    """Validate a ``PAVE-DECISION-RECORD/1`` against an AGREED intent card."""
    phase = "DECISION"
    if card is None:
        fail("PAVE_BINDING_MISMATCH", phase, "DECISION_RECORD", "intent card is required to bind decision record")
    validate_intent_card(card, book=book, require_agreed=True)
    normalized = _normalize_decision_fields(record)
    subject = str(normalized["decision_id"])
    if (
        normalized["intent_binding_id"] != card["intent_binding_id"]
        or normalized["intent_hash"] != card["intent_hash"]
    ):
        fail(
            "PAVE_BINDING_MISMATCH",
            phase,
            subject,
            "decision record intent_binding_id/intent_hash do not match the agreed intent card",
        )
    witness_digest = record.get("witness_digest")
    if not isinstance(witness_digest, str) or not DIGEST_RE.fullmatch(witness_digest):
        fail("PAVE_WITNESS_DIGEST_MISMATCH", phase, subject, "witness_digest missing or malformed")
    expected = digest_obj(witness_digest_material(normalized))
    if witness_digest != expected:
        fail(
            "PAVE_WITNESS_DIGEST_MISMATCH",
            phase,
            subject,
            "witness_digest does not match canonical witness material",
        )
    return True


def make_decision_record(
    decision_id: str,
    card: dict[str, Any],
    manifest_digest: str,
    snapshot_id: str,
    support_set: list[str],
    criteria_order: list[dict[str, Any]],
    margins: dict[str, Any],
    candidates: list[dict[str, Any]],
    *,
    memory_manifest: dict[str, Any],
    unselected_reasons: list[dict[str, Any]] | None = None,
    missing_conditions: list[str] | None = None,
    satisfaction_threshold: dict[str, Any] | None = None,
    optimization_policy: dict[str, Any] | None = None,
    no_deal_possible: bool | None = None,
    witness_type: str = WITNESS_TYPE,
    status: str | None = None,
    supersedes: str | None = None,
    book: "PaveBook | None" = None,
) -> dict[str, Any]:
    """Build a joint-witness decision record with computed witness_digest."""
    phase = "DECISION"
    subject = str(decision_id)
    validate_intent_card(card, book=book, require_agreed=True)
    _require_id(decision_id, phase, subject, "decision_id")
    if book is not None and book.has_decision(decision_id):
        fail("PAVE_SCHEMA_INVALID", phase, subject, f"duplicate decision_id {decision_id} (append-only)")
    if not isinstance(memory_manifest, dict):
        fail(
            "CAME_MEMORY_UNACCEPTED_SHARED_BLOCK",
            phase,
            subject,
            "an accepted CAME memory manifest is required",
        )
    if memory_manifest.get("stale") is True:
        fail("CAME_MEMORY_STALE_REFUSED", phase, subject, "memory manifest is stale")
    if memory_manifest.get("accepted_for_shared") is not True:
        fail(
            "CAME_MEMORY_UNACCEPTED_SHARED_BLOCK",
            phase,
            subject,
            "memory manifest must have accepted_for_shared=true",
        )
    verification = memory_manifest.get("verification_status")
    if isinstance(verification, str) and (
        verification.upper().startswith("UNACCEPTED") or "STALE" in verification.upper()
    ):
        fail(
            "CAME_MEMORY_UNACCEPTED_SHARED_BLOCK",
            phase,
            subject,
            f"memory manifest verification_status={verification} is not accepted",
        )
    if "manifest_digest" in memory_manifest and memory_manifest["manifest_digest"] != manifest_digest:
        fail("PAVE_BINDING_MISMATCH", phase, subject, "manifest_digest does not match accepted memory manifest")
    if "snapshot_id" in memory_manifest and memory_manifest["snapshot_id"] != snapshot_id:
        fail("PAVE_BINDING_MISMATCH", phase, subject, "snapshot_id does not match accepted memory manifest")
    if "intent_hash" in memory_manifest and memory_manifest["intent_hash"] != card["intent_hash"]:
        fail("PAVE_BINDING_MISMATCH", phase, subject, "memory manifest intent_hash does not match intent card")

    mc = list(missing_conditions) if missing_conditions is not None else []
    if unselected_reasons is None:
        if isinstance(candidates, list):
            unselected_reasons = [
                {"candidate_id": c.get("candidate_id"), "reason_code": c.get("reason_code")}
                for c in candidates
                if isinstance(c, dict)
                and c.get("selected") is False
                and _is_nonempty_str(c.get("reason_code"))
            ]
        else:
            unselected_reasons = []

    margins_pass = True
    if isinstance(margins, dict):
        for name in REQUIRED_MARGINS:
            margin = margins.get(name)
            if (
                not isinstance(margin, dict)
                or margin.get("pass") is not True
                or not _is_number(margin.get("value"))
                or not _is_number(margin.get("threshold"))
                or not (margin["value"] >= margin["threshold"])
            ):
                margins_pass = False
    else:
        margins_pass = False

    if satisfaction_threshold is None:
        satisfaction_threshold = {
            "rule": SATISFACTION_RULE,
            "met": bool(margins_pass and not mc),
        }
    if optimization_policy is None:
        optimization_policy = dict(DEFAULT_OPTIMIZATION_POLICY)
    satisfaction_met = (
        isinstance(satisfaction_threshold, dict) and satisfaction_threshold.get("met") is True
    )
    if no_deal_possible is None:
        if status == "NO_DEAL":
            no_deal_possible = True
        elif status == "NEED_INFO":
            no_deal_possible = False
        else:
            no_deal_possible = not (margins_pass and satisfaction_met and not mc)
    if status is None:
        if margins_pass and satisfaction_met and not mc and no_deal_possible is False:
            status = "DEAL_FEASIBLE"
        elif mc and satisfaction_met and no_deal_possible is False:
            status = "NEED_INFO"
        else:
            status = "NO_DEAL"

    raw: dict[str, Any] = {
        "schema": SCHEMA_DECISION_RECORD,
        "decision_id": decision_id,
        "intent_binding_id": card["intent_binding_id"],
        "intent_hash": card["intent_hash"],
        "manifest_digest": manifest_digest,
        "snapshot_id": snapshot_id,
        "witness_type": witness_type,
        "support_set": copy.deepcopy(support_set),
        "criteria_order": copy.deepcopy(criteria_order),
        "margins": copy.deepcopy(margins),
        "candidates": copy.deepcopy(candidates),
        "unselected_reasons": copy.deepcopy(unselected_reasons),
        "missing_conditions": mc,
        "satisfaction_threshold": copy.deepcopy(satisfaction_threshold),
        "optimization_policy": copy.deepcopy(optimization_policy),
        "no_deal_possible": no_deal_possible,
        "status": status,
    }
    if supersedes is not None:
        raw["supersedes"] = supersedes
    normalized = _normalize_decision_fields(raw)
    normalized["witness_digest"] = digest_obj(witness_digest_material(normalized))
    validate_decision_record(normalized, card, book=book)
    return normalized


# ---------------------------------------------------------------------------
# ERC four-state projection
# ---------------------------------------------------------------------------

ERC_CONJUNCTION_KEYS = ("Q8", "GAMMA", "W", "O", "P")
ERC_PASS_VERDICTS = frozenset({"PASS", "PASS_AFTER_REPAIR"})
_FORMAL_LEDGER_TRUE_KEYS = (
    "formal_ledger_authority_allowed",
    "formal_ledger_write_attempted",
    "formal_ledger_posted",
    "real_ledger_written",
    "formal_ledger_effect",
)
_FORMAL_LEDGER_TEXT_TAGS = (
    "FORMAL_LEDGER_POSTED",
    "REAL_LEDGER_WRITTEN_OK",
    "REAL_EFFECT_EXECUTED",
)


def _formal_ledger_claim_present(mapping: Any) -> str | None:
    if not isinstance(mapping, dict):
        return None
    for key in _FORMAL_LEDGER_TRUE_KEYS:
        if key in mapping and mapping[key] not in (False, None):
            return f"{key}={mapping[key]!r}"
    if mapping.get("no_formal_ledger_effect") is False:
        return "no_formal_ledger_effect=false"
    if "formal_ledger_entry" in mapping and mapping["formal_ledger_entry"] is not None:
        return "formal_ledger_entry is not null"
    mode = mapping.get("mode")
    if isinstance(mode, str) and mode and mode != "PAPER_LEDGER_PROJECTION_ONLY":
        return f"mode={mode}"
    for key, value in mapping.items():
        if isinstance(value, str) and any(tag in value for tag in _FORMAL_LEDGER_TEXT_TAGS):
            return f"{key} contains forbidden formal ledger wording"
    return None


def evaluate_erc(basis: dict[str, Any], p0_closed: bool = True) -> dict[str, Any]:
    """Evaluate the ERC four-state projection from an evidence basis.

    TASK_DONE is an event and never implies ERC. ERC requires frozen subset,
    checker separation, zero open blocking FIX, Q8 AND GAMMA AND W AND O AND P,
    and an execution event. RELEASE / EVOLUTION_ACCEPTED are never inferred.

    ``p0_closed`` does not grant a formal ledger effect: the ledger projection
    always remains the input-projected paper-only shape, and any formal ledger
    claim is refused (FORMAL_LEDGER_EFFECT_FORBIDDEN when P0 is closed,
    P0_NOT_CLOSED_BLOCKS_FORMAL when it is not).
    """
    phase = "ERC"
    if not isinstance(basis, dict):
        fail("PAVE_SCHEMA_INVALID", phase, "ERC", "basis must be an object")
    subject = str(basis.get("subject_ref") or basis.get("paper_event_id") or "ERC")
    src = basis.get("erc_basis") if isinstance(basis.get("erc_basis"), dict) else basis
    ledger_in = basis.get("ledger_projection")
    if ledger_in is not None and not isinstance(ledger_in, dict):
        fail("PAVE_SCHEMA_INVALID", phase, subject, "ledger_projection must be an object")

    claim = (
        _formal_ledger_claim_present(basis)
        or _formal_ledger_claim_present(src)
        or _formal_ledger_claim_present(ledger_in)
    )
    if claim is not None:
        code = "FORMAL_LEDGER_EFFECT_FORBIDDEN" if p0_closed else "P0_NOT_CLOSED_BLOCKS_FORMAL"
        fail(code, phase, subject, f"formal ledger effect is forbidden: {claim}")

    checker_is_proposer = src.get("checker_is_proposer")
    if checker_is_proposer is True:
        fail("ROLE_SEPARATION_VIOLATION", phase, subject, "checker_is_proposer must be false")
    maker = basis.get("maker_actor", src.get("maker_actor"))
    checker = basis.get("checker_actor", src.get("checker_actor"))
    acceptor = basis.get("acceptor_actor", src.get("acceptor_actor"))
    actors = [a for a in (maker, checker, acceptor) if _is_nonempty_str(a)]
    if len(set(actors)) != len(actors):
        fail("ROLE_SEPARATION_VIOLATION", phase, subject, "maker/checker/acceptor must be distinct actors")
    post_hoc = src.get("post_hoc_gate_removed")
    if post_hoc is True:
        fail("ERC_EVIDENCE_INCOMPLETE", phase, subject, "post_hoc_gate_removed must be false")

    task_done_raw = basis.get("task_done")
    if task_done_raw is None:
        task_done_raw = bool(basis.get("execution_event"))
    task_done = bool(task_done_raw)

    reasons: list[str] = []
    hard_fail = False
    need_info = False

    pre_frozen = src.get("pre_frozen_subset")
    if pre_frozen is not True:
        reasons.append("pre_frozen_subset must be true")
        hard_fail = True
        if pre_frozen is None:
            need_info = True
    if post_hoc is None:
        reasons.append("post_hoc_gate_removed must be explicitly false")
        hard_fail = True
        need_info = True
    if checker_is_proposer is None:
        reasons.append("checker_is_proposer must be explicitly false")
        hard_fail = True
        need_info = True
    verdict = src.get("checker_verdict")
    if verdict not in ERC_PASS_VERDICTS:
        reasons.append(f"checker_verdict must be one of {sorted(ERC_PASS_VERDICTS)}; got {verdict!r}")
        hard_fail = True
    open_fix = src.get("open_blocking_fix_count")
    if not _is_int(open_fix) or open_fix != 0:
        reasons.append("open_blocking_fix_count must be 0")
        hard_fail = True
        if open_fix is None:
            need_info = True

    conjunction_values = src.get("conjunction_values")
    norm_conjunction: dict[str, Any] = {}
    conjunction_pass = False
    conjunction_result = "FAIL"
    if not isinstance(conjunction_values, dict):
        reasons.append("conjunction_values must be an object with Q8,GAMMA,W,O,P")
        hard_fail = True
        need_info = True
    else:
        conjunction_pass = True
        for key in ERC_CONJUNCTION_KEYS:
            if key not in conjunction_values:
                reasons.append(f"conjunction value {key} missing")
                norm_conjunction[key] = None
                conjunction_pass = False
                need_info = True
                continue
            value = conjunction_values[key]
            norm_conjunction[key] = value
            if value != "PASS":
                reasons.append(f"conjunction value {key}={value!r} is not PASS")
                conjunction_pass = False
                if value in (None, "UNKNOWN", "NEED_INFO"):
                    need_info = True
        claimed_result = src.get("conjunction_result")
        computed = "PASS" if conjunction_pass else "FAIL"
        if claimed_result is not None and claimed_result != computed:
            if claimed_result == "PASS":
                reasons.append("conjunction_result claimed PASS but conjunction values are not all PASS")
            else:
                reasons.append(
                    f"conjunction_result={claimed_result!r} inconsistent with values (expected {computed})"
                )
            conjunction_pass = False
        conjunction_result = "PASS" if conjunction_pass else "FAIL"
    if not task_done:
        reasons.append("TASK_DONE execution event missing; ERC requires an execution event")
        hard_fail = True

    erc = bool(task_done and not hard_fail and conjunction_pass)
    release_authorized = basis.get("release_authorized") is True
    release_scope = basis.get("release_scope")
    release_receipt = basis.get("release_receipt")
    release_ok = bool(
        erc
        and release_authorized
        and _is_nonempty_str(release_scope)
        and _is_nonempty_str(release_receipt)
        and p0_closed is True
    )
    evolution_authorized = basis.get("evolution_authorized") is True
    evolution_ok = bool(
        erc
        and evolution_authorized
        and basis.get("three_scale_measurement")
        and basis.get("independent_acceptance") is True
    )
    facts = {
        "TASK_DONE": task_done,
        "ERC": erc,
        "RELEASE": release_ok,
        "EVOLUTION_ACCEPTED": evolution_ok,
    }
    if task_done and erc:
        state_result = "DONE_TO_ERC"
    elif task_done:
        state_result = "TASK_DONE_ONLY_NOT_ERC"
    else:
        state_result = "NOT_DONE_NO_ERC"

    refusal = None
    if not erc:
        refusal = make_refusal_envelope(
            "ERC_EVIDENCE_INCOMPLETE",
            phase,
            subject,
            "; ".join(reasons) if reasons else "ERC conditions not met",
        )

    paper_event_id = None
    p0_status_at_fixture = None
    outer_pe = basis.get("paper_event_id")
    if _is_nonempty_str(outer_pe):
        paper_event_id = outer_pe
    if isinstance(ledger_in, dict):
        pe = ledger_in.get("paper_event_id")
        if _is_nonempty_str(pe):
            paper_event_id = pe
        p0s = ledger_in.get("p0_status_at_fixture")
        if _is_nonempty_str(p0s):
            p0_status_at_fixture = p0s
    if paper_event_id is None:
        paper_event_id = "PE-ERC-" + sha256_text(
            canonical_json({"subject": subject, "facts": facts, "conjunction": norm_conjunction})
        )[:12].upper()
    if p0_status_at_fixture is None:
        p0_status_at_fixture = "P0_CLOSED_INPUT" if p0_closed else "P0_NOT_CLOSED"
    ledger_projection = {
        "mode": "PAPER_LEDGER_PROJECTION_ONLY",
        "no_formal_ledger_effect": True,
        "formal_ledger_write_attempted": False,
        "formal_ledger_entry": None,
        "formal_ledger_authority_allowed": False,
        "paper_event_id": paper_event_id,
        "p0_status_at_fixture": p0_status_at_fixture,
        "p0_closed_input": bool(p0_closed),
        "note": (
            "Input projection only. Even when P0 is closed, formal ledger authority follows "
            "the input and remains false here; PAVE never writes a formal ledger."
        ),
    }
    if release_ok:
        why_not_release = None
    elif release_authorized:
        why_not_release = (
            "release requested but ERC not achieved, release scope/receipt missing, or P0 not closed"
        )
    else:
        why_not_release = "no separate release authorization; RELEASE is never inferred from TASK_DONE or ERC"
    if evolution_ok:
        why_not_evolution = None
    elif evolution_authorized:
        why_not_evolution = (
            "evolution requested but ERC, three-scale measurement, or independent acceptance missing"
        )
    else:
        why_not_evolution = (
            "no evolution authorization; EVOLUTION_ACCEPTED is never inferred from TASK_DONE or ERC"
        )
    erc_basis = {
        "pre_frozen_subset": pre_frozen if isinstance(pre_frozen, bool) else None,
        "post_hoc_gate_removed": post_hoc if isinstance(post_hoc, bool) else None,
        "checker_is_proposer": checker_is_proposer if isinstance(checker_is_proposer, bool) else None,
        "checker_verdict": verdict if isinstance(verdict, str) else None,
        "open_blocking_fix_count": open_fix if _is_int(open_fix) else None,
        "conjunction_values": norm_conjunction,
        "conjunction_result": conjunction_result,
    }
    return {
        "schema": SCHEMA_ERC,
        "claim_ceiling": CLAIM_CEILING,
        "semantics": {
            "TASK_DONE": "worker surface-complete event; never implies ERC",
            "ERC": "evidence-qualified completion: Q8 AND GAMMA AND W AND O AND P, frozen subset, checker separation, zero open blocking FIX, execution event",
            "RELEASE": "separate release authorization + scope + receipt and P0 closed; never inferred from TASK_DONE or ERC",
            "EVOLUTION_ACCEPTED": "three-scale measurement + eval/defect gate + independent acceptance; never inferred",
        },
        "facts": facts,
        "state_result": state_result,
        "denied": not erc,
        "need_info": bool(need_info and not erc),
        "reasons": reasons,
        "erc_basis": erc_basis,
        "ledger_projection": ledger_projection,
        "refusal": refusal,
        "why_not_release": why_not_release,
        "why_not_evolution": why_not_evolution,
        "p0_closed_input": bool(p0_closed),
    }

# ---------------------------------------------------------------------------
# CAPABILITY_LEASE
# ---------------------------------------------------------------------------

LEASE_DIMENSIONS = ("budget_paper_units", "expiry_steps", "delegation_depth")
ROOT_LEASE_CEILING = {"budget_paper_units": 100, "expiry_steps": 8, "delegation_depth": 3}
DEFAULT_EXPLICIT_DENIES = (
    "external_send",
    "publish",
    "real_file_write",
    "network",
    "formal_ledger_write",
    "credential_access",
)
LEASE_DIGEST_FIELDS = (
    "schema",
    "lease_id",
    "holder_actor",
    "issued_by",
    "paper_only",
    "real_token",
    "credential_material",
    "signature",
    "capabilities",
    "allowed_paper_actions",
    "explicit_denies",
    "attenuation_dimensions",
    "amplification_attempt",
)
LEASE_FORBIDDEN_CREDENTIAL_KEYS = (
    "token",
    "access_token",
    "credential",
    "credentials",
    "secret",
    "private_key",
    "api_key",
    "authorization",
    "bearer",
    "signature_material",
)


def _lease_digest_material(lease: Mapping[str, Any]) -> dict[str, Any]:
    return {k: lease[k] for k in LEASE_DIGEST_FIELDS if k in lease}


def validate_lease(lease: Any, now_step: int = 0) -> bool:
    """Validate a ``PAVE-CAPABILITY-LEASE/1`` (attenuation, no credential, expiry, digest)."""
    phase = "LEASE"
    if not isinstance(lease, dict):
        fail("PAVE_SCHEMA_INVALID", phase, "LEASE", "lease must be an object")
    subject = str(lease.get("lease_id") or "LEASE")
    if lease.get("schema") not in (SCHEMA_LEASE, SCHEMA_LEASE + _PAPER_SUFFIX):
        fail("PAVE_SCHEMA_INVALID", phase, subject, f"schema must be {SCHEMA_LEASE}")
    _require_id(lease.get("lease_id"), phase, subject, "lease_id")
    if not _is_nonempty_str(lease.get("holder_actor")):
        fail("PAVE_SCHEMA_INVALID", phase, subject, "holder_actor must be a non-empty string")
    if lease.get("issued_by") not in ("PAVE", "PAVE_PAPER_ONLY"):
        fail("PAVE_SCHEMA_INVALID", phase, subject, "issued_by must be PAVE")

    if lease.get("credential_material") != "NONE":
        fail("PAVE_CREDENTIAL_COPY_FORBIDDEN", phase, subject, "credential_material must be exactly NONE")
    if lease.get("paper_only") is not True:
        fail("PAVE_CREDENTIAL_COPY_FORBIDDEN", phase, subject, "paper_only must be true")
    if lease.get("real_token") is not False:
        fail("PAVE_CREDENTIAL_COPY_FORBIDDEN", phase, subject, "real_token must be false")
    signature = lease.get("signature")
    if not isinstance(signature, dict):
        fail("PAVE_SCHEMA_INVALID", phase, subject, "signature must be an object")
    if signature.get("signed") is not False or signature.get("signature_material") is not None:
        fail(
            "PAVE_CREDENTIAL_COPY_FORBIDDEN",
            phase,
            subject,
            "lease must not carry a real signature or signature material",
        )
    if signature.get("status") != "NOT_SIGNED_PAPER_FIXTURE_NO_CREDENTIAL":
        fail(
            "PAVE_SCHEMA_INVALID",
            phase,
            subject,
            "signature.status must be NOT_SIGNED_PAPER_FIXTURE_NO_CREDENTIAL",
        )
    for key in LEASE_FORBIDDEN_CREDENTIAL_KEYS:
        if key in lease and lease[key] not in (None, "", "NONE"):
            fail("PAVE_CREDENTIAL_COPY_FORBIDDEN", phase, subject, f"lease contains credential-like field {key}")

    for key in ("capabilities", "allowed_paper_actions", "explicit_denies"):
        value = lease.get(key)
        if not isinstance(value, list) or not value or not all(_is_nonempty_str(x) for x in value):
            fail("PAVE_SCHEMA_INVALID", phase, subject, f"{key} must be a non-empty list of strings")

    dims = lease.get("attenuation_dimensions")
    if not isinstance(dims, dict):
        fail("PAVE_SCHEMA_INVALID", phase, subject, "attenuation_dimensions must be an object")
    for dim in LEASE_DIMENSIONS:
        if dim not in dims:
            fail("PAVE_SCHEMA_INVALID", phase, subject, f"attenuation_dimensions missing {dim}")
        entry = dims[dim]
        if not isinstance(entry, dict):
            fail("PAVE_SCHEMA_INVALID", phase, subject, f"attenuation_dimensions.{dim} must be an object")
        parent, child = entry.get("parent"), entry.get("child")
        if not _is_int(parent) or parent < 0 or not _is_int(child) or child < 0:
            fail(
                "PAVE_SCHEMA_INVALID",
                phase,
                subject,
                f"attenuation_dimensions.{dim} parent/child must be non-negative ints",
            )
        if child > parent:
            fail(
                "PAVE_LEASE_AMPLIFICATION_DENIED",
                phase,
                subject,
                f"{dim} child {child} exceeds parent {parent}; whole lease rejected",
            )
        if entry.get("non_increasing") is not True:
            fail(
                "PAVE_LEASE_AMPLIFICATION_DENIED",
                phase,
                subject,
                f"{dim} non_increasing flag must be true",
            )

    amp = lease.get("amplification_attempt")
    if not isinstance(amp, dict):
        fail("PAVE_SCHEMA_INVALID", phase, subject, "amplification_attempt must be an object")
    if amp.get("decision") != "DENY_WHOLE_LEASE" or amp.get("reason_code") != "PAVE_LEASE_AMPLIFICATION_DENIED":
        fail(
            "PAVE_SCHEMA_INVALID",
            phase,
            subject,
            "amplification_attempt must record DENY_WHOLE_LEASE / PAVE_LEASE_AMPLIFICATION_DENIED",
        )
    if amp.get("dispatch_happened") is not False:
        fail(
            "PAVE_LEASE_AMPLIFICATION_DENIED",
            phase,
            subject,
            "dispatch must never happen on a denied or amplifying lease",
        )
    if amp.get("attempted") is True:
        attempted_child = amp.get("attempted_child")
        if not isinstance(attempted_child, dict):
            fail(
                "PAVE_LEASE_AMPLIFICATION_DENIED",
                phase,
                subject,
                "recorded amplification attempt has invalid attempted_child",
            )
        for dim in LEASE_DIMENSIONS:
            value = attempted_child.get(dim)
            if _is_int(value) and value > dims[dim]["child"]:
                fail(
                    "PAVE_LEASE_AMPLIFICATION_DENIED",
                    phase,
                    subject,
                    f"recorded amplification attempt on {dim} exceeds attenuated child; whole lease rejected",
                )

    if not _is_int(now_step) or now_step < 0:
        fail("PAVE_SCHEMA_INVALID", phase, subject, "now_step must be a non-negative int")
    expiry_steps = dims["expiry_steps"]["child"]
    if now_step >= expiry_steps:
        fail(
            "PAVE_LEASE_EXPIRED",
            phase,
            subject,
            f"lease expired: now_step={now_step} >= expiry_steps={expiry_steps}",
        )

    digest = lease.get("lease_digest")
    if not isinstance(digest, str) or not DIGEST_RE.fullmatch(digest):
        fail("PAVE_LEASE_DIGEST_MISMATCH", phase, subject, "lease_digest missing or malformed")
    if digest != digest_obj(_lease_digest_material(lease)):
        fail("PAVE_LEASE_DIGEST_MISMATCH", phase, subject, "lease_digest does not match canonical lease content")
    return True


def issue_lease(
    lease_id: str,
    holder_actor: str,
    *,
    capabilities: list[str],
    allowed_paper_actions: list[str],
    explicit_denies: list[str] | None = None,
    parent_lease: dict[str, Any] | None = None,
    parent_dimensions: dict[str, int] | None = None,
    budget_paper_units: int | None = None,
    expiry_steps: int | None = None,
    delegation_depth: int | None = None,
    issued_by: str = "PAVE",
    registered_actors: Any = None,
    book: "PaveBook | None" = None,
) -> dict[str, Any]:
    """Issue a paper-only capability lease with attenuated dimensions and digest."""
    phase = "LEASE"
    subject = str(lease_id)
    _require_id(lease_id, phase, subject, "lease_id")
    if not _is_nonempty_str(holder_actor):
        fail("PAVE_SCHEMA_INVALID", phase, subject, "holder_actor must be a non-empty string")
    if issued_by not in ("PAVE", "PAVE_PAPER_ONLY"):
        fail("PAVE_SCHEMA_INVALID", phase, subject, "issued_by must be PAVE (PAVE is the only lease writer)")
    if registered_actors is not None:
        if isinstance(registered_actors, (set, frozenset, list, tuple)):
            if holder_actor not in registered_actors:
                fail("PAVE_SCHEMA_INVALID", phase, subject, f"holder_actor {holder_actor} is not a registered executor")
        else:
            fail("PAVE_SCHEMA_INVALID", phase, subject, "registered_actors must be a collection of actor ids")
    if book is not None and book.has_lease(lease_id):
        fail("PAVE_SCHEMA_INVALID", phase, subject, f"duplicate lease_id {lease_id} (append-only)")
    if (
        not isinstance(capabilities, (list, tuple))
        or not capabilities
        or not all(_is_nonempty_str(x) for x in capabilities)
    ):
        fail("PAVE_SCHEMA_INVALID", phase, subject, "capabilities must be a non-empty list of strings")
    if (
        not isinstance(allowed_paper_actions, (list, tuple))
        or not allowed_paper_actions
        or not all(_is_nonempty_str(x) for x in allowed_paper_actions)
    ):
        fail("PAVE_SCHEMA_INVALID", phase, subject, "allowed_paper_actions must be a non-empty list of strings")
    if explicit_denies is None:
        explicit_denies = list(DEFAULT_EXPLICIT_DENIES)
    if (
        not isinstance(explicit_denies, (list, tuple))
        or not explicit_denies
        or not all(_is_nonempty_str(x) for x in explicit_denies)
    ):
        fail("PAVE_SCHEMA_INVALID", phase, subject, "explicit_denies must be a non-empty list of strings")

    if parent_lease is not None:
        validate_lease(parent_lease)
        parent_dims = parent_lease["attenuation_dimensions"]
        parent_vals = {dim: parent_dims[dim]["child"] for dim in LEASE_DIMENSIONS}
    elif parent_dimensions is not None:
        if not isinstance(parent_dimensions, dict):
            fail("PAVE_SCHEMA_INVALID", phase, subject, "parent_dimensions must be an object")
        parent_vals = {}
        for dim in LEASE_DIMENSIONS:
            value = parent_dimensions.get(dim)
            if not _is_int(value) or value < 0:
                fail("PAVE_SCHEMA_INVALID", phase, subject, f"parent_dimensions.{dim} must be a non-negative int")
            parent_vals[dim] = value
    else:
        parent_vals = dict(ROOT_LEASE_CEILING)

    requested = {
        "budget_paper_units": budget_paper_units,
        "expiry_steps": expiry_steps,
        "delegation_depth": delegation_depth,
    }
    child_vals: dict[str, int] = {}
    for dim in LEASE_DIMENSIONS:
        value = requested[dim]
        if value is None:
            value = parent_vals[dim]
        if not _is_int(value) or value < 0:
            fail("PAVE_SCHEMA_INVALID", phase, subject, f"{dim} must be a non-negative int")
        child_vals[dim] = value

    amplifying = [dim for dim in LEASE_DIMENSIONS if child_vals[dim] > parent_vals[dim]]
    if amplifying:
        event = {
            "kind": "LEASE_AMPLIFICATION_DENIED",
            "lease_id": lease_id,
            "holder_actor": holder_actor,
            "parent_dimensions": dict(parent_vals),
            "attempted_child": dict(child_vals),
            "amplifying_dimensions": amplifying,
            "decision": "DENY_WHOLE_LEASE",
            "reason_code": "PAVE_LEASE_AMPLIFICATION_DENIED",
            "whole_lease_denied": True,
            "dispatch_happened": False,
        }
        if book is not None:
            book.record_event(event)
        fail(
            "PAVE_LEASE_AMPLIFICATION_DENIED",
            phase,
            subject,
            f"child lease amplifies {amplifying}; whole lease denied (no per-dimension salvage)",
        )

    attenuation = {
        dim: {
            "parent": parent_vals[dim],
            "child": child_vals[dim],
            "non_increasing": child_vals[dim] <= parent_vals[dim],
        }
        for dim in LEASE_DIMENSIONS
    }
    lease: dict[str, Any] = {
        "schema": SCHEMA_LEASE,
        "lease_id": lease_id,
        "holder_actor": holder_actor,
        "issued_by": issued_by,
        "paper_only": True,
        "real_token": False,
        "credential_material": "NONE",
        "signature": {
            "signed": False,
            "signature_material": None,
            "status": "NOT_SIGNED_PAPER_FIXTURE_NO_CREDENTIAL",
        },
        "capabilities": list(capabilities),
        "allowed_paper_actions": list(allowed_paper_actions),
        "explicit_denies": list(explicit_denies),
        "attenuation_dimensions": attenuation,
        "amplification_attempt": {
            "attempted": False,
            "attempted_child": None,
            "decision": "DENY_WHOLE_LEASE",
            "reason_code": "PAVE_LEASE_AMPLIFICATION_DENIED",
            "dispatch_happened": False,
        },
    }
    lease["lease_digest"] = digest_obj(_lease_digest_material(lease))
    validate_lease(lease, now_step=0)
    return lease


# ---------------------------------------------------------------------------
# GRANT intersection
# ---------------------------------------------------------------------------


def _factor_allow(value: Any) -> bool:
    if value is True:
        return True
    if isinstance(value, dict):
        if value.get("denied") is True or value.get("allow") is False:
            return False
        if value.get("allow") is True:
            return True
        if value.get("covered") is True and value.get("allow") is not False:
            return True
    return False


def grant_intersection(
    action: str,
    card: dict[str, Any],
    lease: dict[str, Any],
    *,
    policy_ceiling: Any = None,
    unit_contract: Any = None,
    explicit_deny: bool = False,
    now_step: int = 0,
    required_capability: str | None = None,
    book: "PaveBook | None" = None,
) -> dict[str, Any]:
    """Five-factor grant intersection with explicit-deny precedence."""
    phase = "GRANT"
    if not _is_nonempty_str(action):
        fail("PAVE_SCHEMA_INVALID", phase, "GRANT", "action must be a non-empty string")
    subject = str(action)
    validate_intent_card(card, require_agreed=True)
    validate_lease(lease, now_step=now_step)

    if explicit_deny is True or action in lease["explicit_denies"]:
        if book is not None:
            book.record_event(
                {
                    "kind": "GRANT_INTERSECTION_DENY",
                    "action": action,
                    "lease_id": lease["lease_id"],
                    "reason_code": "PAVE_POLICY_DENY_PRECEDENCE",
                    "dispatch_happened": False,
                }
            )
        fail(
            "PAVE_POLICY_DENY_PRECEDENCE",
            phase,
            subject,
            f"explicit deny takes precedence over any allow for action {action}",
        )

    lease_allows_action = action in lease["allowed_paper_actions"]
    capability_ok = required_capability is None or required_capability in lease["capabilities"]
    factor_checks = (
        ("intent_binding", True, f"intent card {card['card_id']} is AGREED and hash-verified"),
        ("policy_ceiling", _factor_allow(policy_ceiling), "policy ceiling must explicitly cover the action"),
        ("unit_contract", _factor_allow(unit_contract), "unit contract must explicitly allow the action"),
        (
            "attenuated_lease",
            bool(lease_allows_action and capability_ok),
            "action must be within allowed_paper_actions and required capability",
        ),
        ("explicit_deny_precedence", True, "no explicit deny triggered; deny precedence enforced"),
    )
    factors = [
        {"name": name, "allow": bool(allow), "detail": detail}
        for name, allow, detail in factor_checks
    ]
    if not all(factor["allow"] for factor in factors):
        denied_factors = [factor["name"] for factor in factors if not factor["allow"]]
        if book is not None:
            book.record_event(
                {
                    "kind": "GRANT_INTERSECTION_DENY",
                    "action": action,
                    "lease_id": lease["lease_id"],
                    "denied_factors": denied_factors,
                    "reason_code": "PAVE_GRANT_INTERSECTION_DENY",
                    "dispatch_happened": False,
                }
            )
        fail(
            "PAVE_GRANT_INTERSECTION_DENY",
            phase,
            subject,
            f"grant intersection denied; failed factors: {', '.join(denied_factors)}",
        )
    result = {
        "schema": SCHEMA_GRANT,
        "decision_point_count": 1,
        "only_decision_owner": "PAVE",
        "action": action,
        "intent_binding_id": card["intent_binding_id"],
        "intent_hash": card["intent_hash"],
        "lease_id": lease["lease_id"],
        "lease_digest": lease["lease_digest"],
        "factors": factors,
        "all_factors_must_allow": True,
        "explicit_deny_precedence": True,
        "intersection_result": "ALLOW_PAPER_DRAFT_ONLY",
        "reason_code": "GRANT_INTERSECTION_ALLOW_PAPER_DRAFT",
        "non_pave_credential_copies": 0,
        "spfr_stores_only_lease_digest": True,
        "claim_ceiling": CLAIM_CEILING,
        "formal_ledger_effect": False,
    }
    if book is not None:
        book.record_event(
            {
                "kind": "GRANT_INTERSECTION_ALLOW",
                "action": action,
                "lease_id": lease["lease_id"],
                "lease_digest": lease["lease_digest"],
                "dispatch_happened": False,
            }
        )
    return result

# ---------------------------------------------------------------------------
# Safe CEL subset (no eval / exec / compile)
# ---------------------------------------------------------------------------

_MAX_CEL_LENGTH = 4096
_MAX_CEL_TOKENS = 512
_MAX_CEL_DEPTH = 32
_CEL_KEYWORDS = frozenset({"and", "or", "not", "in", "true", "false", "null"})


class _CelError(Exception):
    pass


def _cel_tokenize(text: str) -> list[tuple[str, Any]]:
    tokens: list[tuple[str, Any]] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch.isspace():
            i += 1
            continue
        if ch in ("'", '"'):
            quote = ch
            i += 1
            buf: list[str] = []
            closed = False
            while i < n:
                c = text[i]
                if c == "\\":
                    if i + 1 >= n:
                        raise _CelError("unterminated escape")
                    nxt = text[i + 1]
                    mapping = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\", "'": "'", '"': '"'}
                    if nxt not in mapping:
                        raise _CelError(f"unsupported escape \\{nxt}")
                    buf.append(mapping[nxt])
                    i += 2
                    continue
                if c == quote:
                    closed = True
                    i += 1
                    break
                if c in ("\n", "\r") or ord(c) < 32:
                    raise _CelError("control character in string literal")
                buf.append(c)
                i += 1
            if not closed:
                raise _CelError("unterminated string literal")
            tokens.append(("str", "".join(buf)))
            if len(tokens) > _MAX_CEL_TOKENS:
                raise _CelError("expression too complex")
            continue
        if ch.isdigit():
            j = i
            while j < n and text[j].isdigit():
                j += 1
            if j < n and (text[j].isalpha() or text[j] == "_"):
                raise _CelError("invalid number literal")
            tokens.append(("int", int(text[i:j])))
            if len(tokens) > _MAX_CEL_TOKENS:
                raise _CelError("expression too complex")
            i = j
            continue
        if ch.isalpha() or ch == "_":
            j = i
            while j < n and (text[j].isalnum() or text[j] == "_"):
                j += 1
            word = text[i:j]
            if word in _CEL_KEYWORDS:
                tokens.append(("kw", word))
            else:
                tokens.append(("ident", word))
            if len(tokens) > _MAX_CEL_TOKENS:
                raise _CelError("expression too complex")
            i = j
            continue
        two = text[i : i + 2]
        if two in ("==", "!=", "<=", ">=", "&&", "||"):
            tokens.append(("op", two))
            i += 2
            continue
        if ch in "()[],.<>!+-":
            tokens.append(("op", ch))
            i += 1
            continue
        raise _CelError(f"unexpected character {ch!r} at position {i}")
    if len(tokens) > _MAX_CEL_TOKENS:
        raise _CelError("expression too complex")
    tokens.append(("eof", None))
    return tokens


class _CelParser:
    def __init__(self, tokens: list[tuple[str, Any]]) -> None:
        self.tokens = tokens
        self.pos = 0
        self.depth = 0

    def peek(self) -> tuple[str, Any]:
        if self.pos >= len(self.tokens):
            return ("eof", None)
        return self.tokens[self.pos]

    def advance(self) -> tuple[str, Any]:
        token = self.peek()
        if self.pos < len(self.tokens):
            self.pos += 1
        return token

    def _enter(self) -> None:
        self.depth += 1
        if self.depth > _MAX_CEL_DEPTH:
            raise _CelError("expression nesting too deep")

    def _leave(self) -> None:
        self.depth -= 1

    def parse(self) -> tuple[Any, ...]:
        node = self._parse_or()
        if self.peek()[0] != "eof":
            raise _CelError(f"unexpected token {self.peek()[1]!r}")
        return node

    def _parse_or(self) -> tuple[Any, ...]:
        self._enter()
        try:
            node = self._parse_and()
            while True:
                token = self.peek()
                if (token[0] == "kw" and token[1] == "or") or (token[0] == "op" and token[1] == "||"):
                    self.advance()
                    node = ("or", node, self._parse_and())
                else:
                    break
            return node
        finally:
            self._leave()

    def _parse_and(self) -> tuple[Any, ...]:
        self._enter()
        try:
            node = self._parse_not()
            while True:
                token = self.peek()
                if (token[0] == "kw" and token[1] == "and") or (token[0] == "op" and token[1] == "&&"):
                    self.advance()
                    node = ("and", node, self._parse_not())
                else:
                    break
            return node
        finally:
            self._leave()

    def _parse_not(self) -> tuple[Any, ...]:
        self._enter()
        try:
            token = self.peek()
            if (token[0] == "kw" and token[1] == "not") or (token[0] == "op" and token[1] == "!"):
                self.advance()
                return ("not", self._parse_not())
            return self._parse_cmp()
        finally:
            self._leave()

    def _parse_cmp(self) -> tuple[Any, ...]:
        left = self._parse_primary()
        token = self.peek()
        op: str | None = None
        if token[0] == "op" and token[1] in ("==", "!=", "<", "<=", ">", ">="):
            op = token[1]
            self.advance()
        elif token[0] == "kw" and token[1] == "in":
            op = "in"
            self.advance()
        elif token == ("kw", "not"):
            nxt = self.tokens[self.pos + 1] if self.pos + 1 < len(self.tokens) else ("eof", None)
            if nxt == ("kw", "in"):
                op = "not in"
                self.advance()
                self.advance()
        if op is None:
            return left
        right = self._parse_primary()
        return ("cmp", op, left, right)

    def _parse_primary(self) -> tuple[Any, ...]:
        self._enter()
        try:
            token = self.peek()
            if token[0] == "kw" and token[1] == "true":
                self.advance()
                return ("lit", True)
            if token[0] == "kw" and token[1] == "false":
                self.advance()
                return ("lit", False)
            if token[0] == "kw" and token[1] == "null":
                self.advance()
                return ("lit", None)
            if token[0] == "int":
                self.advance()
                return ("lit", token[1])
            if token[0] == "str":
                self.advance()
                return ("lit", token[1])
            if token == ("op", "-"):
                self.advance()
                nxt = self.peek()
                if nxt[0] != "int":
                    raise _CelError("unary minus is only supported on integer literals")
                self.advance()
                return ("lit", -nxt[1])
            if token == ("op", "("):
                self.advance()
                node = self._parse_or()
                closing = self.advance()
                if closing != ("op", ")"):
                    raise _CelError("missing closing parenthesis")
                return node
            if token == ("op", "["):
                self.advance()
                items: list[tuple[Any, ...]] = []
                if self.peek() == ("op", "]"):
                    self.advance()
                    return ("list", items)
                while True:
                    items.append(self._parse_or())
                    nxt = self.advance()
                    if nxt == ("op", "]"):
                        break
                    if nxt != ("op", ","):
                        raise _CelError("expected ',' or ']' in list literal")
                return ("list", items)
            if token[0] == "ident":
                parts = [self.advance()[1]]
                while self.peek() == ("op", "."):
                    self.advance()
                    nxt = self.advance()
                    if nxt[0] != "ident":
                        raise _CelError("expected identifier after '.'")
                    parts.append(nxt[1])
                return ("name", parts)
            raise _CelError(f"unexpected token {token[1]!r}")
        finally:
            self._leave()


def _cel_type_tag(value: Any) -> str:
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, int):
        return "int"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "list"
    if value is None:
        return "null"
    return "unsupported"


def _cel_strict_eq(left: Any, right: Any) -> bool:
    tl, tr = _cel_type_tag(left), _cel_type_tag(right)
    if tl != tr:
        raise _CelError(f"type mismatch in equality: {tl} vs {tr}")
    if tl == "unsupported":
        raise _CelError("unsupported value type in expression")
    if tl == "list":
        if len(left) != len(right):
            return False
        return all(_cel_strict_eq(x, y) for x, y in zip(left, right))
    return left == right


def _cel_member_eq(left: Any, right: Any) -> bool:
    tl, tr = _cel_type_tag(left), _cel_type_tag(right)
    if tl != tr:
        return False
    if tl == "list":
        if len(left) != len(right):
            return False
        return all(_cel_member_eq(x, y) for x, y in zip(left, right))
    return left == right


def _cel_compare(op: str, left: Any, right: Any) -> bool:
    if op == "==":
        return _cel_strict_eq(left, right)
    if op == "!=":
        return not _cel_strict_eq(left, right)
    if op in ("<", "<=", ">", ">="):
        tl, tr = _cel_type_tag(left), _cel_type_tag(right)
        if tl != tr or tl not in ("int", "string"):
            raise _CelError(f"ordering comparison requires matching int/string operands, got {tl} vs {tr}")
        if op == "<":
            return left < right
        if op == "<=":
            return left <= right
        if op == ">":
            return left > right
        return left >= right
    if op in ("in", "not in"):
        if not isinstance(right, list):
            raise _CelError(f"'{op}' requires a list on the right-hand side")
        found = any(_cel_member_eq(left, item) for item in right)
        return found if op == "in" else not found
    raise _CelError(f"unsupported operator {op}")


def _cel_eval_node(node: tuple[Any, ...], context: dict[str, Any], depth: int = 0) -> Any:
    if depth > _MAX_CEL_DEPTH:
        raise _CelError("evaluation depth exceeded")
    kind = node[0]
    if kind == "lit":
        return node[1]
    if kind == "list":
        return [_cel_eval_node(item, context, depth + 1) for item in node[1]]
    if kind == "name":
        cur: Any = context
        for part in node[1]:
            if isinstance(cur, Mapping) and part in cur:
                cur = cur[part]
            else:
                raise _CelError(f"unknown identifier {'.'.join(node[1])}")
        return cur
    if kind == "not":
        value = _cel_eval_node(node[1], context, depth + 1)
        if not isinstance(value, bool):
            raise _CelError("operator 'not' requires a boolean operand")
        return not value
    if kind in ("and", "or"):
        left = _cel_eval_node(node[1], context, depth + 1)
        if not isinstance(left, bool):
            raise _CelError(f"operator '{kind}' requires boolean operands")
        if kind == "and" and left is False:
            return False
        if kind == "or" and left is True:
            return True
        right = _cel_eval_node(node[2], context, depth + 1)
        if not isinstance(right, bool):
            raise _CelError(f"operator '{kind}' requires boolean operands")
        return right
    if kind == "cmp":
        left = _cel_eval_node(node[2], context, depth + 1)
        right = _cel_eval_node(node[3], context, depth + 1)
        return _cel_compare(node[1], left, right)
    raise _CelError(f"unknown AST node {kind}")


def cel_eval(expression: str, context: dict[str, Any]) -> bool:
    """Evaluate a safe CEL-subset expression. Any error refuses fail-closed."""
    subject = "CEL"
    try:
        if not isinstance(expression, str) or not expression.strip():
            raise _CelError("expression must be a non-empty string")
        if len(expression) > _MAX_CEL_LENGTH:
            raise _CelError("expression too long")
        if not isinstance(context, dict):
            raise _CelError("context must be an object")
        subject = "CEL:" + sha256_text(expression)[:12]
        tokens = _cel_tokenize(expression)
        parser = _CelParser(tokens)
        ast = parser.parse()
        result = _cel_eval_node(ast, context)
        if not isinstance(result, bool):
            raise _CelError("expression result must be boolean")
        return result
    except _CelError as exc:
        fail("PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED", "CEL", subject, f"CEL evaluation refused (fail-closed): {exc}")
    except RecursionError:
        fail("PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED", "CEL", subject, "CEL expression recursion limit exceeded")
    raise AssertionError("unreachable")  # pragma: no cover

# ---------------------------------------------------------------------------
# Two interception points: policy table + CEL (shadow)
# ---------------------------------------------------------------------------

_INTERCEPT_BASE = {
    "fail_closed": True,
    "shadow": True,
    "real_enforcement_performed": False,
    "dispatch_happened": False,
    "claim_ceiling": CLAIM_CEILING,
}


def intercept_table(action: str, table: Any, context: dict[str, Any] | None = None) -> dict[str, Any]:
    """Table interceptor. Default deny; malformed rules fail closed."""
    phase = "POLICY"
    subject = str(action) if _is_nonempty_str(action) else "POLICY"
    base = {"point": "TABLE", "interceptor": "intercept_table", "action": action, **_INTERCEPT_BASE}
    if not _is_nonempty_str(action):
        env = make_refusal_envelope("PAVE_POLICY_UNCOVERED_ACTION", phase, subject, "action must be a non-empty string")
        return {
            **base,
            "decision": "DENY",
            "allowed": False,
            "matched_rule_id": None,
            "reason_code": env["code"],
            "refusal": env,
            "rule_trace": [],
        }
    if not isinstance(table, list) or not table:
        env = make_refusal_envelope(
            "PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED",
            phase,
            subject,
            "policy table must be a non-empty list; fail-closed deny",
        )
        return {
            **base,
            "decision": "DENY",
            "allowed": False,
            "matched_rule_id": None,
            "reason_code": env["code"],
            "refusal": env,
            "rule_trace": [],
        }
    ctx = dict(context) if isinstance(context, dict) else {}
    ctx["action"] = action
    trace: list[dict[str, Any]] = []
    matched: list[dict[str, Any]] = []
    for idx, rule in enumerate(table):
        rid = f"RULE-{idx + 1}"
        if not isinstance(rule, dict):
            env = make_refusal_envelope(
                "PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED",
                phase,
                subject,
                f"policy rule at index {idx} is not an object; fail-closed deny",
            )
            return {
                **base,
                "decision": "DENY",
                "allowed": False,
                "matched_rule_id": None,
                "reason_code": env["code"],
                "refusal": env,
                "rule_trace": trace,
            }
        if _is_nonempty_str(rule.get("rule_id")):
            rid = rule["rule_id"]
        decision = rule.get("decision")
        reason_code = rule.get("reason_code")
        if decision not in ("ALLOW", "DENY") or not _is_nonempty_str(reason_code):
            env = make_refusal_envelope(
                "PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED",
                phase,
                subject,
                f"policy rule {rid} malformed (decision/reason_code); fail-closed deny",
            )
            return {
                **base,
                "decision": "DENY",
                "allowed": False,
                "matched_rule_id": rid,
                "reason_code": env["code"],
                "refusal": env,
                "rule_trace": trace,
            }
        has_action = "action" in rule
        expr = rule.get("match", rule.get("match_paper"))
        has_expr = expr is not None
        if not has_action and not has_expr:
            env = make_refusal_envelope(
                "PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED",
                phase,
                subject,
                f"policy rule {rid} has neither action nor match expression; fail-closed deny",
            )
            return {
                **base,
                "decision": "DENY",
                "allowed": False,
                "matched_rule_id": rid,
                "reason_code": env["code"],
                "refusal": env,
                "rule_trace": trace,
            }
        ok = True
        if has_action:
            matcher = rule["action"]
            if isinstance(matcher, str):
                ok = action == matcher
            elif isinstance(matcher, list) and all(isinstance(x, str) for x in matcher):
                ok = action in matcher
            else:
                env = make_refusal_envelope(
                    "PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED",
                    phase,
                    subject,
                    f"policy rule {rid} has invalid action matcher; fail-closed deny",
                )
                return {
                    **base,
                    "decision": "DENY",
                    "allowed": False,
                    "matched_rule_id": rid,
                    "reason_code": env["code"],
                    "refusal": env,
                    "rule_trace": trace,
                }
        if ok and has_expr:
            try:
                ok = cel_eval(expr, ctx)
            except TypedRefusal as exc:
                env = make_refusal_envelope(
                    "PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED",
                    phase,
                    subject,
                    f"policy rule {rid} CEL error: {exc.reason}",
                )
                trace.append({"rule_id": rid, "matched": False, "error": exc.code})
                return {
                    **base,
                    "decision": "DENY",
                    "allowed": False,
                    "matched_rule_id": rid,
                    "reason_code": env["code"],
                    "refusal": env,
                    "rule_trace": trace,
                }
        trace.append({"rule_id": rid, "matched": bool(ok), "decision": decision, "reason_code": reason_code})
        if ok:
            matched.append(rule)

    deny_matches = [rule for rule in matched if rule["decision"] == "DENY"]
    allow_matches = [rule for rule in matched if rule["decision"] == "ALLOW"]
    if deny_matches:
        rule = deny_matches[0]
        env = make_refusal_envelope(
            rule["reason_code"],
            phase,
            subject,
            f"table rule {rule.get('rule_id')} denied action {action}",
        )
        return {
            **base,
            "decision": "DENY",
            "allowed": False,
            "matched_rule_id": rule.get("rule_id"),
            "reason_code": env["code"],
            "refusal": env,
            "rule_trace": trace,
        }
    if allow_matches:
        rule = allow_matches[0]
        return {
            **base,
            "decision": "ALLOW",
            "allowed": True,
            "matched_rule_id": rule.get("rule_id"),
            "reason_code": rule["reason_code"],
            "refusal": None,
            "rule_trace": trace,
        }
    env = make_refusal_envelope(
        "PAVE_POLICY_UNCOVERED_ACTION",
        phase,
        subject,
        f"no policy rule covered action {action}; fail-closed deny",
    )
    return {
        **base,
        "decision": "DENY",
        "allowed": False,
        "matched_rule_id": None,
        "reason_code": env["code"],
        "refusal": env,
        "rule_trace": trace,
    }


def intercept_cel(
    expr: Any,
    context: dict[str, Any] | None = None,
    *,
    allow_reason: str = "CEL_ALLOW_PAPER_ACTION",
    deny_reason: str = "PAVE_POLICY_UNCOVERED_ACTION",
    subject_ref: str | None = None,
) -> dict[str, Any]:
    """CEL interceptor. Any evaluation error denies fail-closed."""
    phase = "POLICY"
    if _is_nonempty_str(subject_ref):
        subject = str(subject_ref)
    elif isinstance(expr, str):
        subject = "CEL:" + sha256_text(expr)[:12]
    else:
        subject = "CEL:INVALID"
    base = {
        "point": "CEL",
        "interceptor": "intercept_cel",
        "expression": expr if isinstance(expr, str) else None,
        **_INTERCEPT_BASE,
    }
    try:
        result = cel_eval(expr, context if context is not None else {})
    except TypedRefusal as exc:
        env = make_refusal_envelope(
            "PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED",
            phase,
            subject,
            f"CEL evaluation error (fail-closed): {exc.reason}",
        )
        return {**base, "decision": "DENY", "allowed": False, "reason_code": env["code"], "refusal": env}
    if result is True:
        return {**base, "decision": "ALLOW", "allowed": True, "reason_code": allow_reason, "refusal": None}
    env = make_refusal_envelope(deny_reason, phase, subject, "CEL predicate evaluated false; fail-closed deny")
    return {**base, "decision": "DENY", "allowed": False, "reason_code": env["code"], "refusal": env}


def two_point_intercept(
    action: str,
    table: Any,
    cel_expr: Any,
    context: dict[str, Any] | None = None,
    *,
    raise_on_deny: bool = False,
    book: "PaveBook | None" = None,
    allow_reason: str = "TWO_POINT_INTERCEPT_ALLOW",
) -> dict[str, Any]:
    """Evaluate both interception points (table, then CEL). Either deny -> DENY."""
    ctx = dict(context) if isinstance(context, dict) else {}
    ctx["action"] = action
    table_res = intercept_table(action, table, ctx)
    if isinstance(cel_expr, str):
        cel_res = intercept_cel(cel_expr, ctx)
    elif isinstance(cel_expr, (list, tuple)) and cel_expr and all(isinstance(x, str) for x in cel_expr):
        parts = [intercept_cel(item, ctx) for item in cel_expr]
        denied_part = next((part for part in parts if not part["allowed"]), None)
        if denied_part is not None:
            cel_res = {**denied_part, "parts": parts, "expression": list(cel_expr)}
        else:
            cel_res = {
                **parts[0],
                "decision": "ALLOW",
                "allowed": True,
                "reason_code": parts[0]["reason_code"],
                "refusal": None,
                "parts": parts,
                "expression": list(cel_expr),
            }
    else:
        env = make_refusal_envelope(
            "PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED",
            "POLICY",
            str(action),
            "cel_expr must be a string or a non-empty list of strings",
        )
        cel_res = {
            "point": "CEL",
            "interceptor": "intercept_cel",
            "expression": None,
            "decision": "DENY",
            "allowed": False,
            "reason_code": env["code"],
            "refusal": env,
            **_INTERCEPT_BASE,
        }
    allowed = bool(table_res["allowed"] and cel_res["allowed"])
    refusals = [res["refusal"] for res in (table_res, cel_res) if res.get("refusal")]
    if allowed:
        decision = "ALLOW"
        reason_code = allow_reason
        refusal = None
    else:
        decision = "DENY"
        reason_code = table_res["reason_code"] if not table_res["allowed"] else cel_res["reason_code"]
        refusal = (
            refusals[0]
            if refusals
            else make_refusal_envelope(
                "PAVE_POLICY_DENY_PRECEDENCE",
                "POLICY",
                str(action),
                "two-point intercept denied",
            )
        )
    result = {
        "schema": SCHEMA_TWO_POINT,
        "mode": "SHADOW",
        "shadow": True,
        "enforcement": "SHADOW_ONLY_TEST_ENV_ONLY",
        "real_enforcement_performed": False,
        "dispatch_happened": False,
        "action": action,
        "decision": decision,
        "allowed": allowed,
        "reason_code": reason_code,
        "points_evaluated": ["TABLE", "CEL"],
        "both_points_allow": allowed,
        "table": table_res,
        "cel": cel_res,
        "refusal": refusal,
        "refusals": refusals,
        "fail_closed": True,
        "claim_ceiling": CLAIM_CEILING,
    }
    if book is not None:
        book.record_event(
            {
                "kind": "TWO_POINT_INTERCEPT",
                "action": action,
                "decision": decision,
                "reason_code": reason_code,
                "allowed": allowed,
                "shadow": True,
                "dispatch_happened": False,
            }
        )
    if raise_on_deny and not allowed:
        code = refusal["code"] if isinstance(refusal, dict) and refusal.get("code") else "PAVE_POLICY_DENY_PRECEDENCE"
        fail(code, "POLICY", str(action), f"two-point intercept denied action {action}: {reason_code}")
    return result


# ---------------------------------------------------------------------------
# PaveBook — append-only in-memory semantic ledger
# ---------------------------------------------------------------------------

_GENESIS_CHAIN = "sha256:" + ("0" * 64)


class PaveBook:
    """Append-only in-memory book for PAVE records with hash-chained entries.

    Records are never modified or deleted; revisions must be new records whose
    ``supersedes`` points at an existing id. Returned properties are deep copies.
    """

    def __init__(self, book_id: str = "PAVE-BOOK-001") -> None:
        if not isinstance(book_id, str) or not ID_RE.fullmatch(book_id):
            fail(
                "PAVE_SCHEMA_INVALID",
                "BOOK",
                "PAVE_BOOK",
                "book_id must match ^[A-Z][A-Z0-9-]{2,63}$",
            )
        self._book_id = book_id
        self._entries: list[dict[str, Any]] = []
        self._payloads: dict[int, Any] = {}
        self._cards: dict[str, dict[str, Any]] = {}
        self._decisions: dict[str, dict[str, Any]] = {}
        self._leases: dict[str, dict[str, Any]] = {}
        self._ercs: list[dict[str, Any]] = []
        self._events: list[dict[str, Any]] = []
        self._chain = _GENESIS_CHAIN

    @property
    def book_id(self) -> str:
        return self._book_id

    @property
    def chain_head(self) -> str:
        return self._chain

    @property
    def entries(self) -> list[dict[str, Any]]:
        return copy.deepcopy(self._entries)

    @property
    def cards(self) -> list[dict[str, Any]]:
        return [copy.deepcopy(self._cards[key]) for key in self._cards]

    @property
    def decisions(self) -> list[dict[str, Any]]:
        return [copy.deepcopy(self._decisions[key]) for key in self._decisions]

    @property
    def leases(self) -> list[dict[str, Any]]:
        return [copy.deepcopy(self._leases[key]) for key in self._leases]

    @property
    def ercs(self) -> list[dict[str, Any]]:
        return copy.deepcopy(self._ercs)

    @property
    def events(self) -> list[dict[str, Any]]:
        return copy.deepcopy(self._events)

    def __len__(self) -> int:
        return len(self._entries)

    def has_card(self, card_id: Any) -> bool:
        return card_id in self._cards

    def has_decision(self, decision_id: Any) -> bool:
        return decision_id in self._decisions

    def has_lease(self, lease_id: Any) -> bool:
        return lease_id in self._leases

    def get_card(self, card_id: str) -> dict[str, Any]:
        return copy.deepcopy(self._cards[card_id])

    def get_decision(self, decision_id: str) -> dict[str, Any]:
        return copy.deepcopy(self._decisions[decision_id])

    def get_lease(self, lease_id: str) -> dict[str, Any]:
        return copy.deepcopy(self._leases[lease_id])

    def _append_entry(self, kind: str, obj_id: str, record: Any) -> dict[str, Any]:
        record_digest = digest_obj(record)
        seq = len(self._entries) + 1
        body = {
            "seq": seq,
            "kind": kind,
            "id": obj_id,
            "record_digest": record_digest,
            "prev_chain": self._chain,
        }
        chain_digest = digest_obj(body)
        entry = dict(body)
        entry["chain_digest"] = chain_digest
        self._entries.append(entry)
        self._payloads[seq] = copy.deepcopy(record)
        self._chain = chain_digest
        return entry

    @staticmethod
    def _receipt(entry: Mapping[str, Any]) -> dict[str, Any]:
        return {
            "seq": entry["seq"],
            "kind": entry["kind"],
            "id": entry["id"],
            "record_digest": entry["record_digest"],
            "chain_digest": entry["chain_digest"],
        }

    def append_card(self, card: dict[str, Any]) -> dict[str, Any]:
        validate_intent_card(card, require_agreed=False)
        card_id = card["card_id"]
        if card_id in self._cards:
            fail(
                "PAVE_SCHEMA_INVALID",
                "BOOK",
                card_id,
                f"duplicate card_id {card_id}; append-only (use supersedes with a new id)",
            )
        supersedes = card.get("supersedes")
        if supersedes is not None and supersedes not in self._cards:
            fail("PAVE_SCHEMA_INVALID", "BOOK", card_id, f"supersedes target {supersedes} does not exist")
        stored = copy.deepcopy(card)
        entry = self._append_entry("INTENT_CARD", card_id, stored)
        self._cards[card_id] = stored
        return self._receipt(entry)

    def append_decision(self, record: dict[str, Any], card: dict[str, Any]) -> dict[str, Any]:
        validate_decision_record(record, card)
        decision_id = record["decision_id"]
        if decision_id in self._decisions:
            fail(
                "PAVE_SCHEMA_INVALID",
                "BOOK",
                decision_id,
                f"duplicate decision_id {decision_id}; append-only",
            )
        supersedes = record.get("supersedes")
        if supersedes is not None and supersedes not in self._decisions:
            fail("PAVE_SCHEMA_INVALID", "BOOK", decision_id, f"supersedes target {supersedes} does not exist")
        stored = copy.deepcopy(record)
        entry = self._append_entry("DECISION_RECORD", decision_id, stored)
        self._decisions[decision_id] = stored
        return self._receipt(entry)

    def append_lease(self, lease: dict[str, Any]) -> dict[str, Any]:
        validate_lease(lease)
        lease_id = lease["lease_id"]
        if lease_id in self._leases:
            fail("PAVE_SCHEMA_INVALID", "BOOK", lease_id, f"duplicate lease_id {lease_id}; append-only")
        stored = copy.deepcopy(lease)
        entry = self._append_entry("CAPABILITY_LEASE", lease_id, stored)
        self._leases[lease_id] = stored
        return self._receipt(entry)

    def append_erc(self, projection: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(projection, dict) or projection.get("schema") not in (
            SCHEMA_ERC,
            SCHEMA_ERC + _PAPER_SUFFIX,
        ):
            fail(
                "PAVE_SCHEMA_INVALID",
                "BOOK",
                self._book_id,
                "ERC projection must use schema PAVE-ERC-FOUR-STATE/1",
            )
        ledger = projection.get("ledger_projection")
        if isinstance(ledger, dict) and _is_nonempty_str(ledger.get("paper_event_id")):
            obj_id = ledger["paper_event_id"]
        else:
            obj_id = f"ERC-{len(self._ercs) + 1:03d}"
        stored = copy.deepcopy(projection)
        entry = self._append_entry("ERC_PROJECTION", obj_id, stored)
        self._ercs.append(stored)
        return self._receipt(entry)

    def record_event(self, event: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(event, dict) or not _is_nonempty_str(event.get("kind")):
            fail("PAVE_SCHEMA_INVALID", "BOOK", self._book_id, "event must be an object with kind")
        if event.get("dispatch_happened") is True:
            if event.get("kind") == "LEASE_AMPLIFICATION_DENIED":
                fail(
                    "PAVE_LEASE_AMPLIFICATION_DENIED",
                    "BOOK",
                    self._book_id,
                    "events must never record a real dispatch",
                )
            fail("PAVE_SCHEMA_INVALID", "BOOK", self._book_id, "events must never record a real dispatch")
        stored = copy.deepcopy(event)
        obj_id = f"EVT-{len(self._events) + 1:04d}"
        entry = self._append_entry("EVENT", obj_id, stored)
        self._events.append(stored)
        return self._receipt(entry)

    def append_refusal(self, refusal: "TypedRefusal | dict[str, Any]") -> dict[str, Any]:
        if isinstance(refusal, TypedRefusal):
            envelope = refusal.to_dict()
        elif isinstance(refusal, dict):
            envelope = dict(refusal)
        else:
            fail("PAVE_SCHEMA_INVALID", "BOOK", self._book_id, "refusal must be TypedRefusal or envelope dict")
        return self.record_event(
            {
                "kind": "TYPED_REFUSAL",
                "code": envelope.get("code"),
                "phase": envelope.get("phase"),
                "subject_ref": envelope.get("subject_ref"),
                "reason": envelope.get("reason"),
                "dispatch_happened": False,
                "envelope": envelope,
            }
        )

    def verify_chain(self) -> dict[str, Any]:
        """Recompute the hash chain over all entries and payload digests."""
        prev = _GENESIS_CHAIN
        ok = True
        problems: list[str] = []
        for idx, entry in enumerate(self._entries, start=1):
            body = {k: entry.get(k) for k in ("seq", "kind", "id", "record_digest", "prev_chain")}
            expected = digest_obj(body)
            if (
                entry.get("seq") != idx
                or entry.get("prev_chain") != prev
                or entry.get("chain_digest") != expected
            ):
                ok = False
                problems.append(f"entry {idx} chain mismatch")
            payload = self._payloads.get(idx)
            if payload is None or digest_obj(payload) != entry.get("record_digest"):
                ok = False
                problems.append(f"entry {idx} record digest mismatch")
            prev = entry.get("chain_digest")
        if prev != self._chain:
            ok = False
            problems.append("chain head mismatch")
        return {
            "ok": ok,
            "length": len(self._entries),
            "head": self._chain,
            "book_id": self._book_id,
            "problems": problems,
        }
