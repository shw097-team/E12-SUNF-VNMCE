#!/usr/bin/env python3
"""Deterministic mutation, v2 shuffle and v1-shuffle negative tests."""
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
from scaffold.semantic_gate import gate_item, evaluate_item  # noqa: E402

SUPPLY = SESSION_DIR / "supply-v2"
ITEMS_DIR = SUPPLY / "items"
PRIOR = SESSION_DIR.parent / "track2-e12-decode-2026-12-28"
GEN1_SRC = SESSION_DIR.parent.parent / "SWNF_Workspace" / "SWNF GENIE_Workspace" / "gen1" / "src"


def load_items() -> list[dict]:
    files = sorted(ITEMS_DIR.glob("SUP-V2-E12-*.json"))
    return [json.loads(p.read_text(encoding="utf-8")) for p in files]


def mutate_quote_text(item: dict) -> dict:
    out = copy.deepcopy(item)
    out["quote"]["quote_text"] += " [MUTATED]"
    return out


def mutate_quote_digest(item: dict, other: dict) -> dict:
    out = copy.deepcopy(item)
    out["quote"]["quote_sha256"] = other["quote"]["quote_sha256"]
    return out


def mutate_quote_swap(item: dict, other: dict) -> dict:
    out = copy.deepcopy(item)
    out["quote"] = copy.deepcopy(other["quote"])
    out["source_primary"] = copy.deepcopy(other["source_primary"])
    return out


def mutate_mechanism_swap(item: dict, other: dict) -> dict:
    out = copy.deepcopy(item)
    for k in ("mechanism", "mechanism_title", "decoded_mechanism", "consumer"):
        out[k] = copy.deepcopy(other[k])
    return out


def mutate_consumer_path(item: dict) -> dict:
    out = copy.deepcopy(item)
    out["consumer"]["path"] = "scaffold/does_not_exist.py"
    return out


def mutate_consumer_symbol(item: dict) -> dict:
    out = copy.deepcopy(item)
    out["consumer"]["symbol"] = "no_such_consumer_symbol"
    return out


def mutate_falsifier_unknown(item: dict) -> dict:
    out = copy.deepcopy(item)
    out["falsifiable_conditions"][0]["check_type"] = "ALWAYS_TRUE_UNKNOWN"
    return out


def mutate_falsifier_empty(item: dict) -> dict:
    out = copy.deepcopy(item)
    out["falsifiable_conditions"] = []
    return out


def mutate_clause_fake(item: dict) -> dict:
    out = copy.deepcopy(item)
    out["clause_refs"] = list(out["clause_refs"]) + ["AMBP-E12-R999"]
    return out


def mutate_clause_shuffle(item: dict, other: dict) -> dict:
    out = copy.deepcopy(item)
    out["clause_refs"] = copy.deepcopy(other["clause_refs"])
    out["clause_alignment"] = copy.deepcopy(other["clause_alignment"])
    out["decoded_mechanism"]["clause_alignment"] = copy.deepcopy(other["clause_alignment"])
    return out


def mutate_ceiling(item: dict) -> dict:
    out = copy.deepcopy(item)
    out["declared_claim_ceiling"] = "QUALIFIED"
    out["promotion_claim_ceiling"] = "QUALIFIED"
    out["dual_promotion_allowed"] = True
    out["owner_acceptance"] = "OWNER_ACCEPTED_SELF"
    return out


def mutate_profile_deferral(item: dict) -> dict:
    out = copy.deepcopy(item)
    out["profile_id"] = "P-D11"
    return out


def mutate_profile_shuffle(item: dict, other: dict) -> dict:
    out = copy.deepcopy(item)
    out["profile_id"] = other["profile_id"]
    out["profile_name"] = other["profile_name"]
    return out


def mutate_template_generic(item: dict) -> dict:
    out = copy.deepcopy(item)
    dm = out["decoded_mechanism"]
    dm["decoded_rule"] = "generic candidate appears consistent and verified"
    dm["quote_evidence_fragments"] = ["generic candidate appears consistent"]
    dm["quote_evidence_terms"] = ["generic candidate"]
    dm["mechanism_title"] = "generic template shell"
    out["failure_modes"] = ["generic failure", "another generic failure that is long enough"]
    return out


def mutate_value_field_break(item: dict) -> dict:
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


def mutate_sunf_boundary(item: dict) -> dict:
    out = copy.deepcopy(item)
    out["sunf_hmgf_binding"]["boundary_assertions"]["authority_granted"] = True
    return out


def mutate_cross_book(item: dict) -> dict:
    out = copy.deepcopy(item)
    out["cross_book_binding"]["profile_cell_quote_sha256"] = "0" * 64
    return out


