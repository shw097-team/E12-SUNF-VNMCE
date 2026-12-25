from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

import global_audit_gate as g

ROOT = Path(__file__).resolve().parents[1]
NOW = "2026-12-25T12:00:00Z"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


SCHEMA = load_json(ROOT / "deliverables" / "contracts" / "e12-cre-kaf-integration-contract-v2.schema.json")
EXAMPLES = {
    p.name: load_json(p)
    for p in sorted((ROOT / "deliverables" / "contracts" / "examples-v2").glob("*.json"))
}


def example(name: str) -> dict:
    return copy.deepcopy(EXAMPLES[name])


def applied_receipt() -> dict:
    r = example("effect-receipt.json")
    r.update(
        {
            "observed_outcome": "APPLIED",
            "disposition": "ACCEPTED",
            "provider_receipt_ref": "PROVIDER-RCPT-001",
            "readback_ref": "READBACK-001",
            "observed_digest": "a" * 64,
            "readback_digest": "a" * 64,
            "readback_observed_at": "2026-12-25T11:00:00Z",
            "reconcile_evidence_ref": "EVIDENCE-001",
            "reconciled_at": "2026-12-25T11:01:00Z",
        }
    )
    return r


def not_applied_receipt(attempt: int = 1, disposition: str = "ONE_RETRY_ALLOWED") -> dict:
    r = example("effect-receipt.json")
    r.update(
        {
            "observed_outcome": "NOT_APPLIED",
            "disposition": disposition,
            "attempt": attempt,
            "reconcile_evidence_ref": "EVIDENCE-NA-001",
            "reconciled_at": "2026-12-25T11:00:00Z",
            "provider_receipt_ref": None,
            "readback_ref": None,
            "readback_digest": None,
            "readback_observed_at": None,
            "observed_digest": None,
        }
    )
    return r


def runtime_grant() -> dict:
    gnt = example("execution-grant.json")
    gnt.update(
        {
            "scope_class": "RUNTIME_EFFECT",
            "verify_grant_receipt_ref": "VERIFY-GRANT-001",
            "valid_until": "2026-12-26T00:00:00Z",
            "issued_at": "2026-12-25T00:00:00Z",
            "payload_digest": "d" * 64,
            "scope_digest": "e" * 64,
            "idempotency_key": "IDEM-DEMO-001",
        }
    )
    return gnt


def gate_receipt() -> dict:
    return {
        "schema_version": 3,
        "kind": "GateReceipt",
        "gate_id": "GATE-DEMO-001",
        "review_profile": "FSAR",
        "subject_digest": "a" * 64,
        "plan_digest": "b" * 64,
        "oracle_digest": "c" * 64,
        "scope": "local",
        "scope_digest": "d" * 64,
        "author_principal": "maker-1",
        "reviewer_context_id": "reviewer-ctx-1",
        "maker_context_id": "maker-ctx-1",
        "issuer_principal": "reviewer-1",
        "issuer_authority": "AES_IAG",
        "reviewer_authority": "READ_ONLY_NO_REPAIR_NO_TERMINAL",
        "checker_version": "global-audit-gate/1",
        "signature_ref": "DIGEST_SEAL_LOCAL_ONLY",
        "status": "PASS",
        "exact_cases": ["case:pos", "case:neg"],
        "expected_cases_manifest_ref": "cases.json",
        "skipped_cases": [],
        "blocking_findings": [],
        "issued_at": "2026-12-25T00:00:00Z",
        "expires_at": "2026-12-26T00:00:00Z",
    }


def qualification_receipt() -> dict:
    return {
        "schema_version": 3,
        "kind": "QualificationReceipt",
        "subject_digest": "a" * 64,
        "scope": "local",
        "scope_digest": "d" * 64,
        "author_principal": "maker-1",
        "issuer_principal": "reviewer-1",
        "issuer_authority": "AES_IAG",
        "review_profile": "FSAR",
        "reviewer_context_id": "reviewer-ctx-1",
        "maker_context_id": "maker-ctx-1",
        "reviewer_authority": "READ_ONLY_NO_REPAIR_NO_TERMINAL",
        "checker_version": "global-audit-gate/1",
        "signature_ref": "DIGEST_SEAL_LOCAL_ONLY",
        "verdict": "QUALIFIED",
        "expected_cases_manifest_ref": "cases.json",
        "exact_cases": ["case:pos", "case:neg"],
        "skipped_cases": [],
        "aes_verify_accept_ref": "VERIFY-ACCEPT-001",
        "pa_assure_ref": "PA-ASSURE-001",
        "issued_at": "2026-12-25T00:00:00Z",
        "expires_at": "2026-12-26T00:00:00Z",
    }


