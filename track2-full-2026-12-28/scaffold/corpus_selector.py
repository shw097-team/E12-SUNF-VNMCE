"""Deterministic selector for real source spans for v2 decode supply.

Selection is quote-specific: each line must match a frozen mechanism pattern
AND contain mechanism evidence terms. Profile affinity is computed from the
profile routing hypotheses, with mechanism affinity as tie-breaker. No random
template rotation is used.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

from .common import E12_ROOT, sha256_text
from .semantic_decoder import MECHANISM_MODELS, PROFILES, term_present

DICT_REL = "source/12-EDD_12經統一工程解碼字典_藍圖.md"
GLOBAL_REL = "source/12-EDD × HY-LTK × SUNF-VNMCE/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md"

SOURCE_SPECS = [
    (DICT_REL, [
        (114, 245), (266, 310), (317, 365),
        (4919, 5130), (5444, 5712),
        (6269, 6325), (6357, 6463), (6483, 6658),
        (6759, 6900), (7068, 7176), (7258, 7433),
    ]),
    (GLOBAL_REL, [
        (136, 618), (2350, 2403), (2840, 3745),
        (4829, 4911), (5146, 6200),
        (6269, 6325), (6325, 6463), (6483, 6658),
        (6730, 6900), (7068, 7176), (7258, 7433),
    ]),
]

PROFILE_PATTERNS = {
    "P-B01": r"(?<!大妙)金剛|無我|身份|身分|identity|capability scope|revocation|多 Agent|Actor|主權|O16|O15|能力範圍|撤銷|委派|治理|授權|角色",
    "P-B02": r"中論|根本中頌|緣起|因果|條件|typed relation|依賴|dependency|constraint|causal|四句|邏輯|關聯|typed edge",
    "P-B03": r"法華|成佛|升格|promotion|Skill|Plugin|Stack|Profile|OS|能力演化|資格|qualification|方便|一乘|任務驗收|技能|升遷|能力資產",
    "P-B04": r"華嚴|佛剎|世界海|多尺度|multi-scale|Holon|holon|生態|Ecosystem|Organism|聯邦|federat|宇宙|universe|因陀羅|Holarchy|Biosphere|Population|Community|語意宇宙",
    "P-B05": r"心經|最小充分|最小化|minimal|interface|型別|type|pre/post|invariant|前置|後置|不變量|五蘊|介面|Minimal Executable",
    "P-B06": r"金剛頂|次第|儀軌|FSM|state machine|有限狀態機|狀態機|transition|invoke|observe|reconcile|terminate|effect|readback|讀回|補償|step_transition|作用程序|程序契約",
    "P-B08": r"大妙|明王|Kernel|kernel|slot|槽|lease|租約|多寫|receiver|capability roles|多 Kernel|capability matching|槽位|多核心|角色.*權力",
    "P-S12": r"Jacobian|晶格|協同|ER=EPR|對偶|全息|數理|Hilbert|CPTP|Kraus|Choi|adjoint|domain|codomain|assumption|proof|Lean|QF0|numeric|exact|hypothesis|Q-only|R/Q|HQMCF|IR4|formalism|量子|矩陣|算子|公式|物理|正反例",
}

EXCLUDE_RE = re.compile(
    r"https?://|filecite|Attachment|^#|^```|^\{|^\}|^\s*[\[\]]|"
    r"MISSING|NOT_RUN|本輪未|無下載|待.*重跑|^\|?\s*[-:| ]+\|?$|"
    r"file:|^Prompt:|^\|\s*W\d{2}\s*\||^\|\s*[A-Z]\d\d?\s*\||"
    r"^\|\s*P-(?:B0[1-8]|D09|D10|D11|S12)\s*\||"
    r"^如要|^請|^你必須針對以上|^來源：|^\s*-\s*file:|"
    r"P-B07|P-D09|P-D10|P-D11|楞嚴|太乙|皇極|道德經|V5\.5|"
    r"無為|元神|識神|元會運世|象／物|"
    r"echo ['\"]|可保存為 tests|repo admin readback|GitHub check|保留現有 names|"
    r"本回合|本輪|前回合|歷史.*未重跑|未重跑|fixture|U03 L|上一輪|上回合|下一階段|待新 session"
    r"|^\s*(?:if|for|def|return|import|class)\b|strict_int|"
    r"^\|\s*CR\d+\s*\|"
)

DIRECT_ANCHORS = {
    "P-B01": r"(?<!大妙)金剛經|(?<!大妙)金剛／|無我|capability scope|revocation|Sub-agent|Swarm|多 Agent|Agent.*(?:協作|治理|權限)",
    "P-B02": r"根本中頌|中論|緣起|四句|TypedConditionRelation|CausalActionLedger",
    "P-B03": r"法華經|法華|成佛|一佛乘|Skill|Plugin|Stack|PromotionPolicy",
    "P-B04": r"華嚴經|華嚴|佛剎|世界海|因陀羅|十地|Holon|Holarchy",
    "P-B05": r"心經|五蘊|色空|無所得|Minimal Executable Interaction Contract|minimal_interface",
    "P-B06": r"金剛頂經|金剛頂|次第|儀軌|step_transition|FSM|finite state",
    "P-B08": r"大妙|明王|多 Kernel|bind_kernels|capability roles|slot|slot drift",
    "P-S12": r"Jacobian|CPTP|Hilbert|對偶|ER=EPR|IR4|HQMCF|QF0|D4 math|Kraus|Choi|adjoint",
}

NORM_RE = re.compile(
    r"必須|不得|不可|不能|禁止|需|只|應|若|缺|拒|隔離|保留|先|才|"
    r"不是|不代表|不等於|不自動|不必然|不另建|不新設|可|為|採|建立|"
    r"綁定|寫入|保存|返回|限制|要求|淘汰|升級|降級|升格|通過|失敗|"
    r"write|must|required|reject|forbid|shall|only|no |not "
)

PROFILE_QUOTAS = {
    "P-B01": 9,
    "P-B02": 9,
    "P-B03": 9,
    "P-B04": 10,
    "P-B05": 9,
    "P-B06": 10,
    "P-B08": 9,
    "P-S12": 9,
}

# Quality-control drops identified during the LOOP/RCA semantic audit:
# these spans are too generic or route-misaligned for the mechanism they
# trigger; they are skipped rather than forced into supply.
DROPPED_SOURCES = {
    (GLOBAL_REL, 3657),   # P-B01 route mismatch; capability-evolution sovereignty
    (GLOBAL_REL, 5583),   # broad architecture sentence; only 'typed' keyword
    (GLOBAL_REL, 5261),   # Holon definition, no federation/admission predicate
    (GLOBAL_REL, 6575),   # Holon general responsibility list, not federation rule
    (GLOBAL_REL, 6826),   # external SUNMF model capability, not federation rule
    (GLOBAL_REL, 3280),   # general Native Runtime constraint, not JIT priority
    (GLOBAL_REL, 252),    # Stack/Profile wiring summary, no real consumer binding
    (DICT_REL, 229),      # construction sequence, not math domain guard
    (GLOBAL_REL, 179),    # dictionary passage; not effect reconciliation specifically
    (GLOBAL_REL, 285),    # generic control-plane data-flow note; profile mismatch
    (DICT_REL, 5591),     # Stack/Profile wiring summary; no real consumer binding
    (GLOBAL_REL, 3161),   # research source framing, not Holon federation rule
    (GLOBAL_REL, 229),    # W-Q0 construction sequence, not math domain guard
    (DICT_REL, 173),      # AFC field inventory, not math domain guard
    (DICT_REL, 6892),     # R/Q profile separation note; not domain guard
    (GLOBAL_REL, 7416),   # JIT runtime Observe step, not FSM transition contract
    (GLOBAL_REL, 275),    # effect reconciliation row, not consumer interface binding
}

SEED_SPECS = [
    (GLOBAL_REL, 2947, "P-B01", None),
    (GLOBAL_REL, 2945, "P-B01", "NON_EQUIVALENCE_GUARD"),
    (GLOBAL_REL, 5726, "P-B01", "NON_EQUIVALENCE_GUARD"),
    (GLOBAL_REL, 5764, "P-B01", "PROFILE_NAMESPACE_ROUTING"),
    (GLOBAL_REL, 2970, "P-B02", None),
    (GLOBAL_REL, 3325, "P-B05", "NON_EQUIVALENCE_GUARD"),
    (GLOBAL_REL, 3332, "P-B05", "NON_EQUIVALENCE_GUARD"),
    (GLOBAL_REL, 3333, "P-B05", "PROMOTION_SEPARATION"),
    (GLOBAL_REL, 6926, "P-B04", "VALUE_FIELD_GOVERNANCE"),
    (GLOBAL_REL, 3364, "P-B06", "EFFECT_RECONCILIATION"),
    (GLOBAL_REL, 3390, "P-B06", "FALSIFIABLE_ORACLE"),
]


def _norm_key(text: str) -> str:
    return re.sub(r"[\s`*_|>\-—–•·\[\]()（）「」『』：:；;，,。.!！?？\"']+", "", text).lower()


def _mechanism_scores(quote: str) -> list[tuple[float, str]]:
    scored = []
    ql = quote.lower()
    for mid, model in MECHANISM_MODELS.items():
        pat_hits = sum(1 for p in model["patterns"] if re.search(p, quote, re.IGNORECASE))
        if not pat_hits:
            continue
        matched_terms = [t for t in model["falsifier_terms"] if len(t) >= 2 and term_present(t, quote)]
        if not matched_terms:
            continue
        term_score = sum(min(len(t), 8) for t in matched_terms)
        score = pat_hits * 6 + term_score * 0.8 + len(matched_terms) * 0.6
        # Penalize very generic mechanism matches on profile/governance boilerplate.
        if mid in {"SOURCE_SPAN_BINDING", "FAIL_CLOSED_EVIDENCE"}:
            score -= 1.0
        if mid == "PROFILE_NAMESPACE_ROUTING":
            score -= 0.5
        scored.append((score, mid))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return scored


def _profile_scores(quote: str, mechanism_id: str) -> list[tuple[float, str]]:
    out = []
    affinity = MECHANISM_MODELS[mechanism_id].get("profile_affinity", [])
    for pid, rx in PROFILE_PATTERNS.items():
        hits = len(re.findall(rx, quote, re.IGNORECASE))
        score = hits * 5.0
        if pid in affinity:
            score += 3.5
        if hits == 0 and pid in affinity:
            score += 1.2
        if hits == 0 and pid not in affinity:
            continue
        if hits > 0 or pid in affinity:
            out.append((score, pid))
    # Do not assign when there is no explicit profile keyword at all.
    if not out:
        return []
    out.sort(key=lambda x: (-x[0], x[1]))
    return out


def _quality(quote: str, profile_hits: int) -> float:
    length = len(quote)
    score = 0.0
    if 65 <= length <= 190:
        score += 4.0
    elif 45 <= length <= 240:
        score += 2.0
    else:
        score -= 2.0
    score += min(profile_hits, 4) * 1.5
    score += min(len(NORM_RE.findall(quote)), 5) * 1.2
    if re.search(r"必須|不得|不可|禁止|拒|隔離|HOLD|FAIL-CLOSED", quote):
        score += 3.0
    if quote.startswith("|"):
        score -= 0.8
    if re.search(r"`[^`]{1,24}`", quote):
        score += 0.5
    if re.search(r"^\s*[-*]\s*", quote):
        score += 0.5
    if "P-B07" in quote or "P-D09" in quote or "P-D10" in quote or "P-D11" in quote:
        score -= 4.0
    if re.search(r"^#{1,6}", quote):
        score -= 8.0
    if re.search(r"^\s*\||\|[^|]*\|", quote) and len([c for c in quote.split("|") if c.strip()]) <= 2:
        score -= 2.0
    return score


def collect_pool() -> list[dict[str, Any]]:
    pool: list[dict[str, Any]] = []
    for rel, ranges in SOURCE_SPECS:
        path = E12_ROOT / rel
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        for a, b in ranges:
            for lineno in range(a, min(b, len(lines)) + 1):
                quote = lines[lineno - 1].strip()
                if not (45 <= len(quote) <= 250):
                    continue
                if (rel, lineno) in DROPPED_SOURCES:
                    continue
                if EXCLUDE_RE.search(quote):
                    continue
                if len(re.findall(r"\|", quote)) > 5:
                    continue
                if not NORM_RE.search(quote):
                    continue
                # Reject pure schema/key-like lines.
                if re.match(r'^\s*"[^"]+"\s*:', quote):
                    continue
                mech_scores = _mechanism_scores(quote)
                if not mech_scores:
                    continue
                # Pick the best (mechanism, profile) pair, preferring mechanism
                # affinity and explicit profile anchors over generic overlap.
                pairs = []
                for mscore, mid_c in mech_scores[:6]:
                    aff_ids = MECHANISM_MODELS[mid_c].get("profile_affinity", [])
                    for pscore_c, pid_c in _profile_scores(quote, mid_c):
                        ph = len(re.findall(PROFILE_PATTERNS[pid_c], quote, re.IGNORECASE))
                        if ph == 0 and pid_c not in aff_ids:
                            continue
                        aff = 2.5 if pid_c in aff_ids else 0.0
                        if ph == 0:
                            aff += 1.2
                        pairs.append((mscore * 0.65 + pscore_c + aff, mid_c, pid_c, pscore_c, ph))
                if not pairs:
                    continue
                pairs.sort(key=lambda x: (-x[0], x[1], x[2]))
                _, mid, pid, pscore, phits = pairs[0]
                q_norm = _norm_key(quote)
                if len(q_norm) < 18:
                    continue
                anchor_hits = len(re.findall(DIRECT_ANCHORS[pid], quote, re.IGNORECASE))
                pool.append({
                    "source_file": rel,
                    "start_line": lineno,
                    "end_line": lineno,
                    "quote": quote,
                    "profile_id": pid,
                    "mechanism_id": mid,
                    "mechanism_candidates": [m for _, m in mech_scores[:4]],
                    "mechanism_score": mech_scores[0][0],
                    "profile_score": pscore,
                    "profile_hits": phits,
                    "direct_anchor_hits": anchor_hits,
                    "confidence": (
                        _quality(quote, phits)
                        + 0.45 * pscore
                        + 0.32 * mech_scores[0][0]
                        + (4.5 if anchor_hits > 0 else 0.0)
                    ),
                    "quality": _quality(quote, phits),
                    "norm_key": q_norm,
                    "quote_sha256": sha256_text(quote),
                })
    return pool


def select_candidates(total: int | None = None) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    pool = collect_pool()
    total = total or sum(PROFILE_QUOTAS.values())
    # Deduplicate near-identical source lines, retaining the highest ranked copy.
    best_by_norm: dict[str, dict[str, Any]] = {}
    for c in pool:
        k = c["norm_key"]
        cur = best_by_norm.get(k)
        if cur is None or (c["quality"], c["mechanism_score"], -c["start_line"]) > (
            cur["quality"], cur["mechanism_score"], -cur["start_line"]
        ):
            best_by_norm[k] = c
    unique_pool = list(best_by_norm.values())
    # Curated high-specificity source spans for weak profiles. They are still
    # validated by the same mechanism/profile matchers and semantic GATE.
    index_by_norm = {c["norm_key"]: c for c in unique_pool}
    for rel, line_no, pid, mid_hint in SEED_SPECS:
        path = E12_ROOT / rel
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        if not (1 <= line_no <= len(lines)):
            continue
        quote = lines[line_no - 1].strip()
        if not (20 <= len(quote) <= 260) or EXCLUDE_RE.search(quote):
            continue
        ms = dict((m, s) for s, m in _mechanism_scores(quote))
        chosen_mid = None
        if mid_hint and mid_hint in ms and ms[mid_hint] > 0:
            chosen_mid = mid_hint
        elif not mid_hint:
            # choose highest scoring mechanism compatible with the seed profile
            ordered = sorted(ms.items(), key=lambda kv: -kv[1])
            for m, _ in ordered:
                if pid in MECHANISM_MODELS[m].get("profile_affinity", []) or re.search(
                    PROFILE_PATTERNS[pid], quote, re.IGNORECASE
                ):
                    chosen_mid = m
                    break
        if not chosen_mid:
            continue
        # A seed must still match the frozen mechanism pattern and evidence terms.
        model = MECHANISM_MODELS[chosen_mid]
        if not any(re.search(p, quote, re.IGNORECASE) for p in model["patterns"]):
            continue
        if not any(len(t) >= 2 and term_present(t, quote) for t in model["falsifier_terms"]):
            continue
        phits = len(re.findall(PROFILE_PATTERNS[pid], quote, re.IGNORECASE))
        if phits == 0 and pid not in model.get("profile_affinity", []):
            continue
        qn = _norm_key(quote)
        c = {
            "source_file": rel,
            "start_line": line_no,
            "end_line": line_no,
            "quote": quote,
            "profile_id": pid,
            "mechanism_id": chosen_mid,
            "mechanism_candidates": [chosen_mid],
            "mechanism_score": ms.get(chosen_mid, 10.0),
            "profile_score": phits * 5.0 + (3.5 if pid in model.get("profile_affinity", []) else 0.0),
            "profile_hits": phits,
            "direct_anchor_hits": len(re.findall(DIRECT_ANCHORS[pid], quote, re.IGNORECASE)),
            "quality": _quality(quote, phits),
            "norm_key": qn,
            "quote_sha256": sha256_text(quote),
            "is_seed": True,
        }
        c["confidence"] = (
            c["quality"] + 0.45 * c["profile_score"] + 0.32 * c["mechanism_score"] + 60.0
        )
        if qn in index_by_norm:
            # replace with curated mechanism/profile for this exact quote
            unique_pool = [x for x in unique_pool if x["norm_key"] != qn]
        unique_pool.append(c)
        index_by_norm[qn] = c

    selected: list[dict[str, Any]] = []
    used_norm: set[str] = set()
    mech_counts: dict[str, int] = {}
    profile_selected: dict[str, int] = {}
    # Global confidence selection with diversity constraints. This avoids
    # forcing weak profile matches just to hit equal per-profile quotas.
    cap = 6
    profile_cap = 14
    for c in sorted(unique_pool, key=lambda x: (-x["confidence"], x["source_file"], x["start_line"])):
        if len(selected) >= total:
            break
        if c["norm_key"] in used_norm:
            continue
        if c["profile_hits"] < 1:
            continue
        if mech_counts.get(c["mechanism_id"], 0) >= cap:
            continue
        if profile_selected.get(c["profile_id"], 0) >= profile_cap:
            continue
        # Dynamic diversity adjustment: every profile should have at least a
        # minimal footprint, and under-used mechanisms are preferred.
        dyn = c["confidence"]
        pcount = profile_selected.get(c["profile_id"], 0)
        mcount = mech_counts.get(c["mechanism_id"], 0)
        if pcount < 3:
            dyn += 4.0 - pcount
        if mcount == 0:
            dyn += 2.0
        elif mcount <= 2:
            dyn += 0.8
        selected.append({**c, "selection_score": round(dyn, 4)})
        used_norm.add(c["norm_key"])
        mech_counts[c["mechanism_id"]] = mcount + 1
        profile_selected[c["profile_id"]] = pcount + 1
    if len(selected) < total:
        # Relax mechanism/profile caps only if the strict pass under-fills.
        for c in sorted(unique_pool, key=lambda x: (-x["confidence"], x["source_file"], x["start_line"])):
            if len(selected) >= total:
                break
            if c["norm_key"] in used_norm or c["profile_hits"] < 1:
                continue
            selected.append({**c, "selection_score": round(c["confidence"], 4)})
            used_norm.add(c["norm_key"])
            mech_counts[c["mechanism_id"]] = mech_counts.get(c["mechanism_id"], 0) + 1
            profile_selected[c["profile_id"]] = profile_selected.get(c["profile_id"], 0) + 1
    selected = selected[:total]
    # Assign stable sequence order by profile/line.
    selected.sort(key=lambda x: (x["profile_id"], x["source_file"], x["start_line"]))
    report = {
        "pool_raw": len(pool),
        "pool_unique_norm": len(unique_pool),
        "selected": len(selected),
        "by_profile": profile_selected,
        "by_mechanism": mech_counts,
        "mechanism_cap": cap,
        "profile_cap": profile_cap,
        "selection_mode": "global_confidence_with_diversity_no_template_quota",
    }
    return selected, report
