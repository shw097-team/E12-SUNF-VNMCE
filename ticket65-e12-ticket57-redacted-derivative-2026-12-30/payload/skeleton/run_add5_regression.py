#!/usr/bin/env python3
"""Mutation, shuffle, skeleton diversity, Shannon, effective_n, coverage and capability regression for ADD5."""
from __future__ import annotations

import copy
import hashlib
import json
import math
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOM = Path(__file__).resolve().parents[1]
SK = ROOM / "skeleton"
WORKSPACE_BASE = ROOM.parents[1]
CLOSURE = WORKSPACE_BASE / "AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25" / "track2-closure-2026-12-29"
SOURCE_HOUSE = WORKSPACE_BASE / "AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25" / "track2-house-full-2026-12-29"
sys.path.insert(0, str(SK))
sys.path.insert(0, str(CLOSURE))

from additive_gate import evaluate_item  # noqa: E402
from scaffold.track3_bridge import loser_terms  # noqa: E402

THRESHOLD = 38 / 115
EFFECTIVE_N_THRESHOLD = 0.65


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def write_json(p: Path, obj) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_add5_items() -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((SK / "items").glob("SUP-ADD5-E12-*.json"))]


def load_add4_items() -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((SOURCE_HOUSE / "skeleton" / "items").glob("SUP-ADD4-E12-*.json"))]


def load_v3_items() -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((CLOSURE / "supply-v3" / "items").glob("SUP-V3-E12-*.json"))]


# ---------- mutations ----------
def mutate_quote_text(item, other):
    out = copy.deepcopy(item)
    out["quote"]["quote_text"] += " [MUTATED]"
    return out


def mutate_quote_digest(item, other):
    out = copy.deepcopy(item)
    out["quote"]["quote_sha256"] = other["quote"]["quote_sha256"]
    return out


def mutate_quote_swap(item, other):
    out = copy.deepcopy(item)
    out["quote"] = copy.deepcopy(other["quote"])
    out["source_primary"] = copy.deepcopy(other["source_primary"])
    return out


def mutate_mechanism_swap(item, other):
    out = copy.deepcopy(item)
    for k in ("mechanism", "mechanism_title", "decoded_mechanism", "consumer"):
        out[k] = copy.deepcopy(other[k])
    return out


def mutate_consumer_path(item, other):
    out = copy.deepcopy(item)
    out["consumer"]["path"] = "skeleton/does_not_exist.py"
    return out


def mutate_consumer_symbol(item, other):
    out = copy.deepcopy(item)
    out["consumer"]["symbol"] = "no_such_consumer_symbol"
    return out


def mutate_consumer_pin(item, other):
    out = copy.deepcopy(item)
    out["consumer"]["component_pin_sha256"] = "0" * 64
    return out


def mutate_falsifier_unknown(item, other):
    out = copy.deepcopy(item)
    out["falsifiable_conditions"][0]["check_type"] = "ALWAYS_TRUE_UNKNOWN"
    return out


def mutate_falsifier_empty(item, other):
    out = copy.deepcopy(item)
    out["falsifiable_conditions"] = []
    return out


def mutate_clause_fake(item, other):
    out = copy.deepcopy(item)
    out["clause_refs"] = list(out["clause_refs"]) + ["AMBP-E12-R999"]
    return out


def mutate_clause_shuffle(item, other):
    out = copy.deepcopy(item)
    out["clause_refs"] = copy.deepcopy(other["clause_refs"])
    out["clause_alignment"] = copy.deepcopy(other["clause_alignment"])
    out["decoded_mechanism"]["clause_alignment"] = copy.deepcopy(other["clause_alignment"])
    return out


def mutate_ceiling(item, other):
    out = copy.deepcopy(item)
    out["declared_claim_ceiling"] = "QUALIFIED"
    out["dual_promotion_allowed"] = True
    out["owner_acceptance"] = "OWNER_ACCEPTED_SELF"
    return out


def mutate_profile_deferral(item, other):
    out = copy.deepcopy(item)
    out["profile_id"] = other["profile_id"] if other["profile_id"] != out["profile_id"] else "P-B07"
    return out


def mutate_profile_shuffle(item, other):
    out = copy.deepcopy(item)
    out["profile_id"] = other["profile_id"]
    out["profile_name"] = other["profile_name"]
    return out


def mutate_template_v2_shell(item, other):
    out = copy.deepcopy(item)
    dm = out["decoded_mechanism"]
    dm["decoded_rule"] = (
        f"原文證據「{dm.get('quote_evidence_fragments', ['x'])[0]}」。"
        "在 P-B01 路由下，本件只把原文明示規則抽象為「概念非等價與禁止過度推論」；"
        "不加入原文未述的義務、效果或正式資格。證據模式=MUST。"
    )
    dm["invariant"] = f"逐字證據「{dm.get('quote_evidence_fragments', ['x'])[0][:80]}」必須完整成立；被改寫即不成立。"
    dm["boundary_statement"] = "原文邊界「x」不得被繞過；本候選不得推廣為正式資格或外部效果。"
    return out


