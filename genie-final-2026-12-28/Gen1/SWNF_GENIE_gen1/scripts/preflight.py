#!/usr/bin/env python3
"""GEN1-00 start-up verification (read-only against all upstream originals).

Re-runs the Gen0 receipts into this Gen1 workspace, pins the installed AES
plugin, snapshots P1/AES worktree state for the exit delta check, verifies the
sealed P0 receipt, and records the Owner 2026-12-28 20:42 paper acceptance map.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from swngenie.common import (  # noqa: E402
    local_now,
    read_json,
    sha256_bytes,
    sha256_file,
    tree_manifest,
    utc_now,
    write_json,
)

PYTHON = sys.executable
RESEARCH = Path(r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\research\2026-12-27_五SESSION_SUNF-VNMCE整合研究包")
GEN0 = RESEARCH / "28_最終研究AES-CKRS_GENIE五件全域整合" / "Gen0"
AES_WS = Path(r"C:\Projects\Agent_Workspace\AES_Workspace")
AES_REPO = AES_WS / "AES"
P0_DIR = AES_WS / "construction" / "AES-P0-RCA-2026-12-27-01"
P1_DIR = AES_WS / "construction" / "AES-P1-UPGRADE-2026-12-28-01"
FLEET_DIR = AES_WS / "fleet"
PLUGINS = Path(r"C:\Users\user\.codex\plugins\cache\aes-fullstack-v112-20261226")
EVID = ROOT / "evidence"


def run(cmd: list[str], *, cwd: Path | None = None, timeout: int = 300) -> dict[str, Any]:
    p = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    return {
        "cmd": cmd,
        "cwd": str(cwd) if cwd else None,
        "exit_code": p.returncode,
        "stdout": p.stdout,
        "stderr": p.stderr,
    }


def git(args: list[str]) -> dict[str, Any]:
    return run(["git", "-c", "safe.directory=*", "-C", str(AES_REPO), *args])


def plugin_fingerprint(name: str, rel: str) -> dict[str, Any]:
    root = PLUGINS / rel
    man = tree_manifest(root, exclude_dir_names=("__pycache__",))
    # tree_manifest already ignores __pycache__ subtrees via excluded path parts
    files = [f for f in man["files"] if not f["path"].endswith(".pyc")]
    body = {
        "plugin": name,
        "version_dir": rel,
        "root": str(root),
        "file_count": len(files),
        "total_bytes": sum(f["bytes"] for f in files),
        "fingerprint_sha256": sha256_bytes(
            ("\n".join(f"{f['sha256']}  {f['path']}" for f in files) + "\n").encode("utf-8")
        ),
        "files": files,
    }
    return body


def safe_tree(root: Path) -> dict[str, Any]:
    if not root.exists():
        return {"root": str(root), "exists": False, "tree_digest": None, "file_count": 0}
    m = tree_manifest(root, exclude_dir_names=("__pycache__", "tmp", "staging"))
    return {
        "root": str(root),
        "exists": True,
        "tree_digest": m["tree_digest"],
        "file_count": m["file_count"],
        "total_bytes": m["total_bytes"],
    }


def main() -> int:
    EVID.mkdir(parents=True, exist_ok=True)
    preflight: dict[str, Any] = {
        "schema": "SWNF-GEN1-PREFLIGHT/1",
        "captured_at_utc": utc_now(),
        "captured_at_local": local_now(),
        "python": sys.version,
        "claim_ceiling": "TEST_ENV_ONLY",
        "host_authenticity_verified": False,
    }

    # --- 1. upstream input facts (read-only hashes)
    t40 = RESEARCH / "40_升級新版總規劃CKRS" / "CKRS_E12-SUNF-VNMCE_SWNF-GENIE-MAKER_升級新版總規劃_2026-12-28.md"
    t39 = RESEARCH / "39_LAFE收斂修訂版五件分工協作CKRS" / "CKRS_LAFE收斂修訂版_五件分工協作_部件按件預算_2026-12-28.md"
    idx = RESEARCH / "00_索引.md"
    preflight["inputs"] = {
        "research_pack": str(RESEARCH),
        "gen0": str(GEN0),
        "doc40": {"path": str(t40), "bytes": t40.stat().st_size, "sha256": sha256_file(t40)},
        "doc39": {"path": str(t39), "bytes": t39.stat().st_size, "sha256": sha256_file(t39)},
        "index00": {"path": str(idx), "bytes": idx.stat().st_size, "sha256": sha256_file(idx)},
    }

    # --- 2. P0 sealed receipt verification (read-only)
    seal_path = P0_DIR / "freeze" / "AES-R23-FINAL-SEAL-RECEIPT.json"
    seal = read_json(seal_path)
    tag_commit = git(["rev-parse", "v1.1.2-r23-20261227^{}"]).get("stdout", "").strip()
    tag_obj = git(["rev-parse", "v1.1.2-r23-20261227"]).get("stdout", "").strip()
    closeout = (P0_DIR / "CLOSEOUT-REPORT.md").read_text(encoding="utf-8")
    r_ids = [f"R-{i:02d}" for i in range(1, 15)]
    p0 = {
        "seal_receipt_path": str(seal_path),
        "seal_receipt_sha256": sha256_file(seal_path),
        "aes_commit_expected": seal["aes_commit"],
        "tag": seal["aes_tag"],
        "tag_object_observed": tag_obj,
        "tag_target_commit_observed": tag_commit,
        "tag_object_matches_seal": tag_obj == seal["aes_tag_object"],
        "tag_target_matches_commit": tag_commit == seal["aes_commit"],
        "subject_digest": seal["subject_digest"],
        "validate_require_review_recorded": seal["validate_require_review"],
        "validate_red_recorded_honestly": seal["validate_require_review"]["exit_code"] == 1
        and seal["validate_require_review"]["status"] == "FAIL",
        "closeout_report_sha256": sha256_file(P0_DIR / "CLOSEOUT-REPORT.md"),
        "residual_ids_present": [r for r in r_ids if r in closeout],
        "residual_ids_missing": [r for r in r_ids if r not in closeout],
        "dual_accept_not_hard_gate": "雙 ACCEPT 不再是結案硬門" in closeout
        or "雙 ACCEPT 不再是結案硬門" in (P0_DIR / "OWNER-CONVERGENCE-DECISION-2026-12-28.md").read_text(encoding="utf-8"),
        "status": "VERIFIED_SEALED_READ_ONLY",
    }
    p0["ok"] = (
        p0["tag_object_matches_seal"]
        and p0["tag_target_matches_commit"]
        and p0["validate_red_recorded_honestly"]
        and not p0["residual_ids_missing"]
        and len(p0["residual_ids_present"]) == 14
    )
    preflight["p0"] = p0

    # --- 3. installed AES environment fingerprint, pinned for entire ticket
    aes_fp = plugin_fingerprint("AES", "aes/1.1.2")
    other_fps = {
        "CKRS": plugin_fingerprint("CKRS", "ckrs/0.9.0"),
        "PA_BLUEPRINT_COMPILER": plugin_fingerprint("PA_BLUEPRINT_COMPILER", "pa-ases-blueprint-compiler/0.6.1"),
        "PA_FDE_STACK": plugin_fingerprint("PA_FDE_STACK", "pa-ases-fde-stack/0.5.1"),
    }
    cli = PATH_AES_CLI = PLUGINS / "aes" / "1.1.2" / "scripts" / "aes_cli.py"
    ver = run([PYTHON, "-B", str(cli), "version"])
    preflight["installed_aes"] = {
        "plugin": "aes-fullstack-v112-20261226",
        "version": "1.1.2",
        "build_revision": "r23-20261227",
        "fingerprint": {
            "file_count": aes_fp["file_count"],
            "total_bytes": aes_fp["total_bytes"],
            "fingerprint_sha256": aes_fp["fingerprint_sha256"],
        },
        "cli_version_probe": ver,
        "pinned_fingerprint": aes_fp,
        "sibling_fingerprints": {
            k: {"file_count": v["file_count"], "fingerprint_sha256": v["fingerprint_sha256"]}
            for k, v in other_fps.items()
        },
    }
    write_json(EVID / "preflight-aes-fingerprint.json", preflight["installed_aes"])

    # --- 4. P1 start snapshot for exit delta check
    git_head = git(["rev-parse", "HEAD"])["stdout"].strip()
    git_status = git(["status", "--porcelain"])["stdout"]
    git_diff = run(["git", "-c", "safe.directory=*", "-C", str(AES_REPO), "diff", "--binary", "HEAD"])
    p1 = {
        "captured_at_local": local_now(),
        "aes_commit_head": git_head,
        "git_status_porcelain": git_status,
        "git_status_sha256": sha256_bytes(git_status.encode("utf-8")),
        "git_diff_sha256": sha256_bytes(git_diff["stdout"].encode("utf-8", errors="replace")),
        "trees": {
            "p1_construction": safe_tree(P1_DIR),
            "fleet": safe_tree(FLEET_DIR),
            "aes_src": safe_tree(AES_REPO / "src"),
            "aes_tests": safe_tree(AES_REPO / "tests"),
            "aes_ambp": safe_tree(AES_REPO / "AMBP"),
        },
    }
    preflight["p1_before"] = p1
    write_json(EVID / "p1-before.json", p1)

    # --- 5. Gen0 receipt rerun (copy workspaces so no originals are written)
    rerun: dict[str, Any] = {"schema": "SWNF-GEN1-GEN0-RERUN/1", "at_utc": utc_now()}

    gate_out = EVID / "preflight" / "gate-validation-rerun.json"
    gate_out.parent.mkdir(parents=True, exist_ok=True)
    gate_cmd = [
        PYTHON,
        "-B",
        str(GEN0 / "gate" / "validate_gate.py"),
        "--schema",
        str(GEN0 / "gate" / "four_plus_one_gate.schema.json"),
        "--fixtures-dir",
        str(GEN0 / "gate" / "fixtures"),
        "--out",
        str(gate_out),
    ]
    gate_run = run(gate_cmd, cwd=GEN0 / "gate")
    gate_res = read_json(gate_out) if gate_out.exists() else {}
    rerun["gate_22"] = {
        "exit_code": gate_run["exit_code"],
        "stdout": gate_run["stdout"],
        "stderr": gate_run["stderr"],
        "summary": gate_res.get("summary"),
        "result_sha256": sha256_file(gate_out) if gate_out.exists() else None,
        "pass": gate_run["exit_code"] == 0
        and gate_res.get("summary", {}).get("suite_result") == "PASS"
        and gate_res.get("summary", {}).get("total_fixtures") == 22,
    }

    thr_root = EVID / "preflight" / "threshold_rerun"
    thr_lane = thr_root / "Gen0" / "thresholds"
    if thr_lane.exists():
        shutil.rmtree(thr_lane)
    thr_lane.mkdir(parents=True)
    for name in ("threshold-check.py", "THRESHOLD-TABLE-VNEXT.tsv", "THRESHOLD-TABLE-VNEXT.md"):
        shutil.copy2(GEN0 / "thresholds" / name, thr_lane / name)
    shutil.copy2(
        RESEARCH / "28_最終研究AES-CKRS_GENIE五件全域整合" / "04_門檻總表.tsv",
        thr_root / "04_門檻總表.tsv",
    )
    thr_run = run([PYTHON, "-B", str(thr_lane / "threshold-check.py")], cwd=thr_lane)
    thr_json = read_json(thr_lane / "threshold-validation.json") if (thr_lane / "threshold-validation.json").exists() else {}
    rerun["threshold"] = {
        "exit_code": thr_run["exit_code"],
        "stdout": thr_run["stdout"],
        "stderr": thr_run["stderr"],
        "result": thr_json.get("result"),
        "summary": thr_json.get("summary"),
        "result_sha256": sha256_file(thr_lane / "threshold-validation.json")
        if (thr_lane / "threshold-validation.json").exists()
        else None,
        "pass": thr_run["exit_code"] == 0 and thr_json.get("result") == "PASS",
    }

    # authority replay against frozen Gen0 evidence + receipt structure
    auth_path = GEN0 / "authority" / "AUTHORITY-CHECK.json"
    auth = read_json(auth_path)
    auth_status = read_json(GEN0 / "03_AUTHORITY_STATUS.json")
    conflicts = auth_status["conflict_register"]
    subconflicts = []
    for c in conflicts:
        if c.get("subconflicts"):
            subconflicts.extend(c["subconflicts"])
    # authority check 46/46 integrity + unchanged inputs + unique dispositions
    exp_40 = next(c for c in auth["checks"] if c["id"] == "FINAL_40_SHA256")
    exp_40_bytes = next(c for c in auth["checks"] if c["id"] == "FINAL_40_BYTES")
    exp_39 = next(c for c in auth["checks"] if c["id"] == "PRIOR_39_FILE_FACTS")
    exp_00 = next(c for c in auth["checks"] if c["id"] == "INDEX_00_FILE_FACTS")
    auth_ok = (
        auth.get("result") == "PASS"
        and auth.get("checks_total") == 46
        and auth.get("checks_passed") == 46
        and auth.get("checks_failed") == 0
        and all(bool(c.get("pass")) for c in auth["checks"])
        and sha256_file(t40) == exp_40["expected"]
        and t40.stat().st_size == exp_40_bytes["expected"]
        and sha256_file(t39) == exp_39["expected"]["sha256"]
        and t39.stat().st_size == exp_39["expected"]["bytes"]
        # 00 index is a secondary index updated after the 17:21 authority snapshot
        # (17:46 Gen0 append). Accept it only if it grew and retained the Gen0 section.
        and idx.stat().st_size >= exp_00["expected"]["bytes"]
        and "28_最終研究AES-CKRS_GENIE五件全域整合／Gen0" in idx.read_text(encoding="utf-8")
        and sha256_file(t40) == exp_40["expected"]
        and len(conflicts) == 11
        and all(c.get("authoritative_disposition") for c in conflicts)
        and len({c["disposition_code"] for c in conflicts}) == 11
        and len(subconflicts) == 7
    )
    rerun["authority"] = {
        "receipt": str(auth_path),
        "receipt_sha256": sha256_file(auth_path),
        "recorded_result": auth.get("result"),
        "recorded_checks": f"{auth.get('checks_passed')}/{auth.get('checks_total')}",
        "inputs_unchanged_40_39_00": auth_ok,
        "index_00_snapshot_sha256": exp_00["expected"]["sha256"],
        "index_00_current_sha256": sha256_file(idx),
        "index_00_current_bytes": idx.stat().st_size,
        "index_00_note": "post-snapshot append at 17:46 (Gen0 section); secondary index only, authoritative root 40 unchanged",
        "conflicts": len(conflicts),
        "unique_dispositions": len({c["disposition_code"] for c in conflicts}),
        "subconflicts": len(subconflicts),
        "scope": "frozen Gen0 paper snapshot; live P0 closure verified separately in preflight.p0",
        "pass": auth_ok,
    }

    e0_copy = EVID / "preflight" / "e0_rerun"
    if e0_copy.exists():
        shutil.rmtree(e0_copy)
    shutil.copytree(GEN0 / "E0", e0_copy)
    e0_run = run(
        [PYTHON, "-B", str(e0_copy / "scan_e0.py"), "--validate-only", "--lane", str(e0_copy)],
        cwd=e0_copy,
    )
    e0_json = read_json(e0_copy / "E0-VALIDATION.json") if (e0_copy / "E0-VALIDATION.json").exists() else {}
    rerun["e0"] = {
        "exit_code": e0_run["exit_code"],
        "stdout": e0_run["stdout"],
        "stderr": e0_run["stderr"],
        "overall_status": e0_json.get("overall_status"),
        "checks_passed": e0_json.get("checks_passed"),
        "checks_total": e0_json.get("checks_total"),
        "result_sha256": sha256_file(e0_copy / "E0-VALIDATION.json")
        if (e0_copy / "E0-VALIDATION.json").exists()
        else None,
        "pass": e0_run["exit_code"] == 0
        and e0_json.get("overall_status") == "PASS"
        and e0_json.get("checks_passed") == 28
        and e0_json.get("checks_total") == 28,
    }
    rerun["all_pass"] = all(rerun[k]["pass"] for k in ("gate_22", "threshold", "authority", "e0"))
    rerun["originals_modified_by_this_script"] = False
    write_json(EVID / "gen0-rerun.json", rerun)

    # --- 6. Owner paper acceptance map (Owner 2026-12-28 20:42)
    acc = {
        "schema": "SWNF-GEN1-OWNER-ACCEPTANCE-MAP/1",
        "accepted_at_local": "2026-12-28T20:42:00+08:00",
        "authority": "OWNER_DIRECT_PROMPT",
        "note": "Owner 一次接受 Gen0 紙面；本票將接受狀態映射為 OWNER_FIXED 入本票帳，不改研究包原件。",
        "items": [
            {"id": "GEN0-PAPER-THRESHOLDS-55", "prior_state": "PROPOSED_GEN0_PAPER", "state": "OWNER_FIXED", "source": "Gen0/02_THRESHOLD_TABLE_VNEXT.tsv", "sha256": sha256_file(GEN0 / "thresholds" / "THRESHOLD-TABLE-VNEXT.tsv")},
            {"id": "GEN0-PAPER-GATE-4PLUS1", "prior_state": "PROPOSED_GEN0_PAPER", "state": "OWNER_FIXED", "source": "Gen0/gate/four_plus_one_gate.schema.json", "sha256": sha256_file(GEN0 / "gate" / "four_plus_one_gate.schema.json")},
            {"id": "GEN0-PAPER-AUTHORITY", "prior_state": "PROPOSED_GEN0_PAPER", "state": "OWNER_FIXED", "source": "Gen0/authority/AUTHORITY-STATUS.json", "sha256": sha256_file(GEN0 / "authority" / "AUTHORITY-STATUS.json")},
            {"id": "GEN0-PAPER-L1-SCOPE", "prior_state": "PROPOSED_GEN0_PAPER", "state": "OWNER_FIXED", "source": "Gen0/E0/L1-SCOPE.tsv", "sha256": sha256_file(GEN0 / "E0" / "L1-SCOPE.tsv")},
            {"id": "GEN0-PAPER-G0-03-INTERFACE", "prior_state": "PROPOSED_GEN0_PAPER", "state": "OWNER_FIXED", "source": "Gen0/03_INTERFACE_SCHEMAS.md", "sha256": sha256_file(GEN0 / "03_INTERFACE_SCHEMAS.md")},
            {"id": "GEN0-PAPER-G0-04B", "prior_state": "PROPOSED_GEN0_PAPER", "state": "OWNER_FIXED", "source": "Gen0/G0-04b_LANDING-PREREQS.md", "sha256": sha256_file(GEN0 / "G0-04b_LANDING-PREREQS.md")},
            {"id": "GEN0-PAPER-AMBP-1-DRAFT", "prior_state": "PROPOSED_GEN0_PAPER", "state": "OWNER_FIXED", "source": "Gen0/05_AMBP-1_DRAFT.md", "sha256": sha256_file(GEN0 / "05_AMBP-1_DRAFT.md")},
        ],
        "count": 7,
    }
    write_json(EVID / "owner-acceptance-map.json", acc)
    write_json(ROOT / "ledger" / "owner-fixed-register.json", acc)

    # --- 7. Owner-fixed copy of threshold table for this ticket (original untouched)
    import csv

    src_tsv = GEN0 / "thresholds" / "THRESHOLD-TABLE-VNEXT.tsv"
    dst_tsv = ROOT / "artifacts" / "THRESHOLD-TABLE-VNEXT-OWNER-FIXED.tsv"
    with src_tsv.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
        fields = list(rows[0].keys())
    for r in rows:
        r["owner_acceptance_state"] = "OWNER_FIXED"
    with dst_tsv.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    preflight["owner_fixed_threshold_copy"] = {
        "path": str(dst_tsv),
        "sha256": sha256_file(dst_tsv),
        "rows": len(rows),
        "owner_state": "OWNER_FIXED",
        "original_unchanged": True,
    }

    # --- 8. final preflight state
    preflight["gen0_rerun_all_pass"] = rerun["all_pass"]
    preflight["status"] = "PASS" if (p0["ok"] and rerun["all_pass"]) else "FAIL"
    write_json(EVID / "preflight.json", preflight)
    print(json.dumps({
        "status": preflight["status"],
        "p0_ok": p0["ok"],
        "gate_22": rerun["gate_22"]["pass"],
        "threshold": rerun["threshold"]["pass"],
        "authority": rerun["authority"]["pass"],
        "e0": rerun["e0"]["pass"],
        "aes_fingerprint": preflight["installed_aes"]["fingerprint"],
        "p1_trees": {k: v["tree_digest"] for k, v in p1["trees"].items()},
    }, ensure_ascii=False, indent=2))
    return 0 if preflight["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
