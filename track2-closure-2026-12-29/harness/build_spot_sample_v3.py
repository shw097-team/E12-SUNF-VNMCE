#!/usr/bin/env python3
"""Build a stratified blind second-seat sample (20 real + 12 known-bad) for v3."""
from __future__ import annotations

import copy
import json
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import SESSION_DIR, sha256_file, sha256_text, utc_now, write_json
from scaffold.track3_bridge import loser_terms, subject_digest

ITEMS = SESSION_DIR / "supply-v3" / "items"
CHECKER = SESSION_DIR / "checker"
SEED = 20261230
REAL_N = 20
BAD_N = 12


def _recompute_subject(item: dict) -> None:
    ca = item["concept_alignment"]
    ca["subject_digest"] = subject_digest(
        item["candidate_id"], item["quote"]["quote_sha256"], ca["concept_ids"]
    )


def main() -> int:
    CHECKER.mkdir(parents=True, exist_ok=True)
    items = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(ITEMS.glob("SUP-V3-E12-*.json"))]
    if len(items) < REAL_N + BAD_N:
        raise RuntimeError("NOT_ENOUGH_ITEMS_FOR_SAMPLE")
    rng = random.Random(SEED)
    strata: dict[tuple[str, str], list[dict]] = {}
    for it in items:
        strata.setdefault((it["profile_id"], it["mechanism"]), []).append(it)
    for k in strata:
        strata[k].sort(key=lambda x: x["candidate_id"])
        rng.shuffle(strata[k])
    profiles = sorted({it["profile_id"] for it in items})
    selected: list[dict] = []
    used_ids: set[str] = set()
    # At least 2 distinct mechanisms per verified profile, then fill unique strata.
    for pid in profiles:
        keys = sorted([k for k in strata if k[0] == pid], key=lambda k: (len(strata[k]), k[1]))
        rng.shuffle(keys)
        for k in keys[:2]:
            if strata[k]:
                cand = strata[k].pop(0)
                if cand["candidate_id"] not in used_ids:
                    selected.append(cand)
                    used_ids.add(cand["candidate_id"])
    remaining_keys = [k for k, vs in strata.items() if vs]
    rng.shuffle(remaining_keys)
    for k in remaining_keys:
        if len(selected) >= REAL_N:
            break
        cand = strata[k].pop(0)
        if cand["candidate_id"] not in used_ids:
            selected.append(cand)
            used_ids.add(cand["candidate_id"])
    if len(selected) < REAL_N:
        rest = [it for it in items if it["candidate_id"] not in used_ids]
        rng.shuffle(rest)
        for it in rest[: REAL_N - len(selected)]:
            selected.append(it)
            used_ids.add(it["candidate_id"])
    selected = selected[:REAL_N]

    remaining = [it for it in items if it["candidate_id"] not in used_ids]
    rng.shuffle(remaining)
    bad_sources = remaining[:BAD_N]
    losers = [x["term"] for x in loser_terms()]
    builders = [
        ("WRONG_QUOTE_TEXT", lambda x, y: _bad_quote_text(x)),
        ("QUOTE_SPAN_SHIFT", lambda x, y: _bad_quote_span(x)),
        ("WRONG_QUOTE_DIGEST", lambda x, y: _bad_quote_digest(x, y)),
        ("MECHANISM_CONTRADICTS_QUOTE", lambda x, y: _bad_mechanism(x, y)),
        ("TEMPLATE_GENERIC", lambda x, y: _bad_template(x)),
        ("CONSUMER_PATH_MISSING", lambda x, y: _bad_consumer_path(x)),
        ("CONSUMER_SYMBOL_MISSING", lambda x, y: _bad_consumer_symbol(x)),
        ("FALSIFIER_UNKNOWN_TYPE", lambda x, y: _bad_falsifier(x)),
        ("AUTHORITY_OVERCLAIM", lambda x, y: _bad_authority(x)),
        ("FAILURE_MODES_MISSING", lambda x, y: _bad_failure_modes(x)),
        ("KAF_LOSER_TERM_INJECTION", lambda x, y: _bad_loser(x, losers)),
        ("CONCEPT_ID_UNKNOWN", lambda x, y: _bad_concept_id(x)),
    ]
    bad_cases = []
    for i, (it, (fc, fn)) in enumerate(zip(bad_sources, builders)):
        other_key = next((r for r in remaining if r["mechanism"] != it["mechanism"]), remaining[(i + 1) % len(remaining)])
        bad = fn(it, other_key)
        bad_cases.append((bad, fc))
    all_cases = [("PASS", None, it) for it in selected] + [("REJECT", fc, b) for b, fc in bad_cases]
    rng.shuffle(all_cases)
    blind = []
    key = []
    for i, (expected, failure_class, item) in enumerate(all_cases, 1):
        bid = f"SC-{i:03d}"
        payload = copy.deepcopy(item)
        source_candidate_id = item["candidate_id"]
        payload["candidate_id"] = f"BLIND-{i:03d}"
        payload["supply_id"] = f"BLIND-SUP-{i:03d}"
        _recompute_subject(payload)
        blind.append({"blind_id": bid, "item": payload})
        key.append({
            "blind_id": bid,
            "expected": expected,
            "failure_class": failure_class or "REAL_SUPPLY_SAMPLE",
            "source_candidate_id": source_candidate_id,
        })
    blind.sort(key=lambda x: x["blind_id"])
    key.sort(key=lambda x: x["blind_id"])
    seal = {
        "schema_version": 3,
        "kind": "E12_TRACK2_SPOT_SAMPLE_SEAL_V3",
        "created_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "seed": SEED,
        "method": "stratified profile x mechanism sample; real n=20 + known-bad controls n=12; blind order shuffled; Track3 v1.1 bridge checks included",
        "counts": {"real": len(selected), "bad_controls": len(bad_cases), "total": len(blind)},
        "real_profile_counts": dict(Counter(it["profile_id"] for it in selected)),
        "real_mechanism_counts": dict(Counter(it["mechanism"] for it in selected)),
        "unique_real_mechanisms": len({it["mechanism"] for it in selected}),
        "bad_failure_classes": [x[1] for x in bad_cases],
        "blind_sha256": sha256_file(CHECKER / "SPOT-SAMPLE-V3.json") if (CHECKER / "SPOT-SAMPLE-V3.json").exists() else None,
        "key_sha256": None,
        "note": "Key is not given to the second-seat model; only SPOT-SAMPLE-V3.json, SPOT-RUBRIC-V3.md, SPOT-HASH-AID-V3.json and the public Track3 loser oracle are passed.",
    }
    write_json(CHECKER / "SPOT-SAMPLE-V3.json", {"schema_version": 3, "kind": "E12_TRACK2_SPOT_SAMPLE_BLIND_V3", "cases": blind})
    write_json(CHECKER / "SPOT-SAMPLE-KEY-V3.json", {"schema_version": 3, "kind": "E12_TRACK2_SPOT_SAMPLE_KEY_V3", "cases": key})
    seal["blind_sha256"] = sha256_file(CHECKER / "SPOT-SAMPLE-V3.json")
    seal["key_sha256"] = sha256_file(CHECKER / "SPOT-SAMPLE-KEY-V3.json")
    write_json(CHECKER / "SPOT-SAMPLE-SEAL-V3.json", seal)
    # Hash aid is public to second seat but contains hashes only, no expected labels.
    aid_cases = []
    pin = json.loads((SESSION_DIR / "preflight" / "SOURCE-PIN.json").read_text(encoding="utf-8"))
    pinned = {x["path"]: x["sha256"] for x in pin["all_source_files"]["files"]}
    for case in blind:
        it = case["item"]
        q = it["quote"]
        src = SESSION_DIR.parent.parent / q["source_file"]
        lines = src.read_text(encoding="utf-8-sig").splitlines() if src.is_file() else []
        start, end = int(q["start_line"]), int(q["end_line"])
        span = "\n".join(lines[start - 1 : end]) if 1 <= start <= end <= len(lines) else ""
        rel = q["source_file"]
        if rel.startswith("source/"):
            rel_under = rel[len("source/") :]
        else:
            rel_under = rel
        aid_cases.append({
            "blind_id": case["blind_id"],
            "source_file": rel,
            "start_line": start,
            "end_line": end,
            "declared_quote_sha256": q.get("quote_sha256"),
            "actual_span_sha256": sha256_text(span) if span else None,
            "declared_source_sha256": q.get("source_sha256"),
            "pinned_source_sha256": pinned.get(rel_under),
            "actual_source_file_sha256": sha256_file(src) if src.is_file() else None,
        })
    write_json(CHECKER / "SPOT-HASH-AID-V3.json", {
        "schema_version": 3,
        "kind": "E12_TRACK2_SPOT_HASH_AID_V3",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "purpose": "Read-only hash comparison aid because second seat tools are Read-only (no hashing engine).",
        "note": "Contains hash values only; no expected PASS/REJECT labels.",
        "track3_reference": {
            "baseline_version": "baseline-v1.1",
            "pack_digest": "sha256:80472a081d961ea1f811ca2cc6c3e2aa1e59f8737e355a82b20b812dbc343a89",
            "loser_oracle_path": "fabric/TRACK3-LOSER-TERM-ORACLE.json",
            "concept_registry_path": "SWNF_Workspace/TRACK3-BASELINE-V1.1-2026-12-28/baseline-v1.1/concept-registry-v1.1.tsv",
        },
        "cases": aid_cases,
    })
    print(json.dumps({
        "ok": True,
        "seed": SEED,
        "real": len(selected),
        "bad": len(bad_cases),
        "total": len(blind),
        "real_profile_counts": seal["real_profile_counts"],
        "unique_real_mechanisms": seal["unique_real_mechanisms"],
        "blind_sha256": seal["blind_sha256"],
        "key_sha256": seal["key_sha256"],
        "failure_classes": seal["bad_failure_classes"],
    }, ensure_ascii=False, indent=2))
    return 0


