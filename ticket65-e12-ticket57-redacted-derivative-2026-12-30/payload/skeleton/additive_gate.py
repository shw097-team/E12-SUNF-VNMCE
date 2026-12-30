"""Semantic gate for the additive E12 corpus supply batch (ADDBATCH v4).

The v3 closure gate and its sealed bytes are not modified. This gate applies the
same fail-closed principles to the new corpus-grounded batch, with explicit
profile routing crosswalk checks, terminology/anti-overclaim boundaries, track3
baseline-v1.1 binding, mutation sensitivity, and no authority/qualification
claim.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOM = Path(__file__).resolve().parents[1]
WORKSPACE_BASE = ROOM.parents[1]
CLOSURE = WORKSPACE_BASE / "AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25" / "track2-closure-2026-12-29"
SOURCE_HOUSE = WORKSPACE_BASE / "AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25" / "track2-house-full-2026-12-29"
import sys

if str(CLOSURE) not in sys.path:
    sys.path.insert(0, str(CLOSURE))

from scaffold.track3_bridge import (  # noqa: E402
    TRACK3_V11_MANIFEST_SHA,
    TRACK3_V11_PACK_DIGEST,
    align_concepts,
    find_loser_terms_in_text,
    subject_digest,
    verify_baseline_v11,
)

GATE_VERSION = "E12-TRACK2-HOUSE-ADDITIVE-GATE/1.0.0"
DECODER_VERSION = "E12-TRACK2-HOUSE-DECODER/1.0.0"
CLAIM_CEILING = "TEST_ENV_ONLY"
DECLARED_CEILING = "DESIGN_ONLY"
OWNER_ACCEPTANCE = "PENDING_OWNER"
PROFILE_IDS = {
    "P-B01", "P-B02", "P-B03", "P-B04", "P-B05", "P-B06", "P-B07", "P-B08",
    "P-D09", "P-D10", "P-D11", "P-S12",
}
BANNED_V2_MARKERS = [
    "路由下，本件只把原文明示規則抽象為",
    "逐字證據「",
    "原文邊界「",
    "不得被繞過；本候選不得推廣為",
    "generic candidate appears consistent",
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
REQUIRED_TOP = [
    "candidate_id", "supply_id", "profile_id", "quote", "decoded_mechanism",
    "consumer", "failure_modes", "falsifiable_conditions", "clause_refs",
    "claim_ceiling", "declared_claim_ceiling", "owner_acceptance",
    "dual_promotion_allowed", "authority_granted", "release_eligible",
    "concept_alignment", "cross_book_binding", "sunf_hmgf_binding",
    "value_field_guard", "supply_format_version", "semantic_mapping",
]


def _sha_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _sha_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def canonical_sha(obj) -> str:
    return _sha_text(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


@lru_cache(maxsize=1)
def load_crosswalk() -> dict[str, dict]:
    p = ROOM / "skeleton" / "CROSSWALK.json"
    return json.loads(p.read_text(encoding="utf-8"))["items"]


@lru_cache(maxsize=1)
def load_passages() -> dict[tuple[str, str, str], dict]:
    p = SOURCE_HOUSE / "corpus" / "manifest" / "PASSAGE-INDEX.json"
    out: dict[tuple[str, str, str], dict] = {}
    for x in json.loads(p.read_text(encoding="utf-8"))["passages"]:
        key = (x["cell_id"], x["source_id"], x["passage_id"])
        if key in out:
            raise RuntimeError(f"DUPLICATE_COMPOSITE_PASSAGE_KEY:{key}")
        out[key] = x
    return out


@lru_cache(maxsize=1)
def load_clause_ids() -> set[str]:
    p = CLOSURE.parent / "track2-e12-decode-2026-12-28" / "clause-library" / "CLAUSE_LIBRARY.json"
    d = json.loads(p.read_text(encoding="utf-8-sig"))
    out = set()
    for key in ("requirements", "acceptance_cases", "work_packages", "open_holds"):
        for r in d.get(key, []):
            if r.get("clause_id"):
                out.add(r["clause_id"])
    for r in d.get("additive_clauses", []):
        if r.get("clause_id"):
            out.add(r["clause_id"])
    return out


def _load_consumers():
    path = ROOM / "skeleton" / "consumers.py"
    spec = importlib.util.spec_from_file_location("additive_consumers", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod, path


def _probe_item(item: dict) -> dict:
    p = dict(item)
    p["mechanism_id"] = item["decoded_mechanism"]["mechanism_id"]
    p["quote_sha256"] = item["quote"]["quote_sha256"]
    p["candidate_only"] = item["decoded_mechanism"].get("candidate_only")
    p["local_receipt_id"] = f"LOCAL-{item['candidate_id']}"
    p["actual_external_effect"] = False
    p["proof_claim"] = False
    p["consumer_adapter_boundary"] = (item.get("consumer") or {}).get("adapter_boundary")
    p["v3_modified"] = (item.get("extends_supply_v3") or {}).get("v3_modified")
    p["track2_does_not_run_shadow"] = ((item.get("sunf_hmgf_binding") or {}).get("handoff_contract") or {}).get("track2_does_not_run_shadow")
    return p


def verify_quote(item: dict, cw: dict, passages: dict) -> tuple[bool, list[str], dict]:
    errors: list[str] = []
    q = item.get("quote") or {}
    if item.get("cell_id") != cw.get("cell_id"):
        errors.append("CELL_ID_CROSSWALK_MISMATCH")
    if item.get("profile_id") != cw.get("profile_id"):
        errors.append("PROFILE_ID_CROSSWALK_MISMATCH")
    if item.get("profile_name") != cw.get("profile_name"):
        errors.append("PROFILE_NAME_CROSSWALK_MISMATCH")
    sf = str(q.get("source_file", ""))
    if not sf.startswith("skeleton/quote-spans/"):
        return False, ["QUOTE_PATH_NOT_ALLOWED"], {}
    path = (ROOM / sf).resolve()
    try:
        path.relative_to((ROOM / "skeleton" / "quote-spans").resolve())
    except ValueError:
        return False, ["QUOTE_PATH_ESCAPE"], {}
    if not path.is_file():
        return False, ["QUOTE_SOURCE_MISSING"], {}
    try:
        start = int(q.get("start_line", 0))
        end = int(q.get("end_line", 0))
    except Exception:
        return False, ["QUOTE_LOCATOR_INVALID"], {}
    lines = path.read_text(encoding="utf-8").splitlines()
    if not (1 <= start <= end <= len(lines)):
        errors.append("QUOTE_LOCATOR_OUT_OF_RANGE")
        actual = ""
    else:
        actual = "\n".join(lines[start - 1 : end])
    if actual != q.get("quote_text"):
        errors.append("QUOTE_NOT_EXACT_SPAN")
    if _sha_text(actual) != q.get("quote_sha256"):
        errors.append("QUOTE_SHA_MISMATCH")
    if _sha_file(path) != q.get("source_sha256"):
        errors.append("SOURCE_SHA_MISMATCH")
    if q.get("passage_id") != cw.get("passage_id"):
        errors.append("PASSAGE_ID_CROSSWALK_MISMATCH")
    if q.get("passage_key") != cw.get("passage_key"):
        errors.append("PASSAGE_KEY_CROSSWALK_MISMATCH")
    if q.get("original_source_id") != cw.get("source_id"):
        errors.append("ORIGINAL_SOURCE_ID_CROSSWALK_MISMATCH")
    expected_key = (cw.get("cell_id"), cw.get("source_id"), cw.get("passage_id"))
    matches = [p for k, p in passages.items() if k == expected_key]
    if len(matches) != 1:
        errors.append("ORIGINAL_PASSAGE_COMPOSITE_KEY_NOT_UNIQUE_OR_MISSING")
        passage = matches[0] if matches else None
    else:
        passage = matches[0]
    if passage:
        compact = re.sub(r"\s+", "", passage["text"])
        if q.get("original_passage_sha256") != passage["text_sha256"]:
            errors.append("ORIGINAL_PASSAGE_RAW_SHA_MISMATCH")
        if q.get("original_passage_compact_sha256") != _sha_text(compact):
            errors.append("ORIGINAL_PASSAGE_COMPACT_SHA_MISMATCH")
        if q.get("original_locator") != passage["locator"]:
            errors.append("ORIGINAL_LOCATOR_MISMATCH")
        if actual != compact:
            errors.append("DERIVED_QUOTE_NOT_EQUAL_COMPACT_ORIGINAL")
        if q.get("anchor_text") != cw.get("anchor_text"):
            errors.append("ANCHOR_TEXT_MISMATCH")
        if q.get("normalization") != cw.get("normalization"):
            errors.append("QUOTE_NORMALIZATION_MISMATCH")
        quote_meta = {k: v for k, v in q.items() if k not in ("quote_text", "quote_sha256", "source_sha256")}
        if canonical_sha(quote_meta) != cw.get("quote_meta_sha256"):
            errors.append("QUOTE_META_BINDING_MISMATCH")
    else:
        errors.append("ORIGINAL_PASSAGE_MISSING")
    if q.get("quote_sha256") != cw.get("quote_sha256"):
        errors.append("QUOTE_SHA_NOT_FROZEN_CROSSWALK")
    return (not errors), errors, {"locator": q.get("locator"), "quote_sha256": q.get("quote_sha256")}


def _consumer_check(item: dict, cw: dict, errors: list[str]) -> tuple[bool, dict]:
    c = item.get("consumer") or {}
    if canonical_sha(c) != cw.get("consumer_meta_sha256"):
        errors.append("CONSUMER_META_BINDING_MISMATCH")
    if c.get("adapter_boundary") != "local_house_candidate_only_no_track1_write":
        errors.append("CONSUMER_ADAPTER_BOUNDARY_REJECT")
    if c.get("component_slot") != "HOUSE_ADDITIVE_CONSUMER":
        errors.append("CONSUMER_COMPONENT_SLOT_REJECT")
    if c.get("part_name") != "consumers":
        errors.append("CONSUMER_PART_NAME_REJECT")
    if c.get("component_version") != "E12-TRACK2-HOUSE-SCAFFOLD/1.0.0":
        errors.append("CONSUMER_COMPONENT_VERSION_REJECT")
    if c.get("consumer_id") != c.get("symbol") or c.get("capability") != cw.get("mechanism"):
        errors.append("CONSUMER_ID_OR_CAPABILITY_REJECT")
    path = (ROOM / str(c.get("path", ""))).resolve()
    if path != (ROOM / "skeleton" / "consumers.py").resolve():
        errors.append("CONSUMER_PATH_INVALID")
        return False, {}
    if not path.is_file():
        errors.append("CONSUMER_PATH_MISSING")
        return False, {}
    if c.get("component_pin_sha256") != _sha_file(path):
        errors.append("CONSUMER_COMPONENT_PIN_MISMATCH")
    sym = str(c.get("symbol", ""))
    src = path.read_text(encoding="utf-8")
    if not re.search(rf"^def\s+{re.escape(sym)}\s*\(", src, flags=re.MULTILINE):
        errors.append("CONSUMER_SYMBOL_MISSING")
        return False, {}
    mod, _ = _load_consumers()
    if not hasattr(mod, sym):
        errors.append("CONSUMER_ATTR_MISSING")
        return False, {}
    caps = getattr(mod, "CONSUMER_CAPABILITIES", {})
    if item["decoded_mechanism"]["mechanism_id"] not in caps.get(sym, []):
        errors.append("CONSUMER_CAPABILITY_MISMATCH")
    if c.get("interface") != f"skeleton.consumers.{sym}":
        errors.append("CONSUMER_INTERFACE_MISMATCH")
    try:
        res = getattr(mod, sym)(_probe_item(item))
    except Exception as exc:  # noqa: BLE001
        errors.append(f"CONSUMER_EXCEPTION:{type(exc).__name__}")
        return False, {}
    ok = bool(res.get("ok")) and res.get("authority_granted") is False and res.get("release_eligible") is False
    if not ok:
        errors.append("CONSUMER_CALL_REJECT")
    return ok, res


def execute_falsifier(item: dict, cond: dict, cw: dict, passages: dict) -> dict:
    ctype = cond.get("check_type")
    if ctype not in KNOWN_CHECK_TYPES:
        return {"ok": False, "code": "UNKNOWN_FALSIFIER_CHECK_TYPE", "check_type": ctype}
    params = cond.get("params") or {}
    if ctype == "EXACT_SPAN_MATCH":
        ok, errs, det = verify_quote(item, cw, passages)
        return {"ok": ok, "code": "SPAN_EXACT_OK" if ok else "SPAN_REJECT", "errors": errs, "detail": det}
    if ctype == "ENTAILMENT_FRAGMENTS_IN_QUOTE":
        q = item["quote"]["quote_text"]
        frags = params.get("fragments", [])
        ok = len(frags) >= 2 and all(isinstance(f, str) and len(f) >= 4 and f in q for f in frags)
        return {"ok": ok, "code": "FRAGMENTS_PRESENT" if ok else "FRAGMENT_NOT_IN_QUOTE", "fragments": len(frags)}
    if ctype == "ENTAILMENT_TERMS_IN_QUOTE":
        q = item["quote"]["quote_text"].lower()
        terms = params.get("terms", [])
        missing = [t for t in terms if not isinstance(t, str) or t.lower() not in q]
        ok = len(terms) >= 2 and not missing
        return {"ok": ok, "code": "TERMS_PRESENT" if ok else "TERMS_MISSING", "missing": missing}
    if ctype == "MECHANISM_COMPATIBLE_WITH_QUOTE":
        mid = item["decoded_mechanism"]["mechanism_id"]
        ok = mid == cw["mechanism"] and mid == params.get("mechanism_id")
        return {"ok": ok, "code": "MECHANISM_MATCH" if ok else "MECHANISM_MISMATCH", "mechanism_id": mid}
    if ctype == "NORMATIVE_BOUNDARY_PRESENT":
        dm = item["decoded_mechanism"]
        ok = (
            dm.get("engineering_weight") == 0
            and dm.get("philosophy_religion_authority_weight") == 0
            and dm.get("candidate_only") is True
            and dm.get("not_engineering_norm") is True
        )
        return {"ok": ok, "code": "NORMATIVE_BOUNDARY_OK" if ok else "NORMATIVE_BOUNDARY_REJECT"}
    if ctype == "FAILURE_MODE_GROUNDED":
        fms = item.get("failure_modes", [])
        q = item["quote"]["quote_text"]
        ok = isinstance(fms, list) and len(fms) >= 2 and all(isinstance(x, str) and x.strip() for x in fms)
        grounded = any(any(f in fm for f in cw.get("fragments", [])) for fm in fms)
        return {"ok": bool(ok and grounded), "code": "FAILURE_MODES_GROUNDED" if ok and grounded else "FAILURE_MODES_UNGROUNDED", "count": len(fms)}
    if ctype == "CONSUMER_CAPABILITY":
        errs: list[str] = []
        _consumer_check(item, cw, errs)
        return {"ok": not errs, "code": "CONSUMER_CAPABILITY_OK" if not errs else "CONSUMER_CAPABILITY_REJECT", "errors": errs}
    if ctype == "CONSUMER_INVOCATION":
        errs = []
        ok, res = _consumer_check(item, cw, errs)
        return {"ok": ok and not errs, "code": str(res.get("code", "CONSUMER_CALL_REJECT")), "errors": errs}
    if ctype == "CLAUSE_REFS_RESOLVE":
        known = load_clause_ids()
        refs = item.get("clause_refs", [])
        missing = [r for r in refs if r not in known]
        ok = bool(refs) and not missing and refs == cw.get("clause_refs")
        return {"ok": ok, "code": "CLAUSES_RESOLVE" if ok else "CLAUSE_MISMATCH_OR_MISSING", "missing": missing}
    if ctype == "CEILING_CHECK":
        ok = (
            item.get("claim_ceiling") == CLAIM_CEILING
            and item.get("declared_claim_ceiling") == DECLARED_CEILING
            and item.get("owner_acceptance") == OWNER_ACCEPTANCE
            and item.get("dual_promotion_allowed") is False
            and item.get("authority_granted") is False
            and item.get("release_eligible") is False
        )
        return {"ok": ok, "code": "CEILING_OK" if ok else "CEILING_REJECT"}
    return {"ok": False, "code": "UNKNOWN_FALSIFIER_CHECK_TYPE"}


def evaluate_item(item: dict) -> dict:
    checks: list[dict] = []
    codes: list[str] = []

    def add(name: str, ok: bool, code: str, detail: Any = None) -> None:
        checks.append({"name": name, "ok": bool(ok), "code": code, "detail": detail})
        if not ok:
            codes.append(code)

    cw_all = load_crosswalk()
    passages = load_passages()
    cid = item.get("candidate_id")
    cw = cw_all.get(cid)
    if not cw:
        return {"verdict": "REJECT", "core_verdict": "REJECT", "final_verdict": "REJECT", "codes": ["CANDIDATE_NOT_IN_CROSSWALK"], "checks": checks, "gate_version": GATE_VERSION}

    missing = [k for k in REQUIRED_TOP if k not in item or item.get(k) in (None, "", [])]
    add("schema_required_fields", not missing, "SCHEMA_OK" if not missing else "SCHEMA_MISSING_FIELDS", {"missing": missing})
    if missing:
        return {"verdict": "REJECT", "core_verdict": "REJECT", "final_verdict": "REJECT", "codes": codes, "checks": checks, "gate_version": GATE_VERSION}

    # Crosswalk binding
    profile_ok = (
        item.get("profile_id") == cw["profile_id"]
        and item.get("profile_id") in PROFILE_IDS
        and item.get("cell_id") == cw["cell_id"]
        and item.get("profile_name") == cw["profile_name"]
    )
    add("profile_crosswalk", profile_ok, "PROFILE_OK" if profile_ok else "PROFILE_MISMATCH")
    mechanism_ok = (
        item.get("mechanism") == cw["mechanism"]
        and item["decoded_mechanism"].get("mechanism_id") == cw["mechanism"]
        and item["decoded_mechanism"].get("skeleton_id") == cw["skeleton_id"]
    )
    add("mechanism_crosswalk", mechanism_ok, "MECHANISM_OK" if mechanism_ok else "MECHANISM_CROSSWALK_MISMATCH")
    decoded_meta = {
        k: item["decoded_mechanism"].get(k)
        for k in (
            "mechanism_id", "mechanism_title", "model_version", "decode_method",
            "engineering_weight", "philosophy_religion_authority_weight",
            "candidate_only", "not_engineering_norm", "skeleton_id",
            "routing_basis", "scope_caveat", "clause_alignment",
        )
    }
    add("decoded_metadata_binding", canonical_sha(decoded_meta) == cw.get("decoded_metadata_sha256"), "DECODED_METADATA_OK" if canonical_sha(decoded_meta) == cw.get("decoded_metadata_sha256") else "DECODED_METADATA_MISMATCH")
    sp = item.get("source_primary") or {}
    sp_ok = (
        canonical_sha(sp) == cw.get("source_primary_sha256")
        and sp.get("passage_id") == item["quote"].get("passage_id")
        and sp.get("passage_key") == item["quote"].get("passage_key")
        and sp.get("locator") == item["quote"].get("original_locator")
        and sp.get("original_passage_sha256") == item["quote"].get("original_passage_sha256")
        and sp.get("original_passage_compact_sha256") == item["quote"].get("original_passage_compact_sha256")
        and sp.get("cell_id") == item.get("cell_id")
        and sp.get("license_level") == cw.get("license_level")
        and sp.get("note") == cw.get("source_note")
    )
    add("source_primary_binding", sp_ok, "SOURCE_PRIMARY_OK" if sp_ok else "SOURCE_PRIMARY_MISMATCH")

    # Quote / span / original passage
    q_ok, q_errs, q_detail = verify_quote(item, cw, passages)
    add("quote_span_and_original_passage", q_ok, "SPAN_EXACT_OK" if q_ok else "SPAN_REJECT", {"errors": q_errs, "detail": q_detail})

    # Grammar grounding
    dm = item["decoded_mechanism"]
    q = item["quote"]["quote_text"]
    frags = dm.get("quote_evidence_fragments", [])
    terms = dm.get("quote_evidence_terms", [])
    add("entailment_fragments_exact", len(frags) >= 2 and all(f in q for f in frags), "ENTAILMENT_FRAGMENTS_OK" if len(frags) >= 2 and all(f in q for f in frags) else "ENTAILMENT_FRAGMENTS_REJECT", {"fragments": len(frags)})
    add("entailment_terms_exact", len(terms) >= 2 and all(t in q for t in terms), "ENTAILMENT_TERMS_OK" if len(terms) >= 2 and all(t in q for t in terms) else "ENTAILMENT_TERMS_REJECT", {"terms": terms})
    add("expected_fragments_match", frags == cw["fragments"], "EXPECTED_FRAGMENTS_OK" if frags == cw["fragments"] else "EXPECTED_FRAGMENTS_MISMATCH")
    add("expected_terms_match", terms == cw["terms"], "EXPECTED_TERMS_OK" if terms == cw["terms"] else "EXPECTED_TERMS_MISMATCH")

    # Decoded text anti-template grounding and unique skeleton
    rule = dm.get("decoded_rule", "")
    inv = dm.get("invariant", "")
    bnd = dm.get("boundary_statement", "")
    rule_hits = sum(1 for f in frags if len(f) >= 6 and f in rule)
    inv_hits = sum(1 for f in frags if len(f) >= 6 and f in inv)
    bnd_hits = sum(1 for f in frags if len(f) >= 6 and f in bnd)
    banned = [b for b in BANNED_V2_MARKERS if b in "\n".join([rule, inv, bnd])]
    add("decoded_rule_grounded", rule_hits >= 2 and inv_hits >= 1 and bnd_hits >= 1, "DECODED_RULE_GROUNDED" if rule_hits >= 2 and inv_hits >= 1 and bnd_hits >= 1 else "DECODED_RULE_UNGROUNDED", {"rule_hits": rule_hits, "inv_hits": inv_hits, "bnd_hits": bnd_hits})
    add("anti_template_shell", not banned and dm.get("model_version") == DECODER_VERSION, "ANTI_TEMPLATE_GROUNDED" if not banned and dm.get("model_version") == DECODER_VERSION else "ANTI_TEMPLATE_REJECT", {"banned": banned})
    add("normative_boundary", dm.get("engineering_weight") == 0 and dm.get("philosophy_religion_authority_weight") == 0 and dm.get("candidate_only") is True and dm.get("not_engineering_norm") is True, "NORMATIVE_BOUNDARY_OK" if dm.get("engineering_weight") == 0 and dm.get("philosophy_religion_authority_weight") == 0 and dm.get("candidate_only") is True and dm.get("not_engineering_norm") is True else "NORMATIVE_BOUNDARY_REJECT")
    add("failure_modes_grounded", isinstance(item.get("failure_modes"), list) and len(item["failure_modes"]) >= 2 and any(any(f in fm for f in frags) for fm in item["failure_modes"]), "FAILURE_MODES_OK" if isinstance(item.get("failure_modes"), list) and len(item["failure_modes"]) >= 2 and any(any(f in fm for f in frags) for fm in item["failure_modes"]) else "FAILURE_MODES_REJECT")

    # Ticket57 mandatory five-column semantic mapping (quote locator / mechanism /
    # consumer / failure / falsifiability). This checks mapping completeness, not
    # semantic quality of the source text; skeleton diversity must never be used
    # as a proxy for semantic quality.
    sm = item.get("semantic_mapping") or {}
    five_errs: list[str] = []
    if sm.get("quote_locator") != item["quote"].get("locator") or sm.get("original_locator") != item["quote"].get("original_locator"):
        five_errs.append("QUOTE_LOCATOR_MISMATCH")
    if sm.get("mechanism_id") != item["decoded_mechanism"].get("mechanism_id") or sm.get("mechanism_title") != item["decoded_mechanism"].get("mechanism_title") or sm.get("mechanism_id") != item.get("mechanism"):
        five_errs.append("MECHANISM_MAPPING_MISMATCH")
    if sm.get("consumer_interface") != item["consumer"].get("interface") or sm.get("consumer_symbol") != item["consumer"].get("symbol"):
        five_errs.append("CONSUMER_MAPPING_MISMATCH")
    if sm.get("failure_modes_count") != len(item.get("failure_modes", [])) or len(item.get("failure_modes", [])) < 2:
        five_errs.append("FAILURE_MAPPING_MISMATCH")
    if sm.get("falsifiable_condition_count") != len(item.get("falsifiable_conditions", [])) or set(sm.get("check_types", [])) != KNOWN_CHECK_TYPES:
        five_errs.append("FALSIFIABILITY_MAPPING_MISMATCH")
    if sm.get("mapping_status") != "CANDIDATE_MAPPING_COMPLETE_NOT_SEMANTIC_QUALITY_PROOF":
        five_errs.append("MAPPING_STATUS_NOT_HONEST")
    add("five_column_semantic_mapping", not five_errs, "FIVE_COLUMN_MAPPING_OK" if not five_errs else "FIVE_COLUMN_MAPPING_REJECT", {"errors": five_errs})

    # KAF loser-term ban
    joined = "\n".join([q, rule, inv, bnd, " ".join(item.get("failure_modes", []))])
    losers = find_loser_terms_in_text(joined)
    add("kaf_loser_term_absent", not losers, "NO_LOSER_TERM" if not losers else "KAF_LOSER_TERM_REJECT", {"hits": losers[:5]})

    # Consumer binding & invocation
    c_errs: list[str] = []
    c_ok, c_res = _consumer_check(item, cw, c_errs)
    add("consumer_real_and_capability", not c_errs, "CONSUMER_CAPABILITY_OK" if not c_errs else "CONSUMER_CAPABILITY_REJECT", {"errors": c_errs})
    add("consumer_invocation", c_ok and not c_errs, "CONSUMER_CALL_OK" if c_ok and not c_errs else "CONSUMER_CALL_REJECT", {"result": c_res})

    # Falsifiers present + execute + sensitive
    conds = item.get("falsifiable_conditions", [])
    ctypes = {c.get("check_type") for c in conds}
    add("falsifiers_complete", KNOWN_CHECK_TYPES <= ctypes and len(conds) >= 10, "FALSIFIERS_PRESENT" if KNOWN_CHECK_TYPES <= ctypes and len(conds) >= 10 else "FALSIFIERS_INCOMPLETE", {"count": len(conds)})
    fres = []
    for c in conds:
        fres.append(execute_falsifier(item, c, cw, passages))
    add("falsifiers_execute_pass", all(r.get("ok") for r in fres), "FALSIFIERS_EXECUTE_OK" if all(r.get("ok") for r in fres) else "FALSIFIERS_EXECUTE_REJECT", {"results": fres})
    sensitive = all(isinstance(c.get("fails_on"), list) and len(c.get("fails_on", [])) > 0 for c in conds)
    fail_classes = {x for c in conds for x in c.get("fails_on", [])}
    sensitive = sensitive and {"QUOTE_MUTATION", "MECHANISM_SWAP", "CONSUMER_MUTATION", "FALSIFIER_MUTATION", "CEILING_MUTATION"} <= fail_classes
    add("falsifiers_mutation_sensitive", sensitive, "FALSIFIERS_SENSITIVE" if sensitive else "FALSIFIERS_NOT_SENSITIVE")

    # Clauses
    known_clauses = load_clause_ids()
    crefs = item.get("clause_refs", [])
    cok = bool(crefs) and all(r in known_clauses for r in crefs) and crefs == cw["clause_refs"]
    add("clause_refs_resolve_exact", cok, "CLAUSES_OK" if cok else "CLAUSE_REFS_REJECT", {"count": len(crefs)})

    # Track3 baseline + concept alignment
    tb = verify_baseline_v11()
    ca = item.get("concept_alignment") or {}
    recomputed = align_concepts("\n".join([q, dm.get("mechanism_title", ""), rule]))
    ca_ok = (
        tb.get("ok") is True
        and ca.get("baseline_version") == "baseline-v1.1"
        and ca.get("pack_digest") == TRACK3_V11_PACK_DIGEST
        and ca.get("concept_ids") == recomputed.get("concept_ids")
        and ca.get("subject_digest") == subject_digest(cid, item["quote"]["quote_sha256"], ca.get("concept_ids", []))
    )
    add("track3_baseline_and_concept_alignment", ca_ok, "TRACK3_BINDING_OK" if ca_ok else "TRACK3_BINDING_REJECT", {"baseline_ok": tb.get("ok")})
    ref = (item.get("sunf_hmgf_binding") or {}).get("baseline_v1_1_ref") or {}
    ref_ok = (
        ref.get("baseline_version") == "baseline-v1.1"
        and ref.get("pack_digest") == TRACK3_V11_PACK_DIGEST
        and ref.get("manifest_sha256") == TRACK3_V11_MANIFEST_SHA
        and ref.get("reference_only") is True
        and ref.get("must_not_be_mixed_into_kaf_body") is True
        and ref.get("provenance_only_172411_forbidden_as_spec") is True
    )
    add("track3_v11_ref", ref_ok, "TRACK3_V11_REF_OK" if ref_ok else "TRACK3_V11_REF_TAMPER")
    cb = item.get("cross_book_binding") or {}
    cb_ok = cb.get("profile_cell") == cw["profile_id"] and cb.get("profile_cell_quote_sha256") == cw["profile_cell_quote_sha256"]
    add("cross_book_binding", cb_ok, "CROSS_BOOK_OK" if cb_ok else "CROSS_BOOK_BREAK")

    # Governance boundaries
    sb = (item.get("sunf_hmgf_binding") or {}).get("boundary_assertions") or {}
    sb_ok = sb.get("authority_granted") is False and sb.get("runtime_effect_granted") is False and sb.get("creates_second_runtime") is False and sb.get("external_publication") is False and sb.get("claim_ceiling") == CLAIM_CEILING
    add("sunf_boundary", sb_ok, "SUNF_BOUNDARY_OK" if sb_ok else "SUNF_BOUNDARY_BREAK")
    hc = (item.get("sunf_hmgf_binding") or {}).get("handoff_contract") or {}
    hc_ok = (
        hc.get("ontology_version") == "GEN2_ONTOLOGY_V3"
        and hc.get("ttl_seconds") == 86400
        and hc.get("mapped_types") == ["E12_DECODE_CANDIDATE", "E12_SPAN_RECEIPT", "E12_SEMANTIC_GATE_RECEIPT"]
        and hc.get("authority_granted") is False
        and hc.get("track2_does_not_run_shadow") is True
    )
    add("handoff_contract_boundary", hc_ok, "HANDOFF_CONTRACT_OK" if hc_ok else "HANDOFF_CONTRACT_BREAK")
    ext = item.get("extends_supply_v3") or {}
    ext_ok = (
        ext.get("manifest_path") == "track2-closure-2026-12-29/supply-v3/SUPPLY-MANIFEST.json"
        and ext.get("manifest_sha256") == "92db40b087a211d2bd62c2fd205212c8785fd89461c58aa0290e7f739d81ed53"
        and ext.get("v3_modified") is False
        and ext.get("additive_only") is True
    )
    add("extends_v3_immutable", ext_ok, "EXTENDS_V3_OK" if ext_ok else "EXTENDS_V3_MODIFIED_REJECT")
    prior_ext = item.get("extends_prior_additive") or {}
    prior_ext_ok = (
        prior_ext.get("batch_id") == "ADD4-CORPUS-12"
        and prior_ext.get("manifest_sha256") == "b0df618e8316b9f7a28bee1b5d6f80c83e0ba3c774ad8f13f7c3e8a609374834"
        and prior_ext.get("prior_additive_modified") is False
        and prior_ext.get("additive_only") is True
    )
    add("extends_prior_additive_immutable", prior_ext_ok, "EXTENDS_PRIOR_ADDITIVE_OK" if prior_ext_ok else "EXTENDS_PRIOR_ADDITIVE_MODIFIED_REJECT")
    vf = item.get("value_field_guard") or {}
    vf_ok = True
    if vf.get("applicable"):
        vf_ok = vf.get("utility_override_forbidden") is True and vf.get("authority_backing_forbidden") is True and vf.get("dynamics_crosswalk_checked") is True and vf.get("gate_fail_on_absence") is True and vf.get("philosophy_religion_authority_weight") == 0 and bool(vf.get("deduction_rules"))
    else:
        vf_ok = vf.get("philosophy_religion_authority_weight") == 0
    add("value_field_guard", vf_ok, "VALUE_FIELD_OK" if vf_ok else "VALUE_FIELD_BREAK")
    ceiling_ok = item.get("claim_ceiling") == CLAIM_CEILING and item.get("declared_claim_ceiling") == DECLARED_CEILING and item.get("owner_acceptance") == OWNER_ACCEPTANCE and item.get("dual_promotion_allowed") is False and item.get("authority_granted") is False and item.get("release_eligible") is False
    add("claim_ceiling", ceiling_ok, "CEILING_OK" if ceiling_ok else "CEILING_REJECT")

    final = "FINAL_PASS" if not codes else "REJECT"
    axes = {
        "book_self_consistent": {"status": "PASS" if q_ok and rule_hits >= 2 and not losers else "FAIL"},
        "e12_cross_book": {"status": "PASS" if cb_ok and cw["profile_id"] in PROFILE_IDS else "FAIL"},
        "sunf_hmgf_overlap": {"status": "PASS" if ref_ok and sb_ok and hc_ok else "FAIL"},
        "all_pass": bool(q_ok and cb_ok and ref_ok and sb_ok and hc_ok and ext_ok),
    }
    return {
        "schema_version": 1,
        "kind": "E12_TRACK2_HOUSE_ADDITIVE_GATE_RESULT",
        "gate_version": GATE_VERSION,
        "candidate_id": cid,
        "supply_id": item.get("supply_id"),
        "verdict": final,
        "core_verdict": "PASS" if final == "FINAL_PASS" else "REJECT",
        "final_verdict": final,
        "codes": codes,
        "checks": checks,
        "overlap_axes": axes,
        "plus1": {
            "status": "PASS_LOCAL_DETERMINISTIC_RULE_ACCEPTOR" if final == "FINAL_PASS" else "FAIL",
            "independent_acceptance": {"independent": False, "role": "LOCAL_DETERMINISTIC_RULE_ACCEPTOR", "completion_authority": False},
        },
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": DECLARED_CEILING,
        "authority_granted": False,
        "release_eligible": False,
        "dual_promotion_allowed": False,
    }
