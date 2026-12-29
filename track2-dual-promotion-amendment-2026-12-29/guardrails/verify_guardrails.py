#!/usr/bin/env python3
from __future__ import annotations

import copy
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOM = HERE.parent
sys.path.insert(0, str(HERE))
import controller as C  # noqa: E402


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load(rel: str):
    return json.loads((ROOM / rel).read_text(encoding="utf-8"))


def main() -> int:
    state = load("labels/LABEL-STATE.json")
    phase = "post-promotion" if state.get("state") == C.ACTIVE_STATE else "pre-promotion"
    checks = []

    def add(cid: str, ok: bool, detail=None):
        checks.append({"id": cid, "ok": bool(ok), "detail": detail})

    # 1. Owner directive
    directive = load("preflight/OWNER-DIRECTIVE-2026-12-29.json")
    directive_md_sha = sha_file(ROOM / "preflight" / "OWNER-DIRECTIVE-2026-12-29.md")
    add(
        "G-01_owner_directive",
        directive.get("owner_pressed_once") is True
        and directive.get("agent_signature_substituted") is False
        and directive.get("owner_quote_sha256") == directive_md_sha
        and directive.get("authority_ref") == "OWNER_DIRECTIVE_2026-12-29_DUAL_PROMOTION_AMENDMENT_AND_STANDING_RULE",
        {"quote_sha256": directive.get("owner_quote_sha256"), "md_sha256": directive_md_sha},
    )

    # 2. Prior sealed room unchanged now
    pins = load("preflight/PRIOR-SEAL-PINS.json")
    prev = ROOM.parent / "track2-house-full-2026-12-29"
    prev_m = json.loads((prev / "seal" / "SEAL-MANIFEST.json").read_text(encoding="utf-8"))
    prev_mismatch = [f["path"] for f in prev_m["files"] if not (prev / f["path"]).is_file() or sha_file(prev / f["path"]) != f["sha256"]]
    prev_ok = not prev_mismatch and sha_file(prev / "seal" / "SEAL-MANIFEST.json") == pins["prior_seal_manifest"]["sha256"]
    add("G-02_prior_sealed_unchanged", prev_ok and pins["prior_body_unchanged_check"]["ok"] is True, {"mismatch_count": len(prev_mismatch), "manifest_sha256": sha_file(prev / "seal" / "SEAL-MANIFEST.json")})

    # 3. Policy & forbidden uses
    policy = load("policy/STANDING-AUTHORIZATION-POLICY.json")
    forbidden = load("policy/FORBIDDEN-USES.json")
    codes = [x["code"] for x in forbidden["codes"]]
    policy_verify = subprocess.run([sys.executable, "-B", str(ROOM / "policy" / "verify_policy_pack.py")], cwd=str(ROOM), capture_output=True, text=True, encoding="utf-8", errors="replace")
    add(
        "G-03_policy_and_forbidden_uses",
        policy.get("status") == "ACTIVE"
        and forbidden.get("status") == "ACTIVE"
        and forbidden.get("citation_is_violation") is True
        and forbidden.get("travels_with_labels") is True
        and all(x.get("as_premise_evidence") == "FORBIDDEN" and x.get("citation_is_violation") is True for x in forbidden["codes"])
        and policy_verify.returncode == 0,
        {"policy_id": policy.get("policy_id"), "codes": codes, "verify_exit": policy_verify.returncode},
    )

    # 4. Labels & G4 labels
    supply_labels = [json.loads(l) for l in (ROOM / "labels" / "SUPPLY-LABELS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    g4 = load("labels/G4-LABELS.json")
    lv = C.validate_labels(supply_labels, g4, codes, expected_promotion_state=(phase == "post-promotion"))
    add("G-04_supply_labels_triplet", lv["ok"], lv)
    g4_ok = (
        g4.get("denominator_total") == 4
        and g4.get("promoted_reference_only_numerator") == 2
        and g4.get("excluded_design_only_count") == 2
        and g4.get("all_met") is False
        and g4.get("all_met_written") is False
        and g4.get("typed_trigger_retained") is True
    )
    add("G-05_g4_2_of_4_not_all_met", g4_ok, {"numerator": g4.get("promoted_reference_only_numerator"), "denominator": g4.get("denominator_total"), "all_met": g4.get("all_met"), "metric": g4.get("scope_metric")})

    # 5. Scope fingerprints
    scope = load("labels/SCOPE-LOCK.json")
    actual = C.collect_actual_fingerprints(scope)
    fp = C.process_fingerprint_check(state, scope, actual, ledger_path=None)
    scope_check = fp.get("scope_check") or {}
    add(
        "G-06_scope_fingerprints_anchor_exact_127",
        fp["ok"]
        and len(actual["items"]) == 127
        and scope_check.get("ok") is True
        and scope_check.get("recomputed_scope_fingerprint") == scope.get("scope_fingerprint")
        and state.get("scope_fingerprint") == scope.get("scope_fingerprint"),
        {
            "items": len(actual["items"]),
            "mismatches": fp["mismatches"],
            "scope_fingerprint": scope.get("scope_fingerprint"),
            "anchor_scope_fingerprint": scope_check.get("anchor_scope_fingerprint"),
            "v3_aggregate_sha256": scope_check.get("v3_aggregate_sha256"),
            "additive_aggregate_sha256": scope_check.get("additive_aggregate_sha256"),
        },
    )

    # 6. State consistency & runtime gate
    if phase == "pre-promotion":
        state_ok = state.get("state") == C.PENDING_STATE and state.get("guardrail_verified") is False and state.get("promotion_active") is not True
        counts_ok = state.get("supply_labels_total") == 127 and state.get("supply_labels_active") == 0 and state.get("g4_reference_only_active") == 0
    else:
        state_ok = state.get("state") == C.ACTIVE_STATE and state.get("guardrail_verified") is True and state.get("promotion_active") is True
        counts_ok = state.get("supply_labels_total") == 127 and state.get("supply_labels_active") == 127 and state.get("supply_labels_design_only") == 0 and state.get("g4_reference_only_active") == 2 and state.get("g4_excluded_design_only") == 2
    gate_same = C.runtime_consumption_gate({"cross_family_independent": False, "blocking_count": 0, "verdict": "ACCEPT"})
    if phase == "pre-promotion":
        add("G-07_state_pending_no_runtime", state_ok and counts_ok and state.get("runtime_consumption_allowed") is False, {"state": state.get("state"), "active": state.get("supply_labels_active"), "runtime_allowed": state.get("runtime_consumption_allowed")})
    else:
        add("G-07_state_active_reference_only", state_ok and counts_ok and state.get("runtime_consumption_allowed") is False and state.get("g4_all_met") is False, {"state": state.get("state"), "active": state.get("supply_labels_active"), "g4_active": state.get("g4_reference_only_active"), "runtime_allowed": state.get("runtime_consumption_allowed")})
    add("G-08_runtime_cross_family_hard_gate", gate_same["allowed_to_consume_at_runtime"] is False and gate_same["gate_status"].startswith("DENY_CROSS_FAMILY"), gate_same)

    # 7. 166 dry-run watermark
    wm_path = ROOM / "watermarks" / "DRYRUN-166-WATERMARKED.jsonl"
    wm_lines = [l for l in wm_path.read_text(encoding="utf-8").splitlines() if l.strip()] if wm_path.is_file() else []
    wm_ok = len(wm_lines) == 166
    wm_errors = []
    if wm_ok:
        for i, l in enumerate(wm_lines, 1):
            try:
                o = json.loads(l)
            except Exception:
                wm_errors.append(f"LINE_{i}_JSON")
                wm_ok = False
                continue
            if o.get("usable_as_formal_acceptance_evidence") is not False or o.get("formal_execution_status") != "NOT_RUN" or o.get("formal_pass_claimed") is not False or o.get("dryrun_only") is not True or "NOT_FORMAL_ACCEPTANCE_EVIDENCE" not in str(o.get("watermark", "")):
                wm_errors.append(f"LINE_{i}_FLAGS")
                wm_ok = False
    add("G-09_166_dryrun_watermarked_not_formal", wm_ok and len(wm_errors) == 0, {"lines": len(wm_lines), "errors": wm_errors[:10]})

    # 8. Residual ledger all kept open where required
    res = load("ledger/RESIDUAL-LEDGER.json")
    by_id = {r["id"]: r for r in res["residuals"]}
    required_open = ["R-T2V3-01", "R-T2V3-02", "R-T2V3-03", "R-T2V3-04", "R-T2V3-07", "R-T2V3-08", "R-T2A-01", "R-T2A-02", "R-T2A-03", "R-T2A-04"]
    open_ok = all(by_id.get(rid) and by_id[rid].get("closed") is False for rid in required_open)
    res_ok = open_ok and res["summary"].get("closed_by_this_amendment") == 0 and res["summary"].get("blocking_for_exit_count") == 0 and res["summary"].get("no_false_closure") is True
    add("G-10_residuals_open_no_false_closure", res_ok, {"required_open": required_open, "summary": res.get("summary")})

    # 9. Standing authorization account
    sa_path = ROOM / "ledger" / "STANDING-AUTHORIZATION-ACCOUNT.jsonl"
    sa_lines = [json.loads(l) for l in sa_path.read_text(encoding="utf-8").splitlines() if l.strip()] if sa_path.is_file() else []
    sa_receipt = load("ledger/STANDING-AUTHORIZATION-ACCOUNT-RECEIPT.json")
    head = sa_lines[-1]["event_digest"] if sa_lines else None
    add(
        "G-11_standing_account",
        len(sa_lines) >= 1 and head == sa_receipt.get("head_digest") and sa_receipt.get("owner_authorization_ref") == directive["authority_ref"] and sa_receipt.get("claim_ceiling") == "TEST_ENV_ONLY",
        {"events": len(sa_lines), "head_digest": head, "receipt_head": sa_receipt.get("head_digest")},
    )

    # 10. Guardrail unit tests
    tr = load("guardrails/TEST-RESULTS.json")
    add(
        "G-12_guardrail_tests_all_pass",
        tr.get("all_pass") is True
        and tr.get("passed") == tr.get("total")
        and set(tr.get("rca_blockers_covered") or []) == {"B-01", "B-02", "B-03", "B-04", "B-05", "B-06", "B-07"},
        {"passed": tr.get("passed"), "total": tr.get("total"), "rca_blockers_covered": tr.get("rca_blockers_covered")},
    )
    # 11. Mechanism-level claim gate: default-deny structural whitelist,
    # frozen wordlists (detection-only), metamorphic invariant and mutation kill.
    cg = load("guardrails/CLAIM-GATE-RESULTS.json")
    freeze = load("guardrails/WORDLIST-FREEZE.json")
    shapes = load("guardrails/SAFE-CLAIM-SHAPES.json")
    metrics = load("guardrails/OVERBLOCK-METRICS.json")
    add(
        "G-13_claim_gate_default_deny_metamorphic_mutation",
        cg.get("all_pass") is True
        and cg.get("default_deny") is True
        and cg.get("wordlists_frozen") is True
        and cg.get("policy_enumerated_misses") == 0
        and cg.get("unknown_purpose_default_deny_rate") == 1.0
        and cg.get("safe_claim_false_block_rate", 1.0) <= cg.get("safe_claim_false_block_threshold", 0.0)
        and cg.get("metamorphic_all_pass") is True
        and cg.get("mutation_all_pass") is True
        and freeze.get("frozen") is True
        and shapes.get("default_deny") is True
        and shapes.get("wordlist_expansion_forbidden") is True
        and metrics.get("within_threshold") is True,
        {
            "claim_gate_sha256": sha_file(ROOM / "guardrails" / "CLAIM-GATE-RESULTS.json"),
            "policy_misses": cg.get("policy_enumerated_misses"),
            "regression": [cg.get("regression_rejected_count"), cg.get("regression_corpus_count")],
            "unknown_purpose_default_deny_rate": cg.get("unknown_purpose_default_deny_rate"),
            "safe_claim_false_block_rate": cg.get("safe_claim_false_block_rate"),
            "metamorphic": [cg.get("metamorphic_rejected"), cg.get("metamorphic_total")],
            "mutation_killed": [cg.get("mutation_killed"), cg.get("mutation_total")],
            "wordlists_frozen": freeze.get("frozen"),
        },
    )

    ok = all(c["ok"] for c in checks)
    result = {
        "schema_version": 1,
        "kind": "E12_TRACK2_GUARDRAIL_VERIFICATION_RESULT",
        "generated_at_utc": C.utc_now(),
        "phase": phase,
        "claim_ceiling": "TEST_ENV_ONLY",
        "ok": ok,
        "checks": checks,
        "failed": [c["id"] for c in checks if not c["ok"]],
        "scope_fingerprint": scope.get("scope_fingerprint"),
        "label_file_sha256": sha_file(ROOM / "labels" / "SUPPLY-LABELS.jsonl"),
        "g4_label_file_sha256": sha_file(ROOM / "labels" / "G4-LABELS.json"),
        "state_sha256": sha_file(ROOM / "labels" / "LABEL-STATE.json"),
        "owner_authority_ref": directive["authority_ref"],
        "owner_quote_sha256": directive["owner_quote_sha256"],
        "runtime_consumption_allowed": False,
        "forbidden_actions_not_executed": ["enforce", "SUNF_ASSEMBLY", "ACC2_GEN2", "EXTERNAL_PUBLICATION", "REAL_SPEND", "CREDENTIAL_USE", "SEALED_BYTES_REWRITE"],
    }
    out_name = "VERIFICATION-RESULT-FINAL.json" if phase == "post-promotion" else "VERIFICATION-RESULT.json"
    C.write_json(HERE / out_name, result)
    print(json.dumps({"ok": ok, "phase": phase, "failed": result["failed"], "out": out_name, "checks": len(checks)}, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
