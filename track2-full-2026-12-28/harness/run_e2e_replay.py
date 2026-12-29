#!/usr/bin/env python3
"""Run the scaffold CLI end-to-end twice in clean temp dirs and compare."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import CLAIM_CEILING, SESSION_DIR, sha256_file, utc_now, write_json  # noqa: E402

CLI = SESSION_DIR / "scaffold" / "cli.py"
SOURCE = "source/12-EDD × HY-LTK × SUNF-VNMCE/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md"


def run_cli(args: list[str], timeout: int = 120) -> dict:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONUTF8"] = "1"
    t0 = time.time()
    p = subprocess.run(
        [sys.executable, "-B", str(CLI), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=timeout, env=env, cwd=str(SESSION_DIR),
    )
    return {
        "args": ["python", "-B", "scaffold/cli.py", *args],
        "exit": p.returncode,
        "elapsed_s": round(time.time() - t0, 3),
        "stdout_sha256": sha256_file_from_text(p.stdout),
        "stderr": p.stderr[-2000:],
        "stdout_json": _try_json(p.stdout),
    }


def sha256_file_from_text(text: str) -> str:
    import hashlib
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _try_json(text: str):
    try:
        return json.loads(text)
    except Exception:
        return None


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="e12_t2_e2e_") as td:
        td = Path(td)
        runs = []
        for idx in (1, 2):
            out = td / f"run{idx}"
            cmd = [
                "decode-span",
                "--profile", "P-B01",
                "--mechanism", "NON_EQUIVALENCE_GUARD",
                "--source-file", SOURCE,
                "--line", "2945",
                "--seq", "1",
                "--out-dir", str(out),
                "--ledger", str(out / "receipts.jsonl"),
            ]
            rec = run_cli(cmd)
            runs.append(rec)
        json_out = [r["stdout_json"] or {} for r in runs]
        item_files = [Path(x["item_path"]) for x in json_out]
        gate_files = [Path(x["gate_path"]) for x in json_out]
        item_sha = [sha256_file(p) for p in item_files]
        gate_objs = [json.loads(p.read_text(encoding="utf-8")) for p in gate_files]
        # Negative fail-closed test: deferred profile must not generate.
        neg_out = td / "negative"
        neg = run_cli([
            "decode-span",
            "--profile", "P-D11",
            "--mechanism", "MATH_DOMAIN_GUARD",
            "--source-file", "source/12-EDD_12經統一工程解碼字典_藍圖.md",
            "--line", "192",
            "--out-dir", str(neg_out),
        ])
        # Verify-supply via CLI.
        vs = run_cli(["verify-supply", "--manifest", str(SESSION_DIR / "supply-v2" / "SUPPLY-MANIFEST.json")])
        vf = run_cli(["verify-value-field"])
        ok = (
            all(r["exit"] == 0 for r in runs)
            and item_sha[0] == item_sha[1]
            and gate_objs[0]["final_verdict"] == gate_objs[1]["final_verdict"] == "FINAL_PASS"
            and gate_objs[0]["output_digest"] == gate_objs[1]["output_digest"]
            and all(r["stdout_json"]["ledger_chain"]["ok"] for r in runs)
            and neg["exit"] != 0
            and (neg["stdout_json"] or {}).get("ok") is False
            and vs["exit"] == 0
            and vf["exit"] == 0
        )
        evidence = {
            "schema_version": 2,
            "kind": "E12_TRACK2_V2_E2E_FRESH_REPLAY",
            "generated_at_utc": utc_now(),
            "claim_ceiling": CLAIM_CEILING,
            "command": "scaffold/cli.py decode-span <pinned span> -> candidate -> semantic GATE -> ledger receipt",
            "runs": runs,
            "item_sha256_run1": item_sha[0],
            "item_sha256_run2": item_sha[1],
            "item_bytes_identical": item_sha[0] == item_sha[1],
            "gate_output_digest_run1": gate_objs[0]["output_digest"],
            "gate_output_digest_run2": gate_objs[1]["output_digest"],
            "gate_output_identical": gate_objs[0]["output_digest"] == gate_objs[1]["output_digest"],
            "final_verdict": gate_objs[0]["final_verdict"],
            "overlap_axes": {
                k: gate_objs[0]["overlap_axes"][k]["status"]
                for k in ("book_self_consistent", "e12_cross_book", "sunf_hmgf_overlap")
            },
            "plus1_status": gate_objs[0]["plus1"]["status"],
            "negative_deferred_profile": neg,
            "verify_supply": vs,
            "verify_value_field": vf,
            "ok": ok,
            "external_writes": 0,
            "mode": "CLEAN_TEMP_REPLAY",
        }
        write_json(SESSION_DIR / "evidence" / "E2E-RUN.json", evidence)
        write_json(SESSION_DIR / "evidence" / "FRESH-REPLAY.json", {
            "schema_version": 2,
            "kind": "E12_TRACK2_V2_FRESH_REPLAY_RECEIPT",
            "generated_at_utc": utc_now(),
            "claim_ceiling": CLAIM_CEILING,
            "ok": ok,
            "item_sha256_run1": item_sha[0],
            "item_sha256_run2": item_sha[1],
            "item_bytes_identical": item_sha[0] == item_sha[1],
            "gate_output_digest": gate_objs[0]["output_digest"],
            "e2e_ref": {"path": "evidence/E2E-RUN.json", "sha256": sha256_file(SESSION_DIR / "evidence" / "E2E-RUN.json")},
        })
        print(json.dumps({
            "ok": ok,
            "item_identical": item_sha[0] == item_sha[1],
            "gate_output_identical": gate_objs[0]["output_digest"] == gate_objs[1]["output_digest"],
            "final_verdict": gate_objs[0]["final_verdict"],
            "negative_exit": neg["exit"],
            "verify_supply_exit": vs["exit"],
            "verify_value_field_exit": vf["exit"],
        }, ensure_ascii=False, indent=2))
        return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
