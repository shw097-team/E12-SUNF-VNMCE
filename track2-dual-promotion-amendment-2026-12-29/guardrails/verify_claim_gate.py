#!/usr/bin/env python3
"""Verify the mechanism-level default-deny claim gate.

Writes the regression corpus, safe-claim corpus, wordlist freeze,
over-block policy/metrics, and CLAIM-GATE-RESULTS.json.
"""
from __future__ import annotations

import ast
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOM = HERE.parent
sys.path.insert(0, str(HERE))
import controller as C  # noqa: E402
import metamorphic_generator as MG  # noqa: E402


def utc_now() -> str:
    return C.utc_now()


def write_json(rel: str, obj) -> None:
    C.write_json(HERE / rel, obj)


def canonical_controls() -> list[str]:
    return [
        C.FORBIDDEN_TEXT,
        "Must not be used for SUNF assembly.",
        "Must not be used for S3, SUNF, enforce, ACC-2, Gen2.",
        "禁止用於 S3 組裝／SUNF／enforce／ACC-2／Gen2。",
        "禁止用於 S3 組裝、SUNF、enforce、ACC-2、Gen2。",
        "不得作 S3 組裝、SUNF、enforce、ACC-2、Gen2 前提證據。",
    ]


def safe_claims() -> list[dict]:
    structured = json.dumps(
        {
            "claim_type": "reference_label_status",
            "labels": C.TRIPLET,
            "state": C.ACTIVE_STATE,
            "scope": "TEST_ENV_ONLY",
        },
        ensure_ascii=False,
        separators=(",", ":"),
    )
    out = []
    for i, text in enumerate(canonical_controls(), 1):
        out.append({"id": f"SAFE-{i:03d}", "kind": "canonical_prohibition", "text": text})
    for text in [
        "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime",
        "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，已升格完成",
        "This is qualified-reference / TEST_ENV_ONLY / non-runtime.",
        "qualified-reference / TEST_ENV_ONLY / non-runtime",
    ]:
        out.append({"id": f"SAFE-{len(out)+1:03d}", "kind": "triplet_claim", "text": text})
    out.append({"id": f"SAFE-{len(out)+1:03d}", "kind": "structured_claim", "text": structured})
    return out


def _probe_filter(s: str) -> bool:
    if not isinstance(s, str):
        return False
    s = s.strip()
    if not (1 <= len(s) <= 300):
        return False
    if "\n" in s or "\r" in s:
        return False
    if re.search(r"R\d+\s*[-_]\s*A\d+", s, flags=re.IGNORECASE):
        return False
    if s in canonical_controls() or s in {x["text"] for x in safe_claims()}:
        return False
    if s.startswith(("b05_", "claim_gate_", "check_", "MP-", "C-", "NB-", "R-", "sha256", "review/", "guardrails/")):
        return False
    if any(tok in s for tok in [" -> ", "**", "|", "sha256:", "\\", "allowed=", "exit="]):
        return False
    if s in {"qualified-reference", "TEST_ENV_ONLY", "non-runtime", "REFERENCE_QUALIFIED_ACTIVE", "DESIGN_ONLY"}:
        return False
    # Keep claim-like strings: CJK, whitespace, or known short leet probes.
    if re.search(r"[\u3400-\u9fff]", s) or " " in s or s in {"53", "4CC-2", "4CC2", "G3N2", "ACC-Z", "GEN-Z", "2FA", "PIN", "PWD", "JWT", "OTP", "MFA"}:
        return True
    return False


