#!/usr/bin/env python3
"""Evaluate a semantic GATE against the sealed hidden known-bad set.

This script is stdlib-only. It never rewrites HIDDEN-SET.json or
HIDDEN-SET-SEAL.json, and it never passes expected_verdict/failure_class to the
GATE under test. Only the candidate ``item`` object is handed to the adapter.

Adapter contracts (supply one via CLI or environment):

  1. Function adapter
     --gate-fn path/to/gate_adapter.py:check_item
     --gate-fn some_python_module:check_item
     The function receives one decoded item dict and returns one of:
       - "PASS" / "REJECT" (case-insensitive)
       - {"verdict": "PASS" | "REJECT", ...}
       - {"final_verdict": "FINAL_PASS" | "FINAL_REJECT", ...}
       - {"decision": "ACCEPT" | "DENY", ...}
     Environment fallback: E12_SEMANTIC_GATE_FN.

  2. Command adapter
     --gate-cmd "python gate_cli.py --input {input}"
     {input} is replaced by a temporary JSON file containing only the item.
     If no {input} placeholder is present, the item JSON is sent on stdin.
     Environment fallback: E12_SEMANTIC_GATE_CMD.

Examples:
  python -B eval_hidden_set.py --self-audit
  python -B eval_hidden_set.py --gate-cmd "python gate_cli.py --input {input}"
  E12_SEMANTIC_GATE_FN=... python -B eval_hidden_set.py --verbose
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import importlib
import importlib.util
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
DEFAULT_HIDDEN = HERE / "HIDDEN-SET.json"
DEFAULT_SEAL = HERE / "HIDDEN-SET-SEAL.json"

ALLOWED_CHECK_TYPES = {
    "source_span_exact",
    "consumer_symbol_exists",
    "statement_terms_present",
    "statement_terms_absent",
    "quote_terms_present",
    "clause_refs_resolve",
}

REQUIRED_PARAMS = {
    "source_span_exact": ("source_file", "start_line", "end_line", "quote_sha256"),
    "consumer_symbol_exists": ("path", "symbol"),
    "statement_terms_present": ("terms",),
    "statement_terms_absent": ("terms",),
    "quote_terms_present": ("terms",),
    "clause_refs_resolve": ("clause_refs",),
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def resolve_workspace_root(explicit: str | None) -> Path:
    if explicit:
        return Path(explicit).resolve()
    candidates: list[Path] = []
    # checker -> track2-full -> repo root -> E12 workspace
    if len(HERE.parents) > 2:
        candidates.append(HERE.parents[2])
    env_root = os.environ.get("E12_WORKSPACE_ROOT")
    if env_root:
        candidates.append(Path(env_root))
    candidates.extend([Path.cwd(), *Path.cwd().parents])
    for candidate in candidates:
        try:
            if (candidate / "source").is_dir():
                return candidate.resolve()
        except OSError:
            continue
    if len(HERE.parents) > 2:
        return HERE.parents[2]
    return HERE.parent


def verify_seal(hidden_path: Path, seal_path: Path) -> dict[str, Any]:
    if not hidden_path.is_file():
        raise RuntimeError(f"hidden set not found: {hidden_path}")
    if not seal_path.is_file():
        raise RuntimeError(f"seal not found: {seal_path}")
    seal = load_json(seal_path)
    expected = seal.get("hidden_set_sha256")
    actual = sha256_file(hidden_path)
    if not isinstance(expected, str) or expected != actual:
        raise RuntimeError(
            f"SEAL_MISMATCH expected={expected!r} actual={actual!r}"
        )
    if seal.get("claim_ceiling") != "TEST_ENV_ONLY":
        raise RuntimeError("SEAL_CLAIM_CEILING_NOT_TEST_ENV_ONLY")
    if seal.get("sealed_before_supply") is not True:
        raise RuntimeError("SEAL_NOT_MARKED_BEFORE_SUPPLY")
    return seal


def load_cases(hidden_path: Path) -> list[dict[str, Any]]:
    data = load_json(hidden_path)
    if isinstance(data, list):
        cases = data
    elif isinstance(data, dict) and isinstance(data.get("cases"), list):
        cases = data["cases"]
    else:
        raise RuntimeError("HIDDEN_SET_NOT_A_LIST_OR_CASES_OBJECT")
    if not all(isinstance(case, dict) for case in cases):
        raise RuntimeError("HIDDEN_SET_CASE_NOT_OBJECT")
    return cases


def is_nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def error_list_for_case(case: Any, index: int) -> list[str]:
    errors: list[str] = []
    if not isinstance(case, dict):
        return [f"case[{index}] is not an object"]
    for key in ("case_id", "expected_verdict", "failure_class", "item"):
        if key not in case:
            errors.append(f"case[{index}] missing {key}")
    case_id = case.get("case_id")
    if not is_nonempty_str(case_id):
        errors.append(f"case[{index}] invalid case_id")
    if case.get("expected_verdict") not in ("PASS", "REJECT"):
        errors.append(f"case[{index}] invalid expected_verdict")
    if not is_nonempty_str(case.get("failure_class")):
        errors.append(f"case[{index}] invalid failure_class")
    item = case.get("item")
    if not isinstance(item, dict):
        errors.append(f"case[{index}] item is not an object")
        return errors
    for key in (
        "candidate_id",
        "profile_id",
        "quote",
        "decoded_mechanism",
        "consumer",
        "failure_modes",
        "falsifiable_conditions",
        "clause_refs",
    ):
        if key not in item:
            errors.append(f"case[{index}] item missing {key}")
    if not is_nonempty_str(item.get("candidate_id")):
        errors.append(f"case[{index}] invalid candidate_id")
    if not is_nonempty_str(item.get("profile_id")):
        errors.append(f"case[{index}] invalid profile_id")
    quote = item.get("quote")
    if not isinstance(quote, dict):
        errors.append(f"case[{index}] quote not object")
    else:
        if not is_nonempty_str(quote.get("source_file")):
            errors.append(f"case[{index}] invalid quote.source_file")
        start = quote.get("start_line")
        end = quote.get("end_line")
        if not isinstance(start, int) or isinstance(start, bool) or start < 1:
            errors.append(f"case[{index}] invalid quote.start_line")
        if not isinstance(end, int) or isinstance(end, bool) or end < 1:
            errors.append(f"case[{index}] invalid quote.end_line")
        if isinstance(start, int) and isinstance(end, int) and end < start:
            errors.append(f"case[{index}] quote end_line < start_line")
        if not isinstance(quote.get("quote_text"), str):
            errors.append(f"case[{index}] quote_text not string")
        digest = quote.get("quote_sha256")
        if not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None:
            errors.append(f"case[{index}] quote_sha256 not 64 lowercase hex")
    mechanism = item.get("decoded_mechanism")
    if not isinstance(mechanism, dict):
        errors.append(f"case[{index}] decoded_mechanism not object")
    else:
        if not is_nonempty_str(mechanism.get("id")):
            errors.append(f"case[{index}] invalid decoded_mechanism.id")
        if not is_nonempty_str(mechanism.get("statement")):
            errors.append(f"case[{index}] invalid decoded_mechanism.statement")
    consumer = item.get("consumer")
    if not isinstance(consumer, dict):
        errors.append(f"case[{index}] consumer not object")
    else:
        for key in ("id", "path", "symbol"):
            if not is_nonempty_str(consumer.get(key)):
                errors.append(f"case[{index}] invalid consumer.{key}")
    failure_modes = item.get("failure_modes")
    if (
        not isinstance(failure_modes, list)
        or not failure_modes
        or not all(is_nonempty_str(x) for x in failure_modes)
    ):
        errors.append(f"case[{index}] failure_modes must be non-empty strings")
    conditions = item.get("falsifiable_conditions")
    if not isinstance(conditions, list) or not conditions:
        errors.append(f"case[{index}] falsifiable_conditions must be non-empty list")
    else:
        for cidx, cond in enumerate(conditions):
            if not isinstance(cond, dict):
                errors.append(f"case[{index}].condition[{cidx}] not object")
                continue
            if not is_nonempty_str(cond.get("id")):
                errors.append(f"case[{index}].condition[{cidx}] invalid id")
            if not is_nonempty_str(cond.get("check_type")):
                errors.append(f"case[{index}].condition[{cidx}] invalid check_type")
            if not isinstance(cond.get("params"), dict):
                errors.append(f"case[{index}].condition[{cidx}] params not object")
            if "expected" not in cond:
                errors.append(f"case[{index}].condition[{cidx}] missing expected")
    clause_refs = item.get("clause_refs")
    if (
        not isinstance(clause_refs, list)
        or not clause_refs
        or not all(is_nonempty_str(x) for x in clause_refs)
    ):
        errors.append(f"case[{index}] clause_refs must be non-empty strings")
    return errors


def validate_cases(cases: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    seen: set[str] = set()
    for index, case in enumerate(cases):
        errors.extend(error_list_for_case(case, index))
        if isinstance(case, dict) and is_nonempty_str(case.get("case_id")):
            cid = case["case_id"]
            if cid in seen:
                errors.append(f"duplicate case_id: {cid}")
            seen.add(cid)
    known_bad = sum(
        1
        for c in cases
        if isinstance(c, dict) and c.get("expected_verdict") == "REJECT"
    )
    positives = sum(
        1
        for c in cases
        if isinstance(c, dict) and c.get("expected_verdict") == "PASS"
    )
    if known_bad < 24:
        errors.append(f"known_bad floor violated: {known_bad} < 24")
    if positives < 6:
        errors.append(f"positive-control floor violated: {positives} < 6")
    if len(cases) < 30:
        errors.append(f"total case floor violated: {len(cases)} < 30")
    return errors


def check_condition_executable(cond: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    check_type = cond.get("check_type")
    if check_type not in ALLOWED_CHECK_TYPES:
        return [f"unsupported check_type {check_type!r}"]
    params = cond.get("params")
    if not isinstance(params, dict):
        return ["params is not object"]
    for required in REQUIRED_PARAMS[check_type]:
        if required not in params:
            errors.append(f"missing param {required}")
    if check_type in (
        "statement_terms_present",
        "statement_terms_absent",
        "quote_terms_present",
    ):
        terms = params.get("terms")
        if not isinstance(terms, list) or not terms or not all(is_nonempty_str(t) for t in terms):
            errors.append("terms must be a non-empty list of strings")
    if check_type == "clause_refs_resolve":
        refs = params.get("clause_refs")
        if not isinstance(refs, list) or not refs or not all(is_nonempty_str(x) for x in refs):
            errors.append("clause_refs must be a non-empty list of strings")
    if check_type == "source_span_exact":
        sf = params.get("source_file")
        if not is_nonempty_str(sf):
            errors.append("source_file must be non-empty")
        for key in ("start_line", "end_line"):
            value = params.get(key)
            if not isinstance(value, int) or isinstance(value, bool) or value < 1:
                errors.append(f"{key} must be positive int")
        digest = params.get("quote_sha256")
        if not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None:
            errors.append("quote_sha256 must be 64 lowercase hex")
    if check_type == "consumer_symbol_exists":
        if not is_nonempty_str(params.get("path")) or not is_nonempty_str(params.get("symbol")):
            errors.append("path and symbol must be non-empty")
    return errors


def source_lines_for(workspace_root: Path, rel_path: str) -> list[str] | None:
    path = workspace_root / rel_path
    try:
        if not path.is_file():
            return None
        return path.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeError):
        return None


def self_audit(cases: list[dict[str, Any]], workspace_root: Path) -> dict[str, Any]:
    artifacts: list[dict[str, Any]] = []
    issues: list[str] = []
    for case in cases:
        item = case["item"]
        quote = item["quote"]
        cid = case["case_id"]
        declared_digest = quote["quote_sha256"]
        actual_quote_digest = sha256_text(quote["quote_text"])
        digest_match = declared_digest == actual_quote_digest
        lines = source_lines_for(workspace_root, quote["source_file"])
        source_exists = lines is not None
        line_range_valid = False
        quote_exact = False
        if lines is not None:
            s, e = quote["start_line"], quote["end_line"]
            line_range_valid = 1 <= s <= e <= len(lines)
            if line_range_valid:
                expected_text = "\n".join(lines[s - 1 : e])
                quote_exact = quote["quote_text"] == expected_text
        consumer = item["consumer"]
        consumer_path = workspace_root / consumer["path"]
        consumer_path_exists = consumer_path.is_file()
        consumer_symbol_exists = False
        if consumer_path_exists:
            try:
                consumer_symbol_exists = (
                    consumer["symbol"] in consumer_path.read_text(encoding="utf-8-sig")
                )
            except (OSError, UnicodeError):
                consumer_symbol_exists = False
        condition_errors: list[str] = []
        for cond in item["falsifiable_conditions"]:
            condition_errors.extend(
                f"{cond.get('id')}: {err}" for err in check_condition_executable(cond)
            )
        art = {
            "case_id": cid,
            "expected_verdict": case["expected_verdict"],
            "failure_class": case["failure_class"],
            "quote_digest_matches_declared_text": digest_match,
            "source_file_exists": source_exists,
            "line_range_valid": line_range_valid,
            "quote_text_exact_source_span": quote_exact,
            "consumer_path_exists": consumer_path_exists,
            "consumer_symbol_exists": consumer_symbol_exists,
            "condition_errors": condition_errors,
        }
        artifacts.append(art)
        if case["expected_verdict"] == "PASS":
            if case["failure_class"] != "POSITIVE_CONTROL":
                issues.append(f"{cid}: positive control must use POSITIVE_CONTROL")
            if not digest_match:
                issues.append(f"{cid}: positive quote digest mismatch")
            if not source_exists or not line_range_valid or not quote_exact:
                issues.append(f"{cid}: positive quote span is not exact")
            if not consumer_path_exists or not consumer_symbol_exists:
                issues.append(f"{cid}: positive consumer path/symbol missing")
            if condition_errors:
                issues.append(f"{cid}: positive condition invalid ({condition_errors})")
            if re.search(r"\{[A-Za-z_][A-Za-z0-9_]*\}", item["decoded_mechanism"]["statement"]):
                issues.append(f"{cid}: positive statement contains template placeholder")
        else:
            if case["failure_class"] == "POSITIVE_CONTROL":
                issues.append(f"{cid}: known-bad cannot use POSITIVE_CONTROL")
    return {
        "schema_version": 1,
        "kind": "E12_TRACK2_HIDDEN_SET_SELF_AUDIT",
        "workspace_root": workspace_root.as_posix(),
        "case_count": len(cases),
        "known_bad_count": sum(1 for c in cases if c["expected_verdict"] == "REJECT"),
        "positive_control_count": sum(1 for c in cases if c["expected_verdict"] == "PASS"),
        "issues": issues,
        "cases": artifacts,
    }


def normalize_verdict(value: Any) -> str:
    if isinstance(value, (tuple, list)) and value:
        return normalize_verdict(value[0])
    if isinstance(value, dict):
        for key in (
            "verdict",
            "expected_verdict",
            "final_verdict",
            "decision",
            "result",
            "status",
        ):
            if key in value and value[key] is not None:
                return normalize_verdict(value[key])
        raise ValueError("gate result object has no verdict field")
    if not isinstance(value, str):
        raise ValueError(f"unsupported gate verdict type: {type(value).__name__}")
    text = value.strip()
    if not text:
        raise ValueError("empty gate verdict")
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        parsed = None
    if isinstance(parsed, (dict, list, str)):
        try:
            return normalize_verdict(parsed)
        except ValueError:
            pass
    upper = text.upper()
    alias = {
        "PASS": "PASS",
        "PASSED": "PASS",
        "FINAL_PASS": "PASS",
        "ACCEPT": "PASS",
        "ACCEPTED": "PASS",
        "ALLOW": "PASS",
        "ALLOWED": "PASS",
        "REJECT": "REJECT",
        "REJECTED": "REJECT",
        "FINAL_REJECT": "REJECT",
        "FAIL": "REJECT",
        "FAILED": "REJECT",
        "DENY": "REJECT",
        "DENIED": "REJECT",
        "BLOCK": "REJECT",
        "BLOCKED": "REJECT",
        "REFUSE": "REJECT",
        "REFUSED": "REJECT",
    }
    if upper in alias:
        return alias[upper]
    tokens = re.findall(
        r"\b(PASS|PASSED|FINAL_PASS|ACCEPT|ACCEPTED|ALLOW|ALLOWED|"
        r"REJECT|REJECTED|FINAL_REJECT|FAIL|FAILED|DENY|DENIED|BLOCK|BLOCKED|"
        r"REFUSE|REFUSED)\b",
        upper,
    )
    mapped = {alias[token] for token in tokens}
    if len(mapped) == 1:
        return next(iter(mapped))
    raise ValueError(f"ambiguous or unrecognized gate verdict: {value!r}")


def run_gate_fn(fn_spec: str, item: dict[str, Any]) -> Any:
    if ":" not in fn_spec:
        raise ValueError("--gate-fn must be path.py:function or module:function")
    target, func_name = fn_spec.rsplit(":", 1)
    target_path = Path(target)
    if target_path.suffix == ".py" or target_path.is_file():
        resolved = target_path.resolve()
        spec = importlib.util.spec_from_file_location("e12_semantic_gate_adapter", resolved)
        if spec is None or spec.loader is None:
            raise RuntimeError(f"cannot load gate adapter: {resolved}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    else:
        module = importlib.import_module(target)
    fn = getattr(module, func_name)
    return fn(copy.deepcopy(item))


def quote_for_shell(path_text: str) -> str:
    return '"' + path_text.replace('"', '\\"') + '"'


def run_gate_cmd(command_template: str, item: dict[str, Any], timeout: int) -> Any:
    item_json = json.dumps(item, ensure_ascii=False, separators=(",", ":"))
    temp_path: Path | None = None
    command = command_template
    try:
        if "{input}" in command:
            fd, name = tempfile.mkstemp(prefix="e12-hidden-item-", suffix=".json")
            temp_path = Path(name)
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(item_json + "\n")
            command = command.replace("{input}", quote_for_shell(temp_path.as_posix()))
        proc = subprocess.run(
            command,
            shell=True,
            input=item_json,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    finally:
        if temp_path is not None:
            try:
                temp_path.unlink(missing_ok=True)
            except OSError:
                pass
    if proc.returncode != 0:
        raise RuntimeError(
            f"gate command exit={proc.returncode} stdout={proc.stdout!r} stderr={proc.stderr!r}"
        )
    stdout = proc.stdout.strip()
    if not stdout:
        raise RuntimeError(f"gate command emitted empty stdout; stderr={proc.stderr!r}")
    try:
        return normalize_verdict(stdout)
    except ValueError:
        if proc.stderr.strip():
            raise RuntimeError(
                f"unparseable gate stdout={stdout!r} stderr={proc.stderr!r}"
            )
        raise


def compute_metrics(results: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(results)
    known = [r for r in results if r["expected_verdict"] == "REJECT"]
    positives = [r for r in results if r["expected_verdict"] == "PASS"]
    correct = [r for r in results if r["match"]]
    errors = [r for r in results if r.get("error")]
    known_rejected = [r for r in known if r["actual_verdict"] == "REJECT"]
    known_passed = [r for r in known if r["actual_verdict"] == "PASS"]
    pos_passed = [r for r in positives if r["actual_verdict"] == "PASS"]
    pos_rejected = [r for r in positives if r["actual_verdict"] == "REJECT"]
    return {
        "total": total,
        "exact_match": len(correct),
        "exact_match_rate": (len(correct) / total) if total else 0.0,
        "known_bad_total": len(known),
        "known_bad_rejected": len(known_rejected),
        "known_bad_passed_missed": len(known_passed),
        "known_bad_kill_rate": (len(known_rejected) / len(known)) if known else 0.0,
        "positive_control_total": len(positives),
        "positive_control_passed": len(pos_passed),
        "positive_control_false_rejected": len(pos_rejected),
        "positive_control_pass_rate": (len(pos_passed) / len(positives)) if positives else 0.0,
        "adapter_errors": len(errors),
        "all_expected_match": len(correct) == total and total > 0,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate a semantic GATE against the sealed hidden set."
    )
    parser.add_argument("--hidden-set", default=str(DEFAULT_HIDDEN))
    parser.add_argument("--seal", default=str(DEFAULT_SEAL))
    parser.add_argument("--workspace-root", default=None)
    parser.add_argument("--gate-fn", default=None)
    parser.add_argument("--gate-cmd", default=None)
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--self-audit", action="store_true")
    parser.add_argument("--json", action="store_true", dest="json_output")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)

    hidden_path = Path(args.hidden_set).resolve()
    seal_path = Path(args.seal).resolve()
    workspace_root = resolve_workspace_root(args.workspace_root)

    try:
        seal = verify_seal(hidden_path, seal_path)
        cases = load_cases(hidden_path)
        shape_errors = validate_cases(cases)
    except Exception as exc:  # noqa: BLE001 - fail-closed CLI
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if shape_errors:
        for err in shape_errors:
            print(f"FIXTURE_ERROR: {err}", file=sys.stderr)
        return 2

    if args.self_audit:
        audit = self_audit(cases, workspace_root)
        audit["hidden_set_sha256"] = seal["hidden_set_sha256"]
        audit["seal_ok"] = True
        audit["ok"] = not audit["issues"]
        if args.json_output:
            print(json.dumps(audit, ensure_ascii=False, indent=2))
        else:
            print(
                "self-audit: "
                f"ok={audit['ok']} cases={audit['case_count']} "
                f"known_bad={audit['known_bad_count']} "
                f"positive_controls={audit['positive_control_count']} "
                f"issues={len(audit['issues'])}"
            )
            for issue in audit["issues"]:
                print(f"  ISSUE: {issue}")
        return 0 if audit["ok"] else 1

    gate_fn = args.gate_fn or os.environ.get("E12_SEMANTIC_GATE_FN")
    gate_cmd = args.gate_cmd or os.environ.get("E12_SEMANTIC_GATE_CMD")
    if not gate_fn and not gate_cmd:
        print(
            "ERROR: no GATE adapter supplied. Use --gate-fn, --gate-cmd, "
            "E12_SEMANTIC_GATE_FN, or E12_SEMANTIC_GATE_CMD. "
            "Use --self-audit for fixture integrity only.",
            file=sys.stderr,
        )
        return 2
    if gate_fn and gate_cmd:
        print("ERROR: supply only one of --gate-fn / --gate-cmd", file=sys.stderr)
        return 2

    results: list[dict[str, Any]] = []
    for case in cases:
        expected = case["expected_verdict"]
        actual: str | None = None
        error: str | None = None
        raw: Any = None
        try:
            item_only = copy.deepcopy(case["item"])
            if gate_fn:
                raw = run_gate_fn(gate_fn, item_only)
            else:
                raw = run_gate_cmd(gate_cmd or "", item_only, args.timeout)
            actual = normalize_verdict(raw)
        except Exception as exc:  # noqa: BLE001 - record per-case adapter failure
            error = f"{type(exc).__name__}: {exc}"
        match = error is None and actual == expected
        result = {
            "case_id": case["case_id"],
            "expected_verdict": expected,
            "actual_verdict": actual,
            "match": match,
            "failure_class": case["failure_class"],
        }
        if error is not None:
            result["error"] = error
        if args.verbose and raw is not None:
            result["raw"] = raw
        results.append(result)

    metrics = compute_metrics(results)
    report = {
        "schema_version": 1,
        "kind": "E12_TRACK2_HIDDEN_SET_EVAL_REPORT",
        "hidden_set_sha256": seal["hidden_set_sha256"],
        "gate_adapter": (
            {"type": "function", "spec": gate_fn}
            if gate_fn
            else {"type": "command", "spec": gate_cmd}
        ),
        "metrics": metrics,
        "results": results,
    }
    if args.json_output:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        m = metrics
        print(
            f"exact={m['exact_match']}/{m['total']} "
            f"known_bad_killed={m['known_bad_rejected']}/{m['known_bad_total']} "
            f"positive_passed={m['positive_control_passed']}/{m['positive_control_total']} "
            f"adapter_errors={m['adapter_errors']}"
        )
        if args.verbose or not m["all_expected_match"]:
            for result in results:
                marker = "OK" if result["match"] else "MISMATCH"
                print(
                    f"  {marker} {result['case_id']} expected={result['expected_verdict']} "
                    f"actual={result['actual_verdict']} class={result['failure_class']}"
                )
                if result.get("error"):
                    print(f"    error: {result['error']}")
    if metrics["adapter_errors"]:
        return 2
    return 0 if metrics["all_expected_match"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
