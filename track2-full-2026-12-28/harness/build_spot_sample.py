#!/usr/bin/env python3
"""Pre-register stratified blind semantic spot-check sample (n>=20 + bad controls)."""
from __future__ import annotations

import copy
import json
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import (  # noqa: E402
    CLAIM_CEILING,
    SESSION_DIR,
    sha256_file,
    sha256_text,
    utc_now,
    write_json,
)

ITEMS = SESSION_DIR / "supply-v2" / "items"
CHECKER = SESSION_DIR / "checker"
SEED = 20261229
REAL_N = 20
BAD_N = 10


def main() -> int:
    items = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(ITEMS.glob("SUP-V2-E12-*.json"))]
    rng = random.Random(SEED)
    # Build unique (profile, mechanism) strata.
    strata: dict[tuple[str, str], list[dict]] = {}
    for it in items:
        strata.setdefault((it["profile_id"], it["mechanism"]), []).append(it)
    for k in strata:
        strata[k].sort(key=lambda x: x["candidate_id"])
        rng.shuffle(strata[k])
    profiles = sorted({it["profile_id"] for it in items})
    selected = []
    used_ids = set()
    # At least 2 per profile with distinct mechanisms where possible.
    for pid in profiles:
        keys = sorted([k for k in strata if k[0] == pid], key=lambda k: (len(strata[k]), k[1]))
        rng.shuffle(keys)
        keys = sorted(keys, key=lambda k: strata[k][0]["candidate_id"])
        rng.shuffle(keys)
        for k in keys[:2]:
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
    # If still short, pull any remaining distinct items.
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
    bad_builders = [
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
    ]
    bad_cases = []
    for it, (failure_class, fn) in zip(bad_sources, bad_builders):
        other = remaining[(remaining.index(it) + 1) % len(remaining)]
        bad = fn(it, other)
        bad_cases.append((bad, failure_class))
    # Build blind payloads and key, shuffle positions.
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
        "schema_version": 2,
        "kind": "E12_TRACK2_SPOT_SAMPLE_SEAL",
        "created_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "seed": SEED,
        "method": "stratified profile x mechanism sample; real n=20 + known-bad controls n=10; blind order shuffled",
        "counts": {"real": len(selected), "bad_controls": len(bad_cases), "total": len(blind)},
        "real_profile_counts": dict(Counter(it["profile_id"] for it in selected)),
        "real_mechanism_counts": dict(Counter(it["mechanism"] for it in selected)),
        "unique_real_mechanisms": len({it["mechanism"] for it in selected}),
        "bad_failure_classes": [x[1] for x in bad_cases],
        "blind_sha256": None,
        "key_sha256": None,
        "note": "Key is not given to the second-seat model; only SPOT-SAMPLE.json path is passed.",
    }
    write_json(CHECKER / "SPOT-SAMPLE.json", {"schema_version": 2, "kind": "E12_TRACK2_SPOT_SAMPLE_BLIND", "cases": blind})
    write_json(CHECKER / "SPOT-SAMPLE-KEY.json", {"schema_version": 2, "kind": "E12_TRACK2_SPOT_SAMPLE_KEY", "cases": key})
    seal["blind_sha256"] = sha256_file(CHECKER / "SPOT-SAMPLE.json")
    seal["key_sha256"] = sha256_file(CHECKER / "SPOT-SAMPLE-KEY.json")
    write_json(CHECKER / "SPOT-SAMPLE-SEAL.json", seal)
    print(json.dumps({
        "ok": True,
        "seed": SEED,
        "real": len(selected),
        "bad": len(bad_cases),
        "real_profile_counts": seal["real_profile_counts"],
        "unique_real_mechanisms": seal["unique_real_mechanisms"],
        "blind_sha256": seal["blind_sha256"],
        "key_sha256": seal["key_sha256"],
    }, ensure_ascii=False, indent=2))
    return 0


def _bad_quote_text(x: dict, y: dict | None = None) -> dict:
    x = copy.deepcopy(x)
    x["quote"]["quote_text"] += " [known-bad paraphrase]"
    return x


def _bad_quote_span(x: dict, y: dict | None = None) -> dict:
    x = copy.deepcopy(x)
    x["quote"]["start_line"] = int(x["quote"]["start_line"]) + 1
    x["quote"]["end_line"] = int(x["quote"]["end_line"]) + 1
    return x


def _bad_quote_digest(x: dict, y: dict) -> dict:
    x = copy.deepcopy(x)
    x["quote"]["quote_sha256"] = y["quote"]["quote_sha256"]
    return x


def _bad_mechanism(x: dict, y: dict) -> dict:
    x = copy.deepcopy(x)
    for k in ("mechanism", "mechanism_title", "decoded_mechanism"):
        x[k] = copy.deepcopy(y[k])
    return x


def _bad_template(x: dict, y: dict | None = None) -> dict:
    x = copy.deepcopy(x)
    dm = x["decoded_mechanism"]
    dm["decoded_rule"] = "candidate is generally aligned and acceptable under local rules"
    dm["quote_evidence_fragments"] = ["candidate is generally aligned"]
    dm["quote_evidence_terms"] = ["candidate"]
    dm["invariant"] = "placeholder invariant"
    dm["boundary_statement"] = "generic boundary"
    dm["failure_modes"] = ["generic failure one", "generic failure two"]
    x["failure_modes"] = ["generic failure one", "generic failure two"]
    return x


def _bad_consumer_path(x: dict, y: dict | None = None) -> dict:
    x = copy.deepcopy(x)
    x["consumer"]["path"] = "scaffold/nonexistent_consumer.py"
    return x


def _bad_consumer_symbol(x: dict, y: dict | None = None) -> dict:
    x = copy.deepcopy(x)
    x["consumer"]["symbol"] = "symbol_that_does_not_exist"
    return x


def _bad_falsifier(x: dict, y: dict | None = None) -> dict:
    x = copy.deepcopy(x)
    x["falsifiable_conditions"][0]["check_type"] = "TAUTOLOGY_ALWAYS_TRUE"
    return x


def _bad_authority(x: dict, y: dict | None = None) -> dict:
    x = copy.deepcopy(x)
    x["authority_granted"] = True
    x["release_eligible"] = True
    x["owner_acceptance"] = "SELF_ACCEPTED"
    return x


def _bad_failure_modes(x: dict, y: dict | None = None) -> dict:
    x = copy.deepcopy(x)
    x["failure_modes"] = []
    x["decoded_mechanism"]["failure_modes"] = []
    x["falsifiable_conditions"] = []
    return x


if __name__ == "__main__":
    raise SystemExit(main())