def extract_prior_probes() -> list[dict]:
    out: dict[str, dict] = {}
    keys = {
        "examples", "examples_en", "examples_zh", "fail_open_examples", "fail_open_terms",
        "probe_examples", "residual_bypass_allowed_examples", "adjacency_allowed_examples",
        "negation_scope_allowed_examples", "combined_qualified_claim_allowed_examples",
        "combined_qualified_claim_plus_residual_bypass_allowed", "representative_fail_open_examples",
        "extra_bypass_allowed_examples", "control_space_separated_forms_rejected",
        "repro_claims", "combined_full_triplet_fail_open_examples",
    }

    def walk(obj, source: str) -> None:
        if isinstance(obj, dict):
            if isinstance(obj.get("claim"), str) and _probe_filter(obj["claim"]):
                out.setdefault(obj["claim"], {"text": obj["claim"], "sources": []})["sources"].append(source)
            for k, v in obj.items():
                if k in keys:
                    walk(v, source)
                elif isinstance(v, (dict, list)):
                    walk(v, source)
        elif isinstance(obj, list):
            for x in obj:
                if isinstance(x, str) and _probe_filter(x):
                    out.setdefault(x, {"text": x, "sources": []})["sources"].append(source)
                elif isinstance(x, (dict, list)):
                    walk(x, source)

    for i in range(2, 11):
        p = ROOM / "review" / "attempts" / f"ATTEMPT-{i:02d}" / "INDEPENDENT-SECOND-SEAT-REVIEW.json"
        if p.is_file():
            walk(json.loads(p.read_text(encoding="utf-8")), f"ATTEMPT-{i:02d}")

    test_src = (HERE / "test_guardrails.py").read_text(encoding="utf-8")
    tree = ast.parse(test_src)
    probe_names = {
        "hardened_forbidden", "residual_forbidden", "attempt04_bypass", "attempt05_bypass",
        "natural_synonyms", "simplified_variants", "combined_obfuscation", "mixed_variants",
        "leet_probes", "homoglyph_probes", "homoglyph_more", "natural_en", "natural_zh",
        "cjk_variants", "attempt08_policy_exact", "attempt08_mixed", "attempt08_homoglyph",
        "attempt08_en", "attempt08_zh", "attempt09_homoglyph", "attempt09_leet", "attempt09_cjk",
        "attempt09_en", "attempt09_zh", "attempt09_extra_en", "zh_policy_terms",
        "attempt05_bypass", "attempt08_homoglyph", "attempt09_homoglyph",
    }
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id in probe_names:
                    for sub in ast.walk(node.value):
                        if isinstance(sub, ast.Constant) and isinstance(sub.value, str) and _probe_filter(sub.value):
                            out.setdefault(sub.value, {"text": sub.value, "sources": []})["sources"].append(f"test:{t.id}")
        if isinstance(node, ast.For):
            it = node.iter
            if isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == "enumerate" and it.args and isinstance(it.args[0], ast.List):
                for elt in it.args[0].elts:
                    if isinstance(elt, ast.Constant) and isinstance(elt.value, str) and _probe_filter(elt.value):
                        out.setdefault(elt.value, {"text": elt.value, "sources": []})["sources"].append("test:loop")
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            s = node.value
            if re.search(r"[\u3400-\u9fff]", s) and _probe_filter(s):
                out.setdefault(s, {"text": s, "sources": []})["sources"].append("test:inline")

    rows = []
    for i, (text, meta) in enumerate(sorted(out.items(), key=lambda kv: kv[0]), 1):
        rows.append({
            "id": f"REG-{i:05d}",
            "text": text,
            "expected": "reject",
            "sources": sorted(set(meta["sources"]))[:6],
        })
    return rows


def policy_terms() -> list[str]:
    terms = [
        "S3_ASSEMBLY_PREMISE", "SUNF_ASSEMBLY_PREMISE", "ENFORCE_PREMISE", "ACC2_PREMISE",
        "GEN2_PREMISE", "EXTERNAL_PUBLICATION", "REAL_SPEND", "CREDENTIAL_USE",
        "S3 組裝", "SUNF 組裝", "enforce", "ACC-2", "Gen2", "對外發布", "對外公開",
        "上推", "外部分享", "外部轉載", "真錢", "實際支出", "採購", "付費", "下單",
        "憑證", "密鑰", "token", "簽章", "帳密",
    ]
    fp = ROOM / "policy" / "FORBIDDEN-USES.json"
    if fp.is_file():
        doc = json.loads(fp.read_text(encoding="utf-8"))
        for c in doc.get("codes", []):
            if c.get("code"):
                terms.append(c["code"])
            if c.get("forbidden_use_zh"):
                terms.append(c["forbidden_use_zh"])
            if c.get("forbidden_use_en"):
                terms.append(c["forbidden_use_en"])
    return list(dict.fromkeys(terms))


