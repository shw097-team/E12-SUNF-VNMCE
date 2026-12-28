"""A-surface intent compiler.

Compiles an Owner's verbatim words plus explicit scope, acceptance, budget,
and assumptions into a deterministic A-surface intent card. The card is only
``CANDIDATE_ONLY``; MAKER is not a verifier or acceptor.
"""

from __future__ import annotations

from typing import Any, Mapping

from .primitives import (
    ARTIFICIAL_LEVEL,
    CLAIM_CEILING,
    OS_LEVEL_ARTIFICIAL_CLAIM,
    STATUS_CANDIDATE_ONLY,
    digest_obj,
    guard_forbidden_claims,
    prefixed_sha256_text,
    refuse,
    require_mapping,
    require_text,
)

INTENT_CARD_SCHEMA = "MAKER-A-INTENT-CARD/1"
PHASE = "A_INTENT"

_AMBIGUOUS_MARKERS = (
    "隨便",
    "都可以",
    "你看著辦",
    "不知道",
    "幫我弄一下",
    "弄一下就好",
    "好用的東西",
    "whatever",
    "anything",
    "somehow",
    "make it better",
)

_GENERIC_SCOPE_ITEMS = {
    "東西",
    "全部",
    "所有",
    "其他",
    "等等",
    "something",
    "anything",
    "everything",
    "all",
}

_GENERIC_OUTPUT_FORMS = {
    "隨便",
    "都可以",
    "任何形式",
    "whatever",
    "anything",
}

_ALLOWED_BUDGET_MODES = {
    "PILOT_FIXTURE_ONLY",
    "TEST_ENV_ONLY",
}

_ALLOWED_ASSUMPTION_STATUSES = {
    "CANDIDATE_ASSUMPTION",
    "UNVERIFIED_ASSUMPTION",
    "LOCKED_UNVERIFIED_ASSUMPTION",
}

_OVERCLAIM_ASSUMPTION_STATUSES = {
    "ACCEPTED",
    "CONFIRMED",
    "DONE",
    "FACT",
    "PROVEN",
    "VERIFIED",
}