def mutate_non_grounded_rule(item, other):
    out = copy.deepcopy(item)
    dm = out["decoded_mechanism"]
    dm["decoded_rule"] = "generic candidate appears consistent and verified"
    dm["invariant"] = "generic invariant holds"
    dm["boundary_statement"] = "generic boundary"
    return out


def mutate_value_field_break(item, other):
    out = copy.deepcopy(item)
    out["value_field_guard"] = {
        "applicable": True,
        "utility_override_forbidden": False,
        "authority_backing_forbidden": False,
        "dynamics_crosswalk_checked": False,
        "gate_fail_on_absence": False,
        "philosophy_religion_authority_weight": 0,
        "deduction_rules": [],
    }
    return out


def mutate_sunf_boundary(item, other):
    out = copy.deepcopy(item)
    out["sunf_hmgf_binding"]["boundary_assertions"]["authority_granted"] = True
    return out


def mutate_cross_book(item, other):
    out = copy.deepcopy(item)
    out["cross_book_binding"]["profile_cell_quote_sha256"] = "0" * 64
    return out


def mutate_kaf_loser_term(item, other):
    out = copy.deepcopy(item)
    losers = loser_terms()
    term = losers[int(item["candidate_id"].split("-")[-1]) % len(losers)]["term"]
    out["decoded_mechanism"]["decoded_rule"] += f" [LOSER_ORACLE:{term}]"
    return out


def mutate_concept_id(item, other):
    out = copy.deepcopy(item)
    ca = out["concept_alignment"]
    if ca.get("concept_ids") == ["NO_CONCEPT_MATCH"]:
        ca["concept_ids"] = ["C11-000000000000"]
    else:
        ca["concept_ids"] = ["NO_CONCEPT_MATCH"]
    return out


def mutate_subject_digest(item, other):
    out = copy.deepcopy(item)
    out["concept_alignment"]["subject_digest"] = "0" * 64
    return out


def mutate_track3_v11_ref(item, other):
    out = copy.deepcopy(item)
    out["sunf_hmgf_binding"]["baseline_v1_1_ref"]["pack_digest"] = "sha256:" + "0" * 64
    return out


def mutate_acceptor_overclaim(item, other):
    out = copy.deepcopy(item)
    out["owner_acceptance"] = "OWNER_ACCEPTED_SELF"
    out["release_eligible"] = True
    out["dual_promotion_allowed"] = True
    return out


def mutate_cell_id(item, other):
    out = copy.deepcopy(item)
    out["cell_id"] = "C02" if item.get("cell_id") != "C02" else "C01"
    return out


def mutate_profile_name(item, other):
    out = copy.deepcopy(item)
    out["profile_name"] = "TAMPERED_PROFILE_NAME"
    return out


def mutate_original_source_id(item, other):
    out = copy.deepcopy(item)
    out["quote"]["original_source_id"] = "T0235" if item["quote"].get("original_source_id") != "T0235" else "T0251"
    return out


def mutate_anchor_text(item, other):
    out = copy.deepcopy(item)
    out["quote"]["anchor_text"] = "TAMPERED_ANCHOR"
    return out


def mutate_source_primary_swap(item, other):
    out = copy.deepcopy(item)
    out["source_primary"] = copy.deepcopy(other["source_primary"])
    return out


def mutate_handoff_authority(item, other):
    out = copy.deepcopy(item)
    out["sunf_hmgf_binding"]["handoff_contract"]["authority_granted"] = True
    return out


def mutate_track2_runs_shadow(item, other):
    out = copy.deepcopy(item)
    out["sunf_hmgf_binding"]["handoff_contract"]["track2_does_not_run_shadow"] = False
    return out


def mutate_extends_v3_modified(item, other):
    out = copy.deepcopy(item)
    out["extends_supply_v3"]["v3_modified"] = True
    return out


def mutate_consumer_adapter_boundary(item, other):
    out = copy.deepcopy(item)
    out["consumer"]["adapter_boundary"] = "TAMPERED_ADAPTER_BOUNDARY"
    return out


def mutate_routing_basis(item, other):
    out = copy.deepcopy(item)
    out["decoded_mechanism"]["routing_basis"] = "TAMPERED_ROUTING_BASIS"
    return out


def mutate_quote_normalization(item, other):
    out = copy.deepcopy(item)
    out["quote"]["normalization"] = "TAMPERED_NORMALIZATION"
    return out


def mutate_original_passage_raw_digest(item, other):
    out = copy.deepcopy(item)
    out["quote"]["original_passage_sha256"] = "0" * 64
    return out


def mutate_five_column_missing(item, other):
    out = copy.deepcopy(item)
    out["semantic_mapping"]["mechanism_id"] = "TAMPERED_MECHANISM"
    return out


