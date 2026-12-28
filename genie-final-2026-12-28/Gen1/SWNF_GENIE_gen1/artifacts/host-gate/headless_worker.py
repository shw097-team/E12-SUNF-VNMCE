#!/usr/bin/env python3
import hashlib, json, os, sys, time
from datetime import datetime, timezone

out_path, nonce = sys.argv[1], sys.argv[2]
started_utc = datetime.now(timezone.utc).isoformat()
heartbeats = []
for i in range(3):
    heartbeats.append({"i": i, "monotonic_ms": round(time.monotonic() * 1000, 3), "utc": datetime.now(timezone.utc).isoformat()})
    time.sleep(0.08)
body = {
    "schema": "SWNF-GEN1-HOST-HEADLESS-WORKER/1",
    "nonce": nonce,
    "pid": os.getpid(),
    "ppid": os.getppid(),
    "started_utc": started_utc,
    "finished_utc": datetime.now(timezone.utc).isoformat(),
    "heartbeats": heartbeats,
    "heartbeat_count": len(heartbeats),
    "stdin_attached": sys.stdin is not None,
    "stdout_isatty": bool(sys.stdout.isatty()) if sys.stdout else False,
    "stderr_isatty": bool(sys.stderr.isatty()) if sys.stderr else False,
    "user_input_requests": 0,
    "window_created": False,
    "network_used": False,
    "claim_ceiling": "TEST_ENV_ONLY",
}
raw = json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
body["receipt_sha256"] = hashlib.sha256(raw).hexdigest()
with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(json.dumps(body, ensure_ascii=False, indent=2) + "\n")
