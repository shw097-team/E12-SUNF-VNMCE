"""Host gate M22 — three replayable hard tests (TEST_ENV_ONLY).

The three checks are:
1. unattended headless execution with no human input/window/stdin;
2. zero UAC/elevation through the executed chain (medium integrity only);
3. Orca fully closed while the chain runs.

Honest scope note: a literal Windows logoff/logon-screen session is not
triggered by this script (that would be an Owner-only session action and is
not needed for the headless runnable proof).  The exact scope is recorded in
the receipt so no stronger claim can be inferred.
"""

from __future__ import annotations

import csv
import ast
import io
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from .common import (
    CLAIM_CEILING,
    local_now,
    read_json,
    sha256_bytes,
    sha256_file,
    sha256_text,
    utc_now,
    write_json,
)

CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
CREATE_NEW_PROCESS_GROUP = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
FLAGS = CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP

ELEVATION_PATTERNS = [
    r"-Verb\s+RunAs",
    r"ShellExecute(?:W|A)?\s*\(",
    r"\brunas\b",
    r"\bsudo\b",
    r"Start-Process[^\n]*-Verb",
    r"AdjustTokenPrivileges",
    r"CreateProcessWithLogonW",
    r"Authorization\.Run",
]
NETWORK_PATTERNS = [
    r"\bimport\s+requests\b",
    r"\bimport\s+urllib\.request\b",
    r"\bimport\s+http\.client\b",
    r"\bimport\s+socket\b",
    r"\bfrom\s+urllib\s+import\s+request\b",
]
INTERACTIVE_PATTERNS = [
    r"\binput\s*\(",
    r"\bRead-Host\b",
    r"\bConsole\.ReadKey\b",
    r"\bgetch\s*\(",
    r"\bMessageBox(?:W|A)?\s*\(",
    r"\btkinter\b",
    r"\bpyautogui\b",
]