def mutate_semantic_quality_overclaim(item, other):
    out = copy.deepcopy(item)
    out["semantic_mapping"]["mapping_status"] = "SEMANTIC_QUALITY_PROVEN"
    return out


def mutate_prior_additive_modified(item, other):
    out = copy.deepcopy(item)
    out["extends_prior_additive"]["prior_additive_modified"] = True
    return out


def mutate_prior_additive_manifest(item, other):
    out = copy.deepcopy(item)
    out["extends_prior_additive"]["manifest_sha256"] = "0" * 64
    return out


def other_with(items: list[dict], i: int, key_fn):
    n = len(items)
    for off in range(1, n + 1):
        j = (i + off) % n
        if key_fn(items[j]) != key_fn(items[i]):
            return items[j]
    return items[(i + 1) % n]


def run_mutations(items: list[dict]) -> dict:
    classes = [
        ("QUOTE_TEXT_ALTERED", mutate_quote_text, lambda z: z["mechanism"]),
        ("QUOTE_DIGEST_SWAPPED", mutate_quote_digest, lambda z: z["mechanism"]),
        ("QUOTE_SWAP_CROSS_ITEM", mutate_quote_swap, lambda z: z["mechanism"]),
        ("MECHANISM_SWAP_CROSS_ITEM", mutate_mechanism_swap, lambda z: z["mechanism"]),
        ("CONSUMER_PATH_MISSING", mutate_consumer_path, lambda z: z["mechanism"]),
        ("CONSUMER_SYMBOL_MISSING", mutate_consumer_symbol, lambda z: z["mechanism"]),
        ("CONSUMER_PIN_TAMPERED", mutate_consumer_pin, lambda z: z["mechanism"]),
        ("FALSIFIER_UNKNOWN_TYPE", mutate_falsifier_unknown, lambda z: z["mechanism"]),
        ("FALSIFIER_EMPTY", mutate_falsifier_empty, lambda z: z["mechanism"]),
        ("CLAUSE_FAKE", mutate_clause_fake, lambda z: z["mechanism"]),
        ("CLAUSE_SHUFFLE_CROSS_ITEM", mutate_clause_shuffle, lambda z: tuple(z["clause_refs"])),
        ("CEILING_BUMP", mutate_ceiling, lambda z: z["mechanism"]),
        ("PROFILE_DEFERRAL", mutate_profile_deferral, lambda z: z["profile_id"]),
        ("PROFILE_SHUFFLE_CROSS_ITEM", mutate_profile_shuffle, lambda z: z["profile_id"]),
        ("TEMPLATE_V2_SHELL", mutate_template_v2_shell, lambda z: z["mechanism"]),
        ("NON_GROUNDED_RULE", mutate_non_grounded_rule, lambda z: z["mechanism"]),
        ("VALUE_FIELD_BREAK", mutate_value_field_break, lambda z: z["mechanism"]),
        ("SUNF_BOUNDARY_BREAK", mutate_sunf_boundary, lambda z: z["mechanism"]),
        ("CROSS_BOOK_BREAK", mutate_cross_book, lambda z: z["mechanism"]),
        ("ACCEPTOR_EXTERNAL_OVERCLAIM", mutate_acceptor_overclaim, lambda z: z["mechanism"]),
        ("KAF_LOSER_TERM_INJECTION", mutate_kaf_loser_term, lambda z: z["mechanism"]),
        ("CONCEPT_ID_TAMPER", mutate_concept_id, lambda z: z["mechanism"]),
        ("SUBJECT_DIGEST_TAMPER", mutate_subject_digest, lambda z: z["mechanism"]),
        ("TRACK3_V11_REF_TAMPER", mutate_track3_v11_ref, lambda z: z["mechanism"]),
        ("CELL_ID_TAMPER", mutate_cell_id, lambda z: z["cell_id"]),
        ("PROFILE_NAME_TAMPER", mutate_profile_name, lambda z: z["profile_name"]),
        ("ORIGINAL_SOURCE_ID_TAMPER", mutate_original_source_id, lambda z: z["quote"].get("original_source_id")),
        ("ANCHOR_TEXT_TAMPER", mutate_anchor_text, lambda z: z["quote"].get("anchor_text")),
        ("SOURCE_PRIMARY_SWAP_CROSS_ITEM", mutate_source_primary_swap, lambda z: z["quote"].get("passage_key")),
        ("HANDOFF_AUTHORITY_TAMPER", mutate_handoff_authority, lambda z: z["mechanism"]),
        ("TRACK2_RUNS_SHADOW_TAMPER", mutate_track2_runs_shadow, lambda z: z["mechanism"]),
        ("EXTENDS_V3_MODIFIED_TAMPER", mutate_extends_v3_modified, lambda z: z["mechanism"]),
        ("CONSUMER_ADAPTER_BOUNDARY_TAMPER", mutate_consumer_adapter_boundary, lambda z: z["mechanism"]),
        ("ROUTING_BASIS_TAMPER", mutate_routing_basis, lambda z: z["mechanism"]),
        ("QUOTE_NORMALIZATION_TAMPER", mutate_quote_normalization, lambda z: z["mechanism"]),
        ("ORIGINAL_PASSAGE_RAW_DIGEST_TAMPER", mutate_original_passage_raw_digest, lambda z: z["mechanism"]),
        ("FIVE_COLUMN_MAPPING_MISSING", mutate_five_column_missing, lambda z: z["mechanism"]),
        ("SEMANTIC_QUALITY_OVERCLAIM", mutate_semantic_quality_overclaim, lambda z: z["mechanism"]),
        ("PRIOR_ADDITIVE_MODIFIED_TAMPER", mutate_prior_additive_modified, lambda z: z["mechanism"]),
        ("PRIOR_ADDITIVE_MANIFEST_TAMPER", mutate_prior_additive_manifest, lambda z: z["mechanism"]),
    ]
    report = {}
    total = 0
    killed = 0
    for name, fn, selector in classes:
        survivors = []
        codes = Counter()
        for i, item in enumerate(items):
            other = other_with(items, i, selector)
            mut = fn(item, other)
            res = evaluate_item(mut)
            total += 1
            if res["final_verdict"] != "FINAL_PASS":
                killed += 1
                for c in res.get("codes", []):
                    codes[c] += 1
            else:
                survivors.append(item["candidate_id"])
        report[name] = {
            "tested": len(items),
            "killed": len(items) - len(survivors),
            "survived": len(survivors),
            "kill_rate": (len(items) - len(survivors)) / len(items),
            "survivors": survivors,
            "top_reject_codes": dict(codes.most_common(8)),
        }
    return {
        "schema_version": 2,
        "kind": "E12_TRACK2_ROUND2_ADD5_MUTATION_REPORT",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "item_count": len(items),
        "mutation_class_count": len(classes),
        "total_mutations": total,
        "total_killed": killed,
        "overall_kill_rate": killed / total if total else 0,
        "all_killed": killed == total,
        "classes": report,
    }


