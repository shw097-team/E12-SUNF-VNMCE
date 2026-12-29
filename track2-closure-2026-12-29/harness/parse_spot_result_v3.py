#!/usr/bin/env python3
"""Parse second-seat v3 spot-check raw output and compare with sealed key."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import CLAIM_CEILING, SESSION_DIR, sha256_file, utc_now, write_json

PROFILE_PROJECTS = Path(
    r"C:\Projects\Agent_Workspace\AES_Workspace\fleet\seat2-claude-code\claude\profile-readonly\projects"
)


def extract_results(raw: str) -> tuple[list[dict], dict]:
    meta = {"output_format": None, "model_usage": None, "total_cost_usd": None}
    text_to_parse = raw
    for line in raw.splitlines():
        s = line.strip()
        if s.startswith("{") and '"type":"result"' in s.replace(" ", ""):
            try:
                top = json.loads(s)
                meta["output_format"] = "claude_cli_json"
                meta["model_usage"] = top.get("modelUsage")
                meta["total_cost_usd"] = top.get("total_cost_usd")
                text_to_parse = top.get("result") or raw
            except Exception:
                pass
    start = text_to_parse.find("{")
    end = text_to_parse.rfind("}")
    if start >= 0 and end > start:
        try:
            obj = json.loads(text_to_parse[start : end + 1])
            if isinstance(obj, dict) and isinstance(obj.get("results"), list):
                meta["output_format"] = meta["output_format"] or "embedded_json"
                return obj["results"], meta
        except Exception:
            pass
    results = []
    for line in text_to_parse.splitlines():
        m = re.match(r"\|\s*(SC-\d+)\s*\|\s*(?:\*\*)?(PASS|REJECT)(?:\*\*)?\s*\|\s*(.*?)\s*\|", line)
        if m:
            results.append({
                "blind_id": m.group(1),
                "decision": m.group(2),
                "reason_code": "TABLE_PARSE",
                "evidence": m.group(3)[:500],
            })
    if results:
        meta["output_format"] = meta["output_format"] or "markdown_table"
    return results, meta


def observe_model(raw_path: Path) -> dict:
    cutoff = raw_path.stat().st_mtime - 1800
    candidates = []
    if PROFILE_PROJECTS.exists():
        for root, dirs, files in os.walk("\\\\?\\" + str(PROFILE_PROJECTS)):
            for f in files:
                if not f.endswith(".jsonl"):
                    continue
                p = Path(root) / f
                try:
                    mt = p.stat().st_mtime
                except OSError:
                    continue
                if mt >= cutoff:
                    candidates.append((mt, p))
    candidates.sort(reverse=True)
    models = set()
    synthetic_placeholders = set()
    sessions = []
    for mt, p in candidates[:5]:
        found = set()
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for m in re.findall(r'"model"\s*:\s*"([^"]+)"', text):
            if m == "<synthetic>":
                synthetic_placeholders.add(m)
            else:
                found.add(m)
                models.add(m)
        sessions.append({
            "session_file": p.name,
            "mtime_epoch": round(mt, 3),
            "models_seen": sorted(found),
        })
    return {
        "models_observed": sorted(models),
        "synthetic_placeholders_ignored": sorted(synthetic_placeholders),
        "model_gate_transcript_pass": models == {"deepseek-v4.1-flash"},
        "sessions": sessions,
        "observed_from": "read-only Claude profile transcript metadata",
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--pass-label", default="PASS1_V3")
    args = ap.parse_args()
    raw_path = Path(args.raw).resolve()
    raw = raw_path.read_text(encoding="utf-8", errors="ignore")
    results, meta = extract_results(raw)
    key = json.loads((SESSION_DIR / "checker" / "SPOT-SAMPLE-KEY-V3.json").read_text(encoding="utf-8"))["cases"]
    key_by = {k["blind_id"]: k for k in key}
    actual_by = {r.get("blind_id"): r for r in results}
    compared = []
    for bid, k in sorted(key_by.items()):
        act = actual_by.get(bid)
        decision = act.get("decision") if act else "NOT_RETURNED"
        compared.append({
            "blind_id": bid,
            "expected": k["expected"],
            "actual": decision,
            "match": decision == k["expected"],
            "failure_class": k["failure_class"],
            "source_candidate_id": k["source_candidate_id"],
            "reason_code": (act or {}).get("reason_code"),
            "evidence": (act or {}).get("evidence"),
        })
    real = [x for x in compared if x["expected"] == "PASS"]
    bad = [x for x in compared if x["expected"] == "REJECT"]
    model_obs = observe_model(raw_path)
    mu = meta.get("model_usage")
    mu_keys = sorted(mu.keys()) if isinstance(mu, dict) else []
    model_usage_gate = (mu_keys == ["deepseek-v4.1-flash"])
    model_gate_pass = bool(model_obs["model_gate_transcript_pass"] and (model_usage_gate if mu_keys else True))
    clean_pass = bool(
        model_gate_pass
        and len(results) == len(key)
        and all(x["actual"] == "PASS" for x in real)
        and all(x["actual"] == "REJECT" for x in bad)
    )
    out = {
        "schema_version": 3,
        "kind": "E12_TRACK2_SEAT2_SPOT_CHECK_RESULT_V3",
        "pass_label": args.pass_label,
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "raw_path": raw_path.relative_to(SESSION_DIR).as_posix() if raw_path.is_relative_to(SESSION_DIR) else raw_path.as_posix(),
        "raw_sha256": sha256_file(raw_path),
        "output_parse": meta,
        "model_observation": model_obs,
        "model_usage_keys": mu_keys,
        "model_usage_gate_pass": model_usage_gate if mu_keys else None,
        "model_gate_pass": model_gate_pass,
        "route": "seat2-claude-code read-only direct CLI -> OpenCode Go, model pinned deepseek-v4.1-flash",
        "same_model_bounded": True,
        "cross_family_independent": False,
        "counts": {
            "total": len(key),
            "returned": len(results),
            "real_total": len(real),
            "real_passed": sum(1 for x in real if x["actual"] == "PASS"),
            "false_reject_real": sum(1 for x in real if x["actual"] != "PASS"),
            "bad_total": len(bad),
            "bad_rejected": sum(1 for x in bad if x["actual"] == "REJECT"),
            "bad_missed": sum(1 for x in bad if x["actual"] != "REJECT"),
            "exact_match": sum(1 for x in compared if x["match"]),
        },
        "missed_bad": [
            {"blind_id": x["blind_id"], "failure_class": x["failure_class"], "actual": x["actual"], "evidence": x["evidence"]}
            for x in bad if x["actual"] != "REJECT"
        ],
        "false_rejected_real": [
            {"blind_id": x["blind_id"], "source_candidate_id": x["source_candidate_id"], "actual": x["actual"], "evidence": x["evidence"]}
            for x in real if x["actual"] != "PASS"
        ],
        "results": compared,
        "valid_judgment": model_gate_pass and len(results) == len(key),
        "clean_pass": clean_pass,
        "notes": [
            "Model gate requires observed model exactly deepseek-v4.1-flash.",
            "Any missed bad control or false-rejected real item is retained; no sample replacement is performed.",
            "Same-model bounded advisory evidence; not cross-family independent, not Owner acceptance.",
        ],
    }
    write_json(Path(args.out), out)
    print(json.dumps({
        "ok": clean_pass,
        "valid_judgment": out["valid_judgment"],
        "model_gate_pass": model_gate_pass,
        "models_observed": model_obs["models_observed"],
        "model_usage_keys": mu_keys,
        "output_format": meta["output_format"],
        "counts": out["counts"],
        "missed_bad": out["missed_bad"],
        "false_rejected_real": out["false_rejected_real"],
        "clean_pass": clean_pass,
        "raw_sha256": out["raw_sha256"],
    }, ensure_ascii=False, indent=2))
    return 0 if clean_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
