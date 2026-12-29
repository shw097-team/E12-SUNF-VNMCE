#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOM = Path(__file__).resolve().parents[1]
SHARED = ROOM.parent.parent / "SWNF_Workspace" / "SHARED-RECEIPT-ACCOUNT.jsonl"
PREFLIGHT_PREFIX = ROOM / "preflight" / "SHARED-RECEIPT-PREFIX.bin"
OUT = ROOM / "ledger" / "SHARED-RECEIPT-ACCOUNT-APPEND.json"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def canonical_json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def load(rel: str):
    return json.loads((ROOM / rel).read_text(encoding="utf-8"))


def main() -> int:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    cur = SHARED.read_bytes()
    pre_prefix = PREFLIGHT_PREFIX.read_bytes()
    if not cur.startswith(pre_prefix):
        raise RuntimeError("ORIGINAL_PREFLIGHT_PREFIX_CHANGED")
    if OUT.exists():
        old = json.loads(OUT.read_text(encoding="utf-8"))
        if old.get("target_after_sha256") == sha_bytes(cur) and old.get("prefix_unchanged") is True:
            print(json.dumps({"ok": True, "already_appended": True, "after_bytes": len(cur)}, ensure_ascii=False))
            return 0
    lines = cur.decode("utf-8").splitlines()
    last = json.loads(lines[-1])
    prev_digest = last.get("event_digest")
    if not prev_digest:
        raise RuntimeError("LAST_SHARED_RECEIPT_MISSING_EVENT_DIGEST")

    state = load("labels/LABEL-STATE.json")
    g4 = load("labels/G4-LABELS.json")
    acc = load("acceptance/OWNER-ACCEPTANCE-AMENDMENT.json")
    receipt = load("ledger/PROMOTION-ACCOUNT-RECEIPT.json")
    sa_receipt = load("ledger/STANDING-AUTHORIZATION-ACCOUNT-RECEIPT.json")
    scope = load("labels/SCOPE-LOCK.json")
    policy = load("policy/STANDING-AUTHORIZATION-POLICY.json")
    forbidden = load("policy/FORBIDDEN-USES.json")
    residual = load("ledger/RESIDUAL-LEDGER.json")
    review = load("review/INDEPENDENT-SECOND-SEAT-REVIEW.json")
    directive = load("preflight/OWNER-DIRECTIVE-2026-12-29.json")

    ts_utc = utc_now()
    ts_local = datetime.now().astimezone().isoformat(timespec="seconds")
    segment_id = "TRACK2-DUAL-PROMOTION-AMENDMENT-2026-12-29-CLOSEOUT"
    ticket_id = "E12-TRACK2-HOUSE-DUAL-PROMOTION-AMENDMENT-2026-12-29"
    base = {
        "actor": "codex-main-t2-amendment",
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "host_authenticity_verified": False,
        "owner_acceptance": "AMENDED_ACCEPTANCE_RECORDED",
        "schema": "SWNF_SHARED_RECEIPT_EVENT_V1",
        "segment_id": segment_id,
        "ticket_id": ticket_id,
        "track": "T2",
        "track_id": "e12-track2-dual-promotion-amendment",
        "ts_utc": ts_utc,
        "ts_local": ts_local,
    }
    payloads = [
        (
            "T2A-PROMOTION-ACCOUNT-AMENDED",
            "T2A_REFERENCE_QUALIFIED_PROMOTION_ACCOUNT_AMENDED",
            {
                "scope_fingerprint": scope["scope_fingerprint"],
                "v3_raw_valid_count": 115,
                "v3_effective_n": 83,
                "additive_count": 12,
                "supply_labels_active": 127,
                "labels_triplet": ["qualified-reference", "TEST_ENV_ONLY", "non-runtime"],
                "g4_denominator": 4,
                "g4_reference_only_active": 2,
                "g4_excluded_design_only": 2,
                "g4_all_met": False,
                "runtime_consumption_allowed": False,
                "guardrail_verification_sha256": state.get("guardrail_verification_sha256"),
                "promotion_account_head_digest": receipt.get("head_digest"),
                "acceptance_receipt_sha256": sha_bytes((ROOM / "acceptance" / "OWNER-ACCEPTANCE-AMENDMENT.json").read_bytes()),
                "promotion_applied_at_utc": state.get("promotion_applied_at_utc"),
                "owner_authorization_ref": directive.get("authority_ref"),
                "claim_ceiling": "TEST_ENV_ONLY",
            },
        ),
        (
            "T2A-STANDING-AUTHORIZATION-ACCOUNT",
            "T2A_STANDING_AUTHORIZATION_POLICY_AND_ACCOUNT",
            {
                "policy_id": policy.get("policy_id"),
                "policy_sha256": sha_bytes((ROOM / "policy" / "STANDING-AUTHORIZATION-POLICY.json").read_bytes()),
                "forbidden_uses_sha256": sha_bytes((ROOM / "policy" / "FORBIDDEN-USES.json").read_bytes()),
                "standing_account_head_digest": sa_receipt.get("head_digest"),
                "two_accounts": ["PROMOTION-ACCOUNT", "STANDING-AUTHORIZATION-ACCOUNT"],
                "owner_press_count": 1,
                "same_scope_automatic_actions": True,
                "expanded_scope_owner_escalation": True,
                "owner_authorization_ref": directive.get("authority_ref"),
                "claim_ceiling": "TEST_ENV_ONLY",
            },
        ),
        (
            "T2A-SECOND-SEAT-ACCEPT",
            "T2A_SECOND_SEAT_ATTEMPT_11_ACCEPT_BLOCKING_0",
            {
                "attempt": "ATTEMPT-11",
                "verdict": review.get("verdict"),
                "blocking_count": review.get("blocking_count"),
                "same_model_bounded": True,
                "cross_family_independent": False,
                "owner_countersign": False,
                "review_sha256": sha_bytes((ROOM / "review" / "INDEPENDENT-SECOND-SEAT-REVIEW.json").read_bytes()),
                "prior_attempts_preserved": ["ATTEMPT-01", "ATTEMPT-02", "ATTEMPT-03", "ATTEMPT-04", "ATTEMPT-05", "ATTEMPT-06", "ATTEMPT-07", "ATTEMPT-08", "ATTEMPT-09", "ATTEMPT-10"],
                "mechanism_level_b05_closed": True,
                "claim_gate_all_pass": load("guardrails/CLAIM-GATE-RESULTS.json").get("all_pass"),
                "runtime_consumption_allowed": False,
            },
        ),
        (
            "T2A-P07-CLOSEOUT",
            "T2A_P07_FINALIZATION_AND_STOP_POINT",
            {
                "p07_docs_present": True,
                "seal_pending_at_shared_append": True,
                "shared_receipt_prefix_unchanged": True,
                "residual_ledger_total": residual.get("summary", {}).get("total"),
                "residual_open": residual.get("summary", {}).get("open"),
                "closed_by_this_amendment": residual.get("summary", {}).get("closed_by_this_amendment"),
                "claim_gate_two_layer": {
                    "policy_enumerated_misses": load("guardrails/CLAIM-GATE-RESULTS.json").get("policy_enumerated_misses"),
                    "unknown_purpose_default_deny_rate": load("guardrails/CLAIM-GATE-RESULTS.json").get("unknown_purpose_default_deny_rate"),
                    "safe_claim_false_block_rate": load("guardrails/CLAIM-GATE-RESULTS.json").get("safe_claim_false_block_rate"),
                },
                "no_enforce": True,
                "no_sunf_assembly": True,
                "no_acc2_gen2": True,
                "no_external_publication": True,
                "no_real_spend": True,
                "no_credentials": True,
                "stop_point": "STOP_HERE_AWAIT_OWNER_AUTHORIZATION_FOR_NEXT_STAGE",
            },
        ),
    ]
    events = []
    chain_prev = prev_digest
    for i, (entry_id, event_type, payload) in enumerate(payloads, 1):
        ev = dict(base)
        ev.update({
            "entry_id": entry_id,
            "event_type": event_type,
            "payload": payload,
            "segment_seq": i,
            "segment_prev_digest": chain_prev,
        })
        dig = "sha256:" + sha_bytes(canonical_json(ev).encode("utf-8"))
        ev["event_digest"] = dig
        events.append(ev)
        chain_prev = dig

    append_bytes = "".join(json.dumps(ev, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n" for ev in events).encode("utf-8")
    before_sha = sha_bytes(cur)
    before_size = len(cur)
    before_lines = len(lines)
    with SHARED.open("ab") as f:
        f.write(append_bytes)
    after = SHARED.read_bytes()
    if not after.startswith(cur):
        raise RuntimeError("SHARED_RECEIPT_APPEND_PREFIX_MISMATCH")
    if not after.startswith(pre_prefix):
        raise RuntimeError("ORIGINAL_PREFLIGHT_PREFIX_CHANGED_AFTER_APPEND")
    after_lines = len(after.decode("utf-8").splitlines())
    record = {
        "schema_version": 1,
        "kind": "E12_TRACK2_DUAL_PROMOTION_AMENDMENT_SHARED_RECEIPT_APPEND",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "target_path": str(SHARED),
        "target_before_bytes": before_size,
        "target_after_bytes": len(after),
        "target_before_lines": before_lines,
        "target_after_lines": after_lines,
        "target_before_sha256": before_sha,
        "target_after_sha256": sha_bytes(after),
        "original_preflight_prefix_bytes": len(pre_prefix),
        "original_preflight_prefix_sha256": sha_bytes(pre_prefix),
        "prefix_bytes": before_size,
        "prefix_unchanged": after.startswith(cur) and after.startswith(pre_prefix),
        "appended_segment_id": segment_id,
        "appended_event_ids": [e["entry_id"] for e in events],
        "appended_event_digests": [e["event_digest"] for e in events],
        "appended_line_bytes_sha256": sha_bytes(append_bytes),
        "appended_bytes": len(append_bytes),
        "appended_events": events,
        "already_appended": False,
        "boundary": "Append-only; never truncates or rewrites prior shared-receipt bytes.",
    }
    OUT.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"ok": True, "before_lines": before_lines, "after_lines": after_lines, "prefix_unchanged": record["prefix_unchanged"], "events": len(events)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