def release_decision() -> dict:
    gate_ids = [
        "AES-EXECUTION-GRANT", "AES-EFFECT-RECONCILE", "AES-FSAR-INDEPENDENT",
        "AES-VERIFY-ACCEPT-MISSION", "PA-ASS-SURE-EXACT-SET", "AES-LKG-ROLLBACK",
    ]
    return {
        "schema_version": 3,
        "kind": "ReleaseDecision",
        "subject_digest": "a" * 64,
        "scope_digest": "d" * 64,
        "gate_packet_digest": "e" * 64,
        "required_gates": [
            {"gate_id": gid, "passed": True, "receipt_ref": f"RCPT-{i}"}
            for i, gid in enumerate(gate_ids)
        ],
        "owner_ack": {
            "confirmed": True,
            "ack_ref": "OWNER-ACK-LOCAL-DEMO",
            "subject_digest": "a" * 64,
            "scope_digest": "d" * 64,
        },
        "local_only_marker": False,
        "release_scope": "local",
        "decided_at": "2026-12-25T12:00:00Z",
    }


def lkg_manifest() -> dict:
    h = "a" * 64
    return {
        "schema_version": 3,
        "kind": "LKGManifest",
        "lkg_id": "LKG-DEMO-001",
        "subject_digest": h,
        "scope_digest": h,
        "snapshot_ref": "SNAP-001",
        "manifest_digest": h,
        "version_pointer": "versions/lkg-demo",
        "aes_release_pin_ref": "release-pin.json",
        "aes_delivery_manifest_ref": "delivery-manifest.json",
        "install_readback_ref": "install-readback.json",
        "restore_tested": True,
        "restore_readback_ref": "restore-readback.json",
        "restore_readback_digest": h,
        "restore_observed_at": "2026-12-25T11:00:00Z",
        "rollback_receipt_ref": "rollback-receipt.json",
        "effect_ledger_ref": "effect-ledger.json",
        "preserved_history_ref": "history.json",
        "status": "LKG",
        "verified_at": "2026-12-25T11:05:00Z",
    }


def afc_registry() -> dict:
    return {
        "KAF-A-001": {"record_id": "KAF-A-001", "asset_type": "algorithm", "profile": "E12-11+1", "revision": 1, "content_digest": "a" * 64, "authority_granted": False},
        "KAF-F-001": {"record_id": "KAF-F-001", "asset_type": "function", "profile": "E12-11+1", "revision": 1, "content_digest": "b" * 64, "authority_granted": False},
        "KAF-C-001": {"record_id": "KAF-C-001", "asset_type": "code", "profile": "E12-11+1", "revision": 1, "content_digest": "c" * 64, "authority_granted": False},
        "SP-001": {"kind": "SourceSpan", "span_id": "SP-001"},
    }