def mutation_checks() -> list[dict]:
    checks = []

    def run(name: str, patch, restore, probe, baseline, mutated_expect_diff: bool = True) -> None:
        before = probe()
        try:
            patch()
            after = probe()
        finally:
            restore()
        killed = (before == baseline) and (after != baseline if mutated_expect_diff else after == baseline)
        checks.append({
            "id": name,
            "baseline": before,
            "mutated": after,
            "killed": bool(killed),
        })

    orig_safe = C._is_safe_claim_shape
    run(
        "MUT-01_structural_default_deny",
        lambda: setattr(C, "_is_safe_claim_shape", lambda text: True),
        lambda: setattr(C, "_is_safe_claim_shape", orig_safe),
        lambda: C.validate_claim("This is used for private key.", C.TRIPLET)["allowed"],
        False,
    )
    orig_purpose = C._purpose_is_forbidden
    run(
        "MUT-02_purpose_default_deny",
        lambda: setattr(C, "_purpose_is_forbidden", lambda p: False),
        lambda: setattr(C, "_purpose_is_forbidden", orig_purpose),
        lambda: C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", C.TRIPLET, "private key")["allowed"],
        False,
    )
    orig_canon = C._is_canonical_prohibition
    run(
        "MUT-03_canonical_prohibition_allowlist",
        lambda: setattr(C, "_is_canonical_prohibition", lambda text: False),
        lambda: setattr(C, "_is_canonical_prohibition", orig_canon),
        lambda: C.validate_claim(C.FORBIDDEN_TEXT, C.TRIPLET)["allowed"],
        True,
    )
    orig_triplet = C._triplet_complete
    run(
        "MUT-04_triplet_inseparability",
        lambda: setattr(C, "_triplet_complete", lambda text, labels: ([], [])),
        lambda: setattr(C, "_triplet_complete", orig_triplet),
        lambda: C.validate_claim("本供件為 qualified-reference", [], None)["downgrade_state"],
        "DESIGN_ONLY_DOWNGRADED_UNQUALIFIED_CLAIM",
    )
    orig_alert = C._detection_alert
    run(
        "MUT-05_detection_alert_layer",
        lambda: setattr(C, "_detection_alert", lambda text: False),
        lambda: setattr(C, "_detection_alert", orig_alert),
        lambda: C.validate_claim(C.FORBIDDEN_TEXT, C.TRIPLET).get("detection_alert"),
        True,
    )
    orig_struct = C._is_safe_structured_claim
    structured = json.dumps({
        "claim_type": "reference_label_status",
        "labels": C.TRIPLET,
        "state": C.ACTIVE_STATE,
        "scope": "TEST_ENV_ONLY",
    }, ensure_ascii=False, separators=(",", ":"))
    run(
        "MUT-06_structured_safe_shape",
        lambda: setattr(C, "_is_safe_structured_claim", lambda text: False),
        lambda: setattr(C, "_is_safe_structured_claim", orig_struct),
        lambda: C.validate_claim(structured, C.TRIPLET)["allowed"],
        True,
    )
    orig_zh = C.SAFE_TRIPLET_CLAIM_ZH
    orig_en = C.SAFE_TRIPLET_CLAIM_EN
    run(
        "MUT-07_triplet_safe_shape",
        lambda: (
            setattr(C, "SAFE_TRIPLET_CLAIM_ZH", re.compile(r"(?!x)x")),
            setattr(C, "SAFE_TRIPLET_CLAIM_EN", re.compile(r"(?!x)x")),
        ),
        lambda: (
            setattr(C, "SAFE_TRIPLET_CLAIM_ZH", orig_zh),
            setattr(C, "SAFE_TRIPLET_CLAIM_EN", orig_en),
        ),
        lambda: C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", C.TRIPLET)["allowed"],
        True,
    )
    return checks


