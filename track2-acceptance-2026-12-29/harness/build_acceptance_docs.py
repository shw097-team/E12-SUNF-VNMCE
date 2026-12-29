#!/usr/bin/env python3
"""Owner acceptance accounting + status-synced copies. Never modifies the sealed closure body."""
from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SESS = HERE
BP = SESS.parent
CLOSURE = BP / "track2-closure-2026-12-29"
CONTROL = SESS / "control"
SYNC = SESS / "status-sync"


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def now_local() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(p: Path) -> str:
    return sha_bytes(p.read_bytes())


def load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def write_json(p: Path, obj) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def apply_exact(text: str, pairs: list[tuple[str, str]], label: str, replacements: list[dict]) -> str:
    out = text
    for before, after in pairs:
        n = out.count(before)
        if n != 1:
            raise RuntimeError(f"REPLACEMENT_COUNT_{label}:{n}:{before[:80]}")
        out = out.replace(before, after, 1)
        replacements.append({"before": before, "after": after, "count": n})
    return out


def main() -> int:
    # 1) Read-only verification of the sealed closure (no writes to closure).
    manifest_path = CLOSURE / "seal" / "SEAL-MANIFEST.json"
    manifest = load(manifest_path)
    missing, mismatches = [], []
    for x in manifest["files"]:
        p = CLOSURE / x["path"]
        if not p.is_file():
            missing.append(x["path"])
            continue
        data = p.read_bytes()
        if len(data) != x["bytes"] or sha_bytes(data) != x["sha256"]:
            mismatches.append(x["path"])
    listed = {x["path"] for x in manifest["files"]}
    extras = []
    for p in CLOSURE.rglob("*"):
        if p.is_file():
            rel = p.relative_to(CLOSURE).as_posix()
            if rel.startswith("seal/") or "__pycache__" in rel or rel.endswith(".pyc"):
                continue
            if rel not in listed:
                extras.append(rel)
    h = hashlib.sha256()
    for x in manifest["files"]:
        h.update((x["path"] + "\x00" + x["sha256"] + "\x00" + str(x["bytes"]) + "\n").encode("utf-8"))
    tree_now = h.hexdigest()
    closure_manifest_sha_now = sha_file(manifest_path)
    unchanged = not missing and not mismatches and not extras and tree_now == manifest["tree_sha256"]
    if not unchanged:
        raise RuntimeError(f"CLOSURE_SEALED_BODY_NOT_UNCHANGED:{len(missing)}:{len(mismatches)}:{len(extras)}")

    closure_exit = load(CLOSURE / "EXIT-GATE.json")
    closure_receipt = load(CLOSURE / "seal" / "SEAL-RECEIPT.json")
    closure_mp = load(CLOSURE / "control" / "MUST-PASS-RESULTS.json")
    closure_ext = load(CLOSURE / "review" / "EXTERNAL-SECOND-SEAT-REVIEW.json")
    closure_acc = load(CLOSURE / "acceptance" / "AC-166-FINAL-SUMMARY.json")
    closure_bf = load(CLOSURE / "shadow" / "BACKFLOW-SCAN-FINAL.json")
    closure_def = load(CLOSURE / "decoded-ambp" / "DEFERRAL-DISPOSITION.json")
    closure_g4 = load(CLOSURE / "g4" / "G4-DISPOSITION-V3.json")
    closure_res = load(CLOSURE / "ledger" / "RESIDUAL-LEDGER.json")
    closure_c = load(CLOSURE / "supply-v3" / "CONCEPT-ALIGNMENT-REPORT.json")
    closure_s = load(CLOSURE / "supply-v3" / "SUPPLY-MANIFEST.json")
    assert closure_mp["all_pass"] and closure_mp["passed"] == 33 and closure_mp["failed"] == 0
    assert closure_ext["verdict"] == "ACCEPT" and closure_ext["blocking_finding_count"] == 0
    assert closure_acc["track2_applicable_pass"] == 35 and closure_acc["baseline_total"] == 166
    assert "NOT_RUN" in closure_acc["baseline_status_at_freeze_preserved"]
    assert closure_bf["track1_reports_received"] == 0 and closure_bf["status"] == "NO_TRACK2_TARGET_BACKFLOW_OBSERVED"
    assert closure_def["typed_deferral"] == 4 and closure_def["bound_to_verified"] == 0
    assert closure_g4["summary"]["dual_promotion_allowed_any"] is False
    assert closure_g4["summary"]["no_strong_anchor"] == 3 and closure_g4["summary"]["strong_anchor_reference_only"] == 1
    assert closure_c["items_matched"] == 29 and closure_c["items_no_concept_match"] == 86

    recorded_utc = now_utc()
    recorded_local = now_local()
    ref = {
        "schema_version": 1,
        "kind": "E12_TRACK2_ACCEPTANCE_CLOSURE_SEAL_REFERENCE",
        "recorded_at_utc": recorded_utc,
        "closure_session": CLOSURE.name,
        "closure_manifest_path": "track2-closure-2026-12-29/seal/SEAL-MANIFEST.json",
        "closure_manifest_sha256": closure_manifest_sha_now,
        "closure_tree_sha256": tree_now,
        "sealed_file_count": manifest["file_count"],
        "sealed_total_bytes": manifest["total_bytes"],
        "closure_sealed_body_unchanged_at_acceptance": unchanged,
        "missing": missing,
        "mismatches": mismatches,
        "extra_non_seal_files": extras,
        "original_final_status": closure_exit.get("final_status"),
        "original_owner_acceptance": closure_exit.get("owner_acceptance"),
        "must_pass": {"total": closure_mp["total"], "passed": closure_mp["passed"], "failed": closure_mp["failed"]},
        "external_review": {"verdict": closure_ext["verdict"], "blocking_finding_count": closure_ext["blocking_finding_count"]},
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "note": "The sealed closure body is read-only in this acceptance layer; status changes are delivered as acceptance overlay copies under track2-acceptance-2026-12-29/status-sync/.",
    }
    write_json(CONTROL / "CLOSURE-SEAL-REFERENCE.json", ref)

    typed_limits = [
        {"id": "G4_NO_STRONG_ANCHOR", "status": "UNCHANGED_DESIGN_ONLY", "detail": "3 NO_STRONG_ANCHOR + 1 STRONG_ANCHOR_REFERENCE_ONLY; dual_promotion_allowed=false; G4 owner countersign remains PENDING_OWNER."},
        {"id": "FORMAL_166_AC_NOT_RUN", "status": "UNCHANGED", "detail": "166 AMBP AC baseline remains NOT_RUN; 35 Track2-scoped local checks PASS separately; not formal product acceptance."},
        {"id": "SHADOW_BACKFLOW_0", "status": "UNCHANGED", "detail": "Track1 backflow reports received 0; NO_TRACK2_TARGET_BACKFLOW_OBSERVED; Track2 does not measure shadow or self-adjudicate false blocks."},
        {"id": "FOUR_TYPED_DEFERRALS", "status": "UNCHANGED", "detail": "P-B07/P-D09/P-D10/P-D11 remain typed deferral; bound_to_verified=0; D2 NO_MAPPING=4/12."},
        {"id": "V55_356_OF_360", "status": "UNCHANGED", "detail": "declared 360 vs actual 356; delta 4 not fabricated."},
        {"id": "E1_PROMOTION_INELIGIBLE", "status": "UNCHANGED", "detail": "E1 real 12 groups + 4 drills completed; E1_PROMOTION_ELIGIBLE=false; no calibrated cross-family checker; native token cost UNKNOWN."},
        {"id": "OPEN_HOLDS_12", "status": "UNCHANGED", "detail": "12 OPEN_HOLD remain open; 0 closed."},
        {"id": "SAME_MODEL_BOUNDED_REVIEW", "status": "UNCHANGED", "detail": "External review is a different session/direct CLI using pinned deepseek-v4.1-flash; same-model bounded, not cross-family independent."},
        {"id": "V3_CONNECTIVE_SKELETON_RESIDUAL", "status": "UNCHANGED_DECLARED", "detail": "template_shell_residual_count=0 under defined anti-template test; non-quoted connective skeletons disclosed as R-T2V3-08."},
    ]
    owner_acceptance = {
        "schema": "E12-TRACK2-OWNER-ACCEPTANCE-RECEIPT/1",
        "schema_version": 1,
        "kind": "E12_TRACK2_OWNER_ACCEPTANCE_RECEIPT",
        "recorded_at_utc": recorded_utc,
        "recorded_at_local": recorded_local,
        "owner": "Owner (user)",
        "owner_decision": "ACCEPT",
        "owner_acceptance": "ACCEPTED_2026-12-29",
        "owner_acceptance_status": "OWNER_ACCEPTED_CLOSURE_CLOSED",
        "owner_acceptance_date": "2026-12-29",
        "owner_acceptance_date_timezone": "Asia/Taipei",
        "owner_acceptance_time_basis": "Owner instruction dated 2026-12-29; exact clock time not supplied, recorded_at_utc is acceptance-intake time.",
        "owner_quote": "收尾定案（Owner 2026-12-29 接受軌二 closure 結案；授權上推公開 repo）：只做接受入帳、上推與關閉，不做新施工/修補/驗證（上推前必要安全掃描與讀回除外）。",
        "previous_owner_acceptance": "PENDING_OWNER",
        "owner_acceptance_changed_from": "PENDING_OWNER",
        "owner_acceptance_changed_to": "ACCEPTED_2026-12-29",
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "accepted_object": {
            "closure_session": CLOSURE.name,
            "closure_manifest_path": "track2-closure-2026-12-29/seal/SEAL-MANIFEST.json",
            "closure_manifest_sha256": closure_manifest_sha_now,
            "closure_tree_sha256": tree_now,
            "sealed_file_count": manifest["file_count"],
            "sealed_total_bytes": manifest["total_bytes"],
            "sealed_body_unchanged_at_acceptance": unchanged,
            "must_pass": {"total": 33, "passed": 33, "failed": 0, "ref": "track2-closure-2026-12-29/control/MUST-PASS-RESULTS.json"},
            "external_review": {"verdict": "ACCEPT", "blocking_finding_count": 0, "ref": "track2-closure-2026-12-29/review/EXTERNAL-SECOND-SEAT-REVIEW.json"},
            "supply_raw_valid_count": closure_s["raw_valid_count"],
            "supply_effective_n": closure_s["effective_n"],
            "concept_alignment": {"matched": 29, "no_concept_match": 86, "items": 115},
        },
        "status_lines_synced_via": "track2-acceptance-2026-12-29/status-sync/ (copies only; original sealed closure bytes unchanged)",
        "typed_limits_unchanged": typed_limits,
        "claim_ceiling_unchanged": True,
        "sealed_evidence_body_modified": False,
        "original_seal_manifest_unchanged": True,
        "scope_authorized_by_this_acceptance": [
            "acceptance accounting and closure closeout",
            "public GitHub repo E12-SUNF-VNMCE push of track2 execution evidence/products/delivery",
            "remote readback verification and receipt",
            "pre-push safety secret scan and push readback",
        ],
        "not_authorized_by_this_acceptance": [
            "AMBP_ASSEMBLY",
            "SUNF_INITIAL_IMPLEMENTATION",
            "ACC2_GEN2",
            "DUAL_PROMOTION",
            "FORMAL_QUALIFICATION_OR_RELEASE",
            "NEW_SPEND_OR_PURCHASE",
            "CREDENTIAL_REUSE_OUTSIDE_THIS_ONE_TIME_PUSH",
            "COMMERCIAL_COURSE_SOURCE_ORIGINAL_PUBLICATION",
        ],
        "residual_ledger_ref": "track2-closure-2026-12-29/ledger/RESIDUAL-LEDGER.json",
        "residual_summary": {
            "prior_14": {"closed": closure_res["summary"]["prior_entries_closed_by_this_closure"], "carried": closure_res["summary"]["prior_entries_carried_forward"]},
            "current_open_typed": closure_res["summary"]["current_open_typed_entries"],
            "blocking_for_closure_exit": closure_res["summary"]["blocking_for_closure_exit_count"],
            "note": "All declared typed/environmental/upstream limits remain recorded and unchanged; Owner acceptance closes the Track2 closure but does not convert DESIGN_ONLY into qualification or authorization for assembly/promotion/SUNF implementation.",
        },
        "push_scope": {
            "repo_name": "E12-SUNF-VNMCE",
            "visibility": "public",
            "owner_account": "shw097-team",
            "repo_url": "https://github.com/shw097-team/E12-SUNF-VNMCE",
            "base_main_commit_sha_at_acceptance": "547153cf6ed7ee6be2bc14a252a86b6c08dd05ce",
            "push_mode": "ADDITIVE_OVERLAY_ON_EXISTING_PUBLIC_REPO_PRESERVE_HISTORY_AND_EXISTING_FILES",
            "included_trees": ["track2-full-2026-12-28/", "track2-closure-2026-12-29/", "track2-acceptance-2026-12-29/"],
            "included_root_files": ["README.md", "PUSH-MANIFEST.json"],
            "excluded": ["Owner-supplied local credential file (path withheld from public repo; never copied/committed)", "source/ (commercial course originals)", "credentials/tokens/keys", ".git internals of unrelated workspaces"],
            "credential_handling": "Owner-supplied credential read in memory by the push process only; never printed, never written into any repo/artifact, never committed.",
        },
        "evidence_refs": {
            "closure_seal_reference": "control/CLOSURE-SEAL-REFERENCE.json",
            "status_sync": "STATUS-SYNC.json",
            "acceptance_addendum": "ACCEPTANCE-ADDENDUM.md",
            "acceptance_seal_addendum": "ACCEPTANCE-SEAL-ADDENDUM.json",
        },
    }
    write_json(SESS / "OWNER-ACCEPTANCE-RECEIPT.json", owner_acceptance)

    # 2) Status-synced copies (original closure untouched).
    SYNC.mkdir(parents=True, exist_ok=True)
    status_sync = {
        "schema_version": 1,
        "kind": "E12_TRACK2_ACCEPTANCE_STATUS_SYNC",
        "generated_at_utc": recorded_utc,
        "owner_acceptance": "ACCEPTED_2026-12-29",
        "owner_acceptance_date": "2026-12-29",
        "original_sealed_body_modified": False,
        "status_sync_note": "These are status-synced copies under the acceptance layer. Original sealed files in track2-closure-2026-12-29 remain byte-identical to seal/SEAL-MANIFEST.json.",
        "targets": [],
    }
    banner = "> 狀態同步副本（Owner 2026-12-29 接受 closure 結案；僅同步狀態行；原封存本體 `track2-closure-2026-12-29/` 保持不變）。\n\n"

    # HANDOFF
    src = CLOSURE / "HANDOFF-S2-S3.md"
    t = src.read_text(encoding="utf-8")
    reps = []
    pairs = [
        (
            "> final_status：`TRACK2_CLOSURE_COMPLETE_ALL_EXIT_GATES_PASS_OWNER_REVIEW_PENDING`｜claim_ceiling：`TEST_ENV_ONLY`｜declared_claim_ceiling：`DESIGN_ONLY`｜owner_acceptance：`PENDING_OWNER`｜host_authenticity_verified：false｜formal_qualification：false｜production_release：false",
            "> final_status：`TRACK2_CLOSURE_OWNER_ACCEPTED_2026-12-29`｜claim_ceiling：`TEST_ENV_ONLY`｜declared_claim_ceiling：`DESIGN_ONLY`｜owner_acceptance：`ACCEPTED_2026-12-29`｜host_authenticity_verified：false｜formal_qualification：false｜production_release：false",
        ),
        (
            "`claim_ceiling=TEST_ENV_ONLY`、`declared_claim_ceiling=DESIGN_ONLY`、`owner_acceptance=PENDING_OWNER`、`authority_granted=false`",
            "`claim_ceiling=TEST_ENV_ONLY`、`declared_claim_ceiling=DESIGN_ONLY`、`owner_acceptance=ACCEPTED_2026-12-29`、`authority_granted=false`",
        ),
        (
            "EXIT-GATE `TRACK2_CLOSURE_COMPLETE_ALL_EXIT_GATES_PASS_OWNER_REVIEW_PENDING`。",
            "EXIT-GATE `TRACK2_CLOSURE_OWNER_ACCEPTED_2026-12-29`。",
        ),
        (
            "- **停點：全部出口門已過，現在停在這裡等 Owner 審閱與簽收。** 未授權前不組裝完整 AMBP、不做 SUNF 初步實作、不開 ACC-2/Gen2、不雙升格、不對外發布、不花費、不碰憑證。",
            "- **停點：Owner 已於 2026-12-29 接受 closure 結案並授權本次公開 repo 上推；接受入帳、上推與遠端讀回完成即停。** 其餘未授權：不組裝完整 AMBP、不做 SUNF 初步實作、不開 ACC-2/Gen2、不雙升格、不花費、不碰憑證。",
        ),
        (
            "- **給 Owner**：待簽 `owner_acceptance`、G4 countersign、S3 實際組裝授權、任何升格／初步實作授權；本包所有結果僅 `TEST_ENV_ONLY`／`DESIGN_ONLY`。",
            "- **給 Owner**：Owner 已於 2026-12-29 接受 closure 結案並授權公開 repo 上推；G4 countersign、S3 實際組裝授權、任何升格／初步實作授權仍待 Owner 另行授權；本包所有結果僅 `TEST_ENV_ONLY`／`DESIGN_ONLY`。",
        ),
    ]
    t2 = apply_exact(t, pairs, "HANDOFF", reps)
    title = "# HANDOFF S2 / S3 — E12 軌二 closure（2026-12-29）\n\n"
    if not t2.startswith(title):
        raise RuntimeError("HANDOFF_TITLE_MISMATCH")
    t2 = title + banner + t2[len(title):]
    out = SYNC / "HANDOFF-S2-S3.md"
    out.write_text(t2, encoding="utf-8", newline="\n")
    status_sync["targets"].append({"original": "track2-closure-2026-12-29/HANDOFF-S2-S3.md", "original_sha256": sha_file(src), "synced_copy": "track2-acceptance-2026-12-29/status-sync/HANDOFF-S2-S3.md", "synced_sha256": sha_file(out), "replacements": reps, "banner_added": True, "banner_text": banner.strip(), "banner_inserted_after_title": True, "all_copy_differences_accounted": True})

    # CLOSEOUT
    src = CLOSURE / "CLOSEOUT.md"
    t = src.read_text(encoding="utf-8")
    reps = []
    pairs = [
        (
            "- 狀態：`TRACK2_CLOSURE_COMPLETE_ALL_EXIT_GATES_PASS_OWNER_REVIEW_PENDING`；claim_ceiling `TEST_ENV_ONLY`；declared `DESIGN_ONLY`；owner_acceptance `PENDING_OWNER`。",
            "- 狀態：`TRACK2_CLOSURE_OWNER_ACCEPTED_2026-12-29`；claim_ceiling `TEST_ENV_ONLY`；declared `DESIGN_ONLY`；owner_acceptance `ACCEPTED_2026-12-29`。",
        ),
        (
            "- 出口：must-pass 33/33 PASS；停在 Owner 審閱與授權前；不組裝 AMBP、不做 SUNF 初步實作、不開 ACC-2/Gen2、不雙升格、不對外發布、不花費、不碰憑證。",
            "- 出口／結案：must-pass 33/33 PASS；Owner 已於 2026-12-29 接受 closure 結案並授權本次公開 repo 上推（僅此項）；其餘未授權：不組裝 AMBP、不做 SUNF 初步實作、不開 ACC-2/Gen2、不雙升格、不花費、不碰憑證。",
        ),
    ]
    t2 = apply_exact(t, pairs, "CLOSEOUT", reps)
    title = "# CLOSEOUT — E12 軌二 closure（2026-12-29）\n\n"
    if not t2.startswith(title):
        raise RuntimeError("CLOSEOUT_TITLE_MISMATCH")
    t2 = title + banner + t2[len(title):]
    out = SYNC / "CLOSEOUT.md"
    out.write_text(t2, encoding="utf-8", newline="\n")
    status_sync["targets"].append({"original": "track2-closure-2026-12-29/CLOSEOUT.md", "original_sha256": sha_file(src), "synced_copy": "track2-acceptance-2026-12-29/status-sync/CLOSEOUT.md", "synced_sha256": sha_file(out), "replacements": reps, "banner_added": True, "banner_text": banner.strip(), "banner_inserted_after_title": True, "all_copy_differences_accounted": True})

    # README (closure copy)
    src = CLOSURE / "README.md"
    t = src.read_text(encoding="utf-8")
    reps = []
    pairs = [
        (
            "- 狀態：`TRACK2_CLOSURE_COMPLETE_ALL_EXIT_GATES_PASS_OWNER_REVIEW_PENDING`（must-pass 33/33；external review `ACCEPT` blocking `0`）。",
            "- 狀態：`TRACK2_CLOSURE_OWNER_ACCEPTED_2026-12-29`（must-pass 33/33；external review `ACCEPT` blocking `0`；Owner 2026-12-29 接受結案）。",
        ),
        (
            "- 宣稱上限：`TEST_ENV_ONLY` / `DESIGN_ONLY`；`owner_acceptance=PENDING_OWNER`；`dual_promotion_allowed=false`。",
            "- 宣稱上限：`TEST_ENV_ONLY` / `DESIGN_ONLY`；`owner_acceptance=ACCEPTED_2026-12-29`；`dual_promotion_allowed=false`。",
        ),
        (
            "- 不要在未獲 Owner 授權前執行組裝、升格、SUNF 初步實作、ACC-2/Gen2、公開發布、花費或憑證操作。",
            "- Owner 已授權本次公開 repo `E12-SUNF-VNMCE` 上推與讀回；其餘（組裝、升格、SUNF 初步實作、ACC-2/Gen2、花費、憑證再用）仍須另行授權。",
        ),
    ]
    t2 = apply_exact(t, pairs, "README", reps)
    title = "# track2-closure-2026-12-29 — E12 軌二 closure\n\n"
    if not t2.startswith(title):
        raise RuntimeError("README_TITLE_MISMATCH")
    t2 = title + banner + t2[len(title):]
    out = SYNC / "README.md"
    out.write_text(t2, encoding="utf-8", newline="\n")
    status_sync["targets"].append({"original": "track2-closure-2026-12-29/README.md", "original_sha256": sha_file(src), "synced_copy": "track2-acceptance-2026-12-29/status-sync/README.md", "synced_sha256": sha_file(out), "replacements": reps, "banner_added": True, "banner_text": banner.strip(), "banner_inserted_after_title": True, "all_copy_differences_accounted": True})

    # EXIT-GATE.json
    src = CLOSURE / "EXIT-GATE.json"
    eg_orig = load(src)
    eg = json.loads(json.dumps(eg_orig))
    before = {k: eg.get(k) for k in ("owner_acceptance", "final_status")}
    if before["owner_acceptance"] != "PENDING_OWNER" or before["final_status"] != "TRACK2_CLOSURE_COMPLETE_ALL_EXIT_GATES_PASS_OWNER_REVIEW_PENDING":
        raise RuntimeError("EXIT_GATE_UNEXPECTED_SOURCE_STATUS")
    eg["owner_acceptance"] = "ACCEPTED_2026-12-29"
    eg["owner_acceptance_date"] = "2026-12-29"
    eg["owner_acceptance_status"] = "OWNER_ACCEPTED_CLOSURE_CLOSED"
    eg["owner_acceptance_receipt_ref"] = "../OWNER-ACCEPTANCE-RECEIPT.json"
    eg["final_status"] = "TRACK2_CLOSURE_OWNER_ACCEPTED_2026-12-29"
    eg["owner_acceptance_note"] = "Owner 2026-12-29 accepted the Track2 closure as closed and authorized only this public repo push/readback. TEST_ENV_ONLY/DESIGN_ONLY and all typed limits remain unchanged; assembly, SUNF initial implementation, ACC-2/Gen2, dual promotion and formal qualification/release remain unauthorized."
    eg["not_authorized"] = [
        "AMBP_ASSEMBLY",
        "SUNF_INITIAL_IMPLEMENTATION",
        "ACC2_GEN2",
        "DUAL_PROMOTION",
        "FORMAL_QUALIFICATION",
        "PRODUCTION_RELEASE",
        "NEW_SPEND",
        "CREDENTIAL_ACCESS_BEYOND_THIS_ONE_TIME_PUSH",
        "PUBLICATION_BEYOND_OWNER_AUTHORIZED_E12-SUNF-VNMCE_TRACK2_EVIDENCE",
    ]
    eg["authorized_by_owner_2026_12_29"] = [
        "owner_acceptance_accounting_and_closure_closeout",
        "public_github_repo_E12-SUNF-VNMCE_track2_evidence_push",
        "remote_readback_verification",
        "pre_push_safety_secret_scan",
        "one_time_use_of_owner_supplied_credential_for_this_push_only",
    ]
    eg["stop_point"] = "STOP_AFTER_ACCEPTANCE_PUSH_READBACK_CLOSED_NO_ASSEMBLY_OR_PROMOTION"
    old_note = eg["declared_typed_limit_note"]
    if "owner_acceptance=PENDING_OWNER." not in old_note:
        raise RuntimeError("EXIT_GATE_DECLARED_LIMIT_NOTE_UNEXPECTED")
    eg["declared_typed_limit_note"] = old_note.replace("owner_acceptance=PENDING_OWNER.", "owner_acceptance=ACCEPTED_2026-12-29; typed limits unchanged.")
    eg["boundary"] = "Owner accepted the Track2 closure on 2026-12-29 and authorized only this one-time public repo push/readback of Track2 evidence. No AMBP assembly, no SUNF initial implementation, no ACC-2/Gen2, no dual promotion, no formal qualification/release, no new spend/purchase; credential was used only for this authorized push and is not included. Stop after acceptance/push/readback; any assembly, promotion or SUNF initial implementation remains unauthorized."
    eg["status_sync_overlay"] = {
        "source": "track2-closure-2026-12-29/EXIT-GATE.json",
        "source_sha256": sha_file(src),
        "copied_under": "track2-acceptance-2026-12-29/status-sync/EXIT-GATE.json",
        "changed_top_level_fields": ["owner_acceptance", "owner_acceptance_date", "owner_acceptance_status", "owner_acceptance_receipt_ref", "final_status", "owner_acceptance_note", "status_sync_overlay"],
        "all_exit_gates_pass_unchanged": True,
        "declared_typed_limit_note_unchanged": True,
    }
    out = SYNC / "EXIT-GATE.json"
    write_json(out, eg)
    changed_keys = sorted(k for k in set(eg_orig) | set(eg) if eg_orig.get(k) != eg.get(k))
    field_changes = {k: {"before": eg_orig.get(k), "after": eg.get(k)} for k in changed_keys}
    status_sync["targets"].append({"original": "track2-closure-2026-12-29/EXIT-GATE.json", "original_sha256": sha_file(src), "synced_copy": "track2-acceptance-2026-12-29/status-sync/EXIT-GATE.json", "synced_sha256": sha_file(out), "changed_top_level_fields": changed_keys, "field_changes": field_changes, "replacements": [{"field": "owner_acceptance", "before": before["owner_acceptance"], "after": eg["owner_acceptance"]}, {"field": "final_status", "before": before["final_status"], "after": eg["final_status"]}], "all_exit_gates_pass": eg.get("all_exit_gates_pass"), "claimed_ceiling": eg.get("claim_ceiling"), "declared_ceiling": eg.get("declared_claim_ceiling"), "all_copy_differences_accounted": True, "unchanged_semantic_fields": ["all_exit_gates_pass", "claim_ceiling", "declared_claim_ceiling", "exit_gates", "direct_metrics", "declared_typed_limits"]})

    # EXIT-GATE.md
    src = CLOSURE / "EXIT-GATE.md"
    t = src.read_text(encoding="utf-8")
    reps = []
    pairs = [
        ("- final_status：`TRACK2_CLOSURE_COMPLETE_ALL_EXIT_GATES_PASS_OWNER_REVIEW_PENDING`", "- final_status：`TRACK2_CLOSURE_OWNER_ACCEPTED_2026-12-29`"),
        ("- claim_ceiling `TEST_ENV_ONLY`｜declared `DESIGN_ONLY`｜owner_acceptance `PENDING_OWNER`", "- claim_ceiling `TEST_ENV_ONLY`｜declared `DESIGN_ONLY`｜owner_acceptance `ACCEPTED_2026-12-29`（Owner 2026-12-29 接受 closure 結案）"),
        ("- 停點：`STOP_HERE_AWAIT_OWNER_AUTHORIZATION_FOR_ASSEMBLY_PROMOTION_SUNF_INITIAL_IMPLEMENTATION`", "- 停點：`STOP_AFTER_ACCEPTANCE_PUSH_READBACK_CLOSED_NO_ASSEMBLY_OR_PROMOTION`（Owner 已於 2026-12-29 接受 closure 結案並授權本次公開 repo 上推與讀回；組裝／升格／SUNF 初步實作仍未授權）"),
        ("不組裝完整 AMBP；不做 SUNF 初步實作；不開 ACC-2/Gen2；不雙升格；不正式 qualification/release；不對外發布；不花費/購買；不碰憑證。", "Owner 已於 2026-12-29 接受 closure 結案，並授權本次唯一一次公開 repo（E12-SUNF-VNMCE）證據上推與讀回；憑證僅用於本次上推、不入 repo。其餘未授權：不組裝完整 AMBP；不做 SUNF 初步實作；不開 ACC-2/Gen2；不雙升格；不正式 qualification/release；不花費／購買；不再用憑證做其他操作。"),
    ]
    t2 = apply_exact(t, pairs, "EXIT-GATE.md", reps)
    title = "# EXIT GATE — E12 軌二 closure（2026-12-29）\n\n"
    if not t2.startswith(title):
        raise RuntimeError("EXIT_GATE_MD_TITLE_MISMATCH")
    t2 = title + banner + t2[len(title):]
    out = SYNC / "EXIT-GATE.md"
    out.write_text(t2, encoding="utf-8", newline="\n")
    status_sync["targets"].append({"original": "track2-closure-2026-12-29/EXIT-GATE.md", "original_sha256": sha_file(src), "synced_copy": "track2-acceptance-2026-12-29/status-sync/EXIT-GATE.md", "synced_sha256": sha_file(out), "replacements": reps, "banner_added": True, "banner_text": banner.strip(), "banner_inserted_after_title": True, "all_copy_differences_accounted": True})

    # Untouched original refs
    status_sync["originals_unchanged_after_sync"] = unchanged
    status_sync["originals_manifest_sha256"] = closure_manifest_sha_now
    status_sync["originals_tree_sha256"] = tree_now
    write_json(SESS / "STATUS-SYNC.json", status_sync)

    # 3) Acceptance addendum markdown
    add = f"""# ACCEPTANCE ADDENDUM — E12 軌二 closure 收尾定案（Owner 2026-12-29）

> Owner 已於 **2026-12-29** 接受 `track2-closure-2026-12-29` 結案，並授權將軌二執行證據與交付公開上推至 GitHub repo `E12-SUNF-VNMCE`。本增補層只做接受入帳、狀態同步、上推與遠端讀回；**不改原封存證據本體**。

## 接受入帳

- `owner_acceptance`: `PENDING_OWNER` → **`ACCEPTED_2026-12-29`**
- `owner_decision`: `ACCEPT`（Owner 2026-12-29，Asia/Taipei）
- 接受對象：`track2-closure-2026-12-29`（sealed manifest sha256 `{closure_manifest_sha_now}`；tree sha256 `{tree_now}`；{manifest['file_count']} 檔案 / {manifest['total_bytes']} bytes；接受當下原封存 0 missing / 0 mismatch / 0 extra）。
- Closure 狀態：`TRACK2_CLOSURE_COMPLETE_ALL_EXIT_GATES_PASS_OWNER_REVIEW_PENDING` → **`TRACK2_CLOSURE_OWNER_ACCEPTED_2026-12-29`**。
- must-pass `33/33 PASS`；Track2-scoped acceptance `35/35 PASS`；external review `ACCEPT / blocking 0`。
- 接受入帳收據：`OWNER-ACCEPTANCE-RECEIPT.json`；封存引用：`control/CLOSURE-SEAL-REFERENCE.json`。

## 不變的宣稱上限與 typed 限制

- **宣稱上限維持 `TEST_ENV_ONLY` / `DESIGN_ONLY`**；`host_authenticity_verified=false`、`formal_qualification=false`、`production_release=false`、`dual_promotion_allowed=false`。
- G4：3 個 `NO_STRONG_ANCHOR` + 1 個 `STRONG_ANCHOR_REFERENCE_ONLY`，全 `DESIGN_ONLY`、雙升格排除；G4 Owner countersign 仍 `PENDING_OWNER`。
- 正式 166 AMBP AC：基線維持 `NOT_RUN`；35 條 Track2-scoped 局部檢查另計，不冒充產品驗收。
- Shadow 回流：Track1 實際回報 `0` 筆，`NO_TRACK2_TARGET_BACKFLOW_OBSERVED`；軌二不跑 shadow 量測、不自判誤擋。
- 4 個 typed deferral：P-B07 / P-D09 / P-D10 / P-D11 維持 typed，`bound_to_verified=0`，D2 NO_MAPPING=4/12。
- V5.5 `356/360`（delta 4 不捏造）；12 OPEN_HOLD 全開；E1 `E1_PROMOTION_ELIGIBLE=false`；第二席/外部審查 same-model bounded；`R-T2V3-08` 連接語殘餘仍列。
- 殘餘帳維持 8 筆 declared typed/env/upstream limits、`blocking_for_closure_exit=0`。

## 狀態行同步（副本）

狀態行已同步到 `status-sync/` 下的副本；原 `track2-closure-2026-12-29/` 內原檔與封存 manifest 保持不變：

- `status-sync/HANDOFF-S2-S3.md`
- `status-sync/CLOSEOUT.md`
- `status-sync/EXIT-GATE.json` 與 `status-sync/EXIT-GATE.md`
- `status-sync/README.md`
- 精確替換前後值、原檔 sha256、副本 sha256：`STATUS-SYNC.json`

## 本次 Owner 授權 / 未授權

- **授權**：接受結案入帳、公開 repo `E12-SUNF-VNMCE` 上推、上推前必要安全掃描、上推後遠端讀回；憑證只用於本次上推。
- **未授權**：不組裝 AMBP/SUNF、不做 SUNF 初步實作、不開 ACC-2/Gen2、不雙升格、不正式 qualification/release、不花費、不再使用憑證做其他事、不將憑證或商業課程原文（`source/` 正本）入 repo。
"""
    (SESS / "ACCEPTANCE-ADDENDUM.md").write_text(add, encoding="utf-8", newline="\n")

    print(json.dumps({
        "ok": True,
        "closure_manifest_sha256": closure_manifest_sha_now,
        "closure_tree_sha256": tree_now,
        "sealed_file_count": manifest["file_count"],
        "owner_acceptance": "ACCEPTED_2026-12-29",
        "status_sync_targets": [t["synced_copy"] for t in status_sync["targets"]],
        "recorded_at_utc": recorded_utc,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