class SchemaAndExampleTests(unittest.TestCase):
    def test_schema_has_18_defs_and_18_valid_examples(self):
        self.assertEqual(len(SCHEMA["$defs"]), 18)
        self.assertEqual(len(EXAMPLES), 18)
        for name, obj in EXAMPLES.items():
            with self.subTest(name=name):
                r = g.validate_example(SCHEMA, obj)
                self.assertTrue(r["ok"], r["errors"])

    def test_schema_validator_supports_allof_anyof_not(self):
        self.assertEqual(g.validate_json_schema_subset({"allOf": [{"type": "string"}, {"const": "x"}]}, "x"), [])
        self.assertTrue(g.validate_json_schema_subset({"allOf": [{"type": "string"}, {"const": "x"}]}, 1))
        self.assertEqual(g.validate_json_schema_subset({"anyOf": [{"type": "string"}, {"type": "null"}]}, None), [])
        self.assertTrue(g.validate_json_schema_subset({"not": {"type": "string"}}, "x"))
        self.assertTrue(g.validate_json_schema_subset({"unknownKeyword": 1}, "x"))

    def test_kaf_missing_envelope_fields_rejected(self):
        for field in ("claim_scope", "access_scope", "rights_ref", "valid_from", "valid_to", "observation_time", "recorded_at", "created_by", "reviewer_receipt_refs", "revoke_ref", "disposition"):
            rec = example("kaf-record-knowledge.json")
            rec.pop(field)
            r = g.validate_example(SCHEMA, rec)
            self.assertFalse(r["ok"], field)

    def test_kaf_invalid_state_support_only_rejected_disposition_ok(self):
        rec = example("kaf-record-knowledge.json")
        rec["state"] = "SUPPORT_ONLY"
        self.assertFalse(g.validate_example(SCHEMA, rec)["ok"])
        rec = example("kaf-record-knowledge.json")
        rec["disposition"] = "SUPPORT_ONLY"
        self.assertTrue(g.validate_example(SCHEMA, rec)["ok"])

    def test_kaf_private_source_scope_conflict(self):
        rec = example("kaf-record-knowledge.json")
        rec["source_refs"] = ["HY-WS:private/corpus.json"]
        rec["access_scope"] = "RESTRICTED_INTERNAL"
        self.assertIn("KAF_PRIVATE_SOURCE_ACCESS_MISMATCH", g.validate_kaf_record(rec))
        rec["access_scope"] = "PRIVATE_ISOLATED"
        rec["disposition"] = "PRIVATE_ISOLATED"
        self.assertEqual(g.validate_kaf_record(rec), [])

    def test_handoff_v2_requires_sunf_v3_fields_and_rejects_legacy(self):
        base = example("handoff-envelope.json")
        self.assertEqual(g.validate_example(SCHEMA, base)["errors"], [])
        for field in ("aes_manifest_ref", "subject_digest", "scope_digest", "contract_versions", "requested_authority", "issued_at", "expires_at"):
            h = copy.deepcopy(base)
            h.pop(field)
            self.assertFalse(g.validate_example(SCHEMA, h)["ok"], field)
        h = copy.deepcopy(base)
        h["from_domain"] = "ONE_ECP"
        self.assertIn("HANDOFF_DOMAIN_INVALID", g.validate_handoff(h, set(g.SUNF16)))
        h = copy.deepcopy(base)
        h["authority_granted"] = True
        self.assertIn("HANDOFF_CANNOT_GRANT_AUTHORITY", g.validate_handoff(h, set(g.SUNF16)))
        h = copy.deepcopy(base)
        h["expires_at"] = "2027-99-99T99:99:99Z"
        self.assertIn("HANDOFF_TIME_INVALID", g.validate_handoff(h, set(g.SUNF16)))
        h = copy.deepcopy(base)
        h["expires_at"] = "2026-12-25T00:30:00Z"
        self.assertIn("HANDOFF_EXPIRED_OR_BAD_TIME", g.validate_handoff(h, set(g.SUNF16), NOW))
        self.assertIn("UNKNOWN_AES_MANIFEST", g.validate_handoff(base, set(g.SUNF16), NOW, {"OTHER"}))
        h = copy.deepcopy(base)
        h["mapped_types"] = ["CellProfile", "CellProfile"]
        self.assertIn("HANDOFF_MAPPED_TYPES_DUPLICATE", g.validate_handoff(h, set(g.SUNF16), NOW))

    def test_handoff_rejects_embedded_grant_by_schema(self):
        h = example("handoff-envelope.json")
        h["grant_ref"] = "GRANT-X"
        self.assertFalse(g.validate_example(SCHEMA, h)["ok"])

    def test_effect_receipt_hard_rules(self):
        self.assertEqual(g.validate_effect_receipt(example("effect-receipt.json"), NOW), [])
        r = applied_receipt()
        self.assertEqual(g.validate_effect_receipt(r, NOW), [])
        for field in ("provider_receipt_ref", "readback_ref", "readback_observed_at"):
            bad = copy.deepcopy(r)
            bad[field] = None
            self.assertTrue(g.validate_effect_receipt(bad, NOW), field)
        bad = copy.deepcopy(r)
        bad["observed_digest"] = "0" * 64
        self.assertIn("EFFECT_DIGEST_MISMATCH", g.validate_effect_receipt(bad, NOW))
        na = not_applied_receipt(1, "ONE_RETRY_ALLOWED")
        self.assertEqual(g.validate_effect_receipt(na, NOW), [])
        bad = copy.deepcopy(na)
        bad["disposition"] = "ACCEPTED"
        self.assertTrue(g.validate_effect_receipt(bad, NOW))
        bad = copy.deepcopy(na)
        bad["reconcile_evidence_ref"] = None
        self.assertIn("EFFECT_NOT_APPLIED_NEEDS_EVIDENCE", g.validate_effect_receipt(bad, NOW))
        self.assertEqual(g.validate_effect_receipt(not_applied_receipt(2, "SAFE_HOLD"), NOW), [])
        self.assertTrue(g.validate_effect_receipt(not_applied_receipt(2, "ONE_RETRY_ALLOWED"), NOW))

    def test_effect_ledger_idempotency_without_caller_prior(self):
        ledger = g.EffectLedger()
        unknown = example("effect-receipt.json")
        self.assertEqual(ledger.record_receipt(unknown, NOW)["status"], "SAFE_HOLD")
        conflict = applied_receipt()
        conflict["idempotency_key"] = unknown["idempotency_key"]
        conflict["payload_digest"] = "f" * 64
        self.assertEqual(ledger.record_receipt(conflict, NOW)["status"], "QUARANTINE")
        reconciled = applied_receipt()
        reconciled["idempotency_key"] = unknown["idempotency_key"]
        self.assertEqual(ledger.record_receipt(reconciled, NOW)["status"], "RECONCILED_APPLIED_VERIFIED")
        self.assertEqual(ledger.record_receipt(reconciled, NOW)["status"], "IDEMPOTENT_NOOP")
        na_ledger = g.EffectLedger()
        na1 = not_applied_receipt(1, "ONE_RETRY_ALLOWED")
        self.assertEqual(na_ledger.record_receipt(na1, NOW)["status"], "RETRY_ALLOWED_ONCE")
        self.assertEqual(na_ledger.record_receipt(not_applied_receipt(2, "SAFE_HOLD"), NOW)["status"], "SAFE_HOLD")

    def test_execution_grant_and_effect_admission_hard_and(self):
        intent = example("effect-intent.json")
        grant = runtime_grant()
        policy = {k: True for k in ("activation_active", "plan_current", "ticket_issued", "freshness_valid", "resource_available", "invariant_valid", "domain_adapter_recognized")}
        self.assertEqual(g.admit_effect(intent, grant, policy, NOW)["decision"], "ALLOW")
        bad = copy.deepcopy(intent)
        bad["scope"]["may_effect"] = False
        self.assertEqual(g.admit_effect(bad, grant, policy, NOW)["decision"], "DENY")
        bad_grant = copy.deepcopy(grant)
        bad_grant["parallel_authority"] = True
        self.assertIn("GRANT_PARALLEL_AUTHORITY_FORBIDDEN", g.validate_execution_grant(bad_grant, intent, NOW))
        bad_grant = copy.deepcopy(grant)
        bad_grant["scope_class"] = "ENGINEERING_BUILD"
        self.assertIn("ENGINEERING_GRANT_CANNOT_EFFECT_RUNTIME", g.admit_effect(intent, bad_grant, policy, NOW)["failed"])
        bad_grant = copy.deepcopy(grant)
        bad_grant["lease_ref"] = ""
        self.assertIn("GRANT_LEASE_OR_FENCE_MISSING", g.validate_execution_grant(bad_grant, intent, NOW))
        bad_grant = copy.deepcopy(grant)
        bad_grant["issuer"] = bad_grant["subject"]
        self.assertIn("GRANT_SELF_ISSUED", g.validate_execution_grant(bad_grant, intent, NOW))
        bad_grant = copy.deepcopy(grant)
        bad_grant["verify_grant_receipt_ref"] = None
        self.assertIn("RUNTIME_EFFECT_GRANT_NEEDS_VERIFY_GRANT_RECEIPT", g.validate_execution_grant(bad_grant, intent, NOW))
        bad_policy = dict(policy)
        bad_policy["invariant_valid"] = 1
        self.assertEqual(g.admit_effect(intent, grant, bad_policy, NOW)["decision"], "DENY")

    def test_evidence_axes_hard_gate(self):
        clm = example("evidence-claim.json")
        self.assertEqual(g.validate_evidence_claim(clm), [])
        bad = copy.deepcopy(clm)
        bad["axes"]["challenge"] = "UNRESOLVED"
        self.assertIn("CLAIM_SUPPORTED_CHALLENGE_NOT_RESISTED", g.validate_evidence_claim(bad))
        bad = copy.deepcopy(clm)
        bad["axes"]["provenance"] = "NOT_PERFORMED"
        self.assertIn("CLAIM_SUPPORTED_NEEDS_VERIFIED_PROVENANCE", g.validate_evidence_claim(bad))
        bad = copy.deepcopy(clm)
        bad["axes"]["semantic_alignment"] = "MISMATCH"
        self.assertIn("CLAIM_SUPPORTED_NEEDS_SEMANTIC_VERIFIED", g.validate_evidence_claim(bad))
        bad = copy.deepcopy(clm)
        bad["axes"]["independence"] = "CONFLICTED"
        self.assertIn("CLAIM_SUPPORTED_INDEPENDENCE_INVALID", g.validate_evidence_claim(bad))

    def test_compile_ir4_and_navigator_and_afc(self):
        comp = example("compile-stage-d7.json")
        self.assertEqual(g.validate_compile_record(comp), [])
        bad = copy.deepcopy(comp)
        bad["stage"] = "D0"
        self.assertIn("CTFE_STAGE_IR_INCOHERENT", g.validate_compile_record(bad))
        bad = copy.deepcopy(comp)
        bad["cp_ref"] = None
        self.assertIn("CTFE_IR4_INSUFFICIENT_BRIDGE", g.validate_compile_record(bad))
        nav = example("navigator-decision.json")
        nav_reg = {"KAF-A-001": {"state": "QUALIFIED", "current": True, "scope": "scope://e12-kaf/read-only"}}
        self.assertEqual(g.validate_navigator(nav, nav_reg), [])
        bad = copy.deepcopy(nav)
        bad["decision"] = "EXTEND"
        bad["selected_assets"] = []
        self.assertIn("NAV_EXTEND_NEEDS_GAP_REF", g.validate_navigator(bad, nav_reg))
        bad = copy.deepcopy(nav)
        bad["decision"] = "COMPOSE"
        bad["constraint_ref"] = None
        self.assertIn("NAV_COMPOSE_NEEDS_CONSTRAINT_REF", g.validate_navigator(bad, nav_reg))
        afc = example("afc-candidate.json")
        afc_reg = afc_registry()
        self.assertEqual(g.validate_afc_candidate(afc, afc_reg), [])
        algo_only = copy.deepcopy(afc)
        algo_only.update({"candidate_stage": "D5", "function_refs": [], "code_refs": []})
        self.assertEqual(g.validate_afc_candidate(algo_only, afc_reg), [])
        bad = copy.deepcopy(afc)
        bad["code_refs"] = []
        self.assertIn("AFC_D7_NEEDS_TRIPLE", g.validate_afc_candidate(bad, afc_reg))

    def test_maturity_claim_overclaim_rejected(self):
        m = example("maturity-claim.json")
        self.assertEqual(g.validate_maturity(m), [])
        bad = copy.deepcopy(m)
        bad["allowed_claim"] = "FORMALLY QUALIFIED PRODUCTION RELEASE"
        self.assertFalse(g.validate_example(SCHEMA, bad)["ok"])
        bad2 = copy.deepcopy(m)
        bad2["formally_qualified"] = True
        self.assertIn("MATURITY_OVERCLAIM:formally_qualified", g.validate_maturity(bad2))

    def test_registry_ledger_collision_revision_and_stale_closure(self):
        ledger = g.RegistryLedger()
        r1 = example("kaf-record-knowledge.json")
        self.assertEqual(ledger.append(r1)["status"], "APPENDED")
        self.assertEqual(ledger.append(copy.deepcopy(r1))["status"], "IDEMPOTENT_NOOP")
        r1b = copy.deepcopy(r1)
        r1b["content_digest"] = "f" * 64
        self.assertEqual(ledger.append(r1b)["status"], "QUARANTINE")
        r3 = copy.deepcopy(r1)
        r3["revision"] = 3
        r3["parent_digest"] = r1["content_digest"]
        r3["content_digest"] = "c" * 64
        self.assertIn("KAF_REVISION_GAP", ledger.append(r3)["errors"])
        r2 = copy.deepcopy(r1)
        r2["revision"] = 2
        r2["parent_digest"] = r1["content_digest"]
        r2["content_digest"] = "c" * 64
        r2["typed_edges"] = []
        self.assertEqual(ledger.append(r2)["status"], "APPENDED")
        r1b_again = copy.deepcopy(r1)
        r1b_again["revision"] = 1
        r1b_again["content_digest"] = "d" * 64
        self.assertEqual(ledger.append(r1b_again)["status"], "QUARANTINE")
        downstream = copy.deepcopy(example("kaf-record-knowledge.json"))
        downstream["record_id"] = "KAF-K-002"
        downstream["source_refs"] = ["KAF-K-001"]
        downstream["typed_edges"] = [
            {
                "schema_version": 2,
                "kind": "TypedEdge",
                "edge_id": "EDGE-002",
                "edge_type": "DEPENDS_ON",
                "from_id": "KAF-K-002",
                "from_revision": 1,
                "from_digest": downstream["content_digest"],
                "to_id": "KAF-K-001",
                "to_revision": 1,
                "to_digest": r1["content_digest"],
                "scope": "candidate-research-only",
                "required": True,
                "created_at": "2026-12-25T00:00:00Z",
            }
        ]
        self.assertEqual(ledger.append(downstream)["status"], "APPENDED")
        self.assertEqual(ledger.stale_closure("KAF-K-001"), ["KAF-K-001", "KAF-K-002"])

    def test_gate_qualification_release_and_lkg_hard_gates(self):
        gate = gate_receipt()
        self.assertEqual(g.validate_gate_receipt(gate, ["case:pos", "case:neg"], NOW), [])
        bad = copy.deepcopy(gate)
        bad["issuer_authority"] = "TQAEP"
        self.assertIn("LEGACY_OR_UNKNOWN_ISSUER_AUTHORITY", g.validate_gate_receipt(bad, ["case:pos", "case:neg"], NOW))
        bad = copy.deepcopy(gate)
        bad.pop("issued_at")
        self.assertIn("GATE_ISSUED_AT_INVALID", g.validate_gate_receipt(bad, ["case:pos", "case:neg"], NOW))
        qual = qualification_receipt()
        known = {"VERIFY-ACCEPT-001": True, "PA-ASSURE-001": True}
        self.assertEqual(g.validate_qualification(qual, ["case:pos", "case:neg"], NOW, receipts=known), [])
        bad = copy.deepcopy(qual)
        bad["pa_assure_ref"] = "FAKE-REF"
        self.assertIn("QUALIFICATION_REF_UNRESOLVED:pa_assure_ref", g.validate_qualification(bad, ["case:pos", "case:neg"], NOW, receipts=known))
        rel = release_decision()
        recs = {f"RCPT-{i}": True for i in range(6)}
        ce = {k: True for k in ("BaselineVerified", "ContractConformant", "NativeEffectVerified", "IndependentAcceptance", "RegressionPassed", "RollbackAvailable")}
        self.assertEqual(g.evaluate_release(rel, receipts=recs, no_blocking_cr=True, no_stale=True, conjunct_evidence=ce)["status"], "RELEASE_ELIGIBLE_CANDIDATE")
        self.assertEqual(g.evaluate_release(rel, receipts=recs, no_blocking_cr=False, no_stale=True, conjunct_evidence=ce)["status"], "FAIL_CLOSED")
        ce_bad = dict(ce)
        ce_bad["RegressionPassed"] = None
        self.assertEqual(g.evaluate_release(rel, receipts=recs, no_blocking_cr=True, no_stale=True, conjunct_evidence=ce_bad)["status"], "FAIL_CLOSED")
        lkg = lkg_manifest()
        lkg_registry = {"SNAP-001", "release-pin.json", "delivery-manifest.json", "install-readback.json", "restore-readback.json", "rollback-receipt.json", "effect-ledger.json", "history.json"}
        self.assertEqual(g.validate_lkg(lkg, receipt_registry=lkg_registry), [])
        self.assertIn("LKG_REF_REGISTRY_REQUIRED", g.validate_lkg(lkg))
        fake_ref = copy.deepcopy(lkg)
        fake_ref["restore_readback_ref"] = "FAKE-REF"
        self.assertIn("LKG_REF_UNRESOLVED:restore_readback_ref", g.validate_lkg(fake_ref, receipt_registry=lkg_registry))
        bad = copy.deepcopy(lkg)
        bad["restore_readback_digest"] = "f" * 64
        self.assertIn("LKG_DIGEST_MISMATCH", g.validate_lkg(bad, receipt_registry=lkg_registry))
        ledger = g.EffectLedger()
        ledger.record_receipt(example("effect-receipt.json"), NOW)
        self.assertIn("LKG_UNKNOWN_EFFECT_UNRECONCILED", g.validate_lkg(lkg, ledger, lkg_registry))
        rev = g.revoke_lkg(lkg, "owner revoke", ["HANDOFF-001"])
        self.assertEqual(rev["status"], "REVOKED")
        self.assertEqual(rev["downstream_stale"], ["HANDOFF-001"])
        self.assertEqual(g.evaluate_release(rel, receipts=recs, no_blocking_cr=True, no_stale=True, conjunct_evidence=ce, revoked_lkgs=["LKG-DEMO-001"])["status"], "FAIL_CLOSED")

    def test_authority_supersession_requires_hold_until_ratified(self):
        clause = {
            "clause_id": "ASC-001",
            "scope_class": "RUNTIME_EFFECT",
            "superseded_refs": ["CANONICAL:22", "source/SUNF...:14669"],
            "superseding_authority": "AES",
            "legacy_aliases": ["ONE ECP", "Native PEP", "ONE TQAEP"],
            "allowed_locations": ["APPENDIX_B", "ADAPTER", "HISTORY"],
            "ratifier": "OWNER",
            "effective_from": "HOLD",
            "status": "CANDIDATE_OWNER_HOLD",
            "declared_effect": "CANDIDATE_PROJECTION_ONLY",
            "parallel_authority_allowed": False,
            "single_writer_required": True,
            "fail_closed_code": "AUTHORITY_UNRATIFIED_HOLD",
        }
        self.assertEqual(g.validate_authority_supersession(clause), [])
        bad = copy.deepcopy(clause)
        bad["declared_effect"] = "REPLACES_UPPER_SOURCE"
        self.assertIn("UNRATIFIED_AUTHORITY_OVERRIDE", g.validate_authority_supersession(bad))

    def test_work_package_disjoint_and_requirement_traceability(self):
        wp1 = example("work-package.json")
        wp2 = copy.deepcopy(wp1)
        wp2["wp_id"] = "KAF-W01"
        wp2["write_scope"] = ["research/"]
        self.assertEqual(g.validate_work_package_disjoint([wp1, wp2]), [])
        wp2["write_scope"] = ["control/"]
        self.assertIn("WP_WRITE_SCOPE_OVERLAP:control", g.validate_work_package_disjoint([wp1, wp2]))
        req = example("requirement.json")
        trace = [{"req_id": "REQ-KAF-001", "goal_ids": ["G-KAF-01"], "work_package_ids": ["KAF-W00"], "acceptance_refs": ["AC-KAF-001"]}]
        self.assertEqual(g.validate_requirement_traceability([req], trace, {"G-KAF-01"}, {"KAF-W00"}, {"AC-KAF-001"}), [])
        bad_trace = [{"req_id": "REQ-KAF-001", "goal_ids": ["G-X"], "work_package_ids": ["KAF-W00"], "acceptance_refs": ["AC--KAF-001"]}]
        self.assertTrue(g.validate_requirement_traceability([req], bad_trace, {"G-KAF-01"}, {"KAF-W00"}, {"AC-KAF-001"}))

    def test_authority_stack_and_legacy_alias(self):
        docs = ["SUNF-VNMCE V2.0-HMGF_討論.md", "E12-CRE V2.0 x E12-KAF_討論.md", "12-EDD × HY-LTK × SUNF-VNMCE 全域工程整合藍圖.md", "12-EDD_12經統一工程解碼字典_藍圖.md", "道德經第一思想領域：道的本體論", "HQMCF-QFC V7.0-MCF_藍圖.md"]
        bindings = [{"schema_version": 2, "kind": "AuthorityBinding", "authority_id": f"AUTH-{i}", "rank": i, "document": d, "precedence_scope": "DOCUMENT_SUBORDINATION_ONLY"} for i, d in enumerate(docs, 1)]
        self.assertEqual(g.validate_authority_stack(bindings), [])
        swapped = copy.deepcopy(bindings); swapped[0]["rank"], swapped[1]["rank"] = 2, 1
        self.assertTrue(g.validate_authority_stack(swapped))
        reversed_scope = copy.deepcopy(bindings)
        for b in reversed_scope: b["precedence_scope"] = "REVERSED"
        self.assertIn("AUTHORITY_PRECEDENCE_SCOPE_INVALID", g.validate_authority_stack(reversed_scope))
        alias = {"schema_version": 2, "kind": "LegacyAliasBinding", "legacy_term": "ECP", "native_terms": ["AES-EAG"], "canonical_owner": "AES", "allowed_location": "APPENDIX_B", "primary_architecture_allowed": False, "parallel_authority_allowed": False, "evidence_refs": ["A0"]}
        self.assertEqual(g.validate_legacy_alias(alias), [])
        bad = copy.deepcopy(alias); bad["primary_architecture_allowed"] = True
        self.assertIn("LEGACY_PRIMARY_ARCHITECTURE_FORBIDDEN", g.validate_legacy_alias(bad))
        bad = copy.deepcopy(alias); bad["parallel_authority_allowed"] = True
        self.assertIn("LEGACY_PARALLEL_AUTHORITY_FORBIDDEN", g.validate_legacy_alias(bad))

    def test_afc_asset_key_and_ref_resolution(self):
        afc = example("afc-candidate.json")
        registry = afc_registry()
        self.assertEqual(g.validate_afc_candidate(afc, registry), [])
        self.assertIn("AFC_ASSET_REGISTRY_REQUIRED", g.validate_afc_candidate(afc))
        dummy = copy.deepcopy(afc); dummy["algorithm_ref"] = "DUMMY-REF"
        self.assertTrue(any(x.startswith("AFC_REF_UNRESOLVED:") for x in g.validate_afc_candidate(dummy, registry)))
        bad = copy.deepcopy(afc); bad["asset_key"] = "garbage"
        self.assertIn("AFC_ASSET_KEY_MISMATCH", g.validate_afc_candidate(bad, registry))
        bad = copy.deepcopy(afc); bad["content_digest"] = "b" * 64
        self.assertIn("AFC_OWN_RECORD_REGISTRY_MISMATCH", g.validate_afc_candidate(bad, registry))
        self.assertIn("AFC_ASSET_KEY_MISMATCH", g.validate_afc_candidate(bad, registry))
        bad = copy.deepcopy(afc); bad["record_id"] = "KAF-Z-999"
        self.assertIn("AFC_RECORD_KIND_UNRESOLVED", g.validate_afc_candidate(bad, registry))
        bad = copy.deepcopy(afc); bad["function_refs"] = ["KAF-A-001"]
        self.assertIn("AFC_REF_KIND_MISMATCH:KAF-A-001", g.validate_afc_candidate(bad, registry))
        bool_registry = {x: True for x in ("KAF-A-001", "KAF-F-001", "KAF-C-001", "SP-001")}
        self.assertTrue(any(x.startswith("AFC_REGISTRY_RECORD_INVALID:") for x in g.validate_afc_candidate(afc, bool_registry)))

    def test_navigator_asset_registry_and_extend(self):
        registry = {"KAF-A-001": {"state": "QUALIFIED", "current": True, "scope": "scope://e12-kaf/read-only"}}
        nav = example("navigator-decision.json")
        self.assertEqual(g.validate_navigator(nav, registry), [])
        self.assertIn("NAV_ASSET_REGISTRY_REQUIRED", g.validate_navigator(nav))
        fake = copy.deepcopy(nav); fake["selected_assets"] = ["FAKE-ASSET"]
        self.assertTrue(any(x.startswith("NAV_ASSET_UNKNOWN:") for x in g.validate_navigator(fake, registry)))
        unqual = {"KAF-A-001": {"state": "CANDIDATE", "current": True, "scope": "scope://e12-kaf/read-only"}}
        self.assertTrue(any(x.startswith("NAV_ASSET_NOT_QUALIFIED:") for x in g.validate_navigator(nav, unqual)))
        ext = copy.deepcopy(nav); ext["decision"] = "EXTEND"; ext["selected_assets"] = []; ext["gap_ref"] = None; ext["negative_evidence_refs"] = []
        self.assertIn("NAV_EXTEND_NEEDS_GAP_REF", g.validate_navigator(ext, registry))

    def test_navigator_six_decisions_positive_and_negative(self):
        scope = "scope://e12-kaf/read-only"
        registry = {"KAF-A-001": {"state": "QUALIFIED", "current": True, "scope": scope}}
        base = example("navigator-decision.json")
        base.update({"adapter_version": "1.0.0-candidate", "adapter_scope": scope, "constraint_ref": "JOINT-CONSTRAINT-001", "gap_ref": "NAV-GAP-001", "negative_evidence_refs": ["NEG-001"], "evidence_refs": ["EV-001"], "selected_assets": ["KAF-A-001"], "reject_reason": None})
        positive = {
            "REUSE": {"decision": "REUSE", "selected_assets": ["KAF-A-001"]},
            "ADAPT": {"decision": "ADAPT", "selected_assets": ["KAF-A-001"], "adapter_version": "1.0.0-candidate", "adapter_scope": scope},
            "COMPOSE": {"decision": "COMPOSE", "selected_assets": ["KAF-A-001"], "constraint_ref": "JOINT-CONSTRAINT-001"},
            "EXTEND": {"decision": "EXTEND", "selected_assets": [], "gap_ref": "NAV-GAP-001", "negative_evidence_refs": ["NEG-001"]},
            "RESEARCH": {"decision": "RESEARCH", "selected_assets": [], "evidence_refs": ["EV-001"]},
            "REJECT": {"decision": "REJECT", "selected_assets": [], "reject_reason": "scope/rights or mapping invalid"},
        }
        for decision, changes in positive.items():
            rec = copy.deepcopy(base); rec.update(changes)
            with self.subTest(decision=decision, polarity="positive"):
                self.assertEqual(g.validate_navigator(rec, registry), [])
        negatives = {
            "REUSE": [{"selected_assets": ["FAKE"]}, {"selected_assets": []}],
            "ADAPT": [{"selected_assets": ["KAF-A-001"], "adapter_version": None}, {"selected_assets": ["KAF-A-001"], "adapter_scope": None}],
            "COMPOSE": [{"selected_assets": ["KAF-A-001"], "constraint_ref": None}],
            "EXTEND": [{"selected_assets": [], "gap_ref": None}, {"selected_assets": [], "negative_evidence_refs": []}],
            "RESEARCH": [{"selected_assets": ["KAF-A-001"]}, {"selected_assets": [], "evidence_refs": []}],
            "REJECT": [{"selected_assets": [], "reject_reason": None}],
        }
        for decision, mutations in negatives.items():
            for i, changes in enumerate(mutations):
                rec = copy.deepcopy(base); rec.update({"decision": decision}); rec.update(changes)
                with self.subTest(decision=decision, mutation=i):
                    self.assertTrue(g.validate_navigator(rec, registry))
        # qualification scope/current negative cases for REUSE
        for bad_registry in (
            {"KAF-A-001": {"state": "CANDIDATE", "current": True, "scope": scope}},
            {"KAF-A-001": {"state": "QUALIFIED", "current": False, "scope": scope}},
            {"KAF-A-001": {"state": "QUALIFIED", "current": True, "scope": "scope://wrong"}},
        ):
            rec = copy.deepcopy(base); rec.update({"decision": "REUSE", "selected_assets": ["KAF-A-001"]})
            self.assertTrue(g.validate_navigator(rec, bad_registry))

    def test_profile_register_source_required_and_claim_scan(self):
        prof = load_json(ROOT / "deliverables/remediation/profile-gate-status-register.json")
        self.assertEqual(g.validate_profile_status_register(prof), [])
        bad = copy.deepcopy(prof)
        bad["profiles"]["HY-LTK"]["status"] = "PASS"; bad["profiles"]["HY-LTK"]["qualified"] = True
        self.assertTrue(g.validate_profile_status_register(bad))
        req = ["source/SUNF-VNMCE V2.0-HMGF_討論.md", "source/E12-CRE V2.0 x E12-KAF_討論.md"]
        self.assertTrue(g.validate_required_source_set(req))
        self.assertIn("REJECT_REPORT_UNSUPPORTED_PERFORMANCE_CLAIM", g.scan_claim_ceiling("A0–A4 NOT_RUN，但本系統改善 30%"))
        self.assertEqual(g.scan_claim_ceiling("A0–A4 全部 NOT_RUN；無改善率宣稱。"), [])

    def test_all_47_redteam_mutations_detected(self):
        import redteam_negative_runner
        r = redteam_negative_runner.run_all()
        self.assertEqual(r["total"], 47)
        self.assertEqual(r["caught"], 47)
        self.assertEqual(r["missed"], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