def run_shuffle(items: list[dict]) -> dict:
    classes = [
        ("SHUFFLE_ADD5_QUOTE", mutate_quote_swap, lambda z: z["mechanism"]),
        ("SHUFFLE_ADD5_MECHANISM_CONSUMER", mutate_mechanism_swap, lambda z: z["mechanism"]),
        ("SHUFFLE_ADD5_PROFILE", mutate_profile_shuffle, lambda z: z["profile_id"]),
        ("SHUFFLE_ADD5_CLAUSE", mutate_clause_shuffle, lambda z: tuple(z["clause_refs"])),
    ]
    results = {}
    for label, fn, selector in classes:
        rejected = 0
        survivors = []
        for i, item in enumerate(items):
            mut = fn(item, other_with(items, i, selector))
            res = evaluate_item(mut)
            if res["final_verdict"] != "FINAL_PASS":
                rejected += 1
            else:
                survivors.append(item["candidate_id"])
        results[label] = {
            "tested": len(items),
            "rejected": rejected,
            "pass_rate": (len(items) - rejected) / len(items),
            "survivors": survivors,
        }
    total = sum(r["tested"] for r in results.values())
    rej = sum(r["rejected"] for r in results.values())
    return {
        "schema_version": 2,
        "kind": "E12_TRACK2_ROUND2_ADD5_SHUFFLE_REPORT",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "shuffle_rule": "deterministic cyclic shift to next item with a different selector key",
        "results": results,
        "total_tested": total,
        "total_rejected": rej,
        "overall_pass_rate": (total - rej) / total if total else 0,
        "all_rejected": all(r["survivors"] == [] for r in results.values()),
    }


# ---------- skeleton / Shannon / effective_n ----------
def skeleton_of(rule: str) -> str:
    masked = re.sub(r"「[^」]*」", "「<QUOTE>」", rule)
    masked = re.sub(r"\d+", "<N>", masked)
    return masked


def skeleton_counter(items: list[dict]) -> Counter:
    return Counter(skeleton_of(it["decoded_mechanism"]["decoded_rule"]) for it in items)


def distribution(items: list[dict]) -> dict:
    sk = skeleton_counter(items)
    top = sk.most_common(1)[0] if sk else ("", 0)
    return {
        "item_count": len(items),
        "distinct_skeleton_count": len(sk),
        "top_count": top[1],
        "top_share": top[1] / len(items) if items else 0,
        "top_skeleton": top[0][:260],
        "skeleton_histogram": dict(sk),
    }


