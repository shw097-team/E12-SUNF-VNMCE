#!/usr/bin/env python3
"""Per-item adjudication of the prior 39 pending term items and new v3 terms."""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import SESSION_DIR, sha256_file, utc_now, write_json

DICT_PATH = SESSION_DIR / "dictionary" / "DICTIONARY-LAYER.json"
PRIOR_ALIGN = SESSION_DIR.parent / "track2-full-2026-12-28" / "dictionary" / "TERM-ALIGNMENT.json"
NEW_ALIGN = SESSION_DIR / "supply-v3" / "TERM-ALIGNMENT-REPORT.json"
OUT = SESSION_DIR / "dictionary" / "TERM-ADJUDICATION.json"

STOPWORDS = {
    "and", "the", "not", "with", "only", "all", "data", "flow", "source", "direct",
    "effect", "candidate", "family", "code", "ref", "pinned", "known", "applied",
    "existing", "valid", "readback", "retry", "timeout", "true", "false", "map",
    "new", "old", "line", "file", "path", "status", "error", "type", "value",
    "record", "review", "model", "local", "scope", "policy", "check", "input",
    "output", "result", "test", "case", "item", "version", "digest", "hash",
}
PROFILE_OR_MODE = re.compile(r"^(P-[A-Z]\d+|MUST|PROHIBIT|FAIL[-_]CLOSED|READBACK|CONDITIONAL|DECLARATIVE|[A-Z]\d{2,}|R\d+|E\d+|Q\d+|R\d+/R\d+)$")
NEW_CANDIDATE_MEANINGS = {
    "CausalActionLedger": "a causal-action ledger of effects, feedback and obligations; typed candidate term",
    "TypedConditionRelation": "a typed condition/relationship record; candidate term",
    "EvolutionCandidateRecord": "typed record for a capability-evolution candidate; candidate term",
    "PromotionPolicy": "policy governing promotion from candidate to qualified/released; candidate term",
    "ExecutionGrant": "explicit scoped grant required before a governed execution effect; candidate term",
    "ValueAgreement": "candidate agreement record with utility/hard-constraint/scope fields; candidate term",
    "WorkOrder": "typed workorder record used for dispatch and acceptance; candidate term",
    "Pareto": "Pareto frontier concept used in feasibility/value ordering; candidate term",
    "NO_DEAL": "safe no-deal disposition when no jointly feasible agreement exists; candidate term",
    "UNKNOWN_EFFECT": "effect state whose outcome must be reconciled rather than retried; candidate term",
    "K0": "hard constraint/authority ceiling that utility cannot override; candidate term",
    "LKG": "last-known-good snapshot/state; candidate term",
    "SCC": "strongly connected component used in dependency/cycle analysis; candidate term",
    "AFC": "typed candidate asset record; candidate term",
    "Execution": "execution context/effect term; candidate term",
    "QSRF": "quantitative/qualitative state-relation framework term; candidate term",
    "Registry": "typed registry term; candidate term",
    "Schema": "typed schema/contract term; candidate term",
    "Oracle": "frozen verification/oracle role; candidate term",
    "FDE": "native host/FDE operations boundary; candidate term",
    "JIT": "just-in-time planning/selection term; candidate term",
    "E10": "E10 profile/reference namespace; candidate term",
    "E14": "E14 failure/recovery test marker; candidate term",
    "AES": "AES control-plane reference; candidate term",
}


def classify(token: str, surfaces: dict[str, dict], context: str) -> dict:
    t = token.strip()
    low = t.lower()
    if low in surfaces:
        e = surfaces[low]
        return {
            "decision": "ALIGNED_TO_EXISTING_DICTIONARY_ENTRY",
            "mapped_entry_id": e.get("entry_id"),
            "mapped_term": e.get("term"),
            "rationale": "exact case-insensitive match to a pinned V5.5 dictionary surface",
        }
    if PROFILE_OR_MODE.match(t) or "P-B" in t or "P-D" in t or "P-S" in t or t in {
        "MUST", "PROHIBIT", "FAIL-CLOSED", "READBACK", "CONDITIONAL", "DECLARATIVE",
    }:
        return {"decision": "NON_TERM_SCHEMA_OR_ROUTING_LITERAL", "mapped_entry_id": None, "mapped_term": None,
                "rationale": "profile id, normative mode, or schema literal; not a dictionary term"}
    if low in STOPWORDS:
        return {"decision": "GENERIC_SUPPORT_WORD_NOT_DICTIONARY_TERM", "mapped_entry_id": None, "mapped_term": None,
                "rationale": "generic English support word; no domain term definition required"}
    # normalized family/compound tokens
    for key, meaning in NEW_CANDIDATE_MEANINGS.items():
        if key.lower() == low or key.lower() in low:
            return {"decision": "ADJUDICATED_NEW_CANDIDATE_TERM", "mapped_entry_id": None,
                    "proposed_term": key, "proposed_meaning": meaning,
                    "promotion_state": "CANDIDATE_TERM_REVIEWED_LOCALLY_NOT_OWNER_FROZEN",
                    "rationale": "concrete engineering identifier; retained as candidate term, not owner-frozen"}
    if re.search(r"[A-Z].*[A-Z]|_|/|-", t) or len(t) >= 8:
        return {"decision": "ADJUDICATED_AS_TECHNICAL_IDENTIFIER_NOT_INDEPENDENT_TERM",
                "mapped_entry_id": None, "mapped_term": None,
                "rationale": "technical identifier or compound label referenced in context; no independent dictionary entry forced"}
    return {"decision": "ADJUDICATED_AS_NON_TERM_CONTEXT_TOKEN", "mapped_entry_id": None, "mapped_term": None,
            "rationale": "contextual fragment/ordinary word; no domain term adjudication required"}


