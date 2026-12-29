#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOM / "guardrails"))
import controller as C  # noqa: E402


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load(rel: str):
    return json.loads((ROOM / rel).read_text(encoding="utf-8"))


def write(rel: str, obj) -> None:
    p = ROOM / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def main() -> int:
    gv_path = ROOM / "guardrails" / "VERIFICATION-RESULT.json"
    gv = json.loads(gv_path.read_text(encoding="utf-8"))
    state = load("labels/LABEL-STATE.json")
    supply_labels = [json.loads(l) for l in (ROOM / "labels" / "SUPPLY-LABELS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    g4 = load("labels/G4-LABELS.json")
    directive = load("preflight/OWNER-DIRECTIVE-2026-12-29.json")
    forbidden = load("policy/FORBIDDEN-USES.json")
    policy = load("policy/STANDING-AUTHORIZATION-POLICY.json")
    sa_receipt = load("ledger/STANDING-AUTHORIZATION-ACCOUNT-RECEIPT.json")
    scope = load("labels/SCOPE-LOCK.json")
    scope_anchor_path = ROOM / "preflight" / "SCOPE-ANCHOR.json"
    scope_anchor = json.loads(scope_anchor_path.read_text(encoding="utf-8"))
    scope_anchor_sha = sha_file(scope_anchor_path)
    codes = [x["code"] for x in forbidden["codes"]]
    lv = C.validate_labels(supply_labels, g4, codes, expected_promotion_state=False)
    gate = C.initial_promotion_gate(gv, state, lv, directive)
    if not gate["ok"]:
        raise RuntimeError("PROMOTION_GATE_FAILED_FAIL_CLOSED:" + gate["reason"])
    if gv.get("phase") != "pre-promotion":
        raise RuntimeError("GUARDRAIL_RESULT_PHASE_NOT_PRE_PROMOTION")

    now = datetime.now(timezone.utc)
    now_s = now.isoformat().replace("+00:00", "Z")
    expires_s = (now + timedelta(days=30)).isoformat().replace("+00:00", "Z")
    gv_sha = sha_file(gv_path)

    # Activate supply labels.
    for r in supply_labels:
        r["state"] = C.ACTIVE_STATE
        r["activated_at_utc"] = now_s
        r["guardrail_verification_sha256"] = gv_sha
        r["promotion_account_ref"] = "ledger/PROMOTION-ACCOUNT.jsonl"
        r["owner_acceptance"] = "ACCEPTED_AS_AMENDED_2026-12-29"
    supply_path = ROOM / "labels" / "SUPPLY-LABELS.jsonl"
    supply_path.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in supply_labels) + "\n", encoding="utf-8", newline="\n")

    # Activate G4 only 2/4; excluded stay DESIGN_ONLY.
    for m in g4["mechanisms"]:
        if m["mechanism_id"] in {"delegation_decay", "evolution_eligibility"}:
            m["state"] = "REFERENCE_ONLY_ACTIVE"
            m["activated_at_utc"] = now_s
            m["guardrail_verification_sha256"] = gv_sha
            m["owner_acceptance"] = "ACCEPTED_AS_AMENDED_2026-12-29"
        else:
            m["state"] = "DESIGN_ONLY_EXCLUDED_NO_STRONG_ANCHOR"
            m["activated_at_utc"] = None
    g4["activated_at_utc"] = now_s
    g4["guardrail_verification_sha256"] = gv_sha
    g4["all_met"] = False
    g4["all_met_written"] = False
    write("labels/G4-LABELS.json", g4)

    # Activate state only now (guardrail verified first).
    state.update({
        "updated_at_utc": now_s,
        "state": C.ACTIVE_STATE,
        "guardrail_verified": True,
        "guardrail_verification_ref": "guardrails/VERIFICATION-RESULT.json",
        "guardrail_verification_sha256": gv_sha,
        "promotion_applied": True,
        "promotion_active": True,
        "promotion_applied_at_utc": now_s,
        "promotion_scope": "QUALIFIED_REFERENCE_ONLY_NON_RUNTIME",
        "scope_anchor_ref": "preflight/SCOPE-ANCHOR.json",
        "scope_anchor_sha256": scope_anchor_sha,
        "owner_acceptance": "ACCEPTED_AS_AMENDED_2026-12-29",
        "supply_labels_total": 127,
        "supply_labels_active": 127,
        "supply_labels_design_only": 0,
        "g4_denominator": 4,
        "g4_reference_only_active": 2,
        "g4_reference_only_pending": 0,
        "g4_reference_only_design_only": 0,
        "g4_excluded_design_only": 2,
        "g4_all_met": False,
        "runtime_consumption_allowed": False,
        "runtime_consumption_gate": "DENY_UNTIL_CROSS_FAMILY_SECOND_SEAT_BLOCKING_0",
        "last_trigger_utc": now_s,
        "expires_at_utc": expires_s,
        "label_file_sha256": sha_file(supply_path),
        "g4_label_file_sha256": sha_file(ROOM / "labels" / "G4-LABELS.json"),
    })
    write("labels/LABEL-STATE.json", state)

    # First account: promotion account events.
    ledger_path = ROOM / "ledger" / "PROMOTION-ACCOUNT.jsonl"
    # Avoid duplicate events on rerun.
    if ledger_path.exists() and ledger_path.stat().st_size > 0:
        raise RuntimeError("PROMOTION_ACCOUNT_ALREADY_EXISTS_REFUSING_DUPLICATE_APPLY")
    ev1 = {
        "schema": "SWNF_E12_TRACK2_ACCOUNT_EVENT_V1",
        "account": "PROMOTION-ACCOUNT",
        "event_seq": 1,
        "event_id": "PROMO-EVT-2026-12-29-0001",
        "event_type": "PROMOTION_GUARDRAIL_VERIFIED",
        "ts_utc": now_s,
        "actor": "codex-main-t2-amendment",
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "host_authenticity_verified": False,
        "payload": {
            "guardrail_verification_ref": "guardrails/VERIFICATION-RESULT.json",
            "guardrail_verification_sha256": gv_sha,
            "guardrail_ok": True,
            "scope_fingerprint": scope["scope_fingerprint"],
            "v3_item_fingerprints_sha256": scope["v3_batch"]["item_fingerprints_sha256"],
            "additive_item_fingerprints_sha256": scope["additive_batch"]["item_fingerprints_sha256"],
            "scope_anchor_sha256": scope_anchor_sha,
            "promotion_before_guardrail": False,
            "owner_authorization_ref": directive["authority_ref"],
            "owner_press_count": 1,
            "accounts": ["PROMOTION-ACCOUNT", "STANDING-AUTHORIZATION-ACCOUNT"],
        },
    }
    ev1["event_digest"] = "sha256:" + C.canonical_sha(ev1)
    ev2 = {
        "schema": "SWNF_E12_TRACK2_ACCOUNT_EVENT_V1",
        "account": "PROMOTION-ACCOUNT",
        "event_seq": 2,
        "event_id": "PROMO-EVT-2026-12-29-0002",
        "event_type": "PROMOTION_REFERENCE_LABELS_ACTIVATED",
        "ts_utc": now_s,
        "actor": "codex-main-t2-amendment",
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "host_authenticity_verified": False,
        "previous_event_digest": ev1["event_digest"],
        "payload": {
            "promotion_scope": "QUALIFIED_REFERENCE_ONLY_NON_RUNTIME",
            "supply_labels_active": 127,
            "v3_raw_valid_count": 115,
            "v3_effective_n": 83,
            "v3_manifest_sha256": scope["v3_batch"]["manifest_sha256"],
            "v3_item_fingerprints_sha256": scope["v3_batch"]["item_fingerprints_sha256"],
            "additive_count": 12,
            "additive_manifest_sha256": scope["additive_batch"]["manifest_sha256"],
            "additive_item_fingerprints_sha256": scope["additive_batch"]["item_fingerprints_sha256"],
            "scope_fingerprint": scope["scope_fingerprint"],
            "scope_anchor_sha256": scope_anchor_sha,
            "labels_triplet": C.TRIPLET,
            "g4_denominator": 4,
            "g4_reference_only_active": 2,
            "g4_reference_only_mechanisms": ["delegation_decay", "evolution_eligibility"],
            "g4_excluded_design_only": 2,
            "g4_excluded_mechanisms": ["permit_interception", "effect_reconciliation"],
            "g4_all_met": False,
            "g4_scope_metric": "2_OF_4_REFERENCE_ONLY_METADATA_REVIEWED_NOT_IMPLEMENTATION_PROVEN",
            "forbidden_uses": codes,
            "runtime_consumption_allowed": False,
            "owner_authorization_ref": directive["authority_ref"],
            "owner_acceptance": "ACCEPTED_AS_AMENDED_2026-12-29",
        },
    }
    ev2["event_digest"] = "sha256:" + C.canonical_sha(ev2)
    ev3 = {
        "schema": "SWNF_E12_TRACK2_ACCOUNT_EVENT_V1",
        "account": "PROMOTION-ACCOUNT",
        "event_seq": 3,
        "event_id": "PROMO-EVT-2026-12-29-0003",
        "event_type": "PROMOTION_TWO_ACCOUNT_LINKED",
        "ts_utc": now_s,
        "actor": "codex-main-t2-amendment",
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "host_authenticity_verified": False,
        "previous_event_digest": ev2["event_digest"],
        "payload": {
            "owner_press_count": 1,
            "two_accounts": ["PROMOTION-ACCOUNT", "STANDING-AUTHORIZATION-ACCOUNT"],
            "promotion_account_events": 3,
            "standing_account_head_digest": sa_receipt["head_digest"],
            "standing_policy_sha256": sha_file(ROOM / "policy" / "STANDING-AUTHORIZATION-POLICY.json"),
            "standing_policy_id": policy.get("policy_id"),
            "owner_authorization_ref": directive["authority_ref"],
            "shared_receipt_append_pending_main": True,
        },
    }
    ev3["event_digest"] = "sha256:" + C.canonical_sha(ev3)
    ledger_path.write_text("\n".join(json.dumps(e, ensure_ascii=False) for e in [ev1, ev2, ev3]) + "\n", encoding="utf-8", newline="\n")

    # Owner amended acceptance receipt.
    acceptance = {
        "schema_version": 1,
        "kind": "E12_TRACK2_OWNER_ACCEPTANCE_AS_AMENDED",
        "generated_at_utc": now_s,
        "recorded_by": "codex-main-t2-amendment (recording Owner directive; no signature substitution)",
        "owner": "Owner (user)",
        "owner_date": "2026-12-29",
        "owner_decision": "AMENDED_ACCEPTANCE_RECORDED",
        "owner_press_count": 1,
        "two_accounts": ["PROMOTION-ACCOUNT", "STANDING-AUTHORIZATION-ACCOUNT"],
        "agent_signature_substituted": False,
        "attestation_kind": "RECORDED_FROM_OWNER_DIRECTIVE_NOT_CRYPTO_SIGNATURE",
        "owner_authorization_ref": directive["authority_ref"],
        "owner_quote_sha256": directive["owner_quote_sha256"],
        "accepted_request_id": "E12-T2-HOUSE-DUAL-PROMOTION-REQUEST-2026-12-29",
        "amendment_id": "E12-T2-HOUSE-DUAL-PROMOTION-AMENDMENT-2026-12-29",
        "owner_amendment_terms": [
            "scope pinned: E12 v3 effective_n 83 + additive 12 -> TEST_ENV_ONLY qualified-reference non-runtime",
            "G4 only delegation_decay and evolution_eligibility reference-only metadata-reviewed not implementation-proven; permit_interception and effect_reconciliation excluded DESIGN_ONLY; 2/4 accounting denominator 4 typed trigger retained; not all MET",
            "labels triplet inseparable qualified-reference + TEST_ENV_ONLY + non-runtime per supply item",
            "forbidden uses ride with labels; no S3/SUNF/enforce/ACC-2/Gen2 premise; no publication/spend/credentials",
            "166 dry-run watermarked, formal NOT_RUN, not usable as formal acceptance evidence",
            "residuals kept open; P-D10, 32 new terms, 12 OPEN_HOLD, 166 NOT_RUN, same-model bounded, v3 skeleton 38/115",
            "fingerprint drift invalidates to shadow; shadow confirmed false block/bypass/fake >0 auto-downgrades + receipt + event; recovery without Owner press",
            "300 shadow or 166 formal triggers next-tier; 30d no trigger expires to DESIGN_ONLY; runtime cross-family second seat hard gate",
            "standing rule same-scope automatic actions; expanded scope auto-escalates to Owner",
        ],
        "guardrail_verification_ref": "guardrails/VERIFICATION-RESULT.json",
        "guardrail_verification_sha256": gv_sha,
        "promotion_applied": True,
        "promotion_applied_at_utc": now_s,
        "promotion_status": "REFERENCE_QUALIFIED_ACTIVE_AS_AMENDED",
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "promotion_scope": {
            "v3": {
                "manifest_sha256": scope["v3_batch"]["manifest_sha256"],
                "item_fingerprints_sha256": scope["v3_batch"]["item_fingerprints_sha256"],
                "raw_valid_count": 115,
                "effective_n": 83,
            },
            "additive": {
                "manifest_sha256": scope["additive_batch"]["manifest_sha256"],
                "item_fingerprints_sha256": scope["additive_batch"]["item_fingerprints_sha256"],
                "count": 12,
            },
            "scope_fingerprint": scope["scope_fingerprint"],
            "scope_anchor_path": "preflight/SCOPE-ANCHOR.json",
            "scope_anchor_sha256": scope_anchor_sha,
            "supply_labels_total": 127,
            "g4": {
                "denominator": 4,
                "reference_only_active": 2,
                "excluded_design_only": 2,
                "all_met": False,
                "scope_metric": "2_OF_4_REFERENCE_ONLY_METADATA_REVIEWED_NOT_IMPLEMENTATION_PROVEN",
            },
            "labels_triplet": C.TRIPLET,
            "non_runtime": True,
        },
        "forbidden_uses": codes,
        "runtime_consumption_allowed": False,
        "runtime_consumption_gate": "DENY_UNTIL_CROSS_FAMILY_SECOND_SEAT_BLOCKING_0",
        "expires_at_utc": expires_s,
        "evidence_refs": {
            "scope_lock": {"path": "labels/SCOPE-LOCK.json", "sha256": sha_file(ROOM / "labels" / "SCOPE-LOCK.json")},
            "scope_anchor": {"path": "preflight/SCOPE-ANCHOR.json", "sha256": scope_anchor_sha},
            "supply_labels": {"path": "labels/SUPPLY-LABELS.jsonl", "sha256": sha_file(supply_path)},
            "g4_labels": {"path": "labels/G4-LABELS.json", "sha256": sha_file(ROOM / "labels" / "G4-LABELS.json")},
            "label_state": {"path": "labels/LABEL-STATE.json", "sha256": sha_file(ROOM / "labels" / "LABEL-STATE.json")},
            "promotion_account": {"path": "ledger/PROMOTION-ACCOUNT.jsonl", "sha256": sha_file(ledger_path)},
            "standing_account_receipt": {"path": "ledger/STANDING-AUTHORIZATION-ACCOUNT-RECEIPT.json", "sha256": sha_file(ROOM / "ledger" / "STANDING-AUTHORIZATION-ACCOUNT-RECEIPT.json")},
            "watermark": {"path": "watermarks/DRYRUN-166-WATERMARKED.jsonl", "sha256": sha_file(ROOM / "watermarks" / "DRYRUN-166-WATERMARKED.jsonl")},
            "residual_ledger": {"path": "ledger/RESIDUAL-LEDGER.json", "sha256": sha_file(ROOM / "ledger" / "RESIDUAL-LEDGER.json")},
            "standing_policy": {"path": "policy/STANDING-AUTHORIZATION-POLICY.json", "sha256": sha_file(ROOM / "policy" / "STANDING-AUTHORIZATION-POLICY.json")},
        },
        "excluded_actions": ["enforce", "SUNF_ASSEMBLY", "ACC2_GEN2", "EXTERNAL_PUBLICATION", "REAL_SPEND", "CREDENTIAL_USE", "SEALED_BYTES_REWRITE"],
        "next_stage": "STOP_AWAIT_OWNER_AUTHORIZATION_FOR_ANY_NEXT_STAGE",
    }
    write("acceptance/OWNER-ACCEPTANCE-AMENDMENT.json", acceptance)
    acc_sha = sha_file(ROOM / "acceptance" / "OWNER-ACCEPTANCE-AMENDMENT.json")

    # Promotion account receipt.
    receipt = {
        "schema_version": 1,
        "kind": "E12_TRACK2_PROMOTION_ACCOUNT_RECEIPT",
        "receipt_id": "PA-RCPT-2026-12-29-0001",
        "generated_at_utc": now_s,
        "account": "PROMOTION-ACCOUNT",
        "account_name_zh": "升格帳（第一筆帳）",
        "account_path": "ledger/PROMOTION-ACCOUNT.jsonl",
        "event_count": 3,
        "events": [{"event_seq": e["event_seq"], "event_id": e["event_id"], "event_type": e["event_type"], "event_digest": e["event_digest"]} for e in [ev1, ev2, ev3]],
        "head_digest": ev3["event_digest"],
        "owner_authorization_ref": directive["authority_ref"],
        "owner_quote_sha256": directive["owner_quote_sha256"],
        "acceptance_receipt_path": "acceptance/OWNER-ACCEPTANCE-AMENDMENT.json",
        "acceptance_receipt_sha256": acc_sha,
        "guardrail_verification_sha256": gv_sha,
        "scope_fingerprint": scope["scope_fingerprint"],
        "v3_item_fingerprints_sha256": scope["v3_batch"]["item_fingerprints_sha256"],
        "additive_item_fingerprints_sha256": scope["additive_batch"]["item_fingerprints_sha256"],
        "scope_anchor_sha256": scope_anchor_sha,
        "label_state_sha256": sha_file(ROOM / "labels" / "LABEL-STATE.json"),
        "supply_labels_sha256": sha_file(supply_path),
        "g4_labels_sha256": sha_file(ROOM / "labels" / "G4-LABELS.json"),
        "claim_ceiling": "TEST_ENV_ONLY",
        "layer": "reference",
        "non_runtime": True,
        "runtime_consumption_allowed": False,
        "shared_receipt_append_done": False,
        "shared_receipt_append_owner_lane": "main",
    }
    write("ledger/PROMOTION-ACCOUNT-RECEIPT.json", receipt)
    readme = [
        "# ledger/ — 兩筆帳",
        "",
        "1. `PROMOTION-ACCOUNT.jsonl` + `PROMOTION-ACCOUNT-RECEIPT.json`：本次修正接受、護欄驗證後之 reference 層升格、標籤 active、G4 2/4、事件鏈。",
        "2. `STANDING-AUTHORIZATION-ACCOUNT.jsonl` + `STANDING-AUTHORIZATION-ACCOUNT-RECEIPT.json`：常設規則與 Owner 授權引用。",
        "",
        "- `RESIDUAL-LEDGER.json`：全照帳不關；前 14 筆承接、本 amendment 新增 4 筆 open；`closed_by_this_amendment=0`、`blocking_for_exit_count=0`。",
        "- `SHARED-RECEIPT-ACCOUNT-APPEND.json` 由 main 最後 append；共用收據帳 prefix 必須不變。",
    ]
    (ROOM / "ledger" / "README.md").write_text("\n".join(readme) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"ok": True, "label_state": state["state"], "supply_active": 127, "g4": "2/4", "promotion_events": 3, "acceptance_sha256": acc_sha}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
