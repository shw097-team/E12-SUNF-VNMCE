#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gen0 read-only sanity checker: rerun canonical validators and record receipts.

No network, no engine, no formal ledger, no modification outside Gen0.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

GEN0 = Path(__file__).resolve().parents[1]
PACK = GEN0.parent.parent
sys.dont_write_bytecode = True


def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def run(cmd, cwd):
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONUTF8"] = "1"
    proc = subprocess.run(
        cmd, cwd=str(cwd), env=env, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=120,
    )
    return {
        "cmd": cmd,
        "cwd": str(cwd),
        "exit": proc.returncode,
        "stdout_head": proc.stdout[:2000],
        "stderr_head": proc.stderr[:2000],
    }


checks = []


def check(cid, ok, detail):
    checks.append({"id": cid, "pass": bool(ok), "detail": detail})


def main() -> int:
    py = sys.executable
    required = [
        "GOAL.md", "PLAN.md", "TASKS.tsv", "TASK-LIST.md",
        "00_GEN0_EXIT_REPORT.md", "01_4PLUS1_GATE_SPEC.md",
        "02_THRESHOLD_TABLE_VNEXT.tsv", "03_AUTHORITY_STATUS.md",
        "03_GAP_CLOSURE.tsv", "03_GAP_CLOSURE.md",
        "03_INTERFACE_SCHEMAS.md", "04_PAPER_FULLCHAIN_DRILL.md",
        "05_AMBP-1_DRAFT.md", "G0-04b_LANDING-PREREQS.md",
        "P0-STATUS-READONLY.md",
    ]
    missing = [r for r in required if not (GEN0 / r).is_file() or (GEN0 / r).stat().st_size == 0]
    check("REQUIRED_DELIVERABLES", not missing, {"missing": missing, "count": len(required)})

    # 4+1 GATE canonical validator
    gate_run = run([py, "-B", "validate_gate.py"], GEN0 / "gate")
    gate = read_json(GEN0 / "gate" / "VALIDATION-RESULTS.json")
    gs = gate.get("summary", {})
    check(
        "GATE_VALIDATOR_ACTUAL_RUN",
        gate_run["exit"] == 0 and gs.get("suite_result") == "PASS"
        and gs.get("total_fixtures") == 22 and gs.get("positive_actual_pass") == 1
        and gs.get("negative_actual_fail") == 21 and gs.get("expectations_matched") == 22
        and gs.get("unexpected") == 0,
        {"run": gate_run, "summary": gs},
    )
    schema_sha = sha256_file(GEN0 / "gate" / "four_plus_one_gate.schema.json")
    check(
        "GATE_SCHEMA_HASH_MATCHES_RESULT",
        schema_sha == gate.get("schema_sha256"),
        {"actual": schema_sha, "recorded": gate.get("schema_sha256")},
    )
    check(
        "GATE_CALIBRATION_FLOOR_74_CONSISTENT",
        "calibration_n = 74" in (GEN0 / "gate" / "4PLUS1_GATE_SPEC.md").read_text(encoding="utf-8")
        and "calibration_n=74" in (GEN0 / "gate" / "GAPS-AND-CLOSURE.md").read_text(encoding="utf-8"),
        "canonical spec/GAPS use floor 74 aligned with GATE-CHK",
    )

    # Threshold vNext canonical validator
    thr_run = run([py, "-B", "threshold-check.py"], GEN0 / "thresholds")
    thr = read_json(GEN0 / "thresholds" / "threshold-validation.json")
    ts = thr.get("summary", {})
    check(
        "THRESHOLD_VALIDATOR_ACTUAL_RUN",
        thr_run["exit"] == 0 and thr.get("result") == "PASS"
        and ts.get("total_rows") == 55 and ts.get("six_column_empty_count") == 0
        and ts.get("six_column_nonempty_count") == 330 and ts.get("original_37_found") == 37
        and ts.get("conflicts_resolved_present") == 15 and ts.get("gate_named_topics_covered") == 16,
        {"run": thr_run, "summary": ts},
    )
    # Independently parse TSV to re-count N/D/J/S/T/F
    with (GEN0 / "thresholds" / "THRESHOLD-TABLE-VNEXT.tsv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    six = ["numerator", "denominator", "judge", "sample_floor", "measurement_time", "failure_action"]
    empty_six = sum(1 for r in rows for c in six if not (r.get(c) or "").strip())
    owner_states = sorted(set(r.get("owner_acceptance_state", "") for r in rows))
    check(
        "THRESHOLD_INDEPENDENT_TSV_COUNT",
        len(rows) == 55 and empty_six == 0
        and all(r.get("id", "").strip() for r in rows)
        and owner_states == ["PROPOSED_GEN0_PAPER"],
        {"rows": len(rows), "empty_six": empty_six, "owner_states": owner_states},
    )

    # Authority / status table
    auth = read_json(GEN0 / "authority" / "AUTHORITY-STATUS.json")
    acheck = read_json(GEN0 / "authority" / "AUTHORITY-CHECK.json")
    conflicts = auth.get("conflict_register", [])
    single = sum(1 for c in conflicts if (c.get("authoritative_disposition") or "").strip()
                 and (c.get("status") or "").strip())
    root40 = auth.get("canonical_root", {})
    root40_path = root40.get("path")
    root40_ok = False
    root40_actual = None
    if root40_path and Path(root40_path).is_file():
        p40 = Path(root40_path)
        root40_actual = {"bytes": p40.stat().st_size, "sha256": sha256_file(p40)}
        root40_ok = (root40_actual["bytes"] == root40.get("bytes")
                     and root40_actual["sha256"] == root40.get("sha256"))
    check(
        "AUTHORITY_TABLE_CHECK",
        acheck.get("result") == "PASS" and acheck.get("checks_total") == 46
        and acheck.get("checks_passed") == 46 and len(conflicts) == 11 and single == 11
        and root40_ok,
        {
            "check": {"result": acheck.get("result"), "total": acheck.get("checks_total"),
                      "passed": acheck.get("checks_passed")},
            "conflicts": len(conflicts), "single_disposition": single,
            "root40": {"expected": {"bytes": root40.get("bytes"), "sha256": root40.get("sha256")},
                       "actual": root40_actual, "ok": root40_ok},
        },
    )

    # E0 canonical validate-only + independent row counts
    e0_run = run([py, "-B", "scan_e0.py", "--validate-only"], GEN0 / "E0")
    e0v = read_json(GEN0 / "E0" / "E0-VALIDATION.json")
    l0m = read_json(GEN0 / "E0" / "L0-MANIFEST.json")
    totals = l0m.get("totals", {})
    with (GEN0 / "E0" / "L0-INVENTORY.tsv").open(encoding="utf-8", newline="") as f:
        l0rows = list(csv.DictReader(f, delimiter="\t"))
    with (GEN0 / "E0" / "L1-SCOPE.tsv").open(encoding="utf-8", newline="") as f:
        l1rows = list(csv.DictReader(f, delimiter="\t"))
    l1_dec = {}
    for r in l1rows:
        l1_dec[r.get("scope_decision", "")] = l1_dec.get(r.get("scope_decision", ""), 0) + 1
    l1_bad = sum(1 for r in l1rows if not (r.get("scope_decision") or "").strip()
                 or not (r.get("reason_code") or "").strip())
    check(
        "E0_VALIDATOR_ACTUAL_RUN",
        e0_run["exit"] == 0 and e0v.get("overall_status") == "PASS"
        and e0v.get("checks_total") == 28 and e0v.get("checks_passed") == 28
        and e0v.get("checks_failed") == 0,
        {"run": e0_run, "checks_total": e0v.get("checks_total"),
         "checks_passed": e0v.get("checks_passed")},
    )
    check(
        "E0_INDEPENDENT_COUNTS",
        totals.get("items") == 7190 and totals.get("files") == 6227 and totals.get("dirs") == 963
        and totals.get("bytes") == 761815691 and l0m.get("error_count") == 0
        and len(l0rows) == 7190 and len(l1rows) == 7190 and l1_bad == 0
        and l1_dec == {"IN_SCOPE": 6918, "OUT_OF_SCOPE": 271, "CONTAINER": 1},
        {"totals": totals, "error_count": l0m.get("error_count"),
         "l0_rows": len(l0rows), "l1_rows": len(l1rows), "l1_bad": l1_bad,
         "l1_decisions": l1_dec},
    )

    # Paper full-chain drill
    paper_run = run([py, "-B", "validate_paper_drill.py"], GEN0 / "paper-drill")
    pd = read_json(GEN0 / "paper-drill" / "PAPER-DRILL-RESULTS.json")
    psum = pd.get("summary", {})
    check(
        "PAPER_DRILL_ACTUAL_RUN",
        paper_run["exit"] == 0 and pd.get("fixture_only") is True and pd.get("paper_only") is True
        and psum.get("overall_status") == "PASS" and psum.get("segments_count") == 9
        and psum.get("positive_passed") is True and psum.get("gate_passed") is True
        and psum.get("negative_count") == 5 and psum.get("negatives_expected_hit") == 5
        and pd.get("zero_effect_audit", {}).get("declared_external_effects") == 0
        and pd.get("zero_effect_audit", {}).get("validator_network_calls") == 0
        and pd.get("zero_effect_audit", {}).get("validator_formal_ledger_writes") == 0,
        {"run": paper_run, "summary": psum},
    )

    # Gap closure table
    with (GEN0 / "03_GAP_CLOSURE.tsv").open(encoding="utf-8", newline="") as f:
        gaps = list(csv.DictReader(f, delimiter="\t"))
    disp = {}
    for g in gaps:
        disp[g["disposition"]] = disp.get(g["disposition"], 0) + 1
    bad_gap = sum(1 for g in gaps if not all((g.get(k) or "").strip() for k in
                                              ("gap_id", "source", "requirement", "disposition", "evidence")))
    check(
        "GAP_CLOSURE_TABLE",
        len(gaps) >= 50 and bad_gap == 0 and len(set(g["gap_id"] for g in gaps)) == len(gaps)
        and disp.get("NOT_A_GAP_OWNER_FIXED") == 1,
        {"rows": len(gaps), "bad_rows": bad_gap, "dispositions": disp},
    )

    # G0-03 / G0-08 token presence
    intf = (GEN0 / "03_INTERFACE_SCHEMAS.md").read_text(encoding="utf-8")
    ambp = (GEN0 / "05_AMBP-1_DRAFT.md").read_text(encoding="utf-8")
    check(
        "G0_03_INTERFACE_SCHEMA_TOKENS",
        all(tok in intf for tok in ("INTENT_CARD", "DECISION_RECORD", "ERC", "LEASE",
                                    "GRANT", "PAVE", "IOEL", "CAME", "SPFR", "LAFE",
                                    "PAVE_LEASE_AMPLIFICATION_DENIED",
                                    "FORMAL_LEDGER_EFFECT_FORBIDDEN")),
        "INTENT_CARD/DECISION_RECORD/ERC/LEASE/GRANT/ownership/typed refusal tokens present",
    )
    check(
        "G0_08_AMBP1_DRAFT_TOKENS",
        "PENDING_P0_AND_OWNER" in ambp and "AMBP1-C16" in ambp
        and "BLOCKED_EXTERNAL_P0" in ambp,
        "AMBP-1 paper draft present with 16 trace clauses and P0 blocker",
    )

    # Index/README pointers
    idx = (PACK / "00_索引.md").read_text(encoding="utf-8")
    readme = (GEN0.parent / "00_README_交付索引.md").read_text(encoding="utf-8")
    check(
        "INDEX_AND_README_POINTERS",
        "Gen0/00_GEN0_EXIT_REPORT.md" in idx and "GEN0_SCOPE_COMPLETE" in idx
        and "CONDITIONAL_HOLD_ON_P0" in idx
        and "Gen0/00_GEN0_EXIT_REPORT.md" in readme,
        "00_索引.md and 28 README updated with Gen0 entrance and verdicts",
    )

    # P0 readonly status snapshot consistency
    p0 = read_json(GEN0 / "P0-STATUS-READONLY.json")
    p0txt = json.dumps(p0, ensure_ascii=False)
    check(
        "P0_READONLY_SNAPSHOT_RECORDED",
        ("ACTIVE" in p0txt and "NOT_CLOSED" in p0txt) and
        ("P0" in (GEN0 / "P0-STATUS-READONLY.md").read_text(encoding="utf-8")),
        "P0 readonly verification says ACTIVE_NOT_CLOSED (not a closure)",
    )

    # No bytecode artifacts in Gen0
    junk = [str(p.relative_to(GEN0)) for p in GEN0.rglob("*")
            if p.name == "__pycache__" or p.suffix == ".pyc"]
    check("NO_PYCACHE_OR_PYC_IN_GEN0", not junk, {"junk": junk})

    # Secret scan over Gen0 text and updated entry points
    secret_patterns = {
        "ghp_token": re.compile(r"ghp_[A-Za-z0-9]{20,}"),
        "github_pat": re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
        "gho_token": re.compile(r"gho_[A-Za-z0-9]{20,}"),
        "aws_akia": re.compile(r"AKIA[0-9A-Z]{16}"),
        "private_key_block": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
        "bearer_literal": re.compile(r"Bearer\s+[A-Za-z0-9\-._~+/]{20,}"),
    }
    hits = []
    scanned = 0
    targets = [p for p in GEN0.rglob("*") if p.is_file()]
    targets += [PACK / "00_索引.md", GEN0.parent / "00_README_交付索引.md"]
    for p in targets:
        # skip large inventory/data TSVs only? scan them too, bounded read
        try:
            if p.stat().st_size > 16 * 1024 * 1024:
                continue
            text = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        scanned += 1
        for name, rx in secret_patterns.items():
            if rx.search(text):
                hits.append({"file": str(p.relative_to(GEN0)) if str(p).startswith(str(GEN0)) else p.name,
                             "pattern": name})
    secret = {
        "schema": "GEN0-SECRET-SCAN/1",
        "generated_at_utc": now_utc(),
        "scope": "Gen0 files + updated 00_索引.md + 28 README (max 16 MiB each); credential source not read/scanned",
        "files_scanned": scanned,
        "patterns": sorted(secret_patterns),
        "hits": hits,
        "pass": not hits,
    }
    (GEN0 / "evidence" / "GEN0-SECRET-SCAN.json").write_text(
        json.dumps(secret, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    check("SECRET_SCAN_ZERO_HITS", not hits, {"files_scanned": scanned, "hits": hits})

    # Key hashes
    key_files = [
        "00_GEN0_EXIT_REPORT.md", "01_4PLUS1_GATE_SPEC.md",
        "02_THRESHOLD_TABLE_VNEXT.tsv", "03_AUTHORITY_STATUS.md",
        "03_AUTHORITY_STATUS.json", "03_GAP_CLOSURE.tsv", "03_GAP_CLOSURE.md",
        "03_INTERFACE_SCHEMAS.md", "04_PAPER_FULLCHAIN_DRILL.md",
        "05_AMBP-1_DRAFT.md", "G0-04b_LANDING-PREREQS.md",
        "P0-STATUS-READONLY.json", "P0-STATUS-READONLY.md",
        "gate/four_plus_one_gate.schema.json", "gate/VALIDATION-RESULTS.json",
        "thresholds/THRESHOLD-TABLE-VNEXT.tsv", "thresholds/threshold-validation.json",
        "authority/AUTHORITY-CHECK.json", "E0/L0-MANIFEST.json",
        "E0/E0-VALIDATION.json", "paper-drill/PAPER-DRILL-RESULTS.json",
    ]
    hashes = {}
    for rel in key_files:
        p = GEN0 / rel
        if p.is_file():
            hashes[rel] = {"bytes": p.stat().st_size, "sha256": sha256_file(p)}
    fails = [c["id"] for c in checks if not c["pass"]]
    out = {
        "schema": "GEN0-SANITY/1",
        "generated_at_utc": now_utc(),
        "paper_only": True,
        "claim_ceiling": "TEST_ENV_ONLY",
        "overall_status": "PASS" if not fails else "FAIL",
        "checks_total": len(checks),
        "checks_passed": len(checks) - len(fails),
        "checks_failed": len(fails),
        "failed_check_ids": fails,
        "checks": checks,
        "key_artifact_hashes": hashes,
        "summary": {
            "gate_fixtures": 22, "gate_positive": "1/1", "gate_negative_rejected": "21/21",
            "threshold_rows": len(rows), "threshold_six_nonempty": 330 - empty_six,
            "authority_conflict_groups": len(conflicts),
            "e0_items": totals.get("items"), "e0_files": totals.get("files"),
            "e0_dirs": totals.get("dirs"), "e0_bytes": totals.get("bytes"),
            "e0_l1_decisions": l1_dec,
            "paper_drill_segments": psum.get("segments_count"),
            "gap_closure_rows": len(gaps), "gap_dispositions": disp,
        },
        "limitations": [
            "This checker validates paper deliverables and re-runs local stdlib validators only.",
            "It does not prove real checker calibration, real +1 experiment, real host isolation, or P0 closure.",
            "A PASS here means the Gen0 paper/read-only scope deliverables are internally consistent; it is not Gen1 authorization.",
        ],
    }
    (GEN0 / "evidence" / "GEN0-SANITY.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"overall_status": out["overall_status"],
                      "checks_total": out["checks_total"],
                      "checks_passed": out["checks_passed"],
                      "failed": fails}, ensure_ascii=False))
    return 0 if not fails else 1


if __name__ == "__main__":
    raise SystemExit(main())
