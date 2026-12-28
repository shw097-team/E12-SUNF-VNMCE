#!/usr/bin/env python3
"""Run E12 track-2 decode candidates through real 4+1 GATE + ACC-0 register.

Writes only under gen1/artifacts/e12 and gen1/evidence/e12. Reads E12 source
originals read-only. Labels all output TEST_ENV_ONLY. No network, no UAC.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from swngenie import e12, gate  # noqa: E402
from swngenie.common import (  # noqa: E402
    canonical_json,
    sha256_file,
    sha256_text,
    utc_now,
    write_json,
)

ART = ROOT / "artifacts" / "e12"
EV = ROOT / "evidence" / "e12"


def _write(rel: str, body: object, *, base: Path = ART) -> str:
    path = base / rel
    write_json(path, body)
    return sha256_file(path)


def _collect_tree_hashes(base: Path, include: set[Path] | None = None) -> dict[str, str]:
    out: dict[str, str] = {}
    if not base.exists():
        return out
    for p in sorted(base.rglob("*")):
        if not p.is_file():
            continue
        if include is not None and p not in include:
            continue
        rel = p.relative_to(ROOT).as_posix()
        out[rel] = sha256_file(p)
    return out


def _run_pytest() -> dict[str, object]:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(SRC)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONUTF8"] = "1"
    basetemp = Path(tempfile.mkdtemp(prefix="e12_pytest_"))
    cmd = [
        sys.executable,
        "-B",
        "-m",
        "pytest",
        "-q",
        "-p",
        "no:cacheprovider",
        "--basetemp",
        str(basetemp),
        str(ROOT / "tests" / "test_e12.py"),
    ]
    proc = subprocess.run(
        cmd,
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    output = proc.stdout + proc.stderr
    out_path = EV / "pytest-output.txt"
    out_path.write_text(output, encoding="utf-8", newline="\n")
    shutil.rmtree(basetemp, ignore_errors=True)
    lines = [ln.strip() for ln in output.splitlines() if ln.strip()]
    summary = lines[-1] if lines else ""
    return {
        "exit_code": int(proc.returncode),
        "status": "PASS" if proc.returncode == 0 else "FAIL",
        "summary": summary,
        "output_path": out_path.relative_to(ROOT).as_posix(),
        "output_sha256": sha256_file(out_path),
        "command": " ".join(cmd),
    }


def main() -> int:
    ART.mkdir(parents=True, exist_ok=True)
    EV.mkdir(parents=True, exist_ok=True)

    # 1. Run every E12 candidate through the real 4+1 GATE + deterministic +1.
    results = [e12.run_candidate(spec) for spec in e12.CANDIDATE_SPECS]

    # 2. Write per-candidate gate cases and artifacts.
    candidate_artifacts: dict[str, dict[str, object]] = {}
    for r in results:
        cid = r["candidate_id"]
        case = r["case"]
        gate_path = ART / "gate-cases" / f"{cid}.json"
        write_json(gate_path, case)
        gate_sha = sha256_file(gate_path)
        cand_body = {
            "schema": "SWNF-GEN1-E12-CANDIDATE-ARTIFACT/1",
            "generated_at_utc": utc_now(),
            "claim_ceiling": "TEST_ENV_ONLY",
            "candidate_id": cid,
            "title": r["title"],
            "mechanism": r["mechanism"],
            "unit_contract": r["contract"],
            "contract_validation": r["contract_validation"],
            "primary_source": case["candidate"]["source"],
            "four_layer_evidence": case["candidate"]["four_layer_evidence"],
            "plus1_purpose": case["candidate"]["plus1_purpose"],
            "gate_by_layer": r["gate_by_layer"],
            "plus1_status": r["plus1_status"],
            "final_verdict": r["final_verdict"],
            "gate_case_path": gate_path.relative_to(ROOT).as_posix(),
            "gate_case_sha256": gate_sha,
            "attempts": r["attempts"],
        }
        _write(f"candidates/{cid}.json", cand_body)
        if r.get("experiment_receipt"):
            _write(f"experiments/{cid}.json", r["experiment_receipt"])
        if r.get("plus1_run_detailed"):
            _write(f"plus1/{cid}.json", r["plus1_run_detailed"])
        _write(
            f"audits/{cid}-pre.json",
            {
                "candidate_id": cid,
                "claim_ceiling": "TEST_ENV_ONLY",
                "audit": r["pre_audit"],
            },
        )
        _write(
            f"audits/{cid}-final.json",
            {
                "candidate_id": cid,
                "claim_ceiling": "TEST_ENV_ONLY",
                "audit": r["final_audit"],
            },
        )
        candidate_artifacts[cid] = {
            "candidate_artifact": (ART / "candidates" / f"{cid}.json").relative_to(ROOT).as_posix(),
            "gate_case": gate_path.relative_to(ROOT).as_posix(),
            "gate_case_sha256": gate_sha,
        }

    # 3. G4 receipt-use summary (real raw hashes + exclusion reasons).
    _write("g4-receipts.json", e12.g4_receipt_summary())

    # 4. ACC-0 register-only (interception=off; ACC-1/ACC-2 not started).
    entries = []
    for r in results:
        cid = r["candidate_id"]
        gate_path = ART / "gate-cases" / f"{cid}.json"
        entries.append(e12.build_acc0_entry(r, sha256_file(gate_path)))
    acc0 = e12.register_acc0(entries)
    _write("acc0-register.json", acc0)
    write_json(EV / "acc0.json", acc0)

    # 4b. Record that ACC-1 start attempts are hard-refused (without starting ACC-1).
    acc1_attempt = e12.attempt_acc1_start(
        acc0, {"candidate_id": "CAND-E12-DELEGATION-DECAY-001"}
    )
    acc2_attempt = e12.attempt_acc2_start(
        acc0, {"candidate_id": "CAND-E12-DELEGATION-DECAY-001"}
    )
    _write(
        "acc1-start-attempt.json",
        {
            "attempted": True,
            "claim_ceiling": "TEST_ENV_ONLY",
            "acc1_result": acc1_attempt,
            "acc2_result": acc2_attempt,
            "state_after": e12.acc0_interception_state(),
        },
    )

    # 5. Aggregate cost funnel built with gate.CostFunnel.
    cost_funnel = e12.build_aggregate_cost_funnel(results)
    _write("cost-funnel.json", cost_funnel)
    write_json(EV / "cost-funnel.json", cost_funnel)

    # 6. Run tests/test_e12.py and store actual pytest output.
    pytest_result = _run_pytest()
    write_json(EV / "pytest.json", pytest_result)

    # 7. Self-check all invariants deterministically.
    checks: list[dict[str, object]] = []

    def chk(name: str, ok: bool, detail: object = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    cases = {r["candidate_id"]: r["case"] for r in results}
    four_pass = [
        r["candidate_id"]
        for r in results
        if all(r["gate_by_layer"].get(g) == "PASS" for g in ("G1", "G2", "G3", "G4"))
    ]
    plus1_pass = [
        r["candidate_id"]
        for r in results
        if r["plus1_status"] == "PASS" and r["final_verdict"] == "FINAL_PASS"
    ]
    chk("candidate_count_ge_5", len(results) >= 5, len(results))
    chk("four_plus_one_pass_count_ge_4", len(four_pass) >= 4, four_pass)
    chk("plus1_pass_count_ge_4", len(plus1_pass) >= 4, plus1_pass)

    contract_ok = all(
        bool(r["contract_validation"].get("ok"))
        and bool(r["contract_validation"].get("contract_four_complete"))
        for r in results
    )
    chk("all_unit_contracts_four_of_four", contract_ok)

    reaudit = []
    for r in results:
        fresh = gate.audit_gate_case(r["case"])
        ok = (
            fresh.get("status") == "PASS"
            and fresh.get("fail_codes") == []
            and r["final_audit"].get("status") == "PASS"
        )
        reaudit.append({"candidate_id": r["candidate_id"], "fresh_audit": fresh["status"], "fail_codes": fresh["fail_codes"]})
        chk(f"final_gate_audit_pass::{r['candidate_id']}", ok, fresh.get("fail_codes"))
    chk("all_final_audits_pass_after_reexecution", all(x["fresh_audit"] == "PASS" for x in reaudit), reaudit)

    source_ok = True
    source_details = []
    for r in results:
        src = r["case"]["candidate"]["source"]
        v = e12.verify_source_locator(
            {
                "source_file": src["source_file"],
                "sha256": src["sha256"],
                "start_line": src["locator"]["start_line"],
                "end_line": src["locator"]["end_line"],
                "anchor_text": src["locator"]["anchor_text"],
            },
            require_anchor=True,
            subject=r["candidate_id"],
        )
        source_ok = source_ok and bool(v.get("ok"))
        source_details.append({"candidate_id": r["candidate_id"], "ok": bool(v.get("ok")), "sha256": v.get("actual_sha256")})
    chk("primary_sources_exist_hash_and_locator_in_range", source_ok, source_details)

    g4v = e12.verify_g4_receipts()
    chk(
        "g4_real_raw_hashes_verified",
        bool(g4v.get("ok")) and g4v.get("raw_verified") == 11 and g4v.get("raw_total") == 11,
        g4v,
    )
    phi_ok = all(
        bool(e12.validate_philosophy_isolation(c["layers"]["G4"]).get("ok"))
        for c in cases.values()
    )
    chk("philosophy_religion_isolated_from_engineering_evidence", phi_ok)
    no_anchor_ok = all(
        bool(e12.validate_no_anchor_declaration(c["candidate"], c["layers"]["G4"]["mechanisms"]).get("ok"))
        for c in cases.values()
    )
    chk("no_anchor_declared_and_downgraded", no_anchor_ok)

    chk(
        "acc0_register_only_interception_off",
        acc0["interception"] == "off"
        and acc0["interception_enabled"] is False
        and acc0["blocks_candidate_flow"] is False
        and acc0["registration_mode"] == "REGISTER_ONLY",
    )
    chk(
        "acc1_acc2_not_started_blocked",
        acc0["acc1_started"] is False
        and acc0["acc2_started"] is False
        and acc0["blocked_acc1"] is True
        and acc0["blocked_acc2"] is True,
    )
    chk(
        "acc0_receipt_completeness_1_0",
        acc0["receipt_completeness"] == 1.0 and acc0["contract_four_complete"] is True,
        {"receipt_completeness": acc0["receipt_completeness"], "contract_four_complete": acc0["contract_four_complete"]},
    )
    chk(
        "acc1_start_attempt_hard_refused",
        acc1_attempt.get("code") == "E12_ACC1_START_FORBIDDEN"
        and acc1_attempt.get("acc1_started") is False
        and acc2_attempt.get("code") == "E12_ACC2_START_FORBIDDEN",
        {"acc1": acc1_attempt.get("code"), "acc2": acc2_attempt.get("code")},
    )
    chk(
        "cost_funnel_within_track2_quota",
        cost_funnel["within_track_2_quota"] is True
        and cost_funnel["total_cost_units"] <= cost_funnel["track_2_quota_units"]
        and cost_funnel["token_meter"] == "UNKNOWN",
        {"total": cost_funnel["total_cost_units"], "quota": cost_funnel["track_2_quota_units"]},
    )
    chk("pytest_all_green", pytest_result["exit_code"] == 0, pytest_result["summary"])
    chk(
        "all_evidence_test_env_only",
        all(
            c.get("receipt", {}).get("synthetic_only") is True
            for c in cases.values()
        )
        and acc0.get("claim_ceiling") == "TEST_ENV_ONLY",
    )

    selfcheck = {
        "schema": "SWNF-GEN1-E12-SELFCHECK/1",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "status": "PASS" if all(bool(c["ok"]) for c in checks) else "FAIL",
        "check_count": len(checks),
        "failed_checks": [c["name"] for c in checks if not c["ok"]],
        "checks": checks,
        "token_meter": "UNKNOWN",
        "limitations": [
            "No network and no UAC used; G4 is offline replay of frozen raw bytes whose sha256 hashes were re-verified.",
            "No token metering instrumented; work-unit cost funnel is used and token_meter=UNKNOWN.",
            "Owner acceptance remains NOT_SIGNED_PENDING_OWNER; ACC-1/ACC-2 not started.",
        ],
    }
    write_json(EV / "selfcheck.json", selfcheck)

    # 8. Final manifest with all sha256 values.
    source_files = sorted(
        {e12.resolve_source_path(spec["primary_source"]["source_file"]) for spec in e12.CANDIDATE_SPECS}
        | {e12.resolve_source_path(p) for spec in e12.CANDIDATE_SPECS for p in (
            spec["cells"]["claim"]["source_file"],
            spec["cells"]["contract"]["source_file"],
            spec["cells"]["check"]["source_file"],
            spec["cells"]["measurement"]["source_file"],
        )}
    )
    source_manifest = {}
    for p in source_files:
        if p is None:
            continue
        source_manifest[str(p)] = sha256_file(p)
    gate_real_paths = [
        ROOT / "evidence/gate-real/final.json",
        ROOT / "evidence/gate-real/roster.json",
        ROOT / "evidence/gate-real/calibration/calibration.json",
        ROOT / "evidence/gate-real/sets/sets-manifest.json",
        ROOT / "evidence/gate-real/g4/receipts.json",
        ROOT / "evidence/gate-real/g4/preregistration.json",
        ROOT / "evidence/gate-real/g4/phi-religion-appendix.json",
    ]
    gate_manifest = {
        p.relative_to(ROOT).as_posix(): sha256_file(p)
        for p in gate_real_paths
        if p.exists()
    }
    raw_g4_manifest = {
        (e12.gate.WEB / "raw" / Path(x["file"]).name).name: sha256_file(
            e12.gate.WEB / "raw" / Path(x["file"]).name
        )
        for x in e12.load_gate_real_receipts().get("raw_verification", [])
        if (e12.gate.WEB / "raw" / Path(x["file"]).name).exists()
    }
    code_manifest = {
        p.relative_to(ROOT).as_posix(): sha256_file(p)
        for p in (
            ROOT / "src/swngenie/e12.py",
            ROOT / "scripts/run_e12_acc0.py",
            ROOT / "tests/test_e12.py",
        )
        if p.exists()
    }
    artifact_manifest = _collect_tree_hashes(ART)
    evidence_manifest = _collect_tree_hashes(EV)
    evidence_manifest.pop("evidence/e12/final.json", None)

    final = {
        "schema": "SWNF-GEN1-E12-FINAL/1",
        "generated_at_utc": utc_now(),
        "status": "PASS"
        if (
            selfcheck["status"] == "PASS"
            and len(four_pass) >= 4
            and len(plus1_pass) >= 4
            and pytest_result["exit_code"] == 0
        )
        else "FAIL",
        "claim_ceiling": "TEST_ENV_ONLY",
        "test_env_only": True,
        "token_meter": "UNKNOWN",
        "token_meter_note": "No token metering instrumented; UNKNOWN rather than fabricated token counts.",
        "candidate_count": len(results),
        "four_plus_one_pass_count": len(four_pass),
        "plus1_pass_count": len(plus1_pass),
        "final_pass_count": len(plus1_pass),
        "acc0_count": int(acc0["entry_count"]),
        "receipt_completeness": acc0["receipt_completeness"],
        "contract_four_complete": acc0["contract_four_complete"],
        "interception": acc0["interception"],
        "acc1_started": False,
        "acc2_started": False,
        "blocked_acc1": True,
        "acc1_start_attempt_refused_code": acc1_attempt.get("code"),
        "cost_funnel": {
            "path": "evidence/e12/cost-funnel.json",
            "sha256": sha256_file(EV / "cost-funnel.json"),
            "total_cost_units": cost_funnel["total_cost_units"],
            "quota_units": cost_funnel["track_2_quota_units"],
            "within_track_2_quota": cost_funnel["within_track_2_quota"],
        },
        "pytest": pytest_result,
        "selfcheck": {
            "path": "evidence/e12/selfcheck.json",
            "sha256": sha256_file(EV / "selfcheck.json"),
            "status": selfcheck["status"],
        },
        "candidates": [
            {
                "candidate_id": r["candidate_id"],
                "mechanism": r["mechanism"],
                "gate_by_layer": r["gate_by_layer"],
                "plus1_status": r["plus1_status"],
                "final_verdict": r["final_verdict"],
                "contract_four_complete": bool(
                    r["contract_validation"].get("contract_four_complete")
                ),
                "gate_case": candidate_artifacts[r["candidate_id"]]["gate_case"],
                "gate_case_sha256": candidate_artifacts[r["candidate_id"]]["gate_case_sha256"],
                "final_audit_status": r["final_audit"].get("status"),
                "final_audit_fail_codes": r["final_audit"].get("fail_codes"),
            }
            for r in results
        ],
        "sha256_manifest": {
            "source_originals": source_manifest,
            "gate_real_inputs": gate_manifest,
            "g4_raw_files": raw_g4_manifest,
            "code": code_manifest,
            "artifacts_e12": artifact_manifest,
            "evidence_e12": evidence_manifest,
        },
        "limitations": [
            "All results are TEST_ENV_ONLY deterministic local replay; no live network, no UAC, no external effects.",
            "G4 uses evidence/gate-real/g4/receipts.json offline raw-byte hash verification; weak T3/T4 supports are not admissible strong anchors under the Gen0 G4 schema and are downgraded as NO_EXTERNAL_ANCHOR to DESIGN_ONLY.",
            "Independent acceptance is by ACC-GEN1-RULE-001 (GATE_RULE_NOT_OWNER), not Owner; Owner acceptance remains NOT_SIGNED_PENDING_OWNER.",
            "Native subagent checker CHK-NATIVE-SUBAGENT-001 is SAME_MODEL_BOUNDED_UNCALIBRATED_ADVISORY_ONLY and is not used for sole release.",
            "Token metering is UNKNOWN; the cost funnel records work units only.",
            "ACC-0 is register-only (interception=off); ACC-1 and ACC-2 are not started.",
        ],
    }
    write_json(EV / "final.json", final)
    print(json.dumps({
        "status": final["status"],
        "candidate_count": final["candidate_count"],
        "four_plus_one_pass_count": final["four_plus_one_pass_count"],
        "plus1_pass_count": final["plus1_pass_count"],
        "acc0_count": final["acc0_count"],
        "receipt_completeness": final["receipt_completeness"],
        "pytest": pytest_result["summary"],
        "selfcheck": selfcheck["status"],
        "failed_checks": selfcheck["failed_checks"],
    }, ensure_ascii=False, indent=2))
    return 0 if final["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
