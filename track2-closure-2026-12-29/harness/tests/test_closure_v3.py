#!/usr/bin/env python3
"""Unit/integration tests for E12 Track2 closure scaffold v3.x."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scaffold.common import SESSION_DIR, sha256_file  # noqa: E402
from scaffold.decode_pipeline import build_item  # noqa: E402
from scaffold.overlap_axes import clause_index  # noqa: E402
from scaffold.profile_policy_kernel import enforce_value_field  # noqa: E402
from scaffold.receipt_ledger import verify_receipt_chain  # noqa: E402
from scaffold.semantic_gate import execute_falsifier, gate_item  # noqa: E402
from scaffold.track3_bridge import loser_terms, verify_baseline_v11, verify_item_bridge  # noqa: E402

SRC = "source/12-EDD_12經統一工程解碼字典_藍圖.md"
GLOBAL = "source/12-EDD × HY-LTK × SUNF-VNMCE/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md"


class ClosureV3Tests(unittest.TestCase):
    def setUp(self):
        self.item = build_item(
            sequence=901, profile_id="P-B01", mechanism_id="NON_EQUIVALENCE_GUARD",
            source_file=GLOBAL, start_line=2945,
        )

    def test_clause_index_and_additive(self):
        idx = clause_index(include_additive=True)
        self.assertGreaterEqual(len(idx), 330)
        for cid in ("AMBP-E12-ADD-R001", "AMBP-E12-ADD-R002", "AMBP-E12-ADD-R003", "AC-E12-ADD-001"):
            self.assertIn(cid, idx)

    def test_item_gate_final_pass_and_acceptor_labels(self):
        g = gate_item(self.item)
        self.assertEqual(g["core_verdict"], "PASS")
        self.assertEqual(g["final_verdict"], "FINAL_PASS")
        self.assertTrue(g["overlap_axes"]["all_pass"])
        self.assertEqual(g["plus1"]["status"], "PASS")
        acc = g["plus1"]["independent_acceptance"]
        self.assertEqual(acc["role"], "LOCAL_DETERMINISTIC_RULE_ACCEPTOR")
        self.assertFalse(acc["external_independent"])
        self.assertFalse(acc["completion_authority"])
        self.assertNotIn("independent_of_maker", acc)
        self.assertNotIn("independent_of_checker", acc)

    def test_wrong_quote_rejected(self):
        bad = copy.deepcopy(self.item)
        bad["quote"]["quote_text"] += " mutation"
        g = gate_item(bad)
        self.assertNotEqual(g["final_verdict"], "FINAL_PASS")
        self.assertIn("SPAN_REJECT", g["codes"])

    def test_missing_consumer_symbol_rejected(self):
        bad = copy.deepcopy(self.item)
        bad["consumer"]["symbol"] = "missing_consumer_symbol"
        self.assertIn("CONSUMER_REJECT", gate_item(bad)["codes"])

    def test_deferred_profile_cannot_generate(self):
        with self.assertRaises(ValueError):
            build_item(sequence=902, profile_id="P-D11", mechanism_id="MATH_DOMAIN_GUARD",
                       source_file=SRC, start_line=192)

    def test_value_field_guard_required(self):
        item = build_item(sequence=903, profile_id="P-B04", mechanism_id="VALUE_FIELD_GOVERNANCE",
                          source_file=SRC, start_line=209)
        self.assertTrue(item["value_field_guard"]["applicable"])
        self.assertEqual(gate_item(item)["final_verdict"], "FINAL_PASS")
        bad = copy.deepcopy(item)
        bad["value_field_guard"]["utility_override_forbidden"] = False
        self.assertFalse(enforce_value_field(bad)["ok"])
        self.assertNotEqual(gate_item(bad)["final_verdict"], "FINAL_PASS")

    def test_anti_template_shell_rejected(self):
        bad = copy.deepcopy(self.item)
        dm = bad["decoded_mechanism"]
        dm["decoded_rule"] = "在 P-B01 路由下，本件只把原文明示規則抽象為「概念非等價與禁止過度推論」。"
        dm["template_free_attestation"]["no_rotation_shell"] = False
        self.assertIn("ANTI_TEMPLATE_SHELL_REJECT", gate_item(bad)["codes"])

    def test_track3_baseline_and_loser_oracle_bridge(self):
        snap = verify_baseline_v11()
        self.assertTrue(snap["ok"])
        self.assertEqual(snap["pack_digest"], "sha256:80472a081d961ea1f811ca2cc6c3e2aa1e59f8737e355a82b20b812dbc343a89")
        self.assertEqual(snap["adopted_concepts"], 306)
        self.assertEqual(snap["conflicts_total"], 21)
        self.assertEqual(snap["provenance_only"], 172411)
        self.assertTrue(verify_item_bridge(self.item)["ok"])
        bad = copy.deepcopy(self.item)
        bad["decoded_mechanism"]["decoded_rule"] += " Cedar"
        self.assertIn("KAF_LOSER_TERM_REJECT", gate_item(bad)["codes"])
        bad2 = copy.deepcopy(self.item)
        bad2["concept_alignment"]["subject_digest"] = "0" * 64
        self.assertNotEqual(gate_item(bad2)["final_verdict"], "FINAL_PASS")

    def test_receipt_chain_and_unknown_falsifier(self):
        chain = verify_receipt_chain(SESSION_DIR / "ledger" / "RECEIPTS.jsonl")
        self.assertTrue(chain["ok"])
        self.assertGreaterEqual(chain["entries"], 74)
        cond = {"check_type": "NOT_A_REAL_CHECK", "params": {}, "expected": "PASS"}
        self.assertFalse(execute_falsifier(self.item, cond)["ok"])

    def test_supply_v3_and_gate_reports(self):
        manifest = json.loads((SESSION_DIR / "supply-v3" / "SUPPLY-MANIFEST.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(manifest["effective_count"], 74)
        self.assertGreaterEqual(manifest["effective_n"], 74)
        self.assertTrue(manifest["track2_does_not_run_shadow"] if "track2_does_not_run_shadow" in manifest else True)
        self.assertEqual(manifest["track2_shadow_measurement"], "NOT_RUN_BY_TRACK2")
        self.assertGreaterEqual(manifest["value_field_applicable_items"], 1)
        self.assertEqual(len(manifest["entries"]), manifest["effective_count"])
        quotes = set()
        for e in manifest["entries"]:
            ip = SESSION_DIR / e["item_path"]
            self.assertEqual(sha256_file(ip), e["item_sha256"])
            it = json.loads(ip.read_text(encoding="utf-8"))
            quotes.add(it["quote"]["quote_sha256"])
            self.assertEqual(gate_item(it)["final_verdict"], "FINAL_PASS")
            self.assertIn("concept_alignment", it)
            self.assertEqual(it["concept_alignment"]["baseline_version"], "baseline-v1.1")
        self.assertEqual(len(quotes), manifest["effective_count"])
        mut = json.loads((SESSION_DIR / "supply-v3" / "MUTATION-REPORT.json").read_text(encoding="utf-8"))
        self.assertTrue(mut["all_killed"])
        self.assertEqual(mut["overall_kill_rate"], 1.0)
        shuf = json.loads((SESSION_DIR / "supply-v3" / "SHUFFLE-REPORT.json").read_text(encoding="utf-8"))
        self.assertTrue(shuf["all_rejected"])

    def test_closure_documents_and_governance(self):
        manifest = json.loads((SESSION_DIR / "supply-v3" / "SUPPLY-MANIFEST.json").read_text(encoding="utf-8"))
        for rel in [
            "preflight/ARCHIVE-HASH-VERIFICATION.json",
            "preflight/SCOPE-RECONCILIATION.json",
            "fabric/KAF-EXTERNAL-REFERENCE-REGISTRATION.json",
            "fabric/TRACK3-INTERFACE.json",
            "fabric/TRACK3-LOSER-TERM-ORACLE.json",
            "fabric/TRACK3-LOSER-ORACLE-RESULT.json",
            "fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json",
            "dictionary/TERM-ADJUDICATION.json",
            "dictionary/V55-RECONCILIATION.json",
            "decoded-ambp/DEFERRAL-DISPOSITION.json",
            "holon/E1-HOLON-REAL-RESULT.json",
            "holon/E1-HOLON-REAL-DRILLS.json",
            "shadow/TRACK1-HANDOFF-ENVELOPE-V3.json",
            "s3-prep/ASSEMBLY-MANIFEST.json",
            "s3-prep/DRY-RUN-RECONCILIATION.json",
        ]:
            self.assertTrue((SESSION_DIR / rel).is_file(), rel)
        e1 = json.loads((SESSION_DIR / "holon" / "E1-HOLON-REAL-RESULT.json").read_text(encoding="utf-8"))
        self.assertEqual(e1["real_run_status"], "REAL_RUN_COMPLETED_12_GROUPS_4_DRILLS")
        self.assertEqual(e1["groups_run"], 12)
        self.assertEqual(e1["drills_passed"], 4)
        self.assertFalse(e1["local_simulation_used"])
        self.assertFalse(e1["gate_assessment"]["E1_PROMOTION_ELIGIBLE"])
        vf = json.loads((SESSION_DIR / "supply-v3" / "VALUE-FIELD-ITEMS.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(vf["value_field_applicable_count"], 1)
        self.assertTrue(vf["all_guards_pass"])
        ta = json.loads((SESSION_DIR / "dictionary" / "TERM-ADJUDICATION.json").read_text(encoding="utf-8"))
        self.assertEqual(ta["prior_summary"]["items_total"], 39)
        self.assertEqual(ta["prior_summary"]["pending_unadjudicated"], 0)
        v55 = json.loads((SESSION_DIR / "dictionary" / "V55-RECONCILIATION.json").read_text(encoding="utf-8"))
        self.assertEqual(v55["actual_count"], 356)
        self.assertEqual(v55["delta_declared_minus_actual"], 4)
        env = json.loads((SESSION_DIR / "shadow" / "TRACK1-HANDOFF-ENVELOPE-V3.json").read_text(encoding="utf-8"))
        self.assertTrue(env["intake_ready"])
        self.assertEqual(env["item_count"], manifest["effective_count"])
        self.assertEqual(env["manifest_sha256"], sha256_file(SESSION_DIR / "supply-v3" / "SUPPLY-MANIFEST.json"))
        pf = json.loads((SESSION_DIR / "preflight" / "ARCHIVE-HASH-VERIFICATION.json").read_text(encoding="utf-8"))
        self.assertTrue(pf["all_files_verified"])
        self.assertEqual(pf["file_count_actual"], 1032)


if __name__ == "__main__":
    unittest.main(verbosity=2)
