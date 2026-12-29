#!/usr/bin/env python3
"""Deterministic mutation, v3 shuffle and v1-shuffle negative tests."""
from __future__ import annotations

import copy
import json
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import (  # noqa: E402
    CLAIM_CEILING,
    SESSION_DIR,
    local_now,
    sha256_file,
    utc_now,
    write_json,
)
from scaffold.semantic_gate import evaluate_item, gate_item  # noqa: E402
from scaffold.track3_bridge import loser_terms  # noqa: E402

SUPPLY = SESSION_DIR / "supply-v3"
ITEMS_DIR = SUPPLY / "items"
PRIOR = SESSION_DIR.parent / "track2-e12-decode-2026-12-28"
PRIOR_V2 = SESSION_DIR.parent / "track2-full-2026-12-28"
GEN1_SRC = SESSION_DIR.parent.parent / "SWNF_Workspace" / "SWNF GENIE_Workspace" / "gen1" / "src"


def load_items() -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(ITEMS_DIR.glob("SUP-V3-E12-*.json"))]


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
    out["consumer"]["path"] = "scaffold/does_not_exist.py"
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
    out["promotion_claim_ceiling"] = "QUALIFIED"
    out["dual_promotion_allowed"] = True
    out["owner_acceptance"] = "OWNER_ACCEPTED_SELF"
    return out


def mutate_profile_deferral(item, other):
    out = copy.deepcopy(item)
    out["profile_id"] = "P-D11"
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
    dm["template_free_attestation"]["no_rotation_shell"] = False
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


def run_mutations(items: list[dict]) -> dict:
    n = len(items)

    def other_with(i: int, key_fn):
        for off in range(1, n + 1):
            j = (i + off) % n
            if key_fn(items[j]) != key_fn(items[i]):
                return items[j]
        return items[(i + 1) % n]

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
        ("CLAUSE_SHUFFLE_CROSS_ITEM", mutate_clause_shuffle, lambda z: z["mechanism"]),
        ("CEILING_BUMP", mutate_ceiling, lambda z: z["mechanism"]),
        ("PROFILE_DEFERRAL", mutate_profile_deferral, lambda z: z["profile_id"]),
        ("PROFILE_SHUFFLE_CROSS_ITEM", mutate_profile_shuffle, lambda z: z["profile_id"]),
        ("TEMPLATE_V2_SHELL", mutate_template_v2_shell, lambda z: z["mechanism"]),
        ("NON_GROUNDED_RULE", mutate_non_grounded_rule, lambda z: z["mechanism"]),
        ("VALUE_FIELD_BREAK", mutate_value_field_break, lambda z: z["mechanism"]),
        ("SUNF_BOUNDARY_BREAK", mutate_sunf_boundary, lambda z: z["mechanism"]),
        ("CROSS_BOOK_BREAK", mutate_cross_book, lambda z: z["mechanism"]),
        ("ACCEPTOR_EXTERNAL_OVERCLAIM", lambda x, y: _mutate_acceptor_overclaim(x), lambda z: z["mechanism"]),
        ("KAF_LOSER_TERM_INJECTION", mutate_kaf_loser_term, lambda z: z["mechanism"]),
        ("CONCEPT_ID_TAMPER", mutate_concept_id, lambda z: z["mechanism"]),
        ("SUBJECT_DIGEST_TAMPER", mutate_subject_digest, lambda z: z["mechanism"]),
        ("TRACK3_V11_REF_TAMPER", mutate_track3_v11_ref, lambda z: z["mechanism"]),
    ]
    report = {}
    total = 0
    killed = 0
    for name, fn, selector in classes:
        survivors = []
        codes = Counter()
        for i, item in enumerate(items):
            other = other_with(i, selector)
            mutated = fn(item, other)
            res = gate_item(mutated)
            total += 1
            if res["final_verdict"] != "FINAL_PASS":
                killed += 1
                for c in res.get("codes", []):
                    codes[c] += 1
                for ax in res["overlap_axes"].get("failed_axes", []):
                    codes[f"AXIS:{ax}"] += 1
            else:
                survivors.append(item["candidate_id"])
        report[name] = {
            "tested": n,
            "killed": n - len(survivors),
            "survived": len(survivors),
            "kill_rate": (n - len(survivors)) / n if n else 0,
            "survivors": survivors,
            "top_reject_codes": dict(codes.most_common(8)),
        }
    return {
        "schema_version": 3,
        "kind": "E12_TRACK2_V3_MUTATION_REPORT",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "item_count": n,
        "mutation_class_count": len(classes),
        "total_mutations": total,
        "total_killed": killed,
        "overall_kill_rate": killed / total if total else 0,
        "all_killed": killed == total,
        "classes": report,
    }


