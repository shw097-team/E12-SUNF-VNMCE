#!/usr/bin/env python3
"""Direct-run sealed aligned hidden set with final GATE v3.1, freeze predictions, then reveal."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import SESSION_DIR, canonical_json, sha256_file, sha256_text, utc_now, write_json
from scaffold.semantic_gate import GATE_VERSION, gate_item

CHECKER = SESSION_DIR / "checker"
HIDDEN = CHECKER / "HIDDEN-SET-ALIGNED-V31.json"
SEAL = CHECKER / "HIDDEN-SET-ALIGNED-V31-SEAL.json"


def main() -> int:
    seal = json.loads(SEAL.read_text(encoding="utf-8"))
    actual_sha = sha256_file(HIDDEN)
    if actual_sha != seal["hidden_set_sha256"]:
        raise RuntimeError("HIDDEN_SET_SEAL_MISMATCH")
    if seal.get("sealed_before_gate_run") is not True:
        raise RuntimeError("HIDDEN_SEAL_NOT_BEFORE_RUN")
    cases = json.loads(HIDDEN.read_text(encoding="utf-8"))
    # Strip labels from GATE input; gate sees item only.
    predictions = []
    for c in cases:
        item = c["item"]
        g = gate_item(item)
        predictions.append({
            "case_id": c["case_id"],
            "gate_version": GATE_VERSION,
            "final_verdict": g["final_verdict"],
            "core_verdict": g["core_verdict"],
            "predicted_label": "PASS" if g["final_verdict"] == "FINAL_PASS" else "REJECT",
            "codes": g["codes"],
            "output_digest": g["output_digest"],
        })
    pred_digest = sha256_text(canonical_json(predictions))
    pre_freeze = {
        "schema_version": 1,
        "kind": "E12_TRACK2_HIDDEN_ALIGNED_V31_PRE_REVEAL_PREDICTIONS",
        "frozen_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "gate_version": GATE_VERSION,
        "hidden_set_sha256": actual_sha,
        "seal_sha256": sha256_file(SEAL),
        "predictions_digest": pred_digest,
        "predictions": predictions,
    }
    write_json(CHECKER / "HIDDEN-SET-ALIGNED-V31-PRE-REVEAL.json", pre_freeze)
    # Reveal and score only after predictions frozen.
    compared = []
    for c, p in zip(cases, predictions):
        expected = c["expected_verdict"]
        compared.append({
            "case_id": c["case_id"],
            "expected": expected,
            "actual": p["predicted_label"],
            "match": expected == p["predicted_label"],
            "failure_class": c.get("failure_class"),
            "codes": p["codes"],
        })
    summary = {
        "total": len(compared),
        "matched": sum(1 for x in compared if x["match"]),
        "mismatched": sum(1 for x in compared if not x["match"]),
        "expected_pass": sum(1 for x in compared if x["expected"] == "PASS"),
        "actual_pass": sum(1 for x in compared if x["actual"] == "PASS"),
        "expected_reject": sum(1 for x in compared if x["expected"] == "REJECT"),
        "actual_reject": sum(1 for x in compared if x["actual"] == "REJECT"),
    }
    reveal = {
        "schema_version": 1,
        "kind": "E12_TRACK2_HIDDEN_ALIGNED_V31_RUN_REVEAL",
        "ran_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "gate_version": GATE_VERSION,
        "hidden_set_path": "checker/HIDDEN-SET-ALIGNED-V31.json",
        "hidden_set_sha256": actual_sha,
        "seal_path": "checker/HIDDEN-SET-ALIGNED-V31-SEAL.json",
        "seal_sha256": sha256_file(SEAL),
        "pre_reveal_path": "checker/HIDDEN-SET-ALIGNED-V31-PRE-REVEAL.json",
        "pre_reveal_sha256": sha256_file(CHECKER / "HIDDEN-SET-ALIGNED-V31-PRE-REVEAL.json"),
        "predictions_digest": pred_digest,
        "summary": summary,
        "all_correct": summary["mismatched"] == 0 and summary["total"] == 30,
        "results": compared,
        "timing_note": "seal created before formal run; predictions frozen and hashed before comparing expected labels",
    }
    write_json(CHECKER / "HIDDEN-SET-ALIGNED-V31-RUN-REVEAL.json", reveal)
    print(json.dumps({"ok": reveal["all_correct"], **summary, "predictions_digest": pred_digest, "gate_version": GATE_VERSION}, ensure_ascii=False, indent=2))
    return 0 if reveal["all_correct"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
