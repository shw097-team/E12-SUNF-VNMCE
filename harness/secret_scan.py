from __future__ import annotations
import json, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SKIP_DIRS={'.git','__pycache__','.pytest_cache'}
# Build sensitive markers without embedding real credential values.
patterns={
 'github_personal_token': re.compile(r'(?:gh'+r'p_|gh'+r'o_|gh'+r'u_|gh'+r's_|github_'+r'pat_)[A-Za-z0-9_]{20,}'),
 'private_key_block': re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----'),
 'github_credential_filename': re.compile(r'GITHUB-REPO_'+r'SHW097-4'),
 'bearer_header': re.compile(r'Authorization\s*:\s*Bearer\s+[A-Za-z0-9_.\-]{12,}', re.I),
 'aws_secret_key_assignment': re.compile(r'AWS_'+r'SECRET_ACCESS_KEY\s*[=:]\s*[A-Za-z0-9/+=]{16,}'),
}
def main():
    findings=[]; scanned=0; skipped_binary=0
    for p in sorted(ROOT.rglob('*')):
        if any(part in SKIP_DIRS for part in p.parts): continue
        if not p.is_file(): continue
        rel=p.relative_to(ROOT).as_posix()
        if rel=='assurance/secret-scan.json': continue
        b=p.read_bytes()
        if b'\x00' in b[:4096]: skipped_binary+=1; continue
        scanned+=1
        try: text=b.decode('utf-8-sig')
        except UnicodeDecodeError: skipped_binary+=1; continue
        for name,rx in patterns.items():
            for m in rx.finditer(text):
                line=text.count('\n',0,m.start())+1
                findings.append({'file':rel,'line':line,'pattern':name,'match_sha256_prefix':__import__('hashlib').sha256(m.group(0).encode()).hexdigest()[:12]})
    out={'schema_version':1,'kind':'SecretScanReceipt','claim_scope':'LOCAL_PRE_PUSH_SCAN_ONLY','ok':not findings,'scanned_text_files':scanned,'skipped_binary_or_nonutf8_files':skipped_binary,'findings':findings,'limitations':['Pattern scan only; does not prove absence of secrets or replace platform push protection.']}
    (ROOT/'assurance'/'secret-scan.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(out,ensure_ascii=False,indent=2))
    return 0 if out['ok'] else 1
if __name__=='__main__': raise SystemExit(main())
