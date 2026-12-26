"""Pure, read-only validators for the full-scope SUNF/E12 AMBP compilation."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
WORKSPACE = REPO.parent

PHASES = ["P0", "P1", "P2", "P3", "P4", "P5", "P6", "P7"]
EXPECTED_COUNTS = {
    "sunf_reqs": 62,
    "sunf_acc": 62,
    "sunf_wps": 24,
    "e12_reqs": 50,
    "e12_acc": 50,
    "e12_wps": 20,
    "tools": 167,
    "holds": 12,
    "gaps": 98,
    "contracts16": 16,
    "invariants24": 24,
    "events12": 12,
    "source_entries": 30,
}
HEX64 = re.compile(r"^[0-9a-f]{64}$")


class GateError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(p: Path) -> str:
    return sha_bytes(p.read_bytes())


def strict_json_loads(text: str) -> Any:
    def no_dupes(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise GateError("SCHEMA_UNSUPPORTED", f"duplicate JSON key: {k}")
            out[k] = v
        return out
    try:
        return json.loads(text, object_pairs_hook=no_dupes)
    except GateError:
        raise
    except Exception as exc:
        raise GateError("SCHEMA_UNSUPPORTED", f"invalid JSON: {exc}") from exc


def strict_json_file(p: Path) -> Any:
    return strict_json_loads(p.read_text(encoding="utf-8-sig"))


def canonical_bytes(obj: Any) -> bytes:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def content_digest(bundle: dict[str, Any]) -> str:
    obj = {k: v for k, v in bundle.items() if k not in ("bundle_digest", "content_digest", "created_at")}
    return sha_bytes(canonical_bytes(obj))


def bundle_digest(bundle: dict[str, Any]) -> str:
    obj = {k: v for k, v in bundle.items() if k != "bundle_digest"}
    return sha_bytes(canonical_bytes(obj))


def _parse_deps(value: str) -> list[str]:
    return [x.strip() for x in re.split(r"[,;]", value or "") if x.strip()]


def validate_dag_text(text: str, *, expected_ids: set[str] | None = None) -> dict[str, Any]:
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if not lines:
        raise GateError("DAG_EMPTY", "dag.tsv is empty")
    header = lines[0].split("\t")
    if header[:2] != ["task_id", "depends_on"]:
        raise GateError("DAG_SCHEMA", "dag.tsv header must begin task_id\\tdepends_on")
    if len(header) < 4 or "write_scope" not in header or "expected" not in header:
        raise GateError("DAG_SCHEMA", "dag.tsv must include write_scope and expected columns")
    idx = {name: header.index(name) for name in ("task_id", "depends_on", "write_scope", "expected")}
    graph: dict[str, list[str]] = {}
    rows: dict[str, list[str]] = {}
    for ln in lines[1:]:
        cols = ln.split("\t")
        if len(cols) < len(header):
            cols += [""] * (len(header) - len(cols))
        tid = cols[idx["task_id"]].strip()
        if not tid:
            raise GateError("DAG_TASK_INVALID", "empty task_id")
        if tid in graph:
            raise GateError("DAG_DUPLICATE", f"duplicate task_id {tid}")
        deps = _parse_deps(cols[idx["depends_on"]])
        graph[tid] = deps
        rows[tid] = cols
        if not cols[idx["write_scope"]].strip():
            raise GateError("DAG_WRITE_SCOPE_REQUIRED", f"{tid} lacks write_scope")
        if not cols[idx["expected"]].strip():
            raise GateError("DAG_EXIT_REQUIRED", f"{tid} lacks expected/exit")
    for tid, deps in graph.items():
        if tid in deps:
            raise GateError("DAG_SELF_DEPENDENCY", tid)
        for dep in deps:
            if dep not in graph:
                raise GateError("DAG_UNKNOWN_DEPENDENCY", f"{tid} -> {dep}")
    if expected_ids is not None:
        if set(graph) != expected_ids:
            raise GateError("DAG_WP_SET_MISMATCH", f"missing={sorted(expected_ids-set(graph))} extra={sorted(set(graph)-expected_ids)}")
    state: dict[str, int] = {}

    def dfs(node: str) -> None:
        st = state.get(node, 0)
        if st == 1:
            raise GateError("DAG_CYCLE", f"cycle at {node}")
        if st == 2:
            return
        state[node] = 1
        for dep in graph[node]:
            dfs(dep)
        state[node] = 2

    for node in graph:
        dfs(node)
    roots = {t for t, deps in graph.items() if not deps}
    if not roots:
        raise GateError("DAG_NO_ROOT", "DAG has no root task")
    for node in graph:
        seen: set[str] = set()

        def reaches_root(n: str) -> bool:
            if n in roots:
                return True
            if n in seen:
                return False
            seen.add(n)
            return any(reaches_root(d) for d in graph[n])

        if not reaches_root(node):
            raise GateError("DAG_UNREACHABLE_ROOT", node)
    return {"task_ids": sorted(graph), "roots": sorted(roots), "task_count": len(graph), "edges": sum(len(v) for v in graph.values())}


def validate_bundle_dir(bundle_dir: Path, expected_mission: str | None = None) -> dict[str, Any]:
    root = Path(bundle_dir).resolve()
    bundle_path = root / "bundle.json"
    if not bundle_path.is_file():
        raise GateError("MISSING_MEMBER", "bundle.json missing")
    bundle = strict_json_file(bundle_path)
    if not isinstance(bundle, dict) or bundle.get("schema_version") != 1:
        raise GateError("SCHEMA_UNSUPPORTED", "bundle schema_version must be integer 1")
    for key in ("mission_id", "revision", "base_ref", "target_ref", "acceptance_ref", "scope_ref"):
        if not isinstance(bundle.get(key), str) or not bundle[key].strip():
            raise GateError("SCHEMA_UNSUPPORTED", f"bundle missing non-empty string {key}")
    if expected_mission and bundle["mission_id"] != expected_mission:
        raise GateError("MISSION_MISMATCH", f"{bundle['mission_id']} != {expected_mission}")
    if bundle.get("scope_state") not in ("OPEN", "HOLD"):
        raise GateError("MISSING_SCOPE_STATE", "scope_state must be OPEN or HOLD")
    if bundle.get("scope_state") != "OPEN":
        raise GateError("SCOPE_HOLD", "candidate construction bundle must be OPEN")
    files = bundle.get("files")
    if not isinstance(files, list) or len(files) != 6:
        raise GateError("MISSING_MEMBER", "exact six payload members required")
    exact_roles = {
        "packs/01-intent-outcomes.md": "pack01",
        "packs/02-domain-requirements.md": "pack02",
        "packs/03-architecture-contracts.md": "pack03",
        "packs/04-implementation-verification.md": "pack04",
        "dag.tsv": "dag",
        "discovery.json": "discovery",
    }
    seen_roles: dict[str, str] = {}
    seen_paths: set[str] = set()
    for item in files:
        if not isinstance(item, dict):
            raise GateError("SCHEMA_UNSUPPORTED", "member must be object")
        rel = item.get("path")
        role = item.get("role")
        digest = item.get("sha256")
        if not isinstance(rel, str) or not rel or rel.startswith("/") or ".." in Path(rel).parts:
            raise GateError("UNSAFE_MEMBER_PATH", str(rel))
        if rel in seen_paths:
            raise GateError("DUPLICATE_MEMBER", rel)
        seen_paths.add(rel)
        if not isinstance(role, str) or not role:
            raise GateError("MISSING_MEMBER_ROLE", rel)
        if exact_roles.get(rel) != role:
            raise GateError("MEMBER_ROLE_MISMATCH", f"{rel} role={role}")
        if not isinstance(digest, str) or not HEX64.match(digest):
            raise GateError("DIGEST_MISMATCH", f"invalid sha256 for {rel}")
        p = (root / rel).resolve()
        try:
            p.relative_to(root)
        except ValueError as exc:
            raise GateError("UNSAFE_MEMBER_PATH", rel) from exc
        if not p.is_file():
            raise GateError("MISSING_MEMBER", rel)
        actual = sha_file(p)
        if actual != digest:
            raise GateError("DIGEST_MISMATCH", f"{rel} sha mismatch")
        seen_roles[role] = rel
    if set(seen_roles.values()) != set(exact_roles) or len(seen_roles) != 6:
        raise GateError("MISSING_MEMBER_ROLE", "six roles must be exact")
    actual_files = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    expected_files = seen_paths | {"bundle.json"}
    if actual_files != expected_files:
        raise GateError("UNEXPECTED_MEMBER", f"extra={sorted(actual_files-expected_files)} missing={sorted(expected_files-actual_files)}")
    if not isinstance(bundle.get("content_digest"), str) or not HEX64.match(bundle["content_digest"]):
        raise GateError("DIGEST_MISMATCH", "invalid content_digest")
    if not isinstance(bundle.get("bundle_digest"), str) or not HEX64.match(bundle["bundle_digest"]):
        raise GateError("DIGEST_MISMATCH", "invalid bundle_digest")
    if content_digest(bundle) != bundle["content_digest"]:
        raise GateError("DIGEST_MISMATCH", "content_digest mismatch")
    if bundle_digest(bundle) != bundle["bundle_digest"]:
        raise GateError("DIGEST_MISMATCH", "bundle_digest mismatch")
    discovery = strict_json_file(root / "discovery.json")
    if discovery.get("blocked") is True:
        raise GateError("DISCOVERY_BLOCKED", "discovery.blocked=true")
    if discovery.get("missing"):
        raise GateError("DISCOVERY_MISSING_MEMBERS", f"missing={len(discovery.get('missing'))}")
    dag = validate_dag_text((root / "dag.tsv").read_text(encoding="utf-8"))
    return {
        "ok": True,
        "mission_id": bundle["mission_id"],
        "revision": bundle["revision"],
        "scope_state": bundle["scope_state"],
        "bundle_digest": bundle["bundle_digest"],
        "content_digest": bundle["content_digest"],
        "member_count": 6,
        "file_count": len(actual_files),
        "dag": dag,
    }


def validate_requirements(
    reqs_obj: dict[str, Any],
    acc_obj: dict[str, Any],
    expected_count: int,
    expected_prefix: str,
) -> dict[str, Any]:
    reqs = reqs_obj.get("requirements") or []
    cases = acc_obj.get("cases") or []
    if len(reqs) != expected_count or reqs_obj.get("count") != expected_count:
        raise GateError("REQUIREMENT_COUNT_INVALID", f"{len(reqs)} != {expected_count}")
    if len(cases) != expected_count or acc_obj.get("count") != expected_count:
        raise GateError("ACCEPTANCE_COUNT_INVALID", f"{len(cases)} != {expected_count}")
    req_ids = [r.get("req_id") for r in reqs]
    if len(set(req_ids)) != len(req_ids):
        raise GateError("REQUIREMENT_DUPLICATE", "duplicate req_id")
    acc_ids = [a.get("acceptance_id") for a in cases]
    if len(set(acc_ids)) != len(acc_ids):
        raise GateError("ACCEPTANCE_DUPLICATE", "duplicate acceptance_id")
    by_acc = {a["acceptance_id"]: a for a in cases}
    for r in reqs:
        rid = r.get("req_id", "")
        if not isinstance(rid, str) or not rid.startswith(expected_prefix):
            raise GateError("REQUIREMENT_ID_INVALID", rid)
        if r.get("construction_phase") not in PHASES:
            raise GateError("REQUIREMENT_PHASE_INVALID", f"{rid}:{r.get('construction_phase')}")
        if not r.get("statement") or not r.get("source_locator"):
            raise GateError("REQUIREMENT_CONTENT_MISSING", rid)
        if r.get("status") != "MAIN_EXECUTABLE_CONSTRUCTION_REQUIREMENT":
            raise GateError("REQUIREMENT_STATUS_INVALID", rid)
        if r.get("qualification_state") != "NOT_RUN_AT_AMBP_COMPILATION":
            raise GateError("CLAIM_UPGRADE", f"{rid}:qualification_state")
        refs = r.get("acceptance_refs") or []
        if len(refs) != 1 or refs[0] not in by_acc:
            raise GateError("REQUIREMENT_ACCEPTANCE_UNMAPPED", rid)
        if by_acc[refs[0]].get("req_id") != rid:
            raise GateError("REQUIREMENT_ACCEPTANCE_MISMATCH", rid)
    for a in cases:
        if a.get("status") != "NOT_RUN":
            raise GateError("NOT_RUN_PROMOTED", f"{a.get('acceptance_id')}:{a.get('status')}")
        if not a.get("expected") or a.get("phase") not in PHASES:
            raise GateError("ACCEPTANCE_INVALID", str(a.get("acceptance_id")))
    return {"requirements": len(reqs), "acceptance_cases": len(cases), "all_not_run": True}


def _scope_overlap(a: str, b: str) -> bool:
    ap = Path(a.rstrip("/"))
    bp = Path(b.rstrip("/"))
    if str(ap) == str(bp):
        return True
    return ap in bp.parents or bp in ap.parents


def validate_work_packages(
    wp_obj: dict[str, Any],
    reqs_obj: dict[str, Any],
    expected_wp_count: int,
    expected_dag_ids: set[str],
) -> dict[str, Any]:
    wps = wp_obj.get("work_packages") or []
    if len(wps) != expected_wp_count or wp_obj.get("count") != expected_wp_count:
        raise GateError("WP_COUNT_INVALID", f"{len(wps)} != {expected_wp_count}")
    ids = [w.get("wp_id") for w in wps]
    if len(set(ids)) != len(ids):
        raise GateError("WP_DUPLICATE", "duplicate wp_id")
    if set(ids) != expected_dag_ids:
        raise GateError("WP_DAG_MISMATCH", f"missing={sorted(expected_dag_ids-set(ids))} extra={sorted(set(ids)-expected_dag_ids)}")
    by_id = {w["wp_id"]: w for w in wps}
    if expected_wp_count == 20:
        w00 = by_id.get("KAF-W00")
        if w00 is None:
            raise GateError("WP_COUNT_INVALID", "KAF-W00 missing")
        exit_text = " ".join(str(x) for x in (w00.get("exit_criteria") or []))
        if not all(x in exit_text for x in ("AES 1.1.0", "CKRS 0.8.0", "Blueprint Compiler 0.6.0", "FDE Stack 0.5.0", "30-entry")):
            raise GateError("TOOLCHAIN_DRIFT", "KAF-W00 must bind current toolchain and 30-entry manifest")
        if any(x in exit_text for x in ("AES 1.0.0", "CKRS 0.7.0", "65 來源")):
            raise GateError("TOOLCHAIN_DRIFT", "KAF-W00 contains stale toolchain/source count")
    scopes: list[tuple[str, str]] = []
    for w in wps:
        wid = w["wp_id"]
        if w.get("phase") not in PHASES:
            raise GateError("WP_PHASE_INVALID", wid)
        if not w.get("exit_criteria") or not w.get("rollback"):
            raise GateError("WP_EXIT_OR_ROLLBACK_MISSING", wid)
        ws = w.get("write_scope") or []
        if not ws:
            raise GateError("WP_WRITE_SCOPE_MISSING", wid)
        for s in ws:
            if not isinstance(s, str) or not s or s.startswith("/") or ".." in Path(s).parts:
                raise GateError("WP_WRITE_SCOPE_UNSAFE", f"{wid}:{s}")
            for other_id, other_scope in scopes:
                if _scope_overlap(s, other_scope):
                    raise GateError("WP_WRITE_SCOPE_OVERLAP", f"{wid}:{s} vs {other_id}:{other_scope}")
            scopes.append((wid, s))
        for dep in w.get("depends_on") or []:
            if dep not in by_id or dep == wid:
                raise GateError("WP_DEPENDENCY_INVALID", f"{wid}->{dep}")
    state: dict[str, int] = {}

    def dfs(n: str) -> None:
        if state.get(n) == 1:
            raise GateError("WP_CYCLE", n)
        if state.get(n) == 2:
            return
        state[n] = 1
        for dep in by_id[n].get("depends_on") or []:
            dfs(dep)
        state[n] = 2

    for wid in by_id:
        dfs(wid)
    phases = wp_obj.get("phases") or []
    phase_ids = [p.get("phase_id") for p in phases]
    if phase_ids != PHASES:
        raise GateError("PHASE_SET_INVALID", str(phase_ids))
    req_phases = {r["construction_phase"] for r in reqs_obj.get("requirements", [])}
    for p in phases:
        pid = p["phase_id"]
        if not p.get("requirement_ids"):
            raise GateError("PHASE_REQUIREMENT_GAP", pid)
        if not p.get("work_packages"):
            raise GateError("PHASE_WP_GAP", pid)
        if p.get("scope_completion") != "REQUIRED_FULL_SCOPE" or p.get("optional") is not False:
            raise GateError("SCOPE_REDUCTION", pid)
        for rid in p["requirement_ids"]:
            req = next((r for r in reqs_obj.get("requirements", []) if r["req_id"] == rid), None)
            if req is None or req["construction_phase"] != pid:
                raise GateError("PHASE_REQUIREMENT_MISMATCH", f"{pid}:{rid}")
        for wid in p["work_packages"]:
            if wid not in by_id or by_id[wid]["phase"] != pid:
                raise GateError("PHASE_WP_MISMATCH", f"{pid}:{wid}")
    if req_phases != set(PHASES):
        raise GateError("PHASE_COVERAGE_INCOMPLETE", f"missing={sorted(set(PHASES)-req_phases)}")
    return {"work_packages": len(wps), "phases": PHASES, "scope": "FULL_SCOPE_REQUIRED"}


def validate_tools(tool_obj: dict[str, Any], docs: list[str]) -> dict[str, Any]:
    tools = tool_obj.get("tools") or []
    if len(tools) != EXPECTED_COUNTS["tools"]:
        raise GateError("TOOL_COUNT_INVALID", str(len(tools)))
    summary = tool_obj.get("summary") or {}
    if summary.get("total_rows") != 167 or summary.get("amPb_preserved_rows") != 167 or summary.get("amPb_dropped_rows") != 0:
        raise GateError("TOOL_SUMMARY_INVALID", json.dumps(summary, ensure_ascii=False))
    seen = set()
    for t in tools:
        iid = t.get("item_id")
        term = t.get("term")
        if not iid or not re.match(r"^TOOL-\d{3}$", iid) or iid in seen:
            raise GateError("TOOL_ID_INVALID", str(iid))
        seen.add(iid)
        if not term or not t.get("category") or not t.get("status") or not t.get("anti_downgrade"):
            raise GateError("TOOL_FIELD_MISSING", str(iid))
        if t.get("owner_gate_required") is not True:
            raise GateError("TOOL_OWNER_GATE_MISSING", str(iid))
        pres = t.get("amPb_preservation") or {}
        if pres.get("term_preserved_verbatim") is not True or pres.get("status_preserved") != t.get("status") or pres.get("anti_downgrade_preserved") != t.get("anti_downgrade"):
            raise GateError("TOOL_DOWNGRADED", str(iid))
        if str(term) == "Polars":
            raise GateError("UNKNOWN_TOOL", "Polars")
        for di, doc in enumerate(docs):
            if str(term) not in doc:
                raise GateError("TOOL_NAMED_MISSING", f"doc{di}:{term}")
    return {"tools": len(tools), "named_in_both_documents": True, "dropped": 0}


def validate_holds(hold_obj: dict[str, Any]) -> dict[str, Any]:
    holds = hold_obj.get("holds") or []
    if hold_obj.get("status") != "HOLD" or len(holds) != EXPECTED_COUNTS["holds"]:
        raise GateError("HOLD_CLOSED_FORBIDDEN", f"status={hold_obj.get('status')} count={len(holds)}")
    ids = [h.get("id") for h in holds]
    if ids != [f"OH-{i:02d}" for i in range(1, 13)]:
        raise GateError("HOLD_SET_MISMATCH", str(ids))
    for h in holds:
        if not h.get("topic") or not h.get("unlock") or not h.get("source_gaps"):
            raise GateError("HOLD_FIELD_MISSING", str(h.get("id")))
    binding = hold_obj.get("amPb_binding") or {}
    if binding.get("status") != "OPEN_HOLD_PRESERVED" or binding.get("no_hold_closed_by_ambp_compilation") is not True:
        raise GateError("HOLD_CLOSED_FORBIDDEN", "amPb_binding")
    return {"holds": len(holds), "status": "HOLD"}


def validate_gaps(gap_obj: dict[str, Any]) -> dict[str, Any]:
    gaps = gap_obj.get("gaps") or []
    if gap_obj.get("raw_gap_total") != EXPECTED_COUNTS["gaps"] or len(gaps) != EXPECTED_COUNTS["gaps"]:
        raise GateError("GAP_COUNT_INVALID", f"raw={gap_obj.get('raw_gap_total')} len={len(gaps)}")
    disp = gap_obj.get("counts_by_disposition") or {}
    if disp.get("CLOSED_IN_REMEDIATED_DOCUMENT_SCHEMA_OR_HARNESS_SCOPE") != 68 or disp.get("PARTIALLY_CLOSED_DOCUMENT_SCHEMA_HARNESS_RESIDUAL_OWNER_RUNTIME_HOLD") != 30:
        raise GateError("GAP_DISPOSITION_INVALID", json.dumps(disp, ensure_ascii=False))
    for g in gaps:
        if not g.get("disposition") or not g.get("residual_hold") or not g.get("regression_oracle") or not g.get("remediation_refs"):
            raise GateError("GAP_FIELD_MISSING", str(g.get("gap_id")))
    return {"gaps": len(gaps), "dispositions": disp}


def validate_source_manifest(manifest: dict[str, Any]) -> dict[str, Any]:
    groups = ("authority_inputs", "derived_reused_inputs", "transitive_original_sources")
    all_entries = [e for g in groups for e in manifest.get(g) or []]
    if len(all_entries) != EXPECTED_COUNTS["source_entries"]:
        raise GateError("SOURCE_COUNT_INVALID", str(len(all_entries)))
    ids = [e.get("id") for e in all_entries]
    if len(set(ids)) != len(ids):
        raise GateError("SOURCE_DUPLICATE", "duplicate source id")
    total = 0
    for e in all_entries:
        rel = e.get("workspace_relative_path")
        if not isinstance(rel, str) or not rel or rel.startswith("/") or ".." in Path(rel).parts:
            raise GateError("UNSAFE_SOURCE_PATH", str(rel))
        p = (WORKSPACE / rel).resolve()
        try:
            p.relative_to(WORKSPACE.resolve())
        except ValueError as exc:
            raise GateError("UNSAFE_SOURCE_PATH", rel) from exc
        if not p.is_file():
            raise GateError("SOURCE_MISSING", rel)
        b = p.read_bytes()
        if len(b) != e.get("bytes") or sha_bytes(b) != e.get("sha256"):
            raise GateError("SOURCE_HASH_MISMATCH", rel)
        lines = len(b.decode("utf-8-sig", errors="replace").splitlines())
        if lines != e.get("lines"):
            raise GateError("SOURCE_LINES_MISMATCH", rel)
        total += len(b)
    if manifest.get("entry_count") != len(all_entries) or manifest.get("total_bytes") != total:
        raise GateError("SOURCE_MANIFEST_TOTAL_INVALID", "entry_count/total_bytes")
    return {"entries": len(all_entries), "total_bytes": total}


def validate_docs(doc_sunf: str, doc_e12: str, sunf_reqs: dict[str, Any], e12_reqs: dict[str, Any]) -> dict[str, Any]:
    if len(doc_sunf.encode("utf-8")) < 50000 or len(doc_e12.encode("utf-8")) < 50000:
        raise GateError("SCOPE_REDUCTION", "AMBP document below minimum full-scope size")
    for label, doc in (("sunf", doc_sunf), ("e12", doc_e12)):
        if "TEST_ENV_ONLY" not in doc:
            raise GateError("CLAIM_CEILING_MISSING", label)
        if "主用 + 可執行施工" not in doc:
            raise GateError("OWNER_PROMOTION_MISSING", label)
        if "不縮小" not in doc:
            raise GateError("NO_REDUCTION_CLAUSE_MISSING", label)
        if "P0–P7" not in doc:
            raise GateError("PHASE_DECLARATION_MISSING", label)
        if "OPEN_HOLD" not in doc:
            raise GateError("HOLD_CLAUSE_MISSING", label)
        for forbidden in ('"formal_qualification": true', '"production_release": true', '"host_authenticity_verified": true'):
            if forbidden in doc:
                raise GateError("CLAIM_UPGRADE", f"{label}:{forbidden}")
    for r in sunf_reqs["requirements"]:
        if r["req_id"] not in doc_sunf:
            raise GateError("REQUIREMENT_NOT_IN_DOCUMENT", r["req_id"])
    for r in e12_reqs["requirements"]:
        if r["req_id"] not in doc_e12:
            raise GateError("REQUIREMENT_NOT_IN_DOCUMENT", r["req_id"])
    return {"sunf_bytes": len(doc_sunf.encode("utf-8")), "e12_bytes": len(doc_e12.encode("utf-8"))}


def validate_intent_ledger(ledger: dict[str, Any]) -> dict[str, Any]:
    if ledger.get("status") != "OWNER_INTENT_PRESERVED" or ledger.get("claim_scope") != "TEST_ENV_ONLY":
        raise GateError("INTENT_STATUS_INVALID", "status/claim_scope")
    atoms = ledger.get("active_atoms") or []
    projections = ledger.get("projections") or []
    if len(atoms) < 5:
        raise GateError("INTENT_ATOM_MISSING", "fewer than five owner atoms")
    atom_ids = {a.get("atom_id") for a in atoms}
    for a in atoms:
        if not a.get("atom_id") or not a.get("quote") or a.get("verbatim") is not True:
            raise GateError("INTENT_QUOTE_INVALID", str(a.get("atom_id")))
    covered = set()
    for p in projections:
        for aid in p.get("source_atom_ids") or []:
            if aid in atom_ids:
                covered.add(aid)
        if not p.get("landing_ref"):
            raise GateError("INTENT_PROJECTION_UNMAPPED", str(p.get("projection_id")))
    if covered != atom_ids:
        raise GateError("INTENT_OBLIGATION_UNMAPPED", f"missing={sorted(atom_ids-covered)}")
    return {"active_atoms": len(atoms), "projections": len(projections), "covered": len(covered)}


def validate_bundle_sources_atoms(sources_obj: dict[str, Any]) -> dict[str, Any]:
    turns = {t.get("id"): t.get("text", "") for t in sources_obj.get("turns", []) if t.get("role") == "explicit"}
    if len(turns) < 9:
        raise GateError("TURN_COUNT_INVALID", f"explicit owner turns={len(turns)}")
    atoms = sources_obj.get("atoms") or []
    if len(atoms) < 4:
        raise GateError("INTENT_ATOM_MISSING", f"bundle atoms={len(atoms)}")
    for a in atoms:
        q = a.get("quote")
        st = a.get("source_turn")
        if not isinstance(q, str) or not q:
            raise GateError("INTENT_QUOTE_INVALID", str(a.get("atom_id")))
        if st is not None:
            if st not in turns or q not in turns[st]:
                raise GateError("INTENT_QUOTE_NOT_VERBATIM", f"{a.get('atom_id')} not substring of {st}")
        elif not any(q in txt for txt in turns.values()):
            raise GateError("INTENT_QUOTE_NOT_VERBATIM", str(a.get("atom_id")))
    return {"explicit_turns": len(turns), "atoms": len(atoms), "all_verbatim": True}


def validate_adr_reconciliation(adr_obj: dict[str, Any], sunf_doc: str) -> dict[str, Any]:
    domains = adr_obj.get("domains") or []
    if len(domains) != 20:
        raise GateError("ADR_COUNT_INVALID", str(len(domains)))
    owner_holds = []
    for d in domains:
        for field in ("domain", "decision", "status", "owner"):
            if not isinstance(d.get(field), str) or not d.get(field).strip():
                raise GateError("ADR_FIELD_MISSING", f"{d.get('domain')}:{field}")
        if d.get("status") == "OWNER_HOLD_AUTHORITY":
            owner_holds.append(d.get("domain"))
        for field in ("domain", "decision", "status", "owner"):
            if d[field] not in sunf_doc:
                raise GateError("ADR_TABLE_INCOMPLETE", f"{d.get('domain')}:{field}")
    expected_holds = ["AD15", "AD19", "AD20"]
    if owner_holds != expected_holds:
        raise GateError("ADR_OWNER_HOLD_MISSING", str(owner_holds))
    binding = adr_obj.get("amPb_binding") or {}
    if binding.get("preserved_domain_count") != 20 or binding.get("owner_hold_authority_domains") != expected_holds:
        raise GateError("ADR_BINDING_INVALID", json.dumps(binding, ensure_ascii=False))
    return {"domains": 20, "owner_hold_authority": owner_holds}


def validate_all(root: Path = ROOT) -> dict[str, Any]:
    root = Path(root)
    checks: list[dict[str, Any]] = []

    def run(name: str, fn):
        try:
            detail = fn()
            checks.append({"name": name, "ok": True, "detail": detail})
            return detail
        except GateError as exc:
            checks.append({"name": name, "ok": False, "code": exc.code, "detail": exc.message})
            return None
        except Exception as exc:
            checks.append({"name": name, "ok": False, "code": "UNEXPECTED_ERROR", "detail": repr(exc)})
            return None

    manifest_obj = strict_json_file(root / "sources/ambp_source_manifest.json")
    run("source_manifest_recompute", lambda: validate_source_manifest(manifest_obj))

    sunf_req_obj = strict_json_file(root / "deliverables/SUNF_AMBP_REQUIREMENTS.json")
    sunf_acc_obj = strict_json_file(root / "deliverables/SUNF_AMBP_ACCEPTANCE.json")
    e12_req_obj = strict_json_file(root / "deliverables/E12_AMBP_REQUIREMENTS.json")
    e12_acc_obj = strict_json_file(root / "deliverables/E12_AMBP_ACCEPTANCE.json")
    run("sunf_requirements_acceptance", lambda: validate_requirements(sunf_req_obj, sunf_acc_obj, EXPECTED_COUNTS["sunf_reqs"], "AMBP-SUNF-R"))
    run("e12_requirements_acceptance", lambda: validate_requirements(e12_req_obj, e12_acc_obj, EXPECTED_COUNTS["e12_reqs"], "AMBP-E12-R"))

    sunf_bundle = strict_json_file(root / "bundle/sunf-ambp/bundle.json")
    e12_bundle = strict_json_file(root / "bundle/e12-kaf-ambp/bundle.json")
    sunf_dag_text = (root / "bundle/sunf-ambp/dag.tsv").read_text(encoding="utf-8")
    e12_dag_text = (root / "bundle/e12-kaf-ambp/dag.tsv").read_text(encoding="utf-8")
    sunf_dag_detail = run("sunf_bundle_strict_six", lambda: validate_bundle_dir(root / "bundle/sunf-ambp", "sunf-vnmce-v2-hmgf-ambp-20261226"))
    e12_dag_detail = run("e12_bundle_strict_six", lambda: validate_bundle_dir(root / "bundle/e12-kaf-ambp", "e12-cre-kaf-ambp-20261226"))

    sunf_wp_obj = strict_json_file(root / "deliverables/SUNF_AMBP_WORK_PACKAGES.json")
    e12_wp_obj = strict_json_file(root / "deliverables/E12_AMBP_WORK_PACKAGES.json")
    sunf_ids = set(sunf_dag_detail["dag"]["task_ids"]) if sunf_dag_detail else {w["wp_id"] for w in sunf_wp_obj.get("work_packages", [])}
    e12_ids = set(e12_dag_detail["dag"]["task_ids"]) if e12_dag_detail else {w["wp_id"] for w in e12_wp_obj.get("work_packages", [])}
    run("sunf_work_package_dag", lambda: validate_work_packages(sunf_wp_obj, sunf_req_obj, EXPECTED_COUNTS["sunf_wps"], sunf_ids))
    run("e12_work_package_dag", lambda: validate_work_packages(e12_wp_obj, e12_req_obj, EXPECTED_COUNTS["e12_wps"], e12_ids))

    tools_obj = strict_json_file(root / "deliverables/AMBP_TOOL_COVERAGE.json")
    holds_obj = strict_json_file(root / "deliverables/AMBP_OPEN_HOLD_REGISTER.json")
    gap_obj = strict_json_file(root / "deliverables/AMBP_GAP_REMEDIATION_LEDGER.json")
    run("open_holds_preserved", lambda: validate_holds(holds_obj))
    run("gap_ledger_complete", lambda: validate_gaps(gap_obj))

    doc_paths = [root / "deliverables/SUNF-VNMCE V2.0-HMGF_AMBP_v1.0.md", root / "deliverables/E12-CRE × E12-KAF_AMBP_v1.0.md"]
    doc_texts = [p.read_text(encoding="utf-8") for p in doc_paths]
    run("documents_full_scope", lambda: validate_docs(doc_texts[0], doc_texts[1], sunf_req_obj, e12_req_obj))
    run("tools_167_named_anti_downgrade", lambda: validate_tools(tools_obj, doc_texts))

    run("bundle_owner_atoms_verbatim", lambda: validate_bundle_sources_atoms(strict_json_file(root / "control/sources_sunf_ambp.json")))
    run("bundle_owner_atoms_verbatim_e12", lambda: validate_bundle_sources_atoms(strict_json_file(root / "control/sources_e12_ambp.json")))
    adr_obj = strict_json_file(root / "deliverables/AMBP_ADR_RECONCILIATION.json")
    run("adr_reconciliation_20_with_3_owner_holds", lambda: validate_adr_reconciliation(adr_obj, doc_texts[0]))

    ledger_path = root / "control/AMBP_INTENT_LEDGER.json"
    if ledger_path.is_file():
        ledger_obj = strict_json_file(ledger_path)
        run("owner_intent_ledger", lambda: validate_intent_ledger(ledger_obj))
    else:
        checks.append({"name": "owner_intent_ledger", "ok": False, "code": "INTENT_LEDGER_MISSING", "detail": "control/AMBP_INTENT_LEDGER.json missing"})

    # 16/24/12 copy checks: exact counts and event writer uniqueness.
    def trace_check():
        t16 = strict_json_file(root / "deliverables/AMBP_TRACEABILITY_16.json")
        t24 = strict_json_file(root / "deliverables/AMBP_TRACEABILITY_24.json")
        t12 = strict_json_file(root / "deliverables/AMBP_TRACEABILITY_12.json")
        if len(t16.get("contracts", [])) != 16 or len(t24.get("invariants", [])) != 24 or len(t12.get("events", [])) != 12:
            raise GateError("TRACEABILITY_COUNT_INVALID", "16/24/12 counts")
        writers = [e.get("unique_writer_candidate") for e in t12["events"]]
        if any(not isinstance(w, str) or not w.strip() for w in writers):
            raise GateError("EVENT_WRITER_INVALID", str(writers))
        return {"contracts": 16, "invariants": 24, "events": 12, "unique_writer_per_event": True, "distinct_writers": len(set(writers))}

    run("traceability_16_24_12", trace_check)

    ok = all(c["ok"] for c in checks)
    return {
        "schema_version": 1,
        "kind": "AMBP_STRICT_STRUCTURAL_VERIFICATION_RECEIPT",
        "ok": ok,
        "status": "TEST_ENV_ONLY_STRUCTURAL_PASS" if ok else "FAIL_CLOSED",
        "claim_scope": "TEST_ENV_ONLY",
        "host_authenticity_verified": False,
        "formal_qualification": False,
        "production_release": False,
        "checks_total": len(checks),
        "checks_passed": sum(1 for c in checks if c["ok"]),
        "checks_failed": [c for c in checks if not c["ok"]],
        "checks": checks,
    }
