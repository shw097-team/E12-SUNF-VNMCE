from __future__ import annotations
import csv, hashlib, io, json, os, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; WORKSPACE=ROOT.parent
sys.path.insert(0,str(ROOT/'harness')); import sunf_gate as gate
SHA=lambda b: hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
def base_map():
    e12=Path(os.environ.get('SUNF_WORKSPACE_ROOT',str(WORKSPACE)))
    aes=Path(os.environ.get('AES_WORKSPACE_ROOT',str(WORKSPACE.parent/'AES_Workspace')))
    return {'@WORKSPACE@':e12,'@AES_WORKSPACE@':aes}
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
    checks={}
    def chk(name,ok,detail): checks[name]={'ok':bool(ok),'detail':detail}
    # source manifest
    man=json.loads((ROOT/'research/source-manifest.json').read_text(encoding='utf-8')); src_errs=[]
    entries=man.get('authority_sources',[])+man.get('lineage_sources',[])+man.get('aes_tool_evidence',[])
    bases=base_map()
    for ent in entries:
        base=bases.get(ent.get('base'))
        if base is None:
            src_errs.append('UNKNOWN_BASE_TOKEN:'+str(ent.get('path'))); continue
        p=base/ent['path']; b=p.read_bytes()
        if len(b)!=ent['bytes'] or SHA(b)!=ent['sha256'] or len(b.splitlines())!=ent['lines']: src_errs.append(str(p))
    chk('source_manifest_recompute',not src_errs,{'entries':len(entries),'mismatches':src_errs})
    # session inventory key counters
    inv=json.loads((ROOT/'research/session-inventory.json').read_text(encoding='utf-8')); by=inv['areas']
    expected={'source':(65,36542820),'資料庫/SWNF GENIE':(2953,407955505),'E12-CRE_Workspace/HY-LTK_Workspace':(5796,770325182),'SUNF-VNMCE V2.0-HMGF_Workspace':(0,0)}
    inv_errs=[]; inv_detail={}
    for rel,(n0,b0) in expected.items():
        n,b=count_dir(WORKSPACE/rel); stored=by.get(rel,{}); inv_detail[rel]={'files':n,'bytes':b,'expected':[n0,b0],'stored':[stored.get('files'),stored.get('bytes')]}
        if (n,b)!=(n0,b0) or (stored.get('files'),stored.get('bytes'))!=(n,b): inv_errs.append(rel)
    chk('session_inventory_recompute',not inv_errs,inv_detail)
    # schema v3 + examples
    schema_path=ROOT/'deliverables/contracts/sunf-hmgf-contract-v3.schema.json'; schema=json.loads(schema_path.read_text(encoding='utf-8')); ex_errs={}
    for ep in sorted((ROOT/'deliverables/contracts/examples').glob('*.json')):
        e=gate.validate_json_schema_subset(schema,json.loads(ep.read_text(encoding='utf-8')))
        if e: ex_errs[ep.name]=e
    defs=schema.get('$defs',{})
    all_v3=all((d.get('properties') or {}).get('schema_version',{}).get('const')==3 for d in defs.values())
    chk('strict_schema_v3_and_examples',len(defs)>=13 and all_v3 and not ex_errs,{'defs':len(defs),'all_schema_versions_3':all_v3,'examples':len(list((ROOT/'deliverables/contracts/examples').glob('*.json'))),'errors':ex_errs})
    # legacy alias gate examples
    alias_checks={}
    for ep in sorted((ROOT/'deliverables/contracts/examples').glob('example-legacy-alias-*.json')):
        alias_checks[ep.name]=gate.validate_legacy_alias(json.loads(ep.read_text(encoding='utf-8')))
    chk('legacy_alias_compatibility_only',bool(alias_checks) and all(not v for v in alias_checks.values()),alias_checks)
    # bundle
    bdir=ROOT/'bundle'; expected_files={'bundle.json','packs/PACK01.md','packs/PACK02.md','packs/PACK03.md','packs/PACK04.md','dag.tsv'}
    actual={p.relative_to(bdir).as_posix() for p in bdir.rglob('*') if p.is_file()}; bundle_meta=json.loads((bdir/'bundle.json').read_text(encoding='utf-8')); berr=[]
    if actual!=expected_files: berr.append(f'file_set:{sorted(actual)}')
    listed=[]; lines=[]
    for m in bundle_meta.get('members',[]):
        p=bdir/m['path']; listed.append(m['path'])
        if not p.is_file(): berr.append('missing:'+m['path']); continue
        b=p.read_bytes()
        if len(b)!=m['bytes'] or SHA(b)!=m['sha256']: berr.append('member_drift:'+m['path'])
        lines.append(f"{m['path']}\t{SHA(b)}\n")
    if set(listed)!=expected_files-{'bundle.json'}: berr.append('unlisted_or_missing_members')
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
            wps.append({'id':row['id'],'priority':row['priority'],'ontology_phase':row['ontology_phase'],'depends_on':deps,'exit_criteria':[row['exit_criteria']],'rollback':row['rollback']})
        dag_errs=gate.validate_work_packages(wps)
    except Exception as e: dag_errs=[f'parse:{e}']
    chk('bundle_dag_acyclic_ontology_phase',len(wps)==16 and not dag_errs,{'count':len(wps),'errors':dag_errs,'phases':sorted({p['ontology_phase'] for p in wps})})
    # JIT
    js=json.loads((ROOT/'research/jit-state.json').read_text(encoding='utf-8')); nodes=js.get('nodes',{}); jerr=[]
    for n in ['O0','O1','O2','O3','O4','O5','O6','O7','O8']:
        if nodes.get(n,{}).get('status')!='DONE': jerr.append(f'{n}:{nodes.get(n,{}).get("status")}')
    for n in ['O1b','O3b']:
        if nodes.get(n,{}).get('status')!='DONE': jerr.append(f'{n}_dynamic_branch_not_done')
    if js.get('status')!='COMPLETE': jerr.append('status_not_complete')
    if js.get('required_missing'): jerr.append('required_missing_nonempty')
    if js.get('gap_rounds',0)<1: jerr.append('no_real_gap_recorded')
    if js.get('triggered') is not True: jerr.append('O6_not_triggered')
    chk('jit_dynamic_dag_complete',not jerr,{'status':js.get('status'),'gap_rounds':js.get('gap_rounds'),'triggered':js.get('triggered'),'nodes':{k:v.get('status') for k,v in nodes.items()},'errors':jerr})
    # report audit
    ra=json.loads((ROOT/'research/report-audit.json').read_text(encoding='utf-8'))
    chk('ckrs_strict_report_audit',bool(ra.get('ok')) and not ra.get('missing_dimensions') and not ra.get('errors') and ra.get('explicit_file_locators',{}).get('invalid',[])==[] and ra.get('explicit_file_locators',{}).get('valid',0)>=3,{'ok':ra.get('ok'),'missing_dimensions':ra.get('missing_dimensions'),'locator_count':ra.get('locator_count'),'explicit_valid':ra.get('explicit_file_locators',{}).get('valid'),'errors':ra.get('errors',[])})
    ev=json.loads((ROOT/'deliverables/evaluation-arms.json').read_text(encoding='utf-8'))
    chk('evaluation_arms_all_not_run',[a.get('id') for a in ev.get('arms',[])]==['A0','A1','A2','A3','A4'] and all(a.get('status')=='NOT_RUN' for a in ev.get('arms',[])),{'arms':[{k:a.get(k) for k in ('id','status')} for a in ev.get('arms',[])]})
    # blueprint v3 content and anti-anchoring
    bp=bb.decode('utf-8'); required=['責任邊界','AES 1.0.0','Handoff','Effect','Readback','LKG','TQAEP','24','16','A0–A4','HOLD','GEN2_ONTOLOGY_V3','V5.5','crosswalk','Anti-anchoring']
    missing=[x for x in required if x not in bp]
    legacy_headings_forbidden=['## 7. 上位契約 IV｜ONE ECP／Native PEP 與 ONE TQAEP','### 12.3 HARNESS × LOOP 硬規則','### 2.3 MHC：共同運算契約，不是新型 Agent 框架']
    stale=[x for x in legacy_headings_forbidden if x in bp]
    aat=[f'AAT-{i:02d}' for i in range(1,11)]; missing_aat=[x for x in aat if x not in bp]
    chk('blueprint_v3_required_and_cleanroom',len(bb)>50000 and not missing and not stale and not missing_aat,{'bytes':len(bb),'lines':len(bp.splitlines()),'sha256':SHA(bb),'missing_tokens':missing,'legacy_primary_headings_present':stale,'missing_aat':missing_aat})
    result={'schema_version':3,'kind':'SUNF_HMGF_V3_VERIFY_RECEIPT','claim_scope':'TEST_ENV_ONLY','host_authenticity_verified':False,'formal_qualification':False,'ok':all(v['ok'] for v in checks.values()),'checks':checks,'limitations':['Structural and deterministic checks only.','Does not prove semantic truth, independent qualification, production SUNF behavior, Owner ACK, or GitHub readback.']}
    out=ROOT/'assurance/sunf-verify.json'; out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'ok':result['ok'],'failed':[k for k,v in checks.items() if not v['ok']],'receipt':'assurance/sunf-verify.json'},ensure_ascii=False,indent=2)); return 0 if result['ok'] else 1
if __name__=='__main__': raise SystemExit(main())

