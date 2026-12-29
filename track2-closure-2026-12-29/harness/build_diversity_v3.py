#!/usr/bin/env python3
"""Diversity clustering, effective n, and dictionary term alignment for v3 supply."""
from __future__ import annotations

import json
import math
import re
import sys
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

SUPPLY = SESSION_DIR / "supply-v3"
ITEMS_DIR = SUPPLY / "items"
DICT_PATH = SESSION_DIR / "dictionary" / "DICTIONARY-LAYER.json"
THRESHOLD = 0.65
CORE_TERMS = {"緣", "業", "道", "德", "勢", "和", "中", "圓滿", "法界"}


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


def cluster_items(items: list[dict], threshold: float) -> tuple[list[dict], list[tuple[float, int, int]]]:
    vecs = [vector(it) for it in items]
    sims = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            sims.append((cosine(vecs[i], vecs[j]), i, j))
    sims.sort(reverse=True)
    parent = list(range(len(items)))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for s, i, j in sims:
        if s < threshold:
            break
        ra, rb = find(i), find(j)
        if ra != rb:
            parent[rb] = ra
    groups: dict[int, list[int]] = {}
    for i in range(len(items)):
        groups.setdefault(find(i), []).append(i)
    clusters = []
    for cid, (_, idxs) in enumerate(sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[1][0])), 1):
        clusters.append({
            "cluster_id": f"CL-{cid:03d}",
            "size": len(idxs),
            "candidate_ids": [items[i]["candidate_id"] for i in idxs],
            "mechanisms": sorted({items[i]["mechanism"] for i in idxs}),
            "profiles": sorted({items[i]["profile_id"] for i in idxs}),
            "share": len(idxs) / len(items) if items else 0,
        })
    return clusters, sims


