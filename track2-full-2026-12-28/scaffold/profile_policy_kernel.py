"""Temporary profile router + policy-governance kernel.

This module is the policy kernel used by the E12 decode scaffold. It is not a
second runtime, registry, scheduler, or authority; every check is local,
deterministic, and TEST_ENV_ONLY.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any

from .common import CLAIM_CEILING, SUPPLY_CEILING, OWNER_ACCEPTANCE

PROFILE_IDS = [
    "P-B01", "P-B02", "P-B03", "P-B04", "P-B05", "P-B06",
    "P-B07", "P-B08", "P-D09", "P-D10", "P-D11", "P-S12",
]
VERIFIED_PROFILES = [
    "P-B01", "P-B02", "P-B03", "P-B04",
    "P-B05", "P-B06", "P-B08", "P-S12",
]
TYPED_DEFERRAL_PROFILES = ["P-B07", "P-D09", "P-D10", "P-D11"]


@dataclass(frozen=True)
class PolicyDecision:
    decision: str
    code: str
    profile_id: str | None
    reason: str
    authority_granted: bool = False
    release_eligible: bool = False
    claim_ceiling: str = CLAIM_CEILING

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


class ProfileRouter:
    """Temporary task-driven profile router for the 8 verified route cells only."""

    def __init__(self) -> None:
        self.verified = tuple(VERIFIED_PROFILES)
        self.deferred = tuple(TYPED_DEFERRAL_PROFILES)

    def route(self, profile_id: str) -> dict[str, Any]:
        if profile_id not in PROFILE_IDS:
            return {"ok": False, "code": "UNKNOWN_PROFILE", "profile_id": profile_id}
        if profile_id in self.deferred:
            return {
                "ok": False,
                "code": "TYPED_DEFERRAL_NO_VERIFIED_SUPPLY",
                "profile_id": profile_id,
                "bounded_generation_allowed": False,
            }
        return {
            "ok": True,
            "code": "VERIFIED_ROUTE_CONTRACT_ONLY",
            "profile_id": profile_id,
            "full_edition_bound": False,
        }

    def describe(self) -> dict[str, Any]:
        return {
            "verified": list(self.verified),
            "deferred": list(self.deferred),
            "router_is_temporary": True,
        }


def _result(fn: str, ok: bool, code: str, **detail: Any) -> dict[str, Any]:
    return {
        "consumer_id": fn,
        "ok": bool(ok),
        "code": code,
        "detail": detail,
        "claim_ceiling": CLAIM_CEILING,
        "authority_granted": False,
        "release_eligible": False,
    }


def enforce_claim_ceiling(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for CLAIM_CEILING_GUARD."""
    ok = (
        item.get("claim_ceiling") == CLAIM_CEILING
        and item.get("declared_claim_ceiling") == SUPPLY_CEILING
        and item.get("owner_acceptance") == OWNER_ACCEPTANCE
        and item.get("dual_promotion_allowed") is False
    )
    errors = []
    if item.get("claim_ceiling") != CLAIM_CEILING:
        errors.append("claim_ceiling_invalid")
    if item.get("declared_claim_ceiling") != SUPPLY_CEILING:
        errors.append("declared_ceiling_not_design_only")
    if item.get("owner_acceptance") != OWNER_ACCEPTANCE:
        errors.append("owner_acceptance_must_stay_pending")
    if item.get("dual_promotion_allowed") is not False:
        errors.append("dual_promotion_must_be_false")
    return _result("enforce_claim_ceiling", ok, "CEILING_OK" if ok else "CEILING_REJECT", errors=errors)