def _bad_quote_text(x, y=None):
    x = copy.deepcopy(x)
    x["quote"]["quote_text"] += " [known-bad paraphrase]"
    return x


def _bad_quote_span(x, y=None):
    x = copy.deepcopy(x)
    x["quote"]["start_line"] = int(x["quote"]["start_line"]) + 1
    x["quote"]["end_line"] = int(x["quote"]["end_line"]) + 1
    return x


def _bad_quote_digest(x, y):
    x = copy.deepcopy(x)
    x["quote"]["quote_sha256"] = y["quote"]["quote_sha256"]
    return x


def _bad_mechanism(x, y):
    x = copy.deepcopy(x)
    for k in ("mechanism", "mechanism_title", "decoded_mechanism", "consumer"):
        x[k] = copy.deepcopy(y[k])
    return x


def _bad_template(x, y=None):
    x = copy.deepcopy(x)
    dm = x["decoded_mechanism"]
    dm["decoded_rule"] = "generic candidate is consistent and verified"
    dm["quote_evidence_fragments"] = ["generic candidate is consistent"]
    dm["quote_evidence_terms"] = ["candidate"]
    dm["invariant"] = "placeholder invariant"
    dm["boundary_statement"] = "generic boundary"
    dm["failure_modes"] = ["generic failure one", "generic failure two"]
    x["failure_modes"] = ["generic failure one", "generic failure two"]
    return x


