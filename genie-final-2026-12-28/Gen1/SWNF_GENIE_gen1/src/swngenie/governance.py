"""Closed five-class Owner escalation policy and fail-closed auto routing."""

from __future__ import annotations

from typing import Any

from .common import sha256_text

OWNER_ESCALATION_CLASSES = (
    "INTENT_CONFLICT",
    "IRREVERSIBLE_ACTION",
    "BUDGET_OVERRUN",
    "EXTERNAL_PUBLISH_OR_SPEND",
    "OWNER_ONLY_PERMISSION_GATE",
)

AES_EXCEPTION_MAP = {
    "INTENT_CONFLICT": "INTENT_CONFLICT",
    "IRREVERSIBLE_ACTION": "IRREVERSIBLE_ACTION",
    "BUDGET_OVERRUN": "BUDGET_OVERRUN",
    "EXTERNAL_PUBLISH_OR_SPEND": "POLICY_NOT_COVERED",
    "OWNER_ONLY_PERMISSION_GATE": "POLICY_NOT_COVERED",
}


def classify_escalation(requested_class: str, *, reason_code: str = "", detail: str = "") -> dict[str, Any]:
    """Return an escalation decision.

    Unknown or missing class is NOT escalated; it is auto-denied fail-closed.
    """
    rc = reason_code or "NO_REASON_CODE"
    if requested_class in OWNER_ESCALATION_CLASSES:
        return {
            "decision": "ESCALATE_OWNER",
            "allowed": True,
            "owner_class": requested_class,
            "aes_exception_class": AES_EXCEPTION_MAP[requested_class],
            "reason_code": rc,
            "illegal_escalation": False,
            "detail": detail,
        }
    return {
        "decision": "DENY_AUTO",
        "allowed": False,
        "owner_class": None,
        "aes_exception_class": None,
        "reason_code": "UNCLASSIFIED_REFUSAL",
        "illegal_escalation": True,
        "detail": detail or "not in closed five-class Owner escalation set; fail-closed auto denial",
    }


def classify_many(events: list[dict[str, Any]]) -> dict[str, Any]:
    out = [classify_escalation(str(e.get("class") or ""), reason_code=str(e.get("reason_code") or ""), detail=str(e.get("detail") or "")) for e in events]
    return {
        "events": len(out),
        "compliant_escalations": sum(1 for x in out if x["allowed"]),
        "illegal_escalations": sum(1 for x in out if x["illegal_escalation"]),
        "results": out,
    }