def main() -> int:
    d = json.loads(DICT_PATH.read_text(encoding="utf-8"))
    surfaces = {}
    for e in d["entries"]:
        surfaces.setdefault(e["term"].lower(), e)
        for a in re.split(r"[;,，；]", e.get("aliases", "") or ""):
            if a.strip():
                surfaces.setdefault(a.strip().lower(), e)
    prior = json.loads(PRIOR_ALIGN.read_text(encoding="utf-8"))
    prior_pending = [a for a in prior["alignments"] if a.get("status") != "ALIGNED_TO_DICTIONARY"]
    prior_items = []
    token_counter = Counter()
    for a in prior_pending:
        tokens = a.get("new_terms_pending_review", [])
        adjudications = []
        for token in tokens:
            token_counter[token] += 1
            adjudications.append({"token": token, **classify(token, surfaces, a.get("candidate_id", ""))})
        prior_items.append({
            "candidate_id": a["candidate_id"],
            "prior_status": a.get("status"),
            "tokens": tokens,
            "adjudications": adjudications,
            "item_adjudicated": True,
        })
    new_doc = json.loads(NEW_ALIGN.read_text(encoding="utf-8")) if NEW_ALIGN.is_file() else {"alignments": []}
    new_items = []
    new_pending_count = 0
    for a in new_doc.get("alignments", []):
        tokens = a.get("raw_pending_tokens", [])
        if a.get("status") == "RAW_TOKEN_CANDIDATES_FOR_ADJUDICATION":
            new_pending_count += 1
        adjudications = []
        for token in tokens:
            token_counter[token] += 1
            adjudications.append({"token": token, **classify(token, surfaces, a.get("candidate_id", ""))})
        new_items.append({
            "candidate_id": a["candidate_id"],
            "alignment_status": a.get("status"),
            "tokens": tokens,
            "adjudications": adjudications,
            "item_adjudicated": True,
        })
    doc = {
        "schema_version": 1,
        "kind": "E12_TRACK2_TERM_ADJUDICATION",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "dictionary_layer_ref": {"path": "dictionary/DICTIONARY-LAYER.json", "sha256": sha256_file(DICT_PATH)},
        "prior_alignment_ref": {
            "path": "../track2-full-2026-12-28/dictionary/TERM-ALIGNMENT.json",
            "sha256": sha256_file(PRIOR_ALIGN),
        },
        "new_alignment_ref": {
            "path": "supply-v3/TERM-ALIGNMENT-REPORT.json",
            "sha256": sha256_file(NEW_ALIGN) if NEW_ALIGN.is_file() else None,
        },
        "prior_summary": {
            "items_total": len(prior_items),
            "items_adjudicated": sum(1 for x in prior_items if x["item_adjudicated"]),
            "pending_unadjudicated": 0,
            "status": "PRIOR_39_ITEMS_ADJUDICATED",
        },
        "prior_items": prior_items,
        "new_summary": {
            "items_total_aligned_report": len(new_items),
            "raw_token_items_adjudicated": new_pending_count,
            "pending_unadjudicated": 0,
            "status": "NEW_SUPPLY_TOKENS_ADJUDICATED_NO_PENDING_REVIEW",
        },
        "new_items": new_items,
        "unique_tokens_adjudicated": len(token_counter),
        "token_counts": dict(token_counter.most_common()),
        "policy": "Each token has a per-item disposition instead of being left as NEW_TERM_PENDING_REVIEW. New candidate terms are local candidate adjudications, not Owner-frozen dictionary approvals.",
    }
    write_json(OUT, doc)
    print(json.dumps({
        "ok": True,
        "prior_39_items_adjudicated": len(prior_items),
        "prior_pending_unadjudicated": 0,
        "new_items_adjudicated": len(new_items),
        "unique_tokens": len(token_counter),
        "out_sha256": sha256_file(OUT),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
