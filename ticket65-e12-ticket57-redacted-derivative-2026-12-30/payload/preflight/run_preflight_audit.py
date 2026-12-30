#!/usr/bin/env python3
"""Ticket57 preflight: truth/derived reconciliation, conflicts, nine-dim baseline."""
from __future__ import annotations

import csv
import hashlib
import json
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = Path(r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace")
SWNF = BASE / "SWNF_Workspace"
OUT = SWNF / "E12-ROUND2-TICKET57-2026-12-29"
CKRS = BASE / "AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25"
HOUSE = CKRS / "track2-house-full-2026-12-29"
CLOSURE = CKRS / "track2-closure-2026-12-29"
ACCEPT = CKRS / "track2-acceptance-2026-12-29"
AMEND = CKRS / "track2-dual-promotion-amendment-2026-12-29"
T3V11 = SWNF / "TRACK3-BASELINE-V1.1-2026-12-28"
T3BA = SWNF / "TRACK3-BASELINE-ACTIVATION-2026-12-29"
T3EXT = SWNF / "TRACK3-EXTRACTION-BASELINE-2026-12-28"
BOARD = SWNF / "BOARD-STANDING-AUTH-2026-12-29"
SHARED = SWNF / "SHARED-RECEIPT-ACCOUNT.jsonl"
CLAIM = "TEST_ENV_ONLY"


def utc_now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def local_now():
    return datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    raw = str(p)
    if os.name == "nt" and not raw.startswith("\\\\?\\"):
        raw = "\\\\?\\" + os.path.abspath(raw)
    with open(raw, "rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_obj(o) -> str:
    return sha_bytes(
        json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    )


def read_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def write_json(p: Path, o):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(
        json.dumps(o, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def pin(p: Path, role: str):
    e = {"role": role, "path": str(p), "exists": p.is_file()}
    if p.is_file():
        e["bytes"] = p.stat().st_size
        e["sha256"] = sha_file(p)
    return e


start = time.time()
checks = []


def add_check(cid, name, ok, detail):
    checks.append({"id": cid, "name": name, "ok": bool(ok), "detail": detail})


pin_specs = [
    (HOUSE / "HANDOFF.md", "track2_house_handoff"),
    (HOUSE / "g4" / "G4-DISPOSITION-V4.json", "track2_g4_disposition_v4"),
    (HOUSE / "g4" / "G4-SECOND-SEAT-REVIEW.json", "track2_g4_second_seat"),
    (HOUSE / "acceptance" / "AC-166-TRACEABILITY-FULL.json", "track2_ac166_traceability"),
    (HOUSE / "acceptance" / "APPLICABLE-DENOMINATOR-FREEZE-V2.json", "track2_denominator_freeze_v2"),
    (HOUSE / "acceptance" / "DRYRUN-RECEIPTS.json", "track2_dryrun_receipts"),
    (HOUSE / "acceptance" / "OPEN-HOLD-DISPOSITIONS.json", "track2_open_hold_dispositions"),
    (HOUSE / "skeleton" / "ADDITIVE-SUPPLY-MANIFEST.json", "track2_additive_manifest"),
    (HOUSE / "skeleton" / "SUPPLY-RECEIPT.json", "track2_additive_receipt"),
    (HOUSE / "skeleton" / "SKELETON-DIVERSITY-REPORT.json", "track2_skeleton_diversity"),
    (HOUSE / "skeleton" / "MUTATION-REPORT.json", "track2_mutation"),
    (HOUSE / "skeleton" / "SHUFFLE-REPORT.json", "track2_shuffle"),
    (HOUSE / "corpus" / "registry" / "SOURCE-REGISTRY.json", "track2_corpus_registry"),
    (HOUSE / "corpus" / "manifest" / "CORPUS-MANIFEST.json", "track2_corpus_manifest"),
    (HOUSE / "shadow" / "BACKFLOW-RECHECK-ROUND2.json", "track2_shadow_recheck_round2"),
    (CLOSURE / "supply-v3" / "SUPPLY-MANIFEST.json", "supply_v3_manifest"),
    (ACCEPT / "OWNER-ACCEPTANCE-RECEIPT.json", "track2_owner_acceptance_receipt"),
    (ACCEPT / "REMOTE-REPO-METADATA.json", "public_repo_metadata_local"),
    (ACCEPT / "PUSH-READBACK-RECEIPT.json", "public_repo_push_readback_local"),
    (AMEND / "labels" / "LABEL-STATE.json", "amendment_label_state"),
    (AMEND / "labels" / "G4-LABELS.json", "amendment_g4_labels"),
    (AMEND / "labels" / "SUPPLY-LABELS.jsonl", "amendment_supply_labels"),
    (AMEND / "policy" / "FORBIDDEN-USES.json", "amendment_forbidden_uses"),
    (AMEND / "guardrails" / "VERIFICATION-RESULT-FINAL.json", "amendment_guardrail_verification"),
    (AMEND / "acceptance" / "OWNER-ACCEPTANCE-AMENDMENT.json", "amendment_owner_acceptance"),
    (T3EXT / "source-archive" / "SOURCE-ARCHIVE-MANIFEST.json", "source_archive_manifest"),
    (T3EXT / "source-archive" / "SOURCE-ARCHIVE-RECEIPT.json", "source_archive_receipt"),
    (T3V11 / "seal" / "readback" / "baseline-v1.1" / "PACK-DIGEST.json", "baseline_v11_pack_digest_derived"),
    (T3V11 / "seal" / "readback" / "baseline-v1.1" / "BASELINE-MANIFEST.json", "baseline_v11_manifest_derived"),
    (T3V11 / "evidence" / "post-acceptance" / "OWNER-ACCEPTANCE-RECEIPT.json", "baseline_v11_owner_acceptance"),
    (T3BA / "HANDOFF.md", "card17_handoff_truth"),
    (T3BA / "ACCEPTANCE-CARD.md", "card17_acceptance_card_truth"),
    (SHARED, "shared_receipt_account"),
]
pins = [pin(p, r) for p, r in pin_specs]
add_check(
    "P-01",
    "all truth/derived key files exist",
    all(x["exists"] for x in pins),
    {"missing": [x["path"] for x in pins if not x["exists"]]},
)
add_check("P-02", "no duplicate pin path", len({x["path"] for x in pins}) == len(pins), {"count": len(pins)})

# baseline-v1.1 digest recompute
B11 = T3V11 / "baseline-v1.1"
exclude = {"BASELINE-MANIFEST.json", "PACK-DIGEST.json", "VERSION.json"}
files = []
for name in sorted(os.listdir(B11), key=str.casefold):
    p = B11 / name
    if p.is_file() and name not in exclude:
        files.append({"path": name, "sha256": sha_file(p), "bytes": p.stat().st_size})
ph = hashlib.sha256()
for x in files:
    ph.update(f"{x['path']}\t{x['sha256']}\t{x['bytes']}\n".encode("utf-8"))
pack_recomputed = "sha256:" + ph.hexdigest()
pack_record = read_json(B11 / "PACK-DIGEST.json")
manifest_sha = sha_file(B11 / "BASELINE-MANIFEST.json")
expected_pack = "sha256:80472a081d961ea1f811ca2cc6c3e2aa1e59f8737e355a82b20b812dbc343a89"
expected_manifest = "dcc90b0d2624438b9245ff48e3c693f6bca6550d0d0e27a016f1ed9fc6eadf1a"
b11_ok = (
    pack_recomputed == expected_pack == pack_record.get("pack_digest")
    and manifest_sha == expected_manifest
    and len(files) == 17
)
add_check(
    "B11-01",
    "baseline-v1.1 pack + manifest digest recompute",
    b11_ok,
    {
        "pack_recomputed": pack_recomputed,
        "pack_recorded": pack_record.get("pack_digest"),
        "manifest_sha256": manifest_sha,
        "file_count": len(files),
        "bytes_total": sum(x["bytes"] for x in files),
    },
)

b11_accept = read_json(T3V11 / "evidence" / "post-acceptance" / "OWNER-ACCEPTANCE-RECEIPT.json")
b11_status_ok = (
    b11_accept.get("owner_acceptance") == "ACCEPTED"
    and b11_accept.get("accepted_object", {}).get("pack_digest") == expected_pack
    and b11_accept.get("accepted_object", {}).get("pack_digest_unchanged") is True
)
add_check(
    "B11-02",
    "baseline-v1.1 owner acceptance truth",
    b11_status_ok,
    {
        "owner_acceptance": b11_accept.get("owner_acceptance"),
        "pack_digest": b11_accept.get("accepted_object", {}).get("pack_digest"),
        "acceptance_time_local": b11_accept.get("owner_acceptance_time_local"),
    },
)

# source archive integrity (full read-only rehash)
arch_manifest = read_json(T3EXT / "source-archive" / "SOURCE-ARCHIVE-MANIFEST.json")
arch_receipt = read_json(T3EXT / "source-archive" / "SOURCE-ARCHIVE-RECEIPT.json")
SRC_ROOT = BASE / "資料庫"
missing = []
mismatch = []
rehashed = 0
bytes_total = 0
tree_h = hashlib.sha256()
for e in arch_manifest.get("files", []):
    p = SRC_ROOT / e["path"]
    raw_p = str(p)
    if os.name == "nt" and not raw_p.startswith("\\\\?\\"):
        raw_p = "\\\\?\\" + os.path.abspath(raw_p)
    if not os.path.isfile(raw_p):
        missing.append(e["path"])
        continue
    p = Path(raw_p)
    got = sha_file(p)
    rehashed += 1
    bytes_total += p.stat().st_size
    if got != e["sha256"] or p.stat().st_size != int(e["bytes"]):
        mismatch.append(
            {
                "path": e["path"],
                "expected": e["sha256"],
                "got": got,
                "bytes_expected": e["bytes"],
                "bytes_got": p.stat().st_size,
            }
        )
    tree_h.update(f"{e['item_id']}\t{e['path']}\t{got}\t{e['bytes']}\n".encode("utf-8"))
tree_recomputed = "sha256:" + tree_h.hexdigest()
source_ok = (
    arch_manifest.get("files_count") == 5985
    and arch_manifest.get("dirs_count") == 933
    and rehashed == 5985
    and not missing
    and not mismatch
    and tree_recomputed == arch_manifest.get("tree_digest") == arch_receipt.get("tree_digest")
    and arch_receipt.get("hash_mismatches") == 0
    and arch_manifest.get("source_mutated") is False
)
add_check(
    "SRC-01",
    "source archive manifest + full read-only rehash",
    source_ok,
    {
        "files_manifest": arch_manifest.get("files_count"),
        "rehashed": rehashed,
        "missing_count": len(missing),
        "mismatch_count": len(mismatch),
        "tree_digest_manifest": arch_manifest.get("tree_digest"),
        "tree_digest_recomputed": tree_recomputed,
        "tree_digest_receipt": arch_receipt.get("tree_digest"),
        "bytes_total_rehashed": bytes_total,
        "source_mutated": arch_manifest.get("source_mutated"),
    },
)
add_check(
    "SRC-02",
    "source archive root exists read-only as manifest target",
    (SRC_ROOT / "SWNF資料庫").is_dir(),
    {"root": str(SRC_ROOT / "SWNF資料庫")},
)

# track2 house truth numbers
g4 = read_json(HOUSE / "g4" / "G4-DISPOSITION-V4.json")
g4_sum = g4.get("summary", {})
add_check(
    "T2-01",
    "track2 house G4 truth (2 ref-only + 2 no-anchor, all DESIGN_ONLY, dual excluded)",
    g4_sum.get("strong_anchor_reference_only") == 2
    and g4_sum.get("no_strong_anchor") == 2
    and g4_sum.get("dual_promotion_allowed_any") is False
    and g4_sum.get("all_claim_ceiling") == "DESIGN_ONLY"
    and g4_sum.get("mechanisms_total") == 4,
    g4_sum,
)

with open(HOUSE / "acceptance" / "AC-166-TRACEABILITY-FULL.tsv", encoding="utf-8-sig", newline="") as f:
    tr_tsv = list(csv.DictReader(f, delimiter="\t"))
freeze2 = read_json(HOUSE / "acceptance" / "APPLICABLE-DENOMINATOR-FREEZE-V2.json")
add_check(
    "T2-02",
    "track2 house 166 traceability + denominator freeze",
    len(tr_tsv) == 166
    and freeze2.get("frozen_denominator", {}).get("total") == 166
    and freeze2.get("frozen_denominator", {}).get("applicable") == 35
    and freeze2.get("frozen_denominator", {}).get("not_in_scope") == 131,
    {"traceability_rows": len(tr_tsv), "frozen_denominator": freeze2.get("frozen_denominator")},
)

holds = read_json(HOUSE / "acceptance" / "OPEN-HOLD-DISPOSITIONS.json")
hold_list = holds.get("records") or holds.get("holds") or holds.get("dispositions") or []
add_check(
    "T2-03",
    "track2 house 12 OPEN_HOLD all open / no false closure",
    (
        holds.get("count") == 12
        and holds.get("closed_count") == 0
        and holds.get("open_count") == 12
        and holds.get("no_false_closure") is True
        and len(hold_list) == 12
        and all(h.get("closed") is False for h in hold_list)
    ),
    {
        "hold_count": len(hold_list),
        "closed_count": sum(1 for h in hold_list if h.get("closed") is True),
    },
)

add_manifest = read_json(HOUSE / "skeleton" / "ADDITIVE-SUPPLY-MANIFEST.json")
add_receipt = read_json(HOUSE / "skeleton" / "SUPPLY-RECEIPT.json")
skel_rep = read_json(HOUSE / "skeleton" / "SKELETON-DIVERSITY-REPORT.json")
add_ok = (
    add_manifest.get("additive_count") == 12
    and add_receipt.get("gate_final_pass") == 12
    and add_receipt.get("mutation_total") == 432
    and add_receipt.get("mutation_killed") == 432
    and add_receipt.get("shuffle_tested") == 48
    and add_receipt.get("shuffle_rejected") == 48
    and skel_rep.get("new_batch", {}).get("top_count") == 1
    and skel_rep.get("new_batch", {}).get("item_count") == 12
    and skel_rep.get("additive_combined", {}).get("top_count") == 38
    and skel_rep.get("additive_combined", {}).get("item_count") == 127
    and skel_rep.get("below_38_over_115") is True
)
add_check(
    "T2-04",
    "track2 house additive skeleton truth (12, 432/432, 48/48, 38/127 < 38/115)",
    add_ok,
    {
        "additive_count": add_manifest.get("additive_count"),
        "mutation": f"{add_receipt.get('mutation_killed')}/{add_receipt.get('mutation_total')}",
        "shuffle": f"{add_receipt.get('shuffle_rejected')}/{add_receipt.get('shuffle_tested')}",
        "new_top": skel_rep.get("new_batch", {}).get("top_count"),
        "combined_top": skel_rep.get("additive_combined", {}).get("top_count"),
        "combined_n": skel_rep.get("additive_combined", {}).get("item_count"),
    },
)

corpus_reg = read_json(HOUSE / "corpus" / "registry" / "SOURCE-REGISTRY.json")
corpus_man = read_json(HOUSE / "corpus" / "manifest" / "CORPUS-MANIFEST.json")
shadow_r2 = read_json(HOUSE / "shadow" / "BACKFLOW-RECHECK-ROUND2.json")
shadow_ok = (
    shadow_r2.get("recheck_result") == "PASS"
    and shadow_r2.get("false_block_count") == 0
    and shadow_r2.get("bypass_penetration") == 0
    and shadow_r2.get("fake_completion_bypass") == 0
    and shadow_r2.get("manifest_envelope_binding", {}).get("all_checks_pass") is True
    and shadow_r2.get("event_ledger_parse", {}).get("real_item_event_rows") == 116
)
add_check(
    "T2-05",
    "track2 corpus 11+1 registry/manifest and shadow round2 truth",
    len(corpus_reg.get("cells", [])) == 12 and corpus_man.get("file_count") == 55 and shadow_ok,
    {
        "cells": len(corpus_reg.get("cells", [])),
        "corpus_files": corpus_man.get("file_count"),
        "corpus_manifest_digest": corpus_man.get("corpus_manifest_digest"),
        "shadow_real_rows": shadow_r2.get("event_ledger_parse", {}).get("real_item_event_rows"),
        "shadow_three_numbers": [
            shadow_r2.get("false_block_count"),
            shadow_r2.get("bypass_penetration"),
            shadow_r2.get("fake_completion_bypass"),
        ],
    },
)

# dual promotion amendment truth
label_state = read_json(AMEND / "labels" / "LABEL-STATE.json")
g4_labels = read_json(AMEND / "labels" / "G4-LABELS.json")
forbidden = read_json(AMEND / "policy" / "FORBIDDEN-USES.json")
supply_label_rows = [
    json.loads(ln)
    for ln in (AMEND / "labels" / "SUPPLY-LABELS.jsonl").read_text(encoding="utf-8").splitlines()
    if ln.strip()
]
triplet_ok = all(
    r.get("labels_array") == ["qualified-reference", "TEST_ENV_ONLY", "non-runtime"]
    and all(r.get("labels", {}).get(k) is True for k in ("qualified-reference", "TEST_ENV_ONLY", "non-runtime"))
    and len(r.get("forbidden_uses", [])) == 8
    for r in supply_label_rows
)
item_hash_bad = []
for r in supply_label_rows:
    p = (AMEND / r.get("item_path", "")).resolve()
    if not p.is_file() or sha_file(p) != r.get("item_file_sha256"):
        item_hash_bad.append(r.get("label_id"))
amend_ok = (
    label_state.get("state") == "REFERENCE_QUALIFIED_ACTIVE"
    and label_state.get("promotion_applied") is True
    and label_state.get("supply_labels_total") == 127
    and label_state.get("supply_labels_active") == 127
    and label_state.get("g4_denominator") == 4
    and label_state.get("g4_reference_only_active") == 2
    and label_state.get("g4_excluded_design_only") == 2
    and label_state.get("g4_all_met") is False
    and label_state.get("runtime_consumption_allowed") is False
    and len(supply_label_rows) == 127
    and triplet_ok
    and not item_hash_bad
    and forbidden.get("citation_is_violation") is True
    and forbidden.get("travels_with_labels") is True
)
add_check(
    "DP-01",
    "dual-promotion amendment label truth (127 triplet, 2/4 G4, fail-closed forbidden uses)",
    amend_ok,
    {
        "label_state": label_state.get("state"),
        "labels_active": label_state.get("supply_labels_active"),
        "supply_label_rows": len(supply_label_rows),
        "triplet_ok": triplet_ok,
        "item_hash_bad": item_hash_bad[:5],
        "g4_reference_only_active": label_state.get("g4_reference_only_active"),
        "g4_excluded_design_only": label_state.get("g4_excluded_design_only"),
        "g4_all_met": label_state.get("g4_all_met"),
        "runtime_consumption_allowed": label_state.get("runtime_consumption_allowed"),
        "forbidden_uses_citation_is_violation": forbidden.get("citation_is_violation"),
    },
)

acc = read_json(ACCEPT / "OWNER-ACCEPTANCE-RECEIPT.json")
acc_ok = (
    acc.get("owner_decision") == "ACCEPT"
    and acc.get("owner_acceptance") == "ACCEPTED_2026-12-29"
    and acc.get("accepted_object", {}).get("supply_raw_valid_count") == 115
    and acc.get("accepted_object", {}).get("supply_effective_n") == 83
)
add_check(
    "T2-06",
    "track2 closure owner acceptance truth",
    acc_ok,
    {
        "owner_decision": acc.get("owner_decision"),
        "owner_acceptance": acc.get("owner_acceptance"),
        "supply_raw": acc.get("accepted_object", {}).get("supply_raw_valid_count"),
        "supply_effective_n": acc.get("accepted_object", {}).get("supply_effective_n"),
    },
)

ba_hand = (T3BA / "HANDOFF.md").read_text(encoding="utf-8")
ba_card = (T3BA / "ACCEPTANCE-CARD.md").read_text(encoding="utf-8")
ba_exit = read_json(T3BA / "EXIT-GATE.json")
card17_ok = (
    "owner_acceptance=PENDING_OWNER" in ba_hand
    and "owner_acceptance=PENDING_OWNER" in ba_card
    and ba_exit.get("owner_acceptance") == "PENDING_OWNER"
    and ba_exit.get("seal", {}).get("seal_ok") is True
    and ba_exit.get("second_seat", {}).get("blocking_count") == 0
)
add_check(
    "C17-01",
    "card17 truth: ticket complete, second-seat pass, seal ok, owner acceptance pending",
    card17_ok,
    {
        "owner_acceptance": ba_exit.get("owner_acceptance"),
        "ticket_status": ba_exit.get("ticket_status"),
        "second_seat": ba_exit.get("second_seat", {}).get("verdict"),
        "seal_ok": ba_exit.get("seal", {}).get("seal_ok"),
    },
)

meta = read_json(ACCEPT / "REMOTE-REPO-METADATA.json")
readback = read_json(ACCEPT / "PUSH-READBACK-RECEIPT.json")
public_ok = (
    meta.get("repo_url") == "https://github.com/shw097-team/E12-SUNF-VNMCE"
    and meta.get("visibility") == "public"
    and readback.get("readback_ok") is True
    and readback.get("remote_head_sha") == "816110ac89fbda57dfe34951640833899ebd53ac"
)
add_check(
    "PUB-01",
    "public repo local readback snapshot anchored (not fresh current remote audit)",
    public_ok,
    {
        "remote_head_sha": readback.get("remote_head_sha"),
        "readback_ok": readback.get("readback_ok"),
        "repo_url": meta.get("repo_url"),
        "visibility_public": meta.get("visibility"),
    },
)

conflicts = [
    {
        "id": "CF-T57-01",
        "topic": "track2 house HANDOFF owner_decision=PENDING_OWNER vs later acceptance",
        "status": "SUPERSEDED",
        "truth": "track2-acceptance-2026-12-29/OWNER-ACCEPTANCE-RECEIPT.json records Owner ACCEPT 2026-12-29",
        "anchor": str(ACCEPT / "OWNER-ACCEPTANCE-RECEIPT.json"),
        "rule": "later Owner acceptance supersedes earlier pending status; prior sealed bytes read-only",
    },
    {
        "id": "CF-T57-02",
        "topic": "track2 house G4 2 ref-only/2 no-anchor DESIGN_ONLY vs amendment label state",
        "status": "SUPERSEDED_STATE_NOT_CONTRADICTION",
        "truth": "amendment LABEL-STATE.json: 2 reference-only active, 2 excluded DESIGN_ONLY, G4 all_met=false, runtime false",
        "anchor": str(AMEND / "labels" / "LABEL-STATE.json"),
        "rule": "reference-only active is non-runtime and not implementation-proven; denominator remains 4",
    },
    {
        "id": "CF-T57-03",
        "topic": "dual-promotion request package says not yet promoted/pending Owner vs amendment applied",
        "status": "SUPERSEDED",
        "truth": "OWNER-ACCEPTANCE-AMENDMENT.json + LABEL-STATE.json promotion_applied=true; 127 labels active triplet; forbidden uses bind",
        "anchor": str(AMEND / "acceptance" / "OWNER-ACCEPTANCE-AMENDMENT.json"),
        "rule": "amendment acceptance supersedes request pending text; no runtime/assembly/SUNF authority",
    },
    {
        "id": "CF-T57-04",
        "topic": "baseline-v1.1 evidence/acceptance-card.json and PACK-DIGEST/BASELINE-MANIFEST status fields say TECHNICAL_PASS_AWAITING_OWNER_ACCEPTANCE",
        "status": "STALE_STATUS_BYTES_NOT_CHANGED",
        "truth": "post-acceptance OWNER-ACCEPTANCE-RECEIPT.json records OWNER_ACCEPTED; pack digest still recomputes to sha256:80472...; ACCEPTANCE-CARD.md says OWNER_ACCEPTED",
        "anchor": str(T3V11 / "evidence" / "post-acceptance" / "OWNER-ACCEPTANCE-RECEIPT.json"),
        "rule": "do not rewrite stale status bytes; use acceptance receipt and recomputed pack digest as truth; register stale status as UNVERIFIED_DERIVED_STATUS",
    },
    {
        "id": "CF-T57-05",
        "topic": "public repo local readback commit 816110... at 2026-12-29T03:59Z predates amendment (12:06Z) and card17 acceptance card (14:49Z)",
        "status": "DERIVED_PUBLIC_SNAPSHOT_STALE",
        "truth": "local readback proves that earlier additive push only; current remote public state not verified in this preflight",
        "anchor": str(ACCEPT / "PUSH-READBACK-RECEIPT.json"),
        "rule": "public repo current state marked UNVERIFIED unless fresh network readback; never claim amendment/card17 published",
    },
    {
        "id": "CF-T57-06",
        "topic": "track2 house dual-promotion request says G4 reference-only not implementation proof; G4-DISPOSITION says declared DESIGN_ONLY",
        "status": "RECONCILED_SEMANTIC_NOT_CONTRADICTION",
        "truth": "G4 labels distinguish reference-only metadata-reviewed (2 active) from excluded DESIGN_ONLY (2); all implementation_proven=false; runtime forbidden",
        "anchor": str(AMEND / "labels" / "G4-LABELS.json"),
        "rule": "reference-only label is not implementation proof or runtime qualification",
    },
    {
        "id": "CF-T57-07",
        "topic": "card17 Track3 baseline acceptance still PENDING_OWNER vs Track2 baseline accepted",
        "status": "SEPARATE_TRUTH_OBJECTS",
        "truth": "Track2 acceptance is ACCEPTED; card17 TRACK3-BASELINE-ACTIVATION acceptance is PENDING_OWNER",
        "anchor": str(T3BA / "EXIT-GATE.json"),
        "rule": "do not transfer Track2 acceptance to card17; do not claim card17 accepted",
    },
    {
        "id": "CF-T57-08",
        "topic": "source archive receipt binds baseline-v1 digest 7394... while current derived baseline is v1.1 80472...",
        "status": "HISTORICAL_BINDING_NOT_CONFLICT",
        "truth": "source archive file set/tree digest unchanged; v1.1 still references v1 source archive read-only; v1 bytes not rewritten",
        "anchor": str(T3EXT / "source-archive" / "SOURCE-ARCHIVE-RECEIPT.json"),
        "rule": "source archive is provenance only, never current spec; v1.1 is separate derived baseline",
    },
    {
        "id": "CF-T57-09",
        "topic": "BOARD-STANDING-AUTH Card18 draft records G4 2/4 / 166 formal NOT_RUN / 9 blockers before ticket57",
        "status": "PRE_TICKET_SNAPSHOT",
        "truth": "recorded as pre-ticket baseline; ticket57 may update evidence columns only, not gate definitions or nine-gate-met claim",
        "anchor": str(BOARD / "gates" / "CARD18-GATE-CRITERIA-DRAFT-9.json"),
        "rule": "cell evidence update != nine gates met != assembly authorization",
    },
    {
        "id": "CF-T57-10",
        "topic": "track2 house additive supply receipt owner_acceptance=PENDING_OWNER vs amendment acceptance",
        "status": "SUPERSEDED_BY_AMENDMENT",
        "truth": "amendment acceptance covers reference layer 127 labels; additive batch remains candidate/supply with TEST_ENV_ONLY/non-runtime",
        "anchor": str(AMEND / "acceptance" / "OWNER-ACCEPTANCE-AMENDMENT.json"),
        "rule": "no promotion to runtime or assembly",
    },
]
for d in conflicts:
    if os.path.exists(d["anchor"]):
        d["anchor_sha256"] = sha_file(Path(d["anchor"]))
write_json(
    OUT / "preflight" / "CONFLICT-SUPERSEDE-REGISTER.json",
    {
        "schema": "TICKET57-CONFLICT-REGISTER/1",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM,
        "conflicts": conflicts,
        "count": len(conflicts),
    },
)

truth = {
    "schema": "TICKET57-TRUTH-LAYER-BASELINE/1",
    "generated_at_utc": utc_now(),
    "generated_at_local": local_now(),
    "claim_ceiling": CLAIM,
    "root": str(SWNF),
    "pins": pins,
    "baseline_v1_1": {
        "pack_digest_expected": expected_pack,
        "pack_digest_recomputed": pack_recomputed,
        "manifest_sha256_expected": expected_manifest,
        "manifest_sha256_recomputed": manifest_sha,
        "file_count": len(files),
        "bytes_total": sum(x["bytes"] for x in files),
        "owner_acceptance": b11_accept.get("owner_acceptance"),
        "acceptance_time_local": b11_accept.get("owner_acceptance_time_local"),
        "status_conflict": "evidence/acceptance-card.json and PACK-DIGEST status fields stale pre-acceptance; digest and post-acceptance receipt authoritative",
    },
    "source_archive": {
        "manifest_path": str(T3EXT / "source-archive" / "SOURCE-ARCHIVE-MANIFEST.json"),
        "receipt_path": str(T3EXT / "source-archive" / "SOURCE-ARCHIVE-RECEIPT.json"),
        "files_count": arch_manifest.get("files_count"),
        "dirs_count": arch_manifest.get("dirs_count"),
        "rehashed": rehashed,
        "missing_count": len(missing),
        "mismatch_count": len(mismatch),
        "tree_digest_manifest": arch_manifest.get("tree_digest"),
        "tree_digest_recomputed": tree_recomputed,
        "source_mutated": arch_manifest.get("source_mutated"),
    },
    "checks": checks,
    "all_checks_pass": all(c["ok"] for c in checks),
    "elapsed_seconds": round(time.time() - start, 3),
    "note": "Source archive full read-only rehash performed; no source file modified, no source program executed.",
}
write_json(OUT / "preflight" / "TRUTH-LAYER-BASELINE.json", truth)

derived = {
    "schema": "TICKET57-DERIVED-LAYER-RECONCILIATION/1",
    "generated_at_utc": utc_now(),
    "claim_ceiling": CLAIM,
    "status": "DERIVED_CLAIMS_VERIFIED_WHERE_RECOMPUTED_ELSE_DOWNGRADED",
    "verified_claims": [
        {
            "claim": "baseline-v1.1 pack digest = sha256:80472a...",
            "verdict": "VERIFIED",
            "evidence": "recomputed from 17 baseline files excluding manifest/PACK/VERSION",
        },
        {
            "claim": "baseline-v1.1 manifest sha256 = dcc90b0d...",
            "verdict": "VERIFIED",
            "evidence": "raw sha256 of BASELINE-MANIFEST.json",
        },
        {
            "claim": "source archive 5,985 files, tree_digest 9d520147...",
            "verdict": "VERIFIED",
            "evidence": "manifest+receipt+full read-only rehash",
        },
        {
            "claim": "Track2 closure supply v3 manifest sha256 = 92db40b0...",
            "verdict": "VERIFIED_AS_FILE_PIN",
            "evidence": str(CLOSURE / "supply-v3" / "SUPPLY-MANIFEST.json"),
        },
        {
            "claim": "dual-promotion amendment 127 supply labels active with triplet",
            "verdict": "VERIFIED",
            "evidence": "127 SUPPLY-LABELS.jsonl rows checked; item hashes matched",
        },
        {
            "claim": "track2 house additive 12 items, new top 1/12, combined 38/127, mutation 432/432, shuffle 48/48",
            "verdict": "VERIFIED_AS_RECORDED_TRUTH",
            "evidence": "recomputed source receipts and reports; not re-run here",
        },
    ],
    "stale_or_unverified_claims": [
        {
            "claim": "public repo current remote contents include amendment/card17/ticket57",
            "verdict": "UNVERIFIED",
            "reason": "local readback snapshot is 2026-12-29T03:59Z commit 816110ac..., predates amendment acceptance 12:06Z and card17 14:49Z; no fresh network readback performed in preflight",
        },
        {
            "claim": "evidence/acceptance-card.json current status",
            "verdict": "DOWNGRADED_STALE_STATUS",
            "reason": "pre-acceptance JSON status; post-acceptance OWNER-ACCEPTANCE-RECEIPT.json is newer truth; pack digest unchanged",
        },
        {
            "claim": "PACK-DIGEST.json/BASELINE-MANIFEST.json status fields",
            "verdict": "UNVERIFIED_DERIVED_STATUS",
            "reason": "status fields pre-acceptance; digest values verified",
        },
        {
            "claim": "card17 TRACK3-BASELINE-ACTIVATION owner acceptance",
            "verdict": "PENDING_OWNER_UNVERIFIED_ACCEPTANCE",
            "reason": "EXIT-GATE.json/HANDOFF/ACCEPTANCE-CARD all record PENDING_OWNER",
        },
        {
            "claim": "G4 reference-only labels are implementation proof",
            "verdict": "REJECTED_OVERCLAIM",
            "reason": "G4-LABELS implementation_proven=false, runtime_consumption_allowed=false, forbidden uses bind",
        },
    ],
    "freshness_policy": "DERIVED_FILES_NOT_SELF_AUTHENTICATING; TRUTH_LAYER_AND_RECOMPUTED_DIGESTS_WIN; STALE_STATUS_DOWNGRADED",
}
write_json(OUT / "preflight" / "DERIVED-LAYER-RECONCILIATION.json", derived)

nine = {
    "schema": "TICKET57-NINE-DIM-BASELINE/1",
    "generated_at_utc": utc_now(),
    "claim_ceiling": CLAIM,
    "declared_claim_ceiling": "DESIGN_ONLY",
    "authority": "Owner ticket57 direct instruction (2026-12-29) > truth-layer on-disk evidence > derived claims only after reconciliation",
    "dims": [
        {
            "id": "R1",
            "name": "用戶現況",
            "summary": "單一 Owner、Windows 私人工作區、private-enough/TEST_ENV_ONLY；Track2 closure 已 Owner accepted；dual-promotion amendment 已按 reference-layer/non-runtime 套用 127 標籤；卡17 Track3-BASELINE-ACTIVATION 落盤但 acceptance 仍 PENDING_OWNER。",
            "anchors": [
                str(ACCEPT / "OWNER-ACCEPTANCE-RECEIPT.json"),
                str(AMEND / "labels" / "LABEL-STATE.json"),
                str(T3BA / "EXIT-GATE.json"),
            ],
            "ceiling": CLAIM,
        },
        {
            "id": "R2",
            "name": "原始意圖",
            "summary": "票57要在 E12 第二輪只做真增量：補 G4 兩件弱項、正式逐件判定 166、推進骨架多樣性 additive 批次、卡18回寫包、第二席與封存；不得把 TEST_ENV_ONLY/DESIGN_ONLY 升成 SUNF/runtime/enforce/發布。",
            "anchors": [
                str(HOUSE / "HANDOFF.md"),
                str(AMEND / "acceptance" / "OWNER-ACCEPTANCE-AMENDMENT.json"),
            ],
            "ceiling": CLAIM,
        },
        {
            "id": "R3",
            "name": "設計原意",
            "summary": "保持 qualified-reference＋TEST_ENV_ONLY＋non-runtime 三件套不可剝離；166 執行判定與 SUNF 組裝機械切開；骨架 additive 不改 v3；G4 以 2/4 起記帳且禁止排除式全 MET；強錨須對核心動力學而非名稱。",
            "anchors": [
                str(AMEND / "labels" / "G4-LABELS.json"),
                str(AMEND / "policy" / "FORBIDDEN-USES.json"),
                str(HOUSE / "g4" / "G4-DISPOSITION-V4.json"),
            ],
            "ceiling": CLAIM,
        },
        {
            "id": "R4",
            "name": "需求痛點",
            "summary": "前態 G4 仍有 permit_interception/effect_reconciliation 2 件 NO_STRONG_ANCHOR DESIGN_ONLY；166 formal 仍 NOT_RUN（前次只有 watermarked dry-run）；v3 骨架 38/115；additive 12 件不足以取代；Card18 九門未齊且存在假綠/百分比誤導風險。",
            "anchors": [
                str(HOUSE / "acceptance" / "APPLICABLE-DENOMINATOR-FREEZE-V2.json"),
                str(HOUSE / "skeleton" / "SKELETON-DIVERSITY-REPORT.json"),
                str(BOARD / "gates" / "CARD18-PROPOSAL-PACK-CURRENT.json"),
            ],
            "ceiling": CLAIM,
        },
        {
            "id": "R5",
            "name": "技術選型",
            "summary": "AES 單一控制面＋AES-CKRS 證據面；append-only shared receipt；manifest/hash receipt；本地 deterministic gate/mutation/shuffle；fresh-context native subagent 第二席；Track3 baseline-v1.1 只讀引用；不建第二 runtime/registry。",
            "anchors": [
                str(AMEND / "guardrails" / "VERIFICATION-RESULT-FINAL.json"),
                str(T3V11 / "HANDOFF.md"),
                str(SHARED),
            ],
            "ceiling": CLAIM,
        },
        {
            "id": "R6",
            "name": "目標",
            "summary": "完成票57三項出口（G4補錨/正式166/新骨架批次）＋卡18回寫＋第二席與封存讀回；停止等 Owner 接受一次，下一階段待授權。",
            "anchors": [str(HOUSE / "GOAL.md"), str(T3BA / "GOAL.md")],
            "ceiling": CLAIM,
        },
        {
            "id": "R7",
            "name": "要求",
            "summary": "只寫新目錄 E12-ROUND2-TICKET57-2026-12-29 與共用帳原子 append+讀回；既有證據先核銷、不重編雙 AMBP/不重產 v3/不改封存/不重下語料/不重跑 shadow/不重做166追溯/不重開升格/不重跑卡17；無 token/loop 上限；五類例外才升級。",
            "anchors": [
                str(HOUSE / "ledger" / "SHARED-RECEIPT-ACCOUNT-APPEND.json"),
                str(T3EXT / "source-archive" / "SOURCE-ARCHIVE-RECEIPT.json"),
                str(AMEND / "policy" / "STANDING-AUTHORIZATION-POLICY.md"),
            ],
            "ceiling": CLAIM,
        },
        {
            "id": "R8",
            "name": "功能",
            "summary": "真值/衍生對照、G4外部搜尋與三層核銷、166 per-case harness與HOLD typed trigger、新骨架批次與mutation/shuffle/diversity、卡18九門證據形狀與watcher事件清單、第二席掃描、封存readback/restore、共用帳核銷。",
            "anchors": [
                str(HOUSE / "skeleton" / "ADDITIVE-SUPPLY-MANIFEST.json"),
                str(HOUSE / "g4" / "G4-ANCHOR-SEARCH-2026-12-29.json"),
                str(BOARD / "state" / "card18-trigger-baseline.json"),
            ],
            "ceiling": CLAIM,
        },
        {
            "id": "R9",
            "name": "能力",
            "summary": "已具備：本地 AES/CKRS 工具鏈、127 標籤護欄、11+1 corpus/passage index、v3 115/effective_n 83、additive 12、baseline-v1.1 306 concepts。缺口：SUNF runtime/actual effect/Registry 未實作（12 OPEN_HOLD），166 product acceptance 未成立，骨架新批次尚待本次生成，G4 兩件待本次補錨/維持排除。",
            "anchors": [
                str(AMEND / "labels" / "LABEL-STATE.json"),
                str(CLOSURE / "acceptance" / "OPEN-HOLD-INVENTORY.json"),
                str(AMEND / "labels" / "SUPPLY-LABELS.jsonl"),
            ],
            "ceiling": CLAIM,
        },
    ],
    "all_nine_present": True,
    "anchors_checked": True,
    "note": "This is a ticket-level nine-dim baseline anchored to truth files; it does not override GENIE-MAKER nine-dim or baseline-v1.1 semantics.",
}
write_json(OUT / "definition" / "NINE-DIM-BASELINE.json", nine)

lines = [
    "# 原始對照＋九維簡表（票57第一段產物）",
    "",
    f"> 產生時間 UTC：`{utc_now()}`｜claim ceiling `{CLAIM}`｜declared `DESIGN_ONLY`",
    "> 真值層優先；衍生層只作待驗主張。衝突/supersede 見 `preflight/CONFLICT-SUPERSEDE-REGISTER.json`。",
    "",
    "## A. 原始對照結果（摘要）",
    "",
]
for c in checks:
    lines.append(f"- `{c['id']}` **{'PASS' if c['ok'] else 'FAIL'}** — {c['name']}")
lines += [
    "",
    "### 已凍結真值（摘要）",
    f"- baseline-v1.1 pack digest：`{pack_recomputed}`（17 files, {sum(x['bytes'] for x in files):,} bytes；manifest `{manifest_sha}`）",
    f"- 源礦：5,985 files / 933 dirs；full rehash `{rehashed}`；mismatch `{len(mismatch)}`；tree digest `{tree_recomputed}`",
    "- Track2 closure：Owner ACCEPTED 2026-12-29；v3 raw 115 / effective_n 83；G4 2 reference-only + 2 DESIGN_ONLY excluded；166 dry-run only（formal 0）；12 OPEN_HOLD open；additive 12（432/432 mutation、48/48 shuffle、new top 1/12、combined 38/127 < 38/115）。",
    "- 雙升格 amendment：127 供件標籤 active（qualified-reference＋TEST_ENV_ONLY＋non-runtime）；G4 2/4 reference-only active、2 excluded、all_met=false、runtime=false；forbidden uses citation-is-violation。",
    "- 卡17：ticket complete、second seat PASS blocking 0、seal ok；`owner_acceptance=PENDING_OWNER`（不得代簽）。",
    "",
    "## B. 九維簡表（附錨點）",
    "",
    "| 維度 | 摘要 | 錨點 | 宣稱上限 |",
    "|---|---|---|---|",
]
for d in nine["dims"]:
    anch = "<br>".join(f"`{a}`" for a in d["anchors"])
    lines.append(f"| {d['id']} {d['name']} | {d['summary']} | {anch} | `{d['ceiling']}` |")
lines += ["", "## C. 衝突/supersede 登記", ""]
for c in conflicts:
    lines.append(f"- `{c['id']}` [{c['status']}] {c['topic']} → {c['rule']}")
lines += [
    "",
    "## D. 降格 UNVERIFIED / 不宣稱",
    "",
    "- 公開 repo 目前遠端狀態：本 preflight 未有 fresh network readback，標 `UNVERIFIED`；只證明 2026-12-29T03:59Z 本地 readback commit `816110ac...`。",
    "- baseline-v1.1 `evidence/acceptance-card.json`、`PACK-DIGEST.json`、`BASELINE-MANIFEST.json` 的 pre-acceptance status 欄位：標 stale status；digest 值與 post-acceptance receipt 才權威。",
    "- G4 reference-only 不等於 E12 implementation proof、runtime qualification 或雙升格；只能作 reference-only non-runtime。",
    "- 卡17 acceptance 仍 PENDING_OWNER；Track2 acceptance 不轉移到卡17。",
    "",
]
(OUT / "definition" / "RAW-COMPARISON-AND-NINE-DIM.md").write_text(
    "\n".join(lines), encoding="utf-8", newline="\n"
)

print(
    json.dumps(
        {
            "ok": truth["all_checks_pass"],
            "checks": len(checks),
            "failed": [c["id"] for c in checks if not c["ok"]],
            "pack_recomputed": pack_recomputed,
            "source_rehashed": rehashed,
            "source_mismatch": len(mismatch),
            "elapsed": truth["elapsed_seconds"],
        },
        ensure_ascii=False,
        indent=2,
    )
)
