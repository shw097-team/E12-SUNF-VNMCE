from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent.parent
REPO = ROOT.parent

PRIOR_ROOTS = [
    WORKSPACE,
    WORKSPACE / "AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24" / "deliverables",
    WORKSPACE / "AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24",
    WORKSPACE / "AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24" / "harness",
    REPO / "e12-cre-kaf-blueprint-2026-12-25" / "deliverables",
    REPO / "e12-cre-kaf-blueprint-2026-12-25",
    REPO / "e12-cre-kaf-blueprint-2026-12-25" / "harness",
    REPO / "e12-cre-kaf-blueprint-2026-12-25" / "deliverables" / "contracts",
    REPO / "e12-cre-kaf-blueprint-2026-12-25" / "deliverables" / "contracts" / "examples",
    WORKSPACE / "E12-CRE_Workspace" / "HY-LTK_Workspace",
    ROOT,
]

FILES = [
    ("canonical_contract", "research/lanes/canonical_contract/claims.json"),
    ("sunf_intent", "research/lanes/sunf_intent/claims.json"),
    ("e12_intent", "research/lanes/e12_intent/claims.json"),
    ("lower_lineage", "research/lanes/lower_lineage/claims.json"),
    ("redteam_gap", "research/lanes/redteam_gap/claims.json"),
]

LOC_RE = re.compile(r"^(?P<path>.+?):(?P<a>\d+)(?:-(?P<b>\d+))?(?P<tail>.*)$")


def load_claims(rel: str) -> list[dict]:
    doc = json.loads((ROOT / rel).read_text(encoding="utf-8"))
    if isinstance(doc, list):
        return doc
    return doc.get("claims") or doc.get("items") or []


def check_locator(path_s: str, a: int, b: int | None, quote: str | None = None) -> tuple[bool, str]:
    p = WORKSPACE / path_s
    if not p.is_file():
        for base in PRIOR_ROOTS:
            cand = base / path_s
            if cand.is_file():
                p = cand
                break
    if not p.is_file():
        return False, "FILE_MISSING"
    try:
        lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    except Exception as exc:  # noqa: BLE001
        return False, "READ_ERROR:" + str(exc)
    end = b or a
    if a < 1 or end < a or a > len(lines):
        return False, f"RANGE_INVALID:{a}-{end}/max={len(lines)}"
    if end > len(lines):
        end = len(lines)
    if quote:
        q = quote.strip().strip("「」\"'`")
        if len(q) >= 4:
            body = "\n".join(lines[a - 1:end])
            if q not in body:
                return False, "QUOTE_NOT_IN_RANGE"
    return True, "OK"


def main() -> int:
    items = []
    errors = []
    for stream, rel in FILES:
        for c in load_claims(rel):
            cid = c.get("claim_id")
            checks = []
            locs = []
            # Schema A: source_file + line + quote
            stream_quote_ok = stream != "redteam_gap"
            if c.get("source_file") and c.get("line"):
                line_s = str(c["line"])
                parts = line_s.split("-")
                a = int(parts[0]); b = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else None
                ok, why = check_locator(c["source_file"], a, b, c.get("quote") if stream_quote_ok else None)
                locs.append(f"{c['source_file']}:{line_s}")
                checks.append({"locator": locs[-1], "ok": ok, "reason": why, "quote_checked": bool(c.get("quote")) and stream_quote_ok})
            # Schema B: evidence[] strings
            for ev in c.get("evidence") or []:
                if not isinstance(ev, str):
                    continue
                m = LOC_RE.match(ev)
                if not m:
                    continue
                path_s = m.group("path")
                a = int(m.group("a")); b = int(m.group("b")) if m.group("b") else None
                tail = m.group("tail") or ""
                qm = re.search(r"「([^」]{4,})」", tail)
                q = qm.group(1) if qm else None
                ok, why = check_locator(path_s, a, b, q if stream_quote_ok else None)
                locs.append(f"{path_s}:{m.group('a')}" + (f"-{b}" if b else ""))
                checks.append({"locator": locs[-1], "ok": ok, "reason": why, "quote_checked": bool(q) and stream_quote_ok})
            # Schema C: sources[] objects
            for src in c.get("sources") or []:
                if not isinstance(src, dict):
                    continue
                loc = src.get("locator") or ""
                m = LOC_RE.match(loc)
                if not m:
                    continue
                path_s = m.group("path")
                a = int(m.group("a")); b = int(m.group("b")) if m.group("b") else None
                q = src.get("quote")
                ok, why = check_locator(path_s, a, b, q if (isinstance(q, str) and stream_quote_ok) else None)
                locs.append(f"{path_s}:{m.group('a')}" + (f"-{b}" if b else ""))
                checks.append({"locator": locs[-1], "ok": ok, "reason": why, "quote_checked": bool(isinstance(q, str) and len(q.strip()) >= 4) and stream_quote_ok})
            failed = [x for x in checks if not x["ok"]]
            item = {
                "claim_id": cid,
                "stream": stream,
                "claim": c.get("claim") or c.get("statement") or "",
                "locators": locs,
                "checks": checks,
                "quote_check": "FAILED" if failed else ("PASSED" if checks else "NO_LOCATOR"),
                "errors": failed,
                "ceiling": c.get("ceiling") or c.get("status") or c.get("disposition") or "SOURCE_TEXT_ONLY",
                "residual_hold": c.get("residual_hold") or c.get("limitations") or "",
            }
            items.append(item)
            if failed:
                errors.append({"claim_id": cid, "stream": stream, "failed": failed})
    out = {
        "schema_version": 1,
        "kind": "GLOBAL_AUDIT_EVIDENCE_LEDGER",
        "claim_scope": "TEST_ENV_ONLY",
        "count": len(items),
        "verified": sum(1 for x in items if x["quote_check"] == "PASSED"),
        "no_locator": sum(1 for x in items if x["quote_check"] == "NO_LOCATOR"),
        "failed": sum(1 for x in items if x["quote_check"] == "FAILED"),
        "distinct_sources": len({l.split(":", 1)[0] for x in items for l in x["locators"]}),
        "errors": errors,
        "items": items,
    }
    p = ROOT / "research" / "evidence-ledger.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("count", "verified", "no_locator", "failed", "distinct_sources")}, ensure_ascii=False))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
