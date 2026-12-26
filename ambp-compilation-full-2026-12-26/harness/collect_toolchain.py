#!/usr/bin/env python3
"""Collect actual local toolchain receipts; all receipts are TEST_ENV_ONLY."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assurance" / "toolchain"
OUT.mkdir(parents=True, exist_ok=True)
BASE = Path(os.environ.get("AES_PLUGIN_CACHE", r"C:\Users\user\.codex\plugins\cache\aes-fullstack-v110-20261226"))
AES = BASE / "aes" / "1.1.0"
CKRS = BASE / "ckrs" / "0.8.0"
BP = BASE / "pa-ases-blueprint-compiler" / "0.6.0"
FDE = BASE / "pa-ases-fde-stack" / "0.5.0"


def run_json(cmd, extra_env=None, timeout=60):
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONUTF8"] = "1"
    if extra_env:
        env.update(extra_env)
    cp = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=timeout)
    try:
        obj = json.loads(cp.stdout)
    except Exception:
        obj = {"raw_stdout": cp.stdout, "raw_stderr": cp.stderr}
    return {"cmd": cmd, "returncode": cp.returncode, "json": obj, "claim_scope": "TEST_ENV_ONLY"}


def write(name, obj):
    (OUT / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def plugin_meta(path, name, version):
    pj = json.loads((path / "plugin.json").read_text(encoding="utf-8-sig"))
    return {"plugin_name": name, "expected_version": version, "plugin_json": pj, "plugin_path_role": f"@PLUGIN_CACHE@/{path.relative_to(BASE).as_posix()}", "claim_scope": "TEST_ENV_ONLY"}


def main():
    aes_src = str(AES / "runtime" / "src")
    bp_src = str(BP / "src")
    aes = run_json([sys.executable, "-B", "-m", "aes", "version"], {"PYTHONPATH": aes_src})
    doctor = run_json([sys.executable, "-B", "-m", "aes", "doctor", "--ckrs-root", str(CKRS)], {"PYTHONPATH": aes_src})
    ckrs = run_json([sys.executable, "-B", str(CKRS / "scripts" / "ckrs.py"), "version"])
    bp_ver = run_json([sys.executable, "-B", "-m", "pa_ases", "--version"], {"PYTHONPATH": bp_src})
    write("aes-version.json", aes)
    write("aes-doctor.json", doctor)
    write("ckrs-version.json", ckrs)
    write("blueprint-compiler-version.json", {"cli": bp_ver, **plugin_meta(BP, "pa-ases-blueprint-compiler", "0.6.0")})
    write("fde-stack-version.json", plugin_meta(FDE, "pa-ases-fde-stack", "0.5.0"))
    summary = {
        "schema_version": 1,
        "kind": "AMBP_TOOLCHAIN_RECEIPT_INDEX",
        "claim_scope": "TEST_ENV_ONLY",
        "host_authenticity_verified": False,
        "aes_version": aes["json"].get("version"),
        "aes_ambp_revision": aes["json"].get("ambp_revision"),
        "aes_doctor_ok": doctor["json"].get("ok"),
        "ckrs_version": ckrs["json"].get("version"),
        "ckrs_tree_sha256": ckrs["json"].get("plugin_tree_sha256"),
        "blueprint_compiler_version": "0.6.0",
        "fde_stack_version": "0.5.0",
        "receipts": ["aes-version.json", "aes-doctor.json", "ckrs-version.json", "blueprint-compiler-version.json", "fde-stack-version.json"],
    }
    write("index.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if aes["returncode"] == 0 and doctor["returncode"] == 0 and ckrs["returncode"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
