from __future__ import annotations
import hashlib, json, subprocess
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'MANIFEST.json'
DYNAMIC=[
 {'path':'assurance/github/remote-readback.json','reason':'Post-push readback receipt; refreshed by final metadata commit.'},
 {'path':'assurance/github/final-readback.json','reason':'Final closeout readback chain; verify with live Git object and file hash.'},
]
SKIP={'.git','__pycache__','.pytest_cache'}
def sha(b): return hashlib.sha256(b).hexdigest()
def gith(): 
    try: return subprocess.check_output(['git','-C',str(ROOT.parent),'rev-parse','HEAD'],text=True,stderr=subprocess.DEVNULL).strip()
    except Exception: return None
def lifecycle(rel):
    if rel in ('.gitattributes','.gitignore'): return 'REPOSITORY_CONFIG'
    if rel.startswith('deliverables/'): return 'PROMOTED_SESSION_PRIMARY'
    if rel.startswith('bundle/'): return 'PROMOTED_SESSION_PRIMARY'
    if rel.startswith('harness/'): return 'PROMOTED_CURRENT_VERIFICATION_HARNESS'
    if rel.startswith('control/'): return 'CONTROL_RECORD_OR_LEDGER'
    if rel in ('README.md','PLAN.md','CLOSEOUT.md','HANDOFF.md'): return 'SESSION_DOCUMENT'
    if rel.startswith('assurance/fresh-review'): return 'INDEPENDENT_REVIEW_RECORD'
    if rel.startswith('assurance/toolchain/'): return 'CURRENT_TOOLCHAIN_RECEIPT'
    if rel.startswith('assurance/'): return 'CURRENT_ASSURANCE_RECEIPT'
    if rel.startswith('evidence/'): return 'CURRENT_COMMAND_RECEIPT'
    if rel.startswith('research/lanes/'): return 'SUPPORTING_LANE_EVIDENCE'
    if rel.startswith('research/searches/'): return 'SUPPORTING_RETRIEVAL_EVIDENCE'
    if rel.startswith('research/inputs/'): return 'INHERITED_OR_SUPERSEDED_INPUT'
    if rel in ('research/research-report.md','research/jit-state.json','research/report-audit.json','research/evidence-ledger.json'): return 'PROMOTED_CURRENT_RESEARCH_RECORD'
    return 'RESEARCH_SUPPORT'
def main():
    dyn={x['path'] for x in DYNAMIC}; entries=[]
    for p in sorted(ROOT.rglob('*')):
        if not p.is_file(): continue
        rel=p.relative_to(ROOT).as_posix()
        if any(part in SKIP for part in p.relative_to(ROOT).parts): continue
        if rel in ('MANIFEST.json',) or rel in dyn: continue
        b=p.read_bytes(); entries.append({'path':rel,'bytes':len(b),'sha256':sha(b),'lifecycle':lifecycle(rel)})
    counts={}
    for e in entries: counts[e['lifecycle']]=counts.get(e['lifecycle'],0)+1
    scan=json.loads((ROOT/'assurance/secret-scan.json').read_text(encoding='utf-8'))
    v=json.loads((ROOT/'assurance/e12-verify.json').read_text(encoding='utf-8'))
    obj={'schema_version':1,'kind':'E12_CRE_KAF_MAIN_MANIFEST','generated_at':datetime.now(timezone.utc).isoformat(),'repo':'shw097-team/E12-SUNF-VNMCE','branch':'main','subdirectory':'e12-cre-kaf-blueprint-2026-12-25','local_designated_folder':'AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/e12-cre-kaf-blueprint-2026-12-25','base_head_before_publish_commit':gith(),'scope':'All files under session root except MANIFEST.json itself and dynamic GitHub readback receipts.','self_exclusion_note':'MANIFEST.json is excluded because a file cannot contain its own stable sha256. Dynamic receipts are checked live after push.','dynamic_receipts':DYNAMIC,'file_count':len(entries),'total_bytes':sum(e['bytes'] for e in entries),'lifecycle_counts':dict(sorted(counts.items())),'secret_scan':{'ok':scan.get('ok'),'claim_scope':scan.get('claim_scope'),'findings':len(scan.get('findings',[])),'receipt':'assurance/secret-scan.json'},'verification':{'ok':v.get('ok'),'checks_passed':v.get('checks_passed'),'checks_total':v.get('checks_total'),'receipt':'assurance/e12-verify.json','claim_ceiling':'TEST_ENV_ONLY'},'files':entries}
    OUT.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'ok':True,'manifest':'MANIFEST.json','file_count':len(entries),'total_bytes':obj['total_bytes'],'lifecycle_counts':obj['lifecycle_counts'],'manifest_sha256':sha(OUT.read_bytes())},ensure_ascii=False))
    return 0
if __name__=='__main__': raise SystemExit(main())
