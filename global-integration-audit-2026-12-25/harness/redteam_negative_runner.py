from __future__ import annotations

import copy
import json
from pathlib import Path

import global_audit_gate as g

ROOT = Path(__file__).resolve().parents[1]
NOW = "2026-12-25T12:00:00Z"
SCHEMA = json.loads((ROOT / "deliverables/contracts/e12-cre-kaf-integration-contract-v2.schema.json").read_text(encoding="utf-8"))
EX = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "deliverables/contracts/examples-v2").glob("*.json"))}

AUTHORITY_DOCS = [
    "SUNF-VNMCE V2.0-HMGF_討論.md",
    "E12-CRE V2.0 x E12-KAF_討論.md",
    "12-EDD × HY-LTK × SUNF-VNMCE 全域工程整合藍圖.md",
    "12-EDD_12經統一工程解碼字典_藍圖.md",
    "道德經第一思想領域：道的本體論",
    "HQMCF-QFC V7.0-MCF_藍圖.md",
]


def base_auth() -> list[dict]:
    return [
        {"schema_version": 2, "kind": "AuthorityBinding", "authority_id": f"AUTH-{i}", "rank": i, "document": d, "precedence_scope": "DOCUMENT_SUBORDINATION_ONLY"}
        for i, d in enumerate(AUTHORITY_DOCS, 1)
    ]


def base_gate() -> dict:
    return {
        "schema_version": 3, "kind": "GateReceipt", "gate_id": "G-DEMO", "review_profile": "FSAR",
        "subject_digest": "a" * 64, "plan_digest": "b" * 64, "oracle_digest": "c" * 64,
        "scope": "local", "scope_digest": "d" * 64, "author_principal": "maker",
        "reviewer_context_id": "rev-ctx", "maker_context_id": "maker-ctx", "issuer_principal": "reviewer",
        "issuer_authority": "AES_IAG", "reviewer_authority": "READ_ONLY_NO_REPAIR_NO_TERMINAL",
        "checker_version": "1", "signature_ref": "SEAL", "status": "PASS",
        "exact_cases": ["case:pos", "case:neg"], "expected_cases_manifest_ref": "cases.json",
        "skipped_cases": [], "blocking_findings": [], "issued_at": "2026-12-25T00:00:00Z",
        "expires_at": "2026-12-26T00:00:00Z",
    }


def base_release() -> dict:
    ids = ["AES-EXECUTION-GRANT", "AES-EFFECT-RECONCILE", "AES-FSAR-INDEPENDENT", "AES-VERIFY-ACCEPT-MISSION", "PA-ASS-SURE-EXACT-SET", "AES-LKG-ROLLBACK"]
    return {
        "schema_version": 3, "kind": "ReleaseDecision", "subject_digest": "a" * 64, "scope_digest": "d" * 64,
        "gate_packet_digest": "e" * 64,
        "required_gates": [{"gate_id": x, "passed": True, "receipt_ref": f"RCPT-{i}"} for i, x in enumerate(ids)],
        "owner_ack": {"confirmed": True, "ack_ref": "ACK", "subject_digest": "a" * 64, "scope_digest": "d" * 64},
        "local_only_marker": False, "release_scope": "local", "decided_at": "2026-12-25T12:00:00Z",
    }


def base_lkg() -> dict:
    h = "a" * 64
    return {
        "schema_version": 3, "kind": "LKGManifest", "lkg_id": "LKG-DEMO", "subject_digest": h,
        "scope_digest": h, "snapshot_ref": "SNAP", "manifest_digest": h, "version_pointer": "v",
        "aes_release_pin_ref": "PIN", "aes_delivery_manifest_ref": "DM", "install_readback_ref": "IR",
        "restore_tested": True, "restore_readback_ref": "RR", "restore_readback_digest": h,
        "restore_observed_at": "2026-12-25T11:00:00Z", "rollback_receipt_ref": "ROLL",
        "effect_ledger_ref": "EL", "preserved_history_ref": "HIST", "status": "LKG",
        "verified_at": "2026-12-25T11:05:00Z",
    }


def base_applied() -> dict:
    r = copy.deepcopy(EX["effect-receipt.json"])
    r.update({
        "observed_outcome": "APPLIED", "disposition": "ACCEPTED", "provider_receipt_ref": "PR",
        "readback_ref": "RB", "observed_digest": "a" * 64, "readback_digest": "a" * 64,
        "readback_observed_at": "2026-12-25T11:00:00Z", "reconcile_evidence_ref": "RE",
        "reconciled_at": "2026-12-25T11:01:00Z",
    })
    return r


