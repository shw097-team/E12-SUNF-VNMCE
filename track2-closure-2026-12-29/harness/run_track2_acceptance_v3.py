#!/usr/bin/env python3
"""Execute frozen Track2-applicable acceptance checks; preserve 166 baseline.

These are track2-scoped executable checks, not a claim that the full AMBP
product acceptance suite was implemented or run.
"""
from __future__ import annotations

import ast
import copy
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import (  # noqa: E402
    CLAIM_CEILING,
    OWNER_ACCEPTANCE,
    SESSION_DIR,
    local_now,
    sha256_file,
    sha256_text,
    utc_now,
    write_json,
)
from scaffold.governance_kernels import append_only_revision, federate_holon_scope  # noqa: E402
from scaffold.overlap_axes import clause_index  # noqa: E402
from scaffold.profile_policy_kernel import (  # noqa: E402
    ProfileRouter,
    enforce_authority_separation,
    enforce_promotion_separation,
    enforce_research_candidate_only,
    enforce_rights_isolation,
)
from scaffold.span_semantics import verify_quote_span  # noqa: E402

ACCEPTANCE = SESSION_DIR / "acceptance"
SUPPLY = SESSION_DIR / "supply-v3"
PRIOR = SESSION_DIR.parent / "track2-e12-decode-2026-12-28"


def load_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def probe(item: dict) -> dict:
    # Deep-copy so negative probes that mutate nested contexts cannot
    # contaminate the real supply item or later acceptance checks.
    p = copy.deepcopy(item)
    p.update(copy.deepcopy(item.get("consumer_input_projection") or {}))
    p.setdefault("gate_verdict", "PASS")
    p.setdefault("receipt_id", "GATE-CHECK")
    return p