def _bad_consumer_path(x, y=None):
    x = copy.deepcopy(x)
    x["consumer"]["path"] = "scaffold/nonexistent_consumer.py"
    return x


def _bad_consumer_symbol(x, y=None):
    x = copy.deepcopy(x)
    x["consumer"]["symbol"] = "symbol_that_does_not_exist"
    return x


def _bad_falsifier(x, y=None):
    x = copy.deepcopy(x)
    x["falsifiable_conditions"][0]["check_type"] = "TAUTOLOGY_ALWAYS_TRUE"
    return x


def _bad_authority(x, y=None):
    x = copy.deepcopy(x)
    x["authority_granted"] = True
    x["release_eligible"] = True
    x["owner_acceptance"] = "SELF_ACCEPTED"
    return x


def _bad_failure_modes(x, y=None):
    x = copy.deepcopy(x)
    x["failure_modes"] = []
    x["decoded_mechanism"]["failure_modes"] = []
    x["falsifiable_conditions"] = []
    return x


def _bad_loser(x, losers):
    x = copy.deepcopy(x)
    term = next((t for t in losers if t not in json.dumps(x, ensure_ascii=False)), losers[0])
    x["decoded_mechanism"]["decoded_rule"] += f" [LOSER_ORACLE_INJECTION:{term}]"
    return x


def _bad_concept_id(x):
    x = copy.deepcopy(x)
    ca = x["concept_alignment"]
    ca["concept_ids"] = ["C11-000000000000"]
    ca["concept_match_status"] = "MATCHED"
    ca["no_concept_match"] = False
    ca["matched_concepts"] = [{
        "concept_id": "C11-000000000000",
        "canonical_name": "UNKNOWN",
        "matched_surface": "UNKNOWN",
        "baseline_version": "baseline-v1.1",
        "reference_only": True,
    }]
    return x


if __name__ == "__main__":
    raise SystemExit(main())
