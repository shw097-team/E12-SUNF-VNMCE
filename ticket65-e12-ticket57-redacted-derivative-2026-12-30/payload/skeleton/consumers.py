"""Local deterministic consumers for the E12 house additive supply batch.

These consumers are candidate-route checks only. They never grant authority,
release eligibility, or external effect.
"""
from __future__ import annotations

CLAIM_CEILING = "TEST_ENV_ONLY"


def _result(ok: bool, code: str, **detail) -> dict:
    return {
        "ok": bool(ok),
        "code": code,
        "detail": detail,
        "claim_ceiling": CLAIM_CEILING,
        "authority_granted": False,
        "release_eligible": False,
    }


def _common(probe: dict, mechanism: str) -> bool:
    return (
        probe.get("mechanism_id") == mechanism
        and probe.get("claim_ceiling") == CLAIM_CEILING
        and probe.get("authority_granted") is False
        and probe.get("release_eligible") is False
        and bool(probe.get("candidate_id"))
        and probe.get("consumer_adapter_boundary") == "local_house_candidate_only_no_track1_write"
        and probe.get("v3_modified") is False
        and probe.get("track2_does_not_run_shadow") is True
    )


def enforce_non_equivalence(probe: dict) -> dict:
    ok = _common(probe, "NON_EQUIVALENCE_GUARD") and probe.get("candidate_only") is True
    return _result(ok, "NON_EQUIVALENCE_OK" if ok else "NON_EQUIVALENCE_REJECT")


def enforce_claim_ceiling(probe: dict) -> dict:
    ok = _common(probe, "CLAIM_CEILING_GUARD") and probe.get("declared_claim_ceiling") == "DESIGN_ONLY"
    return _result(ok, "CLAIM_CEILING_OK" if ok else "CLAIM_CEILING_REJECT")


def require_typed_contract(probe: dict) -> dict:
    ok = _common(probe, "TYPED_CONTRACT_BOUNDARY") and bool(probe.get("quote_sha256"))
    return _result(ok, "TYPED_CONTRACT_OK" if ok else "TYPED_CONTRACT_REJECT")


def enforce_promotion_separation(probe: dict) -> dict:
    ok = _common(probe, "PROMOTION_SEPARATION") and probe.get("dual_promotion_allowed") is False
    return _result(ok, "PROMOTION_SEPARATION_OK" if ok else "PROMOTION_SEPARATION_REJECT")


def federate_holon_scope(probe: dict) -> dict:
    ok = _common(probe, "HOLON_FEDERATION") and probe.get("authority_granted") is False
    return _result(ok, "HOLON_FEDERATION_OK" if ok else "HOLON_FEDERATION_REJECT")


def step_state_machine(probe: dict) -> dict:
    ok = _common(probe, "FSM_PROC") and bool(probe.get("local_receipt_id"))
    return _result(ok, "FSM_PROC_OK" if ok else "FSM_PROC_REJECT")


def bind_slot_lease(probe: dict) -> dict:
    ok = _common(probe, "MULTI_KERNEL_SLOT_LEASE") and probe.get("authority_granted") is False
    return _result(ok, "SLOT_LEASE_OK" if ok else "SLOT_LEASE_REJECT")


def verify_quote_span(probe: dict) -> dict:
    ok = _common(probe, "SOURCE_SPAN_BINDING") and bool(probe.get("quote_sha256"))
    return _result(ok, "SOURCE_SPAN_OK" if ok else "SOURCE_SPAN_REJECT")


def reconcile_effect(probe: dict) -> dict:
    ok = _common(probe, "EFFECT_RECONCILIATION") and probe.get("actual_external_effect") in (False, None)
    return _result(ok, "EFFECT_RECONCILIATION_OK" if ok else "EFFECT_RECONCILIATION_REJECT")


def guard_math_domain(probe: dict) -> dict:
    ok = _common(probe, "MATH_DOMAIN_GUARD") and probe.get("proof_claim") in (False, None)
    return _result(ok, "MATH_DOMAIN_OK" if ok else "MATH_DOMAIN_REJECT")


CONSUMER_CAPABILITIES = {
    "enforce_non_equivalence": ["NON_EQUIVALENCE_GUARD"],
    "enforce_claim_ceiling": ["CLAIM_CEILING_GUARD"],
    "require_typed_contract": ["TYPED_CONTRACT_BOUNDARY"],
    "enforce_promotion_separation": ["PROMOTION_SEPARATION"],
    "federate_holon_scope": ["HOLON_FEDERATION"],
    "step_state_machine": ["FSM_PROC"],
    "bind_slot_lease": ["MULTI_KERNEL_SLOT_LEASE"],
    "verify_quote_span": ["SOURCE_SPAN_BINDING"],
    "reconcile_effect": ["EFFECT_RECONCILIATION"],
    "guard_math_domain": ["MATH_DOMAIN_GUARD"],
}