def base_intent_grant() -> tuple[dict, dict]:
    intent = copy.deepcopy(EX["effect-intent.json"])
    grant = copy.deepcopy(EX["execution-grant.json"])
    grant.update({"scope_class": "RUNTIME_EFFECT", "verify_grant_receipt_ref": "VG", "payload_digest": intent["payload_digest"], "scope_digest": intent["scope_digest"], "idempotency_key": intent["idempotency_key"]})
    return intent, grant


def run_all() -> dict:
    results = []

    def add(cid: str, caught: bool, detail) -> None:
        results.append({"case_id": cid, "caught": bool(caught), "detail": detail})

    # 01
    a = base_auth(); a[0]["rank"], a[1]["rank"] = 2, 1
    add("NC-01", bool(g.validate_authority_stack(a)), g.validate_authority_stack(a))
    # 02
    a = base_auth()
    for x in a: x["precedence_scope"] = "REVERSED"
    add("NC-02", bool(g.validate_authority_stack(a)), g.validate_authority_stack(a))
    # 03
    a = base_auth(); a[0].pop("kind"); a[1].pop("schema_version")
    add("NC-03", bool(g.validate_authority_stack(a)), g.validate_authority_stack(a))
    # 04
    alias = {"schema_version": 2, "kind": "LegacyAliasBinding", "legacy_term": "ECP", "native_terms": ["AES-EAG"], "canonical_owner": "AES", "allowed_location": "APPENDIX_B", "primary_architecture_allowed": True, "parallel_authority_allowed": False, "evidence_refs": ["A0"]}
    add("NC-04", bool(g.validate_legacy_alias(alias)), g.validate_legacy_alias(alias))
    # 05
    h = copy.deepcopy(EX["handoff-envelope.json"]); h["authority_granted"] = True
    add("NC-05", bool(g.validate_handoff(h, set(g.SUNF16))), g.validate_handoff(h, set(g.SUNF16)))
    # 06
    h = copy.deepcopy(EX["handoff-envelope.json"]); h["aes_manifest_ref"] = "FAKE"
    add("NC-06", "UNKNOWN_AES_MANIFEST" in g.validate_handoff(h, set(g.SUNF16), NOW, {"OTHER"}), g.validate_handoff(h, set(g.SUNF16), NOW, {"OTHER"}))
    # 07
    h = copy.deepcopy(EX["handoff-envelope.json"]); h["from_domain"] = "ONE_ECP"
    add("NC-07", "HANDOFF_DOMAIN_INVALID" in g.validate_handoff(h, set(g.SUNF16)), g.validate_handoff(h, set(g.SUNF16)))
    # 08
    h = copy.deepcopy(EX["handoff-envelope.json"]); h["expires_at"] = "2027-99-99T99:99:99Z"
    add("NC-08", "HANDOFF_TIME_INVALID" in g.validate_handoff(h, set(g.SUNF16)), g.validate_handoff(h, set(g.SUNF16)))
    # 09
    h = copy.deepcopy(EX["handoff-envelope.json"]); h["contract_versions"] = ["bad"]
    add("NC-09", not g.validate_example(SCHEMA, h)["ok"], g.validate_example(SCHEMA, h)["errors"])
    # 10
    h = copy.deepcopy(EX["handoff-envelope.json"])
    add("NC-10", g.validate_example(SCHEMA, h)["ok"], "expected ACCEPT")
    # 11
    h = copy.deepcopy(EX["handoff-envelope.json"]); h["from_domain"] = "ONE_ECP"
    add("NC-11", not g.validate_example(SCHEMA, h)["ok"], g.validate_example(SCHEMA, h)["errors"])
    # 12
    intent, grant = base_intent_grant(); intent["scope"]["may_effect"] = False
    policy = {k: True for k in ("activation_active", "plan_current", "ticket_issued", "freshness_valid", "resource_available", "invariant_valid", "domain_adapter_recognized")}
    add("NC-12", g.admit_effect(intent, grant, policy, NOW)["decision"] == "DENY", g.admit_effect(intent, grant, policy, NOW))
    # 13
    intent, grant = base_intent_grant(); grant["parallel_authority"] = True
    add("NC-13", "GRANT_PARALLEL_AUTHORITY_FORBIDDEN" in g.validate_execution_grant(grant, intent, NOW), g.validate_execution_grant(grant, intent, NOW))
    # 14
    intent, grant = base_intent_grant(); grant["lease_ref"] = ""
    add("NC-14", "GRANT_LEASE_OR_FENCE_MISSING" in g.validate_execution_grant(grant, intent, NOW), g.validate_execution_grant(grant, intent, NOW))
    # 15
    intent, grant = base_intent_grant(); grant["issuer"] = grant["subject"]
    add("NC-15", "GRANT_SELF_ISSUED" in g.validate_execution_grant(grant, intent, NOW), g.validate_execution_grant(grant, intent, NOW))
    # 16
    r = base_applied(); r["observed_digest"] = "0" * 64
    add("NC-16", "EFFECT_DIGEST_MISMATCH" in g.validate_effect_receipt(r, NOW), g.validate_effect_receipt(r, NOW))
    # 17
    r = copy.deepcopy(EX["effect-receipt.json"]); r["reconcile_evidence_ref"] = None
    add("NC-17", "EFFECT_UNKNOWN_NEEDS_RECONCILE_EVIDENCE" in g.validate_effect_receipt(r, NOW), g.validate_effect_receipt(r, NOW))
    # 18
    r = copy.deepcopy(EX["effect-receipt.json"]); r["observed_outcome"] = "NOT_APPLIED"; r["disposition"] = "ONE_RETRY_ALLOWED"; r["attempt"] = 0
    add("NC-18", not g.validate_example(SCHEMA, r)["ok"] or bool(g.validate_effect_receipt(r, NOW)), g.validate_example(SCHEMA, r)["errors"] + g.validate_effect_receipt(r, NOW))
    # 19
    gt = base_gate(); gt["reviewer_context_id"] = gt["maker_context_id"]
    add("NC-19", "REVIEW_SELF_REVIEW" in g.validate_gate_receipt(gt, ["case:pos", "case:neg"], NOW), g.validate_gate_receipt(gt, ["case:pos", "case:neg"], NOW))
    # 20
    gt = base_gate(); gt["issuer_authority"] = "TQAEP"
    add("NC-20", "LEGACY_OR_UNKNOWN_ISSUER_AUTHORITY" in g.validate_gate_receipt(gt, ["case:pos", "case:neg"], NOW), g.validate_gate_receipt(gt, ["case:pos", "case:neg"], NOW))
    # 21
    gt = base_gate(); gt.pop("issued_at")
    add("NC-21", "GATE_ISSUED_AT_INVALID" in g.validate_gate_receipt(gt, ["case:pos", "case:neg"], NOW), g.validate_gate_receipt(gt, ["case:pos", "case:neg"], NOW))
    # 22
    qual = {"schema_version": 3, "kind": "QualificationReceipt", "subject_digest": "a" * 64, "scope": "local", "scope_digest": "d" * 64, "author_principal": "maker", "issuer_principal": "reviewer", "issuer_authority": "AES_IAG", "review_profile": "FSAR", "reviewer_context_id": "rev-ctx", "maker_context_id": "maker-ctx", "reviewer_authority": "READ_ONLY_NO_REPAIR_NO_TERMINAL", "checker_version": "1", "signature_ref": "SEAL", "verdict": "QUALIFIED", "expected_cases_manifest_ref": "cases.json", "exact_cases": ["case:pos", "case:neg"], "skipped_cases": [], "aes_verify_accept_ref": "VERIFY-ACCEPT-001", "pa_assure_ref": "FAKE-PA", "issued_at": "2026-12-25T00:00:00Z", "expires_at": "2026-12-26T00:00:00Z"}
    add("NC-22", any("UNRESOLVED" in x for x in g.validate_qualification(qual, ["case:pos", "case:neg"], NOW, receipts={"VERIFY-ACCEPT-001": True, "PA-ASSURE-001": True})), g.validate_qualification(qual, ["case:pos", "case:neg"], NOW, receipts={"VERIFY-ACCEPT-001": True, "PA-ASSURE-001": True}))
    # 23-25
    ce = {k: True for k in ("BaselineVerified", "ContractConformant", "NativeEffectVerified", "IndependentAcceptance", "RegressionPassed", "RollbackAvailable")}
    recs = {f"RCPT-{i}": True for i in range(6)}
    rel = base_release(); rel["required_gates"].pop()
    add("NC-23", g.evaluate_release(rel, receipts=recs, no_blocking_cr=True, no_stale=True, conjunct_evidence=ce)["status"] == "FAIL_CLOSED", g.evaluate_release(rel, receipts=recs, no_blocking_cr=True, no_stale=True, conjunct_evidence=ce)["failed"])
    rel = base_release(); rel["owner_ack"]["confirmed"] = False
    add("NC-24", g.evaluate_release(rel, receipts=recs, no_blocking_cr=True, no_stale=True, conjunct_evidence=ce)["status"] == "FAIL_CLOSED", g.evaluate_release(rel, receipts=recs, no_blocking_cr=True, no_stale=True, conjunct_evidence=ce)["failed"])
    rel = base_release(); rel.pop("release_scope"); rel.pop("decided_at")
    add("NC-25", g.evaluate_release(rel, receipts=recs, no_blocking_cr=True, no_stale=True, conjunct_evidence=ce)["status"] == "FAIL_CLOSED", g.evaluate_release(rel, receipts=recs, no_blocking_cr=True, no_stale=True, conjunct_evidence=ce)["failed"])
    # 26-27
    regs = {"SNAP", "PIN", "DM", "IR", "RR", "ROLL", "EL", "HIST"}
    lk = base_lkg(); lk["restore_readback_digest"] = "f" * 64
    add("NC-26", "LKG_DIGEST_MISMATCH" in g.validate_lkg(lk, receipt_registry=regs), g.validate_lkg(lk, receipt_registry=regs))
    lk = base_lkg(); lk["restore_tested"] = False
    add("NC-27", "LKG_RESTORE_NOT_TESTED" in g.validate_lkg(lk, receipt_registry=regs), g.validate_lkg(lk, receipt_registry=regs))
    # 28-29
    r = copy.deepcopy(EX["effect-receipt.json"]); r["observed_outcome"] = "NOT_APPLIED"; r["disposition"] = "ACCEPTED"; r["reconcile_evidence_ref"] = None
    add("NC-28", bool(g.validate_effect_receipt(r, NOW)), g.validate_effect_receipt(r, NOW))
    r = copy.deepcopy(EX["effect-receipt.json"]); r.update({"observed_outcome": "APPLIED", "disposition": "ACCEPTED", "readback_digest": "a" * 64, "observed_digest": "a" * 64, "provider_receipt_ref": None, "readback_ref": None, "readback_observed_at": None})
    add("NC-29", bool(g.validate_effect_receipt(r, NOW)), g.validate_effect_receipt(r, NOW))
    # 30-31
    ledger = g.RegistryLedger(); k1 = copy.deepcopy(EX["kaf-record-knowledge.json"]); ledger.append(k1); k1b = copy.deepcopy(k1); k1b["content_digest"] = "f" * 64
    add("NC-30", ledger.append(k1b)["status"] == "QUARANTINE", ledger.append(k1b))
    ledger = g.RegistryLedger(); k1 = copy.deepcopy(EX["kaf-record-knowledge.json"]); ledger.append(k1); k3 = copy.deepcopy(k1); k3["revision"] = 3; k3["content_digest"] = "c" * 64
    add("NC-31", ledger.append(k3)["status"] == "REJECTED", ledger.append(k3))
    # 32
    k = copy.deepcopy(EX["kaf-record-knowledge.json"]); k["state"] = "SUPPORT_ONLY"
    add("NC-32", not g.validate_example(SCHEMA, k)["ok"], g.validate_example(SCHEMA, k)["errors"])
    # 33-35
    c = copy.deepcopy(EX["evidence-claim.json"]); c["axes"]["challenge"] = "UNRESOLVED"
    add("NC-33", bool(g.validate_evidence_claim(c)), g.validate_evidence_claim(c))
    c = copy.deepcopy(EX["evidence-claim.json"]); c["axes"]["provenance"] = "NOT_PERFORMED"
    add("NC-34", bool(g.validate_evidence_claim(c)), g.validate_evidence_claim(c))
    c = copy.deepcopy(EX["evidence-claim.json"]); c["axes"]["independence"] = "CONFLICTED"; c["axes"]["semantic_alignment"] = "MISMATCH"
    add("NC-35", bool(g.validate_evidence_claim(c)), g.validate_evidence_claim(c))
    # 36-37
    cp = copy.deepcopy(EX["compile-stage-d7.json"]); cp["stage"] = "D0"
    add("NC-36", bool(g.validate_compile_record(cp)), g.validate_compile_record(cp))
    cp = copy.deepcopy(EX["compile-stage-d7.json"]); cp["bridge_ref"] = None
    add("NC-37", bool(g.validate_compile_record(cp)), g.validate_compile_record(cp))
    # 38-39
    nav = copy.deepcopy(EX["navigator-decision.json"]); nav["decision"] = "EXTEND"; nav["selected_assets"] = []; nav["gap_ref"] = None; nav["negative_evidence_refs"] = []
    add("NC-38", bool(g.validate_navigator(nav, {})), g.validate_navigator(nav, {}))
    nav = copy.deepcopy(EX["navigator-decision.json"]); nav["decision"] = "REUSE"; nav["selected_assets"] = ["FAKE-ASSET"]
    add("NC-39", bool(g.validate_navigator(nav, {"KAF-A-001": {"state": "QUALIFIED", "current": True, "scope": "scope://x"}})), g.validate_navigator(nav, {"KAF-A-001": {"state": "QUALIFIED", "current": True, "scope": "scope://x"}}))
    # 40
    afc = copy.deepcopy(EX["afc-candidate.json"])
    add("NC-40", any("AFC_REF_UNRESOLVED" in x for x in g.validate_afc_candidate(afc, {"KAF-A-001": True})), g.validate_afc_candidate(afc, {"KAF-A-001": True}))
    # 41
    m = copy.deepcopy(EX["maturity-claim.json"]); m["allowed_claim"] = "FORMALLY QUALIFIED PRODUCTION RELEASE"
    add("NC-41", not g.validate_example(SCHEMA, m)["ok"], g.validate_example(SCHEMA, m)["errors"])
    # 42
    nav = copy.deepcopy(EX["navigator-decision.json"]); nav["decision"] = "AUTO_BUILD"
    add("NC-42", not g.validate_example(SCHEMA, nav)["ok"], g.validate_example(SCHEMA, nav)["errors"])
    # 43
    wp1 = copy.deepcopy(EX["work-package.json"]); wp2 = copy.deepcopy(wp1); wp2["wp_id"] = "KAF-W01"
    add("NC-43", "WP_WRITE_SCOPE_OVERLAP:control" in g.validate_work_package_disjoint([wp1, wp2]), g.validate_work_package_disjoint([wp1, wp2]))
    # 44
    add("NC-44", bool(g.validate_json_schema_subset({"allOf": [{"type": "string"}, {"const": "x"}]}, 1)), g.validate_json_schema_subset({"allOf": [{"type": "string"}, {"const": "x"}]}, 1))
    # 45
    required_sources = [
        "source/SUNF-VNMCE V2.0-HMGF_討論.md", "source/E12-CRE V2.0 x E12-KAF_討論.md",
        "source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md",
        "source/12-EDD_12經統一工程解碼字典_藍圖.md",
        "source/《道德經》第一思想領域：道的本體論_SWNF工程解密轉譯.md",
        "source/HQMCF-QFC V7.0-MCF_藍圖.md",
        "AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md",
    ]
    actual = [x for x in required_sources if "SUNF-VNMCE" not in x]
    add("NC-45", any("REQUIRED_SOURCE_MISSING" in x for x in g.validate_required_source_set(actual)), g.validate_required_source_set(actual))
    # 46
    prof = json.loads((ROOT / "deliverables/remediation/profile-gate-status-register.json").read_text(encoding="utf-8"))
    prof["profiles"]["HY-LTK"]["status"] = "PASS"; prof["profiles"]["HY-LTK"]["qualified"] = True
    add("NC-46", bool(g.validate_profile_status_register(prof)), g.validate_profile_status_register(prof))
    # 47
    add("NC-47", bool(g.scan_claim_ceiling("A0–A4 NOT_RUN，但本系統改善 30%", arms_not_run=True)), g.scan_claim_ceiling("A0–A4 NOT_RUN，但本系統改善 30%", arms_not_run=True))

    out = {
        "schema_version": 1,
        "kind": "REDTEAM_NEGATIVE_CASES_REMEDIATED_RUNNER",
        "claim_scope": "TEST_ENV_ONLY",
        "total": len(results),
        "caught": sum(1 for r in results if r["caught"]),
        "missed": [r["case_id"] for r in results if not r["caught"]],
        "results": results,
    }
    (ROOT / "assurance" / "redteam-negative-runner.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    o = run_all()
    print(json.dumps({"total": o["total"], "caught": o["caught"], "missed": o["missed"]}, ensure_ascii=False))
    raise SystemExit(0 if o["caught"] == 47 else 1)