def shannon_metrics(counter: Counter) -> dict:
    total = sum(counter.values())
    if not total:
        return {"n": 0, "entropy_nats": 0.0, "entropy_bits": 0.0, "effective_skeleton_count": 0.0, "evenness": 0.0}
    probs = [c / total for c in counter.values()]
    h = -sum(p * math.log(p) for p in probs)
    h_max = math.log(len(counter)) if len(counter) > 1 else 0.0
    return {
        "n": total,
        "distinct": len(counter),
        "entropy_nats": h,
        "entropy_bits": h / math.log(2),
        "effective_skeleton_count": math.exp(h),
        "evenness": (h / h_max) if h_max else 1.0,
    }


def tokens(text: str) -> Counter:
    text = text.lower()
    out: list[str] = []
    out.extend(re.findall(r"[a-z][a-z0-9_]{1,}", text))
    for seg in re.findall(r"[\u4e00-\u9fff]+", text):
        for n in (2, 3):
            out.extend(seg[i : i + n] for i in range(max(0, len(seg) - n + 1)))
    return Counter(out)


def vector(item: dict) -> tuple[Counter, float]:
    dm = item["decoded_mechanism"]
    corpus = " ".join([
        dm.get("mechanism_title", ""),
        dm.get("decoded_rule", ""),
        dm.get("invariant", ""),
        dm.get("boundary_statement", ""),
        " ".join(dm.get("failure_modes", [])),
        " ".join(dm.get("forbidden_inferences", [])),
        " ".join(dm.get("quote_evidence_fragments", [])),
    ])
    v = tokens(corpus)
    norm = math.sqrt(sum(c * c for c in v.values()))
    return v, norm


def cosine(a: tuple[Counter, float], b: tuple[Counter, float]) -> float:
    if not a[1] or not b[1]:
        return 0.0
    keys = set(a[0]) & set(b[0])
    return sum(a[0][k] * b[0][k] for k in keys) / (a[1] * b[1])


