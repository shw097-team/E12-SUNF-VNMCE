#!/usr/bin/env python3
"""Diversity clustering, effective n, and dictionary term alignment for v2 supply."""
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

SUPPLY = SESSION_DIR / "supply-v2"
ITEMS_DIR = SUPPLY / "items"
DICT_PATH = SESSION_DIR / "dictionary" / "DICTIONARY-LAYER.json"
THRESHOLD = 0.65
CORE_TERMS = {"緣", "業", "道", "德", "勢", "和", "中", "圓滿", "法界"}


def tokens(text: str) -> Counter:
    text = text.lower()
    out = []
    out.extend(re.findall(r"[a-z][a-z0-9_]{1,}", text))
    for seg in re.findall(r"[\u4e00-\u9fff]+", text):
        for n in (2, 3):
            out.extend(seg[i:i + n] for i in range(max(0, len(seg) - n + 1)))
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

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for s, i, j in sims:
        if s >= threshold:
            union(i, j)
    groups: dict[int, list[int]] = {}
    for i in range(len(items)):
        groups.setdefault(find(i), []).append(i)
    clusters = []
    for cid, (_, idxs) in enumerate(
        sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[1][0])), 1
    ):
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
    items = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(ITEMS_DIR.glob("SUP-V2-E12-*.json"))]
    clusters, sims = cluster_items(items, THRESHOLD)
    max_cluster = clusters[0] if clusters else {"size": 0, "share": 0, "cluster_id": None}
    effective_n = len(clusters)  # sum(1/size) across each cluster = number of clusters
    # Also report threshold sensitivity as info, with 0.65 pre-registered primary.
    sensitivity = {}
    for th in (0.55, 0.60, 0.65, 0.70, 0.75, 0.80):
        cs, _ = cluster_items(items, th)
        sensitivity[str(th)] = {
            "clusters": len(cs),
            "effective_n_same_cluster_cap_1": len(cs),
            "max_cluster_size": cs[0]["size"] if cs else 0,
            "max_cluster_share": cs[0]["share"] if cs else 0,
        }
    # Representation sensitivity: quote-only clustering is reported in addition
    # to the conservative full-decoded-text clustering used for effective_n.
    quote_vecs = []
    for it in items:
        qv = tokens(it.get("quote", {}).get("quote_text", ""))
        qnorm = math.sqrt(sum(c * c for c in qv.values()))
        quote_vecs.append((qv, qnorm))
    qsims = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = quote_vecs[i], quote_vecs[j]
            s = 0.0 if not a[1] or not b[1] else sum(a[0][k] * b[0][k] for k in set(a[0]) & set(b[0])) / (a[1] * b[1])
            qsims.append((s, i, j))
    qsims.sort(reverse=True)
    qparent = list(range(len(items)))

    def qfind(x):
        while qparent[x] != x:
            qparent[x] = qparent[qparent[x]]
            x = qparent[x]
        return x

    for s, i, j in qsims:
        if s >= THRESHOLD:
            ri, rj = qfind(i), qfind(j)
            if ri != rj:
                qparent[rj] = ri
    quote_cluster_count = len({qfind(i) for i in range(len(items))}) if items else 0
    dist = {
        "schema_version": 2,
        "kind": "E12_TRACK2_V2_DIVERSITY_REPORT",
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
            "effective_n_definition": "union-find cluster count at cosine >= threshold over TF-weighted decoded representation (same-cluster capped at 1); this is a representation-sensitive conservative proxy, not an information-theoretic statistic",
            "effective_n": effective_n,
            "effective_n_fraction_equivalent": effective_n,
            "raw_to_effective_ratio": effective_n / len(items) if items else 0,
            "representation_sensitivity": {
                "primary_representation": "mechanism_title+decoded_rule+invariant+boundary+failure_modes+forbidden_inferences+quote_evidence_fragments",
                "primary_effective_n": effective_n,
                "quote_only_representation": "quote_text verbatim only",
                "quote_only_clusters_at_primary_threshold": quote_cluster_count,
                "note": "quote-only separation is higher; primary effective_n is the conservative figure used for all threshold claims.",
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
            "track1_minimum_40_raw": len(items) >= 40,
            "track1_minimum_40_on_effective_n": effective_n >= 40,
            "verdict": (
                f"RAW_{len(items)}_EFFECTIVE_N_{effective_n}_BELOW_74_UNKNOWN_FOR_CERTIFICATION"
                if effective_n < 74 else "MEETS_74"
            ),
            "note": (
                f"Raw gate-pass items = {len(items)}; same-cluster Track1 counting discount yields "
                f"effective_n = {effective_n} < 74, so Track1 certification-basis claim is UNKNOWN. "
                "No threshold was lowered and no template items were added."
            ),
        },
    }
    write_json(SUPPLY / "DIVERSITY-REPORT.json", dist)

    # Dictionary term alignment.
    dict_doc = json.loads(DICT_PATH.read_text(encoding="utf-8"))
    entries = dict_doc["entries"]
    surfaces = sorted({e["term"] for e in entries}, key=len, reverse=True)
    by_term = {}
    for e in entries:
        by_term.setdefault(e["term"], e)
    alignments = []
    aligned_count = 0
    for it in items:
        # Term alignment is a lexical candidate aid only. Match verbatim against
        # the pinned quote (never boilerplate decoded text). Single-character
        # core terms require standalone boundaries so '中' inside '中央' is not
        # misreported as alignment.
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
            if True:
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
                "new_terms_pending_review": [],
            })
        else:
            pending = []
            for latin in re.findall(r"[A-Za-z][A-Za-z0-9_/-]{2,}", it["decoded_mechanism"].get("decoded_rule", "")):
                if latin.lower() not in {"and", "the", "not", "with", "only"} and latin not in pending:
                    pending.append(latin)
            if not pending:
                pending = [it["mechanism"]]
            alignments.append({
                "candidate_id": it["candidate_id"],
                "status": "NEW_TERM_PENDING_REVIEW",
                "matches": [],
                "new_terms_pending_review": pending[:5],
            })
    report = {
        "schema_version": 2,
        "kind": "E12_TRACK2_V2_TERM_ALIGNMENT_REPORT",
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
            "new_term_pending_review_items": len(items) - aligned_count,
            "hy_ltk_not_decision_basis": True,
            "alignment_method": "verbatim lexical match in pinned quote only; single-char core terms require standalone boundary; candidate terminology aid, not semantic or authority proof",
        },
        "alignments": alignments,
    }
    write_json(SUPPLY / "TERM-ALIGNMENT-REPORT.json", report)
    write_json(SESSION_DIR / "dictionary" / "TERM-ALIGNMENT.json", report)
    # Add cluster ids to a compact mapping for supply manifest.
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
        "unique_consumers": dist["unique_consumers"],
        "clusters": len(clusters),
        "max_cluster_share": max_cluster["share"],
        "effective_n": effective_n,
        "term_aligned": aligned_count,
        "term_new_pending": len(items) - aligned_count,
        "diversity_sha256": sha256_file(SUPPLY / "DIVERSITY-REPORT.json"),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
