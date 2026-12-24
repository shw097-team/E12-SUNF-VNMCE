from __future__ import annotations
import argparse, hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WS = ROOT.parent

def load(p): return json.loads((ROOT/p).read_text(encoding="utf-8"))
def sha_bytes(b): return hashlib.sha256(b).hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args=ap.parse_args()
    checks=[]
    def ck(name, ok, detail=""):
        checks.append({"name":name,"ok":bool(ok),"detail":detail})

    # 1. source integrity and inventory
    invp=ROOT/"research/source-inventory.json"
    ck("source_inventory_exists", invp.is_file(), str(invp))
    inv=load("research/source-inventory.json")
    rows=inv.get("rows",[])
    ck("source_count_65", len(rows)==65, f"count={len(rows)}")
    ck("source_bytes_total", sum(r.get("bytes",0) for r in rows)==36542820, f"bytes={sum(r.get('bytes',0) for r in rows)}")
    uniq={r.get("sha256") for r in rows}
    ck("source_unique_hashes_64", len(uniq)==64, f"unique={len(uniq)}")
    mismatches=[]
    src=WS/"source"
    for r in rows:
        p=src/r["rel"]
        if not p.is_file(): mismatches.append((r["rel"],"missing")); continue
        data=p.read_bytes(); lines=data.decode("utf-8",errors="replace").count("\n")+1
        if sha_bytes(data)!=r["sha256"] or len(data)!=r["bytes"] or lines!=r["lines"]:
            mismatches.append((r["rel"],"hash/bytes/lines"))
    ck("source_hashes_bytes_lines_recomputed", not mismatches, f"mismatches={mismatches[:5]}")
    dup=[r["rel"] for r in rows if r["rel"].endswith("12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md")]
    ck("blueprint_mirror_identified", len(dup)==2 and len({next(r['sha256'] for r in rows if r['rel']==d) for d in dup})==1, str(dup))

    # 2. evidence ledger
    ledger=load("deliverables/contracts/evidence-ledger.json")
    items=ledger.get("items",[])
    ck("evidence_count_ge_300", len(items)>=300, f"count={len(items)}")
    ck("evidence_ids_unique", len({x.get("evidence_id") or x.get("claim_id") for x in items})==len(items), "unique ids")
    covered=set(); bad=[]; strict_ok=0
    for x in items:
        sp=str(x.get("source_path","")).replace("\\","/")
        if sp.startswith("source/"): p=WS/sp; rel=sp[7:]
        else: p=WS/sp; rel=sp
        if not p.is_file(): bad.append((x.get("claim_id") or x.get("evidence_id"),"missing",sp)); continue
        relp=p.resolve()
        if src.resolve() in relp.parents:
            try: covered.add(relp.relative_to(src.resolve()).as_posix())
            except ValueError: pass
        ls=x.get("line_start"); le=x.get("line_end") or ls; q=x.get("quote","")
        try:
            lines=p.read_text(encoding="utf-8",errors="replace").splitlines()
            seg="\n".join(lines[max(0,int(ls)-1):int(le)])
        except Exception as e:
            bad.append((x.get("claim_id") or x.get("evidence_id"),"line",str(e))); continue
        qn=re.sub(r"\s+"," ",q).strip(); sn=re.sub(r"\s+"," ",seg).strip()
        if q and q.strip() in seg: strict_ok += 1
        if not q or not (qn in sn or q.strip() in seg): bad.append((x.get("claim_id") or x.get("evidence_id"),"quote",sp+":"+str(ls)))
    ck("evidence_quotes_match_by_line_range", not bad, f"checked={len(items)}, bad={bad[:8]}")
    ck("evidence_strict_substring_precision", strict_ok >= len(items)-2, f"strict={strict_ok}/{len(items)}; whitespace-normalized={len(items)-len(bad)}/{len(items)} (expected 2 line-end whitespace cases)")
    ck("all_65_source_files_cited", covered==set(r["rel"] for r in rows), f"covered={len(covered)}/65 missing={sorted(set(r['rel'] for r in rows)-covered)[:5]}")

    # 3. lane outputs exist
    required=[
      "research/lane_sunf/lane-primary-report.md","research/lane_sunf/lane-primary-evidence.json","research/lane_sunf/lane-primary-coverage.json","research/lane_sunf/lane-primary-questions.json",
      "research/lane_blueprints/lane-blueprints-report.md","research/lane_blueprints/lane-blueprints-evidence.json","research/lane_blueprints/lane-blueprints-coverage.json","research/lane_blueprints/lane-blueprints-questions.json","research/lane_blueprints/gap-closure.md",
      "research/lane_legacy/lane-legacy-report.md","research/lane_legacy/lane-legacy-evidence.json","research/lane_legacy/lane-legacy-coverage.json","research/lane_legacy/lane-legacy-questions.json",
      "deliverables/00_EXECUTIVE_REPORT.md","deliverables/01_INTENT_AND_UPGRADE_ORIGIN.md","deliverables/02_REQUIREMENTS_PAINPOINTS_GOALS.md","deliverables/03_ARCHITECTURE_TECH_SELECTION.md","deliverables/04_CROSS_SOURCE_ADJUDICATION.md","deliverables/05_SOURCE_COVERAGE_AND_LINEAGE.md","deliverables/06_IMPLEMENTATION_ROADMAP_AND_GATES.md","deliverables/07_ORIGINAL_INTENT_QUOTES.md","deliverables/08_RESEARCH_METHOD_AND_AES_CKRS_LOOP.md","deliverables/09_UNRESOLVED_CR_AND_DECISION_REGISTER.md","deliverables/10_QUICKSTART_FOR_EXTERNAL_AI_AND_ENGINEERS.md","deliverables/11_MODEL_LINEAGE_AND_WP_CROSSWALK.md","PLAN.md","control/TASKS.md",
      "deliverables/contracts/authority-hierarchy.json","deliverables/contracts/architecture-boundaries.json","deliverables/contracts/conflicts-and-decisions.json","deliverables/contracts/work-packages.json","deliverables/contracts/technology-selection.json","deliverables/contracts/intent-goals-requirements.json","deliverables/contracts/source-dispositions.json","deliverables/contracts/evidence-ledger.json",
      "control/G0_GOAL_CARD.json","control/GOAL_BINDING.json","control/PLAN_REVISION_R1.json","control/PLAN_REVISION_R2.json","control/activation-R1.json","control/activation-R2.json","control/host-probe.json","control/aes-state.db",
      "assurance/fresh-review.md","assurance/final-verification.json","assurance/secret-scan.json",
      "research/research-report.md","research/report-audit.json","research/jit-state.json","research/delivery-manifest.json"
    ]
    missing=[p for p in required if not (ROOT/p).is_file()]
    ck("required_artifacts_present", not missing, f"missing={missing}")

    # 4. CKRS JIT + strict audit + manifest
    if (ROOT/"research/jit-state.json").is_file():
        j=load("research/jit-state.json")
        ck("jit_complete", j.get("status")=="COMPLETE" and not j.get("required_missing"), f"status={j.get('status')} missing={j.get('required_missing')}")
        ck("jit_dynamic_gap_branch_used", "O1b" in j.get("nodes",{}) and "O3b" in j.get("nodes",{}) and int(j.get("gap_rounds",0))>=1, f"gap_rounds={j.get('gap_rounds')} nodes={list(j.get('nodes',{}).keys())}")
        ck("jit_o6_triggered_and_done", j.get("triggered") is True and j.get("nodes",{}).get("O6",{}).get("status")=="DONE", f"triggered={j.get('triggered')} O6={j.get('nodes',{}).get('O6',{}).get('status')}")
    if (ROOT/"research/report-audit.json").is_file():
        a=load("research/report-audit.json")
        ck("ckrs_strict_report_audit_pass", a.get("ok") is True and not a.get("missing_dimensions") and (a.get("source_inventory") or {}).get("source_coverage_ratio",0)>=0.999, f"ok={a.get('ok')} missing={a.get('missing_dimensions')} coverage={(a.get('source_inventory') or {}).get('source_coverage_ratio')} locators={a.get('distinct_locator_count')}")
        ck("all_13_dimensions_covered", len(a.get("covered_dimensions") or [])>=13, f"covered={len(a.get('covered_dimensions') or [])}")
    # 5. manifest verify manually relative to research dir
    if (ROOT/"research/delivery-manifest.json").is_file():
        m=load("research/delivery-manifest.json"); badm=[]; base=ROOT/"research"
        listed=set()
        for f in m.get("files",[]):
            rel=f.get("path",""); listed.add(rel); p=base/rel
            if not p.is_file(): badm.append((rel,"missing")); continue
            d=p.read_bytes()
            if len(d)!=f.get("bytes") or sha_bytes(d)!=f.get("sha256"): badm.append((rel,"hash/bytes"))
        # any unlisted files in research (excluding manifest itself) would be caught by CKRS manifest-verify; here just mirror-listed
        ck("delivery_manifest_listed_files_verify", not badm and m.get("ok") is True and m.get("file_count")==len(m.get("files",[])), f"files={m.get('file_count')} bad={badm[:5]}")
        ck("manifest_includes_canonical_report", "research-report.md" in listed, f"n={len(listed)}")

    # 6. AES plan / state evidence
    if (ROOT/"control/PLAN_REVISION_R2.json").is_file():
        r2=load("control/PLAN_REVISION_R2.json"); ids=[t.get("task_id") for t in r2.get("tasks",[])]
        ck("aes_plan_r2_has_T09_gap_task", r2.get("revision")==2 and "T09" in ids, f"revision={r2.get('revision')} tasks={ids}")
        t05=next((t for t in r2.get("tasks",[]) if t.get("task_id")=="T05"),{})
        ck("aes_T05_depends_on_T09", "T09" in (t05.get("depends_on") or []), str(t05.get("depends_on")))
    if (ROOT/"control/activation-R2.json").is_file():
        act=load("control/activation-R2.json"); ck("aes_activation_r2_matches_plan", act.get("ok") is True and act.get("plan_revision")==2 and act.get("mode")=="M2", f"id={act.get('activation_id')} rev={act.get('plan_revision')}")
    # state invariants for anti-overclaim
    ap=ROOT/"control/activation-R2.json"
    if ap.is_file():
        a=json.loads(ap.read_text(encoding="utf-8")); ck("aes_claim_ceiling_not_overclaimed", a.get("host_authenticity_verified") is False and a.get("claim_ceiling")=="TEST_ENV_ONLY_NOT_ATTESTATION", str(a.get("claim_ceiling")))

    # 8. research registers: authority order, work-package DAG and evaluation status
    auth=load("deliverables/contracts/authority-hierarchy.json")
    ranks=[x.get("rank") for x in auth.get("rank",[])]
    first=auth.get("rank",[{}])[0].get("source",""); last=auth.get("rank",[{}])[-1].get("source","")
    ck("authority_rank_1_to_6_order", ranks==[1,2,3,4,5,6] and "SUNF-VNMCE V2.0-HMGF" in first and "HQMCF-QFC V7.0-MCF" in last, f"ranks={ranks}")
    wpd=load("deliverables/contracts/work-packages.json"); wps=wpd.get("work_packages",[])
    ids=[w.get("id") for w in wps]; deps={w.get("id"):list(w.get("depends_on") or []) for w in wps}
    unknown=sorted({d for ds in deps.values() for d in ds if d not in deps})
    cyc=False
    def visit(n,stack):
        nonlocal_dummy=None
        for d in deps.get(n,[]):
            if d in stack or visit(d,stack|{n}): return True
        return False
    for n in deps:
        if visit(n,set()): cyc=True; break
    w8=next((w for w in wps if w.get("id")=="W8"),{})
    ck("work_package_DAG_acyclic_and_W0_W9", ids==[f"W{i}" for i in range(10)] and not unknown and not cyc, f"ids={ids}, unknown={unknown}, cycle={cyc}")
    ck("evaluation_A0_A4_all_NOT_RUN", w8.get("priority")=="LATER" and [e.get("id") for e in wpd.get("evaluations",[])]==["A0","A1","A2","A3","A4"] and all(e.get("status")=="NOT_RUN" for e in wpd.get("evaluations",[])), str(wpd.get("evaluations")))

    # 7. secret scan flexible
    sp=ROOT/"assurance/secret-scan.json"
    if sp.is_file():
        s=json.loads(sp.read_text(encoding="utf-8")); txt=json.dumps(s,ensure_ascii=False).lower()
        ck("secret_scan_clean", s.get("ok") is True and not s.get("findings") and not s.get("matches"), f"keys={list(s)[:8]}")

    ok=all(c["ok"] for c in checks)
    out={"schema_version":1,"kind":"LOCAL_HARNESS_RESULT","ok":ok,"checks_total":len(checks),"checks_passed":sum(c["ok"] for c in checks),"checks_failed":sum(not c["ok"] for c in checks),"claim_ceiling":"TEST_ENV_ONLY","checks":checks}
    if args.json:
        print(json.dumps(out,ensure_ascii=False,indent=2))
    else:
        print(f"HARNESS {'PASS' if ok else 'FAIL'} — {out['checks_passed']}/{out['checks_total']} checks")
        for c in checks:
            print(("PASS" if c['ok'] else "FAIL"), c['name'], ('' if c['ok'] else '— '+c['detail']))
    return 0 if ok else 1
if __name__=='__main__': raise SystemExit(main())
