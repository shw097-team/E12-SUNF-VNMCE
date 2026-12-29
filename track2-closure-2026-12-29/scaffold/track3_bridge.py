"""Read-only bridge to Track3 baseline-v1.1 (Owner accepted 2026-12-29).

The baseline is an external reference layer only.  No Track3 bytes are modified
and no Track3 concept is copied into E12-KAF body terminology without a concept
reference.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

from .common import E12_ROOT, canonical_json, sha256_file, sha256_text

TRACK3_V11_ROOT = E12_ROOT / "SWNF_Workspace" / "TRACK3-BASELINE-V1.1-2026-12-28"
TRACK3_V11_BASE = TRACK3_V11_ROOT / "baseline-v1.1"
TRACK3_V11_MANIFEST = TRACK3_V11_BASE / "BASELINE-MANIFEST.json"
TRACK3_V11_REGISTRY = TRACK3_V11_BASE / "concept-registry-v1.1.tsv"
TRACK3_V11_MAP = TRACK3_V11_BASE / "concept-map-v1-to-v1.1.tsv"
TRACK3_V11_CONFLICTS = TRACK3_V11_BASE / "conflicts-v1.1.tsv"
TRACK3_V11_TRACK2_INTERFACE = TRACK3_V11_ROOT / "interfaces" / "TRACK2.md"
TRACK3_V11_OWNER_ACCEPTANCE = TRACK3_V11_ROOT / "evidence" / "post-acceptance" / "OWNER-ACCEPTANCE-RECEIPT.json"
TRACK3_V11_HANDOFF = TRACK3_V11_ROOT / "HANDOFF.md"
TRACK3_V11_PACK_DIGEST = "sha256:80472a081d961ea1f811ca2cc6c3e2aa1e59f8737e355a82b20b812dbc343a89"
TRACK3_V11_MANIFEST_SHA = "dcc90b0d2624438b9245ff48e3c693f6bca6550d0d0e27a016f1ed9fc6eadf1a"
TRACK3_V11_CONCEPTS_TOTAL = 306
TRACK3_V11_CONFLICTS_TOTAL = 21
TRACK3_V11_PROVENANCE_ONLY = 172411


def _word_present(surface: str, text: str) -> bool:
    if not surface or len(surface.strip()) < 2:
        return False
    s = surface.strip()
    if re.fullmatch(r"[A-Za-z0-9_./+\- =()]+", s):
        return re.search(r"(?<![A-Za-z0-9_])" + re.escape(s) + r"(?![A-Za-z0-9_])", text, re.IGNORECASE) is not None
    return s in text


@lru_cache(maxsize=1)
def verify_baseline_v11() -> dict[str, Any]:
    errors: list[str] = []
    if not TRACK3_V11_MANIFEST.is_file():
        return {"ok": False, "errors": ["MISSING_BASELINE_MANIFEST"], "pack_digest": None}
    manifest = json.loads(TRACK3_V11_MANIFEST.read_text(encoding="utf-8-sig"))
    actual_manifest_sha = sha256_file(TRACK3_V11_MANIFEST)
    if actual_manifest_sha != TRACK3_V11_MANIFEST_SHA:
        errors.append("MANIFEST_SHA_MISMATCH")
    ph = hashlib.sha256()
    total = 0
    for x in manifest.get("files", []):
        p = TRACK3_V11_BASE / x["path"]
        if not p.is_file():
            errors.append(f"MISSING_FILE:{x['path']}")
            continue
        data = p.read_bytes()
        total += len(data)
        if len(data) != x.get("bytes") or hashlib.sha256(data).hexdigest() != x.get("sha256"):
            errors.append(f"FILE_MISMATCH:{x['path']}")
        ph.update(f"{x['path']}\t{x['sha256']}\t{x['bytes']}\n".encode("utf-8"))
    pack_digest = "sha256:" + ph.hexdigest()
    if pack_digest != manifest.get("pack_digest") or pack_digest != TRACK3_V11_PACK_DIGEST:
        errors.append("PACK_DIGEST_MISMATCH")
    owner = json.loads(TRACK3_V11_OWNER_ACCEPTANCE.read_text(encoding="utf-8-sig")) if TRACK3_V11_OWNER_ACCEPTANCE.is_file() else {}
    accepted = owner.get("owner_acceptance") == "ACCEPTED"
    if not accepted:
        errors.append("OWNER_ACCEPTANCE_NOT_ACCEPTED")
    registry = load_concept_registry()
    conflicts = load_conflicts()
    map_counts = load_map_counts()
    if len(registry) != TRACK3_V11_CONCEPTS_TOTAL:
        errors.append(f"REGISTRY_COUNT_{len(registry)}")
    if len(conflicts) != TRACK3_V11_CONFLICTS_TOTAL:
        errors.append(f"CONFLICT_COUNT_{len(conflicts)}")
    if map_counts.get("PROVENANCE_ONLY", 0) != TRACK3_V11_PROVENANCE_ONLY:
        errors.append(f"PROVENANCE_ONLY_{map_counts.get('PROVENANCE_ONLY')}")
    return {
        "ok": not errors,
        "errors": errors,
        "baseline_version": "baseline-v1.1",
        "root": TRACK3_V11_ROOT.relative_to(E12_ROOT).as_posix(),
        "manifest": TRACK3_V11_MANIFEST.relative_to(E12_ROOT).as_posix(),
        "manifest_sha256": actual_manifest_sha,
        "pack_digest": pack_digest,
        "file_count": len(manifest.get("files", [])),
        "bytes_total": total,
        "adopted_concepts": len(registry),
        "conflicts_total": len(conflicts),
        "conflicts_resolved": sum(1 for c in conflicts if c.get("status") == "RESOLVED"),
        "provenance_only": map_counts.get("PROVENANCE_ONLY", 0),
        "track2_interface_path": TRACK3_V11_TRACK2_INTERFACE.relative_to(E12_ROOT).as_posix(),
        "track2_interface_sha256": sha256_file(TRACK3_V11_TRACK2_INTERFACE),
        "owner_acceptance_path": TRACK3_V11_OWNER_ACCEPTANCE.relative_to(E12_ROOT).as_posix(),
        "owner_acceptance_sha256": sha256_file(TRACK3_V11_OWNER_ACCEPTANCE),
        "owner_acceptance": owner.get("owner_acceptance"),
        "owner_acceptance_time_utc": owner.get("owner_acceptance_time_utc"),
        "handoff_path": TRACK3_V11_HANDOFF.relative_to(E12_ROOT).as_posix(),
        "handoff_sha256": sha256_file(TRACK3_V11_HANDOFF),
    }


@lru_cache(maxsize=1)
def load_concept_registry() -> list[dict[str, str]]:
    with TRACK3_V11_REGISTRY.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


@lru_cache(maxsize=1)
def load_conflicts() -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    with TRACK3_V11_CONFLICTS.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            def _json_list(v: str) -> list[str]:
                try:
                    x = json.loads(v)
                    return [str(i) for i in x] if isinstance(x, list) else []
                except Exception:
                    return []
            row = dict(row)
            row["winner_terms_parsed"] = _json_list(row.get("winner_terms", ""))
            row["loser_terms_parsed"] = _json_list(row.get("loser_terms", ""))
            out.append(row)
    return out


@lru_cache(maxsize=1)
def load_map_counts() -> dict[str, int]:
    counts: dict[str, int] = {}
    with TRACK3_V11_MAP.open("r", encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f, delimiter="\t")
        for row in r:
            if row.get("action") == "RETAIN_AS_PROVENANCE_ONLY":
                counts["PROVENANCE_ONLY"] = counts.get("PROVENANCE_ONLY", 0) + 1
            if row.get("action") == "RETAIN_AS_SUPERSEDED_BY":
                counts["SUPERSEDED_BY"] = counts.get("SUPERSEDED_BY", 0) + 1
    return counts


@lru_cache(maxsize=1)
def load_superseded_losers() -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    with TRACK3_V11_MAP.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row.get("action") == "RETAIN_AS_SUPERSEDED_BY":
                out.append({
                    "v1_concept_id": row.get("v1_concept_id", ""),
                    "v1_canonical_name": row.get("v1_canonical_name", ""),
                    "replacement_concept_id": row.get("v1.1_concept_id", ""),
                    "replacement_canonical_name": row.get("v1.1_canonical_name", ""),
                    "reason": row.get("reason", ""),
                })
    return out


@lru_cache(maxsize=1)
def loser_terms() -> list[dict[str, str]]:
    """All loser phrases from 21 conflicts plus 24 superseded canonical names."""
    out: list[dict[str, str]] = []
    for c in load_conflicts():
        for term in c["loser_terms_parsed"]:
            out.append({"term": term, "source": f"conflicts-v1.1.tsv:{c['conflict_id']}", "kind": "CONFLICT_LOSER"})
    for s in load_superseded_losers():
        name = s["v1_canonical_name"].strip()
        if name:
            out.append({"term": name, "source": f"concept-map-v1-to-v1.1.tsv:{s['v1_concept_id']}", "kind": "SUPERSEDED_BY_LOSER"})
    # Deduplicate by term while preserving first source.
    seen: set[str] = set()
    uniq: list[dict[str, str]] = []
    for x in out:
        k = x["term"].lower()
        if k and k not in seen:
            seen.add(k)
            uniq.append(x)
    return uniq


@lru_cache(maxsize=1)
def winner_terms() -> list[str]:
    out: list[str] = []
    for c in load_conflicts():
        out.extend(c["winner_terms_parsed"])
    return list(dict.fromkeys(out))


def find_loser_terms_in_text(text: str) -> list[dict[str, str]]:
    hits = []
    for x in loser_terms():
        if _word_present(x["term"], text):
            hits.append(x)
    return hits


@lru_cache(maxsize=1)
def _concept_surfaces() -> list[tuple[str, str, str]]:
    """(concept_id, canonical_name, surface) for every adopted v1.1 concept."""
    out: list[tuple[str, str, str]] = []
    for r in load_concept_registry():
        cid = r.get("concept_id", "")
        name = r.get("canonical_name", "")
        out.append((cid, name, name))
        aliases = r.get("aliases", "")
        for a in re.split(r"[;,；，]", aliases):
            a = a.strip()
            if a:
                out.append((cid, name, a))
    # Longer surfaces first; dedupe per (cid, surface)
    uniq = {}
    for cid, name, surface in out:
        if len(surface.strip()) >= 2:
            uniq[(cid, surface.lower())] = (cid, name, surface.strip())
    return sorted(uniq.values(), key=lambda x: -len(x[2]))


def align_concepts(text: str, max_concepts: int = 5) -> dict[str, Any]:
    matched: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for cid, name, surface in _concept_surfaces():
        if cid in seen_ids:
            continue
        if _word_present(surface, text):
            matched.append({
                "concept_id": cid,
                "canonical_name": name,
                "matched_surface": surface,
                "baseline_version": "baseline-v1.1",
                "reference_only": True,
            })
            seen_ids.add(cid)
            if len(matched) >= max_concepts:
                break
    concept_ids = [m["concept_id"] for m in matched]
    return {
        "baseline_version": "baseline-v1.1",
        "pack_digest": TRACK3_V11_PACK_DIGEST,
        "adopted_concepts_total": TRACK3_V11_CONCEPTS_TOTAL,
        "match_method": "exact canonical-name or alias occurrence in quote/decoded text; lexical candidate only",
        "matched_concepts": matched,
        "concept_ids": concept_ids if concept_ids else ["NO_CONCEPT_MATCH"],
        "concept_match_status": "MATCHED" if concept_ids else "NO_CONCEPT_MATCH",
        "no_concept_match": not concept_ids,
        "note": "NO_CONCEPT_MATCH is explicit and is not forced onto an unrelated concept.",
    }


def subject_digest(candidate_id: str, quote_sha256: str, concept_ids: list[str]) -> str:
    payload = {
        "baseline_version": "baseline-v1.1",
        "baseline_pack_digest": TRACK3_V11_PACK_DIGEST,
        "candidate_id": candidate_id,
        "quote_sha256": quote_sha256,
        "concept_ids": concept_ids,
    }
    return sha256_text(canonical_json(payload))


def verify_item_bridge(item: dict[str, Any]) -> dict[str, Any]:
    snap = verify_baseline_v11()
    errors: list[str] = []
    if not snap.get("ok"):
        errors.extend(snap.get("errors", []))
    ca = item.get("concept_alignment") or {}
    if ca.get("baseline_version") != "baseline-v1.1":
        errors.append("CONCEPT_ALIGNMENT_BASELINE_MISMATCH")
    if ca.get("pack_digest") != TRACK3_V11_PACK_DIGEST:
        errors.append("CONCEPT_ALIGNMENT_PACK_DIGEST_MISMATCH")
    cids = ca.get("concept_ids") or []
    if not isinstance(cids, list) or not cids:
        errors.append("CONCEPT_IDS_MISSING")
    valid_ids = {r["concept_id"] for r in load_concept_registry()}
    for cid in cids:
        if cid != "NO_CONCEPT_MATCH" and cid not in valid_ids:
            errors.append(f"UNKNOWN_CONCEPT_ID:{cid}")
    if "NO_CONCEPT_MATCH" in cids and len(cids) != 1:
        errors.append("NO_CONCEPT_MATCH_MIXED_WITH_IDS")
    expected_digest = subject_digest(
        str(item.get("candidate_id", "")),
        str((item.get("quote") or {}).get("quote_sha256", "")),
        cids,
    )
    if ca.get("subject_digest") != expected_digest:
        errors.append("SUBJECT_DIGEST_MISMATCH")
    sb = (item.get("sunf_hmgf_binding") or {}).get("baseline_v1_1_ref") or {}
    if sb.get("baseline_version") != "baseline-v1.1" or sb.get("pack_digest") != TRACK3_V11_PACK_DIGEST:
        errors.append("SUNF_AXIS_BASELINE_V11_REF_MISMATCH")
    # Loser terms may not appear in the item's claim fields.
    claim_text = "\n".join([
        str((item.get("quote") or {}).get("quote_text", "")),
        str((item.get("decoded_mechanism") or {}).get("decoded_rule", "")),
        str((item.get("decoded_mechanism") or {}).get("invariant", "")),
        str((item.get("decoded_mechanism") or {}).get("boundary_statement", "")),
        " ".join(item.get("failure_modes") or []),
        " ".join((item.get("decoded_mechanism") or {}).get("forbidden_inferences") or []),
    ])
    loser_hits = find_loser_terms_in_text(claim_text)
    if loser_hits:
        errors.append("KAF_LOSER_TERM_REJECT")
    return {
        "ok": not errors,
        "errors": errors,
        "baseline_pack_digest": TRACK3_V11_PACK_DIGEST,
        "baseline_manifest_sha256": TRACK3_V11_MANIFEST_SHA,
        "loser_hits": loser_hits,
    }