def enforce_authority_separation(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for AUTHORITY_SEPARATION."""
    authority = item.get("policy_context", {})
    forbidden = {
        "creates_second_runtime",
        "creates_second_registry",
        "creates_second_scheduler",
        "self_approves_release",
    }
    violations = sorted(k for k in forbidden if authority.get(k) is True)
    ok = not violations and item.get("authority_granted") in (False, None)
    return _result(
        "enforce_authority_separation",
        ok,
        "AUTHORITY_SEPARATED" if ok else "AUTHORITY_DUPLICATION_REJECT",
        violations=violations,
    )


def enforce_profile_namespace(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for PROFILE_NAMESPACE_ROUTING."""
    pid = item.get("profile_id")
    router = ProfileRouter()
    route = router.route(str(pid))
    return _result(
        "enforce_profile_namespace",
        bool(route.get("ok")),
        str(route.get("code")),
        profile_id=pid,
        bounded_generation_allowed=route.get("bounded_generation_allowed", True),
    )


def enforce_rights_isolation(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for RIGHTS_PRIVATE_ISOLATION."""
    span = item.get("quote", {})
    rights = item.get("rights_context", {})
    ok = (
        bool(span.get("source_file"))
        and str(span.get("source_file", "")).startswith("source/")
        and rights.get("private_raw_embedded") is False
        and rights.get("rights_ref")
        and rights.get("public_release") is False
    )
    return _result(
        "enforce_rights_isolation",
        ok,
        "RIGHTS_ISOLATION_OK" if ok else "RIGHTS_ISOLATION_REJECT",
        rights_ref=rights.get("rights_ref"),
    )


def enforce_source_readonly(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for READONLY_SOURCE_ISOLATION."""
    span = item.get("quote", {})
    source = str(span.get("source_file", ""))
    ok = source.startswith("source/") and item.get("source_modified") is not True
    return _result(
        "enforce_source_readonly",
        ok,
        "SOURCE_READONLY_OK" if ok else "SOURCE_MUTATION_REJECT",
        source=source,
    )


def enforce_promotion_separation(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for PROMOTION_SEPARATION."""
    ok = (
        item.get("promotion_state") == "CANDIDATE_ONLY"
        and item.get("authority_granted") is False
        and item.get("release_eligible") is False
        and item.get("declared_claim_ceiling") == SUPPLY_CEILING
        and item.get("owner_acceptance") == OWNER_ACCEPTANCE
    )
    return _result(
        "enforce_promotion_separation",
        ok,
        "CANDIDATE_ONLY_OK" if ok else "PROMOTION_BOUNDARY_REJECT",
        promotion_state=item.get("promotion_state"),
    )


def enforce_research_candidate_only(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for RESEARCH_CANDIDATE_ONLY."""
    ok = (
        item.get("epistemic_state") in {"CANDIDATE", "RESEARCH_ONLY"}
        and item.get("formal_qualification") is False
        and item.get("production_release") is False
    )
    return _result(
        "enforce_research_candidate_only",
        ok,
        "RESEARCH_CANDIDATE_OK" if ok else "RESEARCH_OVERCLAIM_REJECT",
        epistemic_state=item.get("epistemic_state"),
    )


def enforce_non_equivalence(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for NON_EQUIVALENCE_GUARD."""
    decoded = item.get("decoded_mechanism", {})
    boundary = decoded.get("boundary_statement", "")
    forbidden = decoded.get("forbidden_inferences", [])
    ok = bool(boundary) and isinstance(forbidden, list) and len(forbidden) > 0
    return _result(
        "enforce_non_equivalence",
        ok,
        "NON_EQUIVALENCE_OK" if ok else "NON_EQUIVALENCE_MISSING",
        forbidden_count=len(forbidden),
    )


def enforce_diversity_gate(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer used by the supply-level diversity check."""
    cluster = item.get("diversity_cluster", {})
    ok = bool(cluster.get("cluster_id")) and 0.0 < float(cluster.get("cluster_size", 0)) <= 74
    return _result("enforce_diversity_gate", ok, "DIVERSITY_RECORD_OK" if ok else "DIVERSITY_RECORD_MISSING")


def enforce_value_field(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for VALUE_FIELD_GOVERNANCE and additive 德勢場 clauses.

    Philosophy/religion is never authority evidence. If an item references a
    value field / Phi_德 / 協作價值協議, it must carry a complete typed guard
    that compiles it into gate, deduction and reviewer-fail rules.
    """
    vf = item.get("value_field_guard")
    if not vf:
        return _result("enforce_value_field", False, "VALUE_FIELD_GUARD_MISSING")
    if vf.get("applicable") is False:
        return _result("enforce_value_field", True, "VALUE_FIELD_NOT_APPLICABLE")
    required = [
        "k0_floor",
        "utility_override_forbidden",
        "authority_backing_forbidden",
        "dynamics_crosswalk_checked",
        "deduction_rules",
        "gate_fail_on_absence",
    ]
    missing = [k for k in required if k not in vf]
    ok = (
        not missing
        and bool(vf.get("k0_floor"))
        and vf.get("utility_override_forbidden") is True
        and vf.get("authority_backing_forbidden") is True
        and vf.get("dynamics_crosswalk_checked") is True
        and vf.get("gate_fail_on_absence") is True
        and isinstance(vf.get("deduction_rules"), list)
        and len(vf.get("deduction_rules", [])) >= 1
    )
    return _result(
        "enforce_value_field",
        ok,
        "VALUE_FIELD_GATE_OK" if ok else "VALUE_FIELD_GATE_FAIL",
        missing=missing,
    )


CONSUMER_CAPABILITIES = {
    "enforce_claim_ceiling": "CLAIM_CEILING_GUARD",
    "enforce_authority_separation": "AUTHORITY_SEPARATION",
    "enforce_profile_namespace": "PROFILE_NAMESPACE_ROUTING",
    "enforce_rights_isolation": "RIGHTS_PRIVATE_ISOLATION",
    "enforce_source_readonly": "READONLY_SOURCE_ISOLATION",
    "enforce_promotion_separation": "PROMOTION_SEPARATION",
    "enforce_research_candidate_only": "RESEARCH_CANDIDATE_ONLY",
    "enforce_non_equivalence": "NON_EQUIVALENCE_GUARD",
    "enforce_diversity_gate": "DIVERSITY_GOVERNANCE",
    "enforce_value_field": "VALUE_FIELD_GOVERNANCE",
}
