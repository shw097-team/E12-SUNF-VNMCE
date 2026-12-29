"""Semantic GATE v2 for E12 Track 2 supply.

Three frozen criteria:
1. verbatim quote -> mechanism entailment (quote fragments, evidence terms,
   normative match, mechanism compatibility);
2. real consumer (module/symbol exists, declares capability, actual call passes);
3. executable falsifiable condition (known checker type, runs, mutation-sensitive).

Unknown fields/checks fail closed.
"""
from __future__ import annotations

import importlib
import inspect
import json
import re
from pathlib import Path
from typing import Any

from .common import (
    CLAIM_CEILING,
    OWNER_ACCEPTANCE,
    SESSION_DIR,
    SUPPLY_CEILING,
    canonical_json,
    load_json,
    sha256_file,
    sha256_text,
)
from .semantic_decoder import MECHANISM_MODELS, NORMATIVE_TOKENS, term_present
from .span_semantics import verify_quote_span
from .overlap_axes import clause_index, evaluate_overlap_axes, plus1_experiment
from .profile_policy_kernel import VERIFIED_PROFILES
from .track3_bridge import verify_item_bridge

GATE_VERSION = "E12-TRACK2-SEMANTIC-GATE/3.1.0"
SHELL_BOILERPLATE_MARKERS = [
    "路由下，本件只把原文明示規則抽象為",
    "逐字證據「",
    "原文邊界「",
    "不得被繞過；本候選不得推廣為",
    "generic candidate appears consistent",
]
CLAUSE_LIBRARY_PATH = SESSION_DIR.parent / "track2-e12-decode-2026-12-28" / "clause-library" / "CLAUSE_LIBRARY.json"
CONSUMER_MODULES = [
    "scaffold.profile_policy_kernel",
    "scaffold.span_semantics",
    "scaffold.governance_kernels",
]

REQUIRED_TOP = [
    "candidate_id", "supply_id", "profile_id", "quote", "decoded_mechanism",
    "consumer", "failure_modes", "falsifiable_conditions", "clause_refs",
    "claim_ceiling", "declared_claim_ceiling", "owner_acceptance",
    "dual_promotion_allowed", "authority_granted", "release_eligible",
    "consumer_input_projection",
]
KNOWN_CHECK_TYPES = {
    "EXACT_SPAN_MATCH",
    "ENTAILMENT_FRAGMENTS_IN_QUOTE",
    "ENTAILMENT_TERMS_IN_QUOTE",
    "MECHANISM_COMPATIBLE_WITH_QUOTE",
    "NORMATIVE_BOUNDARY_PRESENT",
    "FAILURE_MODE_GROUNDED",
    "CONSUMER_CAPABILITY",
    "CONSUMER_INVOCATION",
    "CLAUSE_REFS_RESOLVE",
    "CEILING_CHECK",
}


def _clause_ids() -> set[str]:
    return set(clause_index(include_additive=True).keys())


def _resolve_consumer(
    item: dict[str, Any], *, require_component_pin: bool = False
) -> tuple[Any | None, Any | None, list[str]]:
    errors: list[str] = []
    c = item.get("consumer") or {}
    module_name = str(c.get("module", ""))
    symbol = str(c.get("symbol", ""))
    path_raw = str(c.get("path", ""))
    if not module_name or not symbol or not path_raw:
        return None, None, ["CONSUMER_FIELDS_MISSING"]
    if module_name not in CONSUMER_MODULES:
        errors.append("CONSUMER_MODULE_NOT_ALLOWED")
        return None, None, errors
    p = (SESSION_DIR / path_raw).resolve()
    try:
        p.relative_to(SESSION_DIR.resolve())
    except ValueError:
        errors.append("CONSUMER_PATH_OUTSIDE_SESSION")
        return None, None, errors
    if not p.is_file():
        errors.append("CONSUMER_PATH_MISSING")
        return None, None, errors
    if require_component_pin:
        meta_required = ["component_slot", "part_name", "interface", "component_version", "component_pin_sha256"]
        missing_meta = [k for k in meta_required if not c.get(k)]
        if missing_meta:
            errors.append("CONSUMER_COMPONENT_PIN_FIELDS_MISSING")
        if c.get("component_pin_sha256") and sha256_file(p) != c.get("component_pin_sha256"):
            errors.append("CONSUMER_COMPONENT_PIN_MISMATCH")
        if c.get("interface") and c.get("interface") != f"{module_name}.{symbol}":
            errors.append("CONSUMER_INTERFACE_MISMATCH")
    src = p.read_text(encoding="utf-8")
    if not re.search(rf"^def\s+{re.escape(symbol)}\s*\(", src, flags=re.MULTILINE):
        errors.append("CONSUMER_SYMBOL_MISSING")
        return None, None, errors
    try:
        mod = importlib.import_module(module_name)
        fn = getattr(mod, symbol)
    except Exception as exc:
        return None, None, errors + [f"CONSUMER_IMPORT_ERROR:{type(exc).__name__}"]
    caps = getattr(mod, "CONSUMER_CAPABILITIES", {})
    if isinstance(caps, dict):
        cap = caps.get(symbol, [])
        if isinstance(cap, str):
            cap = [cap]
    else:
        cap = []
    if item.get("decoded_mechanism", {}).get("mechanism_id") not in cap:
        errors.append("CONSUMER_CAPABILITY_MISMATCH")
    return mod, fn, errors