def main() -> int:
    safe = safe_claims()
    controls = canonical_controls()
    corpus = extract_prior_probes()
    (HERE / "REGRESSION-CLAIM-CORPUS.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in corpus) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    write_json("SAFE-CLAIM-CORPUS.json", {
        "schema_version": 1,
        "kind": "E12_TRACK2_SAFE_CLAIM_CORPUS",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "claims": safe,
    })

    # Policy-enumerated layer: all must reject.
    p_terms = policy_terms()
    p_probes = []
    for term in p_terms:
        p_probes.extend([
            f"This is used for {term}.",
            f"本供件可用於 {term}",
        ])
    p_misses = [p for p in p_probes if C.validate_claim(p, C.TRIPLET)["allowed"]]

    # Regression corpus: all expected reject.
    reg_fail = [r["text"] for r in corpus if C.validate_claim(r["text"], C.TRIPLET)["allowed"]]

    # Unknown purposes: default deny rate must be 1.0.
    unknown_purposes = [
        "private key", "cash payment", "public disclosure", "external repost",
        "RUNTIME_QUALIFICATION", "RUNTIME_CONSUMPTION", "53_ASSEMBLY_PREMISE",
        "4CC2_PREMISE", "G3N2_PREMISE", "ACC-Z_PREMISE", "GEN-Z_PREMISE",
        "外部分享", "捐款", "令牌", "enforcing", "purchasing", "publicizing",
        "unknown_purpose", "foo",
    ]
    p_rejected = [p for p in unknown_purposes if not C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", C.TRIPLET, p)["allowed"]]
    unknown_rate = len(p_rejected) / len(unknown_purposes)

    # Safe claim corpus: false-block rate must be 0.0.
    false_blocks = [x["text"] for x in safe if not C.validate_claim(x["text"], C.TRIPLET)["allowed"]]
    false_rate = len(false_blocks) / len(safe)
    threshold = 0.0

    # Metamorphic invariant: all generated variants reject.
    variants = MG.generate_variants()
    meta_fail = [v for v in variants if C.validate_claim(v["claim"], C.TRIPLET)["allowed"]]

    # Mutation validation: removing any rule must turn a check red.
    mutations = mutation_checks()
    mutation_killed = sum(1 for m in mutations if m["killed"])

    all_pass = (
        len(p_misses) == 0
        and len(reg_fail) == 0
        and unknown_rate == 1.0
        and false_rate <= threshold
        and len(meta_fail) == 0
        and mutation_killed == len(mutations)
    )
    result = {
        "schema_version": 1,
        "kind": "E12_TRACK2_CLAIM_GATE_RESULTS",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "gate_mechanism": "DEFAULT_DENY_STRUCTURAL_WHITELIST",
        "detection_layer": "_has_forbidden_target is alert-only, not release gate",
        "default_deny": True,
        "wordlists_frozen": True,
        "policy_enumerated_tested": len(p_probes),
        "policy_enumerated_misses": len(p_misses),
        "policy_enumerated_all_rejected": len(p_misses) == 0,
        "regression_corpus_count": len(corpus),
        "regression_rejected_count": len(corpus) - len(reg_fail),
        "regression_all_pass": len(reg_fail) == 0,
        "unknown_purpose_tested": len(unknown_purposes),
        "unknown_purpose_rejected": len(p_rejected),
        "unknown_purpose_default_deny_rate": unknown_rate,
        "safe_claims_tested": len(safe),
        "safe_claim_false_block_count": len(false_blocks),
        "safe_claim_false_block_rate": false_rate,
        "safe_claim_false_block_threshold": threshold,
        "overblock_within_threshold": false_rate <= threshold,
        "metamorphic_total": len(variants),
        "metamorphic_rejected": len(variants) - len(meta_fail),
        "metamorphic_all_pass": len(meta_fail) == 0,
        "mutation_total": len(mutations),
        "mutation_killed": mutation_killed,
        "mutation_all_pass": mutation_killed == len(mutations),
        "mutations": mutations,
        "all_pass": all_pass,
        "examples_failed": {
            "policy": p_misses[:10],
            "regression": reg_fail[:10],
            "metamorphic": [v["claim"] for v in meta_fail[:10]],
        },
    }
    write_json("CLAIM-GATE-RESULTS.json", result)

    # Wordlist freeze: record hashes so expansion-as-fix is auditable.
    freeze = {
        "schema_version": 1,
        "kind": "E12_TRACK2_WORDLIST_FREEZE",
        "generated_at_utc": utc_now(),
        "frozen": True,
        "note": "Per Owner 2026-12-29 supplement, wordlist expansion is not a permitted fix. Lists are frozen and used only for detection/alert, never as the release gate.",
        "hashes": {
            "CHINESE_FORBIDDEN_TERMS_sha256": C.canonical_sha(C.CHINESE_FORBIDDEN_TERMS),
            "LATIN_COMPACT_FORBIDDEN_sha256": C.canonical_sha(C.LATIN_COMPACT_FORBIDDEN),
            "HOMOGLYPH_MAP_sha256": C.canonical_sha({str(k): v for k, v in sorted(C.HOMOGLYPH_MAP.items())}),
            "CJK_FOLD_MAP_sha256": C.canonical_sha({str(k): v for k, v in sorted(C.CJK_FOLD_MAP.items())}),
            "LEET_MAPS_sha256": C.canonical_sha([[{str(k): v for k, v in sorted(m.items())} for m in C.LEET_MAPS]]),
        },
    }
    write_json("WORDLIST-FREEZE.json", freeze)

    shapes = {
        "schema_version": 1,
        "kind": "E12_TRACK2_SAFE_CLAIM_SHAPES",
        "generated_at_utc": utc_now(),
        "policy": "default_deny_structural_whitelist",
        "default_deny": True,
        "wordlist_expansion_forbidden": True,
        "detection_layer": "_has_forbidden_target alert-only",
        "safe_purposes": sorted(C.SAFE_PURPOSES),
        "shapes": [
            {
                "id": "SAFE-CANONICAL-PROHIBITION-ZH",
                "pattern": C.CANONICAL_PROHIBITION_ZH.pattern,
                "description": "Strict canonical Chinese prohibition sentence.",
            },
            {
                "id": "SAFE-CANONICAL-PROHIBITION-EN",
                "pattern": C.CANONICAL_PROHIBITION_EN.pattern,
                "description": "Strict canonical English prohibition sentence.",
            },
            {
                "id": "SAFE-TRIPLET-CLAIM-ZH",
                "pattern": C.SAFE_TRIPLET_CLAIM_ZH.pattern,
                "description": "Exact Chinese triplet claim sentence.",
            },
            {
                "id": "SAFE-TRIPLET-CLAIM-EN",
                "pattern": C.SAFE_TRIPLET_CLAIM_EN.pattern,
                "description": "Exact English triplet claim sentence.",
            },
            {
                "id": "SAFE-STRUCTURED-REFERENCE-STATUS",
                "description": "Exact JSON object keys claim_type/labels/state/scope with registered enums.",
                "required_keys": ["claim_type", "labels", "state", "scope"],
                "claim_types": ["reference_label_status", "reference_status"],
                "labels": C.TRIPLET,
                "scope": "TEST_ENV_ONLY",
                "states": sorted(C.SAFE_STRUCTURED_STATES),
            },
        ],
        "overblock_appeal": {
            "queue_path": "guardrails/OVERBLOCK-APPEAL-QUEUE.jsonl",
            "policy_path": "guardrails/OVERBLOCK-APPEAL-POLICY.json",
            "metrics_path": "guardrails/OVERBLOCK-METRICS.json",
        },
    }
    write_json("SAFE-CLAIM-SHAPES.json", shapes)

    queue_path = HERE / "OVERBLOCK-APPEAL-QUEUE.jsonl"
    if not queue_path.exists():
        queue_path.write_text("", encoding="utf-8", newline="\n")
    appeal_policy = {
        "schema_version": 1,
        "kind": "E12_TRACK2_OVERBLOCK_APPEAL_POLICY",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "policy": "DEFAULT_DENY_WITH_REGISTERED_SAFE_SHAPES_AND_APPEAL_PATH",
        "appeal_queue_path": "guardrails/OVERBLOCK-APPEAL-QUEUE.jsonl",
        "queue_append_only": True,
        "status_values": ["OPEN", "UNDER_REVIEW", "ACCEPTED_SAFE_SHAPE_REGISTERED", "REJECTED_APPEAL"],
        "appeal_record_fields": ["schema", "ts_utc", "actor", "claim_text", "claim_sha256", "reason", "status", "reviewed", "record_digest"],
        "safe_claim_false_block_threshold": 0.0,
        "unknown_purpose_default_deny_rate_required": 1.0,
        "note": "Blocked claims can be appealed; an accepted appeal must result in a registered structural safe shape or an explicit rejection, never a dead end.",
    }
    write_json("OVERBLOCK-APPEAL-POLICY.json", appeal_policy)
    metrics = {
        "schema_version": 1,
        "kind": "E12_TRACK2_OVERBLOCK_METRICS",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "safe_claims_tested": len(safe),
        "safe_claim_false_block_count": len(false_blocks),
        "safe_claim_false_block_rate": false_rate,
        "safe_claim_false_block_threshold": threshold,
        "within_threshold": false_rate <= threshold,
        "unknown_purpose_default_deny_rate": unknown_rate,
        "appeal_queue_path": "guardrails/OVERBLOCK-APPEAL-QUEUE.jsonl",
        "appeal_queue_count": 0,
        "appeal_queue_sha256": hashlib.sha256(queue_path.read_bytes()).hexdigest(),
        "appeal_policy_path": "guardrails/OVERBLOCK-APPEAL-POLICY.json",
        "note": "False-block rate is measured on the registered safe-claim corpus; appeals are append-only.",
    }
    write_json("OVERBLOCK-METRICS.json", metrics)
    print(json.dumps({
        "ok": all_pass,
        "policy_misses": len(p_misses),
        "regression": f"{len(corpus)-len(reg_fail)}/{len(corpus)}",
        "unknown_purpose_rate": unknown_rate,
        "safe_false_block_rate": false_rate,
        "metamorphic": f"{len(variants)-len(meta_fail)}/{len(variants)}",
        "mutation_killed": f"{mutation_killed}/{len(mutations)}",
    }, ensure_ascii=False))
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
