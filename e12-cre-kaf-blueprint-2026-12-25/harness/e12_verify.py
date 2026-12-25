from __future__ import annotations
import hashlib, json, os, re, sys
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'harness'))
import e12_gate as g
def sha(b): return hashlib.sha256(b).hexdigest()
def load(rel): return json.loads((ROOT/rel).read_text(encoding='utf-8'))
def find_source_root():
    env=os.environ.get('E12_SOURCE_ROOT')
    if env and Path(env).is_dir(): return Path(env)
    for cand in (ROOT.parent.parent/'source', ROOT.parent/'source', ROOT.parent/'E12 & SUNF-VNMCE_Workspace'/'source'):
        if cand.is_dir(): return cand
    return None
def main():
    checks={}
    def chk(name, ok, detail):
        checks[name]={'ok':bool(ok),'detail':detail}
    av=load('assurance/toolchain/aes-version.json'); ad=load('assurance/toolchain/aes-doctor.json'); cv=load('assurance/toolchain/ckrs-version.json')
    live=ad.get('checks',{}).get('ckrs_live_binding',{})
    chk('toolchain_aes_ckrs_live_binding', av.get('ok') is True and av.get('product')=='AES' and av.get('version')=='1.0.0' and ad.get('ok') is True and live.get('ok') is True and live.get('status')=='VERIFIED_READBACK' and cv.get('ok') is True and cv.get('version')=='0.7.0', {'aes':av.get('version'),'ambp':av.get('ambp_revision'),'ckrs':cv.get('version'),'ckrs_tree':cv.get('plugin_tree_sha256'),'binding':live.get('status'),'host_authenticity_verified':False})
    act_raw=load('control/activation-R2.json')
    act=act_raw.get('activation', act_raw)
    chk('aes_goal_plan_activation_r2', act.get('ok') is True and act.get('plan_revision')==2 and act.get('status')=='LOCAL_TEST_ENV_ONLY', {'activation_id':act.get('activation_id'),'plan_revision':act.get('plan_revision'),'mode':act.get('mode'),'claim_ceiling':act.get('claim_ceiling')})
    inv=load('research/source-inventory.json'); src=find_source_root(); problems=[]
    if src is None: problems.append('SOURCE_ROOT_NOT_FOUND')
    else:
        actual=sorted(p.relative_to(src).as_posix() for p in src.rglob('*') if p.is_file())
        listed=sorted(r['rel'] for r in inv.get('rows',[]))
        if actual!=listed: problems.append(f'FILE_SET_MISMATCH:{len(actual)}:{len(listed)}')
        for r in inv.get('rows',[]):
            p=src/r['rel']
            if not p.is_file(): problems.append('MISSING:'+r['rel']); continue
            b=p.read_bytes()
            if len(b)!=r['bytes'] or sha(b)!=r['sha256']: problems.append('BYTES_OR_SHA:'+r['rel'])
            if len(b.decode('utf-8-sig',errors='replace').splitlines())!=r['lines']: problems.append('LINES:'+r['rel'])
    chk('source_inventory_recompute', inv.get('file_count')==65 and inv.get('total_bytes')==36542820 and inv.get('unique_sha256')==64 and not problems, {'file_count':inv.get('file_count'),'total_bytes':inv.get('total_bytes'),'unique_sha256':inv.get('unique_sha256'),'problems':problems[:5]})
    ev=load('research/evidence-ledger.json')
    chk('evidence_ledger_all_quotes_verified', ev.get('count',0)>=180 and ev.get('verified')==ev.get('count') and not ev.get('errors') and all(x.get('quote_check')!='FAILED' for x in ev.get('items',[])), {'count':ev.get('count'),'verified':ev.get('verified'),'distinct_sources':ev.get('distinct_sources'),'errors':len(ev.get('errors',[]))})
    lane_req=['canonical_intent/REPORT.md','canonical_intent/claims.json','canonical_intent/coverage.json','e12_cre_kaf/REPORT.md','e12_cre_kaf/claims.json','e12_cre_kaf/coverage.json','sunf_upper/REPORT.md','sunf_upper/claims.json','sunf_upper/coverage.json','lower_lineage/REPORT.md','lower_lineage/claims.json','lower_lineage/coverage.json','lower_lineage/HY_WORKSPACE_ADDENDUM.md','lower_lineage/hy_workspace_claims.json','redteam_gap/REPORT.md','redteam_gap/claims.json','redteam_gap/gaps.json']
    miss=[x for x in lane_req if not (ROOT/'research/lanes'/x).is_file()]
    chk('five_lanes_and_hy_addendum_present', not miss, {'missing':miss,'files':len(lane_req)})
    jit=load('research/jit-state.json'); nodes=jit.get('nodes',{})
    node_bad=[n for n in ['O0','O1','O2','O3','O4','O5','O6','O7','O8','O1b','O3b'] if nodes.get(n,{}).get('status')!='DONE']
    chk('ckrs_jit_dynamic_dag_complete', jit.get('status')=='COMPLETE' and not jit.get('required_missing') and jit.get('gap_rounds',0)>=1 and jit.get('triggered') is True and not node_bad, {'status':jit.get('status'),'gap_rounds':jit.get('gap_rounds'),'triggered':jit.get('triggered'),'node_bad':node_bad,'required_missing':jit.get('required_missing')})
    ra=load('research/report-audit.json'); si=ra.get('source_inventory') or {}
    chk('ckrs_strict_report_audit', ra.get('ok') is True and not ra.get('missing_dimensions') and not ra.get('errors') and si.get('source_coverage_ratio',0)>=0.25 and ra.get('explicit_file_locators',{}).get('valid',0)>=1, {'ok':ra.get('ok'),'missing_dimensions':ra.get('missing_dimensions'),'locator_count':ra.get('locator_count'),'distinct_locator_count':ra.get('distinct_locator_count'),'source_coverage_ratio':si.get('source_coverage_ratio'),'valid_file_locators':ra.get('explicit_file_locators',{}).get('valid')})
    schema=load('deliverables/contracts/e12-cre-kaf-integration-contract-v1.schema.json'); examples={p.name:json.loads(p.read_text(encoding='utf-8')) for p in sorted((ROOT/'deliverables/contracts/examples').glob('*.json'))}; ex_bad={}
    for n,o in examples.items():
        r=g.validate_example(schema,o)
        if not r['ok']: ex_bad[n]=r['errors']
    chk('strict_schema_13_defs_and_examples', len(schema.get('$defs',{}))==13 and len(examples)==13 and not ex_bad, {'definitions':len(schema.get('$defs',{})),'examples':len(examples),'bad':ex_bad})
    gp=load('deliverables/goals.json'); rq=load('deliverables/requirements.json'); wp=load('deliverables/work-packages.json'); dag_err=g.validate_work_packages(wp.get('work_packages',[]))
    chk('requirements_goals_work_package_dag', len(gp.get('goals',[]))==8 and len(rq.get('requirements',[]))==34 and len(wp.get('work_packages',[]))==20 and not dag_err, {'goals':len(gp.get('goals',[])),'requirements':len(rq.get('requirements',[])),'work_packages':len(wp.get('work_packages',[])),'dag_errors':dag_err})
    arms=load('deliverables/evaluation-arms.json'); arm_ok=len(arms.get('arms',[]))==5 and all(x.get('status')=='NOT_RUN' and x.get('claim_ceiling')=='NO_PERFORMANCE_CLAIM' for x in arms.get('arms',[]))
    chk('evaluation_arms_all_not_run', arm_ok, {'arms':[(x.get('arm_id'),x.get('status')) for x in arms.get('arms',[])]})
    crs=load('deliverables/unresolved-crs.json'); cr_ok=len(crs.get('crs',[]))==12 and all(x.get('disposition')=='OPEN_HOLD_DO_NOT_PROMOTE' for x in crs.get('crs',[]))
    chk('unresolved_crs_hold_register', cr_ok, {'count':len(crs.get('crs',[]))})
    hy=load('deliverables/hy-ltk-absorb-map.json'); hy_ok=hy.get('status')=='LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED' and len(hy.get('facets',[]))==5 and hy.get('public_commit','').startswith('91a1148') and hy.get('main_manifest_artifacts')==92 and hy.get('workspace_inventory',{}).get('files')==5796 and hy.get('workspace_inventory',{}).get('bytes')==770325182
    chk('hy_workspace_absorption_map', hy_ok, {'status':hy.get('status'),'facets':len(hy.get('facets',[])),'files':hy.get('workspace_inventory',{}).get('files'),'public_commit':hy.get('public_commit'),'open_crs':hy.get('open_crs')})
    bp=(ROOT/'deliverables/E12-CRE × E12-KAF_工程整合藍圖.md').read_text(encoding='utf-8')
    toks=['B01','B19','HY-LTK_Workspace','SUNF-VNMCE','KAF-W00','KAF-W19','A0–A4','NOT_RUN','Handoff','EffectReceipt','LKG','24 核心不變量','16 共同契約','CR-KAF-12','86 tests','TEST_ENV_ONLY']
    mt=[t for t in toks if t not in bp]
    chk('blueprint_complete_required_tokens', len(bp.encode('utf-8'))>60000 and not mt, {'bytes':len(bp.encode('utf-8')),'lines':len(bp.splitlines()),'missing_tokens':mt})
    bdir=ROOT/'bundle'; bm=json.loads((bdir/'bundle.json').read_text(encoding='utf-8')); berr=[]
    expected={'bundle.json','packs/PACK01.md','packs/PACK02.md','packs/PACK03.md','packs/PACK04.md','dag.tsv'}
    actual={p.relative_to(bdir).as_posix() for p in bdir.rglob('*') if p.is_file()}
    if actual!=expected: berr.append('FILE_SET')
    for m in bm.get('members',[]):
        p=bdir/m['path']; b=p.read_bytes() if p.is_file() else b''
        if len(b)!=m['bytes'] or sha(b)!=m['sha256']: berr.append('MEMBER:'+m['path'])
    cdig=sha(''.join(f"{m['path']}\t{m['sha256']}\n" for m in bm.get('members',[])).encode('utf-8'))
    if cdig!=bm.get('content_digest'): berr.append('CONTENT_DIGEST')
    tmp=dict(bm); claimed=tmp.pop('bundle_digest',None); objcanon=json.dumps(tmp,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
    if sha(objcanon)!=claimed: berr.append('BUNDLE_DIGEST')
    cb=bm.get('canonical_blueprint',{}); cbp=ROOT/cb.get('path','x'); cbb=cbp.read_bytes() if cbp.is_file() else b''
    if len(cbb)!=cb.get('bytes') or sha(cbb)!=cb.get('sha256'): berr.append('BLUEPRINT_DIGEST')
    dag_rows=(bdir/'dag.tsv').read_text(encoding='utf-8').splitlines()
    chk('strict_six_member_bundle', not berr and len(dag_rows)==21, {'files':sorted(actual),'members':len(bm.get('members',[])),'dag_rows':len(dag_rows)-1,'content_digest':bm.get('content_digest'),'bundle_digest':claimed,'errors':berr})
    ss=load('assurance/secret-scan.json')
    chk('secret_scan_zero_findings', ss.get('ok') is True and not ss.get('findings'), {'ok':ss.get('ok'),'scanned':ss.get('scanned_text_files'),'findings':len(ss.get('findings',[]))})
    ok=all(v['ok'] for v in checks.values())
    out={'schema_version':1,'kind':'E12_KAF_VERIFY_RECEIPT','claim_scope':'TEST_ENV_ONLY','host_authenticity_verified':False,'formal_qualification':False,'production_release':False,'status':'LOCAL_STRUCTURAL_PASS_ONLY' if ok else 'FAIL_CLOSED','ok':ok,'generated_at':datetime.now(timezone.utc).isoformat(),'checks_total':len(checks),'checks_passed':sum(1 for v in checks.values() if v['ok']),'checks_failed':[k for k,v in checks.items() if not v['ok']],'checks':checks,'limitations':['Structural and local determinism only; does not prove semantic truth, Owner approval, runtime capability, J5, or external qualification.']}
    (ROOT/'assurance/e12-verify.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'ok':ok,'passed':out['checks_passed'],'total':out['checks_total'],'failed':out['checks_failed'],'receipt':'assurance/e12-verify.json'},ensure_ascii=False))
    return 0 if ok else 1
if __name__=='__main__': raise SystemExit(main())
