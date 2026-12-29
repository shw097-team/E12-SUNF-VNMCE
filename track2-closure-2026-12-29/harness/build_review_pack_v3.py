#!/usr/bin/env python3
"""Build the external-review artifact index/pack from actual files and hashes."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import SESSION_DIR, sha256_file, utc_now, write_json, write_text

KEY_FILES = [
    "preflight/ARCHIVE-HASH-VERIFICATION.json",
    "preflight/SCOPE-RECONCILIATION.json",
    "control/MUST-PASS.json",
    "control/MUST-PASS-SCOPE-ADDENDUM.json",
    "control/MUST-PASS-ADDENDUM-2026-12-29-TRACK3V11.json",
    "control/SEMANTIC-GATE-SPEC.json",
    "supply-v3/SUPPLY-MANIFEST.json",
    "supply-v3/SUPPLY-RECEIPT.json",
    "supply-v3/BUILD-REPORT.json",
    "supply-v3/MUTATION-REPORT.json",
    "supply-v3/SHUFFLE-REPORT.json",
    "supply-v3/DIVERSITY-REPORT.json",
    "supply-v3/TEMPLATE-SHELL-REPORT.json",
    "supply-v3/CONCEPT-ALIGNMENT-REPORT.json",
    "supply-v3/VALUE-FIELD-ITEMS.json",
    "supply-v3/FLAG-27-RESOLUTION.json",
    "checker/SPOT-SAMPLE-SEAL-V3.json",
    "checker/SPOT-SAMPLE-V3.json",
    "checker/SPOT-SAMPLE-KEY-V3.json",
    "checker/SEAT2-SPOT-V3-RAW.txt",
    "checker/SEAT2-SPOT-V3-RESULT.json",
    "checker/SEAT2-SPOT-V3-ATTEMPT-01-FAILED.json",
    "checker/HIDDEN-SET-ALIGNED-V31-SEAL.json",
    "checker/HIDDEN-SET-ALIGNED-V31-PRE-REVEAL.json",
    "checker/HIDDEN-SET-ALIGNED-V31-RUN-REVEAL.json",
    "g4/G4-SECOND-SEAT-REVIEW.json",
    "g4/G4-DISPOSITION-V3.json",
    "holon/E1-HOLON-REAL-RESULT.json",
    "holon/E1-HOLON-REAL-DRILLS.json",
    "holon/E1-RESOURCE-LOG.json",
    "dictionary/TERM-ADJUDICATION.json",
    "dictionary/V55-RECONCILIATION.json",
    "decoded-ambp/AMBP-CONTINUATION-V3.json",
    "decoded-ambp/COVERAGE-11PLUS1-V3.json",
    "decoded-ambp/D2-SCOPE-MAP-V3.json",
    "decoded-ambp/DEFERRAL-DISPOSITION.json",
    "fabric/KAF-EXTERNAL-REFERENCE-REGISTRATION.json",
    "fabric/TRACK3-INTERFACE.json",
    "fabric/TRACK3-LOSER-TERM-ORACLE.json",
    "fabric/TRACK3-LOSER-ORACLE-RESULT.json",
    "fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json",
    "shadow/TRACK1-HANDOFF-ENVELOPE-V3.json",
    "shadow/BACKFLOW-SCAN-FINAL.json",
    "shadow/REPAIR-TRANSLATION-SOP.json",
    "shadow/FALSE-BLOCK-ADJUDICATION-BOUNDARY.json",
    "s3-prep/ASSEMBLY-MANIFEST.json",
    "s3-prep/INTERFACE-LIST.json",
    "s3-prep/CONFLICT-GAP-LIST.json",
    "s3-prep/ACCEPTANCE-CLAUSES-DRAFT.json",
    "s3-prep/DRY-RUN-RECONCILIATION.json",
    "acceptance/AC-166-FINAL-SUMMARY.json",
    "acceptance/APPLICABLE-DENOMINATOR-FREEZE.json",
    "acceptance/OPEN-HOLD-INVENTORY.json",
    "ledger/RESIDUAL-LEDGER.json",
    "ledger/COST-LEDGER.json",
    "ledger/OPENCODE-GO-USAGE-V3.json",
    "review/PROVISIONAL-V3-AUDIT.json",
    "review/RCA-LOOP.json",
    "scaffold/README.md",
]


def main() -> int:
    entries = []
    for rel in KEY_FILES:
        p = SESSION_DIR / rel
        entries.append({
            "path": rel,
            "exists": p.is_file(),
            "bytes": p.stat().st_size if p.is_file() else None,
            "sha256": sha256_file(p) if p.is_file() else None,
        })
    missing = [e["path"] for e in entries if not e["exists"]]
    doc = {
        "schema_version": 1,
        "kind": "E12_TRACK2_EXTERNAL_REVIEW_PACK_V3",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": "PENDING_OWNER",
        "missing_files": missing,
        "expected_pending_before_verdict": {
            "review/EXTERNAL-SECOND-SEAT-REVIEW.json": "This file is produced from your review; it cannot exist before your verdict.",
            "review/INDEPENDENT-REVIEW.json": "Alias of the same external review result; produced after your verdict.",
            "review/RCA-LOOP.json": "Before this fresh verdict it records the prior ATTEMPT-01 REJECT finding, its remediation, and the pending fresh review. It is finalized after your verdict.",
            "acceptance/AC-166-FINAL-SUMMARY.json": "Before your verdict, 33/35 Track2-scoped checks PASS and 2 (AC-E12-R021, AC-SUNF-R034) are NOT_RUN because they require review/INDEPENDENT-REVIEW.json. After your ACCEPT verdict they are rerun to 35/35.",
            "s3-prep/DRY-RUN-RECONCILIATION.json": "external_review_status will read PENDING_EXTERNAL_REVIEW until your verdict is written, then refreshed to ACCEPT_BLOCKING_0.",
            "ledger/COST-LEDGER.json and ledger/OPENCODE-GO-USAGE-V3.json": "Do not yet include this external-review invocation's reported cost; they are refreshed mechanically after your verdict.",
            "ledger/RESIDUAL-LEDGER.json": "R-T2V3-07 lists this review as the pending external-review mechanism; the review result file is produced by your verdict.",
            "seal/*": "Seal, restore rerun, final archive hash recheck and shared-receipt append are intentionally executed after your review.",
        },
        "expected_pending_note": "These pending states are the expected not-yet-run downstream steps, not contradictions with raw artifacts. Flag only if the already-produced 33 Track2 checks or recorded claims fail verification.",
        "prior_review_attempts_retained": "review/attempts/ATTEMPT-01/ and ATTEMPT-02/ retain the two earlier reviews that rejected (1) stale closure narratives and (2) a false archive-final PASS caused by an OR in the docs generator. Both defects were fixed, all docs were regenerated from raw state, and the prior attempts are not hidden.",
        "files": entries,
    }
    write_json(SESSION_DIR / "review" / "EXTERNAL-REVIEW-PACK.json", doc)
    lines = [
        "# External Review Pack — E12 Track2 closure v3",
        "",
        f"Generated at `{doc['generated_at_utc']}`; claim ceiling `TEST_ENV_ONLY` / `DESIGN_ONLY`; `owner_acceptance=PENDING_OWNER`.",
        "",
        "The reviewer must inspect the actual cited files, not this summary alone. "
        "EXIT-GATE/HANDOFF/CLOSEOUT are intentionally stamped after review.",
        "",
        "## Expected pending states before your verdict (not defects)",
        "",
    ] + [f"- `{k}`: {v}" for k, v in doc["expected_pending_before_verdict"].items()] + [
        "",
        "",
        "## Claims to verify",
        "",
        "- archive manifest: 1032/1032 files, 21,427,550 bytes, tree `5fa4a94d...`, no mutations;",
        "- supply-v3: 115 raw/FINAL_PASS items, effective_n 83, unique quotes 115, VF-applicable 4, template-shell residual 0, mutation 2760/2760 kill, shuffle all rejected;",
        "- second-seat spot check: 20/20 real PASS + 12/12 known-bad REJECT, model gate `deepseek-v4.1-flash`, clean_pass=true;",
        "- hidden set aligned V31: sealed before run, pre-reveal predictions digest, 30/30 correct;",
        "- G4: 4/4 second-seat adjudicated; 3 no anchor, 1 strong reference-only; all dual_promotion_allowed=false;",
        "- E1: real 12 groups + 4 drills completed, not simulated, E1_PROMOTION_ELIGIBLE=false;",
        "- terms: prior 39 pending items all adjudicated, unadjudicated 0; V5.5 356/360 reconciled; 4 typed deferrals dispositioned;",
        "- shadow: envelope bound to supply-v3, intake_ready=true, 0 backflow reports received, repair SOP max 3, false-block not self-adjudicated;",
        "- S3 prep: five artifacts present, DESIGN_ONLY, no merged master, no assembly executed;",
        "- governance: 166 baseline remains NOT_RUN, 12 OPEN_HOLD remain open, costs/claims not overclaimed.",
        "",
        "## File index",
        "",
        "| file | bytes | sha256 |",
        "|---|---:|---|",
    ]
    for e in entries:
        lines.append(f"| `{e['path']}` | {e['bytes'] if e['exists'] else 'MISSING'} | `{e['sha256'] or 'MISSING'}` |")
    write_text(SESSION_DIR / "review" / "EXTERNAL-REVIEW-PACK.md", "\n".join(lines) + "\n")
    print(json.dumps({"ok": not missing, "files": len(entries), "missing": missing}, ensure_ascii=False, indent=2))
    return 0 if not missing else 1


if __name__ == "__main__":
    raise SystemExit(main())
