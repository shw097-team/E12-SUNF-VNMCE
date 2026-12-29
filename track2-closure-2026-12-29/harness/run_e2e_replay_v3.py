#!/usr/bin/env python3
"""Run deterministic CLI E2E replay and fail-closed deferred-profile probe."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import SESSION_DIR, sha256_file, utc_now, write_json

PY = sys.executable
GLOBAL = "source/12-EDD × HY-LTK × SUNF-VNMCE/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md"


def run(cmd, cwd, timeout=120):
    p = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout)
    return {"exit": p.returncode, "stdout": p.stdout, "stderr": p.stderr}


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="e12_closure_e2e_") as td:
        tdp = Path(td)
        runs = []
        for name in ("run1", "run2"):
            d = tdp / name
            d.mkdir()
            r = run([
                PY, "-B", str(SESSION_DIR / "scaffold" / "cli.py"), "decode-span",
                "--profile", "P-B01", "--mechanism", "NON_EQUIVALENCE_GUARD",
                "--source-file", GLOBAL, "--line", "2945", "--seq", "998",
                "--out-dir", str(d),
            ], SESSION_DIR)
            item_file = next(d.glob("SUP-V3-E12-998_CAND-E12V3-998.json"), None)
            gate_file = next(d.glob("*-gate.json"), None)
            receipt_file = next(d.glob("*-receipt.json"), None)
            out = {}
            if item_file and gate_file:
                obj = json.loads(r["stdout"])
                out = {
                    "exit": r["exit"],
                    "final_verdict": obj.get("final_verdict"),
                    "item_sha256": sha256_file(item_file),
                    "gate_sha256": sha256_file(gate_file),
                    "gate_output_digest": obj.get("plus1", {}).get("experiment_receipt_digest"),
                    "item_file": item_file.name,
                    "receipt_file": receipt_file.name if receipt_file else None,
                    "stderr_tail": r["stderr"][-300:],
                }
            else:
                out = {"exit": r["exit"], "stdout": r["stdout"][-1000:], "stderr": r["stderr"][-1000:]}
            runs.append(out)
        # deferred profile must fail closed with exit 2 and write no files.
        d3 = tdp / "deferred"
        d3.mkdir()
        rd = run([
            PY, "-B", str(SESSION_DIR / "scaffold" / "cli.py"), "decode-span",
            "--profile", "P-D11", "--mechanism", "MATH_DOMAIN_GUARD",
            "--source-file", "source/12-EDD_12經統一工程解碼字典_藍圖.md", "--line", "192",
            "--out-dir", str(d3),
        ], SESSION_DIR)
        deferred = {"exit": rd["exit"], "files_written": [p.name for p in d3.iterdir()], "stdout_tail": rd["stdout"][-500:]}
        e2e = {
            "schema_version": 3,
            "kind": "E12_TRACK2_V3_E2E_RUN",
            "generated_at_utc": utc_now(),
            "claim_ceiling": "TEST_ENV_ONLY",
            "runs": runs,
            "deferred_profile_fail_closed": deferred,
            "item_bytes_identical": len(runs) == 2 and runs[0].get("item_sha256") == runs[1].get("item_sha256"),
            "gate_output_identical": len(runs) == 2 and runs[0].get("gate_output_digest") == runs[1].get("gate_output_digest"),
            "deferred_exit_2_no_files": deferred["exit"] == 2 and len(deferred["files_written"]) == 0,
            "all_ok": False,
        }
        e2e["all_ok"] = bool(
            e2e["item_bytes_identical"]
            and e2e["gate_output_identical"]
            and e2e["deferred_exit_2_no_files"]
            and all(r.get("exit") == 0 and r.get("final_verdict") == "FINAL_PASS" for r in runs)
        )
        e2e["ok"] = e2e["all_ok"]
        write_json(SESSION_DIR / "evidence" / "E2E-RUN-V3.json", e2e)
        print(json.dumps({
            "ok": e2e["all_ok"],
            "item_bytes_identical": e2e["item_bytes_identical"],
            "gate_output_identical": e2e["gate_output_identical"],
            "deferred_exit_2_no_files": e2e["deferred_exit_2_no_files"],
            "e2e_sha256": sha256_file(SESSION_DIR / "evidence" / "E2E-RUN-V3.json"),
        }, ensure_ascii=False, indent=2))
        return 0 if e2e["all_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
