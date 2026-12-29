#!/usr/bin/env python3
"""Pin the real consumer symbols/components used by Supply v2."""
from __future__ import annotations

import importlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import (  # noqa: E402
    CLAIM_CEILING,
    SESSION_DIR,
    local_now,
    sha256_file,
    utc_now,
    write_json,
)

SUPPLY_ITEMS = SESSION_DIR / "supply-v2" / "items"
OUT = SESSION_DIR / "scaffold" / "CONSUMER-REGISTRY.json"
MODULES = [
    "scaffold.profile_policy_kernel",
    "scaffold.span_semantics",
    "scaffold.governance_kernels",
]


def main() -> int:
    items = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(SUPPLY_ITEMS.glob("SUP-V2-E12-*.json"))]
    used = Counter((it["consumer"]["module"], it["consumer"]["symbol"]) for it in items)
    declared = []
    for mod_name in MODULES:
        mod = importlib.import_module(mod_name)
        caps = getattr(mod, "CONSUMER_CAPABILITIES", {})
        for sym, cap in caps.items():
            fn = getattr(mod, sym)
            caps_list = [cap] if isinstance(cap, str) else list(cap)
            declared.append({
                "module": mod_name,
                "symbol": sym,
                "callable": callable(fn),
                "capabilities": caps_list,
                "component_slot": "SCAFFOLD_POLICY_KERNEL" if mod_name.endswith("profile_policy_kernel") else "SCAFFOLD_INTERFACE",
                "component_version": "E12-TRACK2-SCAFFOLD/2.0.0",
                "interface": f"{mod_name}.{sym}",
                "path": (SESSION_DIR / "scaffold" / (mod_name.split(".")[-1] + ".py")).relative_to(SESSION_DIR).as_posix(),
                "pin_sha256": sha256_file(SESSION_DIR / "scaffold" / (mod_name.split(".")[-1] + ".py")),
                "used_by_supply_count": used.get((mod_name, sym), 0),
            })
    used_keys = {(it["consumer"]["module"], it["consumer"]["symbol"]) for it in items}
    declared_keys = {(d["module"], d["symbol"]) for d in declared}
    missing = sorted(f"{m}.{s}" for m, s in used_keys - declared_keys)
    capability_ok = all(d["callable"] and d["capabilities"] and d["pin_sha256"] for d in declared)
    doc = {
        "schema_version": 2,
        "kind": "E12_TRACK2_V2_CONSUMER_REGISTRY",
        "generated_at_utc": utc_now(),
        "generated_at_local": local_now(),
        "claim_ceiling": CLAIM_CEILING,
        "role": "temporary_local_scaffold_only_not_second_runtime_or_registry",
        "consumer_count_declared": len(declared),
        "consumer_count_used_by_supply": len(used_keys),
        "all_used_consumers_declared": not missing,
        "missing_used_consumers": missing,
        "all_callable_and_pinned": capability_ok,
        "external_fabric_writes": 0,
        "consumers": sorted(declared, key=lambda x: x["interface"]),
    }
    write_json(OUT, doc)
    print(json.dumps({
        "ok": not missing and capability_ok,
        "declared": len(declared),
        "used": len(used_keys),
        "missing": missing,
    }, ensure_ascii=False, indent=2))
    return 0 if not missing and capability_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