def _is_int_not_bool(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _string_list(
    value: Any,
    *,
    field: str,
    subject_ref: str,
    code: str,
) -> list[str]:
    if not isinstance(value, list) or not value:
        refuse(code, PHASE, subject_ref, f"{field} must be a non-empty list")
    result: list[str] = []
    for idx, item in enumerate(value):
        if not isinstance(item, str) or not item.strip():
            refuse(
                code,
                PHASE,
                subject_ref,
                f"{field}[{idx}] must be a non-empty string",
            )
        result.append(item.strip())
    return result


def _normalize_scope(scope: Any, *, subject_ref: str) -> dict[str, Any]:
    scope = require_mapping(
        scope,
        field="scope",
        phase=PHASE,
        subject_ref=subject_ref,
        code="MAKER_SCOPE_VIOLATION",
    )
    in_scope = _string_list(
        scope.get("in_scope"),
        field="scope.in_scope",
        subject_ref=subject_ref,
        code="MAKER_SCOPE_VIOLATION",
    )
    out_of_scope = _string_list(
        scope.get("out_of_scope"),
        field="scope.out_of_scope",
        subject_ref=subject_ref,
        code="MAKER_SCOPE_VIOLATION",
    )
    input_refs = _string_list(
        scope.get("input_refs"),
        field="scope.input_refs",
        subject_ref=subject_ref,
        code="MAKER_SCOPE_VIOLATION",
    )
    output_form = require_text(
        scope.get("output_form"),
        field="scope.output_form",
        phase=PHASE,
        subject_ref=subject_ref,
        code="MAKER_SCOPE_VIOLATION",
    ).strip()
    normalized = {
        "in_scope": in_scope,
        "out_of_scope": out_of_scope,
        "input_refs": input_refs,
        "output_form": output_form,
    }
    normalized["scope_digest"] = digest_obj(normalized)
    return normalized


def _normalize_acceptance(
    acceptance: Any,
    *,
    subject_ref: str,
) -> tuple[dict[str, Any], bool]:
    if not isinstance(acceptance, Mapping):
        refuse(
            "MAKER_ACCEPTANCE_MISSING",
            PHASE,
            subject_ref,
            "acceptance definition is required",
        )
    if acceptance.get("maker_can_accept") is True:
        refuse(
            "MAKER_SELF_ACCEPTANCE_FORBIDDEN",
            PHASE,
            subject_ref,
            "maker cannot be granted acceptance authority",
        )
    if acceptance.get("frozen_before_work") is False:
        refuse(
            "MAKER_ACCEPTANCE_NOT_FROZEN",
            PHASE,
            subject_ref,
            "acceptance must be frozen before work",
        )
    if acceptance.get("post_hoc_changes_allowed") is True:
        refuse(
            "MAKER_ACCEPTANCE_NOT_FROZEN",
            PHASE,
            subject_ref,
            "post-hoc acceptance changes are forbidden",
        )

    raw_criteria = acceptance.get("criteria")
    if not isinstance(raw_criteria, list) or not raw_criteria:
        refuse(
            "MAKER_ACCEPTANCE_MISSING",
            PHASE,
            subject_ref,
            "acceptance.criteria must be a non-empty list",
        )
    mandatory_count = acceptance.get("mandatory_criteria_count")
    if not _is_int_not_bool(mandatory_count) or not (1 <= mandatory_count <= len(raw_criteria)):
        refuse(
            "MAKER_ACCEPTANCE_MISSING",
            PHASE,
            subject_ref,
            "mandatory_criteria_count must be between 1 and the number of criteria",
        )

    denominator = acceptance.get("denominator")
    if _is_int_not_bool(denominator):
        denominator_text = str(denominator)
    elif isinstance(denominator, str) and denominator.strip():
        denominator_text = denominator.strip()
    else:
        refuse(
            "MAKER_ACCEPTANCE_MISSING",
            PHASE,
            subject_ref,
            "acceptance.denominator is required",
        )

    criteria: list[dict[str, Any]] = []
    for idx, item in enumerate(raw_criteria):
        auto_id = f"AC-{idx + 1:02d}"
        if isinstance(item, str) and item.strip():
            criterion_id = auto_id
            text = item.strip()
            mandatory = idx < mandatory_count
        elif isinstance(item, Mapping):
            criterion_id = str(item.get("criterion_id") or item.get("id") or auto_id).strip()
            raw_text = item.get("text", item.get("criterion", item.get("description")))
            if not criterion_id or not isinstance(raw_text, str) or not raw_text.strip():
                refuse(
                    "MAKER_ACCEPTANCE_MISSING",
                    PHASE,
                    subject_ref,
                    f"acceptance.criteria[{idx}] needs a non-empty id and text",
                )
            text = raw_text.strip()
            if "mandatory" in item:
                mandatory = bool(item.get("mandatory"))
            else:
                mandatory = idx < mandatory_count
        else:
            refuse(
                "MAKER_ACCEPTANCE_MISSING",
                PHASE,
                subject_ref,
                f"acceptance.criteria[{idx}] must be a non-empty string or object",
            )
        criteria.append(
            {
                "criterion_id": criterion_id,
                "text": text,
                "mandatory": mandatory,
            }
        )

    actual_mandatory = sum(1 for item in criteria if item["mandatory"])
    if actual_mandatory != mandatory_count:
        refuse(
            "MAKER_ACCEPTANCE_INVALID",
            PHASE,
            subject_ref,
            f"mandatory_criteria_count={mandatory_count} but criteria mark {actual_mandatory} mandatory",
        )

    frozen_core = {
        "criteria": criteria,
        "denominator": denominator_text,
        "mandatory_criteria_count": mandatory_count,
    }
    normalized = {
        **frozen_core,
        "frozen_before_work": True,
        "frozen": True,
        "frozen_digest": digest_obj(frozen_core),
        "change_policy": "CHANGES_REQUIRE_NEW_SUPERSEDING_CARD",
        "acceptance_authority": "OWNER_OR_INDEPENDENT_ACCEPTOR",
        "maker_is_acceptor": False,
        "maker_can_accept": False,
    }
    return normalized, "frozen_before_work" not in acceptance


def _non_negative_int(
    value: Any,
    *,
    field: str,
    subject_ref: str,
    reason: str,
) -> int:
    if not _is_int_not_bool(value) or value < 0:
        refuse("MAKER_BUDGET_EXCEEDED", PHASE, subject_ref, f"{field} {reason}")
    return value


def _normalize_budget(
    budget: Any,
    *,
    subject_ref: str,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    if not isinstance(budget, Mapping):
        refuse(
            "MAKER_BUDGET_MISSING",
            PHASE,
            subject_ref,
            "budget is required",
        )
    mode = budget.get("mode")
    if not isinstance(mode, str) or not mode.strip():
        refuse("MAKER_BUDGET_MISSING", PHASE, subject_ref, "budget.mode is required")
    mode = mode.strip()
    if mode not in _ALLOWED_BUDGET_MODES:
        refuse(
            "MAKER_BUDGET_MODE_FORBIDDEN",
            PHASE,
            subject_ref,
            f"budget.mode {mode!r} is not allowed in the pilot environment",
        )

    defaults: list[dict[str, Any]] = []
    unit_limit = budget.get("unit_limit")
    if not _is_int_not_bool(unit_limit) or unit_limit <= 0:
        refuse(
            "MAKER_BUDGET_EXCEEDED",
            PHASE,
            subject_ref,
            "budget.unit_limit must be a positive integer",
        )
    owner_touch_limit = budget.get("owner_touch_limit")
    if not _is_int_not_bool(owner_touch_limit) or owner_touch_limit < 1:
        refuse(
            "MAKER_BUDGET_EXCEEDED",
            PHASE,
            subject_ref,
            "budget.owner_touch_limit must be an integer >= 1",
        )

    real_cost = budget.get("real_cost", 0)
    if "real_cost" not in budget:
        defaults.append({"field": "budget.real_cost", "value": 0})
    if isinstance(real_cost, bool) or not isinstance(real_cost, (int, float)) or real_cost != 0:
        refuse(
            "MAKER_BUDGET_EXCEEDED",
            PHASE,
            subject_ref,
            "real_cost must be 0 in candidate-only pilot mode",
        )

    real_spend = budget.get("real_spend", 0)
    if "real_spend" not in budget:
        defaults.append({"field": "budget.real_spend", "value": 0})
    if isinstance(real_spend, bool) or not isinstance(real_spend, (int, float)) or real_spend != 0:
        refuse(
            "MAKER_BUDGET_EXCEEDED",
            PHASE,
            subject_ref,
            "real_spend must be 0 in candidate-only pilot mode",
        )

    if budget.get("auto_spend") is True:
        refuse(
            "MAKER_BUDGET_EXCEEDED",
            PHASE,
            subject_ref,
            "auto_spend is forbidden in candidate-only pilot mode",
        )

    seat_limit = budget.get("seat_limit", 1)
    if "seat_limit" not in budget:
        defaults.append({"field": "budget.seat_limit", "value": 1})
    if not _is_int_not_bool(seat_limit) or not (1 <= seat_limit <= 4):
        refuse(
            "MAKER_BUDGET_EXCEEDED",
            PHASE,
            subject_ref,
            "seat_limit must be between 1 and 4",
        )

    checker_limit = budget.get("checker_limit", 0)
    if "checker_limit" not in budget:
        defaults.append({"field": "budget.checker_limit", "value": 0})
    if not _is_int_not_bool(checker_limit) or not (0 <= checker_limit <= 4):
        refuse(
            "MAKER_BUDGET_EXCEEDED",
            PHASE,
            subject_ref,
            "checker_limit must be between 0 and 4",
        )

    max_attempts = budget.get("max_attempts", 1)
    if "max_attempts" not in budget:
        defaults.append({"field": "budget.max_attempts", "value": 1})
    if not _is_int_not_bool(max_attempts) or max_attempts < 1:
        refuse(
            "MAKER_BUDGET_EXCEEDED",
            PHASE,
            subject_ref,
            "max_attempts must be >= 1",
        )

    units_used = budget.get("units_used", 0)
    units_used = _non_negative_int(
        units_used,
        field="budget.units_used",
        subject_ref=subject_ref,
        reason="must be a non-negative integer",
    )
    if units_used > unit_limit:
        refuse(
            "MAKER_BUDGET_EXCEEDED",
            PHASE,
            subject_ref,
            f"units_used={units_used} exceeds unit_limit={unit_limit}",
        )

    normalized = {
        "mode": mode,
        "budget_unit": "PILOT_UNIT_NOT_MONEY",
        "unit_limit": unit_limit,
        "units_used": units_used,
        "owner_touch_limit": owner_touch_limit,
        "seat_limit": seat_limit,
        "checker_limit": checker_limit,
        "max_attempts": max_attempts,
        "real_cost": 0,
        "real_spend": 0,
    }
    normalized["budget_digest"] = digest_obj(normalized)
    return normalized, defaults


def _normalize_assumptions(
    assumptions: Any,
    *,
    subject_ref: str,
) -> tuple[list[dict[str, Any]], dict[str, Any], bool]:
    if not isinstance(assumptions, list) or not assumptions:
        refuse(
            "MAKER_ASSUMPTION_MISSING",
            PHASE,
            subject_ref,
            "at least one explicit assumption is required",
        )
    normalized: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    has_blocking = False
    for idx, item in enumerate(assumptions):
        if not isinstance(item, Mapping):
            refuse(
                "MAKER_ASSUMPTION_MISSING",
                PHASE,
                subject_ref,
                f"assumptions[{idx}] must be an object",
            )
        raw_id = item.get("assumption_id", item.get("id"))
        if not isinstance(raw_id, str) or not raw_id.strip():
            refuse(
                "MAKER_ASSUMPTION_MISSING",
                PHASE,
                subject_ref,
                f"assumptions[{idx}].id is required",
            )
        assumption_id = raw_id.strip()
        if assumption_id in seen_ids:
            refuse(
                "MAKER_ASSUMPTION_INVALID",
                PHASE,
                subject_ref,
                f"duplicate assumption id {assumption_id!r}",
            )
        seen_ids.add(assumption_id)
        raw_text = item.get("text")
        if not isinstance(raw_text, str) or not raw_text.strip():
            refuse(
                "MAKER_ASSUMPTION_MISSING",
                PHASE,
                subject_ref,
                f"assumptions[{idx}].text is required",
            )
        status_raw = item.get("status")
        if status_raw is not None:
            if not isinstance(status_raw, str):
                refuse(
                    "MAKER_ASSUMPTION_INVALID",
                    PHASE,
                    subject_ref,
                    f"assumptions[{idx}].status must be a string",
                )
            status_norm = status_raw.strip().upper().replace("-", "_").replace(" ", "_")
            if status_norm in _OVERCLAIM_ASSUMPTION_STATUSES:
                refuse(
                    "MAKER_ASSUMPTION_OVERCLAIM",
                    PHASE,
                    subject_ref,
                    f"assumption {assumption_id!r} cannot be marked {status_raw!r}",
                )
            if status_norm not in _ALLOWED_ASSUMPTION_STATUSES:
                refuse(
                    "MAKER_ASSUMPTION_INVALID",
                    PHASE,
                    subject_ref,
                    f"assumption {assumption_id!r} has unsupported status {status_raw!r}",
                )
        if item.get("owner_confirmed") is True:
            refuse(
                "MAKER_ASSUMPTION_OVERCLAIM",
                PHASE,
                subject_ref,
                f"assumption {assumption_id!r} cannot claim owner_confirmed without an owner touch",
            )
        blocking = bool(item.get("blocking", False))
        has_blocking = has_blocking or blocking
        normalized.append(
            {
                "assumption_id": assumption_id,
                "text": raw_text.strip(),
                "lock_status": "LOCKED_UNVERIFIED_ASSUMPTION",
                "owner_confirmed": False,
                "blocking": blocking,
                "silent_promotion_to_fact_allowed": False,
            }
        )

    lock_core = {
        "locked": True,
        "assumptions": normalized,
        "policy": "ASSUMPTIONS_LOCKED_AS_UNVERIFIED_NO_SILENT_PROMOTION",
    }
    assumption_lock = {
        "locked": True,
        "lock_policy": "LOCK_UNVERIFIED_ASSUMPTIONS_NO_SILENT_PROMOTION",
        "assumption_count": len(normalized),
        "locked_assumption_ids": [item["assumption_id"] for item in normalized],
        "lock_digest": digest_obj(lock_core),
    }
    return normalized, assumption_lock, has_blocking


def _ambiguity_reasons(
    *,
    owner_verbatim: str,
    scope: Mapping[str, Any],
    payload: Mapping[str, Any],
) -> list[str]:
    reasons: list[str] = []
    stripped = owner_verbatim.strip()
    if len(stripped) < 6:
        reasons.append("owner_verbatim_too_short")
    lowered = stripped.lower()
    if len(stripped) <= 40 and any(marker in lowered for marker in _AMBIGUOUS_MARKERS):
        reasons.append("vague_marker_in_short_owner_verbatim")
    if any(item.strip().lower() in _GENERIC_SCOPE_ITEMS for item in scope["in_scope"]):
        reasons.append("generic_scope_item")
    if scope["output_form"].strip().lower() in _GENERIC_OUTPUT_FORMS:
        reasons.append("generic_output_form")

    for field_name in ("blocking_ambiguities", "ambiguity_flags"):
        raw_flags = payload.get(field_name)
        if raw_flags:
            if isinstance(raw_flags, str):
                reasons.append(f"{field_name}:{raw_flags.strip() or 'present'}")
            elif isinstance(raw_flags, (list, tuple)):
                if any(str(item).strip() for item in raw_flags):
                    reasons.append(f"{field_name}_present")
            else:
                reasons.append(f"{field_name}_present")
    if payload.get("is_ambiguous") is True or scope.get("is_ambiguous") is True:
        reasons.append("explicit_ambiguous_flag")
    return sorted(set(reasons))


def _build_readback(
    *,
    owner_verbatim: str,
    scope: Mapping[str, Any],
    acceptance: Mapping[str, Any],
    assumptions: list[dict[str, Any]],
) -> dict[str, Any]:
    in_scope = "、".join(scope["in_scope"])
    out_of_scope = "、".join(scope["out_of_scope"])
    assumption_text = "；".join(item["text"] for item in assumptions)
    plain_language = (
        f"我理解你的原話是：「{owner_verbatim}」。"
        f"這次候選只涵蓋：{in_scope}；"
        f"明確不涵蓋：{out_of_scope}；"
        f"交付形式是：{scope['output_form']}。"
        f"驗收會以凍結的 {acceptance['mandatory_criteria_count']} 條必要標準為核心"
        f"（分母：{acceptance['denominator']}），但 MAKER 不是驗收者，也不是簽核者。"
        f"下列假設已鎖定，不會被偷偷升級成已證事實：{assumption_text}。"
        "此卡只是 CANDIDATE_ONLY 的 A 面意圖候選，不是工作完成，也不是 OS 級 ARTIFICIAL。"
    )
    return {
        "language": "zh-Hant",
        "plain_language": plain_language,
        "what_was_understood": list(scope["in_scope"]),
        "what_is_excluded": list(scope["out_of_scope"]),
        "assumptions_visible_to_owner": [item["text"] for item in assumptions],
        "candidate_only_notice": (
            "此回讀僅供 Owner 核對候選意圖；不代表 Owner 已接受，不代表驗收通過，"
            "不代表已完成，也不代表 OS 級 ARTIFICIAL。"
        ),
        "maker_is_verifier": False,
        "maker_is_acceptor": False,
    }


def compile_intent_card(intent_input: Mapping[str, Any]) -> dict[str, Any]:
    """Compile explicit Owner intent input into a deterministic A-surface card."""

    payload = require_mapping(
        intent_input,
        field="intent_input",
        phase=PHASE,
        subject_ref="owner_intent",
    )
    guard_forbidden_claims(payload, phase=PHASE, subject_ref="owner_intent")

    raw_verbatim = payload.get("owner_verbatim")
    if not isinstance(raw_verbatim, str):
        refuse(
            "MAKER_INTENT_AMBIGUOUS",
            PHASE,
            "owner_intent",
            "owner_verbatim is required and must be verbatim text",
        )
    owner_verbatim = raw_verbatim
    if not owner_verbatim.strip():
        refuse(
            "MAKER_INTENT_AMBIGUOUS",
            PHASE,
            "owner_intent",
            "owner_verbatim is empty",
        )
    intent_hash = prefixed_sha256_text(owner_verbatim)
    subject_ref = intent_hash

    scope = _normalize_scope(payload.get("scope"), subject_ref=subject_ref)

    ambiguity_reasons = _ambiguity_reasons(
        owner_verbatim=owner_verbatim,
        scope=scope,
        payload=payload,
    )
    if ambiguity_reasons:
        refuse(
            "MAKER_INTENT_AMBIGUOUS",
            PHASE,
            subject_ref,
            "fail-closed ambiguity check: " + ", ".join(ambiguity_reasons),
        )

    acceptance, acceptance_defaulted = _normalize_acceptance(
        payload.get("acceptance"),
        subject_ref=subject_ref,
    )
    budget, budget_defaults = _normalize_budget(
        payload.get("budget"),
        subject_ref=subject_ref,
    )
    assumptions, assumption_lock, has_blocking_assumption = _normalize_assumptions(
        payload.get("assumptions"),
        subject_ref=subject_ref,
    )
    if has_blocking_assumption:
        refuse(
            "MAKER_INTENT_AMBIGUOUS",
            PHASE,
            subject_ref,
            "blocking assumption remains unresolved; fail-closed without follow-up",
        )

    defaults_filled_by_system: list[dict[str, Any]] = [
        {"field": "hash_algorithm", "value": "SHA-256"},
        {"field": "status", "value": STATUS_CANDIDATE_ONLY},
        {"field": "authority.maker_is_verifier", "value": False},
        {"field": "authority.maker_is_acceptor", "value": False},
        {"field": "ambiguity_check.fail_closed", "value": True},
    ]
    if acceptance_defaulted:
        defaults_filled_by_system.append(
            {"field": "acceptance.frozen_before_work", "value": True}
        )
    defaults_filled_by_system.extend(budget_defaults)

    readback = _build_readback(
        owner_verbatim=owner_verbatim,
        scope=scope,
        acceptance=acceptance,
        assumptions=assumptions,
    )
    authority = {
        "producer_role": "MAKER",
        "authority_scope": "A_SURFACE_INTENT_CANDIDATE_ONLY",
        "maker_is_verifier": False,
        "maker_is_acceptor": False,
        "maker_can_mark_complete": False,
        "acceptance_authority": "OWNER_OR_INDEPENDENT_ACCEPTOR",
        "world_truth_authority": False,
        "second_authority_root_created": False,
    }
    ambiguity_check = {
        "fail_closed": True,
        "decision": "NO_BLOCKING_AMBIGUITY_CANDIDATE_ONLY_PROCEED",
        "blocking_ambiguities": [],
        "checks": {
            "owner_verbatim_present": True,
            "owner_verbatim_specific_enough": True,
            "scope_bounded": True,
            "acceptance_bounded": True,
            "assumptions_locked": True,
            "no_blocking_ambiguities": True,
        },
    }

    binding_material = {
        "intent_hash": intent_hash,
        "scope_digest": scope["scope_digest"],
        "acceptance_frozen_digest": acceptance["frozen_digest"],
        "budget_digest": budget["budget_digest"],
        "assumption_lock_digest": assumption_lock["lock_digest"],
    }
    intent_binding_id = "IB-" + digest_obj(binding_material)[7:23].upper()
    card_identity_material = {
        **binding_material,
        "schema": INTENT_CARD_SCHEMA,
        "claim_ceiling": CLAIM_CEILING,
        "artifact_level": ARTIFICIAL_LEVEL,
        "status": STATUS_CANDIDATE_ONLY,
    }
    intent_card_id = "IC-" + digest_obj(card_identity_material)[7:23].upper()

    card: dict[str, Any] = {
        "schema": INTENT_CARD_SCHEMA,
        "claim_ceiling": CLAIM_CEILING,
        "status": STATUS_CANDIDATE_ONLY,
        "artifact_level": ARTIFICIAL_LEVEL,
        "os_level_artificial_claim": OS_LEVEL_ARTIFICIAL_CLAIM,
        "intent_card_id": intent_card_id,
        "intent_binding_id": intent_binding_id,
        "intent_verbatim": owner_verbatim,
        "intent_hash": intent_hash,
        "hash_algorithm": "SHA-256",
        "hash_covers": "UTF-8 bytes of intent_verbatim",
        "scope": scope,
        "acceptance_definition": acceptance,
        "budget": budget,
        "assumptions": assumptions,
        "assumption_lock": assumption_lock,
        "defaults_filled_by_system": defaults_filled_by_system,
        "ambiguity_check": ambiguity_check,
        "readback": readback,
        "authority": authority,
    }
    card["card_digest"] = digest_obj(card)
    validate_intent_card(card)
    return card


def validate_intent_card(card: Mapping[str, Any]) -> dict[str, Any]:
    """Validate an A-surface card and return it unchanged if valid."""

    if not isinstance(card, Mapping):
        refuse("MAKER_INTENT_CARD_INVALID", PHASE, "intent_card", "card must be an object")
    card_dict = dict(card)
    subject_ref = str(card_dict.get("intent_card_id") or "intent_card")
    guard_forbidden_claims(card_dict, phase=PHASE, subject_ref=subject_ref)

    if card_dict.get("schema") != INTENT_CARD_SCHEMA:
        refuse("MAKER_INTENT_CARD_INVALID", PHASE, subject_ref, "wrong intent card schema")
    if card_dict.get("claim_ceiling") != CLAIM_CEILING:
        refuse("MAKER_INTENT_CARD_INVALID", PHASE, subject_ref, "claim_ceiling must be TEST_ENV_ONLY")
    if card_dict.get("status") != STATUS_CANDIDATE_ONLY:
        refuse(
            "MAKER_INTENT_CARD_INVALID",
            PHASE,
            subject_ref,
            "intent card status must be CANDIDATE_ONLY",
        )
    if card_dict.get("artifact_level") != ARTIFICIAL_LEVEL:
        refuse(
            "MAKER_OS_LEVEL_CLAIM_FORBIDDEN",
            PHASE,
            subject_ref,
            "intent card must remain application-level ARTIFICIAL, not OS-level",
        )
    if card_dict.get("os_level_artificial_claim") is not False:
        refuse(
            "MAKER_OS_LEVEL_CLAIM_FORBIDDEN",
            PHASE,
            subject_ref,
            "os_level_artificial_claim must be false",
        )

    verbatim = card_dict.get("intent_verbatim")
    if not isinstance(verbatim, str) or not verbatim.strip():
        refuse("MAKER_INTENT_AMBIGUOUS", PHASE, subject_ref, "intent_verbatim is empty")
    actual_hash = prefixed_sha256_text(verbatim)
    if card_dict.get("intent_hash") != actual_hash:
        refuse(
            "MAKER_INTENT_HASH_MISMATCH",
            PHASE,
            subject_ref,
            "intent_hash does not match UTF-8 SHA-256 of intent_verbatim",
        )
    if card_dict.get("hash_algorithm") != "SHA-256":
        refuse("MAKER_INTENT_CARD_INVALID", PHASE, subject_ref, "hash_algorithm must be SHA-256")
    if card_dict.get("hash_covers") != "UTF-8 bytes of intent_verbatim":
        refuse("MAKER_INTENT_CARD_INVALID", PHASE, subject_ref, "hash_covers is invalid")

    scope = card_dict.get("scope")
    if not isinstance(scope, Mapping):
        refuse("MAKER_SCOPE_VIOLATION", PHASE, subject_ref, "scope is missing")
    for field in ("in_scope", "out_of_scope", "input_refs"):
        value = scope.get(field)
        if not isinstance(value, list) or not value or not all(isinstance(x, str) and x.strip() for x in value):
            refuse("MAKER_SCOPE_VIOLATION", PHASE, subject_ref, f"scope.{field} is invalid")
    if not isinstance(scope.get("output_form"), str) or not scope["output_form"].strip():
        refuse("MAKER_SCOPE_VIOLATION", PHASE, subject_ref, "scope.output_form is invalid")
    scope_core = {k: v for k, v in scope.items() if k != "scope_digest"}
    if scope.get("scope_digest") != digest_obj(scope_core):
        refuse("MAKER_SCOPE_VIOLATION", PHASE, subject_ref, "scope_digest mismatch")

    acceptance = card_dict.get("acceptance_definition")
    if not isinstance(acceptance, Mapping):
        refuse("MAKER_ACCEPTANCE_MISSING", PHASE, subject_ref, "acceptance_definition is missing")
    if acceptance.get("frozen_before_work") is not True or acceptance.get("frozen") is not True:
        refuse("MAKER_ACCEPTANCE_NOT_FROZEN", PHASE, subject_ref, "acceptance is not frozen")
    if acceptance.get("maker_is_acceptor") is not False or acceptance.get("maker_can_accept") is not False:
        refuse(
            "MAKER_SELF_ACCEPTANCE_FORBIDDEN",
            PHASE,
            subject_ref,
            "acceptance must not grant maker acceptance authority",
        )
    frozen_core = {
        "criteria": acceptance.get("criteria"),
        "denominator": acceptance.get("denominator"),
        "mandatory_criteria_count": acceptance.get("mandatory_criteria_count"),
    }
    if not isinstance(frozen_core["criteria"], list) or not frozen_core["criteria"]:
        refuse("MAKER_ACCEPTANCE_MISSING", PHASE, subject_ref, "acceptance criteria missing")
    if acceptance.get("frozen_digest") != digest_obj(frozen_core):
        refuse("MAKER_ACCEPTANCE_NOT_FROZEN", PHASE, subject_ref, "frozen acceptance digest mismatch")

    budget = card_dict.get("budget")
    if not isinstance(budget, Mapping):
        refuse("MAKER_BUDGET_MISSING", PHASE, subject_ref, "budget is missing")
    if budget.get("real_cost") != 0 or budget.get("real_spend") != 0:
        refuse("MAKER_BUDGET_EXCEEDED", PHASE, subject_ref, "real cost/spend must be zero")
    if not _is_int_not_bool(budget.get("unit_limit")) or budget["unit_limit"] <= 0:
        refuse("MAKER_BUDGET_EXCEEDED", PHASE, subject_ref, "unit_limit is invalid")
    budget_core = {k: v for k, v in budget.items() if k != "budget_digest"}
    if budget.get("budget_digest") != digest_obj(budget_core):
        refuse("MAKER_BUDGET_EXCEEDED", PHASE, subject_ref, "budget_digest mismatch")

    assumptions = card_dict.get("assumptions")
    if not isinstance(assumptions, list) or not assumptions:
        refuse("MAKER_ASSUMPTION_MISSING", PHASE, subject_ref, "assumptions are missing")
    assumption_lock = card_dict.get("assumption_lock")
    if not isinstance(assumption_lock, Mapping) or assumption_lock.get("locked") is not True:
        refuse("MAKER_ASSUMPTION_MISSING", PHASE, subject_ref, "assumption lock is missing")
    lock_core = {
        "locked": True,
        "assumptions": assumptions,
        "policy": "ASSUMPTIONS_LOCKED_AS_UNVERIFIED_NO_SILENT_PROMOTION",
    }
    if assumption_lock.get("lock_digest") != digest_obj(lock_core):
        refuse("MAKER_ASSUMPTION_OVERCLAIM", PHASE, subject_ref, "assumption lock digest mismatch")

    authority = card_dict.get("authority")
    if not isinstance(authority, Mapping):
        refuse("MAKER_INTENT_CARD_INVALID", PHASE, subject_ref, "authority block missing")
    if authority.get("maker_is_acceptor") is not False or authority.get("maker_is_verifier") is not False:
        refuse(
            "MAKER_SELF_ACCEPTANCE_FORBIDDEN",
            PHASE,
            subject_ref,
            "maker authority flags must be false",
        )

    expected_digest = card_dict.get("card_digest")
    core_without_digest = {k: v for k, v in card_dict.items() if k != "card_digest"}
    if expected_digest != digest_obj(core_without_digest):
        refuse("MAKER_INTENT_CARD_INVALID", PHASE, subject_ref, "card_digest mismatch")
    return card_dict


__all__ = [
    "INTENT_CARD_SCHEMA",
    "compile_intent_card",
    "validate_intent_card",
]
