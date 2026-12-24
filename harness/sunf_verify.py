from __future__ import annotations
import csv, hashlib, io, json, os, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
WORKSPACE=ROOT.parent
sys.path.insert(0,str(ROOT/'harness'))
import sunf_gate as gate
SHA=lambda b: hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
def line_count(p):
    with open(p,'rb') as f: return sum(1 for _ in f)
def ext(p): return '\\\\?\\'+str(p.resolve())
def count_dir(path):
    n=b=0
    for dp,dn,fn in os.walk(ext(path)):
        for name in fn:
            q=os.path.join(dp,name)
            try: n+=1; b+=os.path.getsize(q)
            except OSError: pass
    return n,b
def main():
    checks={}; errors=[]; warnings=[]
    def chk(name,ok,detail): checks[name]={'ok':bool(ok),'detail':detail}; (errors if not ok else []).append(name) if False else None
    # source manifest
    man=json.loads((ROOT/'research'/'source-manifest.json').read_text(encoding='utf-8'))
    src_errs=[]
    for ent in man.get('core_sources',[])+man.get('supporting_lineage',[]):
        p=WORKSPACE/ent['path']; b=p.read_bytes()
        if len(b)!=ent['bytes'] or SHA(b)!=ent['sha256'] or line_count(p)!=ent['lines']:
            src_errs.append(ent['path'])
    chk('source_manifest_recompute',not src_errs,{'entries':len(man.get('core_sources',[]))+len(man.get('supporting_lineage',[])),'mismatches':src_errs})
    # session inventory key counters
    inv=json.loads((ROOT/'research'/'session-inventory.json').read_text(encoding='utf-8'))
    by={a['path']:a for a in inv['areas']}
    expected={'source':(64,35128846),'資料庫/SWNF GENIE':(2953,407955505),'E12-CRE_Workspace/HY-LTK_Workspace':(5796,770325182),'SUNF-VNMCE V2.0-HMGF_Workspace':(0,0)}
    inv_errs=[]; inv_detail={}
    for rel,(n0,b0) in expected.items():
        n,b=count_dir(WORKSPACE/rel); inv_detail[rel]={'files':n,'bytes':b,'expected':[n0,b0]}
        if (n,b)!=(n0,b0) or (by.get(rel,{}).get('files'),by.get(rel,{}).get('bytes'))!=(n,b): inv_errs.append(rel)
    chk('session_inventory_recompute',not inv_errs,inv_detail)
    # schema + examples
    schema=json.loads((ROOT/'deliverables'/'contracts'/'sunf-hmgf-contract-v1.schema.json').read_text(encoding='utf-8'))
    ex_errs={}
    for ep in sorted((ROOT/'deliverables'/'contracts'/'examples').glob('*.json')):
        e=gate.validate_json_schema_subset(schema,json.loads(ep.read_text(encoding='utf-8')))
        if e: ex_errs[ep.name]=e
    chk('strict_schema_and_examples',len(schema.get('$defs',{}))>=11 and not ex_errs,{'defs':len(schema.get('$defs',{})),'examples':len(list((ROOT/'deliverables'/'contracts'/'examples').glob('*.json'))),'errors':ex_errs})
    # bundle
    bdir=ROOT/'bundle'
    expected_files={'bundle.json','packs/PACK01.md','packs/PACK02.md','packs/PACK03.md','packs/PACK04.md','dag.tsv'}
    actual={p.relative_to(bdir).as_posix() for p in bdir.rglob('*') if p.is_file()}
    bundle_meta=json.loads((bdir/'bundle.json').read_text(encoding='utf-8'))
    berr=[]
    if actual!=expected_files: berr.append(f'file_set:{sorted(actual)}')
    listed=[]; lines=[]
    for m in bundle_meta.get('members',[]):
        p=bdir/m['path']; listed.append(m['path'])
        if not p.is_file(): berr.append('missing:'+m['path']); continue
        b=p.read_bytes()
        if len(b)!=m['bytes'] or SHA(b)!=m['sha256']: berr.append('member_drift:'+m['path'])
        lines.append(f"{m['path']}\t{SHA(b)}\n")
    if set(listed)!=expected_files-{'bundle.json'}: berr.append('unlisted_or_missing_members')
    if SHA(''.join(sorted(lines)).encode('utf-8'))!=bundle_meta.get('content_digest'):
        # member ordering is lexical as written by builder
        if SHA(''.join(lines).encode('utf-8'))!=bundle_meta.get('content_digest'): berr.append('content_digest')
    bm=dict(bundle_meta); claimed=bm.pop('bundle_digest',None)
    if SHA(canon(bm))!=claimed: berr.append('bundle_digest')
    bp_path=ROOT/bundle_meta['canonical_blueprint']['path']; bb=bp_path.read_bytes() if bp_path.is_file() else b''
    if not bb or len(bb)!=bundle_meta['canonical_blueprint']['bytes'] or SHA(bb)!=bundle_meta['canonical_blueprint']['sha256']: berr.append('blueprint_digest')
    chk('strict_bundle_six_members',not berr,{'files':sorted(actual),'content_digest':bundle_meta.get('content_digest'),'bundle_digest':claimed,'errors':berr})
    # DAG
    wps=[]; dag_errs=[]
    try:
        for row in csv.DictReader(io.StringIO((bdir/'dag.tsv').read_text(encoding='utf-8')),delimiter='\t'):
            deps=[x for x in row['depends_on'].split(',') if x]
            wps.append({'id':row['id'],'priority':row['priority'],'depends_on':deps,'exit_criteria':[row['exit_criteria']],'rollback':row['rollback']})
        dag_errs=gate.validate_work_packages(wps)
    except Exception as e: dag_errs=[f'parse:{e}']
    chk('bundle_dag_acyclic_complete',len(wps)==16 and not dag_errs,{'count':len(wps),'errors':dag_errs})
    # JIT state and dynamic branch
    js=json.loads((ROOT/'research'/'jit-state.json').read_text(encoding='utf-8'))
    nodes=js.get('nodes',{})
    jerr=[]
    for n in ['O0','O1','O2','O3','O4','O5','O6','O7','O8']:
        if nodes.get(n,{}).get('status')!='DONE': jerr.append(f'{n}:{nodes.get(n,{}).get("status")}')
    for n in ['O1b','O3b']:
        if nodes.get(n,{}).get('status')!='DONE': jerr.append(f'{n}_dynamic_branch_not_done')
    if js.get('status')!='COMPLETE': jerr.append('status_not_complete')
    if js.get('required_missing'): jerr.append('required_missing_nonempty')
    if js.get('gap_rounds',0)<1: jerr.append('no_real_gap_recorded')
    if js.get('triggered') is not True: jerr.append('O6_not_triggered')
    chk('jit_dynamic_dag_complete',not jerr,{'status':js.get('status'),'gaps':js.get('gaps'),'gap_rounds':js.get('gap_rounds'),'triggered':js.get('triggered'),'nodes':{k:v.get('status') for k,v in nodes.items()},'errors':jerr})
    # report audit
    ra_path=ROOT/'research'/'report-audit.json'; ra=json.loads(ra_path.read_text(encoding='utf-8')) if ra_path.is_file() else {}
    chk('ckrs_strict_report_audit',bool(ra.get('ok')) and not ra.get('missing_dimensions') and not ra.get('errors') and ra.get('explicit_file_locators',{}).get('invalid',[])==[] and ra.get('explicit_file_locators',{}).get('valid',0)>=3,{'ok':ra.get('ok'),'missing_dimensions':ra.get('missing_dimensions'),'locator_count':ra.get('locator_count'),'explicit_valid':ra.get('explicit_file_locators',{}).get('valid'),'errors':ra.get('errors',[])})
    # eval arms
    ev_path=ROOT/'deliverables'/'evaluation-arms.json'; ev=json.loads(ev_path.read_text(encoding='utf-8')) if ev_path.is_file() else {}
    ev_ok=[a.get('id') for a in ev.get('arms',[])]==['A0','A1','A2','A3','A4'] and all(a.get('status')=='NOT_RUN' for a in ev.get('arms',[]))
    chk('evaluation_arms_all_not_run',ev_ok,{'arms':[{k:a.get(k) for k in ('id','status')} for a in ev.get('arms',[])]})
    # blueprint presence and structural headings
    bp_bytes=bp_path.read_bytes() if bp_path.is_file() else b''
    bp=bp_bytes.decode('utf-8') if bp_bytes else ''
    required=['責任邊界','Handoff','Effect','Readback','ONE ECP','TQAEP','LKG','24','16','A0–A4','HOLD']
    missing=[x for x in required if x not in bp]
    chk('blueprint_required_chapters',len(bp_bytes)>30000 and not missing,{'bytes':len(bp_bytes),'lines':len(bp.splitlines()),'missing_tokens':missing,'sha256':SHA(bp_bytes)})
    result={'schema_version':1,'kind':'SUNF_HMGF_VERIFY_RECEIPT','claim_scope':'TEST_ENV_ONLY','host_authenticity_verified':False,'formal_qualification':False,'ok':all(v['ok'] for v in checks.values()),'checks':checks,'limitations':['Structural and deterministic checks only.','Does not prove semantic truth, independent qualification, production Runtime behavior, Owner approval, or GitHub remote readback.']}
    out=ROOT/'assurance'/'sunf-verify.json'; out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'ok':result['ok'],'failed':[k for k,v in checks.items() if not v['ok']],'receipt':str(out)},ensure_ascii=False,indent=2))
    return 0 if result['ok'] else 1
if __name__=='__main__': raise SystemExit(main())

