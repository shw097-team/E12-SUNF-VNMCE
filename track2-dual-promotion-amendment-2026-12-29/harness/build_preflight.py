#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOM = Path(__file__).resolve().parents[1]
BP = ROOM.parent
PREV = BP / "track2-house-full-2026-12-29"
CLOSURE = BP / "track2-closure-2026-12-29"
SWNF = BP.parent / "SWNF_Workspace"
SHARED = SWNF / "SHARED-RECEIPT-ACCOUNT.jsonl"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def pin(p: Path) -> dict:
    return {"path": str(p), "exists": p.is_file(), "bytes": p.stat().st_size if p.is_file() else None, "sha256": sha(p) if p.is_file() else None}


def write(rel: str, obj) -> None:
    p = ROOM / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def main() -> int:
    (ROOM / "preflight").mkdir(parents=True, exist_ok=True)
    (ROOM / "control").mkdir(parents=True, exist_ok=True)

    directive_md = ROOM / "preflight" / "OWNER-DIRECTIVE-2026-12-29.md"
    directive_text = directive_md.read_text(encoding="utf-8")
    write(
        "preflight/OWNER-DIRECTIVE-2026-12-29.json",
        {
            "schema_version": 1,
            "kind": "E12_TRACK2_OWNER_DIRECTIVE",
            "recorded_at_utc": utc_now(),
            "authority_ref": "OWNER_DIRECTIVE_2026-12-29_DUAL_PROMOTION_AMENDMENT_AND_STANDING_RULE",
            "owner": "Owner (user)",
            "owner_date": "2026-12-29",
            "owner_pressed_once": True,
            "two_accounts": ["PROMOTION-ACCOUNT", "STANDING-AUTHORIZATION-ACCOUNT"],
            "agent_signature_substituted": False,
            "attestation_kind": "RECORDED_FROM_OWNER_DIRECTIVE_NOT_CRYPTO_SIGNATURE",
            "quote_policy": "verbatim Owner directive; no paraphrase inside the quote field",
            "owner_quote": directive_text,
            "owner_quote_sha256": hashlib.sha256(directive_text.encode("utf-8")).hexdigest(),
            "source_ref": "preflight/OWNER-DIRECTIVE-2026-12-29.md",
            "scope": "amended acceptance of E12-T2-HOUSE-DUAL-PROMOTION-REQUEST-2026-12-29 plus standing rule; additive to current goal/plan/TASKS; no reopen/no redo",
        },
    )

    prev_manifest_path = PREV / "seal" / "SEAL-MANIFEST.json"
    prev_manifest = json.loads(prev_manifest_path.read_text(encoding="utf-8"))
    pm_missing, pm_mismatch = [], []
    for f in prev_manifest["files"]:
        p = PREV / f["path"]
        if not p.is_file():
            pm_missing.append(f["path"])
        elif p.stat().st_size != f["bytes"] or sha(p) != f["sha256"]:
            pm_mismatch.append(f["path"])
    prev_body_count = sum(1 for p in PREV.rglob("*") if p.is_file() and "seal" not in p.relative_to(PREV).parts)
    prev_ok = not pm_missing and not pm_mismatch and prev_body_count == prev_manifest["file_count"]
    pins = {
        "schema_version": 1,
        "kind": "E12_TRACK2_AMENDMENT_PRIOR_PINS",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "prior_sealed_session": "track2-house-full-2026-12-29",
        "prior_seal_manifest": pin(prev_manifest_path),
        "prior_delivery_readback": pin(PREV / "seal" / "DELIVERY-READBACK.json"),
        "prior_seal_receipt": pin(PREV / "seal" / "SEAL-RECEIPT.json"),
        "prior_closure_supply_manifest": pin(CLOSURE / "supply-v3" / "SUPPLY-MANIFEST.json"),
        "prior_additive_manifest": pin(PREV / "skeleton" / "ADDITIVE-SUPPLY-MANIFEST.json"),
        "prior_additive_receipt": pin(PREV / "skeleton" / "SUPPLY-RECEIPT.json"),
        "prior_dryrun_per_case": pin(PREV / "acceptance" / "DRYRUN-PER-CASE.jsonl"),
        "prior_dryrun_receipts": pin(PREV / "acceptance" / "DRYRUN-RECEIPTS.json"),
        "prior_g4_disposition": pin(PREV / "g4" / "G4-DISPOSITION-V4.json"),
        "prior_g4_second_seat": pin(PREV / "g4" / "G4-SECOND-SEAT-REVIEW.json"),
        "prior_request_package": pin(PREV / "dual-promotion-request" / "REQUEST-PACKAGE.json"),
        "prior_closure_owner_acceptance": pin(BP / "track2-acceptance-2026-12-29" / "OWNER-ACCEPTANCE-RECEIPT.json"),
        "prior_body_unchanged_check": {
            "ok": prev_ok,
            "declared_files": prev_manifest["file_count"],
            "actual_body_files": prev_body_count,
            "missing": pm_missing,
            "mismatch": pm_mismatch,
            "tree_sha256": prev_manifest["tree_sha256"],
        },
        "shared_receipt_pre_state": {
            "path": str(SHARED),
            "bytes": SHARED.stat().st_size,
            "lines": len(SHARED.read_text(encoding="utf-8").splitlines()),
            "sha256": sha(SHARED),
        },
        "read_only_boundary": "prior sealed session/closure/acceptance/Track3/shared prefix all read-only; only new amendment room writes and shared receipt append",
    }
    write("preflight/PRIOR-SEAL-PINS.json", pins)
    (ROOM / "preflight" / "SHARED-RECEIPT-PREFIX.bin").write_bytes(SHARED.read_bytes())

    goal_card = {
        "schema_version": 1,
        "kind": "E12_TRACK2_DUAL_PROMOTION_AMENDMENT_GOAL_CARD",
        "goal_id": "G-E12-TRACK2-HOUSE-DUAL-PROMOTION-AMENDMENT-20261229",
        "mission_id": "e12-track2-house-dual-promotion-amendment-20261229",
        "plan_id": "P-E12-TRACK2-HOUSE-DUAL-PROMOTION-AMENDMENT-R1",
        "created_at_utc": utc_now(),
        "extends_goal": "G-E12-TRACK2-HOUSE-FULL-20261229",
        "extends_plan": "P-E12-TRACK2-HOUSE-FULL-R1",
        "integration_mode": "ADDITIVE_AMENDMENT_NO_REOPEN_NO_REDO",
        "claim_ceiling": "TEST_ENV_ONLY",
        "promotion_ceiling": "QUALIFIED_REFERENCE_NON_RUNTIME",
        "owner_directive_ref": "preflight/OWNER-DIRECTIVE-2026-12-29.json",
        "owner_authority_ref": "OWNER_DIRECTIVE_2026-12-29_DUAL_PROMOTION_AMENDMENT_AND_STANDING_RULE",
        "owner_acceptance": "ACCEPTED_AS_AMENDED_2026-12-29",
        "host_authenticity_verified": False,
        "formal_qualification": False,
        "production_release": False,
        "runtime_consumption_allowed": False,
        "token_budget": None,
        "cost_ceiling_usd": None,
        "loop_round_cap": None,
        "two_accounts": ["PROMOTION-ACCOUNT", "STANDING-AUTHORIZATION-ACCOUNT"],
        "forbidden_actions": [
            "enforce", "SUNF assembly", "ACC-2/Gen2", "external publication",
            "real spend", "credentials", "rewrite sealed bytes", "runtime qualification",
        ],
    }
    write("control/GOAL_CARD.json", goal_card)

    integration = {
        "schema_version": 1,
        "kind": "E12_TRACK2_AMENDMENT_GOAL_PLAN_TASKS_INTEGRATION",
        "generated_at_utc": utc_now(),
        "mode": "ADDITIVE_AMENDMENT_NO_REOPEN_NO_REDO",
        "prior_goal": "G-E12-TRACK2-HOUSE-FULL-20261229",
        "prior_plan": "P-E12-TRACK2-HOUSE-FULL-R1",
        "prior_tasks": ["T00", "T01", "T02", "T03", "T04", "T05", "T06", "T07", "T08", "T09", "T10", "T11"],
        "amendment_goal": goal_card["goal_id"],
        "amendment_plan": goal_card["plan_id"],
        "amendment_tasks": ["A00", "A01", "A02", "A03", "A04", "A05", "A06", "A07"],
        "prior_sealed_room": str(PREV),
        "prior_sealed_room_unchanged": prev_ok,
        "no_reopen": True,
        "no_redo": True,
        "note": "Prior sealed room is read-only evidence; amendment lives in this new additive room and appends shared receipt account only.",
    }
    write("control/INTEGRATION-WITH-CURRENT-GOAL-PLAN-TASKS.json", integration)

    dag = [
        ("A00", "-", "main", "control/GOAL_CARD.json", "GOAL_PRIOR_PINS"),
        ("A01", "A00", "main+policy-lane", "labels/SCOPE-LOCK.json", "SCOPE_LOCK"),
        ("A02", "A01", "main", "labels/SUPPLY-LABELS.jsonl", "LABELS_TRIPLET"),
        ("A03", "A01", "watermark-lane;policy-lane", "watermarks/DRYRUN-166-WATERMARKED.jsonl", "WATERMARK_RESIDUAL_POLICY"),
        ("A04", "A02;A03", "main+guardrail-lane", "guardrails/VERIFICATION-RESULT.json", "GUARDRAIL_FAIL_CLOSED"),
        ("A05", "A04", "main", "acceptance/OWNER-ACCEPTANCE-AMENDMENT.json", "PROMOTION_AFTER_GUARDRAIL"),
        ("A06", "A05", "second-seat-lane", "review/INDEPENDENT-SECOND-SEAT-REVIEW.json", "SECOND_SEAT_BLOCKING_0"),
        ("A07", "A06", "main", "seal/SEAL-MANIFEST.json", "SEAL_RESTORE_HANDOFF"),
    ]
    (ROOM / "control" / "DAG.tsv").write_text("id\tdepends_on\towner_lane\tartifact\tgate\n" + "\n".join("\t".join(x) for x in dag) + "\n", encoding="utf-8", newline="\n")

    mp = [
        ("MP-A01", "Prior sealed room/request/v3/additive/G4 pins read-only and unchanged", "prior seal 240/240 unchanged; pins captured"),
        ("MP-A02", "Owner directive recorded verbatim; one press two accounts; no agent signature", "OWNER-DIRECTIVE json/md hash; agent_signature_substituted=false"),
        ("MP-A03", "Scope locked: v3 115/effective_n 83 + additive 12 fingerprints", "scope-lock has all 127 item fingerprints and manifests"),
        ("MP-A04", "G4 2/4 accounting: 2 reference-only metadata-reviewed not implementation-proven; 2 excluded DESIGN_ONLY; denominator 4; typed triggers; not all MET", "G4 labels and account reflect 2/4 explicitly"),
        ("MP-A05", "Triplet labels inseparable for all 127 supply items", "every item has qualified-reference + TEST_ENV_ONLY + non-runtime"),
        ("MP-A06", "Forbidden list travels with labels; no S3/SUNF/enforce/ACC2/Gen2 premise; no publication/spend/credentials", "every label carries forbidden uses; guardrail rejects forbidden reference"),
        ("MP-A07", "Unqualified qualified/升格完成 downstream claim auto-downgrades to DESIGN_ONLY and logs event", "negative test proves downgrade + receipt/event"),
        ("MP-A08", "Fingerprint change invalidates to shadow; shadow confirmed false_block/bypass/fake>0 auto-downgrades; recovery without Owner press", "negative/positive tests pass and receipt/event logged"),
        ("MP-A09", "Expiry/rejudge: 300 shadow or 166 formal triggers next-tier; 30d no trigger expires to DESIGN_ONLY; runtime cross-family second seat hard gate", "controller tests cover all; runtime_consumption_allowed=false"),
        ("MP-A10", "166 dry-run watermarked derivatives, formal NOT_RUN, unusable as formal acceptance evidence", "166/166 watermarked; formal_execution_status=NOT_RUN"),
        ("MP-A11", "All listed residuals kept open (P-D10, 32 terms, 12 OPEN_HOLD, 166 NOT_RUN, same-model bounded, v3 skeleton 38/115)", "residual ledger lists all open; none closed in this amendment"),
        ("MP-A12", "Standing policy pack + STANDING-AUTHORIZATION account with Owner authorization ref", "policy json/md + ledger account receipt"),
        ("MP-A13", "Promotion applied only after guardrail verification ok; PROMOTION account + labels active", "verification result before promotion; label state active; first account receipt"),
        ("MP-A14", "Guardrail positive+negative adversarial tests all pass", "test summary all PASS; 0 survivors/failures"),
        ("MP-A15", "Independent fresh-context second-seat review blocking 0 (same-model bounded noted)", "review verdict ACCEPT blocking 0"),
        ("MP-A16", "Seal/readback/restore and shared receipt 2-account append prefix unchanged", "seal readback restore pass; shared prefix unchanged"),
        ("MP-A17", "Two account receipts + event reporting; Owner receives events only for same-scope", "both account receipts + event ledger valid"),
        ("MP-A18", "EXIT/HANDOFF/CLOSEOUT stop; no forbidden actions; next stage awaits Owner", "must-pass all PASS; stop point explicit"),
    ]
    write("control/MUST-PASS.json", {"schema_version": 1, "kind": "E12_TRACK2_AMENDMENT_MUST_PASS", "generated_at_utc": utc_now(), "claim_ceiling": "TEST_ENV_ONLY", "items": [{"id": a, "criterion": b, "check": c} for a, b, c in mp]})
    write("control/JIT_STATE.json", {"schema_version": 1, "kind": "E12_TRACK2_AMENDMENT_JIT_STATE", "generated_at_utc": utc_now(), "status": "RUNNING", "token_budget": None, "loop_round_cap": None, "cost_ceiling_usd": None, "lanes": ["main", "policy-lane", "watermark-lane", "guardrail-lane", "second-seat-lane"]})
    print(json.dumps({"ok": True, "prior_unchanged": prev_ok, "directive_sha": hashlib.sha256(directive_text.encode("utf-8")).hexdigest()}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
