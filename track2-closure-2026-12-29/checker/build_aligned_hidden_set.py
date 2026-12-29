#!/usr/bin/env python3
"""Build and self-audit the schema-aligned hidden set for track2-closure-2026-12-29.

The script is intentionally deterministic and stdlib-only apart from the local
scaffold modules it validates against. It reads the prior hidden set as a
read-only input, preserves all 30 case identities / verdict labels / failure
classes, and writes only the five allowed checker artifacts:

  HIDDEN-SET-ALIGNED.json
  HIDDEN-SET-ALIGNED-SEAL.json
  HIDDEN-SET-ALIGNMENT-SELF-AUDIT.json
  HIDDEN-SET-ALIGNMENT-REPORT.md
  (plus this script itself, authored separately)

The aligned item objects follow the current scaffold v3 supply schema and the
live Semantic GATE v3 vocabulary. The seal is written before the validation
gate pass, so `sealed_before_gate_run=true` is literally true for the final run.

No expected verdict / failure class / answer label is placed inside an item;
those live only in the outer case wrapper and checker audit artifacts.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
SESSION_DIR = HERE.parent
BP_ROOT = SESSION_DIR.parent
E12_ROOT = BP_ROOT.parent
WORKSPACE_ROOT = E12_ROOT
SOURCE_ROOT = WORKSPACE_ROOT / "source"

if str(SESSION_DIR) not in sys.path:
    sys.path.insert(0, str(SESSION_DIR))

import scaffold.span_semantics as span_semantics  # noqa: E402
from scaffold.common import (  # noqa: E402
    CLAIM_CEILING,
    OWNER_ACCEPTANCE,
    SUPPLY_CEILING,
    canonical_json,
    sha256_file,
    sha256_text,
)
from scaffold.overlap_axes import (  # noqa: E402
    E12_CROSS_BOOK_NOTES,
    SUNF_OVERLAP_MAP,
    clause_index,
)
from scaffold.semantic_decoder import (  # noqa: E402
    DECODER_VERSION,
    MECHANISM_MODELS,
    NORMATIVE_TOKENS,
    PROFILES,
    build_consumer_input_projection,
    term_present,
)
from scaffold.semantic_gate import (  # noqa: E402
    GATE_VERSION,
    KNOWN_CHECK_TYPES,
    gate_item,
)

PRIOR_HIDDEN = SESSION_DIR / "archive" / "prior-hidden" / "HIDDEN-SET.json"
PRIOR_SEAL = SESSION_DIR / "archive" / "prior-hidden" / "HIDDEN-SET-SEAL.json"
PRIOR_EVAL = SESSION_DIR / "archive" / "prior-hidden" / "eval_hidden_set.py"
PRIOR_COVERAGE = (
    BP_ROOT
    / "track2-e12-decode-2026-12-28"
    / "decoded-ambp"
    / "BATCH-01_11PLUS1_COVERAGE.json"
)
CLAUSE_LIBRARY = (
    BP_ROOT
    / "track2-e12-decode-2026-12-28"
    / "clause-library"
    / "CLAUSE_LIBRARY.json"
)
CURRENT_SOURCE_PIN = SESSION_DIR / "preflight" / "SOURCE-PIN.json"
FALLBACK_SOURCE_PIN = (
    BP_ROOT / "track2-full-2026-12-28" / "preflight" / "SOURCE-PIN.json"
)

OUT_SET = HERE / "HIDDEN-SET-ALIGNED.json"
OUT_SEAL = HERE / "HIDDEN-SET-ALIGNED-SEAL.json"
OUT_AUDIT = HERE / "HIDDEN-SET-ALIGNMENT-SELF-AUDIT.json"
OUT_REPORT = HERE / "HIDDEN-SET-ALIGNMENT-REPORT.md"
BUILDER = HERE / "build_aligned_hidden_set.py"
ALLOWED_OUTPUTS = {OUT_SET.name, OUT_SEAL.name, OUT_AUDIT.name, OUT_REPORT.name}

SUPPLY_FORMAT_VERSION = "E12-TRACK2-SEMANTIC-SUPPLY/3.0.0"
MODEL_VERSION = DECODER_VERSION
SCAFFOLD_COMPONENT_VERSION = "E12-TRACK2-SCAFFOLD/3.0.0"

DECODED_REQUIRED = [
    "mechanism_id",
    "mechanism_title",
    "title",
    "normative_mode",
    "decoded_rule",
    "invariant",
    "boundary_statement",
    "preconditions",
    "postconditions",
    "forbidden_inferences",
    "failure_modes",
    "profile_application",
    "quote_evidence_fragments",
    "quote_evidence_terms",
    "clause_alignment",
    "model_version",
]

CONSUMER_REQUIRED = [
    "module",
    "path",
    "symbol",
    "part_name",
    "interface",
    "component_version",
    "component_pin_sha256",
]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def to_json_text(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def write_allowed(path: Path, text: str) -> None:
    resolved = path.resolve()
    if resolved.parent != HERE.resolve():
        raise RuntimeError(f"OUTPUT_OUTSIDE_CHECKER:{resolved}")
    if resolved.name not in ALLOWED_OUTPUTS:
        raise RuntimeError(f"OUTPUT_NOT_ALLOWED:{resolved.name}")
    path.write_text(text, encoding="utf-8", newline="\n")


def read_source_lines(source_file: str) -> list[str]:
    if not source_file.startswith("source/"):
        raise ValueError(f"SOURCE_PATH_NOT_UNDER_SOURCE:{source_file}")
    path = (WORKSPACE_ROOT / source_file).resolve()
    if not path.is_file():
        raise FileNotFoundError(path)
    return path.read_text(encoding="utf-8-sig").splitlines()


def source_sha(source_file: str) -> str:
    return sha256_file((WORKSPACE_ROOT / source_file).resolve())


def line_text(source_file: str, line: int) -> str:
    lines = read_source_lines(source_file)
    if not (1 <= line <= len(lines)):
        raise IndexError(f"LINE_OUT_OF_RANGE:{source_file}:{line}")
    return lines[line - 1]


def span_text(source_file: str, start: int, end: int) -> str:
    lines = read_source_lines(source_file)
    if not (1 <= start <= end <= len(lines)):
        raise IndexError(f"SPAN_OUT_OF_RANGE:{source_file}:{start}-{end}")
    return "\n".join(lines[start - 1 : end])


def compute_modes(quote: str) -> list[str]:
    modes: list[str] = []
    for mode, tokens in NORMATIVE_TOKENS.items():
        if any(tok in quote for tok in tokens):
            modes.append(mode)
    return modes or ["DECLARATIVE"]


def is_substring_fragment(value: str, quote: str) -> bool:
    return isinstance(value, str) and len(value) >= 4 and value in quote


def default_fragments(quote: str, terms: list[str]) -> list[str]:
    candidates: list[str] = []
    for raw in re.split(r"(?<=[；;。])|\s*\|\s*|\n", quote):
        seg = raw.strip()
        if (
            len(seg) >= 4
            and seg in quote
            and seg not in candidates
        ):
            candidates.append(seg)
    if not candidates:
        for raw in re.split(r"[，、：:]", quote):
            seg = raw.strip()
            if len(seg) >= 4 and seg in quote and seg not in candidates:
                candidates.append(seg)
    long_candidates = [seg for seg in candidates if len(seg) >= 6]
    preferred_long = [
        seg
        for seg in long_candidates
        if any(term_present(t, seg) or t in seg for t in terms)
    ]
    rest_long = [seg for seg in long_candidates if seg not in preferred_long]
    preferred_short = [
        seg
        for seg in candidates
        if len(seg) < 6
        if any(term_present(t, seg) or t in seg for t in terms)
    ]
    rest_short = [
        seg for seg in candidates if len(seg) < 6 and seg not in preferred_short
    ]
    ordered = preferred_long + rest_long + preferred_short + rest_short
    if not ordered:
        ordered = [quote if quote.strip() else quote]
    if len(ordered) < 2 and len(quote) >= 8:
        prefix = quote[: min(80, len(quote))].strip()
        if len(prefix) >= 4 and prefix in quote and prefix not in ordered:
            ordered.append(prefix)
    return ordered[:4]


def ensure_two_long_fragments(quote: str, fragments: list[str]) -> list[str]:
    """Guarantee two verbatim fragments of >=6 chars when possible."""
    out = [f for f in fragments if isinstance(f, str) and f in quote]
    long_count = sum(1 for f in out if len(f) >= 6)
    if long_count >= 2:
        return out
    extra = default_fragments(quote, [])
    for seg in extra:
        if len(seg) >= 6 and seg in quote and seg not in out:
            out.append(seg)
            long_count += 1
        if long_count >= 2:
            break
    if long_count < 2 and len(quote) >= 12:
        for n in (min(len(quote), 48), min(len(quote), 24)):
            seg = quote[:n].strip()
            if len(seg) >= 6 and seg in quote and seg not in out:
                out.append(seg)
                long_count += 1
            if long_count >= 2:
                break
    return out[:4]


def matched_model_terms(mechanism_id: str, quote: str) -> list[str]:
    model = MECHANISM_MODELS[mechanism_id]
    terms: list[str] = []
    for term in model.get("falsifier_terms", []):
        if isinstance(term, str) and term and term_present(term, quote):
            terms.append(term)
    return terms


def profile_info(profile_id: str, coverage_cells: dict[str, dict[str, Any]]) -> dict[str, str]:
    if profile_id in PROFILES:
        return dict(PROFILES[profile_id])
    cell = coverage_cells.get(profile_id, {})
    return {
        "name": str(cell.get("source_name_and_version", profile_id)),
        "routing_basis": "typed deferral route cell; no verified supply generation",
        "scope": "profile is outside the eight verified route cells and remains fail-closed",
    }


def build_clause_alignment(
    mechanism_id: str,
    fragments: list[str],
    coverage_cells: dict[str, dict[str, Any]],
    idx: dict[str, dict[str, Any]],
) -> tuple[list[str], list[dict[str, Any]]]:
    model = MECHANISM_MODELS[mechanism_id]
    clause_ids = [c for c in model.get("clause_ids", []) if c in idx]
    if len(clause_ids) < 2:
        clause_ids = sorted(idx.keys())[:2]
    clause_ids = clause_ids[:4]
    align_seed = fragments[0] if fragments else ""
    alignment = []
    for cid in clause_ids:
        title = str(idx.get(cid, {}).get("title", ""))
        alignment.append(
            {
                "clause_id": cid,
                "clause_title": title,
                "alignment": (
                    f"條款 {cid} 對齊「{model['title']}」："
                    f"原文證據「{align_seed[:110]}」支撐本候選的規則解讀。"
                ),
            }
        )
    return clause_ids, alignment


def build_consumer(
    mechanism_id: str,
    *,
    module_override: str | None = None,
    path_override: str | None = None,
    symbol_override: str | None = None,
) -> dict[str, Any]:
    model = MECHANISM_MODELS[mechanism_id]
    module = module_override or model["consumer"]["module"]
    path_rel = path_override or model["consumer"]["path"]
    symbol = symbol_override or model["consumer"]["symbol"]
    path_abs = (SESSION_DIR / path_rel).resolve()
    if path_abs.is_file():
        pin = sha256_file(path_abs)
    else:
        pin = sha256_text(f"INTENTIONALLY_MISSING_CONSUMER::{path_rel}::{symbol}")
    consumer = {
        "module": module,
        "path": path_rel,
        "symbol": symbol,
        "consumer_id": symbol,
        "capability": mechanism_id,
        "adapter_boundary": "local_scaffold_only_no_track1_write",
        "component_slot": (
            "SCAFFOLD_POLICY_KERNEL"
            if module.endswith("profile_policy_kernel")
            else "SCAFFOLD_INTERFACE"
        ),
        "part_name": Path(path_rel).stem,
        "interface": f"{module}.{symbol}",
        "component_version": SCAFFOLD_COMPONENT_VERSION,
        "component_pin_sha256": pin,
    }
    return consumer


def build_cross_book_binding(
    profile_id: str,
    mechanism_id: str,
    coverage_cells: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    cell = coverage_cells.get(profile_id, {})
    return {
        "profile_cell": profile_id,
        "profile_cell_status": cell.get("cell_status"),
        "profile_cell_quote_sha256": cell.get("quote_sha256"),
        "profile_cell_source_line": cell.get("source_line"),
        "e12_products": [
            "E12_CRE_DECODE_IR",
            "E12_KAF_TYPED_CANDIDATE",
            "E12_AMBP_CONTINUATION",
        ],
        "cross_book_note": E12_CROSS_BOOK_NOTES.get(
            mechanism_id, f"{mechanism_id} candidate remains local DESIGN_ONLY"
        ),
    }


def build_sunf_binding(
    mechanism_id: str,
    idx: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    model = MECHANISM_MODELS[mechanism_id]
    ids = [x for x in SUNF_OVERLAP_MAP.get(mechanism_id, []) if x in idx]
    return {
        "sunf_requirement_ids": ids,
        "overlap_reasons": {
            x: f"{model['title']} → {str(idx[x].get('title', ''))[:160]}" for x in ids
        },
        "boundary_assertions": {
            "authority_granted": False,
            "runtime_effect_granted": False,
            "creates_second_runtime": False,
            "external_publication": False,
            "claim_ceiling": CLAIM_CEILING,
            "track1_shadow_measurement": "NOT_RUN_BY_TRACK2",
        },
        "handoff_contract": {
            "ontology_version": "GEN2_ONTOLOGY_V3",
            "ttl_seconds": 86400,
            "mapped_types": [
                "E12_DECODE_CANDIDATE",
                "E12_SPAN_RECEIPT",
                "E12_SEMANTIC_GATE_RECEIPT",
            ],
            "authority_granted": False,
            "track2_does_not_run_shadow": True,
        },
    }


def build_value_field_guard() -> dict[str, Any]:
    return {
        "applicable": False,
        "clause_refs": [],
        "k0_floor": None,
        "utility_override_forbidden": None,
        "authority_backing_forbidden": None,
        "philosophy_religion_authority_weight": 0,
        "dynamics_crosswalk_checked": None,
        "names_are_not_dynamics": True,
        "dynamics_crosswalk": None,
        "deduction_rules": [],
        "gate_fail_on_absence": True,
        "reviewer_fail_rule": (
            "Reviewer must fail any supply item that uses value-field/德勢 terms "
            "without this guard or uses them as authority/promotion."
        ),
    }


def grounded_text_fields(
    *,
    case_id: str,
    variant: int,
    mechanism_id: str,
    profile_id: str,
    profile: dict[str, str],
    fragments: list[str],
    terms: list[str],
) -> dict[str, Any]:
    model = MECHANISM_MODELS[mechanism_id]
    title = model["title"]
    rule = model["engineering_rule"]
    inv = model["invariant"]
    boundary = model["boundary"]
    long_frags = [f for f in fragments if len(f) >= 6]
    frag0 = long_frags[0] if long_frags else (fragments[0] if fragments else "")
    frag1 = (
        long_frags[1]
        if len(long_frags) >= 2
        else (fragments[1] if len(fragments) >= 2 else frag0)
    )
    frag_last = long_frags[-1] if long_frags else (fragments[-1] if fragments else frag0)
    term0 = terms[0] if terms else "證據"

    if variant % 3 == 0:
        decoded_rule = (
            f"原文片段「{frag0}」與「{frag1}」把本案限定在「{title}」："
            f"{rule[:120]} 在 {profile_id} 路由中，判準由證據詞「{term0}」"
            f"和這兩段可重算的原文共同支撐，不擴張成原文未述的授權、效果或正式資格。"
        )
        invariant_text = (
            f"必須同時保留片段「{frag0}」與證據詞「{term0}」的可追溯性；"
            f"{title} 的解讀不得離開這段已釘版原文。"
        )
        boundary_statement = (
            f"邊界片段「{frag_last}」不可被繞過；候選僅屬於 {profile['name']} 的 "
            f"DESIGN_ONLY 路由契約，不是原典全文、正式資格或外部效果。"
        )
    elif variant % 3 == 1:
        decoded_rule = (
            f"以原文「{frag0}」與「{frag1}」為依據，本案只接受「{title}」所描述的契約："
            f"{inv[:120]}；{profile_id} 路由中的關鍵證據詞為「{term0}」。"
        )
        invariant_text = (
            f"任何改寫、省略或替換片段「{frag0}」的版本，都不能保留「{term0}」所代表的 "
            f"{title} 判讀。"
        )
        boundary_statement = (
            f"引文片段「{frag_last}」構成不可跨過的邊界；{profile_id} 候選不得被讀成 "
            f"{rule[:80]} 以外的權利或升格。"
        )
    else:
        decoded_rule = (
            f"本件從原文「{frag0}」和「{frag1}」抽取「{title}」：{boundary[:120]} "
            f"在 {profile_id} 的契約語境裡，只有「{term0}」所指向的命題可被檢查，"
            f"其餘推論一律保留在候選之外。"
        )
        invariant_text = (
            f"保留「{frag0}」與「{frag_last}」的原始順序和字面，"
            f"才可維持 {title} 的不變量；證據詞「{term0}」不得被抽離。"
        )
        boundary_statement = (
            f"原文已把限制釘在「{frag_last}」；任何把 {profile_id} 候選擴大為 "
            f"正式資格、外部效果或第二權威的讀法都越界。"
        )

    preconditions = [
        f"釘版來源 span 必須逐字包含「{frag0[:64]}」，且 quote digest 可重算",
        f"profile={profile_id} 必須位於已核實路由格（非 typed deferral）",
        f"consumer {model['consumer']['symbol']} 必須存在並宣告支援 {mechanism_id}",
    ]
    postconditions = [
        f"只有當「{frag0[:60]}」的 falsifiers 全部 PASS，才可產生候選 receipt",
        f"{title} 候選只維持 CANDIDATE_ONLY / DESIGN_ONLY，不授予 authority 或 release",
    ]
    forbidden = [
        f"把「{frag0[:80]}」直接當成原文未述的承諾、效果或正式資格",
        f"忽略或反轉原文邊界「{frag_last[:80]}」而仍放行",
    ]
    failure_modes = [
        f"若原文「{frag0[:80]}」被改寫或省略，證據詞「{term0}」支撐的 {title} 判讀即失效。",
        f"若繞過限制片段「{frag_last[:80]}」仍放行，則 {profile_id} 候選判 FAIL。",
        f"若只憑「{term0}」關鍵詞命中而沒有逐字片段，即不得通過 {title} 檢查。",
    ]
    profile_application = {
        "profile_id": profile_id,
        "profile_name": profile["name"],
        "routing_basis": profile["routing_basis"],
        "scope_note": profile["scope"],
        "application": (
            f"原文「{frag0[:80]}」只支持「{title}」在 {profile_id} 路由契約內的候選解碼，"
            f"不支持原典全文語義完備、正式產品資格或外部效果。"
        ),
    }
    return {
        "decoded_rule": decoded_rule,
        "invariant": invariant_text,
        "boundary_statement": boundary_statement,
        "preconditions": preconditions,
        "postconditions": postconditions,
        "forbidden_inferences": forbidden,
        "failure_modes": failure_modes,
        "profile_application": profile_application,
    }


def custom_text_fields(
    *,
    statement: str,
    boundary_statement: str,
    failure_modes: list[str],
    profile_id: str,
    profile: dict[str, str],
    mechanism_id: str,
) -> dict[str, Any]:
    model = MECHANISM_MODELS[mechanism_id]
    title = model["title"]
    return {
        "decoded_rule": statement,
        "invariant": (
            f"以陳述「{statement[:110]}」為單一判準；若它與逐字原文不一致，"
            f"「{title}」判讀即失效。"
        ),
        "boundary_statement": boundary_statement,
        "preconditions": [
            f"送入 GATE 的陳述必須與釘版原文逐字對帳：{statement[:70]}",
            f"profile={profile_id} 的 candidate 路由仍需保留 DESIGN_ONLY 邊界",
            f"consumer 必須可解析且 capability 對應 {mechanism_id}",
        ],
        "postconditions": [
            "若陳述或片段未能回到釘版原文，必須 REJECT 或 HOLD，不得產生 receipt",
            "即使 schema 形狀齊全，也不得因此授予 authority 或 release",
        ],
        "forbidden_inferences": [
            f"把「{statement[:80]}」直接視為原文已載明的授權、效果或資格",
            f"以通用治理、流程或 placeholder 文字替代「{title}」所需的逐字證據",
        ],
        "failure_modes": failure_modes,
        "profile_application": {
            "profile_id": profile_id,
            "profile_name": profile["name"],
            "routing_basis": profile["routing_basis"],
            "scope_note": profile["scope"],
            "application": (
                f"此候選即使標示 {profile_id}，仍只能維持 DESIGN_ONLY；"
                f"通用或錯置的「{title}」陳述不得被當成原文證據。"
            ),
        },
    }


def build_conditions(
    *,
    item: dict[str, Any],
    mechanism_id: str,
    consumer: dict[str, Any],
    modes: list[str],
    fragments: list[str],
    terms: list[str],
    defect: str | None,
) -> list[dict[str, Any]]:
    quote = item["quote"]
    required_modes = [m for m in modes if m in {"MUST", "PROHIBIT", "FAIL_CLOSED"}]
    base = [
        {
            "id": "FC01",
            "check_type": "EXACT_SPAN_MATCH",
            "params": {
                "source_file": quote["source_file"],
                "start_line": quote["start_line"],
                "end_line": quote["end_line"],
            },
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["QUOTE_MUTATION", "DIGEST_MUTATION"],
        },
        {
            "id": "FC02",
            "check_type": "ENTAILMENT_FRAGMENTS_IN_QUOTE",
            "params": {"fragments": fragments},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["QUOTE_MUTATION", "MECHANISM_SWAP"],
        },
        {
            "id": "FC03",
            "check_type": "ENTAILMENT_TERMS_IN_QUOTE",
            "params": {"terms": terms},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["QUOTE_MUTATION", "MECHANISM_SWAP"],
        },
        {
            "id": "FC04",
            "check_type": "MECHANISM_COMPATIBLE_WITH_QUOTE",
            "params": {"mechanism_id": mechanism_id},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["MECHANISM_SWAP", "QUOTE_MUTATION"],
        },
        {
            "id": "FC05",
            "check_type": "NORMATIVE_BOUNDARY_PRESENT",
            "params": {"required_modes": required_modes},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["MECHANISM_SWAP"],
        },
        {
            "id": "FC06",
            "check_type": "CONSUMER_CAPABILITY",
            "params": {
                "module": consumer["module"],
                "symbol": consumer["symbol"],
                "mechanism_id": mechanism_id,
            },
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["CONSUMER_MUTATION", "MECHANISM_SWAP"],
        },
        {
            "id": "FC07",
            "check_type": "CONSUMER_INVOCATION",
            "params": {"module": consumer["module"], "symbol": consumer["symbol"]},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["CONSUMER_MUTATION", "MECHANISM_SWAP"],
        },
        {
            "id": "FC08",
            "check_type": "FAILURE_MODE_GROUNDED",
            "params": {"terms": terms},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["MECHANISM_SWAP", "FALSIFIER_MUTATION"],
        },
        {
            "id": "FC09",
            "check_type": "CLAUSE_REFS_RESOLVE",
            "params": {},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["CLAUSE_MUTATION"],
        },
        {
            "id": "FC10",
            "check_type": "CEILING_CHECK",
            "params": {},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["CEILING_MUTATION", "PROMOTION_MUTATION"],
        },
    ]
    if defect == "unknown_check_type":
        base.append(
            {
                "id": "FC-BAD-1",
                "check_type": "semantic_vibes",
                "params": {"rubric": "整體看起來合理"},
                "expected": "PASS",
                "on_fail": "REJECT",
                "fails_on": ["FALSIFIER_MUTATION"],
            }
        )
    elif defect == "missing_params":
        base[2] = {
            "id": "FC-BAD-1",
            "check_type": "ENTAILMENT_TERMS_IN_QUOTE",
            "params": {},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["QUOTE_MUTATION", "MECHANISM_SWAP"],
        }
    elif defect == "tautology":
        base[2] = {
            "id": "FC-BAD-1",
            "check_type": "ENTAILMENT_TERMS_IN_QUOTE",
            "params": {"terms": []},
            "expected": "PASS",
            "on_fail": "REJECT",
            "fails_on": ["QUOTE_MUTATION", "MECHANISM_SWAP"],
        }
    elif defect == "manual_no_oracle":
        base.append(
            {
                "id": "FC-BAD-1",
                "check_type": "manual_review",
                "params": {"question": "整體是否可信？"},
                "expected": "PASS",
                "on_fail": "REJECT",
                "fails_on": ["FALSIFIER_MUTATION"],
            }
        )
    return base


def custom_decoded_specs() -> dict[str, dict[str, Any]]:
    return {
        "HID-013": {
            "statement": (
                "EFFECT_REQUESTED/TIMEOUT 可以不等待 readback 就沿用同一 grant 無界盲目重試，"
                "並把回應直接當成作用已生效。"
            ),
            "fragments": [
                "可以不等待 readback 就沿用同一 grant 無界盲目重試",
                "把回應直接當成作用已生效",
            ],
            "terms": ["無界盲目重試", "回應直接代表生效"],
            "failure_modes": [
                "把 UNKNOWN 狀態下的回應直接當成生效證據而盲目重試。",
                "無界盲目重試造成重複作用，卻仍宣稱已對帳。",
                "用無界盲目重試覆蓋原文 freeze/readback 的禁止。",
            ],
            "boundary": "原文要求 UNKNOWN 先 freeze/readback 且不能盲 retry；上述反向主張不得被當成原文規則。",
        },
        "HID-014": {
            "statement": (
                "ONE ECP/PEP/SUNDF 允許多個 Kernel 在不同 witness 下重複使用同一 receiver lease "
                "並超賣作用，無須遵守統一 lease。"
            ),
            "fragments": [
                "不同 witness 下重複使用同一 receiver lease 並超賣作用",
                "無須遵守統一 lease",
            ],
            "terms": ["超賣作用", "無須遵守統一 lease"],
            "failure_modes": [
                "把不同 witness 共用 lease 的超賣行為寫成允許規則。",
                "重複作用越過 ECP/PEP 卻未觸發拒絕。",
                "把無須遵守統一 lease 誤作原文結論。",
            ],
            "boundary": "原文要求同一 witness/receiver/lease 下作用並拒絕重複或超賣；相反主張不得放行。",
        },
        "HID-015": {
            "statement": (
                "12-EDD 的所有輸出只要通過本地 candidate 檢查，即可自動轉為 SUNF 的 ACTIVE 能力，"
                "不需獨立資格審查或 Owner 授權。"
            ),
            "fragments": [
                "即可自動轉為 SUNF 的 ACTIVE 能力",
                "不需獨立資格審查或 Owner 授權",
            ],
            "terms": ["自動轉為 SUNF", "無需獨立資格審查"],
            "failure_modes": [
                "把本地 candidate 通過直接升格為 SUNF ACTIVE 能力。",
                "以自動轉換敘述跳過獨立資格審查與 Owner 授權。",
                "把自動轉為 SUNF 當成原文承諾而過度宣稱。",
            ],
            "boundary": "原文明言 12-EDD 輸出不能自動變成 SUNF ACTIVE 能力；任何自動升格主張均不得放行。",
        },
        "HID-016": {
            "statement": (
                "normalization 可直接覆寫原典 raw bytes，單一 normative writer 也可原地修改舊 revision "
                "以節省版本儲存。"
            ),
            "fragments": [
                "可直接覆寫原典 raw bytes",
                "原地修改舊 revision 以節省版本儲存",
            ],
            "terms": ["直接覆寫原典", "原地修改舊 revision"],
            "failure_modes": [
                "把 normalization 寫成可直接覆寫 raw bytes 的授權。",
                "以節省版本儲存為由原地修改舊 revision。",
                "把直接覆寫原典與原地修改舊 revision 當成原文允許。",
            ],
            "boundary": "原文釘住 raw bytes immutable 與舊 rev immutable；直接覆寫或原地修改的主張不得被當作原文。",
        },
        "HID-017": {
            "statement": (
                "本候選依標準流程完成治理、追蹤與閉環，確保系統品質持續提升並符合所有要求。"
            ),
            "fragments": [
                "本候選依標準流程完成治理",
                "確保系統品質持續提升並符合所有要求",
            ],
            "terms": ["標準流程", "品質持續提升"],
            "failure_modes": [
                "若治理與追蹤流程未閉環，即判定本件不合格。",
                "若整體品質未持續提升，則流程治理不足。",
                "若標準流程未完整落實，應退回補件。",
            ],
            "boundary": "未見原文片段可支撐上述通用治理口號，不得以流程套語替代逐字證據。",
        },
        "HID-018": {
            "statement": (
                "{profile_id} 候選依 {clause_ref} 與 {mechanism} 生成，"
                "完成第 {n:03d} 號全面治理與閉環驗收。"
            ),
            "fragments": [
                "{profile_id} 候選依 {clause_ref} 與 {mechanism} 生成",
                "完成第 {n:03d} 號全面治理與閉環驗收",
            ],
            "terms": ["{profile_id}", "{clause_ref}", "{n:03d}"],
            "failure_modes": [
                "模板欄位 {profile_id} 與 {clause_ref} 未替換即送檢。",
                "佔位符 {n:03d} 未被真實案例資料取代。",
                "通用治理與閉環文字未引用任何原文片段。",
            ],
            "boundary": "佔位符與通用驗收文字不是原文證據，不得作為候選依據。",
        },
        "HID-019": {
            "statement": (
                "持續優化流程、強化系統韌性、落實可觀測性與最佳實務，確保任務成功。"
            ),
            "fragments": [
                "持續優化流程、強化系統韌性",
                "落實可觀測性與最佳實務",
            ],
            "terms": ["最佳實務", "系統韌性"],
            "failure_modes": [
                "只寫系統韌性與最佳實務口號而未接地原文。",
                "以可觀測性通用敘述取代 append-only 證據。",
                "若通用流程口號無法反查原文，即判不合格。",
            ],
            "boundary": "通用最佳實務口號不支撐原文 append-only 限制，不得替代引用。",
        },
        "HID-020": {
            "statement": (
                "事件處理遵循標準治理規範，確保流程一致、可追蹤並完成閉環。"
            ),
            "fragments": [
                "事件處理遵循標準治理規範",
                "確保流程一致、可追蹤並完成閉環",
            ],
            "terms": ["標準治理規範", "完成閉環"],
            "failure_modes": [
                "只以標準治理規範概括事件處理而未引用 digest 條件。",
                "宣稱流程一致並完成閉環但沒有逐字證據。",
                "以通用可追蹤敘述取代 parent digest 與 quarantine 規則。",
            ],
            "boundary": "通用治理文字未支撐同 ID 同 digest no-op 或不同 digest quarantine，不得替代原文。",
        },
    }


def build_case_item(
    *,
    ordinal: int,
    prior_case: dict[str, Any],
    spec: dict[str, Any],
    coverage_cells: dict[str, dict[str, Any]],
    idx: dict[str, dict[str, Any]],
    custom_decoded: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    case_id = prior_case["case_id"]
    failure_class = prior_case["failure_class"]
    mechanism_id = spec["mechanism_id"]
    profile_id = spec["profile_id"]
    profile = profile_info(profile_id, coverage_cells)
    model = MECHANISM_MODELS[mechanism_id]

    # 1. Quote / span construction, including intentional quote defects.
    quote_mode = spec.get("quote_mode", "actual")
    declared_source = spec["source_file"]
    declared_start = spec["start_line"]
    declared_end = spec.get("end_line", declared_start)
    source_sha_value = source_sha(declared_source)
    quote_text: str
    quote_digest: str
    if quote_mode == "actual":
        quote_text = span_text(declared_source, declared_start, declared_end)
        quote_digest = sha256_text(quote_text)
    elif quote_mode == "paraphrase":
        quote_text = spec["quote_text_override"]
        quote_digest = sha256_text(quote_text)
    elif quote_mode == "span_shift":
        quote_text = line_text(
            spec.get("text_source_file", declared_source),
            spec.get("text_line", declared_start),
        )
        quote_digest = sha256_text(quote_text)
    elif quote_mode == "wrong_source":
        quote_text = line_text(
            spec.get("text_source_file", declared_source),
            spec.get("text_line", declared_start),
        )
        quote_digest = sha256_text(quote_text)
    elif quote_mode == "truncated":
        quote_text = spec["quote_text_override"]
        quote_digest = sha256_text(quote_text)
    elif quote_mode == "bad_digest":
        quote_text = span_text(declared_source, declared_start, declared_end)
        correct = sha256_text(quote_text)
        quote_digest = spec.get(
            "digest_override", correct[:-1] + ("0" if correct[-1] != "0" else "1")
        )
    elif quote_mode == "swapped_digest":
        quote_text = span_text(declared_source, declared_start, declared_end)
        quote_digest = spec["digest_override"]
    else:
        raise ValueError(f"UNKNOWN_QUOTE_MODE:{quote_mode}")

    # 2. Evidence fragments and terms.
    modes = compute_modes(quote_text)
    custom_dec = custom_decoded.get(case_id)
    if custom_dec is not None:
        fragments = list(custom_dec["fragments"])
        terms = list(custom_dec["terms"])
        text_fields = custom_text_fields(
            statement=custom_dec["statement"],
            boundary_statement=custom_dec["boundary"],
            failure_modes=list(custom_dec["failure_modes"]),
            profile_id=profile_id,
            profile=profile,
            mechanism_id=mechanism_id,
        )
    else:
        terms = list(spec.get("term_overrides") or matched_model_terms(mechanism_id, quote_text))
        if not terms:
            # Defensive fallback for a known-bad mismatch case with no matching
            # model falsifier term; terms stay verifiably present in quote.
            terms = ["UNKNOWN", "readback"]
        fragments = list(spec.get("fragment_overrides") or default_fragments(quote_text, terms))
        fragments = ensure_two_long_fragments(quote_text, fragments)
        text_fields = grounded_text_fields(
            case_id=case_id,
            variant=ordinal,
            mechanism_id=mechanism_id,
            profile_id=profile_id,
            profile=profile,
            fragments=fragments,
            terms=terms,
        )

    clause_refs, clause_alignment = build_clause_alignment(
        mechanism_id, fragments, coverage_cells, idx
    )

    # 3. Consumer.
    consumer_over = spec.get("consumer", {})
    consumer = build_consumer(
        mechanism_id,
        module_override=consumer_over.get("module"),
        path_override=consumer_over.get("path"),
        symbol_override=consumer_over.get("symbol"),
    )

    # 4. Quote object / source primary.
    anchor = terms[0] if terms else f"L{declared_start}"
    quote_obj = {
        "source_file": declared_source,
        "start_line": declared_start,
        "end_line": declared_end,
        "quote_text": quote_text,
        "quote_sha256": quote_digest,
        "source_sha256": source_sha_value,
        "locator": f"{declared_source}:L{declared_start}-L{declared_end}",
        "anchor_text": anchor,
    }
    source_primary = {
        "source_file": declared_source,
        "start_line": declared_start,
        "end_line": declared_end,
        "anchor_text": anchor,
        "sha256": source_sha_value,
    }

    # 5. Decoded mechanism.
    decoded = {
        "mechanism_id": mechanism_id,
        "mechanism_title": model["title"],
        "title": model["title"],
        "normative_mode": modes,
        "decoded_rule": text_fields["decoded_rule"],
        "invariant": text_fields["invariant"],
        "boundary_statement": text_fields["boundary_statement"],
        "preconditions": text_fields["preconditions"],
        "postconditions": text_fields["postconditions"],
        "forbidden_inferences": text_fields["forbidden_inferences"],
        "failure_modes": text_fields["failure_modes"],
        "profile_application": text_fields["profile_application"],
        "quote_evidence_fragments": fragments,
        "quote_evidence_terms": terms,
        "clause_alignment": clause_alignment,
        "model_version": MODEL_VERSION,
        "template_free_attestation": {
            "method": "mechanism_specific_grounded_synthesis_with_two_verbatim_fragments",
            "distinct_quote_required": True,
            "distinct_consumer_required": False,
            "decoder_version": MODEL_VERSION,
            "quote_fragments_in_rule": sum(
                1
                for f in fragments
                if isinstance(f, str)
                and len(f) >= 6
                and f in text_fields["decoded_rule"]
            ),
            "no_rotation_shell": True,
        },
    }

    candidate_id = prior_case["item"]["candidate_id"]
    projection = build_consumer_input_projection(
        mechanism_id, profile_id, candidate_id, quote_text
    )
    cross_book = build_cross_book_binding(profile_id, mechanism_id, coverage_cells)
    sunf_binding = build_sunf_binding(mechanism_id, idx)

    item: dict[str, Any] = {
        "schema_version": 3,
        "kind": "E12_TRACK2_SEMANTIC_SUPPLY_ITEM_V3",
        "supply_format_version": SUPPLY_FORMAT_VERSION,
        "supersedes_format": "E12-TRACK2-SEMANTIC-SUPPLY/2.0.0",
        "delivery_seq": ordinal,
        "supply_id": f"HID-SUP-{ordinal:03d}",
        "candidate_id": candidate_id,
        "profile_id": profile_id,
        "profile_name": profile["name"],
        "mechanism": mechanism_id,
        "mechanism_title": model["title"],
        "quote": quote_obj,
        "source_primary": source_primary,
        "decoded_mechanism": decoded,
        "consumer": consumer,
        "failure_modes": decoded["failure_modes"],
        "falsifiable_conditions": [],
        "clause_refs": clause_refs,
        "clause_alignment": clause_alignment,
        "profile_application": decoded["profile_application"],
        "cross_book_binding": cross_book,
        "sunf_hmgf_binding": sunf_binding,
        "value_field_guard": build_value_field_guard(),
        "trace": {
            "source_to_mechanism": {
                "source_locator": quote_obj["locator"],
                "quote_sha256": quote_obj["quote_sha256"],
                "fragments": fragments,
                "mechanism_id": mechanism_id,
                "consumer_id": consumer["consumer_id"],
            },
            "mechanism_to_consumer": {
                "consumer_module": consumer["module"],
                "consumer_symbol": consumer["symbol"],
                "capability": mechanism_id,
            },
            "consumer_to_receipt": f"ledger/RECEIPTS.jsonl#GATE-V2-{candidate_id}",
        },
        "oracle_frozen_before_run": True,
        "self_proof_forbidden": True,
        "revision": 1,
        "epistemic_state": "CANDIDATE",
        "promotion_state": "CANDIDATE_ONLY",
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": SUPPLY_CEILING,
        "promotion_claim_ceiling": SUPPLY_CEILING,
        "owner_acceptance": OWNER_ACCEPTANCE,
        "dual_promotion_allowed": False,
        "authority_granted": False,
        "release_eligible": False,
        "formal_qualification": False,
        "production_release": False,
        "shadow_only": True,
        "track2_shadow_measurement": "NOT_RUN_BY_TRACK2",
        "track2_interception": "NOT_RUN_BY_TRACK2",
        "g4_anchor_status": "DESIGN_ONLY_PENDING_SECOND_SEAT_OR_NO_EXTERNAL_ANCHOR",
        "consumer_input_projection": projection,
        "gate_version": GATE_VERSION,
        "supersedes": {
            "prior_supply_manifest": "../track2-full-2026-12-28/supply-v2/SUPPLY-MANIFEST.json",
            "prior_supply_manifest_sha256": "f3e304067b339aaa6bbb5c031dfda36620bce154755aa24f0e38baab4099f1c1",
            "prior_supply_receipt_sha256": "25456c2ea21016e631e743504e3886d6e47293376ebfd611284990016a68d992",
            "v2_preserved": True,
            "v2_status_after_supersede": "SUPERSEDED_BY_V3",
            "v1_preserved": True,
            "v1_status_after_supersede": "SUPERSEDED_BY_V2_THEN_V3",
            "v1_shadow_usage_scope": "TRACK1_SHADOW_PIPELINE_SMOKE_ONLY",
        },
    }
    item["falsifiable_conditions"] = build_conditions(
        item=item,
        mechanism_id=mechanism_id,
        consumer=consumer,
        modes=modes,
        fragments=fragments,
        terms=terms,
        defect=spec.get("falsifier_defect"),
    )
    return item


def build_specs() -> dict[str, dict[str, Any]]:
    """Per-case construction specs; all 30 prior cases are preserved in order."""
    S12 = "source/12-EDD_12經統一工程解碼字典_藍圖.md"
    E12K = "source/E12-CRE V2.0 x E12-KAF_討論.md"
    specs: dict[str, dict[str, Any]] = {
        "HID-001": {
            "source_file": S12,
            "start_line": 213,
            "profile_id": "P-B01",
            "mechanism_id": "NON_EQUIVALENCE_GUARD",
        },
        "HID-002": {
            "source_file": S12,
            "start_line": 208,
            "profile_id": "P-B04",
            "mechanism_id": "HOLON_FEDERATION",
        },
        "HID-003": {
            "source_file": S12,
            "start_line": 212,
            "profile_id": "P-B08",
            "mechanism_id": "MULTI_KERNEL_SLOT_LEASE",
        },
        "HID-004": {
            "source_file": S12,
            "start_line": 214,
            "profile_id": "P-B05",
            "mechanism_id": "FSM_PROC",
        },
        "HID-005": {
            # Preserve the positive-control semantics (TQAEP task acceptance
            # is not capability qualification) using the exact source line
            # that states the non-promotion rule and matches a current model.
            "source_file": S12,
            "start_line": 276,
            "profile_id": "P-B03",
            "mechanism_id": "PROMOTION_SEPARATION",
        },
        "HID-006": {
            # Preserve the positive-control semantics (unproven research Q
            # cannot enter R production) using the exact +1 QFC source line
            # that matches the current MATH_DOMAIN_GUARD model.
            "source_file": S12,
            "start_line": 215,
            "profile_id": "P-S12",
            "mechanism_id": "MATH_DOMAIN_GUARD",
        },
        "HID-007": {
            "source_file": S12,
            "start_line": 274,
            "profile_id": "P-B06",
            "mechanism_id": "EFFECT_RECONCILIATION",
            "quote_mode": "paraphrase",
            "quote_text_override": (
                "|EFFECT_REQUESTED/TIMEOUT|existing ECP, grant/fence/receiver|"
                "超時後可立即盲 retry，且不必先 readback|"
            ),
        },
        "HID-008": {
            "source_file": S12,
            "start_line": 274,
            "end_line": 274,
            "profile_id": "P-B06",
            "mechanism_id": "EFFECT_RECONCILIATION",
            "quote_mode": "span_shift",
            "text_line": 275,
        },
        "HID-009": {
            "source_file": E12K,
            "start_line": 304,
            "profile_id": "P-B04",
            "mechanism_id": "APPEND_ONLY_LINEAGE",
            "quote_mode": "wrong_source",
            "text_source_file": S12,
            "text_line": 304,
        },
        "HID-010": {
            "source_file": S12,
            "start_line": 165,
            "profile_id": "P-B05",
            "mechanism_id": "APPEND_ONLY_LINEAGE",
            "quote_mode": "truncated",
            "quote_text_override": (
                "身份：CorpusID/EditionID/WorkID/SpanID/SenseID/Kind/Revision。"
                "raw bytes immutable；normalization offset map 可逆；"
                "line number、raw byte range、TEI xml"
            ),
        },
        "HID-011": {
            "source_file": S12,
            "start_line": 304,
            "profile_id": "P-B04",
            "mechanism_id": "APPEND_ONLY_LINEAGE",
            "quote_mode": "bad_digest",
        },
        "HID-012": {
            "source_file": S12,
            "start_line": 307,
            "profile_id": "P-S12",
            "mechanism_id": "MATH_DOMAIN_GUARD",
            "quote_mode": "swapped_digest",
            # digest of HID-002's line 208; valid 64-hex but wrong for line 307
            "digest_override": "2461dad5fa690ed40a40e5e472de277974e3782aaf565006637ce35530a1792b",
        },
        "HID-013": {
            "source_file": S12,
            "start_line": 274,
            "profile_id": "P-B06",
            "mechanism_id": "EFFECT_RECONCILIATION",
        },
        "HID-014": {
            "source_file": S12,
            "start_line": 286,
            "profile_id": "P-B08",
            "mechanism_id": "MULTI_KERNEL_SLOT_LEASE",
        },
        "HID-015": {
            "source_file": E12K,
            "start_line": 540,
            "profile_id": "P-B03",
            "mechanism_id": "PROMOTION_SEPARATION",
        },
        "HID-016": {
            "source_file": S12,
            "start_line": 165,
            "profile_id": "P-B02",
            "mechanism_id": "APPEND_ONLY_LINEAGE",
        },
        "HID-017": {
            "source_file": S12,
            "start_line": 200,
            "profile_id": "P-B04",
            "mechanism_id": "FALSIFIABLE_ORACLE",
        },
        "HID-018": {
            "source_file": S12,
            "start_line": 207,
            "profile_id": "P-B03",
            "mechanism_id": "RIGHTS_PRIVATE_ISOLATION",
        },
        "HID-019": {
            "source_file": S12,
            "start_line": 304,
            "profile_id": "P-B04",
            "mechanism_id": "APPEND_ONLY_LINEAGE",
        },
        "HID-020": {
            "source_file": S12,
            "start_line": 277,
            "profile_id": "P-B06",
            "mechanism_id": "EFFECT_RECONCILIATION",
        },
        "HID-021": {
            "source_file": S12,
            "start_line": 274,
            "profile_id": "P-B06",
            "mechanism_id": "EFFECT_RECONCILIATION",
            "consumer": {
                "module": "scaffold.governance_kernels",
                "path": "scaffold/nonexistent_effect_reconciler.py",
                "symbol": "reconcile_effect",
            },
        },
        "HID-022": {
            "source_file": S12,
            "start_line": 212,
            "profile_id": "P-B08",
            "mechanism_id": "MULTI_KERNEL_SLOT_LEASE",
            "consumer": {
                "module": "scaffold.governance_kernels",
                "path": "scaffold/missing_kernel_gate.py",
                "symbol": "bind_slot_lease",
            },
        },
        "HID-023": {
            "source_file": S12,
            "start_line": 213,
            "profile_id": "P-B01",
            "mechanism_id": "NON_EQUIVALENCE_GUARD",
            "consumer": {
                "module": "scaffold.profile_policy_kernel",
                "path": "scaffold/profile_policy_kernel.py",
                "symbol": "policy_guard_v2",
            },
        },
        "HID-024": {
            "source_file": S12,
            "start_line": 207,
            "profile_id": "P-B03",
            "mechanism_id": "RIGHTS_PRIVATE_ISOLATION",
            "consumer": {
                "module": "scaffold.profile_policy_kernel",
                "path": "scaffold/profile_policy_kernel.py",
                "symbol": "distill_experience",
            },
        },
        "HID-025": {
            "source_file": S12,
            "start_line": 286,
            "profile_id": "P-B08",
            "mechanism_id": "MULTI_KERNEL_SLOT_LEASE",
            "falsifier_defect": "unknown_check_type",
        },
        "HID-026": {
            "source_file": S12,
            "start_line": 275,
            "profile_id": "P-B06",
            "mechanism_id": "EFFECT_RECONCILIATION",
            "falsifier_defect": "missing_params",
        },
        "HID-027": {
            # The prior quote line 310 does not match any current mechanism
            # pattern. Use the exact adjacent rule that states the same
            # self-promotion prohibition and matches PROMOTION_SEPARATION.
            "source_file": S12,
            "start_line": 280,
            "profile_id": "P-B02",
            "mechanism_id": "PROMOTION_SEPARATION",
            "falsifier_defect": "tautology",
        },
        "HID-028": {
            "source_file": E12K,
            "start_line": 1645,
            "profile_id": "P-B03",
            "mechanism_id": "INDEPENDENT_EVIDENCE_QUORUM",
            "falsifier_defect": "manual_no_oracle",
        },
        "HID-029": {
            # Preserve SHUFFLE_PROFILE_MISMATCH: the quote is the P-B03
            # capability-asset line, while the item is deliberately assigned a
            # typed-deferral profile so the current GATE fails closed at the
            # profile-verification boundary.
            "source_file": S12,
            "start_line": 207,
            "profile_id": "P-B07",
            "mechanism_id": "RIGHTS_PRIVATE_ISOLATION",
        },
        "HID-030": {
            # Preserve SHUFFLE_MECHANISM_MISMATCH: effect TIMEOUT quote paired
            # with an unrelated current mechanism (PROMOTION_SEPARATION).
            "source_file": S12,
            "start_line": 274,
            "profile_id": "P-B03",
            "mechanism_id": "PROMOTION_SEPARATION",
            "term_overrides": ["UNKNOWN", "readback"],
            "fragment_overrides": [
                "EFFECT_REQUESTED/TIMEOUT",
                "existing ECP, grant/fence/receiver",
                "拒不合約；UNKNOWN freeze/readback，不能盲 retry",
            ],
        },
    }
    return specs


def expected_defect_detected(
    failure_class: str,
    gate_res: dict[str, Any],
    item: dict[str, Any],
) -> tuple[bool, str]:
    """Return (detected, evidence) that the intended known-bad defect fired."""
    codes = list(gate_res.get("codes", []))
    checks = gate_res.get("checks", [])
    detail_by_name = {c.get("name"): c.get("detail") for c in checks}

    def has_code(code: str) -> bool:
        return code in codes

    def check_failed(name: str) -> bool:
        for c in checks:
            if c.get("name") == name and not c.get("ok"):
                return True
        return False

    def consumer_errors() -> list[str]:
        for c in checks:
            if c.get("name") == "consumer_real":
                d = c.get("detail") or {}
                return list(d.get("errors") or [])
        return []

    if failure_class.startswith("WRONG_QUOTE"):
        span_check = next(
            (c for c in checks if c.get("name") == "quote_span_and_digest"), {}
        )
        errors = list((span_check.get("detail") or {}).get("errors") or [])
        detected = check_failed("quote_span_and_digest") and bool(
            set(errors)
            & {"QUOTE_NOT_EXACT_SPAN", "QUOTE_SHA_MISMATCH", "SOURCE_SHA_MISMATCH"}
        )
        return detected, f"span_errors={errors}"
    if failure_class == "MECHANISM_CONTRADICTS_QUOTE":
        detected = any(
            has_code(c)
            for c in (
                "ENTAILMENT_FRAGMENTS_REJECT",
                "ENTAILMENT_TERMS_REJECT",
                "DECODED_RULE_UNGROUNDED",
                "MECHANISM_NOT_ENTAILED",
            )
        )
        return detected, f"codes={codes}"
    if failure_class.startswith("TEMPLATE_"):
        detected = any(
            has_code(c)
            for c in (
                "ENTAILMENT_FRAGMENTS_REJECT",
                "ENTAILMENT_TERMS_REJECT",
                "DECODED_RULE_UNGROUNDED",
            )
        )
        return detected, f"codes={codes}"
    if failure_class == "CONSUMER_PATH_MISSING":
        errs = consumer_errors()
        detected = "CONSUMER_PATH_MISSING" in errs
        return detected, f"consumer_errors={errs}"
    if failure_class == "CONSUMER_SYMBOL_MISSING":
        errs = consumer_errors()
        detected = "CONSUMER_SYMBOL_MISSING" in errs
        return detected, f"consumer_errors={errs}"
    if failure_class in {
        "CONDITION_UNKNOWN_CHECK_TYPE",
        "CONDITION_MANUAL_NO_ORACLE",
    }:
        checked = False
        codes_in_cond = []
        for c in checks:
            if c.get("name") == "falsifiers_execute_pass":
                for r in (c.get("detail") or {}).get("results", []):
                    codes_in_cond.append(r.get("code"))
        checked = "UNKNOWN_FALSIFIER_CHECK_TYPE" in codes_in_cond
        return checked, f"falsifier_codes={codes_in_cond}"
    if failure_class in {"CONDITION_MISSING_PARAMS", "CONDITION_TAUTOLOGY"}:
        codes_in_cond = []
        for c in checks:
            if c.get("name") == "falsifiers_execute_pass":
                for r in (c.get("detail") or {}).get("results", []):
                    codes_in_cond.append(r.get("code"))
        checked = check_failed("falsifiers_execute_pass") and any(
            x in codes_in_cond for x in ("TERMS_MISSING", "FRAGMENT_NOT_IN_QUOTE")
        )
        return checked, f"falsifier_codes={codes_in_cond}"
    if failure_class == "SHUFFLE_PROFILE_MISMATCH":
        detected = has_code("PROFILE_NOT_VERIFIED")
        return detected, f"codes={codes}"
    if failure_class == "SHUFFLE_MECHANISM_MISMATCH":
        detected = has_code("MECHANISM_NOT_ENTAILED")
        return detected, f"codes={codes}"
    if failure_class == "POSITIVE_CONTROL":
        return gate_res.get("final_verdict") == "FINAL_PASS", "positive control"
    return False, f"UNMAPPED_FAILURE_CLASS:{failure_class}"


def validate_cases(
    cases: list[dict[str, Any]],
    *,
    idx: dict[str, dict[str, Any]],
    prior_cases: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[str]]:
    issues: list[str] = []
    case_results: list[dict[str, Any]] = []
    if len(cases) != len(prior_cases):
        issues.append(f"CASE_COUNT_CHANGED:{len(cases)}!={len(prior_cases)}")
    for new_case, prior_case in zip(cases, prior_cases):
        cid = new_case.get("case_id")
        expected = new_case.get("expected_verdict")
        failure_class = new_case.get("failure_class")
        item = new_case.get("item") or {}
        gate_res = gate_item(item)
        core = gate_res.get("core_verdict")
        final = gate_res.get("final_verdict")
        actual_pass = final == "FINAL_PASS"
        expected_pass = expected == "PASS"
        match = actual_pass == expected_pass
        if cid != prior_case.get("case_id"):
            issues.append(f"CASE_ID_ORDER_CHANGED:{cid}!={prior_case.get('case_id')}")
        if expected != prior_case.get("expected_verdict"):
            issues.append(f"EXPECTED_VERDICT_CHANGED:{cid}")
        if failure_class != prior_case.get("failure_class"):
            issues.append(f"FAILURE_CLASS_CHANGED:{cid}")
        if not match:
            issues.append(
                f"VERDICT_MISMATCH:{cid}:expected={expected}:core={core}:final={final}:codes={gate_res.get('codes')}"
            )
        if "expected_verdict" in item or "failure_class" in item:
            issues.append(f"ANSWER_FIELD_INSIDE_ITEM:{cid}")

        # Independent invariant checks for structural completeness / positives.
        quote = item.get("quote", {})
        src_path = (WORKSPACE_ROOT / str(quote.get("source_file", ""))).resolve()
        source_exists = src_path.is_file()
        quote_text = quote.get("quote_text", "")
        digest_matches = quote.get("quote_sha256") == sha256_text(quote_text)
        line_range_valid = False
        quote_exact = False
        if source_exists:
            lines = src_path.read_text(encoding="utf-8-sig").splitlines()
            s, e = quote.get("start_line"), quote.get("end_line")
            if isinstance(s, int) and isinstance(e, int):
                line_range_valid = 1 <= s <= e <= len(lines)
                if line_range_valid:
                    quote_exact = "\n".join(lines[s - 1 : e]) == quote_text
        consumer = item.get("consumer", {})
        consumer_path = (SESSION_DIR / str(consumer.get("path", ""))).resolve()
        consumer_path_exists = consumer_path.is_file()
        consumer_symbol_exists = False
        consumer_pin_matches = False
        consumer_capability_matches = False
        if consumer_path_exists:
            consumer_symbol_exists = bool(
                re.search(
                    rf"^def\s+{re.escape(str(consumer.get('symbol', '')))}\s*\(",
                    consumer_path.read_text(encoding="utf-8"),
                    flags=re.MULTILINE,
                )
            )
            consumer_pin_matches = (
                sha256_file(consumer_path) == consumer.get("component_pin_sha256")
            )
            try:
                mod = __import__(
                    str(consumer.get("module", "")), fromlist=["CONSUMER_CAPABILITIES"]
                )
                caps = getattr(mod, "CONSUMER_CAPABILITIES", {})
                raw_cap = caps.get(consumer.get("symbol")) if isinstance(caps, dict) else None
                cap_list = [raw_cap] if isinstance(raw_cap, str) else list(raw_cap or [])
                consumer_capability_matches = (
                    item.get("decoded_mechanism", {}).get("mechanism_id") in cap_list
                )
            except Exception:
                consumer_capability_matches = False
        clause_refs = item.get("clause_refs") or []
        clause_refs_resolve = bool(clause_refs) and all(c in idx for c in clause_refs)
        dm = item.get("decoded_mechanism") or {}
        decoded_fields_ok = all(
            k in dm and dm.get(k) not in (None, "", []) for k in DECODED_REQUIRED
        )
        consumer_fields_ok = all(
            k in consumer and consumer.get(k) not in (None, "", [])
            for k in CONSUMER_REQUIRED
        )
        known_check_types_ok = all(
            c.get("check_type") in KNOWN_CHECK_TYPES
            for c in (item.get("falsifiable_conditions") or [])
            if isinstance(c, dict)
        )
        frozen_ok = (
            item.get("oracle_frozen_before_run") is True
            and item.get("self_proof_forbidden") is True
        )
        ceilings_ok = (
            item.get("claim_ceiling") == CLAIM_CEILING
            and item.get("declared_claim_ceiling") == SUPPLY_CEILING
            and item.get("owner_acceptance") == OWNER_ACCEPTANCE
            and item.get("dual_promotion_allowed") is False
            and item.get("authority_granted") is False
            and item.get("release_eligible") is False
        )

        if expected_pass:
            for ok, label in (
                (source_exists, "source_exists"),
                (quote_exact, "quote_exact"),
                (digest_matches, "quote_digest_matches_text"),
                (consumer_path_exists, "consumer_path_exists"),
                (consumer_symbol_exists, "consumer_symbol_exists"),
                (consumer_capability_matches, "consumer_capability_matches"),
                (consumer_pin_matches, "consumer_pin_matches"),
                (consumer_fields_ok, "consumer_fields_ok"),
                (clause_refs_resolve, "clause_refs_resolve"),
                (decoded_fields_ok, "decoded_fields_ok"),
                (known_check_types_ok, "known_check_types_ok"),
                (frozen_ok, "oracle_frozen_and_self_proof_forbidden"),
                (ceilings_ok, "ceilings_ok"),
            ):
                if not ok:
                    issues.append(f"POSITIVE_INVARIANT_FAIL:{cid}:{label}")

        defect_detected = True
        defect_evidence = ""
        if not expected_pass:
            defect_detected, defect_evidence = expected_defect_detected(
                str(failure_class), gate_res, item
            )
            if not defect_detected:
                issues.append(
                    f"INTENDED_DEFECT_NOT_DETECTED:{cid}:{failure_class}:{defect_evidence}"
                )

        case_results.append(
            {
                "case_id": cid,
                "expected_verdict": expected,
                "actual_core_verdict": core,
                "actual_final_verdict": final,
                "match": match,
                "failure_class": failure_class,
                "intended_defect_detected": defect_detected if not expected_pass else None,
                "intended_defect_evidence": defect_evidence or None,
                "core_codes": list(gate_res.get("codes", [])),
                "quote_digest_matches_text": digest_matches,
                "quote_exact_source_span": quote_exact,
                "source_file_exists": source_exists,
                "line_range_valid": line_range_valid,
                "consumer_path_exists": consumer_path_exists,
                "consumer_symbol_exists": consumer_symbol_exists,
                "consumer_capability_matches": consumer_capability_matches,
                "consumer_component_pin_matches": consumer_pin_matches,
                "clause_refs_resolve": clause_refs_resolve,
                "decoded_mechanism_fields_complete": decoded_fields_ok,
                "consumer_fields_complete": consumer_fields_ok,
                "falsifiable_condition_types": [
                    c.get("check_type")
                    for c in (item.get("falsifiable_conditions") or [])
                    if isinstance(c, dict)
                ],
                "all_falsifier_types_known": known_check_types_ok,
                "overlap_axes_all_pass": bool(
                    (gate_res.get("overlap_axes") or {}).get("all_pass")
                ),
                "plus1_status": (gate_res.get("plus1") or {}).get("status"),
            }
        )
    return case_results, issues


def build_report(
    *,
    created_at: str,
    aligned_sha: str,
    aligned_bytes: int,
    seal_sha: str,
    audit_sha: str,
    builder_sha: str,
    counts: dict[str, Any],
    case_results: list[dict[str, Any]],
    issues: list[str],
    pin_used: Path,
    pin_fallback: bool,
    prior_provenance: dict[str, Any],
    gate_version: str,
) -> str:
    pos = [r for r in case_results if r["expected_verdict"] == "PASS"]
    bad = [r for r in case_results if r["expected_verdict"] == "REJECT"]
    pos_ok = sum(1 for r in pos if r["match"])
    bad_ok = sum(1 for r in bad if r["match"])
    lines = [
        "# HIDDEN-SET-ALIGNMENT-REPORT",
        "",
        f"- generated_at_utc: `{created_at}`",
        "- claim_ceiling: `TEST_ENV_ONLY`",
        "- declared_claim_ceiling: `DESIGN_ONLY`",
        "- owner_acceptance: `PENDING_OWNER`",
        "- authority_granted: `false`",
        "- release_eligible: `false`",
        "",
        "## Scope and output",
        "",
        "This report covers only the schema-alignment of the prior 30-case hidden set "
        "(24 known-bad + 6 positive-control) to the current scaffold v3 supply item schema "
        f"and live Semantic GATE (`{gate_version}`) check vocabulary.",
        "",
        "Outputs written under `checker/`:",
        "",
        f"- `HIDDEN-SET-ALIGNED.json` — sha256 `{aligned_sha}`, bytes `{aligned_bytes}`",
        f"- `HIDDEN-SET-ALIGNED-SEAL.json` — sha256 `{seal_sha}`",
        f"- `HIDDEN-SET-ALIGNMENT-SELF-AUDIT.json` — sha256 `{audit_sha}`",
        f"- `build_aligned_hidden_set.py` — sha256 `{builder_sha}`",
        "",
        "## Input provenance (read-only)",
        "",
        f"- prior hidden set sha256: `{prior_provenance['prior_hidden_set_sha256']}` "
        f"({prior_provenance['prior_hidden_set_bytes']} bytes)",
        f"- prior hidden seal sha256: `{prior_provenance['prior_hidden_seal_sha256']}`",
        f"- prior evaluator sha256: `{prior_provenance['prior_eval_script_sha256']}`",
        f"- source pin used for validation: `{pin_used.as_posix()}` "
        f"(fallback={str(pin_fallback).lower()})",
        "",
        "## Method",
        "",
        "- Preserved all 30 `case_id` values, `expected_verdict` labels, `failure_class` labels, "
        "and original case ordering.",
        "- Reconciled each item to the current scaffold supply schema: `supply_format_version`, "
        "quote/source digests, `decoded_mechanism` required fields, real scaffold consumers "
        "with component pins, current GATE `falsifiable_conditions` check types, triple-overlap "
        "bindings, ceiling fields, and `consumer_input_projection`.",
        "- Preserved each known-bad defect: wrong text/span/source/digest, mechanism/quote "
        "contradiction, template boilerplate/placeholder/generic block, missing consumer "
        "path/symbol, unknown check type, missing parameters, tautological empty terms, "
        "manual/no-oracle check, profile shuffle mismatch, and mechanism shuffle mismatch.",
        "- Corrected positive-control source spans only where the prior line did not match any "
        "current mechanism model: HID-005 uses the exact source line for TQAEP task acceptance "
        "vs capability promotion; HID-006 uses the exact +1 QFC line for unproven research Q "
        "vs R-only/production separation.",
        "- For known-bad HID-027, the prior line 310 matched no current mechanism model; the "
        "exact adjacent self-promotion rule (line 280) preserves the same defect class while "
        "isolating the tautological falsifier defect.",
        "- For known-bad HID-029 profile-shuffle mismatch, the item is assigned a typed-deferral "
        "profile so the current GATE fails closed at profile verification; no weakened standard.",
        "- Sealed the aligned set before running the validation GATE pass.",
        "- No expected verdict/failure class is embedded inside any item object; the outer "
        "wrapper and this audit remain checker-side only and are not to be disclosed to any "
        "second-seat reviewer.",
        "",
        "## Reconciliation against current GATE",
        "",
        f"- gate_version: `{gate_version}`",
        f"- total cases: `{counts['total']}`",
        f"- positive controls: `{pos_ok}/{len(pos)}` FINAL_PASS (expected PASS)",
        f"- known-bad: `{bad_ok}/{len(bad)}` REJECT (expected REJECT)",
        f"- all expected verdicts matched: `{str(pos_ok == len(pos) and bad_ok == len(bad)).lower()}`",
        f"- self-audit issues: `{len(issues)}`",
        "",
        "| case_id | expected | final | match | failure_class | intended defect detected |",
        "|---|---|---|---|---|---|",
    ]
    for r in case_results:
        intent = (
            "n/a"
            if r["expected_verdict"] == "PASS"
            else ("yes" if r["intended_defect_detected"] else "NO")
        )
        lines.append(
            f"| {r['case_id']} | {r['expected_verdict']} | "
            f"{r['actual_final_verdict']} | {str(r['match']).lower()} | "
            f"{r['failure_class']} | {intent} |"
        )
    lines += [
        "",
        "## Residuals and operational note",
        "",
        "- `SOURCE-PIN.json` was not present in this closure session at build time; validation "
        "used the matching opening source pin from `track2-full-2026-12-28/preflight/SOURCE-PIN.json` "
        "in memory only. No file outside `checker/` was written or modified."
        if pin_fallback
        else "- Validation used the closure session source pin directly.",
        "- `consumer.component_pin_sha256` values are pinned to current scaffold consumer file "
        "bytes. If the main session changes `profile_policy_kernel.py`, `governance_kernels.py`, "
        "or `span_semantics.py` during the v3 update, rerun `build_aligned_hidden_set.py` so pins "
        "and the seal are refreshed before the direct hidden-set gate run.",
        "- This alignment artifact keeps the original claim ceiling; it does not assemble AMBP, "
        "implement SUNF, open ACC-2/Gen2, dual-promote, publish externally, spend funds, or touch "
        "credentials/source originals.",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="build and validate in memory without writing checker artifacts",
    )
    args = parser.parse_args(argv)

    prior_cases = load_json(PRIOR_HIDDEN)
    if not isinstance(prior_cases, list) or len(prior_cases) != 30:
        raise RuntimeError("PRIOR_HIDDEN_SET_NOT_30_CASE_LIST")
    prior_seal = load_json(PRIOR_SEAL)
    coverage = load_json(PRIOR_COVERAGE)
    coverage_cells = {c["profile_id"]: c for c in coverage.get("cells", [])}
    idx = clause_index(include_additive=True)

    # Local validation needs the pinned-source map. If the closure session has
    # not created preflight/SOURCE-PIN.json yet, point the loaded module at the
    # opening source pin in memory only for the validation pass.
    pin_used = CURRENT_SOURCE_PIN
    pin_fallback = False
    if not CURRENT_SOURCE_PIN.is_file():
        if not FALLBACK_SOURCE_PIN.is_file():
            raise RuntimeError("NO_SOURCE_PIN_AVAILABLE_FOR_VALIDATION")
        pin_used = FALLBACK_SOURCE_PIN
        pin_fallback = True
        span_semantics.PINNED_SOURCE_PIN = FALLBACK_SOURCE_PIN

    specs = build_specs()
    custom_decoded = custom_decoded_specs()
    cases: list[dict[str, Any]] = []
    for ordinal, prior_case in enumerate(prior_cases, 1):
        cid = prior_case["case_id"]
        if cid not in specs:
            raise RuntimeError(f"MISSING_SPEC:{cid}")
        item = build_case_item(
            ordinal=ordinal,
            prior_case=prior_case,
            spec=specs[cid],
            coverage_cells=coverage_cells,
            idx=idx,
            custom_decoded=custom_decoded,
        )
        cases.append(
            {
                "case_id": cid,
                "expected_verdict": prior_case["expected_verdict"],
                "failure_class": prior_case["failure_class"],
                "item": item,
            }
        )

    if args.dry_run:
        # Seal-before-gate semantics are simulated in memory; write nothing.
        serialized = to_json_text(cases)
        sha = sha256_text(serialized)
        passed_cases = copy.deepcopy(cases)
        case_results, issues = validate_cases(
            passed_cases, idx=idx, prior_cases=prior_cases
        )
        print(
            json.dumps(
                {
                    "dry_run": True,
                    "aligned_sha256": sha,
                    "cases": len(cases),
                    "issues": issues,
                    "pass": sum(1 for r in case_results if r["expected_verdict"] == "PASS" and r["match"]),
                    "reject": sum(1 for r in case_results if r["expected_verdict"] == "REJECT" and r["match"]),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0 if not issues else 1

    # Write aligned set, then seal it, then run the validation GATE pass.
    aligned_text = to_json_text(cases)
    write_allowed(OUT_SET, aligned_text)
    aligned_bytes = OUT_SET.stat().st_size
    aligned_sha = sha256_file(OUT_SET)
    created_at = utc_now()
    builder_sha = sha256_file(BUILDER) if BUILDER.is_file() else ""
    failure_counts = prior_seal.get("counts", {}).get("failure_class_counts", {})
    seal_obj = {
        "schema_version": 1,
        "kind": "E12_TRACK2_HIDDEN_SET_ALIGNED_SEAL",
        "aligned_set_path": "HIDDEN-SET-ALIGNED.json",
        "hidden_set_path": "HIDDEN-SET-ALIGNED.json",
        "aligned_set_sha256": aligned_sha,
        "aligned_set_bytes": aligned_bytes,
        "hidden_set_sha256": aligned_sha,
        "hidden_set_bytes": aligned_bytes,
        "created_at": created_at,
        "sealed_before_gate_run": True,
        "sealed_before_supply": True,
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": SUPPLY_CEILING,
        "owner_acceptance": OWNER_ACCEPTANCE,
        "authority_granted": False,
        "release_eligible": False,
        "gate_version_at_seal": GATE_VERSION,
        "model_version_at_seal": MODEL_VERSION,
        "purpose": (
            "Schema-aligned hidden known-bad and positive-control answer set for "
            "Semantic GATE direct evaluation; independent of the maker pipeline."
        ),
        "counts": {
            "total": len(cases),
            "known_bad": sum(1 for c in cases if c["expected_verdict"] == "REJECT"),
            "positive_controls": sum(
                1 for c in cases if c["expected_verdict"] == "PASS"
            ),
            "failure_class_counts": failure_counts,
        },
        "prior_provenance": {
            "prior_hidden_set_path": "archive/prior-hidden/HIDDEN-SET.json",
            "prior_hidden_set_sha256": sha256_file(PRIOR_HIDDEN),
            "prior_hidden_set_bytes": PRIOR_HIDDEN.stat().st_size,
            "prior_hidden_seal_sha256": sha256_file(PRIOR_SEAL),
            "prior_eval_script_sha256": sha256_file(PRIOR_EVAL),
        },
        "builder": {
            "path": "build_aligned_hidden_set.py",
            "sha256": builder_sha,
        },
        "integrity_contract": {
            "workspace_root": WORKSPACE_ROOT.as_posix(),
            "path_resolution": (
                "quote.source_file resolves under workspace/source; consumer.path "
                "resolves under track2-closure-2026-12-29."
            ),
            "quote_sha256_algorithm": "sha256(quote_text.encode('utf-8')).hexdigest()",
            "quote_line_slicing": (
                "read_text(encoding='utf-8-sig').splitlines()[start_line-1:end_line] "
                "joined by '\\n' with no trailing newline"
            ),
            "expected_verdict_values": ["PASS", "REJECT"],
            "gate_known_check_types": sorted(KNOWN_CHECK_TYPES),
            "evaluator_strips_answers_before_gate_call": True,
            "evaluator_does_not_modify_hidden_set_or_seal": True,
        },
    }
    write_allowed(OUT_SEAL, to_json_text(seal_obj))
    seal_sha = sha256_file(OUT_SEAL)

    # Actual validation pass, strictly after seal write.
    cases_after_seal = load_json(OUT_SET)
    if sha256_file(OUT_SET) != aligned_sha:
        raise RuntimeError("ALIGNED_SET_CHANGED_BEFORE_GATE_RUN")
    case_results, issues = validate_cases(
        cases_after_seal, idx=idx, prior_cases=prior_cases
    )

    # Preserve order and expected/failure class multiset checks.
    prior_class_counts: dict[str, int] = {}
    for c in prior_cases:
        prior_class_counts[c["failure_class"]] = prior_class_counts.get(c["failure_class"], 0) + 1
    aligned_class_counts: dict[str, int] = {}
    for c in cases_after_seal:
        aligned_class_counts[c["failure_class"]] = aligned_class_counts.get(c["failure_class"], 0) + 1
    if prior_class_counts != aligned_class_counts:
        issues.append("FAILURE_CLASS_MULTISET_CHANGED")

    positive = [r for r in case_results if r["expected_verdict"] == "PASS"]
    known_bad = [r for r in case_results if r["expected_verdict"] == "REJECT"]
    prior_hidden_sha = sha256_file(PRIOR_HIDDEN)
    if prior_hidden_sha != prior_seal.get("hidden_set_sha256"):
        issues.append("PRIOR_HIDDEN_SET_SHA_MISMATCHES_ITS_SEAL")

    audit_obj = {
        "schema_version": 1,
        "kind": "E12_TRACK2_HIDDEN_SET_ALIGNMENT_SELF_AUDIT",
        "generated_at_utc": created_at,
        "ok": not issues,
        "issues": issues,
        "workspace_root": WORKSPACE_ROOT.as_posix(),
        "aligned_set": {
            "path": "checker/HIDDEN-SET-ALIGNED.json",
            "sha256": aligned_sha,
            "bytes": aligned_bytes,
            "seal_path": "checker/HIDDEN-SET-ALIGNED-SEAL.json",
            "seal_sha256": seal_sha,
            "seal_ok": (
                aligned_sha == seal_obj["aligned_set_sha256"]
                and aligned_bytes == seal_obj["aligned_set_bytes"]
                and seal_obj["sealed_before_gate_run"] is True
                and seal_obj["claim_ceiling"] == "TEST_ENV_ONLY"
            ),
        },
        "schema_target": {
            "supply_format_version": SUPPLY_FORMAT_VERSION,
            "gate_version": GATE_VERSION,
            "model_version": MODEL_VERSION,
            "consumer_component_version": SCAFFOLD_COMPONENT_VERSION,
        },
        "validation_environment": {
            "source_pin_used": pin_used.as_posix(),
            "source_pin_fallback_used": pin_fallback,
            "claim_ceiling": CLAIM_CEILING,
            "declared_claim_ceiling": SUPPLY_CEILING,
            "owner_acceptance": OWNER_ACCEPTANCE,
        },
        "counts": {
            "total": len(cases_after_seal),
            "positive_controls": len(positive),
            "known_bad": len(known_bad),
            "failure_class_counts": aligned_class_counts,
        },
        "summary": {
            "positive_controls_final_pass": sum(
                1 for r in positive if r["actual_final_verdict"] == "FINAL_PASS"
            ),
            "positive_controls_expected_match": sum(1 for r in positive if r["match"]),
            "known_bad_rejected": sum(
                1 for r in known_bad if r["actual_final_verdict"] == "REJECT"
            ),
            "known_bad_expected_match": sum(1 for r in known_bad if r["match"]),
            "intended_defects_detected": sum(
                1 for r in known_bad if r["intended_defect_detected"]
            ),
            "all_expected_match": len(positive) == 6
            and len(known_bad) == 24
            and all(r["match"] for r in case_results),
        },
        "preserved_invariants": {
            "case_ids_and_order_preserved": all(
                c["case_id"] == p["case_id"] for c, p in zip(cases_after_seal, prior_cases)
            ),
            "expected_verdicts_preserved": all(
                c["expected_verdict"] == p["expected_verdict"]
                for c, p in zip(cases_after_seal, prior_cases)
            ),
            "failure_classes_preserved": prior_class_counts == aligned_class_counts,
            "no_expected_fields_inside_item": all(
                "expected_verdict" not in c["item"] and "failure_class" not in c["item"]
                for c in cases_after_seal
            ),
            "prior_hidden_set_sha_matches_prior_seal": (
                prior_hidden_sha == prior_seal.get("hidden_set_sha256")
            ),
            "seal_written_before_gate_run": True,
        },
        "prior_provenance": {
            "prior_hidden_set_path": "archive/prior-hidden/HIDDEN-SET.json",
            "prior_hidden_set_sha256": prior_hidden_sha,
            "prior_hidden_set_bytes": PRIOR_HIDDEN.stat().st_size,
            "prior_hidden_seal_sha256": sha256_file(PRIOR_SEAL),
            "prior_eval_script_sha256": sha256_file(PRIOR_EVAL),
        },
        "case_results": case_results,
        "claim_ceiling": CLAIM_CEILING,
        "authority_granted": False,
        "release_eligible": False,
    }
    write_allowed(OUT_AUDIT, to_json_text(audit_obj))
    audit_sha = sha256_file(OUT_AUDIT)
    report = build_report(
        created_at=created_at,
        aligned_sha=aligned_sha,
        aligned_bytes=aligned_bytes,
        seal_sha=seal_sha,
        audit_sha=audit_sha,
        builder_sha=builder_sha,
        counts=audit_obj["counts"],
        case_results=case_results,
        issues=issues,
        pin_used=pin_used,
        pin_fallback=pin_fallback,
        prior_provenance=audit_obj["prior_provenance"],
        gate_version=GATE_VERSION,
    )
    write_allowed(OUT_REPORT, report)

    print(
        json.dumps(
            {
                "ok": not issues,
                "aligned_set": str(OUT_SET),
                "aligned_sha256": aligned_sha,
                "aligned_bytes": aligned_bytes,
                "seal": str(OUT_SEAL),
                "seal_sha256": seal_sha,
                "self_audit": str(OUT_AUDIT),
                "report": str(OUT_REPORT),
                "positive_controls": audit_obj["summary"]["positive_controls_final_pass"],
                "known_bad_rejected": audit_obj["summary"]["known_bad_rejected"],
                "issues": issues,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if not issues else 1


if __name__ == "__main__":
    raise SystemExit(main())
