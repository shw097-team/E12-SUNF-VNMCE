#!/usr/bin/env python3
import hashlib, json, os, subprocess, sys
from datetime import datetime, timezone

out_path, nonce = sys.argv[1], sys.argv[2]
child_code = (
    "import json,os,sys,subprocess;"
    "p=subprocess.run(['whoami','/groups','/fo','csv','/nh'],capture_output=True);"
    "open(sys.argv[1],'wb').write(p.stdout or b'')"
)
child_out = out_path + ".child-whoami.csv"
flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
p = subprocess.run([sys.executable, "-B", "-c", child_code, child_out], capture_output=True, text=True, creationflags=flags)
parent = subprocess.run(["whoami", "/groups", "/fo", "csv", "/nh"], capture_output=True)
body = {
    "schema": "SWNF-GEN1-HOST-UAC-PROBE/1",
    "nonce": nonce,
    "pid": os.getpid(),
    "child_exit": p.returncode,
    "parent_groups": (parent.stdout or b"").decode("mbcs", errors="replace"),
    "child_groups": open(child_out, "rb").read().decode("mbcs", errors="replace") if os.path.exists(child_out) else "",
    "elevation_api_used": False,
    "created_utc": datetime.now(timezone.utc).isoformat(),
}
raw = json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
body["receipt_sha256"] = hashlib.sha256(raw).hexdigest()
with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(json.dumps(body, ensure_ascii=False, indent=2, sort_keys=True).decode() if False else json.dumps(body, ensure_ascii=False, indent=2) + "\n")
