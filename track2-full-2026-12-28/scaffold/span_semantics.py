"""Span, contract, consumer, trace and evidence consumers for the scaffold."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .common import (
    CLAIM_CEILING,
    SESSION_DIR,
    load_json,
    resolve_e12_source,
    sha256_file,
    sha256_text,
)

PINNED_SOURCE_PIN = SESSION_DIR / "preflight" / "SOURCE-PIN.json"
CLAUSE_LIBRARY = SESSION_DIR.parent / "track2-e12-decode-2026-12-28" / "clause-library" / "CLAUSE_LIBRARY.json"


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


def verify_quote_span(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for SOURCE_SPAN_BINDING and part of the semantic gate."""
    q = item.get("quote", {})
    errors: list[str] = []
    try:
        path = resolve_e12_source(str(q.get("source_file", "")))
    except Exception as exc:
        return _result("verify_quote_span", False, "SOURCE_PATH_REJECT", error=str(exc))
    if not path.is_file():
        return _result("verify_quote_span", False, "SOURCE_MISSING", path=path.as_posix())
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    start = int(q.get("start_line", 0))
    end = int(q.get("end_line", 0))
    if not (1 <= start <= end <= len(lines)):
        errors.append("LOCATOR_OUT_OF_RANGE")
    actual_text = "\n".join(lines[start - 1:end]) if not errors else ""
    if actual_text != q.get("quote_text"):
        errors.append("QUOTE_NOT_EXACT_SPAN")
    if sha256_text(actual_text) != q.get("quote_sha256"):
        errors.append("QUOTE_SHA_MISMATCH")
    file_sha = sha256_file(path)
    if q.get("source_sha256") != file_sha:
        errors.append("SOURCE_SHA_MISMATCH")
    pin = load_json(PINNED_SOURCE_PIN)
    pinned = {
        x["path"]: x["sha256"]
        for x in pin["all_source_files"]["files"]
    }
    rel_under_source = path.relative_to(SESSION_DIR.parent.parent / "source").as_posix()
    if pinned.get(rel_under_source) != file_sha:
        errors.append("SOURCE_NOT_MATCHING_OPENING_PIN")
    return _result(
        "verify_quote_span",
        not errors,
        "SPAN_EXACT_OK" if not errors else "SPAN_REJECT",
        errors=errors,
        locator=f"{q.get('source_file')}:L{start}-L{end}",
        quote_sha256=q.get("quote_sha256"),
    )


