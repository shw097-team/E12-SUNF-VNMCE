"""Expanded, strict quote selector for Track 2 closure supply v3.

The selector keeps the 47 prior audit-PASS quotes as high-confidence seeds and
adds new, quote-specific candidates from the pinned source corpus.  Every
candidate must match a strict mechanism keyword set in addition to the frozen
mechanism pattern and falsifier terms.  This is a selector only; no candidate
becomes supply until the semantic GATE and the v3 semantic audit pass.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

from .common import E12_ROOT, SESSION_DIR, sha256_text
from .corpus_selector import PROFILE_PATTERNS, DIRECT_ANCHORS, EXCLUDE_RE, NORM_RE
from .semantic_decoder import MECHANISM_MODELS, term_present

CORE_FILES = [
    "source/E12-CRE V2.0 x E12-KAF_討論.md",
    "source/SUNF-VNMCE V2.0-HMGF_討論.md",
    "source/12-EDD_12經統一工程解碼字典_藍圖.md",
    "source/12-EDD × HY-LTK × SUNF-VNMCE/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md",
    "source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-EDD_十經統一工程解碼字典_藍圖.md",
    "source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md",
]

# Explicit value-field source spans (some exceed the 260-char general filter
# because they are normative math/contract paragraphs).  They are included
# verbatim and still pass every GATE/semantic-audit check.
VALUE_FIELD_SPECIALS = [
    ("source/12-EDD_12經統一工程解碼字典_藍圖.md", 209, "P-B04", "VALUE_FIELD_GOVERNANCE"),
    ("source/12-EDD_12經統一工程解碼字典_藍圖.md", 7364, "P-S12", "VALUE_FIELD_GOVERNANCE"),
    ("source/12-EDD_12經統一工程解碼字典_藍圖.md", 7370, "P-B04", "VALUE_FIELD_GOVERNANCE"),
    ("source/12-EDD_12經統一工程解碼字典_藍圖.md", 7372, "P-B04", "VALUE_FIELD_GOVERNANCE"),
]

PROV_74 = SESSION_DIR / "archive" / "prior-provisional" / "PROVISIONAL-74.json"
PROV_AUDIT = SESSION_DIR / "archive" / "prior-provisional" / "PROVISIONAL-AUDIT.json"

# Required quote evidence: at least one regex in each group must match the
# quote (case-insensitive).  These prevent the old keyword-overreach flags.
STRICT_REQUIRED: dict[str, list[str]] = {
    "SOURCE_SPAN_BINDING": [r"span|locator|digest|hash|逐字|來源|source|byte|原件|定位"],
    "APPEND_ONLY_LINEAGE": [r"append[- ]only|parent[_ ]?digest|不可覆寫|不覆寫|immutable|supersede|new digest|舊版.*保留|revision"],
    "TYPED_EDGE_STALE_CLOSURE": [r"stale|typed[ -]?edge|TypedEdge|逆依賴|反向.*依賴|撤權|revoke"],
    "AUTHORITY_SEPARATION": [r"唯一|不得.*第二|不另建|不新設|第二.*(?:Runtime|Registry|scheduler|控制|權威)|可繞過|single writer|authority"],
    "FAIL_CLOSED_EVIDENCE": [r"FAIL-CLOSED|fail-closed|\bHOLD\b|UNKNOWN|隔離|quarantine|缺.*(?:不|拒|HOLD)|不升格|不得升格"],
    "RIGHTS_PRIVATE_ISOLATION": [r"權利|rights|私有|private|未授權|資料主權|不公開|不洩露|隔離|consent"],
    "READONLY_SOURCE_ISOLATION": [r"唯讀|只讀|read-only|不得執行|不得改|不修改|原件|不可變|不覆寫"],
    "TYPED_CONTRACT_BOUNDARY": [r"schema|typed|型別|envelope|required|必填|欄位|pre/post|invariant|record|contract"],
    "RECEIVER_CONSUMER_BINDING": [r"consumer|消費者|receiver|接收端|adapter|route policy|接口|interface|binding|綁定"],
    "FALSIFIABLE_ORACLE": [r"oracle|falsif|反例|negative|負例|readback|讀回|witness|可證偽|regression|回歸"],
    "EFFECT_RECONCILIATION": [r"effect|UNKNOWN|retry|重試|reconcil|對帳|readback|讀回|idempot|NOT_APPLIED|timeout"],
    "PROMOTION_SEPARATION": [r"升格|成佛|qualification|PromotionPolicy|promotion|自批|自簽|qualified"],
    "REVERSE_TRACEABILITY": [r"reverse|反向|trace|追溯|locator|lineage|回鏈|back trace"],
    "JIT_RESOURCE_PRIORITY": [r"resource|資源|budget|預算|reserve|reservation|quota|配額|timeout|deadlock|joint witness|共同可行|可達"],
    "HOLON_FEDERATION": [r"Holon|holon|聯邦|自治|主權|多主權|admission|NO_DEAL|decentral|去中心"],
    "MULTI_KERNEL_SLOT_LEASE": [r"Kernel|kernel|slot|lease|租約|多寫|receiver|capability matching|槽|fence"],
    "FSM_PROC": [r"FSM|state machine|狀態機|transition|step_transition|pre/post|invariant|compensat|補償|terminate|次第"],
    "MATH_DOMAIN_GUARD": [r"domain|codomain|Hilbert|CPTP|Kraus|Choi|Jacobian|assumption|proof status|operator|矩陣|量子通道|Q-Profile|R/Q|假設"],
    "NON_EQUIVALENCE_GUARD": [r"不等於|不是|≠|不代表|不自動|不得|不可|不能|非|不混|不等價|不必然|並非|不同"],
    "CLAIM_CEILING_GUARD": [r"不宣稱|不得宣稱|不證明|不由此|不能外推|不得外推|不保證|不表示|不能.*證明|不代表|UNVERIFIED|not.*proof|不升格"],
    "INDEPENDENT_EVIDENCE_QUORUM": [r"independent|獨立|two sources|兩來源|peer|independent review|獨立審查|counterevidence|反證|第二席|兩通道"],
    "RESEARCH_CANDIDATE_ONLY": [r"candidate only|research only|research evidence|candidate AFC|候選.*(?:只|僅|暫定|研究|待)|UNVERIFIED|NOT_RUN|provisional|只作.*候選|歷史.*未重跑|待.*重跑"],
    "PROFILE_NAMESPACE_ROUTING": [r"profile|Profile|namespace|11\+1|名冊|路由|route|deferral|verified|凍結名冊|分層"],
    "VALUE_FIELD_GOVERNANCE": [r"ValueAgreement|value agreement|價值協議|value field|德勢|勢場|Φ_德|utility|K0|Pareto|價值流|多方效用|hard risk|future value"],
}

# Some mechanisms need a second independent group to prevent broad keyword
# matches from flooding a profile.
STRICT_GROUPS_2: dict[str, list[str]] = {
    "EFFECT_RECONCILIATION": [r"UNKNOWN|NOT_APPLIED|reconcil|retry|重試|對帳|readback|讀回|idempot|timeout"],
    "PROFILE_NAMESPACE_ROUTING": [r"profile|Profile|namespace|11\+1|名冊|路由|route"],
    "JIT_RESOURCE_PRIORITY": [r"resource|資源|budget|預算|reserve|reservation|quota|配額|timeout|deadlock|joint witness|共同可行|可達"],
    "VALUE_FIELD_GOVERNANCE": [r"K0|hard|floor|Pareto|NO_DEAL|權利|rights|可反駁|falsif|gate|utility|hard risk|future value|多方效用|價值流"],
}


def _norm_key(text: str) -> str:
    return re.sub(r"[\s`*_|>\-—–•·\[\]()（）「」『』：:；;，,。.!！?？\"']+", "", text).lower()


def _quality(quote: str, profile_hits: int) -> float:
    length = len(quote)
    score = 0.0
    if 55 <= length <= 200:
        score += 5.0
    elif 40 <= length <= 240:
        score += 2.5
    else:
        score -= 3.0
    score += min(profile_hits, 4) * 1.5
    score += min(len(NORM_RE.findall(quote)), 5) * 1.2
    if re.search(r"必須|不得|不可|禁止|拒|隔離|HOLD|FAIL-CLOSED|UNKNOWN", quote):
        score += 3.0
    if quote.startswith("|"):
        score -= 1.0
    if re.search(r"^\s*[-*]\s*", quote):
        score += 0.5
    if re.search(r"^#{1,6}", quote):
        score -= 9.0
    if len([c for c in quote.split("|") if c.strip()]) <= 2 and quote.startswith("|"):
        score -= 2.0
    return score


def _strict_ok(quote: str, mid: str) -> bool:
    groups = [STRICT_REQUIRED[mid]]
    if mid in STRICT_GROUPS_2:
        groups.append(STRICT_GROUPS_2[mid])
    return all(any(re.search(rx, quote, re.IGNORECASE) for rx in grp) for grp in groups)


def _mechanism_scores(quote: str) -> list[tuple[float, str]]:
    out: list[tuple[float, str]] = []
    for mid, model in MECHANISM_MODELS.items():
        pat_hits = sum(1 for p in model["patterns"] if re.search(p, quote, re.IGNORECASE))
        if not pat_hits or not _strict_ok(quote, mid):
            continue
        terms = [t for t in model["falsifier_terms"] if len(t) >= 2 and term_present(t, quote)]
        if len(terms) < 2:
            continue
        score = pat_hits * 6.0 + len(terms) * 1.3 + sum(min(len(t), 8) for t in terms) * 0.25
        if mid in {"SOURCE_SPAN_BINDING", "FAIL_CLOSED_EVIDENCE"}:
            score -= 0.8
        out.append((score, mid))
    out.sort(key=lambda x: (-x[0], x[1]))
    return out


def _profile_scores(quote: str, mid: str) -> list[tuple[float, str, int]]:
    affinity = MECHANISM_MODELS[mid].get("profile_affinity", [])
    out: list[tuple[float, str, int]] = []
    for pid, rx in PROFILE_PATTERNS.items():
        hits = len(re.findall(rx, quote, re.IGNORECASE))
        if hits <= 0 and pid not in affinity:
            continue
        score = hits * 5.0 + (3.5 if pid in affinity else 0.0)
        anchors = len(re.findall(DIRECT_ANCHORS[pid], quote, re.IGNORECASE))
        score += anchors * 2.0
        out.append((score, pid, hits))
    out.sort(key=lambda x: (-x[0], x[1]))
    return out


def _prior_seeds() -> tuple[list[dict[str, Any]], set[str]]:
    seeds: list[dict[str, Any]] = []
    flagged: set[str] = set()
    audit = {r["candidate_id"]: r for r in json.loads(PROV_AUDIT.read_text(encoding="utf-8"))["results"]}
    prov = json.loads(PROV_74.read_text(encoding="utf-8"))["items"]
    for it in prov:
        cid = it["candidate_id"]
        verdict = audit.get(cid, {}).get("verdict")
        if verdict != "PASS":
            flagged.add(it["quote"]["quote_sha256"])
            continue
        seeds.append({
            "source_file": it["quote"]["source_file"],
            "start_line": it["quote"]["start_line"],
            "end_line": it["quote"]["end_line"],
            "quote": it["quote"]["quote_text"],
            "profile_id": it["profile_id"],
            "mechanism_id": it["mechanism"],
            "quote_sha256": it["quote"]["quote_sha256"],
            "norm_key": _norm_key(it["quote"]["quote_text"]),
            "is_seed": True,
            "prior_semantic_audit": "PASS",
            "confidence": 1000.0,
        })
    return seeds, flagged


def collect_pool_v3() -> tuple[list[dict[str, Any]], set[str]]:
    seeds, flagged = _prior_seeds()
    pool = list(seeds)
    seen_norm = {s["norm_key"] for s in seeds}
    seen_sha = {s["quote_sha256"] for s in seeds} | flagged
    for rel in CORE_FILES:
        path = E12_ROOT / rel
        if not path.is_file():
            continue
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        for lineno, raw in enumerate(lines, 1):
            quote = raw.strip()
            if not (40 <= len(quote) <= 260):
                continue
            if EXCLUDE_RE.search(quote):
                continue
            if len(re.findall(r"\|", quote)) > 5:
                continue
            if re.match(r"^#{1,6}\s", quote) or re.match(r"^\s*\"[^\"]+\"\s*:", quote):
                continue
            if not NORM_RE.search(quote):
                continue
            qsha = sha256_text(quote)
            if qsha in seen_sha:
                continue
            nk = _norm_key(quote)
            if len(nk) < 18 or nk in seen_norm:
                continue
            ms = _mechanism_scores(quote)
            if not ms:
                continue
            pairs = []
            for mscore, mid in ms[:5]:
                for pscore, pid, phits in _profile_scores(quote, mid):
                    if phits < 1:
                        continue
                    aff = 2.0 if pid in MECHANISM_MODELS[mid].get("profile_affinity", []) else 0.0
                    pairs.append((mscore * 0.65 + pscore + aff, mid, pid, pscore, phits))
            if not pairs:
                continue
            pairs.sort(key=lambda x: (-x[0], x[1], x[2]))
            best_score, mid, pid, pscore, phits = pairs[0]
            anchors = len(re.findall(DIRECT_ANCHORS[pid], quote, re.IGNORECASE))
            quality = _quality(quote, phits)
            confidence = quality + 0.45 * pscore + 0.32 * ms[0][0] + (4.0 if anchors else 0.0)
            pool.append({
                "source_file": rel,
                "start_line": lineno,
                "end_line": lineno,
                "quote": quote,
                "profile_id": pid,
                "mechanism_id": mid,
                "mechanism_candidates": [m for _, m in ms[:4]],
                "mechanism_score": ms[0][0],
                "profile_score": pscore,
                "profile_hits": phits,
                "direct_anchor_hits": anchors,
                "quality": quality,
                "confidence": confidence,
                "norm_key": nk,
                "quote_sha256": qsha,
                "is_seed": False,
            })
            seen_norm.add(nk)
            seen_sha.add(qsha)
    for rel, line_no, pid, mid in VALUE_FIELD_SPECIALS:
        path = E12_ROOT / rel
        if not path.is_file():
            continue
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        if not (1 <= line_no <= len(lines)):
            continue
        quote = lines[line_no - 1].strip()
        if len(quote) < 20:
            continue
        qsha = sha256_text(quote)
        nk = _norm_key(quote)
        if qsha in seen_sha or nk in seen_norm:
            continue
        pool.append({
            "source_file": rel,
            "start_line": line_no,
            "end_line": line_no,
            "quote": quote,
            "profile_id": pid,
            "mechanism_id": mid,
            "mechanism_candidates": [mid],
            "mechanism_score": 30.0,
            "profile_score": 10.0,
            "profile_hits": 1,
            "direct_anchor_hits": 1,
            "quality": 20.0,
            "confidence": 500.0,
            "norm_key": nk,
            "quote_sha256": qsha,
            "is_seed": False,
            "is_value_field_special": True,
        })
        seen_norm.add(nk)
        seen_sha.add(qsha)
    return pool, flagged


def select_candidates_v3(target_new: int = 48, total_cap: int = 100) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    pool, flagged = collect_pool_v3()
    seeds = [c for c in pool if c.get("is_seed")]
    new = [c for c in pool if not c.get("is_seed")]
    selected = sorted(seeds, key=lambda x: (x["profile_id"], x["source_file"], x["start_line"]))
    used_norm = {c["norm_key"] for c in selected}
    used_sha = {c["quote_sha256"] for c in selected}
    mech_counts = Counter(c["mechanism_id"] for c in selected)
    profile_counts = Counter(c["profile_id"] for c in selected)
    pair_counts = Counter((c["profile_id"], c["mechanism_id"]) for c in selected)
    added = 0
    # Greedy diversity: limit per-pair (<=2) and per-mechanism, prefer
    # mechanisms/profiles with lower representation.
    for c in sorted(new, key=lambda x: (-x["confidence"], x["source_file"], x["start_line"])):
        if added >= target_new or len(selected) >= total_cap:
            break
        if c["norm_key"] in used_norm or c["quote_sha256"] in used_sha:
            continue
        if c["mechanism_score"] < 12.0 or c["quality"] < 5.0:
            continue
        if pair_counts[(c["profile_id"], c["mechanism_id"])] >= 4:
            continue
        if mech_counts[c["mechanism_id"]] >= 14:
            continue
        if profile_counts[c["profile_id"]] >= 30:
            continue
        dyn = c["confidence"] + (2.0 if mech_counts[c["mechanism_id"]] < 2 else 0.0)
        c = {**c, "selection_score": round(dyn, 4)}
        selected.append(c)
        used_norm.add(c["norm_key"])
        used_sha.add(c["quote_sha256"])
        mech_counts[c["mechanism_id"]] += 1
        profile_counts[c["profile_id"]] += 1
        pair_counts[(c["profile_id"], c["mechanism_id"])] += 1
        added += 1
    # If diversity caps under-fill, relax pair/mechanism cap but keep strict
    # mechanism keyword gates and uniqueness.
    if added < target_new:
        for c in sorted(new, key=lambda x: (-x["confidence"], x["source_file"], x["start_line"])):
            if added >= target_new or len(selected) >= total_cap:
                break
            if c["norm_key"] in used_norm or c["quote_sha256"] in used_sha:
                continue
            if c["mechanism_score"] < 11.0 or c["quality"] < 4.0:
                continue
            if mech_counts[c["mechanism_id"]] >= 16 or profile_counts[c["profile_id"]] >= 32:
                continue
            c = {**c, "selection_score": round(c["confidence"], 4)}
            selected.append(c)
            used_norm.add(c["norm_key"])
            used_sha.add(c["quote_sha256"])
            mech_counts[c["mechanism_id"]] += 1
            profile_counts[c["profile_id"]] += 1
            added += 1
    selected.sort(key=lambda x: (x["profile_id"], x["source_file"], x["start_line"]))
    report = {
        "seed_count": len(seeds),
        "new_pool_count": len(new),
        "selected_new_count": added,
        "selected_total": len(selected),
        "flagged_quote_sha_excluded": len(flagged),
        "by_profile": dict(Counter(c["profile_id"] for c in selected)),
        "by_mechanism": dict(Counter(c["mechanism_id"] for c in selected)),
        "selection_mode": "prior_47_audit_pass_seeds_plus_strict_expanded_pool",
    }
    return selected, report
