"""Typed governance consumers: lineage, effect, lease, JIT, Holon, FSM, math."""
from __future__ import annotations

from typing import Any

from .common import CLAIM_CEILING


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


def append_only_revision(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for APPEND_ONLY_LINEAGE."""
    rev = item.get("revision_context", {})
    ok = (
        int(item.get("revision", 1)) >= 1
        and bool(item.get("candidate_id"))
        and rev.get("overwrites_prior_record") is False
        and bool(rev.get("parent_digest") or int(item.get("revision", 1)) == 1)
        and rev.get("atomic_pointer_update") is True
    )
    return _result(
        "append_only_revision",
        ok,
        "APPEND_ONLY_OK" if ok else "APPEND_ONLY_REJECT",
    )


def mark_dependents_stale(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for TYPED_EDGE_STALE_CLOSURE."""
    ctx = item.get("lineage_context", {})
    edges = ctx.get("typed_edges", [])
    ok = (
        isinstance(edges, list)
        and all(isinstance(e, dict) and e.get("from") and e.get("type") for e in edges)
        and ctx.get("reverse_stale_closure") is True
        and ctx.get("revoked_lease_blocks_new_effects") is True
    )
    return _result(
        "mark_dependents_stale",
        ok,
        "STALE_CLOSURE_OK" if ok else "STALE_CLOSURE_REJECT",
        edge_count=len(edges) if isinstance(edges, list) else 0,
    )


def reconcile_effect(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for EFFECT_RECONCILIATION."""
    ctx = item.get("effect_context", {})
    state = ctx.get("state")
    ok = (
        state in {"APPLIED", "NOT_APPLIED", "UNKNOWN", "RECONCILED", "SAFE_HOLD"}
        and ctx.get("unique_effect_id") is True
        and ctx.get("readback_required") is True
        and (
            state != "UNKNOWN"
            or (ctx.get("retry_on_unknown") is False and ctx.get("safe_hold") is True)
        )
        and (
            state != "NOT_APPLIED"
            or int(ctx.get("retry_count", 0)) <= 1
        )
    )
    return _result(
        "reconcile_effect",
        ok,
        "EFFECT_RECONCILIATION_OK" if ok else "EFFECT_RECONCILIATION_REJECT",
        state=state,
    )


def bind_slot_lease(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for MULTI_KERNEL_SLOT_LEASE."""
    ctx = item.get("multi_kernel_context", {})
    slots = ctx.get("slots", [])
    ok = (
        isinstance(slots, list)
        and len(slots) > 0
        and all(s.get("lease_id") and s.get("owner") and s.get("receiver") for s in slots)
        and ctx.get("slot_drift") is False
        and ctx.get("multiple_writes") is False
        and ctx.get("revoked_or_expired_blocked") is True
    )
    return _result(
        "bind_slot_lease",
        ok,
        "KERNEL_SLOT_LEASE_OK" if ok else "KERNEL_SLOT_LEASE_REJECT",
        slot_count=len(slots) if isinstance(slots, list) else 0,
    )


def plan_jit_priority(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for JIT_RESOURCE_PRIORITY."""
    ctx = item.get("resource_context", {})
    order = ctx.get("priority_order", [])
    ok = (
        isinstance(order, list)
        and len(order) >= 2
        and ctx.get("reservation_atomic") is True
        and ctx.get("timeout_is_safe_hold") is True
        and ctx.get("unknown_is_not_success") is True
        and ctx.get("budget_units", 0) >= 0
    )
    return _result(
        "plan_jit_priority",
        ok,
        "JIT_PRIORITY_OK" if ok else "JIT_PRIORITY_REJECT",
        priority_count=len(order) if isinstance(order, list) else 0,
    )


def federate_holon_scope(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for HOLON_FEDERATION."""
    ctx = item.get("federation_context", {})
    ok = (
        ctx.get("local_autonomy") is True
        and ctx.get("requires_receiver_admission") is True
        and ctx.get("rights_union_forbidden") is True
        and ctx.get("disconnected_scope") == "NO_DEAL"
        and ctx.get("no_global_omniscience_claim") is True
    )
    return _result(
        "federate_holon_scope",
        ok,
        "HOLON_FEDERATION_OK" if ok else "HOLON_FEDERATION_REJECT",
    )


def step_state_machine(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for FSM_PROC."""
    ctx = item.get("procedure_context", {})
    ok = (
        bool(ctx.get("initial_state"))
        and isinstance(ctx.get("transitions"), list)
        and len(ctx.get("transitions", [])) >= 1
        and bool(ctx.get("invariant"))
        and ctx.get("compensation_is_not_undo") is True
        and ctx.get("readback_observed") is True
    )
    return _result(
        "step_state_machine",
        ok,
        "FSM_PROCEDURE_OK" if ok else "FSM_PROCEDURE_REJECT",
        transitions=len(ctx.get("transitions", [])) if isinstance(ctx.get("transitions"), list) else 0,
    )


def guard_math_domain(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for MATH_DOMAIN_GUARD."""
    ctx = item.get("math_context", {})
    ok = (
        bool(ctx.get("domain"))
        and bool(ctx.get("codomain"))
        and isinstance(ctx.get("assumptions"), list)
        and len(ctx.get("assumptions", [])) >= 1
        and ctx.get("qualification") in {"UNVERIFIED", "CANDIDATE"}
        and ctx.get("q_profile_isolation") is True
    )
    return _result(
        "guard_math_domain",
        ok,
        "MATH_DOMAIN_GUARD_OK" if ok else "MATH_DOMAIN_GUARD_REJECT",
        qualification=ctx.get("qualification"),
    )


def check_falsifiable_oracle(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for FALSIFIABLE_ORACLE."""
    conds = item.get("falsifiable_conditions", [])
    ok = (
        isinstance(conds, list)
        and len(conds) >= 1
        and all(isinstance(c, dict) and c.get("check_type") and c.get("expected") for c in conds)
        and item.get("oracle_frozen_before_run") is True
        and item.get("self_proof_forbidden") is True
    )
    return _result(
        "check_falsifiable_oracle",
        ok,
        "FALSIFIABLE_ORACLE_OK" if ok else "FALSIFIABLE_ORACLE_REJECT",
        condition_count=len(conds) if isinstance(conds, list) else 0,
    )


CONSUMER_CAPABILITIES = {
    "append_only_revision": ["APPEND_ONLY_LINEAGE"],
    "mark_dependents_stale": ["TYPED_EDGE_STALE_CLOSURE"],
    "reconcile_effect": ["EFFECT_RECONCILIATION"],
    "bind_slot_lease": ["MULTI_KERNEL_SLOT_LEASE"],
    "plan_jit_priority": ["JIT_RESOURCE_PRIORITY"],
    "federate_holon_scope": ["HOLON_FEDERATION"],
    "step_state_machine": ["FSM_PROC"],
    "guard_math_domain": ["MATH_DOMAIN_GUARD"],
    "check_falsifiable_oracle": ["FALSIFIABLE_ORACLE"],
}