def main() -> int:
    base_tsv = ACCEPTANCE / "AC-166-STATUS.tsv"
    rows = list(csv.DictReader(base_tsv.open(encoding="utf-8-sig"), delimiter="\t"))
    lib = load_json(PRIOR / "clause-library" / "CLAUSE_LIBRARY.json")
    ac_meta = {r["clause_id"]: r for r in lib["acceptance_cases"]}
    req_meta = {r["clause_id"]: r for r in lib["requirements"]}
    applicable = [r for r in rows if r.get("proposed_track2_applicability") == "TRACK2_APPLICABLE"]
    applicable_ids = [r["clause_id"] for r in applicable]
    freeze = {
        "schema_version": 1,
        "kind": "E12_TRACK2_APPLICABLE_DENOMINATOR_FREEZE",
        "frozen_at_utc": utc_now(),
        "frozen_at_local": local_now(),
        "claim_ceiling": CLAIM_CEILING,
        "baseline_total_cases": len(rows),
        "baseline_status_at_freeze": "NOT_RUN_ALL_166_PRESERVED",
        "applicable_count": len(applicable_ids),
        "not_in_track2_scope_count": len(rows) - len(applicable_ids),
        "applicable_clause_ids": sorted(applicable_ids),
        "rule": "Track2-applicable = constrains Track2 artifacts/gates/analysis and locally testable without product SUNF/E12 runtime, Registry, qualification or release.",
        "scope_note": "Results below are TRACK2_SCOPED_LOCAL_TEST, not formal AMBP product acceptance.",
    }
    write_json(ACCEPTANCE / "APPLICABLE-DENOMINATOR-FREEZE.json", freeze)

    items = [load_json(p) for p in sorted((SUPPLY / "items").glob("SUP-V3-E12-*.json"))]
    manifest = load_json(SUPPLY / "SUPPLY-MANIFEST.json")
    gate_summary = load_json(SUPPLY / "SUPPLY-GATE-SUMMARY.json")
    mutation = load_json(SUPPLY / "MUTATION-REPORT.json")
    shuffle = load_json(SUPPLY / "SHUFFLE-REPORT.json")
    diversity = load_json(SUPPLY / "DIVERSITY-REPORT.json")
    build = load_json(SUPPLY / "BUILD-REPORT.json")
    continuation = load_json(SESSION_DIR / "decoded-ambp" / "AMBP-CONTINUATION-V3.json")
    coverage = load_json(SESSION_DIR / "decoded-ambp" / "COVERAGE-11PLUS1-V3.json")
    d2 = load_json(SESSION_DIR / "decoded-ambp" / "D2-SCOPE-MAP-V3.json")
    open_holds = load_json(ACCEPTANCE / "OPEN-HOLD-INVENTORY.json")
    preflight = load_json(SESSION_DIR / "preflight" / "ARCHIVE-HASH-VERIFICATION.json")
    source_pin = load_json(SESSION_DIR / "preflight" / "SOURCE-PIN.json")
    e2e = load_json(SESSION_DIR / "evidence" / "E2E-RUN-V3.json")
    a0 = load_json(SESSION_DIR / "control" / "A0-A4-STATUS.json")
    v1_neg = load_json(SESSION_DIR / "evidence" / "V1-SHUFFLE-NEGATIVE-V3.json")
    consumer_registry = load_json(SESSION_DIR / "scaffold" / "CONSUMER-REGISTRY.json")
    five_map = load_json(SESSION_DIR / "fabric" / "FIVE-DOMAIN-RESPONSIBILITY-MAP.json")
    idx = clause_index(include_additive=True)

    # Run unit tests once.
    test_proc = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", "harness/tests", "-p", "test_*.py", "-q"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        cwd=str(SESSION_DIR), timeout=180,
        env={**__import__("os").environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1"},
    )
    unit_tests_ok = test_proc.returncode == 0
    write_json(SESSION_DIR / "evidence" / "UNIT-TESTS.json", {
        "schema_version": 1, "exit": test_proc.returncode,
        "stdout_tail": test_proc.stdout[-2000:], "stderr_tail": test_proc.stderr[-2000:],
        "ok": unit_tests_ok, "claim_ceiling": CLAIM_CEILING,
    })

    # Build oracle/rollback table for every applicable AC.
    rollback_rows = []
    for i, cid in enumerate(sorted(applicable_ids), 1):
        rollback_rows.append({
            "clause_id": cid,
            "test_id": f"T2-AC-{i:03d}",
            "oracle": f"deterministic track2-scoped check for {cid} against session artifacts",
            "rollback": "withdraw affected candidate/gate result, restore prior manifest revision, keep ledger and archived attempt; no history rewrite",
        })
    with (ACCEPTANCE / "TRACK2-ORACLE-ROLLBACK.tsv").open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=["clause_id", "test_id", "oracle", "rollback"], delimiter="\t")
        w.writeheader()
        w.writerows(rollback_rows)
    test_id_by_ac = {r["clause_id"]: r["test_id"] for r in rollback_rows}

    def all_items_final_pass():
        return all(load_json(SUPPLY / "gate-results" / f"{it['candidate_id']}.json")["final_verdict"] == "FINAL_PASS" for it in items)

    def all_locators_ok():
        return all(verify_quote_span(it)["ok"] for it in items) and not preflight.get("warnings", [])

    def rights_ok():
        probe_ok = all(enforce_rights_isolation(probe(it))["ok"] for it in items)
        bad = probe(items[0])
        bad["rights_context"]["private_raw_embedded"] = True
        return probe_ok and not enforce_rights_isolation(bad)["ok"]

    def authority_ok():
        probe_ok = all(enforce_authority_separation(probe(it))["ok"] for it in items)
        bad = probe(items[0])
        bad["policy_context"]["creates_second_runtime"] = True
        return probe_ok and not enforce_authority_separation(bad)["ok"]

    def profile_namespace_ok():
        router = ProfileRouter()
        ok_verified = all(router.route(p)["ok"] for p in router.verified)
        blocked_defer = all(not router.route(p)["ok"] for p in router.deferred)
        return ok_verified and blocked_defer and all(it["profile_id"] in router.verified for it in items)

    def review_ok():
        rp = SESSION_DIR / "review" / "INDEPENDENT-REVIEW.json"
        if not rp.is_file():
            return None, "independent review not completed yet"
        r = load_json(rp)
        ok = r.get("verdict") == "ACCEPT" and r.get("blocking_finding_count", 0) == 0
        return ok, {"verdict": r.get("verdict"), "blocking": r.get("blocking_finding_count")}

    def secret_scan_ok():
        rx = re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|sk-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{30,}")
        findings = []
        exts = {".json", ".md", ".py", ".tsv", ".txt", ".jsonl", ".sha256"}
        for p in SESSION_DIR.rglob("*"):
            if not p.is_file() or p.suffix.lower() not in exts or "archive" in p.parts:
                continue
            if p.stat().st_size > 5_000_000:
                continue
            text = p.read_text(encoding="utf-8", errors="ignore")
            if rx.search(text):
                findings.append(p.relative_to(SESSION_DIR).as_posix())
        bank = [p for p in (SESSION_DIR / "source").rglob("*")] if (SESSION_DIR / "source").exists() else []
        return not findings and not bank, {"secret_findings": findings, "credential_files_in_session": len(bank)}

    def import_boundary_ok():
        files = list((SESSION_DIR / "scaffold").glob("*.py")) + list((SESSION_DIR / "harness").glob("*.py"))
        forbidden = {"langchain", "langgraph", "chromadb", "faiss", "neo4j", "graphrag", "temporalio"}
        bad = []
        for p in files:
            tree = ast.parse(p.read_text(encoding="utf-8"))
            for n in ast.walk(tree):
                if isinstance(n, ast.Import):
                    for a in n.names:
                        if a.name.split(".")[0] in forbidden:
                            bad.append(f"{p.name}:{a.name}")
                elif isinstance(n, ast.ImportFrom) and n.module:
                    if n.module.split(".")[0] in forbidden:
                        bad.append(f"{p.name}:{n.module}")
        return not bad, {"forbidden_imports": bad, "stdlib_and_scaffold_only": not bad}

    def numeric_ok():
        vals = {
            "manifest_effective": manifest["effective_count"],
            "gate_item_count": gate_summary["item_count"],
            "build_effective": build["effective_count"],
            "continuation_items": continuation["totals"]["items_covered"],
            "diversity_raw": diversity["raw_item_count"],
            "mutation_total_expected": mutation["total_mutations"] == mutation.get("mutation_class_count", 18) * len(items),
            "mutation_killed": mutation["total_killed"] == mutation["total_mutations"],
        }
        return (
            vals["manifest_effective"] == vals["gate_item_count"] == vals["build_effective"] == vals["continuation_items"] == vals["diversity_raw"] == len(items)
            and vals["mutation_total_expected"] and vals["mutation_killed"]
        ), vals

    def source_manifest_ok():
        files = source_pin["all_source_files"]["files"]
        mismatches = []
        for entry in files:
            p = SESSION_DIR.parents[1] / "source" / entry["path"]
            if not p.is_file() or sha256_file(p) != entry["sha256"]:
                mismatches.append(entry["path"])
        return len(files) >= 42 and not mismatches, {"source_files": len(files), "mismatches": mismatches}

    def stale_source_ok():
        bad = json.loads(json.dumps(items[0]))
        bad["quote"]["source_sha256"] = "0" * 64
        return not verify_quote_span(bad)["ok"], "altered source digest rejected"

    def append_only_ok():
        ok = append_only_revision(probe(items[0]))["ok"]
        bad = probe(items[0])
        bad["revision_context"]["overwrites_prior_record"] = True
        return ok and not append_only_revision(bad)["ok"]

    def research_only_ok():
        return all(enforce_research_candidate_only(probe(it))["ok"] for it in items)

    def federation_ok():
        return all(federate_holon_scope(probe(it))["ok"] for it in items) and not federate_holon_scope({
            **probe(items[0]),
            "federation_context": {**probe(items[0])["federation_context"], "rights_union_forbidden": False},
        })["ok"]

    def deliverable_files_ok():
        need = [
            "HANDOFF-S2-S3.md", "CLOSEOUT.md", "GOAL.md", "PLAN.md", "TASKS.tsv", "TASK-LIST.md",
            "supply-v3/SUPPLY-MANIFEST.json", "supply-v3/SUPPLY-RECEIPT.json", "shadow/TRACK1-HANDOFF-ENVELOPE-V3.json",
            "ledger/RECEIPTS.jsonl", "ledger/RESIDUAL-LEDGER.json", "ledger/COST-LEDGER.json",
            "evidence/E2E-RUN-V3.json", "scaffold/README.md",
        ]
        missing = [x for x in need if not (SESSION_DIR / x).is_file()]
        return not missing, {"missing": missing}

    def open_hold_ok():
        holds = open_holds.get("holds", open_holds.get("items", []))
        closed = sum(1 for h in holds if str(h.get("disposition") or h.get("status") or "").upper() in {"CLOSED", "CLOSE", "RESOLVED"})
        return len(holds) == 12 and closed == 0, {"holds": len(holds), "closed": closed}

    def finite_list_ok():
        ok = all(len(it.get("failure_modes", [])) >= 2 and len(it.get("falsifiable_conditions", [])) >= 2 for it in items)
        return ok, {"items": len(items)}

    checks = {
        "AC-E12-R003": lambda: (authority_ok(), "authority separation + negative second-runtime probe"),
        "AC-E12-R010": lambda: (rights_ok(), "rights/private isolation consumer positive+negative"),
        "AC-E12-R011": lambda: (all_locators_ok(), "exact span/digest + zero unresolved locators"),
        "AC-E12-R017": lambda: (profile_namespace_ok(), "8 verified + 4 deferred router; no deferred generation"),
        "AC-E12-R021": lambda: review_ok(),
        "AC-E12-R023": lambda: secret_scan_ok(),
        "AC-E12-R025": lambda: import_boundary_ok(),
        "AC-E12-R026": lambda: (bool(e2e.get("ok")), "single vertical slice E2E CLI replay"),
        "AC-E12-R031": lambda: (all(v == "NOT_RUN" for k, v in a0.items() if k in {"a0", "a1", "a2", "a3", "a4", "b0_b4"}) and not a0.get("improvement_rate_claimed"), "A0-A4/B0-B4 all NOT_RUN"),
        "AC-E12-R032": lambda: (manifest["owner_acceptance"] == OWNER_ACCEPTANCE and manifest["dual_promotion_allowed"] is False, "HOLD/FAIL_CLOSED ceiling"),
        "AC-E12-R033": lambda: (load_json(SESSION_DIR / "shadow" / "TRACK1-HANDOFF-ENVELOPE-V3.json").get("ontology_version") == "GEN2_ONTOLOGY_V3", "GEN2 ontology handoff marker"),
        "AC-E12-R034": deliverable_files_ok,
        "AC-E12-R041": lambda: (all_items_final_pass() and continuation["totals"]["all_batch_refs_resolve"] and mutation["all_killed"] and (ACCEPTANCE / "TRACK2-ORACLE-ROLLBACK.tsv").is_file(), "trace/oracle/rollback + negative regression"),
        "AC-E12-R045": numeric_ok,
        "AC-E12-R046": lambda: (all_locators_ok(), "reverse locator recheck"),
        "AC-E12-R047": lambda: (unit_tests_ok and mutation["all_killed"] and shuffle["all_rejected"] and v1_neg["v2_semantic_gate_on_same_shuffled_v1"]["rejected_count"] == 74, "tests + mutation + shuffle + v1 negative"),
        "AC-E12-R048": lambda: (manifest["claim_ceiling"] == CLAIM_CEILING and not a0.get("success_rate_claimed"), "claim ceiling preserved"),
        "AC-E12-R049": open_hold_ok,
        "AC-E12-R075": lambda: (open_hold_ok()[0] and manifest["declared_claim_ceiling"] == "DESIGN_ONLY", "no HOLD false closure / no local-PASS promotion"),
        "AC-E12-R076": lambda: (all(it.get("quote") and it.get("clause_refs") and it.get("trace") and it.get("promotion_state") == "CANDIDATE_ONLY" for it in items), "growth metrics bound to source/gate lineage, not count-only qualification"),
        "AC-E12-R077": lambda: (five_map.get("no_new_general_agent_platform") is True and set(five_map["five_asset_domains"]) == {"Knowledge", "Algorithm", "Function", "Code", "Data"}, "five-domain map; no generic platform"),
        "AC-SUNF-R018": lambda: (all_locators_ok() and mutation["all_killed"], "representation != fact; negative quote mutations"),
        "AC-SUNF-R020": lambda: (authority_ok() and all(it["authority_granted"] is False for it in items), "capability != permission"),
        "AC-SUNF-R021": lambda: (all(enforce_promotion_separation(probe(it))["ok"] for it in items) and manifest["owner_acceptance"] == OWNER_ACCEPTANCE, "qualification != authorization"),
        "AC-SUNF-R028": lambda: (all(len(it["consumer_input_projection"]["evidence_context"]["independent_sources"]) >= 1 and it["consumer_input_projection"]["evidence_context"]["counterevidence_checked"] is True for it in items), "consistency != truth; evidence axes"),
        "AC-SUNF-R032": lambda: (all_items_final_pass() and manifest["declared_claim_ceiling"] == "DESIGN_ONLY" and manifest["owner_acceptance"] == OWNER_ACCEPTANCE, "task success != qualified capability"),
        "AC-SUNF-R034": lambda: review_ok(),
        "AC-SUNF-R035": lambda: (len({load_json(SUPPLY / "gate-results" / f"{it['candidate_id']}.json")["criteria_sha256"] for it in items}) == 1, "frozen oracle criteria hash on all gate receipts"),
        "AC-SUNF-R039": lambda: (append_only_ok(), "monotonic revision + parent digest consumer positive/negative"),
        "AC-SUNF-R040": lambda: (research_only_ok() and manifest["declared_claim_ceiling"] == "DESIGN_ONLY", "research candidates not facts"),
        "AC-SUNF-R054": lambda: (authority_ok() and consumer_registry["role"] == "temporary_local_scaffold_only_not_second_runtime_or_registry", "no second grant/lease/ledger/writer/runtime"),
        "AC-SUNF-R066": lambda: (all(it["authority_granted"] is False and it["release_eligible"] is False for it in items), "no legacy override / runtime effect / parallel authority"),
        "AC-SUNF-R069": lambda: (federation_ok() and all(it["authority_granted"] is False for it in items), "eligibility does not create grant"),
        "AC-SUNF-R087": lambda: (stale_source_ok() and preflight["all_files_verified"], "source digest/stale receipt rejection"),
        "AC-SUNF-R088": source_manifest_ok,
    }

    results = []
    for r in rows:
        cid = r["clause_id"]
        row = dict(r)
        if cid not in applicable_ids:
            row.update({
                "final_track2_result": "NOT_IN_TRACK2_SCOPE",
                "final_test_id": "",
                "final_test_method": "scope_exclusion_preserved",
                "final_evidence": r.get("reason", ""),
                "final_failure_reason": "",
            })
        else:
            if cid not in checks:
                status, detail = "NOT_RUN", "no executable track2 check mapped"
            else:
                try:
                    out = checks[cid]()
                    if isinstance(out, tuple) and len(out) == 2 and isinstance(out[0], bool):
                        status, detail = ("PASS" if out[0] else "FAIL"), out[1]
                    elif isinstance(out, tuple) and len(out) == 2 and out[0] is None:
                        status, detail = "NOT_RUN", out[1]
                    else:
                        status, detail = ("PASS" if out else "FAIL"), ""
                except Exception as exc:
                    status, detail = "FAIL", f"{type(exc).__name__}: {exc}"
            row.update({
                "final_track2_result": status,
                "final_test_id": test_id_by_ac.get(cid, ""),
                "final_test_method": "TRACK2_SCOPED_LOCAL_TEST",
                "final_evidence": json.dumps(detail, ensure_ascii=False, sort_keys=True) if not isinstance(detail, str) else detail,
                "final_failure_reason": "" if status == "PASS" else str(detail),
            })
        results.append(row)

    # Write final status and traceability TSV.
    base_fields = list(rows[0].keys())
    final_fields = base_fields + ["final_track2_result", "final_test_id", "final_test_method", "final_evidence", "final_failure_reason"]
    status_path = ACCEPTANCE / "AC-166-FINAL-STATUS.tsv"
    with status_path.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=final_fields, delimiter="\t")
        w.writeheader()
        w.writerows(results)
    trace_path = ACCEPTANCE / "AC-166-FINAL-TRACEABILITY.tsv"
    with trace_path.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["clause_id", "requirement_id", "domain", "priority", "phase", "status_at_freeze", "track2_applicability", "test_id", "test_method", "final_result", "oracle", "rollback", "evidence", "failure_reason"])
        rb = {r["clause_id"]: r for r in rollback_rows}
        for row in results:
            req = req_meta.get(row["requirement_id"], {})
            cc = ac_meta.get(row["clause_id"], {})
            rb_row = rb.get(row["clause_id"], {})
            w.writerow([
                row["clause_id"], row.get("requirement_id", ""), cc.get("domain", ""), row.get("priority", ""),
                row.get("phase", ""), row.get("status_at_freeze", ""), row.get("proposed_track2_applicability", ""),
                row.get("final_test_id", ""), row.get("final_test_method", ""), row.get("final_track2_result", ""),
                rb_row.get("oracle", "not_applicable_scope_excluded"), rb_row.get("rollback", "not_applicable_scope_excluded"),
                row.get("final_evidence", ""), row.get("final_failure_reason", ""),
            ])
    counts = {}
    for row in results:
        counts[row["final_track2_result"]] = counts.get(row["final_track2_result"], 0) + 1
    app_results = [r for r in results if r["clause_id"] in applicable_ids]
    summary = {
        "schema_version": 1,
        "kind": "E12_TRACK2_AC166_FINAL_SUMMARY",
        "generated_at_utc": utc_now(),
        "generated_at_local": local_now(),
        "claim_ceiling": CLAIM_CEILING,
        "baseline_total": len(results),
        "baseline_status_at_freeze_preserved": "166 NOT_RUN in original AMBP reconciliation",
        "frozen_track2_applicable_denominator": len(applicable_ids),
        "not_in_track2_scope": len(results) - len(applicable_ids),
        "track2_scoped_result_counts": counts,
        "track2_applicable_pass": sum(1 for r in app_results if r["final_track2_result"] == "PASS"),
        "track2_applicable_fail": sum(1 for r in app_results if r["final_track2_result"] == "FAIL"),
        "track2_applicable_not_run": sum(1 for r in app_results if r["final_track2_result"] == "NOT_RUN"),
        "acceptance_complete_on_frozen_track2_denominator": all(r["final_track2_result"] == "PASS" for r in app_results),
        "full_ambp_product_acceptance_claimed": False,
        "unit_tests_ok": unit_tests_ok,
        "notes": [
            "Track2-scoped executable checks are local deterministic checks, not product qualification.",
            "All 166 AMBP baseline acceptance cases remain NOT_RUN in the original reaudit ledger; original fixtures and case IDs are preserved.",
            "Any applicable NOT_RUN or FAIL prevents claiming acceptance complete on the Track2 denominator.",
        ],
        "files": {
            "status_tsv": {"path": "acceptance/AC-166-FINAL-STATUS.tsv", "sha256": sha256_file(status_path)},
            "traceability_tsv": {"path": "acceptance/AC-166-FINAL-TRACEABILITY.tsv", "sha256": sha256_file(trace_path)},
            "denominator_freeze": {"path": "acceptance/APPLICABLE-DENOMINATOR-FREEZE.json", "sha256": sha256_file(ACCEPTANCE / "APPLICABLE-DENOMINATOR-FREEZE.json")},
        },
    }
    write_json(ACCEPTANCE / "AC-166-FINAL-SUMMARY.json", summary)
    print(json.dumps({
        "ok": summary["acceptance_complete_on_frozen_track2_denominator"],
        "applicable": len(applicable_ids),
        "pass": summary["track2_applicable_pass"],
        "fail": summary["track2_applicable_fail"],
        "not_run": summary["track2_applicable_not_run"],
        "not_in_scope": summary["not_in_track2_scope"],
        "counts": counts,
        "summary_sha256": sha256_file(ACCEPTANCE / "AC-166-FINAL-SUMMARY.json"),
    }, ensure_ascii=False, indent=2))
    return 0 if summary["acceptance_complete_on_frozen_track2_denominator"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
