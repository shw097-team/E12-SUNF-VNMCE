#!/usr/bin/env python3
"""Unit/integration tests for the E12 Track 2 v2 decode scaffold."""
from __future__ import annotations

import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scaffold import cli  # noqa: E402
from scaffold.common import CLAIM_CEILING, E12_ROOT, SESSION_DIR, sha256_file, sha256_text  # noqa: E402
from scaffold.decode_pipeline import build_item  # noqa: E402
from scaffold.overlap_axes import clause_index  # noqa: E402
from scaffold.profile_policy_kernel import enforce_value_field  # noqa: E402
from scaffold.receipt_ledger import append_receipt, verify_receipt_chain  # noqa: E402
from scaffold.semantic_gate import execute_falsifier, gate_item  # noqa: E402

SRC = "source/12-EDD_12經統一工程解碼字典_藍圖.md"
GLOBAL = "source/12-EDD × HY-LTK × SUNF-VNMCE/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md"


class ScaffoldV2Tests(unittest.TestCase):
    def setUp(self):
        self.item = build_item(
            sequence=901,
            profile_id="P-B01",
            mechanism_id="NON_EQUIVALENCE_GUARD",
            source_file=GLOBAL,
            start_line=2945,
        )

    def test_clause_index_and_additive(self):
        idx = clause_index(include_additive=True)
        self.assertGreaterEqual(len(idx), 330)
        for cid in ("AMBP-E12-ADD-R001", "AMBP-E12-ADD-R002", "AMBP-E12-ADD-R003", "AC-E12-ADD-001"):
            self.assertIn(cid, idx)

    def test_item_gate_final_pass_and_deterministic(self):
        g1 = gate_item(self.item)
        g2 = gate_item(copy.deepcopy(self.item))
        self.assertEqual(g1["core_verdict"], "PASS")
        self.assertEqual(g1["final_verdict"], "FINAL_PASS")
        self.assertTrue(g1["overlap_axes"]["all_pass"])
        self.assertEqual(g1["plus1"]["status"], "PASS")
        self.assertEqual(g1["input_digest"], g2["input_digest"])
        self.assertEqual(g1["output_digest"], g2["output_digest"])

    def test_wrong_quote_rejected(self):
        bad = copy.deepcopy(self.item)
        bad["quote"]["quote_text"] += " mutation"
        g = gate_item(bad)
        self.assertEqual(g["core_verdict"], "REJECT")
        self.assertNotEqual(g["final_verdict"], "FINAL_PASS")
        self.assertIn("SPAN_REJECT", g["codes"])

    def test_missing_consumer_symbol_rejected(self):
        bad = copy.deepcopy(self.item)
        bad["consumer"]["symbol"] = "missing_consumer_symbol"
        g = gate_item(bad)
        self.assertEqual(g["core_verdict"], "REJECT")
        self.assertIn("CONSUMER_REJECT", g["codes"])

    def test_deferred_profile_cannot_generate(self):
        with self.assertRaises(ValueError):
            build_item(
                sequence=902, profile_id="P-D11", mechanism_id="MATH_DOMAIN_GUARD",
                source_file=SRC, start_line=192,
            )

    def test_value_field_guard_required(self):
        item = build_item(
            sequence=903, profile_id="P-B04", mechanism_id="VALUE_FIELD_GOVERNANCE",
            source_file=GLOBAL, start_line=6926,
        )
        self.assertTrue(item["value_field_guard"]["applicable"])
        g = gate_item(item)
        self.assertEqual(g["final_verdict"], "FINAL_PASS")
        bad = copy.deepcopy(item)
        bad["value_field_guard"]["utility_override_forbidden"] = False
        self.assertFalse(enforce_value_field(bad)["ok"])
        self.assertNotEqual(gate_item(bad)["final_verdict"], "FINAL_PASS")

    def test_receipt_chain_append_and_tamper(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "receipts.jsonl"
            append_receipt("TEST", "s1", {"x": 1}, path=p)
            append_receipt("TEST", "s2", {"x": 2}, path=p)
            self.assertTrue(verify_receipt_chain(p)["ok"])
            lines = p.read_text(encoding="utf-8").splitlines()
            lines[0] = lines[0].replace('"x":1', '"x":9')
            p.write_text("\n".join(lines) + "\n", encoding="utf-8")
            self.assertFalse(verify_receipt_chain(p)["ok"])

    def test_falsifier_unknown_type_fails_closed(self):
        cond = {"check_type": "NOT_A_REAL_CHECK", "params": {}, "expected": "PASS"}
        self.assertFalse(execute_falsifier(self.item, cond)["ok"])

    def test_cli_decode_span_and_verify(self):
        with tempfile.TemporaryDirectory() as td:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = cli.main([
                    "decode-span",
                    "--profile", "P-B01",
                    "--mechanism", "NON_EQUIVALENCE_GUARD",
                    "--source-file", GLOBAL,
                    "--line", "2945",
                    "--seq", "998",
                    "--out-dir", td,
                ])
            self.assertEqual(rc, 0)
            obj = json.loads(out.getvalue())
            self.assertEqual(obj["final_verdict"], "FINAL_PASS")
            self.assertTrue(Path(obj["receipt_path"]).is_file())
            self.assertTrue(verify_receipt_chain(Path(td) / "receipts.jsonl")["ok"])

    def test_built_supply_integrity(self):
        manifest_path = SESSION_DIR / "supply-v2" / "SUPPLY-MANIFEST.json"
        if not manifest_path.is_file():
            self.skipTest("supply not yet built")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["entries"]), manifest["effective_count"])
        self.assertGreaterEqual(manifest["effective_count"], 40)
        quotes = set()
        for entry in manifest["entries"]:
            ip = SESSION_DIR / entry["item_path"]
            self.assertEqual(sha256_file(ip), entry["item_sha256"])
            item = json.loads(ip.read_text(encoding="utf-8"))
            quotes.add(item["quote"]["quote_sha256"])
            cp = SESSION_DIR / item["consumer"]["path"]
            self.assertTrue(cp.is_file())
            self.assertEqual(sha256_file(cp), item["consumer"]["component_pin_sha256"])
            self.assertEqual(gate_item(item)["final_verdict"], "FINAL_PASS")
        self.assertEqual(len(quotes), manifest["effective_count"])
        self.assertTrue(verify_receipt_chain(SESSION_DIR / "ledger" / "RECEIPTS.jsonl")["ok"])

    def test_coverage_and_continuation(self):
        cov_path = SESSION_DIR / "decoded-ambp" / "COVERAGE-11PLUS1-V2.json"
        if not cov_path.is_file():
            self.skipTest("continuation not yet built")
        cov = json.loads(cov_path.read_text(encoding="utf-8"))
        self.assertEqual(cov["summaries"]["total_cells"], 12)
        self.assertEqual(cov["summaries"]["verified_cells"], 8)
        self.assertEqual(cov["summaries"]["typed_deferral_cells"], 4)
        self.assertEqual(cov["summaries"]["unprocessed_cells"], 0)
        d2 = json.loads((SESSION_DIR / "decoded-ambp" / "D2-SCOPE-MAP.json").read_text(encoding="utf-8"))
        self.assertAlmostEqual(d2["summary"]["no_mapping_ratio"], 4 / 12)

    def test_preflight_tree_integrity(self):
        pf = json.loads((SESSION_DIR / "preflight" / "HASH-VERIFICATION.json").read_text(encoding="utf-8"))
        prior = SESSION_DIR.parent / "track2-e12-decode-2026-12-28"
        files = sorted(p for p in prior.rglob("*") if p.is_file())
        import hashlib
        h = hashlib.sha256()
        for p in files:
            rel = p.relative_to(prior).as_posix()
            h.update(rel.encode("utf-8") + b"\0" + sha256_file(p).encode("ascii") + b"\n")
        self.assertEqual(h.hexdigest(), pf["prior_tree_fingerprint"]["tree_sha256"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
