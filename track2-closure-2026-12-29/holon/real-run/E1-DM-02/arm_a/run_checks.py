#!/usr/bin/env python3
import json, sys, traceback
from pathlib import Path
import checks

results = []
for name, fn in checks.CHECKS:
    try:
        fn()
        results.append({"name": name, "ok": True})
    except Exception as exc:
        results.append({"name": name, "ok": False, "error": f"{type(exc).__name__}: {exc}"})
passed = sum(1 for r in results if r["ok"])
out = {"passed": passed, "total": len(results), "first_pass": passed == len(results), "results": results}
print(json.dumps(out, ensure_ascii=False, indent=2))
Path("check-result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
sys.exit(0 if passed == len(results) else 1)
