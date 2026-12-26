#!/usr/bin/env python3
"""Run the destructive negative suite against the AMBP gate and write a receipt."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import test_ambp_gate as T  # noqa: E402

POSITIVE_TESTS = {
    "test_000_positive_control_all",
    "test_010_bundle_positive",
    "test_030_dag_positive",
    "test_102_intent_ledger_positive",
}


def run_one(name: str) -> tuple[bool, str]:
    suite = unittest.defaultTestLoader.loadTestsFromName(f"test_ambp_gate.AmbpGateTests.{name}")
    result = unittest.TestResult()
    suite.run(result)
    # Cleanup registered by the test (TemporaryDirectory). setUpClass is shared.
    for case in getattr(result, "_amPb_cases", []):
        pass
    ok = result.wasSuccessful()
    detail = ""
    if not ok:
        chunks = []
        for _, tb in result.failures + result.errors:
            chunks.append(tb.strip().splitlines()[-1] if tb.strip() else "failed")
        detail = " | ".join(chunks)
    return ok, detail


def main() -> int:
    T.AmbpGateTests.setUpClass()
    cls = T.AmbpGateTests
    methods = sorted(n for n in dir(cls) if n.startswith("test_"))
    positives = {}
    for name in sorted(POSITIVE_TESTS):
        case = cls(name)
        result = unittest.TestResult()
        case.run(result)
        case.doCleanups()
        positives[name] = {"ok": result.wasSuccessful(), "failures": [tb for _, tb in result.failures], "errors": [tb for _, tb in result.errors]}
    negatives = [n for n in methods if n not in POSITIVE_TESTS]
    results = []
    for name in negatives:
        case = cls(name)
        result = unittest.TestResult()
        case.run(result)
        case.doCleanups()
        caught = result.wasSuccessful()
        detail = ""
        if not caught:
            chunks = []
            for _, tb in result.failures + result.errors:
                chunks.append(tb.strip().splitlines()[-1] if tb.strip() else "failed")
            detail = " | ".join(chunks)
        results.append({"case_id": name, "caught": caught, "detail": detail})
    out = {
        "schema_version": 1,
        "kind": "AMBP_REDTEAM_NEGATIVE_RUNNER",
        "claim_scope": "TEST_ENV_ONLY",
        "positive_control_ok": all(v["ok"] for v in positives.values()),
        "positive_controls": positives,
        "total": len(results),
        "caught": sum(1 for x in results if x["caught"]),
        "missed": [x["case_id"] for x in results if not x["caught"]],
        "results": results,
    }
    out_path = ROOT / "assurance" / "redteam-negative-runner.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("positive_control_ok", "total", "caught", "missed")}, ensure_ascii=False))
    return 0 if out["positive_control_ok"] and out["caught"] == out["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
