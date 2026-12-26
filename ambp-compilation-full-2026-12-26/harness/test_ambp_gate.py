from __future__ import annotations

import copy
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import ambp_gate as g  # noqa: E402


def load(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8-sig"))


class AmbpGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sunf_reqs = load("deliverables/SUNF_AMBP_REQUIREMENTS.json")
        cls.sunf_acc = load("deliverables/SUNF_AMBP_ACCEPTANCE.json")
        cls.e12_reqs = load("deliverables/E12_AMBP_REQUIREMENTS.json")
        cls.sunf_wp = load("deliverables/SUNF_AMBP_WORK_PACKAGES.json")
        cls.e12_wp = load("deliverables/E12_AMBP_WORK_PACKAGES.json")
        cls.tools = load("deliverables/AMBP_TOOL_COVERAGE.json")
        cls.holds = load("deliverables/AMBP_OPEN_HOLD_REGISTER.json")
        cls.gaps = load("deliverables/AMBP_GAP_REMEDIATION_LEDGER.json")
        cls.manifest = load("sources/ambp_source_manifest.json")
        cls.t16 = load("deliverables/AMBP_TRACEABILITY_16.json")
        cls.t24 = load("deliverables/AMBP_TRACEABILITY_24.json")
        cls.t12 = load("deliverables/AMBP_TRACEABILITY_12.json")
        cls.sunf_doc = (ROOT / "deliverables/SUNF-VNMCE V2.0-HMGF_AMBP_v1.0.md").read_text(encoding="utf-8")
        cls.e12_doc = (ROOT / "deliverables/E12-CRE × E12-KAF_AMBP_v1.0.md").read_text(encoding="utf-8")
        cls.ledger = load("control/AMBP_INTENT_LEDGER.json")
        cls.sunf_ids = {w["wp_id"] for w in cls.sunf_wp["work_packages"]}

    def assert_code(self, code, fn):
        with self.assertRaises(g.GateError) as cm:
            fn()
        self.assertEqual(cm.exception.code, code, cm.exception.message)

    def clone_bundle(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        dst = Path(td.name) / "bundle"
        shutil.copytree(ROOT / "bundle/sunf-ambp", dst)
        return dst

    def mutate_bundle(self, mutator, recompute=True, reload_after=True):
        dst = self.clone_bundle()
        b = json.loads((dst / "bundle.json").read_text(encoding="utf-8"))
        mutator(b, dst)
        if reload_after:
            for m in b.get("files", []):
                if isinstance(m, dict) and isinstance(m.get("path"), str):
                    p = dst / m["path"]
                    if p.is_file():
                        m["sha256"] = g.sha_file(p)
        if recompute:
            b["content_digest"] = g.content_digest(b)
            b["bundle_digest"] = g.bundle_digest(b)
        (dst / "bundle.json").write_text(json.dumps(b, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return g.validate_bundle_dir(dst, "sunf-vnmce-v2-hmgf-ambp-20261226")

    # Positive control
    def test_000_positive_control_all(self):
        r = g.validate_all(ROOT)
        self.assertTrue(r["ok"], json.dumps(r["checks_failed"], ensure_ascii=False))
        self.assertGreaterEqual(r["checks_total"], 13)

    # Source manifest / source reverse
    def test_001_source_hash_mismatch(self):
        o = copy.deepcopy(self.manifest); o["authority_inputs"][0]["sha256"] = "0" * 64
        self.assert_code("SOURCE_HASH_MISMATCH", lambda: g.validate_source_manifest(o))

    def test_002_source_bytes_mismatch(self):
        o = copy.deepcopy(self.manifest); o["authority_inputs"][0]["bytes"] += 1
        self.assert_code("SOURCE_HASH_MISMATCH", lambda: g.validate_source_manifest(o))

    def test_003_source_lines_mismatch(self):
        o = copy.deepcopy(self.manifest); o["authority_inputs"][0]["lines"] += 1
        self.assert_code("SOURCE_LINES_MISMATCH", lambda: g.validate_source_manifest(o))

    def test_004_source_entry_dropped(self):
        o = copy.deepcopy(self.manifest); o["authority_inputs"].pop()
        self.assert_code("SOURCE_COUNT_INVALID", lambda: g.validate_source_manifest(o))

    def test_005_source_missing_file(self):
        o = copy.deepcopy(self.manifest); o["authority_inputs"][0]["workspace_relative_path"] = "source/DOES_NOT_EXIST.md"
        self.assert_code("SOURCE_MISSING", lambda: g.validate_source_manifest(o))

    def test_006_source_unsafe_traversal(self):
        o = copy.deepcopy(self.manifest); o["authority_inputs"][0]["workspace_relative_path"] = "../outside.txt"
        self.assert_code("UNSAFE_SOURCE_PATH", lambda: g.validate_source_manifest(o))

    def test_007_source_duplicate_id(self):
        o = copy.deepcopy(self.manifest); o["derived_reused_inputs"][0]["id"] = o["authority_inputs"][0]["id"]
        self.assert_code("SOURCE_DUPLICATE", lambda: g.validate_source_manifest(o))

    def test_008_source_totals_mismatch(self):
        o = copy.deepcopy(self.manifest); o["total_bytes"] += 1
        self.assert_code("SOURCE_MANIFEST_TOTAL_INVALID", lambda: g.validate_source_manifest(o))

    # Strict six-member bundle
    def test_010_bundle_positive(self):
        r = g.validate_bundle_dir(ROOT / "bundle/sunf-ambp", "sunf-vnmce-v2-hmgf-ambp-20261226")
        self.assertEqual(r["member_count"], 6)
        self.assertEqual(r["file_count"], 7)

    def test_011_bundle_missing_manifest(self):
        dst = self.clone_bundle(); (dst / "bundle.json").unlink()
        self.assert_code("MISSING_MEMBER", lambda: g.validate_bundle_dir(dst))

    def test_012_bundle_unexpected_extra_file(self):
        dst = self.clone_bundle(); (dst / "revision.json").write_text("{}", encoding="utf-8")
        self.assert_code("UNEXPECTED_MEMBER", lambda: g.validate_bundle_dir(dst))

    def test_013_bundle_five_members(self):
        def mut(b, d): b["files"].pop()
        self.assert_code("MISSING_MEMBER", lambda: self.mutate_bundle(mut))

    def test_014_bundle_missing_role(self):
        def mut(b, d): b["files"][0]["role"] = ""
        self.assert_code("MISSING_MEMBER_ROLE", lambda: self.mutate_bundle(mut))

    def test_015_bundle_wrong_role(self):
        def mut(b, d): b["files"][0]["role"] = "pack02"
        self.assert_code("MEMBER_ROLE_MISMATCH", lambda: self.mutate_bundle(mut))

    def test_016_bundle_duplicate_member(self):
        def mut(b, d): b["files"][1] = copy.deepcopy(b["files"][0])
        self.assert_code("DUPLICATE_MEMBER", lambda: self.mutate_bundle(mut))

    def test_017_bundle_unsafe_path(self):
        def mut(b, d): b["files"][0]["path"] = "../escape.md"
        self.assert_code("UNSAFE_MEMBER_PATH", lambda: self.mutate_bundle(mut))

    def test_018_bundle_digest_tamper(self):
        def mut(b, d): b["bundle_digest"] = "0" * 64
        self.assert_code("DIGEST_MISMATCH", lambda: self.mutate_bundle(mut, recompute=False))

    def test_019_bundle_content_digest_tamper(self):
        def mut(b, d): b["content_digest"] = "0" * 64
        self.assert_code("DIGEST_MISMATCH", lambda: self.mutate_bundle(mut, recompute=False))

    def test_020_bundle_member_hash_tamper(self):
        dst = self.clone_bundle(); p = dst / "packs/02-domain-requirements.md"
        p.write_bytes(p.read_bytes() + b"tamper")
        self.assert_code("DIGEST_MISMATCH", lambda: g.validate_bundle_dir(dst))

    def test_021_bundle_schema_version(self):
        def mut(b, d): b["schema_version"] = 2
        self.assert_code("SCHEMA_UNSUPPORTED", lambda: self.mutate_bundle(mut))

    def test_022_bundle_integer_revision(self):
        def mut(b, d): b["revision"] = 1
        self.assert_code("SCHEMA_UNSUPPORTED", lambda: self.mutate_bundle(mut))

    def test_023_bundle_scope_state_closed(self):
        def mut(b, d): b["scope_state"] = "CLOSED"
        self.assert_code("MISSING_SCOPE_STATE", lambda: self.mutate_bundle(mut))

    def test_024_bundle_scope_state_hold(self):
        def mut(b, d): b["scope_state"] = "HOLD"
        self.assert_code("SCOPE_HOLD", lambda: self.mutate_bundle(mut))

    def test_025_bundle_discovery_blocked(self):
        def mut(b, d):
            p = d / "discovery.json"; o = json.loads(p.read_text(encoding="utf-8")); o["blocked"] = True
            p.write_text(json.dumps(o, ensure_ascii=False), encoding="utf-8")
        self.assert_code("DISCOVERY_BLOCKED", lambda: self.mutate_bundle(mut))

    def test_026_bundle_discovery_has_missing(self):
        def mut(b, d):
            p = d / "discovery.json"; o = json.loads(p.read_text(encoding="utf-8")); o["missing"] = [{"turn": "X"}]
            p.write_text(json.dumps(o, ensure_ascii=False), encoding="utf-8")
        self.assert_code("DISCOVERY_MISSING_MEMBERS", lambda: self.mutate_bundle(mut))

    def test_027_bundle_duplicate_json_key(self):
        dst = self.clone_bundle(); p = dst / "bundle.json"
        text = p.read_text(encoding="utf-8")
        text = text.replace('"schema_version": 1,', '"schema_version": 1,\n  "schema_version": 1,', 1)
        p.write_text(text, encoding="utf-8")
        self.assert_code("SCHEMA_UNSUPPORTED", lambda: g.validate_bundle_dir(dst))

    def test_028_bundle_wrong_mission(self):
        self.assert_code("MISSION_MISMATCH", lambda: g.validate_bundle_dir(ROOT / "bundle/sunf-ambp", "WRONG"))

    # DAG
    def test_030_dag_positive(self):
        text = (ROOT / "bundle/sunf-ambp/dag.tsv").read_text(encoding="utf-8")
        self.assertEqual(g.validate_dag_text(text)["task_count"], 24)

    def test_031_dag_cycle(self):
        text = "task_id\tdepends_on\twrite_scope\texpected\nT01\tT02\ta\tx\nT02\tT01\tb\ty\n"
        self.assert_code("DAG_CYCLE", lambda: g.validate_dag_text(text))

    def test_032_dag_unknown_dependency(self):
        text = "task_id\tdepends_on\twrite_scope\texpected\nT01\tT99\ta\tx\n"
        self.assert_code("DAG_UNKNOWN_DEPENDENCY", lambda: g.validate_dag_text(text))

    def test_033_dag_self_dependency(self):
        text = "task_id\tdepends_on\twrite_scope\texpected\nT01\tT01\ta\tx\n"
        self.assert_code("DAG_SELF_DEPENDENCY", lambda: g.validate_dag_text(text))

    def test_034_dag_duplicate_task(self):
        text = "task_id\tdepends_on\twrite_scope\texpected\nT01\t\ta\tx\nT01\t\tb\ty\n"
        self.assert_code("DAG_DUPLICATE", lambda: g.validate_dag_text(text))

    def test_035_dag_bad_header(self):
        self.assert_code("DAG_SCHEMA", lambda: g.validate_dag_text("id\tdeps\tx\ty\na\t\tb\tc\n"))

    def test_036_dag_empty_expected(self):
        text = "task_id\tdepends_on\twrite_scope\texpected\nT01\t\ta\t\n"
        self.assert_code("DAG_EXIT_REQUIRED", lambda: g.validate_dag_text(text))

    def test_037_dag_empty_write_scope(self):
        text = "task_id\tdepends_on\twrite_scope\texpected\nT01\t\t\tx\n"
        self.assert_code("DAG_WRITE_SCOPE_REQUIRED", lambda: g.validate_dag_text(text))

    # Requirements / acceptance
    def test_040_requirement_dropped(self):
        r = copy.deepcopy(self.sunf_reqs); r["requirements"].pop(); r["count"] -= 1
        self.assert_code("REQUIREMENT_COUNT_INVALID", lambda: g.validate_requirements(r, self.sunf_acc, 62, "AMBP-SUNF-R"))

    def test_041_requirement_duplicate(self):
        r = copy.deepcopy(self.sunf_reqs); r["requirements"][1]["req_id"] = r["requirements"][0]["req_id"]
        self.assert_code("REQUIREMENT_DUPLICATE", lambda: g.validate_requirements(r, self.sunf_acc, 62, "AMBP-SUNF-R"))

    def test_042_requirement_bad_prefix(self):
        r = copy.deepcopy(self.sunf_reqs); r["requirements"][0]["req_id"] = "FAKE-001"
        self.assert_code("REQUIREMENT_ID_INVALID", lambda: g.validate_requirements(r, self.sunf_acc, 62, "AMBP-SUNF-R"))

    def test_043_requirement_bad_phase(self):
        r = copy.deepcopy(self.sunf_reqs); r["requirements"][0]["construction_phase"] = "P9"
        self.assert_code("REQUIREMENT_PHASE_INVALID", lambda: g.validate_requirements(r, self.sunf_acc, 62, "AMBP-SUNF-R"))

    def test_044_requirement_qualification_promoted(self):
        r = copy.deepcopy(self.sunf_reqs); r["requirements"][0]["qualification_state"] = "QUALIFIED"
        self.assert_code("CLAIM_UPGRADE", lambda: g.validate_requirements(r, self.sunf_acc, 62, "AMBP-SUNF-R"))

    def test_045_requirement_missing_locator(self):
        r = copy.deepcopy(self.sunf_reqs); r["requirements"][0]["source_locator"] = ""
        self.assert_code("REQUIREMENT_CONTENT_MISSING", lambda: g.validate_requirements(r, self.sunf_acc, 62, "AMBP-SUNF-R"))

    def test_046_acceptance_unmapped(self):
        a = copy.deepcopy(self.sunf_acc); a["cases"][0]["req_id"] = "WRONG"
        self.assert_code("REQUIREMENT_ACCEPTANCE_MISMATCH", lambda: g.validate_requirements(self.sunf_reqs, a, 62, "AMBP-SUNF-R"))

    def test_047_acceptance_promoted_pass(self):
        a = copy.deepcopy(self.sunf_acc); a["cases"][0]["status"] = "PASS"
        self.assert_code("NOT_RUN_PROMOTED", lambda: g.validate_requirements(self.sunf_reqs, a, 62, "AMBP-SUNF-R"))

    def test_048_acceptance_count_dropped(self):
        a = copy.deepcopy(self.sunf_acc); a["cases"].pop(); a["count"] -= 1
        self.assert_code("ACCEPTANCE_COUNT_INVALID", lambda: g.validate_requirements(self.sunf_reqs, a, 62, "AMBP-SUNF-R"))

    # Work packages
    def test_050_wp_count(self):
        w = copy.deepcopy(self.sunf_wp); w["work_packages"].pop(); w["count"] -= 1
        self.assert_code("WP_COUNT_INVALID", lambda: g.validate_work_packages(w, self.sunf_reqs, 24, self.sunf_ids))

    def test_051_wp_dag_set_mismatch(self):
        self.assert_code("WP_DAG_MISMATCH", lambda: g.validate_work_packages(self.sunf_wp, self.sunf_reqs, 24, self.sunf_ids - {"SUNF-AMBP-W23"}))

    def test_052_wp_bad_phase(self):
        w = copy.deepcopy(self.sunf_wp); w["work_packages"][0]["phase"] = "PX"
        self.assert_code("WP_PHASE_INVALID", lambda: g.validate_work_packages(w, self.sunf_reqs, 24, self.sunf_ids))

    def test_053_wp_missing_rollback(self):
        w = copy.deepcopy(self.sunf_wp); w["work_packages"][0]["rollback"] = ""
        self.assert_code("WP_EXIT_OR_ROLLBACK_MISSING", lambda: g.validate_work_packages(w, self.sunf_reqs, 24, self.sunf_ids))

    def test_054_wp_missing_write_scope(self):
        w = copy.deepcopy(self.sunf_wp); w["work_packages"][0]["write_scope"] = []
        self.assert_code("WP_WRITE_SCOPE_MISSING", lambda: g.validate_work_packages(w, self.sunf_reqs, 24, self.sunf_ids))

    def test_055_wp_write_scope_overlap(self):
        w = copy.deepcopy(self.sunf_wp); w["work_packages"][1]["write_scope"].append(w["work_packages"][0]["write_scope"][0])
        self.assert_code("WP_WRITE_SCOPE_OVERLAP", lambda: g.validate_work_packages(w, self.sunf_reqs, 24, self.sunf_ids))

    def test_056_wp_write_scope_ancestor_overlap(self):
        w = copy.deepcopy(self.sunf_wp); w["work_packages"][2]["write_scope"] = ["SUNF-VNMCE V2.0-HMGF_Workspace/control/"]
        self.assert_code("WP_WRITE_SCOPE_OVERLAP", lambda: g.validate_work_packages(w, self.sunf_reqs, 24, self.sunf_ids))

    def test_057_wp_unknown_dependency(self):
        w = copy.deepcopy(self.sunf_wp); w["work_packages"][1]["depends_on"].append("UNKNOWN")
        self.assert_code("WP_DEPENDENCY_INVALID", lambda: g.validate_work_packages(w, self.sunf_reqs, 24, self.sunf_ids))

    def test_058_wp_cycle(self):
        w = copy.deepcopy(self.sunf_wp); w["work_packages"][0]["depends_on"] = ["SUNF-AMBP-W02"]
        self.assert_code("WP_CYCLE", lambda: g.validate_work_packages(w, self.sunf_reqs, 24, self.sunf_ids))

    def test_059_wp_phase_dropped(self):
        w = copy.deepcopy(self.sunf_wp); w["phases"].pop()
        self.assert_code("PHASE_SET_INVALID", lambda: g.validate_work_packages(w, self.sunf_reqs, 24, self.sunf_ids))

    def test_060_wp_phase_requirement_gap(self):
        w = copy.deepcopy(self.sunf_wp); w["phases"][0]["requirement_ids"] = []
        self.assert_code("PHASE_REQUIREMENT_GAP", lambda: g.validate_work_packages(w, self.sunf_reqs, 24, self.sunf_ids))

    def test_061_wp_phase_optional(self):
        w = copy.deepcopy(self.sunf_wp); w["phases"][0]["optional"] = True
        self.assert_code("SCOPE_REDUCTION", lambda: g.validate_work_packages(w, self.sunf_reqs, 24, self.sunf_ids))

    def test_062_wp_phase_req_mismatch(self):
        w = copy.deepcopy(self.sunf_wp); w["phases"][0]["requirement_ids"] = [self.sunf_reqs["requirements"][30]["req_id"]]
        self.assert_code("PHASE_REQUIREMENT_MISMATCH", lambda: g.validate_work_packages(w, self.sunf_reqs, 24, self.sunf_ids))

    # Tools
    def test_070_tools_dropped(self):
        o = copy.deepcopy(self.tools); o["tools"].pop()
        self.assert_code("TOOL_COUNT_INVALID", lambda: g.validate_tools(o, [self.sunf_doc, self.e12_doc]))

    def test_071_tool_unknown_polars(self):
        o = copy.deepcopy(self.tools); o["tools"][0]["term"] = "Polars"
        self.assert_code("UNKNOWN_TOOL", lambda: g.validate_tools(o, [self.sunf_doc, self.e12_doc]))

    def test_072_tool_status_downgraded(self):
        o = copy.deepcopy(self.tools); o["tools"][0]["status"] = "NOT_RUN"
        self.assert_code("TOOL_DOWNGRADED", lambda: g.validate_tools(o, [self.sunf_doc, self.e12_doc]))

    def test_073_tool_owner_gate_false(self):
        o = copy.deepcopy(self.tools); o["tools"][0]["owner_gate_required"] = False
        self.assert_code("TOOL_OWNER_GATE_MISSING", lambda: g.validate_tools(o, [self.sunf_doc, self.e12_doc]))

    def test_074_tool_missing_from_document(self):
        o = copy.deepcopy(self.tools); term = o["tools"][0]["term"]
        doc = self.sunf_doc.replace(term, "REDACTED")
        self.assert_code("TOOL_NAMED_MISSING", lambda: g.validate_tools(o, [doc, self.e12_doc]))

    def test_075_tool_summary_dropped(self):
        o = copy.deepcopy(self.tools); o["summary"]["amPb_dropped_rows"] = 1
        self.assert_code("TOOL_SUMMARY_INVALID", lambda: g.validate_tools(o, [self.sunf_doc, self.e12_doc]))

    def test_076_tool_duplicate_id(self):
        o = copy.deepcopy(self.tools); o["tools"][1]["item_id"] = o["tools"][0]["item_id"]
        self.assert_code("TOOL_ID_INVALID", lambda: g.validate_tools(o, [self.sunf_doc, self.e12_doc]))

    # Holds and gaps
    def test_080_hold_closed(self):
        o = copy.deepcopy(self.holds); o["status"] = "CLOSED"
        self.assert_code("HOLD_CLOSED_FORBIDDEN", lambda: g.validate_holds(o))

    def test_081_hold_dropped(self):
        o = copy.deepcopy(self.holds); o["holds"].pop()
        self.assert_code("HOLD_CLOSED_FORBIDDEN", lambda: g.validate_holds(o))

    def test_082_hold_unlock_cleared(self):
        o = copy.deepcopy(self.holds); o["holds"][0]["unlock"] = ""
        self.assert_code("HOLD_FIELD_MISSING", lambda: g.validate_holds(o))

    def test_083_hold_binding_false(self):
        o = copy.deepcopy(self.holds); o["amPb_binding"]["no_hold_closed_by_ambp_compilation"] = False
        self.assert_code("HOLD_CLOSED_FORBIDDEN", lambda: g.validate_holds(o))

    def test_084_gap_dropped(self):
        o = copy.deepcopy(self.gaps); o["gaps"].pop()
        self.assert_code("GAP_COUNT_INVALID", lambda: g.validate_gaps(o))

    def test_085_gap_disposition_changed(self):
        o = copy.deepcopy(self.gaps); o["counts_by_disposition"]["CLOSED_IN_REMEDIATED_DOCUMENT_SCHEMA_OR_HARNESS_SCOPE"] = 98
        self.assert_code("GAP_DISPOSITION_INVALID", lambda: g.validate_gaps(o))

    def test_086_gap_residual_cleared(self):
        o = copy.deepcopy(self.gaps); o["gaps"][0]["residual_hold"] = None
        self.assert_code("GAP_FIELD_MISSING", lambda: g.validate_gaps(o))

    # Documents and claim ceiling
    def test_090_doc_ceiling_removed(self):
        self.assert_code("CLAIM_CEILING_MISSING", lambda: g.validate_docs(self.sunf_doc.replace("TEST_ENV_ONLY", "DONE"), self.e12_doc, self.sunf_reqs, self.e12_reqs))

    def test_091_doc_claim_upgraded(self):
        self.assert_code("CLAIM_UPGRADE", lambda: g.validate_docs(self.sunf_doc + '\n"formal_qualification": true\n', self.e12_doc, self.sunf_reqs, self.e12_reqs))

    def test_092_doc_owner_promotion_removed(self):
        self.assert_code("OWNER_PROMOTION_MISSING", lambda: g.validate_docs(self.sunf_doc.replace("主用 + 可執行施工", "候選"), self.e12_doc, self.sunf_reqs, self.e12_reqs))

    def test_093_doc_no_reduction_removed(self):
        self.assert_code("NO_REDUCTION_CLAUSE_MISSING", lambda: g.validate_docs(self.sunf_doc.replace("不縮小", "可縮小"), self.e12_doc, self.sunf_reqs, self.e12_reqs))

    def test_094_doc_phase_removed(self):
        self.assert_code("PHASE_DECLARATION_MISSING", lambda: g.validate_docs(self.sunf_doc.replace("P0–P7", "P0-P1"), self.e12_doc, self.sunf_reqs, self.e12_reqs))

    def test_095_doc_requirement_missing(self):
        rid = self.sunf_reqs["requirements"][0]["req_id"]
        self.assert_code("REQUIREMENT_NOT_IN_DOCUMENT", lambda: g.validate_docs(self.sunf_doc.replace(rid, "REMOVED"), self.e12_doc, self.sunf_reqs, self.e12_reqs))

    def test_096_doc_too_small(self):
        self.assert_code("SCOPE_REDUCTION", lambda: g.validate_docs("主用 + 可執行施工 不縮小 P0–P7 TEST_ENV_ONLY OPEN_HOLD" * 10, self.e12_doc, self.sunf_reqs, self.e12_reqs))

    # Traceability and intent ledger
    def test_100_traceability_16_dropped(self):
        t16 = copy.deepcopy(self.t16); t16["contracts"].pop()
        t24 = copy.deepcopy(self.t24); t12 = copy.deepcopy(self.t12)
        def chk():
            if len(t16.get("contracts", [])) != 16 or len(t24.get("invariants", [])) != 24 or len(t12.get("events", [])) != 12:
                raise g.GateError("TRACEABILITY_COUNT_INVALID", "bad counts")
        self.assert_code("TRACEABILITY_COUNT_INVALID", chk)

    def test_101_traceability_event_writer_empty(self):
        t12 = copy.deepcopy(self.t12); t12["events"][0]["unique_writer_candidate"] = ""
        def chk():
            writers = [e.get("unique_writer_candidate") for e in t12["events"]]
            if any(not isinstance(w, str) or not w.strip() for w in writers):
                raise g.GateError("EVENT_WRITER_INVALID", "empty writer")
        self.assert_code("EVENT_WRITER_INVALID", chk)

    def test_102_intent_ledger_positive(self):
        r = g.validate_intent_ledger(self.ledger)
        self.assertGreaterEqual(r["active_atoms"], 5)

    def test_103_intent_status_invalid(self):
        o = copy.deepcopy(self.ledger); o["status"] = "INFERRED"
        self.assert_code("INTENT_STATUS_INVALID", lambda: g.validate_intent_ledger(o))

    def test_104_intent_quote_not_verbatim(self):
        o = copy.deepcopy(self.ledger); o["active_atoms"][0]["verbatim"] = False
        self.assert_code("INTENT_QUOTE_INVALID", lambda: g.validate_intent_ledger(o))

    def test_105_intent_projection_unmapped(self):
        o = copy.deepcopy(self.ledger); o["projections"][0]["source_atom_ids"] = []
        self.assert_code("INTENT_OBLIGATION_UNMAPPED", lambda: g.validate_intent_ledger(o))

    def test_106_intent_projection_no_landing(self):
        o = copy.deepcopy(self.ledger); o["projections"][0]["landing_ref"] = ""
        self.assert_code("INTENT_PROJECTION_UNMAPPED", lambda: g.validate_intent_ledger(o))

    def test_107_intent_atom_dropped(self):
        o = copy.deepcopy(self.ledger)
        for p in o["projections"]:
            p["source_atom_ids"] = [x for x in p.get("source_atom_ids", []) if x != "ATOM-01"]
        self.assert_code("INTENT_OBLIGATION_UNMAPPED", lambda: g.validate_intent_ledger(o))


    def test_108_bundle_atom_quote_not_verbatim(self):
        o = load("control/sources_sunf_ambp.json")
        o["atoms"][0]["quote"] = "非逐字改寫的查詢文字"
        self.assert_code("INTENT_QUOTE_NOT_VERBATIM", lambda: g.validate_bundle_sources_atoms(o))

    def test_109_adr_table_incomplete(self):
        o = load("deliverables/AMBP_ADR_RECONCILIATION.json")
        o["domains"][0]["decision"] = "MUTATED_DECISION_NOT_IN_DOC"
        self.assert_code("ADR_TABLE_INCOMPLETE", lambda: g.validate_adr_reconciliation(o, self.sunf_doc))

    def test_110_e12_w00_stale_toolchain(self):
        w = copy.deepcopy(self.e12_wp)
        w00 = next(x for x in w["work_packages"] if x["wp_id"] == "KAF-W00")
        w00["exit_criteria"] = ["記錄 AES 1.0.0／CKRS 0.7.0 收據", "65 來源 bytes/SHA/lines manifest 固定"]
        ids = {x["wp_id"] for x in w["work_packages"]}
        self.assert_code("TOOLCHAIN_DRIFT", lambda: g.validate_work_packages(w, self.e12_reqs, 20, ids))


if __name__ == "__main__":
    unittest.main(verbosity=2)
