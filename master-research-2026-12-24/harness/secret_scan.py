from __future__ import annotations
import json, re, sys, argparse, datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PATTERNS=[("github_pat",re.compile(r"github_pat_[A-Za-z0-9_]{25,}")), ("ghp_token",re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b")), ("aws_akid",re.compile(r"\bAKIA[0-9A-Z]{16}\b")), ("private_key",re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")), ("sk_key",re.compile(r"\bsk-[A-Za-z0-9]{24,}\b")), ("literal_secret_assignment",re.compile(r"(?i)(?:password|passwd|api[_-]?token|access[_-]?token|client[_-]?secret)\s*[:=]\s*['\"][^\s'\"]{12,}['\"]"))]
EXTS={'.md','.json','.jsonl','.txt','.py','.ps1','.yml','.yaml','.toml','.csv','.tsv','.html','.js'}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--out',default='assurance/secret-scan.json'); a=ap.parse_args()
 hits=[]; scanned=0; skipped=0
 for p in sorted(ROOT.rglob('*')):
  if not p.is_file(): continue
  rel=p.relative_to(ROOT).as_posix()
  if any(x in p.parts for x in ('.git','__pycache__')): continue
  if p.suffix.lower() not in EXTS: skipped+=1; continue
  if rel=='harness/secret_scan.py': skipped+=1; continue
  try: text=p.read_text(encoding='utf-8',errors='replace')
  except Exception: skipped+=1; continue
  scanned+=1
  for name,rx in PATTERNS:
   for m in rx.finditer(text):
    # never persist secret material, only redacted shape/locator
    hits.append({'file':rel,'line':text.count('\n',0,m.start())+1,'pattern':name,'match_length':len(m.group(0)),'preview':'[REDACTED]'})
 out={'schema_version':1,'kind':'LOCAL_SECRET_SCAN','created_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'ok':len(hits)==0,'scope':'text artifacts in this research repo only; .git and binary/db excluded','files_scanned':scanned,'files_skipped':skipped,'pattern_names':[n for n,_ in PATTERNS],'findings':hits,'claim_ceiling':'LOCAL_PATTERN_SCAN_ONLY'}
 o=ROOT/a.out; o.parent.mkdir(parents=True,exist_ok=True); o.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(out,ensure_ascii=False,indent=2)); return 0 if out['ok'] else 1
if __name__=='__main__': raise SystemExit(main())