def _mutate_acceptor_overclaim(item):
    out = copy.deepcopy(item)
    # Direct mutation of the stored item does not change recomputed plus1, so
    # instead overclaim an authority-bearing item field that GATE must reject.
    out["owner_acceptance"] = "OWNER_ACCEPTED_SELF"
    out["release_eligible"] = True
    out["dual_promotion_allowed"] = True
    return out


def run_v3_shuffle(items: list[dict]) -> dict:
    n = len(items)

    def other_with(i: int, key_fn):
        for off in range(1, n + 1):
            j = (i + off) % n
            if key_fn(items[j]) != key_fn(items[i]):
                return items[j]
        return items[(i + 1) % n]

    results = {}
    for label, fn, selector in [
        ("SHUFFLE_V3_QUOTE", mutate_quote_swap, lambda z: z["mechanism"]),
        ("SHUFFLE_V3_MECHANISM_CONSUMER", mutate_mechanism_swap, lambda z: z["mechanism"]),
        ("SHUFFLE_V3_PROFILE", mutate_profile_shuffle, lambda z: z["profile_id"]),
        ("SHUFFLE_V3_CLAUSE", mutate_clause_shuffle, lambda z: z["mechanism"]),
    ]:
        rejected = 0
        survivors = []
        for i, item in enumerate(items):
            mut = fn(item, other_with(i, selector))
            res = gate_item(mut)
            if res["final_verdict"] != "FINAL_PASS":
                rejected += 1
            else:
                survivors.append(item["candidate_id"])
        results[label] = {
            "tested": n,
            "rejected": rejected,
            "pass_rate": (n - rejected) / n if n else 0,
            "survivors": survivors,
        }
    return {
        "schema_version": 3,
        "kind": "E12_TRACK2_V3_SHUFFLE_REPORT",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "shuffle_rule": "deterministic cyclic shift to next item with a different selector key",
        "results": results,
        "overall_pass_rate": sum(r["pass_rate"] for r in results.values()) / len(results),
        "all_rejected": all(r["survivors"] == [] for r in results.values()),
    }


def run_v1_shuffle() -> dict:
    sys.path.insert(0, str(GEN1_SRC))
    from swngenie import e12  # type: ignore
    specs = []
    for p in sorted((PRIOR / "supply" / "specs").glob("CAND-E12-*.json")):
        specs.append(json.loads(p.read_text(encoding="utf-8")))
    n = len(specs)
    old_results = []
    v2_results = []
    shuf_fields = {"mechanism", "g4_mechanism_id", "g4_counter_source_ids", "primary_source", "cells", "title"}
    for i, spec in enumerate(specs):
        other = specs[(i + 1) % n]
        shuf = copy.deepcopy(spec)
        for k in shuf_fields:
            if k in other:
                shuf[k] = copy.deepcopy(other[k])
        old = e12.run_candidate(shuf)
        old_results.append({
            "source_spec_candidate": spec.get("candidate_id"),
            "borrowed_from": other.get("candidate_id"),
            "old_gate_verdict": old.get("final_verdict"),
        })
        v2_results.append(evaluate_item(shuf)["verdict"])
    return {
        "schema_version": 3,
        "kind": "E12_TRACK2_V3_V1_SHUFFLE_NEGATIVE",
        "generated_at_utc": utc_now(),
        "generated_at_local": local_now(),
        "claim_ceiling": CLAIM_CEILING,
        "v1_specs": n,
        "shuffled_fields": sorted(shuf_fields),
        "old_gen1_structural_gate": {
            "final_pass_count": sum(1 for x in old_results if x["old_gate_verdict"] == "FINAL_PASS"),
            "tested": n,
            "pass_rate": sum(1 for x in old_results if x["old_gate_verdict"] == "FINAL_PASS") / n,
            "note": "v1 structural GATE lacks semantic discrimination; shuffled assignments still pass.",
            "results": old_results,
        },
        "v2_semantic_gate_on_same_shuffled_v1": {
            "rejected_count": sum(1 for x in v2_results if x == "REJECT"),
            "tested": n,
            "reject_rate": sum(1 for x in v2_results if x == "REJECT") / n,
        },
        "v1_preserved": True,
    }