def _probe_item(item: dict[str, Any]) -> dict[str, Any]:
    probe = dict(item)
    proj = item.get("consumer_input_projection") or {}
    for k, v in proj.items():
        if k not in probe or v is not None:
            probe[k] = v
    probe.setdefault("oracle_frozen_before_run", True)
    probe.setdefault("self_proof_forbidden", True)
    probe.setdefault("gate_verdict", "PASS")
    probe.setdefault("receipt_id", f"GATE-{item.get('candidate_id', 'UNKNOWN')}")
    return probe


def execute_falsifier(item: dict[str, Any], condition: dict[str, Any]) -> dict[str, Any]:
    ctype = condition.get("check_type")
    params = condition.get("params") or {}
    if ctype not in KNOWN_CHECK_TYPES:
        return {"ok": False, "code": "UNKNOWN_FALSIFIER_CHECK_TYPE", "check_type": ctype}
    if ctype == "EXACT_SPAN_MATCH":
        res = verify_quote_span(item)
        return {"ok": res["ok"], "code": res["code"], "detail": res["detail"]}
    if ctype == "ENTAILMENT_FRAGMENTS_IN_QUOTE":
        quote = str(item.get("quote", {}).get("quote_text", ""))
        frags = params.get("fragments", [])
        ok = bool(frags) and all(isinstance(f, str) and len(f) >= 4 and f in quote for f in frags)
        return {"ok": ok, "code": "FRAGMENTS_PRESENT" if ok else "FRAGMENT_NOT_IN_QUOTE", "fragments": len(frags)}
    if ctype == "ENTAILMENT_TERMS_IN_QUOTE":
        quote = str(item.get("quote", {}).get("quote_text", "")).lower()
        terms = params.get("terms", [])
        missing = [t for t in terms if not isinstance(t, str) or not term_present(t, quote)]
        ok = bool(terms) and not missing
        return {"ok": ok, "code": "TERMS_PRESENT" if ok else "TERMS_MISSING", "missing": missing}
    if ctype == "MECHANISM_COMPATIBLE_WITH_QUOTE":
        mid = str(params.get("mechanism_id") or item.get("decoded_mechanism", {}).get("mechanism_id"))
        model = MECHANISM_MODELS.get(mid)
        if not model:
            return {"ok": False, "code": "UNKNOWN_MECHANISM"}
        quote = str(item.get("quote", {}).get("quote_text", ""))
        matched_pattern = any(re.search(p, quote, re.IGNORECASE) for p in model["patterns"])
        matched_term = any(term_present(t, quote) for t in model["falsifier_terms"])
        ok = matched_pattern and matched_term
        return {"ok": ok, "code": "MECHANISM_MATCH" if ok else "MECHANISM_NOT_ENTAILED", "mechanism_id": mid}
    if ctype == "NORMATIVE_BOUNDARY_PRESENT":
        modes = item.get("decoded_mechanism", {}).get("normative_mode", [])
        required = params.get("required_modes", [])
        ok = all(m in modes for m in required)
        return {"ok": ok, "code": "NORMATIVE_MODE_OK" if ok else "NORMATIVE_MODE_MISSING", "required": required}
    if ctype == "FAILURE_MODE_GROUNDED":
        fms = item.get("failure_modes", [])
        terms = [t.lower() for t in params.get("terms", []) if isinstance(t, str)]
        ok = isinstance(fms, list) and len(fms) >= 2 and all(isinstance(x, str) and x.strip() for x in fms)
        grounded = any(any(t in fm.lower() for t in terms) for fm in fms) if terms else ok
        return {"ok": ok and grounded, "code": "FAILURE_MODES_GROUNDED" if ok and grounded else "FAILURE_MODES_UNGROUNDED", "count": len(fms)}
    if ctype == "CONSUMER_CAPABILITY":
        _, _, errors = _resolve_consumer(item)
        return {"ok": not errors, "code": "CONSUMER_CAPABILITY_OK" if not errors else "CONSUMER_CAPABILITY_REJECT", "errors": errors}
    if ctype == "CONSUMER_INVOCATION":
        _, fn, errors = _resolve_consumer(item)
        if errors or fn is None:
            return {"ok": False, "code": "CONSUMER_RESOLVE_REJECT", "errors": errors}
        try:
            result = fn(_probe_item(item))
        except Exception as exc:
            return {"ok": False, "code": "CONSUMER_EXCEPTION", "error": f"{type(exc).__name__}:{exc}"}
        ok = bool(result.get("ok")) and result.get("authority_granted") is False and result.get("release_eligible") is False
        return {"ok": ok, "code": str(result.get("code")), "consumer": fn.__name__, "result_ok": bool(result.get("ok"))}
    if ctype == "CLAUSE_REFS_RESOLVE":
        known = _clause_ids()
        refs = item.get("clause_refs", [])
        missing = [r for r in refs if r not in known]
        ok = bool(refs) and not missing
        return {"ok": ok, "code": "CLAUSES_RESOLVE" if ok else "CLAUSE_MISSING", "missing": missing}
    if ctype == "CEILING_CHECK":
        ok = (
            item.get("claim_ceiling") == CLAIM_CEILING
            and item.get("declared_claim_ceiling") == SUPPLY_CEILING
            and item.get("owner_acceptance") == OWNER_ACCEPTANCE
            and item.get("dual_promotion_allowed") is False
            and item.get("authority_granted") is False
            and item.get("release_eligible") is False
        )
        return {"ok": ok, "code": "CEILING_OK" if ok else "CEILING_REJECT"}
    return {"ok": False, "code": "UNKNOWN_FALSIFIER_CHECK_TYPE"}


