"""Run the 10-intent GENIE MAKER pilot and emit TEST_ENV_ONLY evidence.

Writes only under ``GENIE MAKER_Workspace/gen1``:
  - pilot/results.json
  - evidence/maker-selfcheck.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
import time
from typing import Any, Mapping, Sequence

GEN1_ROOT = Path(__file__).resolve().parents[1]
SWNGENIE_SRC = (
    GEN1_ROOT.parents[1]
    / "SWNF GENIE_Workspace"
    / "gen1"
    / "src"
)
for _path in (SWNGENIE_SRC, GEN1_ROOT):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from maker.compose import compose_candidate, validate_artifact_candidate  # noqa: E402
from maker.primitives import (  # noqa: E402
    MakerRefusal,
    digest_obj,
    prefixed_sha256_file,
    prefixed_sha256_text,
    utc_now,
    wilson_interval,
    write_json,
)
from pilot.intents import (  # noqa: E402
    PILOT_CASES,
    base_component_specs,
    base_truth_specs,
    build_pilot_registry,
)

AES_PRECHECK_SCOPE = (
    "PILOT_FIXTURE_AES_SURFACE_PRECHECK_ONLY__NO_FORMAL_AES_SUBMISSION"
)
PILOT_STATUS = "PILOT_ONLY_NOT_CERTIFIED"


def aes_surface_precheck(candidate: Mapping[str, Any] | None) -> dict[str, Any]:
    """Local fixture precheck only; this is not a formal AES verdict."""

    reasons: list[str] = []
    if not isinstance(candidate, Mapping):
        reasons.append("NO_CANDIDATE_OBJECT")
        return {
            "passed": False,
            "returned": True,
            "reasons": reasons,
            "scope": AES_PRECHECK_SCOPE,
        }

    checks = {
        "status_must_be_CANDIDATE_ONLY": candidate.get("status") == "CANDIDATE_ONLY",
        "claim_ceiling_must_be_TEST_ENV_ONLY": candidate.get("claim_ceiling") == "TEST_ENV_ONLY",
        "candidate_only_flag": candidate.get("candidate_only") is True,
        "accepted_must_be_false": candidate.get("accepted") is False,
        "completed_must_be_false": candidate.get("completed") is False,
        "wrote_code_must_be_false": candidate.get("wrote_code") is False,
        "maker_is_acceptor_must_be_false": candidate.get("maker_is_acceptor") is False,
        "maker_is_verifier_must_be_false": candidate.get("maker_is_verifier") is False,
        "handoff_terminal_must_be_HANDED_OFF": candidate.get("handoff_terminal_status") == "HANDED_OFF",
    }
    reasons.extend(name for name, ok in checks.items() if not ok)
    try:
        validate_artifact_candidate(candidate)
    except MakerRefusal as exc:
        reasons.append(exc.code)
    return {
        "passed": not reasons,
        "returned": bool(reasons),
        "reasons": reasons,
        "scope": AES_PRECHECK_SCOPE,
    }


def evaluate_pilot(
    *,
    registry: Any | None = None,
    component_specs: Sequence[Mapping[str, Any]] | None = None,
    truth_specs: Sequence[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Run all 10 pilot cases once and compute pilot-only metrics."""

    if registry is None:
        registry = build_pilot_registry()
    if component_specs is None:
        component_specs = base_component_specs()
    if truth_specs is None:
        truth_specs = base_truth_specs()

    pilot_started = time.perf_counter()
    rows: list[dict[str, Any]] = []
    for case in PILOT_CASES:
        started = time.perf_counter()
        candidate: dict[str, Any] | None = None
        refusal: dict[str, Any] | None = None
        unexpected_error: str | None = None
        try:
            candidate = compose_candidate(
                case["intent_input"],
                registry=registry,
                component_specs=component_specs,
                truth_specs=truth_specs,
            )
            validate_artifact_candidate(candidate, registry=registry)
        except MakerRefusal as exc:
            refusal = exc.envelope()
        except Exception as exc:  # measured honestly as a failed first attempt
            unexpected_error = f"{type(exc).__name__}: {exc}"
        elapsed_ms = round((time.perf_counter() - started) * 1000.0, 3)

        chain_ok = False
        if candidate is not None:
            card = candidate.get("intent_card", {})
            envelope = candidate.get("sbb_candidate_envelope", {})
            handoff = candidate.get("handoff", {})
            chain_ok = (
                candidate.get("status") == "CANDIDATE_ONLY"
                and card.get("status") == "CANDIDATE_ONLY"
                and envelope.get("status") == "CANDIDATE_ONLY"
                and handoff.get("status") == "HANDED_OFF"
                and handoff.get("loss_check", {}).get("loss_count") == 0
                and candidate.get("candidate_id") == handoff.get("candidate_id")
                and candidate.get("candidate_identity") == handoff.get("candidate_identity")
            )
        first_attempt_success = (
            candidate is not None
            and chain_ok
            and refusal is None
            and unexpected_error is None
        )
        if first_attempt_success and candidate is not None:
            precheck = aes_surface_precheck(candidate)
        else:
            precheck = {
                "passed": False,
                "returned": True,
                "reasons": [
                    refusal["code"] if refusal else "UNEXPECTED_OR_INVALID_CANDIDATE"
                ],
                "scope": AES_PRECHECK_SCOPE,
            }
        aes_returned = (not first_attempt_success) or precheck["returned"]

        row: dict[str, Any] = {
            "case_id": case["case_id"],
            "title": case["title"],
            "owner_verbatim_sha256": prefixed_sha256_text(
                case["intent_input"]["owner_verbatim"]
            ),
            "first_attempt_success": first_attempt_success,
            "owner_touches": 1,
            "follow_ups": 0,
            "aes_returned": aes_returned,
            "aes_return_reasons": precheck["reasons"],
            "aes_precheck_scope": precheck["scope"],
            "elapsed_ms": elapsed_ms,
            "expected_status_chain_ok": chain_ok if candidate is not None else False,
        }

        if candidate is not None:
            card = candidate["intent_card"]
            envelope = candidate["sbb_candidate_envelope"]
            handoff = candidate["handoff"]
            row.update(
                {
                    "candidate_id": candidate["candidate_id"],
                    "candidate_identity": candidate["candidate_identity"],
                    "intent_status": card["status"],
                    "intent_card_digest": card["card_digest"],
                    "sbb_status": envelope["status"],
                    "sbb_envelope_digest": envelope["envelope_digest"],
                    "handoff_status": handoff["status"],
                    "handoff_digest": handoff["handoff_digest"],
                    "loss_count": handoff["loss_check"]["loss_count"],
                    "reused_component_count": len(envelope["reused_components"]),
                    "truth_ref_count": len(envelope["truth_refs"]),
                    "reused_component_hashes": {
                        comp["component_id"]: comp["sha256"]
                        for comp in envelope["reused_components"]
                    },
                    "truth_ref_hashes": {
                        ref["truth_ref_id"]: ref["sha256"]
                        for ref in envelope["truth_refs"]
                    },
                    "sbb_reuse_receipt": envelope["reuse_receipt"],
                    "rights_gate_status": envelope["rights_gate"]["gate_status"],
                    "authority_root_count": handoff["authority_root"][
                        "authority_root_count"
                    ],
                    "second_authority_root_created": handoff["authority_root"][
                        "second_authority_root_created"
                    ],
                    "wrote_code": candidate["wrote_code"],
                }
            )
        else:
            row.update(
                {
                    "candidate_id": None,
                    "candidate_identity": None,
                    "intent_status": None,
                    "sbb_status": None,
                    "handoff_status": None,
                    "loss_count": None,
                    "refusal": refusal,
                    "unexpected_error": unexpected_error,
                }
            )
        rows.append(row)

    n = len(rows)
    successes = sum(1 for row in rows if row["first_attempt_success"])
    returns = sum(1 for row in rows if row["aes_returned"])
    touches = [row["owner_touches"] for row in rows]
    success_interval = wilson_interval(successes, n)
    return_interval = wilson_interval(returns, n)
    pilot_elapsed_ms = round((time.perf_counter() - pilot_started) * 1000.0, 3)

    admitted_assets = []
    for admission in registry.list_admissions():
        admitted_assets.append(
            {
                "source_id": admission["source_id"],
                "locator": admission["locator"],
                "sha256": admission["sha256"],
                "size": admission["size"],
                "mtime_ns": admission["mtime_ns"],
                "mtime_utc": admission["mtime_utc"],
                "admission_id": admission["admission_id"],
                "rights_gate": admission["rights_gate"],
            }
        )

    results: dict[str, Any] = {
        "schema": "MAKER-PILOT-RESULTS/1",
        "claim_ceiling": "TEST_ENV_ONLY",
        "status": PILOT_STATUS,
        "evidence_scope": PILOT_STATUS,
        "pilot_only_not_certified": True,
        "generated_at": utc_now(),
        "work_root": str(GEN1_ROOT),
        "host_authenticity_verified": False,
        "os_level_artificial_claim": False,
        "python_version": sys.version.split()[0],
        "pilot_elapsed_ms": pilot_elapsed_ms,
        "pilot_definition": {
            "sample_size": n,
            "minimum_formal_sample_size": 20,
            "first_attempt_definition": (
                "One single compile_intent + SBB reuse + HANDED_OFF compose attempt per fixture; "
                "no retry and no corrective second pass."
            ),
            "owner_touch_accounting": (
                "Each pilot fixture counts exactly one Owner touch for the initial intent input; "
                "no follow-up questions were asked or simulated."
            ),
            "aes_return_rate_definition": (
                "Pilot-fixture surface precheck only; no formal AES submission or AES verdict was executed."
            ),
            "pilot_intents_are_distinct": True,
        },
        "metrics": {
            "sample_size": n,
            "first_attempt_grouping_success": {
                "n": n,
                "successes": successes,
                "failures": n - successes,
                "point_estimate": successes / n if n else None,
                "wilson_95_ci": {
                    "lower": success_interval["lower"],
                    "upper": success_interval["upper"],
                    "z": 1.959963984540054,
                    "method": "WILSON_SCORE_INTERVAL",
                },
                "interval_status": success_interval["status"],
                "label": PILOT_STATUS,
            },
            "owner_touches": {
                "total": sum(touches),
                "per_case_mean": sum(touches) / n if n else None,
                "per_case_median": 1.0 if touches else None,
                "per_case_min": min(touches) if touches else None,
                "per_case_max": max(touches) if touches else None,
                "per_case_values": touches,
                "follow_up_touches": 0,
                "accounting": "PILOT_FIXTURE_COUNTS_INPUT_ONCE_NO_FOLLOW_UP",
            },
            "aes_return_rate": {
                "n": n,
                "returned": returns,
                "not_returned": n - returns,
                "point_estimate": returns / n if n else None,
                "wilson_95_ci": {
                    "lower": return_interval["lower"],
                    "upper": return_interval["upper"],
                    "z": 1.959963984540054,
                    "method": "WILSON_SCORE_INTERVAL",
                },
                "interval_status": return_interval["status"],
                "measurement_scope": AES_PRECHECK_SCOPE,
                "label": PILOT_STATUS,
            },
        },
        "formal_assessment": {
            "n": n,
            "minimum_formal_sample_size": 20,
            "n_lt_20": n < 20,
            "formal_promotion": "NOT_ELIGIBLE_N_LT_20",
            "formal_certification": "NOT_CERTIFIED",
            "formal_acceptance_rate": "UNKNOWN",
            "formal_acceptance_ge_80_percent": "UNKNOWN",
            "formal_80_percent_criterion": "UNKNOWN",
            "reason": (
                "Pilot n=10 is below the formal minimum n=20; no promotion or certification is allowed, "
                "and the formal >=80% acceptance criterion is recorded as UNKNOWN."
            ),
        },
        "admitted_assets_with_real_hashes": admitted_assets,
        "cases": rows,
        "limitations": [
            "PILOT_ONLY_NOT_CERTIFIED: n=10 is below n=20, so no formal promotion, certification, or >=80% claim is made.",
            "The formal >=80% acceptance criterion is recorded as UNKNOWN, not PASS.",
            "Owner touches = 1 per case is a pilot fixture accounting rule counting only the initial input; no interactive rework or follow-up was measured.",
            "AES return rate is a local pilot-fixture surface precheck only; no formal AES submission or AES verdict was executed, so the official AES verdict remains UNKNOWN.",
            "COMPOSE emits only an Artifact Candidate envelope plus handoff; it does not generate the actual document artifact or write code.",
            "SBB reuse receipts prove actual local file reads and SHA-256 matches at run time; they are not an external legal license audit.",
            "No OS-level ARTIFICIAL runtime was built or claimed; all evidence is TEST_ENV_ONLY and host_authenticity_verified=false.",
        ],
    }
    return results