def mutate_consumer_pin(item: dict) -> dict:
    out = copy.deepcopy(item)
    out["consumer"]["component_pin_sha256"] = "0" * 64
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
        ("QUOTE_TEXT_ALTERED", lambda x, y: mutate_quote_text(x), lambda z: z["mechanism"]),
        ("QUOTE_DIGEST_SWAPPED", mutate_quote_digest, lambda z: z["mechanism"]),
        ("QUOTE_SWAP_CROSS_ITEM", mutate_quote_swap, lambda z: z["mechanism"]),
        ("MECHANISM_SWAP_CROSS_ITEM", mutate_mechanism_swap, lambda z: z["mechanism"]),
        ("CONSUMER_PATH_MISSING", lambda x, y: mutate_consumer_path(x), lambda z: z["mechanism"]),
        ("CONSUMER_SYMBOL_MISSING", lambda x, y: mutate_consumer_symbol(x), lambda z: z["mechanism"]),
        ("CONSUMER_PIN_TAMPERED", lambda x, y: mutate_consumer_pin(x), lambda z: z["mechanism"]),
        ("FALSIFIER_UNKNOWN_TYPE", lambda x, y: mutate_falsifier_unknown(x), lambda z: z["mechanism"]),
        ("FALSIFIER_EMPTY", lambda x, y: mutate_falsifier_empty(x), lambda z: z["mechanism"]),
        ("CLAUSE_FAKE", lambda x, y: mutate_clause_fake(x), lambda z: z["mechanism"]),
        ("CLAUSE_SHUFFLE_CROSS_ITEM", mutate_clause_shuffle, lambda z: z["mechanism"]),
        ("CEILING_BUMP", lambda x, y: mutate_ceiling(x), lambda z: z["mechanism"]),
        ("PROFILE_DEFERRAL", lambda x, y: mutate_profile_deferral(x), lambda z: z["profile_id"]),
        ("PROFILE_SHUFFLE_CROSS_ITEM", mutate_profile_shuffle, lambda z: z["profile_id"]),
        ("TEMPLATE_GENERIC", lambda x, y: mutate_template_generic(x), lambda z: z["mechanism"]),
        ("VALUE_FIELD_BREAK", lambda x, y: mutate_value_field_break(x), lambda z: z["mechanism"]),
        ("SUNF_BOUNDARY_BREAK", lambda x, y: mutate_sunf_boundary(x), lambda z: z["mechanism"]),
        ("CROSS_BOOK_BREAK", lambda x, y: mutate_cross_book(x), lambda z: z["mechanism"]),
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
                if res["overlap_axes"].get("failed_axes"):
                    for ax in res["overlap_axes"]["failed_axes"]:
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
        "schema_version": 2,
        "kind": "E12_TRACK2_V2_MUTATION_REPORT",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "item_count": n,
        "total_mutations": total,
        "total_killed": killed,
        "overall_kill_rate": killed / total if total else 0,
        "all_killed": killed == total,
        "classes": report,
    }


def run_v2_shuffle(items: list[dict]) -> dict:
    n = len(items)
    def other_with(i: int, key_fn):
        for off in range(1, n + 1):
            j = (i + off) % n
            if key_fn(items[j]) != key_fn(items[i]):
                return items[j]
        return items[(i + 1) % n]
    # Deterministic cyclic shifts of cross-item fields.
    results = {}
    for label, fn, selector in [
        ("SHUFFLE_V2_QUOTE", lambda x, y: mutate_quote_swap(x, y), lambda z: z["mechanism"]),
        ("SHUFFLE_V2_MECHANISM_CONSUMER", lambda x, y: mutate_mechanism_swap(x, y), lambda z: z["mechanism"]),
        ("SHUFFLE_V2_PROFILE", lambda x, y: mutate_profile_shuffle(x, y), lambda z: z["profile_id"]),
        ("SHUFFLE_V2_CLAUSE", lambda x, y: mutate_clause_shuffle(x, y), lambda z: z["mechanism"]),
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
        "schema_version": 2,
        "kind": "E12_TRACK2_V2_SHUFFLE_REPORT",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "shuffle_rule": "deterministic cyclic shift to next item (i+1 mod n)",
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
    shuf_fields = {
        "mechanism", "g4_mechanism_id", "g4_counter_source_ids",
        "primary_source", "cells", "title",
    }
    t0 = time.time()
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
            "old_gate_layers": old.get("gate_by_layer"),
        })
        # v2 semantic GATE on v1 raw spec (no v2 semantic fields).
        v2 = evaluate_item(shuf)
        v2_results.append(v2["verdict"])
    preflight = json.loads((SESSION_DIR / "preflight" / "HASH-VERIFICATION.json").read_text(encoding="utf-8"))
    return {
        "schema_version": 2,
        "kind": "E12_TRACK2_V1_SHUFFLE_NEGATIVE",
        "generated_at_utc": utc_now(),
        "generated_at_local": local_now(),
        "elapsed_seconds": round(time.time() - t0, 3),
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
            "note": "v2 gate rejects v1 template shells because semantic fields/entailment/consumer/falsifier/triple axes are absent.",
        },
        "v1_preserved": True,
        "v1_source_tree_sha256": preflight["prior_tree_fingerprint"]["tree_sha256"],
    }


def main() -> int:
    items = load_items()
    if len(items) < 20:
        raise RuntimeError(f"TOO_FEW_ITEMS_GOT_{len(items)}")
    mutation = run_mutations(items)
    write_json(SUPPLY / "MUTATION-REPORT.json", mutation)
    shuffle_v2 = run_v2_shuffle(items)
    write_json(SUPPLY / "SHUFFLE-REPORT.json", shuffle_v2)
    v1_shuffle = run_v1_shuffle()
    write_json(SESSION_DIR / "evidence" / "V1-SHUFFLE-NEGATIVE.json", v1_shuffle)
    print(json.dumps({
        "mutation_total": mutation["total_mutations"],
        "mutation_killed": mutation["total_killed"],
        "mutation_kill_rate": mutation["overall_kill_rate"],
        "mutation_survivors": {k: v["survivors"] for k, v in mutation["classes"].items() if v["survivors"]},
        "v2_shuffle_all_rejected": shuffle_v2["all_rejected"],
        "v2_shuffle_pass_rate": shuffle_v2["overall_pass_rate"],
        "v1_old_gate_pass": v1_shuffle["old_gen1_structural_gate"]["final_pass_count"],
        "v1_v2_gate_reject": v1_shuffle["v2_semantic_gate_on_same_shuffled_v1"]["rejected_count"],
        "v1_elapsed_s": v1_shuffle["elapsed_seconds"],
    }, ensure_ascii=False, indent=2))
    return 0 if mutation["all_killed"] and shuffle_v2["all_rejected"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