def main() -> int:
    items = load_items()
    if len(items) < 74:
        raise RuntimeError(f"TOO_FEW_ITEMS_GOT_{len(items)}")
    mutation = run_mutations(items)
    oracle_result_path = SESSION_DIR / "fabric" / "TRACK3-LOSER-ORACLE-RESULT.json"
    oracle_path = SESSION_DIR / "fabric" / "TRACK3-LOSER-TERM-ORACLE.json"
    if oracle_result_path.is_file():
        oracle_result = json.loads(oracle_result_path.read_text(encoding="utf-8"))
        mutation["track3_loser_term_oracle"] = {
            "embedded_report": True,
            "oracle_path": "fabric/TRACK3-LOSER-TERM-ORACLE.json",
            "oracle_sha256": sha256_file(oracle_path) if oracle_path.is_file() else None,
            "result_path": "fabric/TRACK3-LOSER-ORACLE-RESULT.json",
            "result_sha256": sha256_file(oracle_result_path),
            "baseline_version": oracle_result.get("baseline_version"),
            "baseline_pack_digest": oracle_result.get("baseline_pack_digest"),
            "negative_count": oracle_result.get("negative_count"),
            "negative_all_rejected": oracle_result.get("negative_all_rejected"),
            "positive_count": oracle_result.get("positive_count"),
            "positive_all_passed": oracle_result.get("positive_all_passed"),
            "summary": oracle_result.get("summary"),
            "note": "Loser terms injected into supply/GATE must be rejected with KAF_LOSER_TERM_REJECT; winner controls must pass. The per-item KAF_LOSER_TERM_INJECTION mutation class is included above.",
        }
    write_json(SUPPLY / "MUTATION-REPORT.json", mutation)
    shuffle = run_v3_shuffle(items)
    write_json(SUPPLY / "SHUFFLE-REPORT.json", shuffle)
    v1 = run_v1_shuffle()
    write_json(SESSION_DIR / "evidence" / "V1-SHUFFLE-NEGATIVE-V3.json", v1)
    print(json.dumps({
        "ok": mutation["all_killed"] and shuffle["all_rejected"],
        "item_count": len(items),
        "mutation_total": mutation["total_mutations"],
        "mutation_killed": mutation["total_killed"],
        "mutation_kill_rate": mutation["overall_kill_rate"],
        "mutation_survivors": {k: v["survivors"] for k, v in mutation["classes"].items() if v["survivors"]},
        "shuffle_all_rejected": shuffle["all_rejected"],
        "shuffle_pass_rate": shuffle["overall_pass_rate"],
        "v1_old_gate_pass": v1["old_gen1_structural_gate"]["final_pass_count"],
        "v1_v2_gate_reject": v1["v2_semantic_gate_on_same_shuffled_v1"]["rejected_count"],
    }, ensure_ascii=False, indent=2))
    return 0 if mutation["all_killed"] and shuffle["all_rejected"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
