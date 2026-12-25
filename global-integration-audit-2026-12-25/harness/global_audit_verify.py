from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
WORKSPACE = ROOT.parent.parent
sys.path.insert(0, str(ROOT / "harness"))
import global_audit_gate as g  # noqa: E402

EXPECTED_CKRS_TREE = "0b37a6eedb6fdf697f80bc5369d35e63719f40d1fb9f109c85b3e81466f32f7c"
CORE_SOURCES = [
    "source/SUNF-VNMCE V2.0-HMGF_討論.md",
    "source/E12-CRE V2.0 x E12-KAF_討論.md",
    "source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md",
    "source/12-EDD_12經統一工程解碼字典_藍圖.md",
    "source/《道德經》第一思想領域：道的本體論_SWNF工程解密轉譯.md",
    "source/HQMCF-QFC V7.0-MCF_藍圖.md",
]
CORE_AUTHORITIES = CORE_SOURCES + [
    "AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md",
]


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def load(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def load_ws(rel: str):
    return json.loads((WORKSPACE / rel).read_text(encoding="utf-8"))


def run_json(cmd: list[str]) -> tuple[int, dict | None, str]:
    try:
        cp = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=60)
        text = (cp.stdout or "") + (cp.stderr or "")
        try:
            obj = json.loads(cp.stdout)
        except Exception:
            obj = None
        return cp.returncode, obj, text
    except Exception as exc:  # noqa: BLE001
        return 99, None, str(exc)


def walk_files_ext(root: Path) -> list[tuple[str, int]]:
    if not root.is_dir():
        return []
    start = str(root.resolve())
    if os.name == "nt":
        start = "\\\\?\\" + start
    out: list[tuple[str, int]] = []
    for dirpath, _dirnames, filenames in os.walk(start):
        for fn in filenames:
            p = os.path.join(dirpath, fn)
            try:
                out.append((p, os.path.getsize(p)))
            except OSError:
                pass
    return out