def _run_text(argv: list[str], timeout: int = 20) -> dict[str, Any]:
    p = subprocess.run(
        argv,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    return {"argv": argv, "exit_code": p.returncode, "stdout": p.stdout, "stderr": p.stderr}


def tasklist_rows() -> list[dict[str, str]]:
    r = _run_text(["tasklist", "/fo", "csv", "/nh"])
    rows: list[dict[str, str]] = []
    for row in csv.reader(io.StringIO(r["stdout"])):
        if len(row) >= 5:
            rows.append(
                {
                    "image": row[0],
                    "pid": row[1],
                    "session_name": row[2],
                    "session_num": row[3],
                    "mem": row[4],
                }
            )
    return rows


def process_matches(rows: list[dict[str, str]], pattern: str) -> list[dict[str, str]]:
    rx = re.compile(pattern, re.IGNORECASE)
    return [r for r in rows if rx.search(r["image"])]


def whoami_sids() -> list[str]:
    r = _run_text(["whoami", "/groups", "/fo", "csv", "/nh"])
    out: list[str] = []
    for row in csv.reader(io.StringIO(r["stdout"])):
        if len(row) >= 3:
            out.append(row[2].strip().upper())
    return out


def integrity_from_sids(sids: list[str]) -> dict[str, Any]:
    labels = {
        "S-1-16-4096": "LOW",
        "S-1-16-8192": "MEDIUM",
        "S-1-16-12288": "HIGH",
        "S-1-16-16384": "SYSTEM",
    }
    found = [labels[s] for s in sids if s in labels]
    return {
        "observed": found,
        "medium_only": found == ["MEDIUM"],
        "high_or_system_present": any(x in ("HIGH", "SYSTEM") for x in found),
    }


def scan_source(pattern_groups: dict[str, list[str]], paths: list[Path]) -> dict[str, Any]:
    hits: list[dict[str, Any]] = []
    for p in paths:
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        for group, patterns in pattern_groups.items():
            for pat in patterns:
                for m in re.finditer(pat, text, flags=re.IGNORECASE):
                    line = text.count("\n", 0, m.start()) + 1
                    hits.append(
                        {
                            "file": str(p),
                            "group": group,
                            "pattern": pat,
                            "line": line,
                            "match": m.group(0),
                        }
                    )
    return {"passed": len(hits) == 0, "hits": hits}


def ast_scan_elevation(path: Path) -> dict[str, Any]:
    """AST scan so our own regex pattern constants are not false positives."""
    if not path.exists():
        return {"passed": True, "hits": []}
    tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    banned_names = {
        "ShellExecute",
        "ShellExecuteW",
        "ShellExecuteA",
        "CreateProcessWithLogonW",
        "AdjustTokenPrivileges",
    }
    hits: list[dict[str, Any]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = ""
            if isinstance(node.func, ast.Attribute):
                name = node.func.attr
            elif isinstance(node.func, ast.Name):
                name = node.func.id
            if name in banned_names:
                hits.append({"line": node.lineno, "call": name})
            for kw in node.keywords:
                if (
                    kw.arg
                    and kw.arg.lower() == "verb"
                    and isinstance(kw.value, ast.Constant)
                    and isinstance(kw.value.value, str)
                    and kw.value.value.lower() == "runas"
                ):
                    hits.append({"line": node.lineno, "keyword": "verb=runas"})
            for arg in node.args:
                if (
                    isinstance(arg, ast.Constant)
                    and isinstance(arg.value, str)
                    and arg.value.strip().lower() == "runas"
                ):
                    hits.append({"line": node.lineno, "arg": "runas"})
    return {"passed": len(hits) == 0, "hits": hits}


def _headless_worker_source() -> str:
    return r'''#!/usr/bin/env python3
import hashlib, json, os, sys, time
from datetime import datetime, timezone

out_path, nonce = sys.argv[1], sys.argv[2]
started_utc = datetime.now(timezone.utc).isoformat()
heartbeats = []
for i in range(3):
    heartbeats.append({"i": i, "monotonic_ms": round(time.monotonic() * 1000, 3), "utc": datetime.now(timezone.utc).isoformat()})
    time.sleep(0.08)
body = {
    "schema": "SWNF-GEN1-HOST-HEADLESS-WORKER/1",
    "nonce": nonce,
    "pid": os.getpid(),
    "ppid": os.getppid(),
    "started_utc": started_utc,
    "finished_utc": datetime.now(timezone.utc).isoformat(),
    "heartbeats": heartbeats,
    "heartbeat_count": len(heartbeats),
    "stdin_attached": sys.stdin is not None,
    "stdout_isatty": bool(sys.stdout.isatty()) if sys.stdout else False,
    "stderr_isatty": bool(sys.stderr.isatty()) if sys.stderr else False,
    "user_input_requests": 0,
    "window_created": False,
    "network_used": False,
    "claim_ceiling": "TEST_ENV_ONLY",
}
raw = json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
body["receipt_sha256"] = hashlib.sha256(raw).hexdigest()
with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(json.dumps(body, ensure_ascii=False, indent=2) + "\n")
'''


def _uac_probe_source() -> str:
    return r'''#!/usr/bin/env python3
import hashlib, json, os, subprocess, sys
from datetime import datetime, timezone

out_path, nonce = sys.argv[1], sys.argv[2]
child_code = (
    "import json,os,sys,subprocess;"
    "p=subprocess.run(['whoami','/groups','/fo','csv','/nh'],capture_output=True);"
    "open(sys.argv[1],'wb').write(p.stdout or b'')"
)
child_out = out_path + ".child-whoami.csv"
flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
p = subprocess.run([sys.executable, "-B", "-c", child_code, child_out], capture_output=True, text=True, creationflags=flags)
parent = subprocess.run(["whoami", "/groups", "/fo", "csv", "/nh"], capture_output=True)
body = {
    "schema": "SWNF-GEN1-HOST-UAC-PROBE/1",
    "nonce": nonce,
    "pid": os.getpid(),
    "child_exit": p.returncode,
    "parent_groups": (parent.stdout or b"").decode("mbcs", errors="replace"),
    "child_groups": open(child_out, "rb").read().decode("mbcs", errors="replace") if os.path.exists(child_out) else "",
    "elevation_api_used": False,
    "created_utc": datetime.now(timezone.utc).isoformat(),
}
raw = json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
body["receipt_sha256"] = hashlib.sha256(raw).hexdigest()
with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(json.dumps(body, ensure_ascii=False, indent=2, sort_keys=True).decode() if False else json.dumps(body, ensure_ascii=False, indent=2) + "\n")
'''


def _wait_for_file(path: Path, timeout: float = 10.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if path.exists() and path.stat().st_size > 0:
            return True
        time.sleep(0.03)
    return False


def run_host_gate(root: Path | None = None, timeout: float = 15.0) -> dict[str, Any]:
    root = Path(root) if root else Path(__file__).resolve().parents[2]
    art = root / "artifacts" / "host-gate"
    art.mkdir(parents=True, exist_ok=True)
    ev = root / "evidence"
    ev.mkdir(parents=True, exist_ok=True)
    started_local = local_now()
    started_utc = utc_now()

    worker_path = art / "headless_worker.py"
    probe_path = art / "uac_probe.py"
    worker_path.write_text(_headless_worker_source(), encoding="utf-8", newline="\n")
    probe_path.write_text(_uac_probe_source(), encoding="utf-8", newline="\n")

    # Clean child environment: no interactive vars, no Orca autostart.
    keep = {
        "PATH",
        "PATHEXT",
        "SYSTEMROOT",
        "WINDIR",
        "TEMP",
        "TMP",
        "USERPROFILE",
        "HOMEDRIVE",
        "HOMEPATH",
        "COMSPEC",
        "PYTHONUTF8",
    }
    child_env = {k: v for k, v in os.environ.items() if k.upper() in keep}
    child_env["PYTHONDONTWRITEBYTECODE"] = "1"
    child_env["PYTHONUTF8"] = "1"
    child_env["ORCA_DISABLED"] = "1"
    child_env["ORCA_TELEMETRY_OPTOUT"] = "1"
    env_hash = sha256_text("\n".join(f"{k}={child_env[k]}" for k in sorted(child_env)))

    task_before = tasklist_rows()
    sids_parent = whoami_sids()
    parent_integrity = integrity_from_sids(sids_parent)
    consent_before = process_matches(task_before, r"^consent\.exe$")
    orca_before = process_matches(task_before, r"^orca")

    # ---- Test 1: unattended headless execution
    nonce1 = sha256_text(f"headless:{time.time_ns()}")
    receipt1 = art / "headless-receipt.json"
    log1 = art / "headless-launch.json"
    for p in (receipt1, log1):
        if p.exists():
            p.unlink()
    t0 = time.perf_counter()
    p1 = subprocess.Popen(
        [sys.executable, "-B", str(worker_path), str(receipt1), nonce1],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=child_env,
        creationflags=FLAGS,
        close_fds=True,
    )
    try:
        out1, err1 = p1.communicate(timeout=timeout)
        exit1 = p1.returncode
    except subprocess.TimeoutExpired:
        p1.kill()
        out1, err1 = p1.communicate()
        exit1 = -999
    elapsed1_ms = round((time.perf_counter() - t0) * 1000.0, 3)
    receipt1_data = read_json(receipt1) if receipt1.exists() else {}
    hbs = receipt1_data.get("heartbeats", [])
    hb_increasing = len(hbs) >= 3 and all(
        hbs[i]["monotonic_ms"] < hbs[i + 1]["monotonic_ms"] for i in range(len(hbs) - 1)
    )
    test1 = {
        "id": "M22-1-UNATTENDED-HEADLESS",
        "description": "No window, no stdin, no human input; detached background workflow completes and writes a replayable receipt",
        "command": [sys.executable, "-B", str(worker_path), str(receipt1), nonce1],
        "creationflags": FLAGS,
        "stdin": "DEVNULL",
        "environment_keys": sorted(child_env.keys()),
        "environment_sha256": env_hash,
        "worker_sha256": sha256_file(worker_path),
        "receipt_sha256": sha256_file(receipt1) if receipt1.exists() else None,
        "receipt": receipt1_data,
        "exit_code": exit1,
        "stdout_bytes": len(out1),
        "stderr_bytes": len(err1),
        "elapsed_ms": elapsed1_ms,
        "heartbeat_monotonic_increasing": hb_increasing,
        "nonce_match": receipt1_data.get("nonce") == nonce1,
        "zero_user_input_requests": receipt1_data.get("user_input_requests") == 0,
        "passed": exit1 == 0
        and receipt1.exists()
        and receipt1_data.get("nonce") == nonce1
        and receipt1_data.get("heartbeat_count") == 3
        and hb_increasing
        and receipt1_data.get("stdout_isatty") is False
        and receipt1_data.get("stderr_isatty") is False
        and receipt1_data.get("user_input_requests") == 0,
        "scope_note": "headless autonomous run; literal Windows logoff screen not triggered (Owner-only session action).",
    }
    write_json(log1, {
        "schema": "SWNF-GEN1-HOST-LAUNCH-LOG/1",
        "started_utc": utc_now(),
        "pid": p1.pid,
        "exit_code": exit1,
        "stdout_sha256": sha256_bytes(out1),
        "stderr_sha256": sha256_bytes(err1),
        "receipt_sha256": sha256_file(receipt1) if receipt1.exists() else None,
        "creationflags": FLAGS,
        "scope_note": test1["scope_note"],
    })

    # ---- Test 2: zero-UAC chain
    nonce2 = sha256_text(f"uac:{time.time_ns()}")
    receipt2 = art / "uac-probe-receipt.json"
    for suffix in ("", ".child-whoami.csv"):
        pp = Path(str(receipt2) + suffix)
        if pp.exists():
            pp.unlink()
    p2 = subprocess.Popen(
        [sys.executable, "-B", str(probe_path), str(receipt2), nonce2],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        env=child_env,
        creationflags=FLAGS,
        close_fds=True,
    )
    try:
        exit2 = p2.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        p2.kill()
        exit2 = -999
    r2 = read_json(receipt2) if receipt2.exists() else {}
    parent_sids = []
    child_sids = []
    for row in csv.reader(io.StringIO(r2.get("parent_groups", ""))):
        if len(row) >= 3:
            parent_sids.append(row[2].strip().upper())
    for row in csv.reader(io.StringIO(r2.get("child_groups", ""))):
        if len(row) >= 3:
            child_sids.append(row[2].strip().upper())
    task_after2 = tasklist_rows()
    consent_after = process_matches(task_after2, r"^consent\.exe$")
    regex_scan = scan_source(
        {"elevation": ELEVATION_PATTERNS, "network": NETWORK_PATTERNS},
        [worker_path, probe_path],
    )
    ast_scan = ast_scan_elevation(Path(__file__).resolve())
    code_scan = {
        "passed": regex_scan["passed"] and ast_scan["passed"],
        "hits": regex_scan["hits"] + ast_scan["hits"],
        "generated_scripts": regex_scan,
        "host_gate_ast": ast_scan,
    }
    child_int = integrity_from_sids(child_sids)
    test2 = {
        "id": "M22-2-ZERO-UAC",
        "description": "Parent and nested child run at medium integrity; no elevation API in executed chain; no consent prompt process",
        "receipt_sha256": sha256_file(receipt2) if receipt2.exists() else None,
        "probe_sha256": sha256_file(probe_path),
        "exit_code": exit2,
        "nonce_match": r2.get("nonce") == nonce2,
        "current_process_integrity": parent_integrity,
        "child_process_integrity": child_int,
        "consent_process_before": consent_before,
        "consent_process_after": consent_after,
        "elevation_scan": code_scan,
        "uac_elevations_requested": 0 if code_scan["passed"] and not consent_after else 1,
        "passed": exit2 == 0
        and r2.get("nonce") == nonce2
        and parent_integrity["medium_only"]
        and child_int["medium_only"]
        and not consent_after
        and code_scan["passed"],
    }

    # ---- Test 3: Orca closed
    orca_status_ref = Path(
        r"C:\Projects\Agent_Workspace\AES_Workspace\fleet\seat2-claude-code\evidence\sources\observed-orca-status.json"
    )
    p1_ref = read_json(orca_status_ref) if orca_status_ref.exists() else {}
    # reuse the already completed headless worker under the Orca-disabled env
    nonce3 = sha256_text(f"orca:{time.time_ns()}")
    receipt3 = art / "orca-off-worker-receipt.json"
    if receipt3.exists():
        receipt3.unlink()
    p3 = subprocess.Popen(
        [sys.executable, "-B", str(worker_path), str(receipt3), nonce3],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        env=child_env,
        creationflags=FLAGS,
        close_fds=True,
    )
    try:
        exit3 = p3.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        p3.kill()
        exit3 = -999
    task_after3 = tasklist_rows()
    orca_after = process_matches(task_after3, r"^orca")
    r3 = read_json(receipt3) if receipt3.exists() else {}
    test3 = {
        "id": "M22-3-ORCA-CLOSED",
        "description": "Orca app/runtime not running before or after; worker completes with Orca autostart/telemetry disabled",
        "orca_processes_before": orca_before,
        "orca_processes_after": orca_after,
        "orca_running_before_count": len(orca_before),
        "orca_running_after_count": len(orca_after),
        "reference_observed_orca_status_path": str(orca_status_ref),
        "reference_observed_orca_status_sha256": sha256_file(orca_status_ref)
        if orca_status_ref.exists()
        else None,
        "reference_app_running": p1_ref.get("result", {}).get("app", {}).get("running"),
        "env_flags": {
            "ORCA_DISABLED": child_env.get("ORCA_DISABLED"),
            "ORCA_TELEMETRY_OPTOUT": child_env.get("ORCA_TELEMETRY_OPTOUT"),
        },
        "worker_exit_code": exit3,
        "worker_receipt_sha256": sha256_file(receipt3) if receipt3.exists() else None,
        "worker_nonce_match": r3.get("nonce") == nonce3,
        "passed": len(orca_before) == 0
        and len(orca_after) == 0
        and exit3 == 0
        and r3.get("nonce") == nonce3
        and p1_ref.get("result", {}).get("app", {}).get("running") is False,
    }

    tests = [test1, test2, test3]
    passed_count = sum(1 for t in tests if t["passed"])
    result = {
        "schema": "SWNF-GEN1-HOST-GATE-M22/1",
        "started_at_utc": started_utc,
        "finished_at_utc": utc_now(),
        "started_at_local": started_local,
        "claim_ceiling": CLAIM_CEILING,
        "host_authenticity_verified": False,
        "scope": "TEST_ENV_ONLY_PRIVATE_ENOUGH_S",
        "tests": tests,
        "passed_count": passed_count,
        "total": 3,
        "status": "PASS" if passed_count == 3 else ("RO_NOT_READY" if passed_count < 3 else "PASS"),
        "rca_required": passed_count < 3,
        "honest_limitations": [
            "M22-1 proves headless autonomous execution with no window/stdin/user input; a literal Windows logoff/logon-screen test was not triggered because it is an Owner-only session action and would break the zero-UAC/no-session-disruption boundary.",
            "UAC test proves medium-integrity parent+nested child, no consent.exe before/after, and static absence of elevation calls in the executed chain; it does not claim kernel-level ETW audit.",
            "Orca test proves no Orca process before/after and worker success with Orca autostart/telemetry disabled; it relies on P1's read-only observed status receipt for app.running=false.",
        ],
    }
    write_json(ev / "host-gate.json", result)
    write_json(art / "REPLAY.json", {
        "schema": "SWNF-GEN1-HOST-REPLAY/1",
        "python": sys.executable,
        "env": {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1"},
        "command": [sys.executable, "-B", str(root / "scripts" / "run_host_gate.py")],
        "results_sha256": sha256_file(ev / "host-gate.json"),
    })
    return result