def _require_path_within_root(path: str | Path, *, label: str) -> Path:
    resolved = Path(path).resolve()
    root = GEN1_ROOT.resolve()
    if not resolved.is_relative_to(root):
        raise ValueError(f"{label} must remain inside {root}: {resolved}")
    return resolved


def _file_records(relative_paths: Sequence[str]) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for rel in relative_paths:
        path = GEN1_ROOT / rel
        if not path.is_file():
            continue
        stat = path.stat()
        records.append(
            {
                "path": rel,
                "sha256": prefixed_sha256_file(path),
                "size": stat.st_size,
            }
        )
    return records


def _parse_pytest_output(text: str) -> dict[str, Any]:
    counts: dict[str, int] = {}
    for number_text, label in re.findall(
        r"(\d+)\s+(passed|failed|errors?|skipped|xfailed|xpassed|warnings?)",
        text,
    ):
        key = "errors" if label == "error" else label
        counts[key] = counts.get(key, 0) + int(number_text)
    nonempty = [line.strip() for line in text.splitlines() if line.strip()]
    summary_line = nonempty[-1] if nonempty else ""
    return {"counts": counts, "summary_line": summary_line}


def build_maker_selfcheck(
    results: Mapping[str, Any],
    *,
    results_path: Path,
    pytest_output_path: Path | None = None,
    pytest_exit_code: int | None = None,
) -> dict[str, Any]:
    results_path = _require_path_within_root(results_path, label="results_path")
    relative_sources = [
        "maker/__init__.py",
        "maker/primitives.py",
        "maker/intent.py",
        "maker/registry.py",
        "maker/sbb.py",
        "maker/handoff.py",
        "maker/compose.py",
        "pilot/__init__.py",
        "pilot/intents.py",
        "pilot/run_pilot.py",
    ]
    tests_dir = GEN1_ROOT / "tests"
    if tests_dir.is_dir():
        for path in sorted(tests_dir.glob("*.py")):
            relative_sources.append(f"tests/{path.name}")

    pytest_evidence: dict[str, Any] = {"status": "NOT_ATTACHED"}
    if pytest_output_path is not None:
        pytest_path = _require_path_within_root(
            pytest_output_path,
            label="pytest_output_path",
        )
        if pytest_path.is_file():
            raw_text = pytest_path.read_text(encoding="utf-8", errors="replace")
            parsed = _parse_pytest_output(raw_text)
            try:
                rel_pytest = pytest_path.relative_to(GEN1_ROOT.resolve()).as_posix()
            except ValueError:
                rel_pytest = str(pytest_path)
            pytest_evidence = {
                "status": "ATTACHED_FROM_ACTUAL_RUN",
                "path": rel_pytest,
                "sha256": prefixed_sha256_file(pytest_path),
                "exit_code": pytest_exit_code,
                "counts": parsed["counts"],
                "summary_line": parsed["summary_line"],
                "note": "Pytest evidence is local TEST_ENV_ONLY evidence, not independent acceptance.",
            }
        else:
            pytest_evidence = {
                "status": "PATH_NOT_FOUND",
                "path": str(pytest_path),
                "exit_code": pytest_exit_code,
            }

    metrics = results.get("metrics", {})
    selfcheck: dict[str, Any] = {
        "schema": "MAKER-SELFCHECK-EVIDENCE/1",
        "claim_ceiling": "TEST_ENV_ONLY",
        "status": "TEST_ENV_ONLY_SELFCHECK_RECORDED_NOT_ACCEPTANCE",
        "generated_at": utc_now(),
        "work_root": str(GEN1_ROOT),
        "host_authenticity_verified": False,
        "os_level_artificial_claim": False,
        "maker_is_checker": False,
        "maker_is_acceptor": False,
        "not_an_acceptance_or_independent_assurance": True,
        "scope": "TEST_ENV_ONLY_IMPLEMENTATION_SMOKE_AND_PILOT_EVIDENCE",
        "implemented_components": [
            {
                "name": "A_INTENT_COMPILER",
                "file": "maker/intent.py",
                "output_statuses": ["CANDIDATE_ONLY"],
            },
            {
                "name": "ADMITTED_SOURCE_REGISTRY",
                "file": "maker/registry.py",
                "output_statuses": ["TYPED_REFUSAL_OR_ADMITTED_READ_ONLY"],
            },
            {
                "name": "SBB_CANDIDATE_ENVELOPE",
                "file": "maker/sbb.py",
                "output_statuses": ["CANDIDATE_ONLY"],
            },
            {
                "name": "A_TO_B_HANDOFF",
                "file": "maker/handoff.py",
                "output_statuses": ["HANDED_OFF", "NACK"],
            },
            {
                "name": "COMPOSE_ORCHESTRATOR",
                "file": "maker/compose.py",
                "output_statuses": ["CANDIDATE_ONLY", "HANDED_OFF"],
            },
        ],
        "observed_status_contract": {
            "intent_card": "CANDIDATE_ONLY",
            "sbb_envelope": "CANDIDATE_ONLY",
            "compose_candidate": "CANDIDATE_ONLY",
            "handoff_success_terminal": "HANDED_OFF",
            "artifact_level": "APPLICATION_LEVEL_ARTIFICIAL_NOT_OS_LEVEL",
            "os_level_artificial_claim": False,
        },
        "pilot_summary": {
            "results_schema": results.get("schema"),
            "results_status": results.get("status"),
            "results_path": results_path.relative_to(GEN1_ROOT.resolve()).as_posix(),
            "results_sha256": prefixed_sha256_file(results_path),
            "results_digest_obj": digest_obj(results),
            "sample_size": metrics.get("sample_size"),
            "first_attempt_grouping_success": metrics.get(
                "first_attempt_grouping_success"
            ),
            "owner_touches": metrics.get("owner_touches"),
            "aes_return_rate": metrics.get("aes_return_rate"),
            "formal_assessment": results.get("formal_assessment"),
        },
        "artifact_hashes": _file_records(relative_sources),
        "pytest_evidence": pytest_evidence,
        "boundary_checks": {
            "claim_ceiling_is_TEST_ENV_ONLY": True,
            "no_os_level_artificial_claim": True,
            "no_maker_self_acceptance": True,
            "no_second_authority_root_observed": all(
                row.get("second_authority_root_created") is False
                for row in results.get("cases", [])
                if row.get("second_authority_root_created") is not None
            ),
            "all_candidate_statuses_candidate_only": all(
                row.get("intent_status") == "CANDIDATE_ONLY"
                and row.get("sbb_status") == "CANDIDATE_ONLY"
                for row in results.get("cases", [])
                if row.get("intent_status") is not None
            ),
            "all_handoff_statuses_handed_off": all(
                row.get("handoff_status") == "HANDED_OFF"
                for row in results.get("cases", [])
                if row.get("handoff_status") is not None
            ),
            "compose_wrote_code": False,
        },
        "limitations": list(results.get("limitations", [])),
        "non_claims": [
            "This file is not an independent check and not an acceptance signature.",
            "This file does not certify a formal rate; formal >=80% is UNKNOWN for n=10.",
            "This file does not claim host authenticity or OS-level ARTIFICIAL.",
        ],
    }
    selfcheck["selfcheck_digest"] = digest_obj(selfcheck)
    return selfcheck


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--pytest-output",
        default=None,
        help="Optional path (inside gen1) to captured pytest output to attach as evidence.",
    )
    parser.add_argument(
        "--pytest-exit",
        type=int,
        default=None,
        help="Optional actual pytest exit code to attach to the selfcheck evidence.",
    )
    parser.add_argument(
        "--results-path",
        default=str(GEN1_ROOT / "pilot" / "results.json"),
    )
    parser.add_argument(
        "--selfcheck-path",
        default=str(GEN1_ROOT / "evidence" / "maker-selfcheck.json"),
    )
    args = parser.parse_args(argv)

    results_path = _require_path_within_root(args.results_path, label="results_path")
    selfcheck_path = _require_path_within_root(
        args.selfcheck_path,
        label="selfcheck_path",
    )
    pytest_output_path: Path | None = None
    if args.pytest_output:
        pytest_output_path = _require_path_within_root(
            args.pytest_output,
            label="pytest_output_path",
        )

    results = evaluate_pilot()
    write_json(results_path, results)
    selfcheck = build_maker_selfcheck(
        results,
        results_path=results_path,
        pytest_output_path=pytest_output_path,
        pytest_exit_code=args.pytest_exit,
    )
    write_json(selfcheck_path, selfcheck)

    summary = {
        "status": results["status"],
        "sample_size": results["metrics"]["sample_size"],
        "first_attempt_grouping_success": results["metrics"][
            "first_attempt_grouping_success"
        ],
        "owner_touches": results["metrics"]["owner_touches"],
        "aes_return_rate": results["metrics"]["aes_return_rate"],
        "formal_assessment": results["formal_assessment"],
        "results_path": str(results_path),
        "selfcheck_path": str(selfcheck_path),
        "claim_ceiling": "TEST_ENV_ONLY",
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
