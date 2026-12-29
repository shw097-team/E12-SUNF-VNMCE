#!/usr/bin/env python3
"""Bind the shadow delivery envelope to the finalized supply-v3 manifest."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import SESSION_DIR, sha256_file, utc_now, write_json

SUPPLY = SESSION_DIR / "supply-v3"
SHADOW = SESSION_DIR / "shadow"


def main() -> int:
    manifest_path = SUPPLY / "SUPPLY-MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    msha = sha256_file(manifest_path)
    env_path = SHADOW / "TRACK1-HANDOFF-ENVELOPE-V3.json"
    env = json.loads(env_path.read_text(encoding="utf-8"))
    before_sha = sha256_file(env_path)
    item_count = manifest["effective_count"]
    env["supply_manifest_sha256"] = msha
    env["manifest_sha256"] = msha
    env["subject_sha256"] = msha
    env["supply_receipt_sha256"] = sha256_file(SUPPLY / "SUPPLY-RECEIPT.json")
    env["item_count"] = item_count
    env["effective_count"] = item_count
    env["raw_valid_count"] = manifest["raw_valid_count"]
    env["effective_n"] = manifest["effective_n"]
    env["manifest_entry_count"] = len(manifest["entries"])
    env["adapter_digest"] = hashlib.sha256(f"{msha}:{item_count}".encode("utf-8")).hexdigest()
    env["binding_status"] = "BOUND_TO_FINAL_SUPPLY_V3_MANIFEST"
    env["intake_ready"] = True
    env["intake_blocked"] = False
    env["intake_blocking_reason"] = ""
    env["pending_fill_fields"] = []
    env["finalization"]["finalized"] = True
    env["finalization"]["finalized_at_utc"] = utc_now()
    env["finalization"]["steps"] = [
        "FINALIZED: all binding fields were filled from supply-v3/SUPPLY-MANIFEST.json raw bytes and top-level counts.",
        "Track1 intake must verify manifest_sha256 against raw manifest bytes and reject on mismatch.",
    ]
    env["notes"] = [
        "Final envelope bound to the finalized supply-v3 manifest; intake_ready=true and no placeholder remains.",
        "This envelope binds delivery only; Track2 does not measure shadows, intercept, or self-adjudicate false_block.",
    ]
    env["track3_baseline_reference"] = {
        "baseline_version": "baseline-v1.1",
        "pack_digest": "sha256:80472a081d961ea1f811ca2cc6c3e2aa1e59f8737e355a82b20b812dbc343a89",
        "reference_only": True,
        "provenance_only_172411_forbidden_as_spec": True,
    }
    env["concept_alignment_summary"] = manifest.get("concept_alignment_summary")
    env["shadow_only"] = True
    env["intake_does_not_run_shadow_measurement"] = True
    # No placeholder may remain.
    text = json.dumps(env, ensure_ascii=False, indent=2) + "\n"
    for bad in ("__PENDING", "{{"):
        if bad in text:
            raise RuntimeError(f"PLACEHOLDER_REMAINS:{bad}")
    write_json(env_path, env)
    after_sha = sha256_file(env_path)
    # Rewrite checksums for all shadow files except the checksum file itself.
    shas = []
    for p in sorted(SHADOW.rglob("*")):
        if p.is_file() and p.name != "SHA256SUMS.txt":
            shas.append(f"{sha256_file(p)}  {p.relative_to(SHADOW).as_posix()}")
    (SHADOW / "SHA256SUMS.txt").write_text("\n".join(shas) + "\n", encoding="utf-8", newline="\n")
    receipt = {
        "schema_version": 1,
        "kind": "E12_TRACK2_SHADOW_ENVELOPE_FINALIZATION_RECEIPT",
        "finalized_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "envelope_path": "shadow/TRACK1-HANDOFF-ENVELOPE-V3.json",
        "envelope_sha256_before": before_sha,
        "envelope_sha256_after": after_sha,
        "supply_manifest_path": "supply-v3/SUPPLY-MANIFEST.json",
        "supply_manifest_sha256": msha,
        "supply_receipt_sha256": env["supply_receipt_sha256"],
        "item_count": item_count,
        "effective_n": manifest["effective_n"],
        "adapter_digest": env["adapter_digest"],
        "intake_ready": True,
        "placeholder_remaining": False,
        "track2_does_not_run_shadow": True,
        "false_block_adjudication_authority": "TRACK1_OR_INDEPENDENT_NOT_TRACK2",
    }
    write_json(SHADOW / "ENVELOPE-FINALIZATION-RECEIPT.json", receipt)
    # Append a finalization note to README without rewriting historical narrative.
    readme = SHADOW / "README.md"
    if readme.is_file():
        note = (
            "\n\n## Finalization note (2026-12-29)\n\n"
            f"- Envelope finalized and bound to `supply-v3/SUPPLY-MANIFEST.json` sha256 `{msha}`.\n"
            f"- Item count `{item_count}`, effective_n `{manifest['effective_n']}`, intake_ready=true, no placeholders.\n"
            f"- Envelope sha256 after finalization: `{after_sha}`; receipt: `shadow/ENVELOPE-FINALIZATION-RECEIPT.json`.\n"
        )
        txt = readme.read_text(encoding="utf-8")
        if "Finalization note (2026-12-29)" not in txt:
            readme.write_text(txt + note, encoding="utf-8", newline="\n")
    print(json.dumps({
        "ok": True,
        "manifest_sha256": msha,
        "envelope_sha256": after_sha,
        "adapter_digest": env["adapter_digest"],
        "item_count": item_count,
        "effective_n": manifest["effective_n"],
        "intake_ready": True,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
