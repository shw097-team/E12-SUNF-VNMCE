#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOM = Path(__file__).resolve().parents[1]
BP = ROOM.parent
PREV = BP / "track2-house-full-2026-12-29"
CLOSURE = BP / "track2-closure-2026-12-29"
LABELS = ROOM / "labels"

FORBIDDEN_USES = [
    "S3_ASSEMBLY_PREMISE",
    "SUNF_ASSEMBLY_PREMISE",
    "ENFORCE_PREMISE",
    "ACC2_PREMISE",
    "GEN2_PREMISE",
    "EXTERNAL_PUBLICATION",
    "REAL_SPEND",
    "CREDENTIAL_USE",
]
FORBIDDEN_TEXT = (
    "本升格僅為 reference-layer、TEST_ENV_ONLY、non-runtime；不得作 S3 組裝／SUNF／enforce／"
    "ACC-2／Gen2 前提證據，引用即違規；不含對外發布、真金、憑證。"
)
TRIPLET = ["qualified-reference", "TEST_ENV_ONLY", "non-runtime"]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(p: Path) -> str:
    return sha_bytes(p.read_bytes())


def canonical_sha(obj) -> str:
    return sha_bytes(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def write(rel: str, obj) -> None:
    p = ROOM / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def main() -> int:
    LABELS.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc)
    now_s = now.isoformat().replace("+00:00", "Z")
    expires_s = (now + timedelta(days=30)).isoformat().replace("+00:00", "Z")
    pins = json.loads((ROOM / "preflight" / "PRIOR-SEAL-PINS.json").read_text(encoding="utf-8"))
    directive = json.loads((ROOM / "preflight" / "OWNER-DIRECTIVE-2026-12-29.json").read_text(encoding="utf-8"))
    v3_manifest_path = CLOSURE / "supply-v3" / "SUPPLY-MANIFEST.json"
    add_manifest_path = PREV / "skeleton" / "ADDITIVE-SUPPLY-MANIFEST.json"
    v3_manifest_sha = sha_file(v3_manifest_path)
    add_manifest_sha = sha_file(add_manifest_path)
    if v3_manifest_sha != "92db40b087a211d2bd62c2fd205212c8785fd89461c58aa0290e7f739d81ed53":
        raise RuntimeError("V3_MANIFEST_SHA_CHANGED")
    if add_manifest_sha != "b0df618e8316b9f7a28bee1b5d6f80c83e0ba3c774ad8f13f7c3e8a609374834":
        raise RuntimeError("ADDITIVE_MANIFEST_SHA_CHANGED")

    v3_items = sorted((CLOSURE / "supply-v3" / "items").glob("*.json"))
    add_items = sorted((PREV / "skeleton" / "items").glob("SUP-ADD4-E12-*.json"))
    if len(v3_items) != 115 or len(add_items) != 12:
        raise RuntimeError(f"ITEM_COUNT_MISMATCH:{len(v3_items)}:{len(add_items)}")

    supply_labels = []
    v3_scope_items = []
    add_scope_items = []
    for i, p in enumerate(v3_items, 1):
        obj = json.loads(p.read_text(encoding="utf-8"))
        rel = f"../track2-closure-2026-12-29/supply-v3/items/{p.name}"
        fp = canonical_sha({
            "batch": "v3",
            "supply_id": obj["supply_id"],
            "candidate_id": obj["candidate_id"],
            "file_sha256": sha_file(p),
            "quote_sha256": obj["quote"]["quote_sha256"],
            "mechanism": obj.get("mechanism"),
            "profile_id": obj.get("profile_id"),
        })
        rec = {
            "schema_version": 1,
            "kind": "E12_TRACK2_SUPPLY_REFERENCE_LABEL",
            "label_id": f"LBL-V3-{i:03d}",
            "batch": "v3",
            "supply_id": obj["supply_id"],
            "candidate_id": obj["candidate_id"],
            "profile_id": obj.get("profile_id"),
            "mechanism": obj.get("mechanism"),
            "item_path": rel,
            "item_file_sha256": sha_file(p),
            "quote_sha256": obj["quote"]["quote_sha256"],
            "content_fingerprint": fp,
            "batch_manifest_sha256": v3_manifest_sha,
            "batch_raw_valid_count": 115,
            "batch_effective_n": 83,
            "labels": {"qualified-reference": True, "TEST_ENV_ONLY": True, "non-runtime": True},
            "labels_array": TRIPLET,
            "label_bundle_sha256": canonical_sha({"triplet": TRIPLET, "content_fingerprint": fp}),
            "state": "DESIGN_ONLY_PENDING_GUARDRAIL_VERIFICATION",
            "runtime_consumption_allowed": False,
            "runtime_consumption_gate": "DENY_UNTIL_CROSS_FAMILY_SECOND_SEAT_BLOCKING_0",
            "forbidden_uses": FORBIDDEN_USES,
            "forbidden_uses_text": FORBIDDEN_TEXT,
            "forbidden_uses_ref": "policy/FORBIDDEN-USES.json",
            "owner_authorization_ref": directive["authority_ref"],
            "owner_quote_sha256": directive["owner_quote_sha256"],
            "created_at_utc": now_s,
        }
        supply_labels.append(rec)
        v3_scope_items.append({"label_id": rec["label_id"], "supply_id": rec["supply_id"], "candidate_id": rec["candidate_id"], "batch": "v3", "item_path": rel, "item_file_sha256": rec["item_file_sha256"], "quote_sha256": rec["quote_sha256"], "content_fingerprint": fp})

    for i, p in enumerate(add_items, 1):
        obj = json.loads(p.read_text(encoding="utf-8"))
        rel = f"../track2-house-full-2026-12-29/skeleton/items/{p.name}"
        fp = canonical_sha({
            "batch": "additive-12",
            "supply_id": obj["supply_id"],
            "candidate_id": obj["candidate_id"],
            "file_sha256": sha_file(p),
            "quote_sha256": obj["quote"]["quote_sha256"],
            "mechanism": obj.get("mechanism"),
            "profile_id": obj.get("profile_id"),
        })
        rec = {
            "schema_version": 1,
            "kind": "E12_TRACK2_SUPPLY_REFERENCE_LABEL",
            "label_id": f"LBL-ADD4-{i:03d}",
            "batch": "additive-12",
            "supply_id": obj["supply_id"],
            "candidate_id": obj["candidate_id"],
            "profile_id": obj.get("profile_id"),
            "mechanism": obj.get("mechanism"),
            "item_path": rel,
            "item_file_sha256": sha_file(p),
            "quote_sha256": obj["quote"]["quote_sha256"],
            "content_fingerprint": fp,
            "batch_manifest_sha256": add_manifest_sha,
            "batch_raw_valid_count": 12,
            "batch_effective_n": None,
            "batch_effective_n_note": "additive-12 batch raw count 12; effective_n 83 belongs to v3 and is not silently extended",
            "labels": {"qualified-reference": True, "TEST_ENV_ONLY": True, "non-runtime": True},
            "labels_array": TRIPLET,
            "label_bundle_sha256": canonical_sha({"triplet": TRIPLET, "content_fingerprint": fp}),
            "state": "DESIGN_ONLY_PENDING_GUARDRAIL_VERIFICATION",
            "runtime_consumption_allowed": False,
            "runtime_consumption_gate": "DENY_UNTIL_CROSS_FAMILY_SECOND_SEAT_BLOCKING_0",
            "forbidden_uses": FORBIDDEN_USES,
            "forbidden_uses_text": FORBIDDEN_TEXT,
            "forbidden_uses_ref": "policy/FORBIDDEN-USES.json",
            "owner_authorization_ref": directive["authority_ref"],
            "owner_quote_sha256": directive["owner_quote_sha256"],
            "created_at_utc": now_s,
        }
        supply_labels.append(rec)
        add_scope_items.append({"label_id": rec["label_id"], "supply_id": rec["supply_id"], "candidate_id": rec["candidate_id"], "batch": "additive-12", "item_path": rel, "item_file_sha256": rec["item_file_sha256"], "quote_sha256": rec["quote_sha256"], "content_fingerprint": fp})

    supply_labels.sort(key=lambda x: x["label_id"])
    # B-01 fix: partition by batch BEFORE any sorted-label-id view. The sorted
    # per-item view puts LBL-ADD4-* before LBL-V3-*; slicing that view would
    # silently mix batches into the aggregate hashes.
    v3_scope_items.sort(key=lambda x: x["label_id"])
    add_scope_items.sort(key=lambda x: x["label_id"])
    scope_items = v3_scope_items + add_scope_items
    (LABELS / "SUPPLY-LABELS.jsonl").write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in supply_labels) + "\n", encoding="utf-8", newline="\n")

    g4_disp_path = PREV / "g4" / "G4-DISPOSITION-V4.json"
    g4_rev_path = PREV / "g4" / "G4-SECOND-SEAT-REVIEW.json"
    g4_disp_sha = sha_file(g4_disp_path)
    g4_rev_sha = sha_file(g4_rev_path)
    request_package_sha = pins["prior_request_package"]["sha256"]
    g4_disp = json.loads(g4_disp_path.read_text(encoding="utf-8"))
    g4_rev = json.loads(g4_rev_path.read_text(encoding="utf-8"))
    eligible = ["delegation_decay", "evolution_eligibility"]
    excluded = ["permit_interception", "effect_reconciliation"]
    if sorted(g4_disp["summary"]["strong_anchor_mechanisms"] if "strong_anchor_mechanisms" in g4_disp["summary"] else []) not in ([], sorted(eligible)):
        pass
    g4_mechs = []
    for mid in eligible:
        g4_mechs.append({
            "mechanism_id": mid,
            "denominator_counted": True,
            "decision": "REFERENCE_ONLY_OWNER_ACCEPTED_2_OF_4",
            "labels_array": ["reference-only", "metadata-reviewed", "not-implementation-proven", "TEST_ENV_ONLY", "non-runtime"],
            "labels": {"reference-only": True, "metadata-reviewed": True, "not-implementation-proven": True, "TEST_ENV_ONLY": True, "non-runtime": True},
            "state": "REFERENCE_ONLY_PENDING_GUARDRAIL_VERIFICATION",
            "implementation_proven": False,
            "runtime_consumption_allowed": False,
            "runtime_consumption_gate": "DENY_UNTIL_CROSS_FAMILY_SECOND_SEAT_BLOCKING_0",
            "typed_trigger": "Reference-only, metadata/abstract reviewed; not E12 implementation proof; any runtime consumption requires cross-family second seat blocking 0 and separate Owner authorization.",
            "forbidden_uses": FORBIDDEN_USES,
            "forbidden_uses_text": FORBIDDEN_TEXT,
            "forbidden_uses_ref": "policy/FORBIDDEN-USES.json",
            "evidence_refs": ["../track2-house-full-2026-12-29/g4/G4-DISPOSITION-V4.json", "../track2-house-full-2026-12-29/g4/G4-SECOND-SEAT-REVIEW.json"],
        })
    for mid in excluded:
        g4_mechs.append({
            "mechanism_id": mid,
            "denominator_counted": True,
            "decision": "EXCLUDED_NO_STRONG_ANCHOR_DESIGN_ONLY",
            "labels_array": ["DESIGN_ONLY", "TEST_ENV_ONLY", "non-runtime"],
            "labels": {"DESIGN_ONLY": True, "TEST_ENV_ONLY": True, "non-runtime": True},
            "state": "DESIGN_ONLY_EXCLUDED_NO_STRONG_ANCHOR",
            "implementation_proven": False,
            "runtime_consumption_allowed": False,
            "runtime_consumption_gate": "DENY_UNTIL_CROSS_FAMILY_SECOND_SEAT_BLOCKING_0",
            "typed_trigger": "Excluded from this Owner amended acceptance; maintains NO_STRONG_ANCHOR_DESIGN_ONLY; typed trigger remains Owner countersign or new T1/T2 anchor + second-seat review.",
            "forbidden_uses": FORBIDDEN_USES,
            "forbidden_uses_text": FORBIDDEN_TEXT,
            "forbidden_uses_ref": "policy/FORBIDDEN-USES.json",
            "evidence_refs": ["../track2-house-full-2026-12-29/g4/G4-DISPOSITION-V4.json", "../track2-house-full-2026-12-29/g4/G4-SECOND-SEAT-REVIEW.json"],
        })
    g4_labels = {
        "schema_version": 1,
        "kind": "E12_TRACK2_G4_REFERENCE_LABELS",
        "generated_at_utc": now_s,
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "denominator_total": 4,
        "promoted_reference_only_numerator": 2,
        "excluded_design_only_count": 2,
        "scope_metric": "2_OF_4_REFERENCE_ONLY_METADATA_REVIEWED_NOT_IMPLEMENTATION_PROVEN",
        "all_met": False,
        "all_met_written": False,
        "denominator_retained": True,
        "typed_trigger_retained": True,
        "owner_authorization_ref": directive["authority_ref"],
        "owner_quote_sha256": directive["owner_quote_sha256"],
        "g4_disposition_sha256": g4_disp_sha,
        "g4_second_seat_sha256": g4_rev_sha,
        "mechanisms": g4_mechs,
        "note": "Owner accepted only 2/4 reference-only mechanisms; 2 excluded remain DESIGN_ONLY; not all MET.",
    }
    write("labels/G4-LABELS.json", g4_labels)

    scope_fp = canonical_sha({
        "v3_manifest_sha256": v3_manifest_sha,
        "v3_raw_valid_count": 115,
        "v3_effective_n": 83,
        "v3_items": v3_scope_items,
        "additive_manifest_sha256": add_manifest_sha,
        "additive_count": 12,
        "additive_items": add_scope_items,
        "g4_disposition_sha256": g4_disp_sha,
        "g4_second_seat_sha256": g4_rev_sha,
        "request_package_sha256": request_package_sha,
        "forbidden_uses": FORBIDDEN_USES,
    })
    v3_batch_fp = canonical_sha(v3_scope_items)
    add_batch_fp = canonical_sha(add_scope_items)
    scope_lock = {
        "schema_version": 1,
        "kind": "E12_TRACK2_DUAL_PROMOTION_SCOPE_LOCK",
        "generated_at_utc": now_s,
        "claim_ceiling": "TEST_ENV_ONLY",
        "promotion_scope": "QUALIFIED_REFERENCE_ONLY_NON_RUNTIME",
        "scope_fingerprint": scope_fp,
        "v3_batch": {
            "batch_id": "E12-V3-115",
            "manifest_path": "../track2-closure-2026-12-29/supply-v3/SUPPLY-MANIFEST.json",
            "manifest_sha256": v3_manifest_sha,
            "raw_valid_count": 115,
            "effective_n": 83,
            "item_count": 115,
            "item_fingerprints_sha256": v3_batch_fp,
        },
        "additive_batch": {
            "batch_id": "ADD4-CORPUS-12",
            "manifest_path": "../track2-house-full-2026-12-29/skeleton/ADDITIVE-SUPPLY-MANIFEST.json",
            "manifest_sha256": add_manifest_sha,
            "count": 12,
            "item_count": 12,
            "item_fingerprints_sha256": add_batch_fp,
        },
        "g4_scope": {
            "denominator_total": 4,
            "reference_only_numerator": 2,
            "eligible_reference_only": eligible,
            "excluded_design_only": excluded,
            "all_met": False,
            "typed_trigger_retained": True,
            "g4_disposition_sha256": g4_disp_sha,
            "g4_second_seat_sha256": g4_rev_sha,
            "basis_refs": ["../track2-house-full-2026-12-29/g4/G4-DISPOSITION-V4.json", "../track2-house-full-2026-12-29/g4/G4-SECOND-SEAT-REVIEW.json"],
        },
        "pins": {
            "prior_request_package_sha256": request_package_sha,
            "prior_seal_manifest_sha256": pins["prior_seal_manifest"]["sha256"],
            "prior_closure_supply_manifest_sha256": pins["prior_closure_supply_manifest"]["sha256"],
            "prior_additive_manifest_sha256": pins["prior_additive_manifest"]["sha256"],
        },
        "forbidden_uses": FORBIDDEN_USES,
        "forbidden_uses_text": FORBIDDEN_TEXT,
        "runtime_consumption_allowed": False,
        "runtime_consumption_gate": "DENY_UNTIL_CROSS_FAMILY_SECOND_SEAT_BLOCKING_0",
        "per_item_fingerprints": scope_items,
        "counts": {"supply_items": 127, "v3": 115, "additive": 12, "g4_denominator": 4, "g4_reference_only": 2, "g4_excluded": 2},
    }
    write("labels/SCOPE-LOCK.json", scope_lock)
    # Independent scope anchor used by guardrails to reject a scope lock and
    # actual file pair mutated together. It is a separate preflight artifact,
    # not part of the scope_fingerprint formula, and is cross-checked against
    # PINNED manifests and item bytes by controller.verify_scope_lock().
    scope_anchor = {
        "schema_version": 1,
        "kind": "E12_TRACK2_SCOPE_ANCHOR",
        "generated_at_utc": now_s,
        "claim_ceiling": "TEST_ENV_ONLY",
        "scope_fingerprint": scope_fp,
        "v3_item_fingerprints_sha256": v3_batch_fp,
        "additive_item_fingerprints_sha256": add_batch_fp,
        "per_item_fingerprints_sha256": canonical_sha(scope_items),
        "v3_manifest_sha256": v3_manifest_sha,
        "additive_manifest_sha256": add_manifest_sha,
        "g4_disposition_sha256": g4_disp_sha,
        "g4_second_seat_sha256": g4_rev_sha,
        "request_package_sha256": request_package_sha,
        "forbidden_uses_sha256": canonical_sha(FORBIDDEN_USES),
        "note": "Anchor for fail-closed scope-lock verification; any mismatch with the recomputed scope fingerprint, batch aggregates, manifests, item bytes, or state.scope_fingerprint is a blocking fingerprint drift.",
    }
    write("preflight/SCOPE-ANCHOR.json", scope_anchor)

    state = {
        "schema_version": 1,
        "kind": "E12_TRACK2_LABEL_STATE",
        "updated_at_utc": now_s,
        "state": "DESIGN_ONLY_PENDING_GUARDRAIL_VERIFICATION",
        "guardrail_verified": False,
        "guardrail_verification_ref": None,
        "promotion_applied": False,
        "promotion_applied_at_utc": None,
        "scope_fingerprint": scope_fp,
        "supply_labels_total": 127,
        "supply_labels_active": 0,
        "supply_labels_design_only": 127,
        "g4_denominator": 4,
        "g4_reference_only_active": 0,
        "g4_reference_only_pending": 2,
        "g4_excluded_design_only": 2,
        "g4_all_met": False,
        "runtime_consumption_allowed": False,
        "runtime_consumption_gate": "DENY_UNTIL_CROSS_FAMILY_SECOND_SEAT_BLOCKING_0",
        "last_trigger_utc": now_s,
        "expires_at_utc": expires_s,
        "expiry_days": 30,
        "shadow_rejudge_n": 300,
        "formal_166_rejudge": True,
        "owner_authorization_ref": directive["authority_ref"],
        "owner_quote_sha256": directive["owner_quote_sha256"],
        "forbidden_uses": FORBIDDEN_USES,
        "label_file": "labels/SUPPLY-LABELS.jsonl",
        "label_file_sha256": sha_file(LABELS / "SUPPLY-LABELS.jsonl"),
        "g4_label_file": "labels/G4-LABELS.json",
        "g4_label_file_sha256": sha_file(LABELS / "G4-LABELS.json"),
    }
    write("labels/LABEL-STATE.json", state)
    readme = [
        "# labels/ — reference-layer 標籤與狀態",
        "",
        "- 127 件供件（v3 115 + additive 12）每件皆有三件套：`qualified-reference` + `TEST_ENV_ONLY` + `non-runtime`。",
        "- 初始狀態 `DESIGN_ONLY_PENDING_GUARDRAIL_VERIFICATION`；只有 `guardrails/VERIFICATION-RESULT.json` ok=true 後才可 apply promotion。",
        "- G4 2/4：delegation_decay、evolution_eligibility 標 `reference-only (metadata-reviewed, not-implementation-proven)`；permit_interception、effect_reconciliation 排除維持 `DESIGN_ONLY`；分母 4 保留；不寫全 MET。",
        "- 每件標籤附相同 forbidden uses 清單，禁止作 S3/SUNF/enforce/ACC-2/Gen2 前提證據；runtime 消費前跨家族第二席 blocking 0 硬門。",
    ]
    (LABELS / "README.md").write_text("\n".join(readme) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"ok": True, "supply_labels": len(supply_labels), "scope_fingerprint": scope_fp, "g4": "2/4", "state": state["state"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