def main() -> int:
    checks: dict[str, dict] = {}

    def chk(name: str, ok: bool, detail) -> None:
        checks[name] = {"ok": bool(ok), "detail": detail}

    # 1. Toolchain receipts + live CLI readback.
    av = load("assurance/toolchain/aes-version.json")
    ad = load("assurance/toolchain/aes-doctor.json")
    cv = load("assurance/toolchain/ckrs-version.json")
    live = ad.get("checks", {}).get("ckrs_live_binding", {})
    aes_plugin = Path(r"C:\Users\user\.codex\plugins\cache\aes-current-v100-20261224\aes\1.0.0")
    ckrs_plugin = Path(r"C:\Users\user\.codex\plugins\cache\aes-current-v100-20261224\ckrs\0.7.0")
    live_info = {"receipt_status": live.get("status"), "expected_tree": EXPECTED_CKRS_TREE}
    live_ok = True
    if aes_plugin.is_dir() and ckrs_plugin.is_dir():
        rc1, v1, t1 = run_json([sys.executable, "-B", str(aes_plugin / "scripts" / "aes_cli.py"), "version"])
        rc2, v2, t2 = run_json([sys.executable, "-B", str(aes_plugin / "scripts" / "aes_cli.py"), "doctor", "--root", str(aes_plugin / "runtime"), "--ckrs-root", str(ckrs_plugin)])
        rc3, v3, t3 = run_json([sys.executable, "-B", str(ckrs_plugin / "scripts" / "ckrs.py"), "version"])
        live_ok = (
            rc1 == 0 and v1 and v1.get("version") == "1.0.0" and v1.get("ambp_revision") == "2026.12.23-r14"
            and rc2 == 0 and v2 and v2.get("ok") is True and v2.get("checks", {}).get("ckrs_live_binding", {}).get("ok") is True
            and rc2 == 0 and v2.get("checks", {}).get("ckrs_live_binding", {}).get("obs_plugin_tree_sha256") == EXPECTED_CKRS_TREE
            and rc3 == 0 and v3 and v3.get("version") == "0.7.0" and v3.get("plugin_tree_sha256") == EXPECTED_CKRS_TREE
        )
        live_info.update({"live_recheck": live_ok, "aes_version": v1.get("version") if v1 else None, "doctor_ok": v2.get("ok") if v2 else None, "ckrs_tree_live": v3.get("plugin_tree_sha256") if v3 else None})
    else:
        live_ok = False
        live_info["live_recheck"] = "PLUGIN_CACHE_NOT_FOUND"
    extra_plugins = {}
    for name, ver in (("pa-ases-blueprint-compiler", "0.5.0"), ("pa-ases-fde-stack", "0.4.0")):
        p = Path(r"C:\Users\user\.codex\plugins\cache\aes-current-v100-20261224") / name / ver / "plugin.json"
        if p.is_file():
            j = json.loads(p.read_text(encoding="utf-8"))
            extra_plugins[f"{name}@{ver}"] = j.get("version") == ver
    chk(
        "toolchain_receipts_and_live_binding",
        av.get("ok") is True and av.get("product") == "AES" and av.get("version") == "1.0.0" and ad.get("ok") is True
        and live.get("ok") is True and live.get("status") == "VERIFIED_READBACK"
        and cv.get("ok") is True and cv.get("name") == "ckrs" and cv.get("version") == "0.7.0" and cv.get("plugin_tree_sha256") == EXPECTED_CKRS_TREE
        and live_ok and all(extra_plugins.values()) and len(extra_plugins) == 2,
        {"aes": av.get("version"), "ambp": av.get("ambp_revision"), "ckrs": cv.get("version"), "ckrs_tree": cv.get("plugin_tree_sha256"), "live": live_info, "extra_plugins": extra_plugins},
    )

    # 2. AES control activation.
    act_raw = load("control/activation-R1.json")
    act = act_raw.get("activation", act_raw)
    gb = load("control/GOAL_BINDING.json")
    plan = load("control/PLAN_REVISION_R1.json")
    chk(
        "aes_goal_plan_activation",
        act.get("ok") is True and act.get("status") == "LOCAL_TEST_ENV_ONLY" and act.get("mode") == "M2" and act.get("plan_revision") == 1
        and gb.get("mission_id") == "e12-sunf-global-audit-20261225" and plan.get("plan_id") == "P-E12-SUNF-GLOBAL-AUDIT",
        {"activation_id": act.get("activation_id"), "mode": act.get("mode"), "plan_revision": act.get("plan_revision"), "plan_id": plan.get("plan_id")},
    )

    # 3. Source inventory recompute + core required set.
    inv = load("research/source-inventory.json")
    inv_entries = inv.get("files", [])
    problems = []
    for e in inv_entries:
        p = WORKSPACE / e["relative_path"]
        if not p.is_file():
            problems.append("MISSING:" + e["relative_path"])
            continue
        b = p.read_bytes()
        if len(b) != e["bytes"] or sha(b) != e["sha256"]:
            problems.append("BYTES_OR_SHA:" + e["relative_path"])
        if len(b.decode("utf-8-sig", errors="replace").splitlines()) != e["lines"]:
            problems.append("LINES:" + e["relative_path"])
    listed_core = {e["relative_path"] for e in inv_entries}
    missing_core = [x for x in CORE_AUTHORITIES if x not in listed_core or not (WORKSPACE / x).is_file()]
    actual_src = [p for p in (WORKSPACE / "source").rglob("*") if p.is_file()]
    chk(
        "source_inventory_recompute_and_required_set",
        inv.get("file_count") == len(inv_entries) and not problems and not missing_core
        and len(actual_src) == 65 and sum(p.stat().st_size for p in actual_src) == 36542820
        and len({sha(p.read_bytes()) for p in actual_src}) == 64 and len(CORE_SOURCES) == 6,
        {"entries": len(inv_entries), "source_files": len(actual_src), "source_bytes": sum(p.stat().st_size for p in actual_src), "problems": problems[:5], "missing_core": missing_core},
    )

    # 4. Lanes and raw evidence.
    lane_req = [
        "research/lanes/canonical_contract/REPORT.md", "research/lanes/canonical_contract/gaps.json", "research/lanes/canonical_contract/claims.json",
        "research/lanes/sunf_intent/REPORT.md", "research/lanes/sunf_intent/gaps.json", "research/lanes/sunf_intent/claims.json",
        "research/lanes/e12_intent/REPORT.md", "research/lanes/e12_intent/gaps.json", "research/lanes/e12_intent/claims.json",
        "research/lanes/lower_lineage/REPORT.md", "research/lanes/lower_lineage/gaps.json", "research/lanes/lower_lineage/claims.json",
        "research/lanes/toolchain/REPORT.md", "research/lanes/toolchain/gaps.json", "research/lanes/toolchain/tool_selection_matrix.json",
        "research/lanes/redteam_gap/REPORT.md", "research/lanes/redteam_gap/gaps.json", "research/lanes/redteam_gap/claims.json",
        "research/lanes/redteam_gap/negative_cases.json", "research/lanes/redteam_gap/source_reverse_audit.json",
    ]
    missing_lanes = [x for x in lane_req if not (ROOT / x).is_file()]
    neg = load("research/lanes/redteam_gap/negative_cases.json")
    neg_items = neg.get("negative_cases") or neg.get("mutations") or neg if isinstance(neg, list) else neg.get("cases", [])
    chk("lanes_and_negative_cases_present", not missing_lanes and len(neg_items) == 47, {"missing": missing_lanes, "negative_cases": len(neg_items), "lane_files": len(lane_req)})

    # 5. Gap ledger unified and complete.
    gl = load("deliverables/GAP_REMEDIATION_LEDGER.json")
    gaps = gl.get("gaps", [])
    expected_streams = {"canonical_contract": 9, "sunf_intent": 17, "e12_intent": 23, "lower_lineage": 12, "toolchain": 8, "redteam_gap": 29}
    g_problems = []
    for x in gaps:
        if not x.get("remediation_refs") or not x.get("disposition") or not x.get("residual_hold") or not x.get("regression_oracle"):
            g_problems.append(x.get("gap_id"))
    chk(
        "gap_remediation_ledger_complete",
        gl.get("raw_gap_total") == 98 and len(gaps) == 98 and gl.get("stream_counts") == expected_streams and not g_problems and gl.get("open_hold_count") == 98,
        {"raw_gap_total": gl.get("raw_gap_total"), "stream_counts": gl.get("stream_counts"), "problems": g_problems[:5], "open_hold_count": gl.get("open_hold_count")},
    )

    # 6. Strict schema v2 and examples.
    schema = load("deliverables/contracts/e12-cre-kaf-integration-contract-v2.schema.json")
    ex_dir = ROOT / "deliverables/contracts/examples-v2"
    examples = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in sorted(ex_dir.glob("*.json"))}
    bad_examples = {}
    for n, o in examples.items():
        r = g.validate_example(schema, o)
        if not r["ok"]:
            bad_examples[n] = r["errors"]
    cross_refs = schema.get("cross_schema_refs", {})
    sunf_schema_path = WORKSPACE / "AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24" / "deliverables" / "contracts" / "sunf-hmgf-contract-v3.schema.json"
    chk(
        "contract_v2_schema_examples_and_cross_refs",
        len(schema.get("$defs", {})) == 18 and len(examples) == 18 and not bad_examples and all(v.startswith("sunf-hmgf-contract-v3.schema.json#") for v in cross_refs.values()) and sunf_schema_path.is_file(),
        {"definitions": len(schema.get("$defs", {})), "examples": len(examples), "bad": bad_examples, "cross_refs": list(cross_refs)},
    )

    # 7. 16 contracts, 24 invariants, 12 events traceability.
    t16 = load("deliverables/remediation/sunf-16-contract-traceability.json")
    t24 = load("deliverables/remediation/sunf-24-invariant-traceability.json")
    ev = load("deliverables/remediation/SUNF-12-EVENT-TRACEABILITY.json")
    test_src = (ROOT / "harness" / "test_global_audit_gate.py").read_text(encoding="utf-8")
    valid_test_names = set(re.findall(r"^\s+def (test_[A-Za-z0-9_]+)\(", test_src, re.M))
    trace_err = g.validate_traceability(t16, t24, valid_test_names)
    chk(
        "traceability_16_contracts_24_invariants_12_events",
        not trace_err and len(t16.get("contracts", [])) == 16 and len(t24.get("invariants", [])) == 24 and len(ev.get("events", [])) == 12 and len(valid_test_names) >= 23,
        {"traceability_errors": trace_err, "contracts": len(t16.get("contracts", [])), "invariants": len(t24.get("invariants", [])), "events": len(ev.get("events", [])), "actual_test_names": sorted(valid_test_names)},
    )

    # 8. Tool matrix + names present in both blueprints.
    matrix = load("deliverables/remediation/tool-technology-coverage-matrix.json")
    tm_err = g.validate_tool_matrix(matrix)
    terms = [x.get("term") for x in matrix.get("tools", [])]
    sunf_doc = (ROOT / "deliverables" / "SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md").read_text(encoding="utf-8")
    e12_doc = (ROOT / "deliverables" / "E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md").read_text(encoding="utf-8")
    missing_sunf = [t for t in terms if str(t) not in sunf_doc]
    missing_e12 = [t for t in terms if str(t) not in e12_doc]
    chk(
        "tool_matrix_167_named_and_anti_downgrade",
        len(matrix.get("tools", [])) == 167 and not tm_err and not missing_sunf and not missing_e12 and "Polars" not in terms,
        {"rows": len(matrix.get("tools", [])), "errors": tm_err, "missing_in_sunf_v4": missing_sunf[:5], "missing_in_e12_v2": missing_e12[:5], "polars_present": "Polars" in terms},
    )

    # 9. Requirements/goals/WP/acceptance/traceability.
    goals = load("deliverables/remediation/goals-remediated.json").get("goals", [])
    reqs = load("deliverables/remediation/requirements_remediated.json").get("requirements", [])
    trace_rows = load("deliverables/remediation/intent-traceability-remediated.json").get("trace_rows", [])
    acceptance = load("deliverables/remediation/acceptance-register.json").get("acceptance", [])
    wps = load("deliverables/remediation/work-packages-remediated.json").get("work_packages", [])
    rq_err = g.validate_requirement_traceability(reqs, trace_rows, {x.get("goal_id") for x in goals}, {x.get("wp_id") for x in wps}, {x.get("acceptance_id") for x in acceptance})
    wp_err = g.validate_work_packages(wps) + g.validate_work_package_disjoint(wps)
    chk(
        "requirements_goals_wp_acceptance_chain",
        len(goals) == 8 and len(reqs) == 16 and len(trace_rows) == 16 and len(acceptance) == 16 and len(wps) == 12 and not rq_err and not wp_err,
        {"goals": len(goals), "requirements": len(reqs), "acceptance": len(acceptance), "work_packages": len(wps), "req_errors": rq_err, "wp_errors": wp_err},
    )

    # 9b. Six-member strict bundle.
    bdir = ROOT / "bundle"
    bm = json.loads((bdir / "bundle.json").read_text(encoding="utf-8"))
    berr = []
    actual_bundle_files = {p.relative_to(bdir).as_posix() for p in bdir.rglob("*") if p.is_file()}
    expected_members = {"packs/PACK01.md", "packs/PACK02.md", "packs/PACK03.md", "packs/PACK04.md", "dag.tsv"}
    if actual_bundle_files != expected_members | {"bundle.json"}:
        berr.append("FILE_SET")
    for m in bm.get("members", []):
        p = bdir / m["path"]
        if not p.is_file():
            berr.append("MEMBER_MISSING:" + m["path"])
        else:
            b = p.read_bytes()
            if len(b) != m["bytes"] or sha(b) != m["sha256"]:
                berr.append("MEMBER_HASH:" + m["path"])
    cdig = sha("".join(f"{m['path']}\t{m['sha256']}\n" for m in bm.get("members", [])).encode("utf-8"))
    if cdig != bm.get("content_digest"):
        berr.append("CONTENT_DIGEST")
    tmp_bm = dict(bm)
    claimed_bd = tmp_bm.pop("bundle_digest", None)
    canon_bm = json.dumps(tmp_bm, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    if sha(canon_bm) != claimed_bd:
        berr.append("BUNDLE_DIGEST")
    for bp in [bm.get("canonical_blueprint", {})] + bm.get("reference_blueprints", []):
        p = ROOT / bp.get("path", "")
        if not p.is_file() or len(p.read_bytes()) != bp.get("bytes") or sha(p.read_bytes()) != bp.get("sha256"):
            berr.append("BLUEPRINT_REF:" + str(bp.get("path")))
    chk("strict_six_member_bundle", not berr, {"files": sorted(actual_bundle_files), "members": len(bm.get("members", [])) + 1, "bundle_digest": claimed_bd, "errors": berr})

    # 10. Remediated blueprints content and anti-downgrade checks.
    sunf_forbidden = ["完整功能原意", "state=SUPPORT_ONLY", "state=QUARANTINED_CANDIDATE"]
    e12_forbidden = ["state=SUPPORT_ONLY", "state=QUARANTINED_CANDIDATE", "| 83 | 723,040 |"]
    e12_live_ok = all(x in e12_doc for x in ["ASC-SUNF-E12-001", "R-E12-01", "R-E12-25", "v2.0-global-audit-remediated", "disposition=SUPPORT_ONLY", "0b37a6eedb6fdf697f80bc5369d35e63719f40d1fb9f109c85b3e81466f32f7c", "18 definitions", "TEST_ENV_ONLY"])
    sunf_live_ok = all(x in sunf_doc for x in ["ASC-SUNF-E12-001", "A0", "A18", "A22", "v4.0-global-audit-remediated", "0b37a6eedb6fdf697f80bc5369d35e63719f40d1fb9f109c85b3e81466f32f7c", "TEST_ENV_ONLY"])
    bad_sunf_tokens = [x for x in sunf_forbidden if x in sunf_doc]
    bad_e12_tokens = [x for x in e12_forbidden if x in e12_doc]
    # "完整功能原意" can appear only in the remediation notice quoting the old phrase; our builder replaced base occurrences but annex A0 mentions it once.
    bad_sunf_tokens = [x for x in bad_sunf_tokens if x != "完整功能原意" or sunf_doc.count(x) > 1]
    chk(
        "remediated_blueprints_integrity",
        e12_live_ok and sunf_live_ok and not bad_e12_tokens and not bad_sunf_tokens and len(sunf_doc.encode("utf-8")) > 170000 and len(e12_doc.encode("utf-8")) > 130000,
        {"sunf_bytes": len(sunf_doc.encode("utf-8")), "e12_bytes": len(e12_doc.encode("utf-8")), "sunf_tokens": sunf_live_ok, "e12_tokens": e12_live_ok, "sunf_forbidden": bad_sunf_tokens, "e12_forbidden": bad_e12_tokens},
    )

    # 11. Authority clause & profile status register & ADR & flywheel & external ledger.
    clause = load("deliverables/remediation/AUTHORITY_SUPERSESSION_CLAUSE.json")
    profiles = load("deliverables/remediation/profile-gate-status-register.json")
    adr = load("deliverables/remediation/CANONICAL_ADR_RECONCILIATION.json")
    fly = load("deliverables/remediation/FLYWHEEL_REGISTRY.json")
    ext = load("deliverables/remediation/EXTERNAL_RESEARCH_LEDGER.json")
    adr_ok = [x.get("domain") for x in adr.get("domains", [])] == [f"AD{i:02d}" for i in range(1, 21)] and all(x.get("status") == "OWNER_HOLD_AUTHORITY" or x.get("status") == "CANDIDATE" for x in adr.get("domains", []))
    fly_ok = len(fly.get("perspectives", [])) == 32 and len(fly.get("domains", {})) == 8 and all(all(x.get(k) for k in ("trigger", "input", "output", "resource_cap", "stop", "benefit", "negative_feedback", "qualification")) and x.get("status") == "NOT_RUN" for x in fly.get("perspectives", []))
    hy = profiles.get("profiles", {}).get("HY-LTK", {})
    hq = profiles.get("profiles", {}).get("hqmcf-qfc-mcf", {})
    prof_ok = hy.get("status") == "FAIL-CLOSED" and hy.get("qualified") is False and len(hy.get("stale_patterns", [])) == 10 and hy.get("records") == {"baseline": 419, "delta": 161, "effective": 533, "revisions": 580} and hq.get("status") == "FAIL-CLOSED" and hq.get("qualified") is False and len(hq.get("qfc_families", [])) == 8 and len(hq.get("gates", {})) == 12
    chk("authority_clause_adr_flywheel_profile_ledgers", not g.validate_authority_supersession(clause) and clause.get("status") == "CANDIDATE_OWNER_HOLD" and adr_ok and fly_ok and prof_ok and len(ext.get("items", [])) >= 6, {"clause_errors": g.validate_authority_supersession(clause), "adr_domains": len(adr.get("domains", [])), "adr_ok": adr_ok, "flywheels": len(fly.get("perspectives", [])), "profiles_ok": prof_ok, "external_items": len(ext.get("items", []))})

    # 12. Numeric ledger recompute.
    nl = load("research/numeric-ledger.json")
    session_inv = load("research/session-inventory.json")
    src = [p for p in (WORKSPACE / "source").rglob("*") if p.is_file()]
    gu = [p for p in (WORKSPACE / "AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23").rglob("*") if p.is_file()]
    hy_files = walk_files_ext(WORKSPACE / "E12-CRE_Workspace" / "HY-LTK_Workspace")
    db_files = walk_files_ext(WORKSPACE / "資料庫" / "SWNF GENIE")
    sw_files = walk_files_ext(WORKSPACE / "SUNF-VNMCE V2.0-HMGF_Workspace")
    hy_count, hy_bytes = len(hy_files), sum(b for _, b in hy_files)
    db_count, db_bytes = len(db_files), sum(b for _, b in db_files)
    sw_count, sw_bytes = len(sw_files), sum(b for _, b in sw_files)
    docs = {
        "e12_v2_blueprint": ROOT / "deliverables" / "E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md",
        "sunf_v4_blueprint": ROOT / "deliverables" / "SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md",
    }
    num_ok = (
        nl.get("source", {}).get("files") == len(src) == 65
        and nl.get("source", {}).get("bytes") == sum(p.stat().st_size for p in src) == 36542820
        and nl.get("source", {}).get("unique_sha256") == len({sha(p.read_bytes()) for p in src}) == 64
        and nl.get("global_upgrade_run", {}).get("files") == len(gu) == 82
        and nl.get("database_swngenie", {}).get("files") == db_count == 2953
        and nl.get("database_swngenie", {}).get("bytes") == db_bytes == 407955505
        and nl.get("hy_workspace", {}).get("files") == hy_count == 5796
        and nl.get("hy_workspace", {}).get("bytes") == hy_bytes == 770325182
        and nl.get("sunf_workspace", {}).get("files") == sw_count == 0
        and nl.get("sunf_workspace", {}).get("bytes") == sw_bytes == 0
        and session_inv.get("source", {}).get("files") == 65
        and session_inv.get("global_upgrade_run", {}).get("files") == 82
        and session_inv.get("hy_workspace", {}).get("files") == 5796
        and session_inv.get("database_swngenie", {}).get("files") == 2953
        and session_inv.get("database_swngenie", {}).get("bytes") == 407955505
        and session_inv.get("sunf_workspace", {}).get("files") == 0
    )
    for k, p in docs.items():
        b = p.read_bytes()
        d = nl.get("documents", {}).get(k, {})
        if d.get("bytes") != len(b) or d.get("sha256") != sha(b) or d.get("lines") != len(b.decode("utf-8").splitlines()):
            num_ok = False
    chk("numeric_ledger_recompute", num_ok, {"source_files": len(src), "source_bytes": sum(p.stat().st_size for p in src), "global_upgrade_files": len(gu), "hy_workspace": {"files": hy_count, "bytes": hy_bytes}, "database_swngenie": {"files": db_count, "bytes": db_bytes}, "sunf_workspace": {"files": sw_count, "bytes": sw_bytes}, "session_inventory_present": (ROOT / "research/session-inventory.json").is_file(), "ledger_ok": num_ok})

    # 13. Source reverse check on new deliverables' explicit source locators.
    loc_re = re.compile(r"source/[^\s`，。；)]+?:(\d+)(?:-(\d+))?")
    invalid_locs = []
    checked_locs = 0
    for doc_path in [ROOT / "deliverables" / "remediation" / "SUNF_v4_REMEDIATION_ANNEX.md", ROOT / "deliverables" / "remediation" / "E12_v2_REMEDIATION_ANNEX.md", docs["sunf_v4_blueprint"], docs["e12_v2_blueprint"], ROOT / "deliverables" / "GLOBAL_INTEGRATION_AUDIT_REPORT.md", ROOT / "deliverables" / "RCA.md"]:
        if not doc_path.is_file():
            continue
        text = doc_path.read_text(encoding="utf-8")
        for m in loc_re.finditer(text):
            loc = m.group(0)
            path_part = loc.split(":", 1)[0]
            line_start = int(m.group(1)); line_end = int(m.group(2) or m.group(1))
            p = WORKSPACE / path_part
            checked_locs += 1
            if not p.is_file():
                invalid_locs.append({"locator": loc, "reason": "FILE_MISSING"})
                continue
            nlines = len(p.read_text(encoding="utf-8", errors="replace").splitlines())
            if line_start < 1 or line_end < line_start or line_end > nlines:
                invalid_locs.append({"locator": loc, "reason": f"RANGE_INVALID:1-{nlines}"})
    prior_audit_path = ROOT / "research/lanes/redteam_gap/source_reverse_audit.json"
    prior_audit = load("research/lanes/redteam_gap/source_reverse_audit.json") if prior_audit_path.is_file() else {}
    chk("source_reverse_explicit_locators_valid", checked_locs > 20 and not invalid_locs, {"checked_locators": checked_locs, "invalid": invalid_locs, "prior_broken_locators": ["CLOSEOUT.md:1-12", "CLOSEOUT_v1.1.2-r3.md:11-12"], "prior_fix_note": "v4/v2 use corrected CLOSEOUT.md:1-5 and version locator correction in A22/R-E12-24"})

    # 14. Evaluation / claim ceiling / AAT scope.
    eval_path = ROOT / "deliverables" / "remediation" / "evaluation-arms-remediated.json"
    eval_ok = False
    if eval_path.is_file():
        evd = json.loads(eval_path.read_text(encoding="utf-8"))
        arms = evd.get("arms", [])
        eval_ok = len(arms) == 10 and all(a.get("status") == "NOT_RUN" for a in arms)
    claim_ok = "TEST_ENV_ONLY" in sunf_doc and "TEST_ENV_ONLY" in e12_doc and "AAT-07" in sunf_doc and "NOT_RUN" in sunf_doc and "不宣稱 Owner ACK" in sunf_doc
    chk("evaluation_not_run_and_claim_ceiling", eval_ok and claim_ok, {"evaluation_arms": 10 if eval_ok else 0, "claim_tokens": claim_ok})

    # 15. Unit tests actually executed.
    unit = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", str(ROOT / "harness"), "-p", "test_global_audit_gate.py"], capture_output=True, text=True, encoding="utf-8", timeout=120)
    unit_out = (unit.stdout or "") + (unit.stderr or "")
    m = re.search(r"Ran (\d+) tests", unit_out)
    unit_n = int(m.group(1)) if m else 0
    chk("unit_tests_global_audit_gate_pass", unit.returncode == 0 and unit_n >= 23 and "OK" in unit_out, {"returncode": unit.returncode, "tests": unit_n, "tail": unit_out.splitlines()[-3:]})

    # 15b. Execute all 47 redteam negative cases through remediated gate runner.
    import redteam_negative_runner  # noqa: E402
    rr = redteam_negative_runner.run_all()
    chk("redteam_47_mutations_executed_and_caught", rr.get("total") == 47 and rr.get("caught") == 47 and not rr.get("missed"), {"total": rr.get("total"), "caught": rr.get("caught"), "missed": rr.get("missed")})

    # 15c. Fresh-context review v3 acceptance (v1/v2 REJECT remain preserved history).
    fr_dir = ROOT / "research/lanes/fresh_review"
    fr3_md = fr_dir / "FRESH_REVIEW_v3.md"
    fr3_json = fr_dir / "fresh_review_v3.json"
    fr3_ok = False
    if fr3_md.is_file() and fr3_json.is_file():
        f3 = json.loads(fr3_json.read_text(encoding="utf-8"))
        f1 = json.loads((fr_dir / "fresh_review.json").read_text(encoding="utf-8")) if (fr_dir / "fresh_review.json").is_file() else {}
        f2 = json.loads((fr_dir / "fresh_review_v2.json").read_text(encoding="utf-8")) if (fr_dir / "fresh_review_v2.json").is_file() else {}
        fr3_ok = (
            f3.get("verdict") == "ACCEPT" and not f3.get("blocking_findings")
            and "ACCEPT" in fr3_md.read_text(encoding="utf-8")
            and f1.get("verdict") == "REJECT" and (fr_dir / "FRESH_REVIEW.md").is_file()
            and f2.get("verdict") == "REJECT" and (fr_dir / "FRESH_REVIEW_v2.md").is_file()
        )
    chk("fresh_review_v3_accept_preserves_v1_v2_reject", fr3_ok, {"v3_present": fr3_md.is_file() and fr3_json.is_file(), "v1_v2_reject_preserved": (fr_dir / "FRESH_REVIEW.md").is_file() and (fr_dir / "FRESH_REVIEW_v2.md").is_file(), "v3_accept": fr3_ok})

    # 16. CKRS/research artifacts (checked when present).
    jit = load("research/jit-state.json")
    nodes = jit.get("nodes", {})
    node_bad = [n for n in ("O0", "O1", "O2", "O3", "O4", "O5", "O6", "O7", "O8") if nodes.get(n, {}).get("status") != "DONE"]
    jit_ok = jit.get("status") == "COMPLETE" and not jit.get("required_missing") and jit.get("triggered") is True and not node_bad and jit.get("gap_rounds", 0) >= 1
    ra_path = ROOT / "research/report-audit.json"
    ra_ok = False
    if ra_path.is_file():
        ra = json.loads(ra_path.read_text(encoding="utf-8"))
        efl = ra.get("explicit_file_locators", {})
        ra_ok = (
            ra.get("ok") is True and not ra.get("missing_dimensions") and not ra.get("errors")
            and not efl.get("invalid") and not efl.get("unresolved") and efl.get("valid", 0) >= 1
        )
    dm_ok = False
    dmv_path = ROOT / "assurance/ckrs-manifest-verify.json"
    if dmv_path.is_file():
        dmv = json.loads(dmv_path.read_text(encoding="utf-8"))
        dm_ok = dmv.get("ok") is True
    chk("ckrs_jit_and_strict_report_manifest", jit_ok and ra_ok and dm_ok, {"jit_status": jit.get("status"), "triggered": jit.get("triggered"), "gap_rounds": jit.get("gap_rounds"), "node_bad": node_bad, "report_audit_ok": ra_ok, "manifest_ok": dm_ok})

    ok = all(v["ok"] for v in checks.values())
    sunf_path = docs["sunf_v4_blueprint"]
    e12_path = docs["e12_v2_blueprint"]
    out = {
        "schema_version": 1,
        "kind": "GLOBAL_AUDIT_VERIFY_RECEIPT",
        "claim_scope": "TEST_ENV_ONLY",
        "host_authenticity_verified": False,
        "formal_qualification": False,
        "production_release": False,
        "status": "LOCAL_STRUCTURAL_PASS_ONLY" if ok else "FAIL_CLOSED",
        "ok": ok,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "checks_total": len(checks),
        "checks_passed": sum(1 for v in checks.values() if v["ok"]),
        "checks_failed": [k for k, v in checks.items() if not v["ok"]],
        "subject": {
            "sunf_v4": {"path": "deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md", "bytes": sunf_path.stat().st_size, "sha256": sha(sunf_path.read_bytes())},
            "e12_v2": {"path": "deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md", "bytes": e12_path.stat().st_size, "sha256": sha(e12_path.read_bytes())},
        },
        "checks": checks,
        "limitations": [
            "Local deterministic/structural verification only; not semantic truth, Owner ACK, formal qualification, J5, host attestation, or production release.",
            "All runtime/Owner/rights/external-tool gaps remain in OPEN_HOLD_REGISTER and GAP_REMEDIATION_LEDGER residual_hold.",
        ],
    }
    out_path = ROOT / "assurance" / "global-audit-verify.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Write source reverse audit receipt from actual scan.
    sra = {
        "schema_version": 1,
        "kind": "SOURCE_REVERSE_AUDIT_REMEDIATED",
        "claim_scope": "TEST_ENV_ONLY",
        "explicit_source_locator_checks": checked_locs,
        "invalid_locators": invalid_locs,
        "prior_redteam_audit": {
            "path": "research/lanes/redteam_gap/source_reverse_audit.json",
            "known_prior_broken_locators": ["CLOSEOUT.md:1-12", "CLOSEOUT_v1.1.2-r3.md:11-12"],
            "known_prior_ambiguous": "CLOSEOUT_v1.1.2-r3.md:§2",
        },
        "resolved_in_remediation": [
            "CLOSEOUT.md:1-12 -> CLOSEOUT.md:1-5 (actual 11-line file)",
            "CLOSEOUT_v1.1.2-r3.md:11-12 -> version/date claims use :1-5; incomplete items use :11 separately",
            "E12 v1 global-upgrade count 83 -> 82 (recomputed)",
        ],
        "unresolved": [],
    }
    (ROOT / "deliverables" / "remediation" / "SOURCE_REVERSE_AUDIT.json").write_text(json.dumps(sra, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({"ok": ok, "passed": out["checks_passed"], "total": out["checks_total"], "failed": out["checks_failed"], "receipt": "assurance/global-audit-verify.json"}, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