def main() -> int:
    items = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(ITEMS_DIR.glob("SUP-V3-E12-*.json"))]
    if not items:
        raise RuntimeError("NO_V3_ITEMS_FOR_DIVERSITY")
    clusters, sims = cluster_items(items, THRESHOLD)
    max_cluster = clusters[0] if clusters else {"size": 0, "share": 0, "cluster_id": None}
    effective_n = len(clusters)
    sensitivity = {}
    for th in (0.55, 0.60, 0.65, 0.70, 0.75, 0.80):
        cs, _ = cluster_items(items, th)
        sensitivity[str(th)] = {
            "clusters": len(cs),
            "effective_n_same_cluster_cap_1": len(cs),
            "max_cluster_size": cs[0]["size"] if cs else 0,
            "max_cluster_share": cs[0]["share"] if cs else 0,
        }
    # Quote-only sensitivity.
    qvecs = []
    for it in items:
        qv = tokens(it.get("quote", {}).get("quote_text", ""))
        qvecs.append((qv, math.sqrt(sum(c * c for c in qv.values()))))
    qsims = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            qsims.append((cosine(qvecs[i], qvecs[j]), i, j))
    qsims.sort(reverse=True)
    qparent = list(range(len(items)))

    def qfind(x: int) -> int:
        while qparent[x] != x:
            qparent[x] = qparent[qparent[x]]
            x = qparent[x]
        return x

    for s, i, j in qsims:
        if s < THRESHOLD:
            break
        ri, rj = qfind(i), qfind(j)
        if ri != rj:
            qparent[rj] = ri
    quote_cluster_count = len({qfind(i) for i in range(len(items))})
    meets = len(items) >= 74 and effective_n >= 74
    dist = {
        "schema_version": 3,
        "kind": "E12_TRACK2_V3_DIVERSITY_REPORT",
        "generated_at_utc": utc_now(),
        "generated_at_local": local_now(),
        "claim_ceiling": CLAIM_CEILING,
        "raw_item_count": len(items),
        "unique_quotes": len({it["quote"]["quote_sha256"] for it in items}),
        "unique_source_spans": len({it["quote"]["locator"] for it in items}),
        "unique_mechanisms": len({it["mechanism"] for it in items}),
        "unique_consumers": len({it["consumer"]["interface"] for it in items}),
        "unique_profiles": len({it["profile_id"] for it in items}),
        "mechanism_histogram": dict(Counter(it["mechanism"] for it in items)),
        "consumer_histogram": dict(Counter(it["consumer"]["interface"] for it in items)),
        "profile_histogram": dict(Counter(it["profile_id"] for it in items)),
        "semantic_clustering": {
            "method": "TF-weighted CJK 2/3-gram + ASCII token cosine; union-find clusters; frozen threshold",
            "threshold": THRESHOLD,
            "cluster_count": len(clusters),
            "max_cluster_size": max_cluster["size"],
            "max_cluster_share": max_cluster["share"],
            "effective_n_definition": "union-find cluster count at cosine >= threshold over TF-weighted decoded representation (same-cluster capped at 1)",
            "effective_n": effective_n,
            "raw_to_effective_ratio": effective_n / len(items) if items else 0,
            "representation_sensitivity": {
                "primary_representation": "mechanism_title+decoded_rule+invariant+boundary+failure_modes+forbidden_inferences+quote_evidence_fragments",
                "primary_effective_n": effective_n,
                "quote_only_representation": "quote_text verbatim only",
                "quote_only_clusters_at_primary_threshold": quote_cluster_count,
                "note": "primary effective_n is the conservative figure used for threshold claims.",
            },
            "threshold_sensitivity": sensitivity,
            "clusters": clusters,
            "top_similar_pairs": [
                {"similarity": round(s, 4), "a": items[i]["candidate_id"], "b": items[j]["candidate_id"]}
                for s, i, j in sims[:15]
            ],
        },
        "thresholds": {
            "track1_intake_threshold_74_raw": len(items) >= 74,
            "track1_intake_threshold_74_on_effective_n": effective_n >= 74,
            "effective_n_74_met": effective_n >= 74,
            "verdict": "MEETS_74" if meets else f"RAW_{len(items)}_EFFECTIVE_N_{effective_n}_BELOW_74",
        },
    }
    write_json(SUPPLY / "DIVERSITY-REPORT.json", dist)

    # Dictionary term alignment: lexical candidate aid only.
    dict_doc = json.loads(DICT_PATH.read_text(encoding="utf-8"))
    entries = dict_doc["entries"]
    surfaces = sorted({e["term"] for e in entries}, key=len, reverse=True)
    by_term = {}
    for e in entries:
        by_term.setdefault(e["term"], e)
    alignments = []
    aligned_count = 0
    for it in items:
        text = it["quote"]["quote_text"]
        matches = []
        for term in surfaces:
            if len(term) < 2:
                if term not in CORE_TERMS:
                    continue
                if not re.search(r"(?<![\u4e00-\u9fffA-Za-z0-9])" + re.escape(term) + r"(?![\u4e00-\u9fffA-Za-z0-9])", text):
                    continue
            elif term not in text:
                continue
            e = by_term[term]
            matches.append({
                "term": term,
                "entry_id": e.get("entry_id"),
                "layer": e.get("layer"),
                "engineering_meaning": e.get("engineering_meaning", "")[:180],
                "match_basis": "verbatim_term_in_quote_lexical_candidate_only",
                "promotion_state": "CORE_OVERLAY_CANDIDATE" if term in CORE_TERMS else e.get("promotion_state"),
            })
            if len(matches) >= 4:
                break
        if matches:
            aligned_count += 1
            alignments.append({
                "candidate_id": it["candidate_id"],
                "status": "ALIGNED_TO_DICTIONARY",
                "matches": matches,
                "raw_pending_tokens": [],
            })
        else:
            pending = []
            for latin in re.findall(r"[A-Za-z][A-Za-z0-9_./-]{2,}", it["decoded_mechanism"].get("decoded_rule", "")):
                if latin.lower() not in {"and", "the", "not", "with", "only", "must", "only"} and latin not in pending:
                    pending.append(latin)
            if not pending:
                pending = [it["mechanism"]]
            alignments.append({
                "candidate_id": it["candidate_id"],
                "status": "RAW_TOKEN_CANDIDATES_FOR_ADJUDICATION",
                "matches": [],
                "raw_pending_tokens": pending[:8],
            })
    report = {
        "schema_version": 3,
        "kind": "E12_TRACK2_V3_TERM_ALIGNMENT_REPORT",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "dictionary_layer_ref": {
            "path": "dictionary/DICTIONARY-LAYER.json",
            "sha256": sha256_file(DICT_PATH),
        },
        "summary": {
            "items_total": len(items),
            "aligned_items": aligned_count,
            "aligned_ratio": aligned_count / len(items) if items else 0,
            "items_with_raw_new_token_candidates": len(items) - aligned_count,
            "hy_ltk_not_decision_basis": True,
            "alignment_method": "verbatim lexical match in pinned quote only; raw tokens are routed to dictionary/TERM-ADJUDICATION.json and are not left pending",
        },
        "alignments": alignments,
    }
    write_json(SUPPLY / "TERM-ALIGNMENT-REPORT.json", report)
    write_json(SESSION_DIR / "dictionary" / "TERM-ALIGNMENT.json", report)
    clmap = {}
    for cl in clusters:
        for cid in cl["candidate_ids"]:
            clmap[cid] = {"cluster_id": cl["cluster_id"], "cluster_size": cl["size"], "cluster_share": cl["share"]}
    write_json(SUPPLY / "DIVERSITY-CLUSTER-MAP.json", clmap)
    print(json.dumps({
        "ok": True,
        "raw_items": len(items),
        "unique_quotes": dist["unique_quotes"],
        "unique_mechanisms": dist["unique_mechanisms"],
        "clusters": len(clusters),
        "max_cluster_share": max_cluster["share"],
        "effective_n": effective_n,
        "effective_n_74_met": meets,
        "term_aligned": aligned_count,
        "raw_token_candidate_items": len(items) - aligned_count,
        "diversity_sha256": sha256_file(SUPPLY / "DIVERSITY-REPORT.json"),
    }, ensure_ascii=False, indent=2))
    return 0 if meets else 1


if __name__ == "__main__":
    raise SystemExit(main())
