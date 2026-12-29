#!/usr/bin/env python3
"""Update TASKS.tsv and TASK-LIST.md statuses from landed evidence."""
from __future__ import annotations

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from scaffold.common import SESSION_DIR  # noqa: E402

STATUS = {
    "T00": ("DONE", "GOAL.md;PLAN.md;TASKS.tsv;TASK-LIST.md;control/DAG.tsv;control/GOAL_CARD.json;preflight/HASH-VERIFICATION.json;control/MUST-PASS.json"),
    "T01": ("DONE", "preflight/SOURCE-PIN.json;preflight/AES-FINGERPRINT.json;control/COST-CEILING.json"),
    "T02": ("DONE", "control/SEMANTIC-GATE-SPEC.json;control/AC-APPLICABILITY-RULES.json;control/RESIDUAL-CATEGORIES.json"),
    "T03": ("DONE", "supply-v2/MUTATION-REPORT.json;supply-v2/SHUFFLE-REPORT.json;evidence/V1-SHUFFLE-NEGATIVE.json"),
    "T04": ("DONE", "checker/HIDDEN-SET.json;checker/HIDDEN-SET-SEAL.json;checker/HIDDEN-SET-SELF-AUDIT.json"),
    "T05": ("DONE_WITH_TYPED_DEFERRAL", "decoded-ambp/AMBP-CONTINUATION.json;decoded-ambp/COVERAGE-11PLUS1-V2.json;decoded-ambp/D2-SCOPE-MAP.json"),
    "T06": ("DONE", "scaffold/cli.py;scaffold/README.md;scaffold/CONSUMER-REGISTRY.json;scaffold/REMOVAL-CONDITIONS.json"),
    "T07": ("DONE", "evidence/E2E-RUN.json;harness/tests/test_scaffold_v2.py"),
    "T08": ("DONE_WITH_RESIDUAL", "supply-v2/SUPPLY-MANIFEST.json;supply-v2/SUPPLY-RECEIPT.json;supply-v2/items/*.json;supply-v2/BUILD-REPORT.json"),
    "T09": ("DONE", "supply-v2/MUTATION-REPORT.json;supply-v2/SHUFFLE-REPORT.json"),
    "T10": ("DONE_WITH_RESIDUAL", "supply-v2/DIVERSITY-REPORT.json;supply-v2/DIVERSITY-CLUSTER-MAP.json"),
    "T11": ("DONE_WITH_RESIDUAL", "g4/G4-ANCHOR-RESEARCH.json;g4/G4-DISPOSITION.json"),
    "T12": ("NOT_RUN_RESIDUAL", "holon/E1-HOLON-RESULT.json;checker/TRACK1-CHECKER-ALIGNMENT.json"),
    "T13": ("DONE_WITH_RESIDUAL", "acceptance/AC-166-FINAL-STATUS.tsv;acceptance/AC-166-FINAL-TRACEABILITY.tsv;acceptance/AC-166-FINAL-SUMMARY.json;acceptance/OPEN-HOLD-INVENTORY.json"),
    "T14": ("DONE_WITH_RESIDUAL", "checker/SEAT2-SPOT-FIRSTPASS-RESULT.json;checker/SEAT2-SPOT-RECHECK-RESULT.json;ledger/OPENCODE-GO-USAGE.json"),
    "T15": ("DONE_WITH_RESIDUAL", "review/INDEPENDENT-REVIEW.json;review/INDEPENDENT-REVIEW.md;review/RCA-ROUND1.json;archive/review-round1/INDEPENDENT-REVIEW-ROUND1.json"),
    "T16": ("DONE", "seal/SEAL-MANIFEST.json;seal/RESTORE-RERUN.json;seal/SEAL-RECEIPT.json;seal/SHARED-RECEIPT-ACCOUNT-APPEND.json"),
    "T17": ("DONE", "HANDOFF-S2-S3.md;EXIT-GATE.json;CLOSEOUT.md;ledger/RESIDUAL-LEDGER.json;ledger/COST-LEDGER.json"),
    "T18": ("DONE", "scaffold/overlap_axes.py;supply-v2/SUPPLY-GATE-SUMMARY.json;supply-v2/gate-results/*.json"),
    "T19": ("DONE_WITH_RESIDUAL", "decoded-ambp/VALUE-FIELD-ADDENDUM.json;decoded-ambp/ADDITIVE-CLAUSES.json;evidence/ADDITIVE-REVIEW.json"),
    "T20": ("DONE_WITH_RESIDUAL", "dictionary/DICTIONARY-LAYER.json;supply-v2/TERM-ALIGNMENT-REPORT.json"),
    "T21": ("DONE", "decoded-ambp/COVERAGE-11PLUS1-V2.json;decoded-ambp/D2-SCOPE-MAP.json"),
    "T22": ("DONE", "scaffold/CONSUMER-REGISTRY.json;supply-v2/SUPPLY-MANIFEST.json"),
    "T23": ("DONE", "fabric/FLYWHEEL-RETURN-INTERFACE.json;fabric/TRACK3-INTERFACE.json;HANDOFF-S2-S3.md"),
    "T24": ("DONE", "control/MUST-PASS-ADDENDUM-2026-12-28.json;control/ADDITIVE-SCOPE-2026-12-28.json;evidence/ADDITIVE-REVIEW.json"),
}


def main() -> int:
    tsv = SESSION_DIR / "TASKS.tsv"
    rows = list(csv.DictReader(tsv.open(encoding="utf-8"), delimiter="\t"))
    fieldnames = list(rows[0].keys())
    for r in rows:
        if r.get("depends_on") == "TO2":
            r["depends_on"] = "T02"
        if r["id"] in STATUS:
            r["status"], r["evidence"] = STATUS[r["id"]]
    with tsv.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    lines = [
        "# TASK LIST — 軌二全量 v2",
        "",
        "> 狀態以落盤檔案為準；`TASKS.tsv` 是機器可讀主表。",
        "",
        "| ID | 階段 | 工作 | 狀態 |",
        "|---|---|---|---|",
    ]
    for r in rows:
        lines.append(f"| {r['id']} | {r['phase']} | {r['title']} | {r['status']} |")
    lines += [
        "",
        "## Owner additive 範圍補充（2026-12-28）",
        "",
        "| ID | 工作 | 狀態 |",
        "|---|---|---|",
    ]
    for r in rows:
        if r["id"] in {f"T{i}" for i in range(18, 25)}:
            lines.append(f"| {r['id']} | {r['title']} | {r['status']} |")
    lines += [
        "",
        "## 狀態定義",
        "",
        "- `DONE`：驗收檢查全過且無本項殘餘。",
        "- `DONE_WITH_RESIDUAL`：本項已交付並可重跑，但如實列有殘餘（見 `ledger/RESIDUAL-LEDGER.json`）。",
        "- `NOT_RUN_RESIDUAL`：未真跑，不得冒充；已列殘餘與補償。",
        "- `IN_PROGRESS_REVIEW` / `READY_FOR_SEAL`：審查與封存執行前的暫態，完成後更新。",
        "",
    ]
    (SESSION_DIR / "TASK-LIST.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"updated {len(rows)} tasks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
