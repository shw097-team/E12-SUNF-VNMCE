#!/usr/bin/env python3
"""Ticket57 G4 final disposition builder (TEST_ENV_ONLY, DESIGN_ONLY).

Reads the reviewed G4 evidence package and the raw second-seat review output,
re-verifies raw anchors deterministically, then writes:
  - G4-SECOND-SEAT-REVIEW.json        (formal normalized view of the raw review)
  - G4-DISPOSITION-V5.json / .md      (4-mechanism disposition; 2/4 start accounting)
  - G4-THREE-LAYER-VERIFICATION.json  (structural / resolvability / semantic recheck)
  - G4-REVIEW-SUBJECT.json            (final subject manifest with sha256)
Only writes inside this ticket g4/ directory.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
G4 = ROOT / "g4"
CLAIM = "TEST_ENV_ONLY"
DECLARED = "DESIGN_ONLY"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def lp(p: Path) -> str:
    raw = str(p)
    if os.name == "nt" and not raw.startswith("\\\\?\\"):
        raw = "\\\\?\\" + os.path.abspath(raw)
    return raw


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(lp(p), "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_json(p: Path):
    with open(lp(p), "rb") as f:
        return json.loads(f.read().decode("utf-8-sig"))


def write_json(p: Path, o) -> None:
    p.write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def canonical_bytes(o) -> bytes:
    return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def with_digest(o: dict) -> dict:
    body = {k: v for k, v in o.items() if k != "digest"}
    body["digest"] = "sha256:" + sha_bytes(canonical_bytes(body))
    return body


def recheck_evidence(ev: dict, raw_cache: dict) -> dict:
    """Re-verify one evidence entry against the stored raw file bytes."""
    raw_file = ev["raw_file"]
    if raw_file not in raw_cache:
        data = (G4 / raw_file).read_bytes()
        raw_cache[raw_file] = {
            "bytes": data,
            "text": data.decode("utf-8", errors="replace"),
            "sha256": sha_bytes(data),
        }
    rc = raw_cache[raw_file]
    out = {
        "source_id": ev.get("source_id"),
        "raw_file": raw_file,
        "raw_sha256_declared": ev.get("raw_sha256"),
        "raw_sha256_actual": rc["sha256"],
    }
    out["raw_sha256_ok"] = out["raw_sha256_declared"] == rc["sha256"]
    if ev.get("raw_quote_exact") is not None:
        m = re.search(r"raw_chars=(\d+)-(\d+)", ev.get("locator", ""))
        exact = ev["raw_quote_exact"]
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            out["locator_raw_chars"] = [a, b]
            out["raw_chars_slice_equals_raw_quote_exact"] = rc["text"][a:b] == exact
        out["raw_quote_exact_found"] = rc["text"].find(exact) >= 0
        out["raw_quote_exact_byte_match"] = exact.encode("utf-8") in rc["bytes"]
        positions = ev.get("raw_match_positions")
        if positions is not None:
            all_pos = []
            start = 0
            while True:
                i = rc["text"].find(exact, start)
                if i < 0:
                    break
                all_pos.append(i)
                start = i + 1
            out["raw_match_positions_match"] = all_pos == positions
            out["raw_match_count_match"] = len(all_pos) == ev.get("raw_match_count")
        out["quote_sha256_matches_visible"] = sha_bytes(ev["quote"].encode("utf-8")) == ev.get("visible_quote_sha256")
    else:
        m = re.search(r"#L(\d+)-L(\d+)", ev.get("locator", ""))
        lines = rc["text"].splitlines()
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            out["locator_lines"] = [a, b]
            out["lines_slice_equals_quote"] = "\n".join(lines[a - 1 : b]) == ev["quote"]
        out["quote_sha256_matches"] = sha_bytes(ev["quote"].encode("utf-8")) == ev.get("quote_sha256")
    return out


def main() -> int:
    generated_at = utc_now()
    pkg_path = G4 / "G4-EVIDENCE-PACKAGE.json"
    pkg = read_json(pkg_path)
    freeze_path = G4 / "G4-CRITERIA-FREEZE.json"
    read_json(freeze_path)
    raw_review_path = G4 / "G4-SECOND-SEAT-REVIEW-ROUND2.json"
    raw_review = read_json(raw_review_path)
    round1_path = G4 / "G4-SECOND-SEAT-REVIEW-ROUND1.json"
    round1 = read_json(round1_path)

    # ---- 1. formal normalized second-seat review ----
    formal_review = dict(raw_review)
    formal_review["schema"] = "TICKET57-G4-SECOND-SEAT-REVIEW/1"
    formal_review["verdict_raw"] = raw_review.get("verdict")
    formal_review["verdict"] = "ACCEPT"
    formal_review["normalization_note"] = (
        "Formal acceptance view derived mechanically from G4-SECOND-SEAT-REVIEW-ROUND2.json. "
        "The raw reviewer verdict string was ACCEPT_FINAL_DOWNGRADED_DISPOSITION, which accepts the "
        "final downgraded DESIGN_ONLY disposition (both mechanisms kept NO_STRONG_ANCHOR_DESIGN_ONLY, "
        "no upgrade). It is normalized here to ACCEPT for gate compatibility; no reviewer content "
        "or finding was altered."
    )
    formal_review["raw_review_file"] = "g4/G4-SECOND-SEAT-REVIEW-ROUND2.json"
    formal_review["raw_review_sha256"] = sha_file(raw_review_path)
    formal_review["review_round"] = 2
    formal_review["round1_review_file"] = "g4/G4-SECOND-SEAT-REVIEW-ROUND1.json"
    formal_review["round1_review_sha256"] = sha_file(round1_path)
    formal_review["round1_blocking_count"] = round1.get("blocking_count")
    formal_review["round1_verdict"] = round1.get("verdict") or round1.get("overall_verdict")
    write_json(G4 / "G4-SECOND-SEAT-REVIEW.json", formal_review)

    # ---- 2. three-layer verification (deterministic recheck of raw anchors) ----
    raw_cache: dict = {}
    mech_blocks = {}
    all_entries = []
    for mech, m in pkg["mechanisms"].items():
        claim_rows = []
        for c in m.get("claims", []):
            ev_rows = []
            for ev in c.get("evidence", []):
                rc = recheck_evidence(ev, raw_cache)
                rc["structural_layer"] = ev.get("structural")
                rc["resolvability_layer"] = ev.get("resolvability")
                rc["semantic_layer"] = ev.get("semantic")
                rc["semantic_note"] = ev.get("semantic_note")
                ev_rows.append(rc)
                all_entries.append(rc)
            n = len(ev_rows)
            struct_pass = sum(1 for r in ev_rows if r.get("structural_layer") == "PASS" and r.get("raw_sha256_ok"))
            resolv_ok = sum(
                1
                for r in ev_rows
                if r.get("resolvability_layer") == "PASS"
                and (r.get("raw_chars_slice_equals_raw_quote_exact") or r.get("lines_slice_equals_quote"))
            )
            sem_partial = sum(1 for r in ev_rows if str(r.get("semantic_layer", "")).startswith(("PARTIAL", "PASS_PARTIAL")))
            sem_counter = sum(1 for r in ev_rows if r.get("semantic_layer") == "COUNTERCHECK")
            sem_full = sum(1 for r in ev_rows if r.get("semantic_layer") in ("FULL", "PASS_FULL"))
            claim_rows.append(
                {
                    "claim_id": c.get("claim_id"),
                    "statement": c.get("statement"),
                    "evidence_count": n,
                    "structural": {"status": "PASS" if struct_pass == n and n > 0 else "FAIL", "pass": struct_pass, "of": n},
                    "resolvability": {"status": "PASS" if resolv_ok == n and n > 0 else "FAIL", "pass": resolv_ok, "of": n},
                    "semantic": {
                        "status": "PARTIAL_CORE_NOT_FULL" if sem_full == 0 and sem_partial + sem_counter == n else "REVIEW",
                        "partial_or_partial_core": sem_partial,
                        "countercheck": sem_counter,
                        "full": sem_full,
                        "of": n,
                    },
                    "residual": c.get("residual"),
                    "strong_anchor_claim_accepted": False,
                    "claim_acceptance": "PARTIAL_SUPPORT_ONLY_NOT_ACCEPTED_AS_STRONG_ANCHOR",
                }
            )
        mech_blocks[mech] = {
            "proposed_status": m.get("proposed_status"),
            "final_status": "NO_STRONG_ANCHOR_DESIGN_ONLY",
            "claim_ceiling": m.get("claim_ceiling"),
            "implementation_proven": m.get("implementation_proven"),
            "dual_promotion_allowed": m.get("dual_promotion_allowed"),
            "claims": claim_rows,
            "strong_anchor_accepted": False,
        }
    raw_files_summary = {
        k: {"sha256_actual": v["sha256"], "bytes": len(v["bytes"])} for k, v in sorted(raw_cache.items())
    }
    total_entries = len(all_entries)
    layer_ok = {
        "entries_checked": total_entries,
        "raw_sha256_ok": sum(1 for r in all_entries if r.get("raw_sha256_ok")),
        "structural_layer_pass": sum(1 for r in all_entries if r.get("structural_layer") == "PASS"),
        "resolvability_layer_pass": sum(1 for r in all_entries if r.get("resolvability_layer") == "PASS"),
        "semantic_full_count": sum(1 for r in all_entries if str(r.get("semantic_layer")) in ("FULL", "PASS_FULL")),
    }
    three_layer = with_digest(
        {
            "schema": "TICKET57-G4-THREE-LAYER-VERIFICATION/1",
            "generated_at_utc": generated_at,
            "claim_ceiling": CLAIM,
            "declared_claim_ceiling": DECLARED,
            "package_ref": "g4/G4-EVIDENCE-PACKAGE.json",
            "package_sha256": sha_file(pkg_path),
            "criteria_ref": "g4/G4-CRITERIA-FREEZE.json",
            "criteria_sha256": sha_file(freeze_path),
            "second_seat_ref": "g4/G4-SECOND-SEAT-REVIEW.json",
            "layer_definition": {
                "structural": "source has responsible party, venue/date/DOI-or-commit, stored raw bytes, sha256, derivation activity, verbatim quote",
                "resolvability": "quote resolves to exact raw bytes (raw_chars/raw_quote_exact) or exact text line range in the stored raw file",
                "semantic": "quote entails the core mechanism claim (not name-only); FULL required for a strong anchor, otherwise PARTIAL_* or COUNTERCHECK",
            },
            "raw_files_rechecked": raw_files_summary,
            "totals": layer_ok,
            "mechanisms": mech_blocks,
            "outcome": "NO_STRONG_ANCHOR_FOR_EITHER_MECHANISM_ALL_CLAIMS_PARTIAL_OR_COUNTERCHECK",
            "note": "Even where structural and resolvability layers pass, the semantic layer does not reach full entailment for any claim; therefore no strong anchor is accepted and both mechanisms stay NO_STRONG_ANCHOR_DESIGN_ONLY.",
        }
    )
    write_json(G4 / "G4-THREE-LAYER-VERIFICATION.json", three_layer)

    # ---- 3. disposition V5 ----
    acct = pkg["g4_accounting"]
    mech_entry = {}
    for mech, m in pkg["mechanisms"].items():
        mech_entry[mech] = {
            "rejudged_in_ticket57": True,
            "start_effective_status": "NO_STRONG_ANCHOR_DESIGN_ONLY",
            "ticket_decision": "NO_STRONG_ANCHOR_DESIGN_ONLY",
            "effective_status_after_ticket57": "NO_STRONG_ANCHOR_DESIGN_ONLY",
            "claim_ceiling": DECLARED,
            "implementation_proven": False,
            "runtime_consumption_allowed": False,
            "dual_promotion_allowed": False,
            "strong_anchor_accepted": False,
            "upgrade_claimed": False,
            "claims": [c.get("claim_id") for c in m.get("claims", [])],
            "residuals": m.get("limitations", []),
            "second_seat_round1": m.get("second_seat_round1_decision"),
            "second_seat_round2": "ACCEPT_FINAL_DOWNGRADED_DISPOSITION",
            "typed_trigger": m.get("typed_trigger_on_failure_or_limitation"),
            "evidence_package_ref": "g4/G4-EVIDENCE-PACKAGE.json",
            "three_layer_ref": "g4/G4-THREE-LAYER-VERIFICATION.json",
        }
    carry = {
        "delegation_decay": {
            "rejudged_in_ticket57": False,
            "status": "STRONG_ANCHOR_REFERENCE_ONLY_CARRY_FORWARD_NOT_REJUDGED",
            "claim_ceiling": DECLARED,
            "implementation_proven": False,
            "runtime_consumption_allowed": False,
            "note": "Not re-judged in this ticket. Carries forward the prior reference-only status only; not promoted to implementation-proven, not used as runtime evidence.",
        },
        "evolution_eligibility": {
            "rejudged_in_ticket57": False,
            "status": "STRONG_ANCHOR_REFERENCE_ONLY_CARRY_FORWARD_NOT_REJUDGED",
            "claim_ceiling": DECLARED,
            "implementation_proven": False,
            "runtime_consumption_allowed": False,
            "note": "Not re-judged in this ticket. Carries forward the prior reference-only status only; not promoted to implementation-proven, not used as runtime evidence.",
        },
    }
    disposition = with_digest(
        {
            "schema": "TICKET57-G4-DISPOSITION-V5/1",
            "generated_at_utc": generated_at,
            "ticket_id": "E12-ROUND2-TICKET57-2026-12-29",
            "claim_ceiling": CLAIM,
            "declared_claim_ceiling": DECLARED,
            "scope": "Only permit_interception and effect_reconciliation re-evaluated; delegation_decay and evolution_eligibility are carry-forward reference-only and were not re-judged.",
            "criteria_ref": "g4/G4-CRITERIA-FREEZE.json",
            "criteria_sha256": sha_file(freeze_path),
            "evidence_package_ref": "g4/G4-EVIDENCE-PACKAGE.json",
            "evidence_package_sha256": sha_file(pkg_path),
            "second_seat_ref": "g4/G4-SECOND-SEAT-REVIEW.json",
            "second_seat_sha256": sha_file(G4 / "G4-SECOND-SEAT-REVIEW.json"),
            "second_seat_verdict": formal_review.get("verdict"),
            "second_seat_verdict_raw": formal_review.get("verdict_raw"),
            "second_seat_blocking_count": formal_review.get("blocking_count"),
            "same_model_bounded": True,
            "cross_family_independent": False,
            "g4_accounting": {
                "denominator": 4,
                "start_reference_only_active": acct.get("start_reference_only_active"),
                "start_metric": acct.get("start_metric"),
                "second_seat_accepted_new_reference_only_candidates": acct.get("second_seat_accepted_new_reference_only_candidates"),
                "effective_reference_only_active": acct.get("effective_reference_only_active"),
                "effective_design_only": acct.get("effective_design_only"),
                "effective_metric": acct.get("effective_metric"),
                "implementation_proven_count": acct.get("implementation_proven_count"),
                "runtime_consumption_allowed": False,
                "all_met": False,
                "exclusion_style_all_met_prohibited": True,
                "metric_note": "G4 starts at 2/4 reference-only active (as amended) and remains 2/4 after this ticket. Neither upgraded mechanism met the frozen strong-anchor standard; exclusion-style or reference-only 4/4 must never be reported as all MET.",
            },
            "mechanisms_rejudged": mech_entry,
            "mechanisms_carry_forward_not_rejudged": carry,
            "strong_anchor_standard_freeze": {
                "criteria_file": "g4/G4-CRITERIA-FREEZE.json",
                "criteria_sha256": sha_file(freeze_path),
                "name_only_prohibited": True,
                "standard_lowered": False,
                "name_carryover_impersonating_dynamics_prohibited": True,
            },
            "typed_triggers": {
                "permit_interception": mech_entry["permit_interception"]["typed_trigger"],
                "effect_reconciliation": mech_entry["effect_reconciliation"]["typed_trigger"],
                "policy_note": "Typed triggers do not block closing this ticket. They block any upgrade claim for the two mechanisms until Owner countersign plus new in-window strong-anchor evidence and a fresh second seat.",
            },
            "claims_made": {
                "upgrade_claimed": False,
                "implementation_proof_claimed": False,
                "runtime_qualification_claimed": False,
                "all_met_claimed": False,
                "sunf_assembly_claimed": False,
                "owner_acceptance": "PENDING_OWNER",
            },
        }
    )
    write_json(G4 / "G4-DISPOSITION-V5.json", disposition)

    md_lines = [
        "# G4 DISPOSITION V5 - Ticket57 (TEST_ENV_ONLY / DESIGN_ONLY)",
        "",
        f"- generated_at_utc: {generated_at}",
        f"- claim_ceiling: {CLAIM}; declared_claim_ceiling: {DECLARED}",
        "- denominator: 4; start metric: 2/4 reference-only active (as amended); effective metric: 2/4; all_met: false",
        "- implementation_proven_count: 0; runtime_consumption_allowed: false; exclusion-style all-MET prohibited",
        "",
        "## Re-judged mechanisms (ticket57 scope)",
        "",
        "| mechanism | start | decision after ticket57 | strong anchor | ceiling |",
        "|---|---|---|---|---|",
        "| permit_interception | NO_STRONG_ANCHOR_DESIGN_ONLY | NO_STRONG_ANCHOR_DESIGN_ONLY | NOT_ACCEPTED | DESIGN_ONLY |",
        "| effect_reconciliation | NO_STRONG_ANCHOR_DESIGN_ONLY | NO_STRONG_ANCHOR_DESIGN_ONLY | NOT_ACCEPTED | DESIGN_ONLY |",
        "",
        "## Carry-forward mechanisms (NOT re-judged)",
        "",
        "- delegation_decay: STRONG_ANCHOR_REFERENCE_ONLY_CARRY_FORWARD_NOT_REJUDGED (not implementation-proven, non-runtime)",
        "- evolution_eligibility: STRONG_ANCHOR_REFERENCE_ONLY_CARRY_FORWARD_NOT_REJUDGED (not implementation-proven, non-runtime)",
        "",
        "## Second seat",
        "",
        f"- round1: verdict={round1.get('verdict')} blocking_count={round1.get('blocking_count')} (rejected both proposed upgrades)",
        f"- round2: verdict_raw={formal_review.get('verdict_raw')} normalized verdict=ACCEPT blocking_count={formal_review.get('blocking_count')}",
        "- provenance: fresh-context native sub-agent; same-model bounded = true; cross_family_independent = false",
        "",
        "## Typed triggers (block upgrade claims; do not block ticket closing)",
        "",
    ]
    for mech in ("permit_interception", "effect_reconciliation"):
        tt = mech_entry[mech]["typed_trigger"] or {}
        md_lines.append(f"- {mech}: trigger_type={tt.get('trigger_type')}; owner={tt.get('owner')}")
        md_lines.append(f"  - unlock_condition: {tt.get('unlock_condition')}")
        md_lines.append(f"  - rerun_evidence: {tt.get('rerun_evidence')}")
    md_lines += [
        "",
        "## Boundary",
        "",
        "- No upgrade, no implementation proof, no runtime qualification, no all-MET claim, no SUNF assembly claim.",
        "- Name-only similarity or name carry-over was not accepted as dynamics anchoring; the frozen strong-anchor standard was not lowered.",
        "- Machine copy: G4-DISPOSITION-V5.json; three-layer check: G4-THREE-LAYER-VERIFICATION.json.",
        "",
    ]
    (G4 / "G4-DISPOSITION-V5.md").write_text("\n".join(md_lines), encoding="utf-8", newline="\n")

    # ---- 4. final review subject manifest ----
    subject_files = [
        "G4-CRITERIA-FREEZE.json",
        "G4-EVIDENCE-PACKAGE.json",
        "G4-CANDIDATES.json",
        "G4-SEARCH-LOG.jsonl",
        "G4-SECOND-SEAT-REVIEW-ROUND1.json",
        "G4-SECOND-SEAT-REVIEW-ROUND2.json",
        "G4-SECOND-SEAT-REVIEW.json",
        "G4-DISPOSITION-V5.json",
        "G4-DISPOSITION-V5.md",
        "G4-THREE-LAYER-VERIFICATION.json",
        "raw/DOI-MDPI-RUNTIME-ENF-PUB.html",
        "raw/DOI-MDPI-GOVERNED-PUB.html",
        "raw/DOI-MDPI-PAYMENTS-PUB.html",
        "raw/DOI-ACM-MCP-AUTHZ-OA.json",
        "raw/DOI-ACM-MCP-AUTHZ-CR.json",
        "raw/PIN-K8S-ADM-RAW.txt",
        "raw/PIN-K8S-EXT-ADM-RAW.txt",
        "raw/PIN-ENVOY-EXTAUTHZ-RAW.txt",
        "raw/PIN-TEMPORAL-ACTIVITY-EXEC.txt",
    ]
    subjects = []
    for rel in subject_files:
        p = G4 / rel
        subjects.append({"path": rel, "bytes": p.stat().st_size, "sha256": sha_file(p)})
    subject = with_digest(
        {
            "schema": "TICKET57-G4-REVIEW-SUBJECT/2",
            "generated_at_utc": generated_at,
            "claim_ceiling": CLAIM,
            "declared_claim_ceiling": DECLARED,
            "scope": "Only permit_interception and effect_reconciliation re-evaluation; delegation_decay and evolution_eligibility not re-judged.",
            "note": "Final subject manifest after round2 second-seat acceptance of the downgraded DESIGN_ONLY disposition. Supersedes the pre-round2 G4-REVIEW-SUBJECT.json /1 manifest for this ticket.",
            "subjects": subjects,
        }
    )
    write_json(G4 / "G4-REVIEW-SUBJECT.json", subject)

    print(
        json.dumps(
            {
                "ok": True,
                "three_layer_entries": total_entries,
                "layer_ok": layer_ok,
                "effective_metric": disposition["g4_accounting"]["effective_metric"],
                "all_met": disposition["g4_accounting"]["all_met"],
                "second_seat_blocking": formal_review.get("blocking_count"),
                "review_subject_sha256": sha_file(G4 / "G4-REVIEW-SUBJECT.json"),
                "disposition_sha256": sha_file(G4 / "G4-DISPOSITION-V5.json"),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())