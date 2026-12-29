#!/usr/bin/env python3
"""Single entrypoint for the temporary E12 Track 2 decode scaffold.

Commands:
  version
  decode-span --profile P-B01 --mechanism NON_EQUIVALENCE_GUARD \
              --source-file source/...md --line 213 --out-dir <dir> [--ledger <jsonl>]
  verify-item --item <item.json>
  verify-supply --manifest <SUPPLY-MANIFEST.json>
  verify-ledger [--ledger <jsonl>]
  verify-value-field
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scaffold.common import (  # noqa: E402
    CLAIM_CEILING,
    SESSION_DIR,
    canonical_json,
    sha256_file,
    sha256_text,
    utc_now,
    write_json,
)
from scaffold.decode_pipeline import build_item  # noqa: E402
from scaffold.receipt_ledger import append_receipt, verify_receipt_chain  # noqa: E402
from scaffold.semantic_gate import GATE_VERSION, gate_item  # noqa: E402

SCAFFOLD_VERSION = "E12-TRACK2-SCAFFOLD/3.0.0"


def _print(obj, code: int = 0) -> int:
    print(json.dumps(obj, ensure_ascii=False, indent=2))
    return code


def cmd_version(_args) -> int:
    return _print({
        "ok": True,
        "scaffold_version": SCAFFOLD_VERSION,
        "gate_version": GATE_VERSION,
        "claim_ceiling": CLAIM_CEILING,
        "owner_acceptance": "PENDING_OWNER",
        "authority_granted": False,
        "release_eligible": False,
        "entrypoint": "scaffold/cli.py",
    })


def cmd_decode_span(args) -> int:
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    ledger_path = Path(args.ledger).resolve() if args.ledger else out_dir / "receipts.jsonl"
    item = build_item(
        sequence=args.seq,
        profile_id=args.profile,
        mechanism_id=args.mechanism,
        source_file=args.source_file,
        start_line=args.line,
        end_line=args.end_line or args.line,
    )
    gate = gate_item(item)
    item_path = out_dir / f"{item['supply_id']}_{item['candidate_id']}.json"
    gate_path = out_dir / f"{item['candidate_id']}-gate.json"
    write_json(item_path, item)
    write_json(gate_path, gate)
    receipt = append_receipt(
        "DECODE_SPAN_E2E",
        item["candidate_id"],
        {
            "candidate_id": item["candidate_id"],
            "gate_final_verdict": gate["final_verdict"],
            "core_verdict": gate["core_verdict"],
            "overlap_axes": {
                k: gate["overlap_axes"][k]["status"]
                for k in ("book_self_consistent", "e12_cross_book", "sunf_hmgf_overlap")
            },
            "plus1_status": gate["plus1"].get("status"),
            "input_digest": gate["input_digest"],
            "output_digest": gate["output_digest"],
            "item_sha256": sha256_file(item_path),
            "gate_sha256": sha256_file(gate_path),
        },
        path=ledger_path,
    )
    receipt_path = out_dir / f"{item['candidate_id']}-receipt.json"
    write_json(receipt_path, receipt)
    chain = verify_receipt_chain(ledger_path)
    return _print({
        "ok": gate["final_verdict"] == "FINAL_PASS" and chain["ok"],
        "candidate_id": item["candidate_id"],
        "final_verdict": gate["final_verdict"],
        "core_verdict": gate["core_verdict"],
        "overlap_axes": gate["overlap_axes"],
        "plus1": gate["plus1"],
        "item_path": item_path.as_posix(),
        "gate_path": gate_path.as_posix(),
        "receipt_path": receipt_path.as_posix(),
        "ledger_path": ledger_path.as_posix(),
        "ledger_chain": chain,
    }, 0 if gate["final_verdict"] == "FINAL_PASS" and chain["ok"] else 1)


def cmd_verify_item(args) -> int:
    item = json.loads(Path(args.item).read_text(encoding="utf-8"))
    res = gate_item(item)
    return _print({"ok": res["final_verdict"] == "FINAL_PASS", "gate": res}, 0 if res["final_verdict"] == "FINAL_PASS" else 1)


def cmd_verify_supply(args) -> int:
    manifest_path = Path(args.manifest).resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    session_root = manifest_path.parents[1] if manifest_path.parent.name.startswith("supply-") else SESSION_DIR
    errors = []
    checked = []
    for entry in manifest.get("entries", []):
        ip = session_root / entry["item_path"]
        gp = session_root / entry["gate_result_path"]
        if not ip.is_file() or sha256_file(ip) != entry["item_sha256"]:
            errors.append(f"ITEM_HASH:{entry['candidate_id']}")
            continue
        if not gp.is_file() or sha256_file(gp) != entry["gate_result_sha256"]:
            errors.append(f"GATE_HASH:{entry['candidate_id']}")
            continue
        item = json.loads(ip.read_text(encoding="utf-8"))
        gate = gate_item(item)
        if gate["final_verdict"] != "FINAL_PASS":
            errors.append(f"GATE_REJECT:{entry['candidate_id']}:{gate['codes']}")
        if gate["output_digest"] != json.loads(gp.read_text(encoding="utf-8")).get("output_digest"):
            errors.append(f"GATE_OUTPUT_DIGEST:{entry['candidate_id']}")
        checked.append(entry["candidate_id"])
    ledger = session_root / "ledger" / "RECEIPTS.jsonl"
    chain = verify_receipt_chain(ledger)
    if not chain["ok"]:
        errors.append(f"LEDGER:{chain['code']}")
    quotes = [e["quote_sha256"] for e in manifest.get("entries", [])]
    if len(quotes) != len(set(quotes)):
        errors.append("DUPLICATE_QUOTES")
    result = {
        "ok": not errors,
        "manifest": manifest_path.as_posix(),
        "manifest_sha256": sha256_file(manifest_path),
        "entries_checked": len(checked),
        "effective_count_declared": manifest.get("effective_count"),
        "unique_quotes": len(set(quotes)),
        "ledger_chain": chain,
        "errors": errors,
    }
    return _print(result, 0 if not errors else 1)


def cmd_verify_ledger(args) -> int:
    path = Path(args.ledger).resolve() if args.ledger else SESSION_DIR / "ledger" / "RECEIPTS.jsonl"
    chain = verify_receipt_chain(path)
    return _print({"ok": chain["ok"], "chain": chain}, 0 if chain["ok"] else 1)


def cmd_verify_value_field(_args) -> int:
    from scaffold.profile_policy_kernel import enforce_value_field
    items_path = SESSION_DIR / "supply-v3" / "items"
    items = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(items_path.glob("SUP-V3-E12-*.json"))]
    bad = []
    applicable = 0
    for it in items:
        if it.get("value_field_guard", {}).get("applicable") is True:
            applicable += 1
        r = enforce_value_field(it)
        if not r["ok"]:
            bad.append({"candidate_id": it.get("candidate_id"), "code": r["code"], "detail": r["detail"]})
    return _print({
        "ok": not bad,
        "items": len(items),
        "applicable_value_field_items": applicable,
        "violations": bad,
        "claim_ceiling": CLAIM_CEILING,
    }, 0 if not bad else 1)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="E12 Track 2 decode scaffold CLI (TEST_ENV_ONLY)")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("version").set_defaults(fn=cmd_version)
    ds = sub.add_parser("decode-span")
    ds.add_argument("--profile", required=True)
    ds.add_argument("--mechanism", required=True)
    ds.add_argument("--source-file", required=True)
    ds.add_argument("--line", type=int, required=True)
    ds.add_argument("--end-line", type=int)
    ds.add_argument("--seq", type=int, default=999)
    ds.add_argument("--out-dir", required=True)
    ds.add_argument("--ledger")
    ds.set_defaults(fn=cmd_decode_span)
    vi = sub.add_parser("verify-item")
    vi.add_argument("--item", required=True)
    vi.set_defaults(fn=cmd_verify_item)
    vs = sub.add_parser("verify-supply")
    vs.add_argument("--manifest", required=True)
    vs.set_defaults(fn=cmd_verify_supply)
    vl = sub.add_parser("verify-ledger")
    vl.add_argument("--ledger")
    vl.set_defaults(fn=cmd_verify_ledger)
    vf = sub.add_parser("verify-value-field")
    vf.set_defaults(fn=cmd_verify_value_field)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.fn(args))
    except Exception as exc:
        print(json.dumps({
            "ok": False,
            "code": "FAIL_CLOSED_CLI_ERROR",
            "error_type": type(exc).__name__,
            "error": str(exc),
            "claim_ceiling": CLAIM_CEILING,
            "authority_granted": False,
        }, ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
