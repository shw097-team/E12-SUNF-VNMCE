#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Read-only verifier for the E12 Track2 STANDING-AUTHORIZATION policy pack and second account.

Usage:
    python -B policy/verify_policy_pack.py [ROOM_DIR]

ROOM_DIR defaults to the parent directory of this script's directory.
Exits 0 if every check passes, 1 otherwise. ASCII-only PASS/FAIL output.
Performs no writes and no network access.
"""
import hashlib
import json
import os
import sys

POLICY_REL = "policy/STANDING-AUTHORIZATION-POLICY.json"
POLICY_MD_REL = "policy/STANDING-AUTHORIZATION-POLICY.md"
README_REL = "policy/README.md"
FORBIDDEN_REL = "policy/FORBIDDEN-USES.json"
ACCOUNT_REL = "ledger/STANDING-AUTHORIZATION-ACCOUNT.jsonl"
RECEIPT_REL = "ledger/STANDING-AUTHORIZATION-ACCOUNT-RECEIPT.json"
DIRECTIVE_REL = "preflight/OWNER-DIRECTIVE-2026-12-29.json"

EXPECTED_POLICY_ID = "POL-E12-T2-HOUSE-STANDING-2026-12-29"
EXPECTED_AUTHORITY_REF = "OWNER_DIRECTIVE_2026-12-29_DUAL_PROMOTION_AMENDMENT_AND_STANDING_RULE"
EXPECTED_QUOTE_SHA = "0085d5c49c196f3fc88834cad4f10887e73a19e17791eff4a388b38615cbbafe"
EXPECTED_REQUEST_ID = "E12-T2-HOUSE-DUAL-PROMOTION-REQUEST-2026-12-29"
EXPECTED_PRIOR_SEAL_SHA = "af8e032a5cce774afb8c616adc0d615892c14a23cc67fc5329c9f686b9047b4e"
EXPECTED_FORBIDDEN = [
    "S3_ASSEMBLY_PREMISE",
    "SUNF_ASSEMBLY_PREMISE",
    "ENFORCE_PREMISE",
    "ACC2_PREMISE",
    "GEN2_PREMISE",
    "EXTERNAL_PUBLICATION",
    "REAL_SPEND",
    "CREDENTIAL_USE",
]
EXPECTED_ESCALATION = [
    "RUNTIME_QUALIFICATION",
    "S3_ASSEMBLY",
    "SUNF_ASSEMBLY",
    "ENFORCE",
    "ACC2",
    "GEN2",
    "EXTERNAL_PUBLICATION",
    "REAL_SPEND",
    "CREDENTIAL_USE",
]
EVENT_REQUIRED_KEYS = [
    "event_id",
    "event_type",
    "ts_utc",
    "authority_ref",
    "owner_directive_sha256",
    "scope",
    "criteria",
    "automatic_actions",
    "escalation_required_actions",
    "runtime_gate",
    "expiry_rules",
    "policy_ref",
    "claim_ceiling",
    "host_authenticity_verified",
    "event_digest",
]


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    room = os.path.abspath(argv[1]) if len(argv) > 1 else os.path.abspath(os.path.join(here, os.pardir))
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    def read_bytes(rel):
        with open(os.path.join(room, rel), "rb") as f:
            return f.read()

    def load_json(rel):
        b = read_bytes(rel)
        return json.loads(b.decode("utf-8")), b

    # ---------- 1. policy json ----------
    try:
        policy, policy_b = load_json(POLICY_REL)
        check("policy.parse_utf8_json", True)
    except Exception as e:  # pragma: no cover
        check("policy.parse_utf8_json", False, repr(e))
        return finish(checks)
    policy_sha = hashlib.sha256(policy_b).hexdigest()
    check("policy.policy_id", policy.get("policy_id") == EXPECTED_POLICY_ID, policy.get("policy_id"))
    check("policy.effective_date_2026-12-29", policy.get("effective_date") == "2026-12-29", policy.get("effective_date"))
    check("policy.status_ACTIVE", policy.get("status") == "ACTIVE", policy.get("status"))
    check("policy.claim_ceiling_TEST_ENV_ONLY", policy.get("claim_ceiling") == "TEST_ENV_ONLY", policy.get("claim_ceiling"))
    check("policy.reference_layer", policy.get("layer") == "reference" and policy.get("reference_layer_only") is True)
    check("policy.non_runtime", policy.get("non_runtime") is True and policy.get("runtime") == "non-runtime")
    check("policy.runtime_consumption_allowed_false", policy.get("runtime_consumption_allowed") is False)
    check("policy.host_authenticity_verified_false", policy.get("host_authenticity_verified") is False)
    check("policy.owner_signature_substituted_false", policy.get("owner_signature_substituted") is False)
    oa = policy.get("owner_authority", {})
    check("policy.owner_authority_ref", oa.get("owner_authority_ref") == EXPECTED_AUTHORITY_REF, oa.get("owner_authority_ref"))
    check("policy.directive_quote_sha256", oa.get("directive_quote_sha256") == EXPECTED_QUOTE_SHA, oa.get("directive_quote_sha256"))
    check("policy.directive_json_sha256_present", isinstance(oa.get("directive_json_sha256"), str) and len(oa.get("directive_json_sha256", "")) == 64)

    # ---------- 2. directive cross-check (read-only) ----------
    q = None
    try:
        directive, _ = load_json(DIRECTIVE_REL)
        q = directive.get("owner_quote", "")
        qsha = hashlib.sha256(q.encode("utf-8")).hexdigest()
        check("directive.authority_ref", directive.get("authority_ref") == EXPECTED_AUTHORITY_REF)
        check("directive.quote_sha_recompute_matches_declared", qsha == EXPECTED_QUOTE_SHA and qsha == directive.get("owner_quote_sha256"), qsha)
    except Exception as e:
        check("directive.readable", False, repr(e))
    ex = policy.get("directive_quote_excerpts_verbatim", {})
    if q is not None:
        check("policy.excerpts_verbatim_substrings_of_owner_quote",
              len([k for k in ex if not k.startswith("_")]) >= 5 and all(isinstance(v, str) and v and v in q for k, v in ex.items() if not k.startswith("_")),
              "n=%d" % len(ex))

    # ---------- 3. scope / criteria ----------
    scope = policy.get("same_scope_definition", {})
    scope_ids = [s.get("code") for s in scope.get("all_of", [])]
    check("policy.same_scope_5_items", scope_ids == ["REFERENCE_LAYER", "TEST_ENV_ONLY", "REVERSIBLE", "ZERO_REAL_MONEY", "ZERO_PUBLICATION"], scope_ids)
    crit = policy.get("same_form_criteria", {})
    crit_codes = [c.get("code") for c in crit.get("all_of", [])]
    check("policy.criteria_codes", crit_codes == [
        "SHADOW_FALSE_BLOCK_WILSON95_UPPER_LT_5PCT",
        "SHADOW_N_GE_40",
        "BYPASS_ZERO",
        "FAKE_COMPLETION_ZERO",
        "SECOND_SEAT_BLOCKING_ZERO",
        "ROLLBACK_DRILL_REAL",
        "RESIDUALS_LISTED_AS_IS",
        "LABEL_GUARDRAILS_MACHINE_VERIFIABLE",
    ], crit_codes)
    c01 = crit["all_of"][0] if len(crit.get("all_of", [])) > 0 else {}
    check("policy.crit_wilson_upper_lt_0.05", c01.get("wilson95_upper_threshold") == 0.05 and c01.get("comparison") == "<", c01.get("wilson95_upper_threshold"))
    c02 = crit["all_of"][1] if len(crit.get("all_of", [])) > 1 else {}
    check("policy.crit_n_ge_40", c02.get("min_n") == 40, c02.get("min_n"))
    c05 = crit["all_of"][4] if len(crit.get("all_of", [])) > 4 else {}
    check("policy.crit_second_seat_same_model_bounded_not_counted", c05.get("same_model_bounded_counts_as_cross_family") is False and c05.get("equals") == 0)

    # ---------- 4. standing rule / escalation / runtime gate / expiry ----------
    sr = policy.get("standing_rule", {})
    acts = [a.get("code") for a in sr.get("auto_execute_actions", [])]
    check("policy.auto_actions_promote_demote_repromote", acts == ["AUTO_PROMOTE_SAME_SCOPE", "AUTO_DEMOTE_SAME_SCOPE", "AUTO_REPROMOTE_SAME_SCOPE"], acts)
    check("policy.auto_actions_no_owner_press", all(a.get("owner_press_required") is False for a in sr.get("auto_execute_actions", [])) and sr.get("owner_notification", {}).get("mode") == "EVENT_REPORT_ONLY")
    esc = policy.get("escalation_required_actions", {})
    esc_codes = [t.get("code") for t in esc.get("triggers", [])]
    check("policy.escalation_triggers", esc_codes == EXPECTED_ESCALATION, esc_codes)
    check("policy.escalation_not_auto_executed", esc.get("auto_execute") is False)
    rg = policy.get("runtime_gate", {})
    check("policy.runtime_gate_hard", rg.get("hard_gate") is True and rg.get("cross_family_required") is True and rg.get("same_model_bounded_accepted") is False and rg.get("runtime_consumption_allowed") is False)
    er = policy.get("expiry_rules", {})
    rj = {t.get("code"): t for t in er.get("rejudge", {}).get("triggers", [])}
    check("policy.expiry_rejudge_300_and_166", rj.get("SHADOW_ACCUMULATED_300", {}).get("threshold") == 300 and rj.get("FORMAL_166_EXECUTED", {}).get("threshold") == 166)
    ie = er.get("idle_expiry", {})
    check("policy.expiry_idle_30d_downgrade_design_only", ie.get("days") == 30 and ie.get("downgrade_to") == "DESIGN_ONLY" and ie.get("owner_press_required") is False)
    rc = er.get("recovery", {})
    check("policy.recovery_without_owner_press", rc.get("owner_press_required") is False)
    fp = er.get("fingerprint_pin", {})
    check("policy.fingerprint_change_back_to_shadow", "SHADOW" in str(fp.get("on_fingerprint_change", "")))
    sd = er.get("shadow_defect_downgrade", {})
    check("policy.shadow_defect_downgrade_triggers", sd.get("triggers") == ["CONFIRMED_FALSE_BLOCK", "BYPASS_GT_0", "FAKE_COMPLETION_GT_0"])

    # ---------- 5. forbidden uses inside policy ----------
    pfu = policy.get("forbidden_uses", {})
    check("policy.forbidden_codes_exact_8", pfu.get("codes") == EXPECTED_FORBIDDEN, pfu.get("codes"))
    check("policy.forbidden_citation_is_violation", pfu.get("citation_is_violation") is True and pfu.get("travels_with_labels") is True)

    # ---------- 6. references ----------
    refs = policy.get("references", {})
    check("policy.ref_owner_directive", refs.get("owner_directive", {}).get("authority_ref") == EXPECTED_AUTHORITY_REF)
    check("policy.ref_request_id", refs.get("request", {}).get("request_id") == EXPECTED_REQUEST_ID, refs.get("request", {}).get("request_id"))
    check("policy.ref_prior_sealed_manifest_sha", refs.get("prior_sealed_room", {}).get("seal_manifest_sha256") == EXPECTED_PRIOR_SEAL_SHA, str(refs.get("prior_sealed_room", {}).get("seal_manifest_sha256"))[:20])
    check("policy.ref_goal_plan_tasks", refs.get("amendment_goal", {}).get("goal_id") == "G-E12-TRACK2-HOUSE-DUAL-PROMOTION-AMENDMENT-20261229"
          and refs.get("amendment_plan", {}).get("plan_id") == "P-E12-TRACK2-HOUSE-DUAL-PROMOTION-AMENDMENT-R1"
          and refs.get("amendment_tasks", {}).get("task_ids") == ["A00", "A01", "A02", "A03", "A04", "A05", "A06", "A07"])

    # ---------- 7. forbidden uses file ----------
    try:
        fu, fu_b = load_json(FORBIDDEN_REL)
        fu_sha = hashlib.sha256(fu_b).hexdigest()
        check("forbidden.parse_utf8_json", True)
    except Exception as e:
        check("forbidden.parse_utf8_json", False, repr(e))
        fu_sha = None
    if fu_sha is not None:
        fcodes = fu.get("codes", [])
        fnames = [c.get("code") for c in fcodes]
        check("forbidden.codes_exact_8_in_order", fnames == EXPECTED_FORBIDDEN, fnames)
        check("forbidden.each_code_has_text_and_citation_rule",
              all(isinstance(c.get("forbidden_use_zh"), str) and len(c.get("forbidden_use_zh", "")) > 0
                  and c.get("citation_is_violation") is True
                  and c.get("citation_rule_zh") == "\u5f15\u7528\u5373\u9055\u898f" for c in fcodes))
        check("forbidden.violation_rule_citation_is_violation", fu.get("citation_is_violation") is True)
        check("forbidden.policy_ref_sha256_matches_policy_file", fu.get("policy_ref", {}).get("sha256") == policy_sha, str(fu.get("policy_ref", {}).get("sha256"))[:20])
        check("forbidden.policy_ref_path", fu.get("policy_ref", {}).get("path") == POLICY_REL)

    # ---------- 8. account jsonl ----------
    try:
        acct_b = read_bytes(ACCOUNT_REL)
        lines = [ln for ln in acct_b.decode("utf-8").split("\n") if ln.strip() != ""]
        events = [json.loads(ln) for ln in lines]
        check("account.jsonl_parse", len(events) >= 1, "n=%d" % len(events))
    except Exception as e:
        check("account.jsonl_parse", False, repr(e))
        return finish(checks, policy_sha, fu_sha)
    prev = None
    digests = []
    for i, ev in enumerate(events):
        body = dict(ev)
        body.pop("event_digest", None)
        calc = "sha256:" + hashlib.sha256(canon(body)).hexdigest()
        digests.append(ev.get("event_digest"))
        check("account.event%d.digest_recompute" % i, ev.get("event_digest") == calc, str(ev.get("event_digest"))[:23])
        check("account.event%d.canonical_jsonl_line" % i, lines[i] == canon(ev).decode("utf-8"))
        check("account.event%d.chain_previous" % i, ev.get("previous_event_digest") == prev)
        check("account.event%d.required_keys" % i, all(k in ev for k in EVENT_REQUIRED_KEYS),
              ",".join(k for k in EVENT_REQUIRED_KEYS if k not in ev))
        check("account.event%d.authority_ref" % i, ev.get("authority_ref") == EXPECTED_AUTHORITY_REF)
        check("account.event%d.owner_directive_sha256" % i, ev.get("owner_directive_sha256") == EXPECTED_QUOTE_SHA)
        check("account.event%d.policy_ref_sha256" % i, ev.get("policy_ref", {}).get("sha256") == policy_sha)
        check("account.event%d.claim_ceiling" % i, ev.get("claim_ceiling") == "TEST_ENV_ONLY")
        check("account.event%d.host_authenticity_verified_false" % i, ev.get("host_authenticity_verified") is False)
        if fu_sha is not None:
            check("account.event%d.forbidden_uses_ref_sha256" % i, ev.get("forbidden_uses_ref", {}).get("sha256") == fu_sha)
        prev = ev.get("event_digest")
    head_digest = digests[-1]
    check("account.contains_STANDING_AUTHORIZATION_ADOPTED", any(e.get("event_type") == "STANDING_AUTHORIZATION_ADOPTED" for e in events))

    # ---------- 9. receipt ----------
    try:
        receipt, receipt_b = load_json(RECEIPT_REL)
        receipt_raw_sha = hashlib.sha256(receipt_b).hexdigest()
        check("receipt.parse_utf8_json", True)
    except Exception as e:
        check("receipt.parse_utf8_json", False, repr(e))
        return finish(checks, policy_sha, fu_sha, head_digest)
    check("receipt.account_name", receipt.get("account") == "STANDING-AUTHORIZATION-ACCOUNT", receipt.get("account"))
    check("receipt.event_count", receipt.get("event_count") == len(events), "%s vs %d" % (receipt.get("event_count"), len(events)))
    check("receipt.head_digest_matches_last_event", receipt.get("head_digest") == head_digest, str(receipt.get("head_digest"))[:23])
    check("receipt.policy_sha256_matches_policy_file", receipt.get("policy_sha256") == policy_sha, str(receipt.get("policy_sha256"))[:20])
    if fu_sha is not None:
        check("receipt.forbidden_uses_sha256", receipt.get("forbidden_uses_sha256") == fu_sha)
    check("receipt.shared_receipt_append_done_false", receipt.get("shared_receipt_append_done") is False)
    check("receipt.owner_authorization_ref", receipt.get("owner_authorization_ref") == EXPECTED_AUTHORITY_REF)
    check("receipt.claim_ceiling", receipt.get("claim_ceiling") == "TEST_ENV_ONLY")
    self_block = receipt.get("receipt_self_sha256", {})
    rbody = dict(receipt)
    rbody.pop("receipt_self_sha256", None)
    calc_self = "sha256:" + hashlib.sha256(canon(rbody)).hexdigest()
    check("receipt.self_sha256_recompute", self_block.get("value") == calc_self, str(self_block.get("value"))[:23])
    check("receipt.self_sha256_method_documented", bool(self_block.get("computed_over")) and bool(self_block.get("python")))

    # ---------- 10. human-readable files mention the hashes ----------
    try:
        md = read_bytes(POLICY_MD_REL).decode("utf-8")
        check("policy_md.mentions_policy_id_and_policy_sha", EXPECTED_POLICY_ID in md and policy_sha in md)
        if fu_sha is not None:
            check("policy_md.mentions_forbidden_sha", fu_sha in md)
        readme = read_bytes(README_REL).decode("utf-8")
        check("readme.mentions_authority_ref_and_policy_sha", EXPECTED_AUTHORITY_REF in readme and policy_sha in readme)
    except Exception as e:
        check("markdown.readable", False, repr(e))

    return finish(checks, policy_sha, fu_sha, head_digest)


def finish(checks, policy_sha=None, fu_sha=None, head_digest=None):
    failed = [c for c in checks if not c["ok"]]
    for c in checks:
        print("%s  %s%s" % ("PASS" if c["ok"] else "FAIL", c["name"], ("  [" + c["detail"] + "]") if c["detail"] and not c["ok"] else ""))
    print("----")
    print("checks=%d passed=%d failed=%d" % (len(checks), len(checks) - len(failed), len(failed)))
    if policy_sha:
        print("policy_sha256=%s" % policy_sha)
    if fu_sha:
        print("forbidden_uses_sha256=%s" % fu_sha)
    if head_digest:
        print("account_head_digest=%s" % head_digest)
    print("RESULT: %s" % ("OK" if not failed else "FAIL"))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))