def require_typed_contract(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for TYPED_CONTRACT_BOUNDARY."""
    required = [
        "candidate_id", "profile_id", "quote", "decoded_mechanism",
        "consumer", "failure_modes", "falsifiable_conditions", "clause_refs",
    ]
    missing = [k for k in required if not item.get(k)]
    decoded = item.get("decoded_mechanism") or {}
    min_decoded = ["mechanism_id", "decoded_rule", "invariant", "boundary_statement"]
    missing += [f"decoded_mechanism.{k}" for k in min_decoded if not decoded.get(k)]
    return _result(
        "require_typed_contract",
        not missing,
        "TYPED_CONTRACT_OK" if not missing else "TYPED_CONTRACT_MISSING",
        missing=missing,
    )


def enforce_fail_closed_evidence(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for FAIL_CLOSED_EVIDENCE."""
    reasons = []
    if item.get("gate_verdict") not in {"PASS", "FINAL_PASS"}:
        reasons.append("GATE_NOT_PASS")
    if not item.get("quote", {}).get("quote_sha256"):
        reasons.append("MISSING_QUOTE_DIGEST")
    if not item.get("falsifiable_conditions"):
        reasons.append("MISSING_FALSIFIER")
    if not item.get("receipt_id"):
        reasons.append("MISSING_RECEIPT")
    return _result(
        "enforce_fail_closed_evidence",
        not reasons,
        "EVIDENCE_COMPLETE" if not reasons else "FAIL_CLOSED",
        reasons=reasons,
    )


def resolve_consumer_binding(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for RECEIVER_CONSUMER_BINDING; verifies real local target."""
    consumer = item.get("consumer") or {}
    module_name = str(consumer.get("module", ""))
    symbol = str(consumer.get("symbol", ""))
    path_raw = str(consumer.get("path", ""))
    errors = []
    path = (SESSION_DIR / path_raw).resolve() if path_raw else None
    if path is None or not path.is_file():
        errors.append("CONSUMER_PATH_MISSING")
    else:
        try:
            path.relative_to(SESSION_DIR.resolve())
        except ValueError:
            errors.append("CONSUMER_OUTSIDE_SESSION")
        text = path.read_text(encoding="utf-8")
        if not re.search(rf"^def\s+{re.escape(symbol)}\s*\(", text, flags=re.MULTILINE):
            errors.append("CONSUMER_SYMBOL_MISSING")
    if not module_name.startswith("scaffold."):
        errors.append("CONSUMER_MODULE_NOT_SCAFFOLD")
    return _result(
        "resolve_consumer_binding",
        not errors,
        "CONSUMER_EXISTS" if not errors else "CONSUMER_REJECT",
        errors=errors,
        module=module_name,
        symbol=symbol,
        path=path_raw,
    )


def enforce_handoff_boundary(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for HANDOFF_BOUNDARY."""
    h = item.get("handoff_context", {})
    ok = (
        h.get("ontology_version") == "GEN2_ONTOLOGY_V3"
        and h.get("authority_granted") is False
        and isinstance(h.get("mapped_types"), list)
        and len(h.get("mapped_types", [])) > 0
        and int(h.get("ttl_seconds", 0)) > 0
        and h.get("track2_does_not_run_shadow") is True
    )
    return _result(
        "enforce_handoff_boundary",
        ok,
        "HANDOFF_TYPED_BOUNDARY_OK" if ok else "HANDOFF_BOUNDARY_REJECT",
    )


def enforce_reverse_trace(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for REVERSE_TRACEABILITY."""
    q = item.get("quote", {})
    refs = item.get("clause_refs", [])
    lib = load_json(CLAUSE_LIBRARY)
    clause_ids = {r["clause_id"] for r in lib.get("requirements", [])}
    ok = (
        all(cid in clause_ids for cid in refs)
        and bool(q.get("source_file"))
        and int(q.get("start_line", 0)) > 0
        and bool(item.get("candidate_id"))
        and bool(item.get("trace", {}).get("source_to_mechanism"))
    )
    return _result(
        "enforce_reverse_trace",
        ok,
        "REVERSE_TRACE_OK" if ok else "REVERSE_TRACE_INCOMPLETE",
        clause_refs=len(refs),
    )


def enforce_evidence_quorum(item: dict[str, Any]) -> dict[str, Any]:
    """Consumer for INDEPENDENT_EVIDENCE_QUORUM."""
    ev = item.get("evidence_context", {})
    sources = ev.get("independent_sources", [])
    counter = ev.get("counterevidence_checked")
    ok = isinstance(sources, list) and len(sources) >= 1 and counter is True
    return _result(
        "enforce_evidence_quorum",
        ok,
        "EVIDENCE_QUORUM_RECORDED" if ok else "EVIDENCE_QUORUM_INCOMPLETE",
        source_count=len(sources) if isinstance(sources, list) else 0,
        strong_anchor=bool(ev.get("strong_anchor")),
    )


def validate_supply_contract(item: dict[str, Any]) -> dict[str, Any]:
    """Supply-level consumer used by fabric adapter tests."""
    need = ["supersedes", "source_primary", "decoded_mechanism", "consumer", "failure_modes", "falsifiable_conditions"]
    missing = [k for k in need if not item.get(k)]
    ok = not missing and item.get("claim_ceiling") == CLAIM_CEILING
    return _result(
        "validate_supply_contract",
        ok,
        "SUPPLY_CONTRACT_OK" if ok else "SUPPLY_CONTRACT_REJECT",
        missing=missing,
    )


CONSUMER_CAPABILITIES = {
    "verify_quote_span": ["SOURCE_SPAN_BINDING", "READONLY_SOURCE_ISOLATION"],
    "require_typed_contract": ["TYPED_CONTRACT_BOUNDARY"],
    "enforce_fail_closed_evidence": ["FAIL_CLOSED_EVIDENCE"],
    "resolve_consumer_binding": ["RECEIVER_CONSUMER_BINDING"],
    "enforce_handoff_boundary": ["HANDOFF_BOUNDARY"],
    "enforce_reverse_trace": ["REVERSE_TRACEABILITY"],
    "enforce_evidence_quorum": ["INDEPENDENT_EVIDENCE_QUORUM"],
    "validate_supply_contract": ["TYPED_CONTRACT_BOUNDARY"],
}