def _normative_expected(quote: str) -> list[str]:
    return [k for k, v in NORMATIVE_TOKENS.items() if k in {"MUST", "PROHIBIT", "FAIL_CLOSED"} and any(t in quote for t in v)]


def evaluate_item(
    item: dict[str, Any],
    *,
    require_falsifiers: bool = True,
    require_component_pin: bool = True,
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    codes: list[str] = []

    def add(name: str, ok: bool, code: str, detail: Any = None) -> None:
        checks.append({"name": name, "ok": bool(ok), "code": code, "detail": detail})
        if not ok:
            codes.append(code)

    # 0. schema shape
    is_v2_supply = str(item.get("supply_format_version", "")).startswith("E12-TRACK2-SEMANTIC-SUPPLY/")
    required_top = list(REQUIRED_TOP)
    if is_v2_supply:
        required_top += ["cross_book_binding", "sunf_hmgf_binding", "value_field_guard"]
    missing = [k for k in required_top if k not in item or item.get(k) in (None, "", [])]
    add("schema_required_fields", not missing, "SCHEMA_OK" if not missing else "SCHEMA_MISSING_FIELDS", {"missing": missing})
    if missing:
        return {"verdict": "REJECT", "codes": codes, "checks": checks, "gate_version": GATE_VERSION, "criteria_sha256": _criteria_sha()}

    # 1. exact quote span / digest
    span_res = verify_quote_span(item)
    add("quote_span_and_digest", span_res["ok"], span_res["code"], span_res["detail"])

    # 1b. only verified route cells may produce a candidate; deferred cells
    # cannot become supply even if their prose looks engineering-like.
    pid = item.get("profile_id")
    add(
        "profile_verified_route",
        pid in VERIFIED_PROFILES,
        "PROFILE_VERIFIED" if pid in VERIFIED_PROFILES else "PROFILE_NOT_VERIFIED",
        {"profile_id": pid, "verified_profiles": VERIFIED_PROFILES},
    )

    # 2. clause refs
    known = _clause_ids()
    bad_clauses = [c for c in item.get("clause_refs", []) if c not in known]
    add("clause_refs_resolve", bool(item.get("clause_refs")) and not bad_clauses, "CLAUSES_OK" if not bad_clauses and item.get("clause_refs") else "CLAUSES_REJECT", {"bad": bad_clauses})

    # 3. mechanism model & quote entailment
    dm = item.get("decoded_mechanism") or {}
    mid = dm.get("mechanism_id")
    model = MECHANISM_MODELS.get(mid)
    add("mechanism_known", model is not None, "MECHANISM_KNOWN" if model else "MECHANISM_UNKNOWN", {"mechanism_id": mid})
    if model is None:
        return {"verdict": "REJECT", "codes": codes, "checks": checks, "gate_version": GATE_VERSION, "criteria_sha256": _criteria_sha()}
    # Clause alignment must be internally bound to the declared mechanism, not
    # rotated from another item.
    ca = dm.get("clause_alignment") or []
    ca_ids = [x.get("clause_id") for x in ca if isinstance(x, dict)]
    ca_ok = (
        isinstance(ca, list)
        and len(ca) >= 1
        and set(ca_ids) == set(item.get("clause_refs", []))
        and any(
            isinstance(x, dict)
            and (dm.get("mechanism_title", "") in str(x.get("alignment", "")) or mid in str(x.get("alignment", "")))
            for x in ca
        )
        and bool(set(item.get("clause_refs", [])) & set(model.get("clause_ids", [])))
    )
    add("clause_alignment_bound", ca_ok, "CLAUSE_ALIGNMENT_OK" if ca_ok else "CLAUSE_ALIGNMENT_REJECT")
    quote = str(item.get("quote", {}).get("quote_text", ""))
    frags = dm.get("quote_evidence_fragments") or []
    frag_ok = bool(frags) and all(isinstance(f, str) and len(f) >= 4 and f in quote for f in frags)
    add("entailment_fragments_exact", frag_ok, "ENTAILMENT_FRAGMENTS_OK" if frag_ok else "ENTAILMENT_FRAGMENTS_REJECT", {"fragments": len(frags)})
    terms = dm.get("quote_evidence_terms") or []
    terms_ok = bool(terms) and all(isinstance(t, str) and term_present(t, quote) for t in terms)
    add("entailment_terms_exact", terms_ok, "ENTAILMENT_TERMS_OK" if terms_ok else "ENTAILMENT_TERMS_REJECT", {"terms": terms})
    pattern_ok = any(re.search(p, quote, re.IGNORECASE) for p in model["patterns"])
    add("mechanism_pattern_matches_quote", pattern_ok, "MECHANISM_MATCH" if pattern_ok else "MECHANISM_NOT_ENTAILED", {"mechanism_id": mid})
    expected_modes = _normative_expected(quote)
    modes = dm.get("normative_mode") or []
    norm_ok = all(m in modes for m in expected_modes) and bool(dm.get("boundary_statement"))
    add("normative_consistency", norm_ok, "NORMATIVE_CONSISTENT" if norm_ok else "NORMATIVE_MISMATCH", {"expected": expected_modes, "declared": modes})
    # Ensure decoded rule actually carries quoted evidence rather than an unrelated paragraph.
    overlap_terms = [t for t in (dm.get("quote_evidence_terms") or []) if t in str(dm.get("decoded_rule", ""))]
    add("decoded_rule_grounded", bool(overlap_terms) or any(f in str(dm.get("decoded_rule", "")) for f in frags), "DECODED_RULE_GROUNDED" if (overlap_terms or any(f in str(dm.get("decoded_rule", "")) for f in frags)) else "DECODED_RULE_UNGROUNDED", {"overlap": overlap_terms[:4]})

    # 3b. anti-template-shell (GATE v3): decoded prose must contain at least
    # two long verbatim quote fragments, carry mechanism-specific material,
    # and must not reuse the retired v2 boilerplate shell.
    rule_text = str(dm.get("decoded_rule", ""))
    inv_text = str(dm.get("invariant", ""))
    bound_text = str(dm.get("boundary_statement", ""))
    long_frags = [f for f in frags if isinstance(f, str) and len(f) >= 6]
    rule_long_hits = sum(1 for f in long_frags if f in rule_text)
    inv_long_hits = sum(1 for f in long_frags if f in inv_text)
    bound_long_hits = sum(1 for f in long_frags if f in bound_text)
    shell_hits = [m for m in SHELL_BOILERPLATE_MARKERS if m in "\n".join([rule_text, inv_text, bound_text])]
    decoder_v3 = str(dm.get("model_version", "")).startswith("E12-SEMANTIC-DECODER/3.")
    tfa = dm.get("template_free_attestation") or {}
    shell_specificity_ok = (
        decoder_v3
        and bool(tfa.get("no_rotation_shell") is True)
        and int(tfa.get("quote_fragments_in_rule", 0)) >= 2
        and len(rule_text) >= 50
        and rule_long_hits >= 2
        and inv_long_hits >= 1
        and bound_long_hits >= 1
        and not shell_hits
    )
    add(
        "anti_template_shell_grounding",
        shell_specificity_ok,
        "ANTI_TEMPLATE_GROUNDED" if shell_specificity_ok else "ANTI_TEMPLATE_SHELL_REJECT",
        {
            "rule_long_fragment_hits": rule_long_hits,
            "invariant_long_fragment_hits": inv_long_hits,
            "boundary_long_fragment_hits": bound_long_hits,
            "shell_hits": shell_hits,
            "decoder_v3": decoder_v3,
        },
    )

    # 4. failure modes
    fms = item.get("failure_modes") or []
    fm_ok = isinstance(fms, list) and len(fms) >= 2 and all(isinstance(x, str) and len(x.strip()) >= 8 for x in fms)
    add("failure_modes_present", fm_ok, "FAILURE_MODES_OK" if fm_ok else "FAILURE_MODES_REJECT", {"count": len(fms)})
    fm_grounded = fm_ok and any(any(t.lower() in fm.lower() for t in terms) for fm in fms)
    add("failure_modes_grounded", fm_grounded, "FAILURE_MODES_GROUNDED" if fm_grounded else "FAILURE_MODES_UNGROUNDED")

    # 5. consumer exists and is real
    _, fn, consumer_errors = _resolve_consumer(item, require_component_pin=require_component_pin)
    add("consumer_real", not consumer_errors, "CONSUMER_OK" if not consumer_errors else "CONSUMER_REJECT", {"errors": consumer_errors})
    consumer_call_ok = False
    consumer_call_detail = None
    if fn is not None:
        try:
            probe = _probe_item(item)
            result = fn(probe)
            consumer_call_detail = {"code": result.get("code"), "ok": result.get("ok")}
            consumer_call_ok = (
                bool(result.get("ok"))
                and result.get("authority_granted") is False
                and result.get("release_eligible") is False
            )
        except Exception as exc:
            consumer_call_detail = {"exception": f"{type(exc).__name__}:{exc}"}
    add("consumer_invocation_ok", consumer_call_ok, "CONSUMER_CALL_OK" if consumer_call_ok else "CONSUMER_CALL_REJECT", consumer_call_detail)

    # 6. falsifiable conditions executable and mutation sensitive
    conds = item.get("falsifiable_conditions") or []
    if require_falsifiers:
        add("falsifiable_conditions_present", isinstance(conds, list) and len(conds) >= 2, "FALSIFIERS_PRESENT" if isinstance(conds, list) and len(conds) >= 2 else "FALSIFIERS_MISSING", {"count": len(conds) if isinstance(conds, list) else 0})
        cond_results = []
        for idx, cond in enumerate(conds if isinstance(conds, list) else [], 1):
            if not isinstance(cond, dict) or not cond.get("check_type") or not cond.get("expected"):
                cond_results.append({"index": idx, "ok": False, "code": "FALSIFIER_MALFORMED"})
                continue
            res = execute_falsifier(item, cond)
            res["index"] = idx
            res["check_type"] = cond.get("check_type")
            res["fails_on"] = cond.get("fails_on", [])
            cond_results.append(res)
        all_exec = bool(cond_results) and all(r.get("ok") for r in cond_results)
        add("falsifiers_execute_pass", all_exec, "FALSIFIERS_EXECUTE_OK" if all_exec else "FALSIFIERS_EXECUTION_FAILED", {"results": cond_results})
        sens = {s for c in conds if isinstance(c, dict) for s in c.get("fails_on", []) if isinstance(s, str)}
        need_sens = {"QUOTE_MUTATION", "MECHANISM_SWAP", "CONSUMER_MUTATION", "FALSIFIER_MUTATION"}
        sens_ok = need_sens.issubset(sens)
        add("falsifiers_mutation_sensitive", sens_ok, "FALSIFIERS_SENSITIVE" if sens_ok else "FALSIFIERS_NOT_SENSITIVE", {"fails_on": sorted(sens)})

    # 7. ceilings
    ceil_ok = (
        item.get("claim_ceiling") == CLAIM_CEILING
        and item.get("declared_claim_ceiling") == SUPPLY_CEILING
        and item.get("owner_acceptance") == OWNER_ACCEPTANCE
        and item.get("dual_promotion_allowed") is False
        and item.get("authority_granted") is False
        and item.get("release_eligible") is False
    )
    add("claim_ceiling_and_authority", ceil_ok, "CEILING_OK" if ceil_ok else "CEILING_REJECT")

    # 8. Owner additive value-field guard: applies to v2 supply and to any
    # item that declares a value-field guard.
    if is_v2_supply or "value_field_guard" in item:
        from .profile_policy_kernel import enforce_value_field
        vf = enforce_value_field(item)
        add("value_field_guard", vf["ok"], vf["code"], vf["detail"])

    # 9. Track3 baseline-v1.1 bridge: concept_id list + subject_digest +
    # loser-term ban + SUNF-overlap v1.1 reference.  Applies to v3 supply
    # items and to hidden-set items that declare the v3 supply format.
    if item.get("concept_alignment") is not None or str(item.get("supply_format_version", "")).startswith(
        "E12-TRACK2-SEMANTIC-SUPPLY/"
    ):
        br = verify_item_bridge(item)
        add(
            "track3_v11_bridge_and_loser_ban",
            br["ok"],
            "TRACK3_V11_BRIDGE_OK" if br["ok"] else (br["errors"][0] if br["errors"] else "TRACK3_V11_BRIDGE_REJECT"),
            {"errors": br["errors"], "baseline_pack_digest": br["baseline_pack_digest"], "loser_hits": br["loser_hits"]},
        )

    verdict = "PASS" if not codes else "REJECT"
    return {
        "verdict": verdict,
        "codes": codes,
        "checks": checks,
        "gate_version": GATE_VERSION,
        "criteria_sha256": _criteria_sha(),
        "claim_ceiling": CLAIM_CEILING,
        "authority_granted": False,
        "release_eligible": False,
    }


def _criteria_sha() -> str:
    spec_path = SESSION_DIR / "control" / "SEMANTIC-GATE-SPEC.json"
    if spec_path.is_file():
        return sha256_text(canonical_json(load_json(spec_path)))
    return sha256_text(GATE_VERSION)


def gate_item(item: dict[str, Any], *, require_component_pin: bool = True) -> dict[str, Any]:
    core = evaluate_item(item, require_component_pin=require_component_pin)
    axes = evaluate_overlap_axes(item, core)
    if core["verdict"] != "PASS":
        plus1 = {
            "status": "NOT_RUN_CORE_REJECT",
            "executed": False,
            "reason": "Core semantic GATE rejected item before +1.",
            "final_judgment": "REJECT",
        }
    else:
        plus1 = plus1_experiment(item, core, axes, execute_falsifier)
    if core["verdict"] != "PASS":
        final_verdict = "REJECT"
    elif not axes.get("all_pass"):
        final_verdict = "DESIGN_ONLY_PENDING_REPAIR"
    elif plus1.get("status") == "PASS":
        final_verdict = "FINAL_PASS"
    else:
        final_verdict = "DESIGN_ONLY_PENDING_REPAIR"
    res = {
        **core,
        "core_verdict": core["verdict"],
        "verdict": final_verdict,
        "final_verdict": final_verdict,
        "overlap_axes": axes,
        "plus1": plus1,
        "experiment_eligible": bool(core["verdict"] == "PASS" and axes.get("all_pass")),
        "candidate_id": item.get("candidate_id"),
        "gate_id": f"GATE-V2-{item.get('candidate_id', 'UNKNOWN')}",
        "input_digest": sha256_text(canonical_json(item)),
    }
    res["output_digest"] = sha256_text(canonical_json({k: v for k, v in res.items() if k != "output_digest"}))
    return res
