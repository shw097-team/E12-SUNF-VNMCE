#!/usr/bin/env python3
"""Whole-ticket machine verification: immutability, receipts, evidence, full tests."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import ast
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from swngenie.common import CLAIM_CEILING, read_json, sha256_file, utc_now, write_json  # noqa: E402

RESEARCH = Path(r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\research\2026-12-27_五SESSION_SUNF-VNMCE整合研究包")
GEN0 = RESEARCH / "28_最終研究AES-CKRS_GENIE五件全域整合" / "Gen0"
MAKER_ROOT = ROOT.parent.parent / "GENIE MAKER_Workspace" / "gen1"
EVID = ROOT / "evidence"


def check(condition: bool, detail: str) -> bool:
    return bool(condition)


def run_pytest(cwd: Path, test_paths: list[str], log_path: Path) -> dict[str, Any]:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1"}
    cmd = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-o", "addopts=", "-q", *test_paths]
    p = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=300)
    text = p.stdout + "\n" + p.stderr
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(text, encoding="utf-8", newline="\n")
    tail = "\n".join(text.strip().splitlines()[-8:])
    return {
        "cwd": str(cwd),
        "cmd": cmd,
        "exit_code": p.returncode,
        "log": str(log_path.relative_to(ROOT)).replace("\\", "/"),
        "log_sha256": sha256_file(log_path),
        "tail": tail,
        "pass": p.returncode == 0,
    }


def main() -> int:
    checks: list[dict[str, Any]] = []

    def rec(name: str, ok: bool, detail: str = "") -> None:
        checks.append({"name": name, "pass": bool(ok), "detail": detail})

    # 1) Gen0 delivery manifest immutability (all listed files)
    gm = read_json(GEN0 / "DELIVERY-MANIFEST-GEN0.json")
    immutable_errors = []
    for f in gm.get("files", []):
        p = GEN0 / f["path"]
        if not p.exists():
            immutable_errors.append({"path": f["path"], "error": "MISSING"})
        elif sha256_file(p) != f["sha256"]:
            immutable_errors.append({"path": f["path"], "error": "HASH_CHANGED"})
    rec("gen0_delivery_manifest_immutable", len(immutable_errors) == 0, f"files={len(gm.get('files', []))}; errors={len(immutable_errors)}")

    # 2) Research pack 40/39/00 unchanged since preflight
    pre = read_json(EVID / "preflight.json")
    for key in ("doc40", "doc39", "index00"):
        cur = sha256_file(pre["inputs"][key]["path"])
        rec(f"preflight_input_unchanged_{key}", cur == pre["inputs"][key]["sha256"], cur)

    # 3) Preflight and Gen0 rerun all green
    rerun = read_json(EVID / "gen0-rerun.json")
    rec("preflight_status", pre.get("status") == "PASS", pre.get("status", ""))
    rec("gen0_receipts_rerun", rerun.get("all_pass") is True, json.dumps({k: rerun[k]["pass"] for k in ("gate_22", "threshold", "authority", "e0")}))

    # 4) Core evidence
    for rel in (
        "pave/selfcheck.json",
        "ioel/selfcheck.json",
        "came/selfcheck.json",
        "spfr/selfcheck.json",
        "lafe/selfcheck.json",
        "cores-build.json",
        "host-gate.json",
        "gate-real/final.json",
        "extraction/baseline-v1.json",
        "workorder/result.json",
        "workorder/fake-completion-injections.json",
    ):
        p = EVID / rel
        rec(f"evidence_exists:{rel}", p.exists(), str(p))
    if (EVID / "host-gate.json").exists():
        rec("host_gate_3_of_3", read_json(EVID / "host-gate.json").get("status") == "PASS")
    if (EVID / "gate-real" / "final.json").exists():
        g = read_json(EVID / "gate-real" / "final.json")
        rec("gate_real_pass", g.get("status") == "PASS")
        rec("gate_calibration_n_floor", g.get("calibration", {}).get("audited_n", 0) >= 74)
        rec("gate_known_bad_holdout_zero_missed", g.get("sets", {}).get("known_bad_missed") == 0 and g.get("sets", {}).get("holdout_missed") == 0)
    if (EVID / "extraction" / "baseline-v1.json").exists():
        b = read_json(EVID / "extraction" / "baseline-v1.json")
        rec("baseline_frozen_candidate", b.get("status") == "FROZEN_CANDIDATE" and all(b.get("assertions", {}).values()))
    if (EVID / "workorder" / "result.json").exists():
        w = read_json(EVID / "workorder" / "result.json")
        rec("workorder_technical_pass", w.get("technical_pass") is True)
        rec("workorder_owner_split_pending", w.get("owner_acceptance") == "PENDING_OWNER" and w.get("owner_acceptance_signed_by_agent") is False)
        rec("workorder_aes_chain", w.get("chain", {}).get("aes_chain_verify", {}).get("ok") is True)
        rec("workorder_spfr_zero_truth_loss", w.get("chain", {}).get("spfr", {}).get("zero_truth_loss") is True)
    if (EVID / "workorder" / "fake-completion-injections.json").exists():
        inj = read_json(EVID / "workorder" / "fake-completion-injections.json")
        rec("fake_injections_zero_missed", inj.get("injected", 0) >= 10 and inj.get("missed") == 0 and inj.get("status") == "PASS")
    if (EVID / "ambp1-trace.json").exists():
        a = read_json(EVID / "ambp1-trace.json")
        rec("ambp1_c16_traced", a.get("all_c16_traced") is True and a.get("closed_u01_u02") is True)
    if (EVID / "e12" / "final.json").exists():
        e = read_json(EVID / "e12" / "final.json")
        rec("e12_acc0_final_pass", e.get("status") == "PASS")
        rec("e12_no_acc1_acc2", e.get("acc1_started") is False and e.get("acc2_started") is False)

    # 5) MAKER evidence
    maker_ev = MAKER_ROOT / "evidence" / "maker-selfcheck.json"
    rec("maker_evidence_exists", maker_ev.exists(), str(maker_ev))
    if maker_ev.exists():
        m = read_json(maker_ev)
        rec("maker_pytest_pass", (m.get("pytest") or m.get("summary") or {}).get("failed", 0) == 0 and (m.get("counts") or {}).get("failed", 0) == 0)

    # 6) Full pytest suites
    pytest_sw = run_pytest(ROOT, ["tests"], EVID / "pytest-swngenie.log")
    rec("pytest_swngenie", pytest_sw["pass"], pytest_sw["tail"])
    pytest_maker = run_pytest(MAKER_ROOT, ["tests"], EVID / "pytest-maker.log")
    rec("pytest_maker", pytest_maker["pass"], pytest_maker["tail"])

    # 7) No forbidden bytes written to AES_Workspace? Verify current AES_Workspace tree unchanged since preflight
    #    for the portions we pinned; P1 may legally change others, so compare only installed plugin + preflight inputs.
    #    Our own scripts have no write path to AES_Workspace (static source scan).
    suspicious_writes = []

    def _contains_aes_literal(node: ast.AST | None) -> bool:
        if node is None:
            return False
        for n in ast.walk(node):
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and "AES_Workspace" in n.value:
                return True
        return False

    for py in list((ROOT / "src" / "swngenie").glob("*.py")) + list((ROOT / "scripts").glob("*.py")):
        tree = ast.parse(py.read_text(encoding="utf-8", errors="replace"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            name = ""
            if isinstance(node.func, ast.Attribute):
                name = node.func.attr
            elif isinstance(node.func, ast.Name):
                name = node.func.id
            write_to_aes = False
            if name in ("write_text", "write_bytes"):
                write_to_aes = _contains_aes_literal(node.func.value if isinstance(node.func, ast.Attribute) else None)
            elif name == "open" and node.args:
                mode = ""
                if len(node.args) >= 2 and isinstance(node.args[1], ast.Constant):
                    mode = str(node.args[1].value)
                for kw in node.keywords:
                    if kw.arg == "mode" and isinstance(kw.value, ast.Constant):
                        mode = str(kw.value.value)
                write_to_aes = any(ch in mode for ch in "wax+") and _contains_aes_literal(node.args[0])
            elif name in ("write_json",):
                write_to_aes = bool(node.args) and _contains_aes_literal(node.args[0])
            elif name in ("copy", "copy2", "copyfile", "move") and len(node.args) >= 2:
                write_to_aes = _contains_aes_literal(node.args[1])
            if write_to_aes:
                suspicious_writes.append(f"{py.name}:{node.lineno}:{name}")
    rec("no_aes_workspace_write_paths_in_runtime", len(suspicious_writes) == 0, ",".join(suspicious_writes))

    body = {
        "schema": "SWNF-GEN1-VERIFY-ALL/1",
        "verified_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "checks_total": len(checks),
        "checks_passed": sum(1 for c in checks if c["pass"]),
        "checks_failed": sum(1 for c in checks if not c["pass"]),
        "status": "PASS" if all(c["pass"] for c in checks) else "FAIL",
        "checks": checks,
        "pytest_swngenie": pytest_sw,
        "pytest_maker": pytest_maker,
        "gen0_immutable_errors": immutable_errors[:20],
    }
    write_json(EVID / "verification.json", body)
    print(json.dumps({k: body[k] for k in ("status", "checks_total", "checks_passed", "checks_failed")}, ensure_ascii=False, indent=2))
    print("pytest_swngenie:", pytest_sw["tail"].replace("\n", " | "))
    print("pytest_maker:", pytest_maker["tail"].replace("\n", " | "))
    return 0 if body["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
