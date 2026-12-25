from __future__ import annotations
import hashlib, json
from datetime import datetime, timezone
from pathlib import Path
SESSION = Path(__file__).resolve().parents[1]
ROOT = SESSION.parent
SESSION_NAME = SESSION.name
SKIP_PARTS = {'.git', '__pycache__', '.pytest_cache'}
EXCLUDED = {
    'MANIFEST.json',
    'assurance/github/remote-readback.json',
    'assurance/github/final-readback.json',
    f'{SESSION_NAME}/assurance/github/remote-readback.json',
    f'{SESSION_NAME}/assurance/github/final-readback.json',
}
DYNAMIC = [
    {'path':'assurance/github/remote-readback.json','reason':'Root v3 post-push readback receipt; verify live Git object.'},
    {'path':'assurance/github/final-readback.json','reason':'Root v3 final closeout readback; verify live Git object.'},
    {'path':f'{SESSION_NAME}/assurance/github/remote-readback.json','reason':'E12 session content-push readback receipt; dynamic and excluded from main manifest.'},
    {'path':f'{SESSION_NAME}/assurance/github/final-readback.json','reason':'E12 session final readback receipt; dynamic and excluded from main manifest.'},
]
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
    root_manifest = ROOT/'MANIFEST.json'
    old = json.loads(root_manifest.read_text(encoding='utf-8')) if root_manifest.is_file() else {}
    old_map = {e['path']: e.get('lifecycle','RESEARCH_SUPPORT') for e in old.get('files',[])}
    sm_path = SESSION/'MANIFEST.json'
    sm = json.loads(sm_path.read_text(encoding='utf-8'))
    sm_map = {e['path']: e.get('lifecycle','RESEARCH_SUPPORT') for e in sm.get('files',[])}
    entries=[]
    for p in sorted(ROOT.rglob('*')):
        if not p.is_file(): continue
        rel=p.relative_to(ROOT).as_posix()
        if any(part in SKIP_PARTS for part in p.relative_to(ROOT).parts): continue
        if rel in EXCLUDED: continue
        b=p.read_bytes()
        if rel == f'{SESSION_NAME}/MANIFEST.json':
            lifecycle='SESSION_MANIFEST'
        elif rel.startswith(SESSION_NAME+'/'):
            lifecycle=sm_map.get(rel[len(SESSION_NAME)+1:], 'SESSION_SUPPORT')
        else:
            lifecycle=old_map.get(rel, 'SESSION_DOCUMENT' if rel=='README.md' else 'REPO_SUPPORT')
        entries.append({'path':rel,'bytes':len(b),'sha256':sha(b),'lifecycle':lifecycle})
    counts={}
    for e in entries: counts[e['lifecycle']]=counts.get(e['lifecycle'],0)+1
    obj=dict(old)
    obj.update({
      'schema_version':1,
      'kind':old.get('kind','SUNF_HMGF_V3_MAIN_MANIFEST'),
      'manifest_revision':2,
      'generated_at':datetime.now(timezone.utc).isoformat(),
      'repo':'shw097-team/E12-SUNF-VNMCE',
      'branch':'main',
      'scope':'All files in repo main working tree except root MANIFEST.json and the four dynamic GitHub readback receipts listed below. Additively includes v3 baseline, master-research-2026-12-24 and e12-cre-kaf-blueprint-2026-12-25.',
      'self_exclusion_note':'Root MANIFEST.json is excluded because a file cannot contain its own stable sha256. Dynamic readback receipts are verified live after push.',
      'dynamic_receipts':DYNAMIC,
      'file_count':len(entries),
      'total_bytes':sum(e['bytes'] for e in entries),
      'lifecycle_counts':dict(sorted(counts.items())),
      'included_sessions':[
        {'id':'sunf-hmgf-v3','path':'.','status':'PROMOTED_SESSION_BASELINE','manifest':'MANIFEST.json (repo root, excluding self and dynamic receipts)'},
        {'id':'master-research-2026-12-24','path':'master-research-2026-12-24/','status':'PROMOTED_SESSION_PRIMARY','manifest':'master-research-2026-12-24/research/delivery-manifest.json'},
        {'id':'e12-cre-kaf-blueprint-2026-12-25','path':f'{SESSION_NAME}/','status':'PROMOTED_SESSION_PRIMARY','manifest':f'{SESSION_NAME}/MANIFEST.json','manifest_sha256':sha(sm_path.read_bytes()),'manifest_file_count':sm.get('file_count')},
      ],
      'promotion_summary':{
        'ref':'control/output-promotion-ledger.json',
        'hygiene_ref':'control/hygiene-ledger.json',
        'closeout_ref':f'{SESSION_NAME}/CLOSEOUT.md',
        'handoff_ref':f'{SESSION_NAME}/HANDOFF.md',
        'accepted_session_deliverables_promoted':True,
        'accepted_items_stranded_in_tmp_or_candidate_layer':False,
        'e12_session_path':f'{SESSION_NAME}/',
        'formal_product_status_unchanged':'CANDIDATE / HOLD / FAIL-CLOSED'
      },
      'files':entries,
    })
    root_manifest.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'ok':True,'manifest':'MANIFEST.json','file_count':len(entries),'total_bytes':obj['total_bytes'],'lifecycle_counts':obj['lifecycle_counts'],'included_sessions':[x['path'] for x in obj['included_sessions']],'manifest_sha256':sha(root_manifest.read_bytes())},ensure_ascii=False))
if __name__=='__main__': raise SystemExit(main())
