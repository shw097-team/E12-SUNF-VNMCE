#!/usr/bin/env python3
"""Collect thin-core build evidence and verify required files/hashes."""

from __future__ import annotations

import ast
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from swngenie.common import CLAIM_CEILING, read_json, sha256_file, utc_now, write_json  # noqa: E402
from swngenie.lafe import SeatRegistry, resident_budget  # noqa: E402

MAKER_ROOT = ROOT.parent.parent / "GENIE MAKER_Workspace" / "gen1"


def module_info(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    return {
        "path": str(path.relative_to(ROOT)).replace("\\", "/") if path.is_relative_to(ROOT) else str(path),
        "exists": path.exists(),
        "bytes": path.stat().st_size,
        "sha256": sha256_file(path),
        "lines": text.count("\n") + 1,
        "top_level_defs": sum(isinstance(n, (ast.FunctionDef, ast.ClassDef)) for n in tree.body),
    }


def evidence_summary(rel: str) -> dict[str, Any]:
    p = Path(rel) if Path(rel).is_absolute() else (ROOT / "evidence" / rel)
    if not p.exists():
        return {"exists": False, "path": f"evidence/{rel}"}
    try:
        d = read_json(p)
    except Exception:
        d = {}
    return {
        "exists": True,
        "path": f"evidence/{rel}",
        "sha256": sha256_file(p),
        "status": d.get("status") or d.get("result") or d.get("summary", {}).get("result") or "PRESENT",
    }


def main() -> int:
    core_modules = {
        "PAVE": module_info(ROOT / "src" / "swngenie" / "pave.py"),
        "IOEL": module_info(ROOT / "src" / "swngenie" / "ioel.py"),
        "CAME": module_info(ROOT / "src" / "swngenie" / "came.py"),
        "SPFR": module_info(ROOT / "src" / "swngenie" / "spfr.py"),
        "LAFE": module_info(ROOT / "src" / "swngenie" / "lafe.py"),
        "PAVE_GATE_HOST_AES": {
            **module_info(ROOT / "src" / "swngenie" / "gate.py"),
            "note": "support modules for Gen1 control plane",
        },
    }
    maker_modules = {}
    for name in ("intent.py", "registry.py", "sbb.py", "handoff.py", "compose.py", "primitives.py"):
        p = MAKER_ROOT / "maker" / name
        if p.exists():
            maker_modules[name] = {
                "path": str(p),
                "bytes": p.stat().st_size,
                "sha256": sha256_file(p),
            }
    selfchecks = {
        "pave": evidence_summary("pave/selfcheck.json"),
        "ioel": evidence_summary("ioel/selfcheck.json"),
        "came": evidence_summary("came/selfcheck.json"),
        "spfr": evidence_summary("spfr/selfcheck.json"),
        "lafe": evidence_summary("lafe/selfcheck.json"),
        "maker": evidence_summary(str(MAKER_ROOT / "evidence" / "maker-selfcheck.json")),
        "host_gate": evidence_summary("host-gate.json"),
        "gate_real": evidence_summary("gate-real/final.json"),
        "baseline": evidence_summary("extraction/baseline-v1.json"),
        "workorder": evidence_summary("workorder/result.json"),
    }
    seats = SeatRegistry()
    body = {
        "schema": "SWNF-GEN1-CORES-BUILD/1",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "new_build_count": 4,
        "new_build_names": ["PAVE", "IOEL", "CAME", "SPFR"],
        "lafe_first_seat_existing_codex_aes": True,
        "self_hosted_services": 0,
        "resident_budget": resident_budget(seats),
        "seats": seats.list_seats(),
        "core_modules": core_modules,
        "maker_modules": maker_modules,
        "selfchecks": selfchecks,
        "unit_test_note": "All module tests run by scripts/verify_all.py; see evidence/verification.json",
        "status": "PASS" if all(v["exists"] for v in core_modules.values()) and all(
            v.get("exists") for k, v in selfchecks.items() if k != "maker"
        ) else "FAIL",
    }
    write_json(ROOT / "evidence" / "cores-build.json", body)
    print(json.dumps({"status": body["status"], "resident_budget": body["resident_budget"], "core_modules": list(core_modules)}, ensure_ascii=False, indent=2))
    return 0 if body["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