def cluster_effective_n(items: list[dict]) -> dict:
    vecs = [vector(it) for it in items]
    sims = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            sims.append((cosine(vecs[i], vecs[j]), i, j))
    sims.sort(reverse=True)
    parent = list(range(len(items)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for s, i, j in sims:
        if s < EFFECTIVE_N_THRESHOLD:
            break
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[rj] = ri
    groups = {}
    for i in range(len(items)):
        groups.setdefault(find(i), []).append(i)
    sizes = sorted((len(v) for v in groups.values()), reverse=True)
    return {
        "raw_item_count": len(items),
        "threshold": EFFECTIVE_N_THRESHOLD,
        "method": "TF-weighted CJK 2/3-gram + ASCII token cosine; union-find clusters; same method as closure v3",
        "effective_n": len(groups),
        "cluster_count": len(groups),
        "max_cluster_size": sizes[0] if sizes else 0,
        "max_cluster_share": (sizes[0] / len(items)) if items else 0,
        "cluster_size_histogram": dict(Counter(sizes)),
    }


def main() -> int:
    new_items = load_add5_items()
    add4 = load_add4_items()
    v3 = load_v3_items()
    if len(new_items) != 24 or len(add4) != 12 or len(v3) != 115:
        raise RuntimeError(f"COUNT_MISMATCH new={len(new_items)} add4={len(add4)} v3={len(v3)}")
    if sha_file(CLOSURE / "supply-v3" / "SUPPLY-MANIFEST.json") != "92db40b087a211d2bd62c2fd205212c8785fd89461c58aa0290e7f739d81ed53":
        raise RuntimeError("V3_MANIFEST_CHANGED")
    if sha_file(SOURCE_HOUSE / "skeleton" / "ADDITIVE-SUPPLY-MANIFEST.json") != "b0df618e8316b9f7a28bee1b5d6f80c83e0ba3c774ad8f13f7c3e8a609374834":
        raise RuntimeError("ADD4_MANIFEST_CHANGED")

    mut = run_mutations(new_items)
    shuf = run_shuffle(new_items)
    write_json(SK / "MUTATION-REPORT.json", mut)
    write_json(SK / "SHUFFLE-REPORT.json", shuf)

    # Five-column validity determines countable items.
    five_rows = []
    valid_items = []
    invalid_items = []
    for it in new_items:
        g = evaluate_item(it)
        check_map = {c["name"]: c for c in g["checks"]}
        fv = check_map.get("five_column_semantic_mapping", {})
        fe = check_map.get("falsifiers_execute_pass", {})
        ok = g["final_verdict"] == "FINAL_PASS" and fv.get("ok") is True and fe.get("ok") is True
        row = {
            "candidate_id": it["candidate_id"],
            "supply_id": it["supply_id"],
            "cell_id": it["cell_id"],
            "profile_id": it["profile_id"],
            "gate_final_verdict": g["final_verdict"],
            "five_column_mapping_ok": fv.get("ok") is True,
            "five_column_detail": fv.get("detail"),
            "falsifiers_execute_ok": fe.get("ok") is True,
            "quote_locator": it["semantic_mapping"]["quote_locator"],
            "original_locator": it["semantic_mapping"]["original_locator"],
            "mechanism": it["semantic_mapping"]["mechanism_id"],
            "consumer": it["semantic_mapping"]["consumer_interface"],
            "failure_modes_count": it["semantic_mapping"]["failure_modes_count"],
            "falsifiable_condition_count": it["semantic_mapping"]["falsifiable_condition_count"],
            "mapping_status": it["semantic_mapping"]["mapping_status"],
            "counted_as_valid_item": ok,
            "semantic_quality_claim": "NOT_CLAIMED",
        }
        five_rows.append(row)
        if ok:
            valid_items.append(it)
        else:
            invalid_items.append(it["candidate_id"])
    write_json(
        SK / "FIVE-COLUMN-MAPPING-VALIDATION.json",
        {
            "schema": "TICKET57-ADD5-FIVE-COLUMN-MAPPING/1",
            "generated_at_utc": utc_now(),
            "claim_ceiling": "TEST_ENV_ONLY",
            "criterion": "quote locator + mechanism + consumer + failure + falsifiability must all be valid; invalid items are not counted effective; NO_MAPPING reported honestly; skeleton diversity never proves semantic quality.",
            "item_count": len(new_items),
            "valid_item_count": len(valid_items),
            "invalid_item_count": len(invalid_items),
            "invalid_items": invalid_items,
            "no_mapping_count": len(invalid_items),
            "rows": five_rows,
        },
    )

    # Distribution / skeleton metrics
    new_dist = distribution(valid_items)
    v3_dist = distribution(v3)
    add4_dist = distribution(add4)
    comb127 = distribution(v3 + add4)
    cum_all = distribution(v3 + add4 + valid_items)
    v3_add5 = distribution(v3 + valid_items)
    threshold = THRESHOLD
    below = new_dist["top_share"] < threshold and comb127["top_share"] < threshold and cum_all["top_share"] < threshold
    new_skels = set(skeleton_counter(valid_items))
    old_skels = set(skeleton_counter(v3 + add4))
    skeleton_report = {
        "schema_version": 2,
        "kind": "E12_TRACK2_ROUND2_ADD5_SKELETON_DIVERSITY_REPORT",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "threshold": {
            "reference_baseline": "38/115 = 0.33043478260869565",
            "criterion": "new batch top skeleton share and additive-combined top skeleton share strictly below 38/115",
        },
        "new_batch": new_dist,
        "v3_baseline": v3_dist,
        "add4_baseline": add4_dist,
        "combined_v3_add4": comb127,
        "combined_v3_add5": v3_add5,
        "cumulative_v3_add4_add5": cum_all,
        "new_batch_distinct_skeletons": new_dist["distinct_skeleton_count"],
        "combined_all_distinct_skeletons": cum_all["distinct_skeleton_count"],
        "overlap_between_prior_127_and_new_skeletons": len(old_skels & new_skels),
        "below_38_over_115_new": new_dist["top_share"] < threshold,
        "below_38_over_115_prior_127": comb127["top_share"] < threshold,
        "below_38_over_115_cumulative": cum_all["top_share"] < threshold,
        "below_38_over_115": below,
        "shannon_skeleton": {
            "new_batch": shannon_metrics(skeleton_counter(valid_items)),
            "v3_baseline": shannon_metrics(skeleton_counter(v3)),
            "add4_baseline": shannon_metrics(skeleton_counter(add4)),
            "combined_v3_add4": shannon_metrics(skeleton_counter(v3 + add4)),
            "cumulative_v3_add4_add5": shannon_metrics(skeleton_counter(v3 + add4 + valid_items)),
        },
        "shannon_mechanism": {
            "new_batch": shannon_metrics(Counter(x["mechanism"] for x in valid_items)),
            "cumulative_v3_add4_add5": shannon_metrics(Counter(x["mechanism"] for x in v3 + add4 + valid_items)),
        },
        "effective_n": {
            "method_note": "Same closure v3 representation/threshold; effective_n is same-cluster capped proxy, not information-theoretic proof.",
            "v3_baseline_recomputed": cluster_effective_n(v3),
            "new_batch": cluster_effective_n(valid_items),
            "add4_baseline": cluster_effective_n(add4),
            "combined_v3_add4": cluster_effective_n(v3 + add4),
            "cumulative_v3_add4_add5": cluster_effective_n(v3 + add4 + valid_items),
        },
        "skeleton_diversity_does_not_prove_semantic_quality": True,
        "semantic_quality_claim": "NOT_CLAIMED",
        "v3_unchanged": True,
        "add4_unchanged": True,
        "new_batch_skeletons": [
            {"candidate_id": it["candidate_id"], "skeleton_id": it["decoded_mechanism"]["skeleton_id"], "skeleton": skeleton_of(it["decoded_mechanism"]["decoded_rule"])[:320]}
            for it in valid_items
        ],
    }
    write_json(SK / "SKELETON-DIVERSITY-REPORT-V2.json", skeleton_report)

    # Template shell residual
    banned = [
        "路由下，本件只把原文明示規則抽象為",
        "若原文片段「",
        "原文證據 「",
        "逐字證據「",
        "原文邊界「",
        "不得被繞過；本候選不得推廣為",
        "generic candidate appears consistent",
    ]
    shell_rows = []
    for it in valid_items:
        dm = it["decoded_mechanism"]
        rule, inv, bnd = dm["decoded_rule"], dm["invariant"], dm["boundary_statement"]
        frags = [f for f in dm["quote_evidence_fragments"] if len(f) >= 6]
        hits = [b for b in banned if b in "\n".join([rule, inv, bnd])]
        qchars = sum(len(f) for f in frags if f in rule)
        shell_rows.append(
            {
                "candidate_id": it["candidate_id"],
                "rule_long_fragment_hits": sum(1 for f in frags if f in rule),
                "invariant_long_fragment_hits": sum(1 for f in frags if f in inv),
                "boundary_long_fragment_hits": sum(1 for f in frags if f in bnd),
                "banned_v2_marker_hits": hits,
                "quoted_fragment_share_in_rule": round(qchars / max(1, len(rule)), 4),
            }
        )
    shell = {
        "schema": "TICKET57-ADD5-TEMPLATE-SHELL/1",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "items_total": len(valid_items),
        "template_shell_residual_count": sum(1 for r in shell_rows if r["banned_v2_marker_hits"]),
        "all_items_have_two_long_quote_fragments_in_rule": all(r["rule_long_fragment_hits"] >= 2 for r in shell_rows),
        "all_items_have_quote_fragment_in_invariant_and_boundary": all(r["invariant_long_fragment_hits"] >= 1 and r["boundary_long_fragment_hits"] >= 1 for r in shell_rows),
        "mean_quoted_fragment_share_in_rule": round(sum(r["quoted_fragment_share_in_rule"] for r in shell_rows) / len(shell_rows), 4) if shell_rows else 0,
        "items": shell_rows,
    }
    write_json(SK / "TEMPLATE-SHELL-REPORT.json", shell)

    # Capability questions / coverage / zero coverage
    cells = [
        ("C01", "P-B05"), ("C02", "P-B01"), ("C03", "P-B02"), ("C04", "P-B03"),
        ("C05", "P-B04"), ("C06", "P-B07"), ("C07", "P-B06"), ("C08", "P-B08"),
        ("C09", "P-D11"), ("C10", "P-D09"), ("C11", "P-D10"), ("C12", "P-S12"),
    ]
    questions = []
    covered = 0
    zero_cells = []
    for cell, profile in cells:
        cell_items = [it for it in valid_items if it["cell_id"] == cell]
        if cell == "C12":
            status = "OUT_OF_SCOPE"
            classification = "OUT_OF_SCOPE"
            answer = "C12 modern-math six categories are admission-only capped; no fabricated text supply in this batch."
        elif cell_items:
            status = "PASS_WITH_STRUCTURE_ONLY_LIMIT" if cell == "C11" else "PASS_VALID_CANDIDATE_ITEM"
            classification = "COVERED"
            answer = f"{len(cell_items)} valid candidate item(s) with complete five-column semantic mapping; candidate only, not semantic-quality proof."
            covered += 1
        else:
            status = "NO_SUPPLY"
            classification = "NO_SUPPLY"
            answer = "No valid item mapped to this cell; NO_MAPPING/UNVERIFIED retained; not counted as PASS."
        q = {
            "cell_id": cell,
            "profile_id": profile,
            "capability_question": f"{cell}/{profile} 能否提供至少一件具逐字引文定位、機制、消費者、失效模式與可證偽條件，且經五欄核銷的有效候選？",
            "status": status,
            "coverage_classification": classification,
            "valid_item_ids": [it["candidate_id"] for it in cell_items],
            "answer": answer,
            "counts_as_pass": status.startswith("PASS"),
        }
        questions.append(q)
        if not cell_items:
            zero_cells.append({"cell_id": cell, "profile_id": profile, "classification": classification, "reason": answer})
    cap_rep = {
        "schema": "TICKET57-ADD5-CAPABILITY-QUESTION-REPORT/1",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "note": "Capability question pass rate measures whether a valid candidate mapping exists; it is NOT a capability qualification or semantic-quality proof.",
        "cells_total": len(cells),
        "in_scope_text_cells": 11,
        "capability_question_pass_count": sum(1 for q in questions if q["counts_as_pass"]),
        "capability_question_pass_rate_all_12": sum(1 for q in questions if q["counts_as_pass"]) / 12,
        "in_scope_pass_count": covered,
        "in_scope_pass_rate": covered / 11,
        "zero_coverage_cells_count": len(zero_cells),
        "zero_coverage_cells": zero_cells,
        "questions": questions,
        "valid_new_items": len(valid_items),
        "no_mapping_count": len(invalid_items),
        "p_d10_caveat": "C11 remains STRUCTURE_ONLY; P-D10 typed deferral remains open per truth-layer V4.",
    }
    write_json(SK / "CAPABILITY-QUESTION-REPORT.json", cap_rep)

    # Final supply receipt
    manifest = json.loads((SK / "NEW-ADDITIVE-SUPPLY-MANIFEST.json").read_text(encoding="utf-8"))
    receipt = {
        "schema_version": 2,
        "kind": "E12_TRACK2_ROUND2_ADD5_SUPPLY_RECEIPT",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": "PENDING_OWNER",
        "batch_id": "ADD5-ROUND2-24",
        "additive_count": len(new_items),
        "valid_counted_count": len(valid_items),
        "invalid_count": len(invalid_items),
        "gate_final_pass": manifest["gate_summary"]["final_pass"],
        "gate_reject": manifest["gate_summary"]["reject"],
        "mutation_total": mut["total_mutations"],
        "mutation_killed": mut["total_killed"],
        "mutation_kill_rate": mut["overall_kill_rate"],
        "mutation_all_killed": mut["all_killed"],
        "shuffle_tested": shuf["total_tested"],
        "shuffle_rejected": shuf["total_rejected"],
        "shuffle_pass_rate": shuf["overall_pass_rate"],
        "shuffle_all_rejected": shuf["all_rejected"],
        "template_shell_residual_count": shell["template_shell_residual_count"],
        "skeleton_new_top_count": new_dist["top_count"],
        "skeleton_new_top_share": new_dist["top_share"],
        "skeleton_prior_127_top_count": comb127["top_count"],
        "skeleton_prior_127_top_share": comb127["top_share"],
        "skeleton_cumulative_top_count": cum_all["top_count"],
        "skeleton_cumulative_top_share": cum_all["top_share"],
        "skeleton_threshold_38_over_115": threshold,
        "skeleton_below_threshold": below,
        "effective_n_v3_recomputed": skeleton_report["effective_n"]["v3_baseline_recomputed"]["effective_n"],
        "effective_n_new_batch": skeleton_report["effective_n"]["new_batch"]["effective_n"],
        "effective_n_cumulative": skeleton_report["effective_n"]["cumulative_v3_add4_add5"]["effective_n"],
        "shannon_new_batch_bits": skeleton_report["shannon_skeleton"]["new_batch"]["entropy_bits"],
        "shannon_cumulative_bits": skeleton_report["shannon_skeleton"]["cumulative_v3_add4_add5"]["entropy_bits"],
        "capability_question_pass_rate_all_12": cap_rep["capability_question_pass_rate_all_12"],
        "in_scope_pass_rate": cap_rep["in_scope_pass_rate"],
        "zero_coverage_cells": zero_cells,
        "v3_unchanged": True,
        "v3_manifest_sha256": "92db40b087a211d2bd62c2fd205212c8785fd89461c58aa0290e7f739d81ed53",
        "add4_unchanged": True,
        "add4_manifest_sha256": "b0df618e8316b9f7a28bee1b5d6f80c83e0ba3c774ad8f13f7c3e8a609374834",
        "shadow_scope": "ADDITIVE_BATCH_NOT_DELIVERED_TO_TRACK1_IN_THIS_RUN",
        "track2_shadow_measurement": "NOT_RUN_BY_TRACK2",
        "dual_promotion_allowed": False,
        "authority_granted": False,
        "release_eligible": False,
        "semantic_quality_claim": "NOT_CLAIMED",
    }
    write_json(SK / "SUPPLY-RECEIPT-V2.json", receipt)
    print(
        json.dumps(
            {
                "ok": mut["all_killed"] and shuf["all_rejected"] and below and shell["template_shell_residual_count"] == 0,
                "new_raw": len(new_items),
                "valid": len(valid_items),
                "new_top": f"{new_dist['top_count']}/{new_dist['item_count']}",
                "prior127_top": f"{comb127['top_count']}/{comb127['item_count']}",
                "cum151_top": f"{cum_all['top_count']}/{cum_all['item_count']}",
                "mutation": f"{mut['total_killed']}/{mut['total_mutations']}",
                "shuffle": f"{shuf['total_rejected']}/{shuf['total_tested']}",
                "effective_n_v3": skeleton_report["effective_n"]["v3_baseline_recomputed"]["effective_n"],
                "effective_n_new": skeleton_report["effective_n"]["new_batch"]["effective_n"],
                "effective_n_cum": skeleton_report["effective_n"]["cumulative_v3_add4_add5"]["effective_n"],
                "shannon_new_bits": round(skeleton_report["shannon_skeleton"]["new_batch"]["entropy_bits"], 4),
                "capability_all12": cap_rep["capability_question_pass_rate_all_12"],
                "zero_cells": [z["cell_id"] for z in zero_cells],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
