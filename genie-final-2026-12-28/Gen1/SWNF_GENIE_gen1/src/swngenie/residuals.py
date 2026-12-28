"""Append-only residual ledger with four columns + event-driven reopen hooks."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .common import CLAIM_CEILING, digest_obj, sha256_text, utc_now, write_json

P0_RESIDUAL_IDS = [f"R-{i:02d}" for i in range(1, 15)]


def p0_residual_carryover() -> list[dict[str, Any]]:
    return [
        {
            "id": rid,
            "origin": "AES_P0_R23_SEALED",
            "status": "CARRYOVER_NOT_REOPENED",
            "four_columns": {
                "impact_ceiling": "Carried over from sealed AES P0 r23 private-standard convergence; see AES_Workspace construction CLOSEOUT-REPORT.md.",
                "due_or_trigger": "2027-01-15 / per P0 closeout; reopen only on event trigger or before boundary crossing.",
                "owner_ticket": "AES P1/P2 residual account (read-only carryover; gen1 does not modify AES_Workspace).",
                "compensation": "TEST_ENV_ONLY; P0 seal commit 66acb5a + tag v1.1.2-r23-20261227; validate red recorded; dual ACCEPT not hard gate.",
            },
            "reopen_event": f"EVENT:P0_RESIDUAL_REOPEN:{rid}",
        }
        for rid in P0_RESIDUAL_IDS
    ]


def gen1_residuals(context: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    ctx = context or {}
    return [
        {
            "id": "R-GEN1-01",
            "origin": "GEN1-02_HOST_GATE",
            "status": "OPEN_HONEST_LIMIT",
            "four_columns": {
                "impact_ceiling": "A literal Windows logoff/lock-screen unattended task was not executed; real logon-independent scheduling could still fail on this host.",
                "due_or_trigger": "Before claiming true logoff-unattended operation, pairing with OS update/scheduled-task changes, or 2027-01-15.",
                "owner_ticket": "GEN1-02 follow-up / host gate P1",
                "compensation": "Headless detached process with no window/stdin/user input passed; medium-integrity no-UAC chain passed; Orca-closed run passed; literal logoff scope is explicitly labelled.",
            },
            "reopen_event": "EVENT:CLAIM_UNATTENDED_BEYOND_HEADLESS",
        },
        {
            "id": "R-GEN1-02",
            "origin": "GEN1-09_CHECKER_MODEL_FAMILY",
            "status": "OPEN_HONEST_LIMIT",
            "four_columns": {
                "impact_ceiling": "Native subagent checker is same model family and uncalibrated; a same-family blind spot could survive if the calibrated deterministic validator shares a bug.",
                "due_or_trigger": "Before high-risk/irreversible candidate release, first +1 ground-truth recalibration window, or 2027-01-15.",
                "owner_ticket": "GEN1-09 / P1 second-seat checker when ready",
                "compensation": "Deterministic checker calibrated n=80 with 0 false release, Wilson95 upper 0.0458; native checker marked SAME_MODEL_BOUNDED and cannot sole-release; independent acceptor is a separate actor.",
            },
            "reopen_event": "EVENT:HIGH_RISK_OR_IRREVERSIBLE_GATE_RELEASE",
        },
        {
            "id": "R-GEN1-03",
            "origin": "GEN1-09_G4_EXTERNAL_SEARCH",
            "status": "OPEN_HONEST_LIMIT",
            "four_columns": {
                "impact_ceiling": "G4 used offline replay of real 2026-12-28 fetched raw bytes; external research newer than that snapshot or live-network failures were not searched in Gen1.",
                "due_or_trigger": "Before claiming latest external state, next candidate batch requiring fresh external anchors, or 2027-01-15.",
                "owner_ticket": "GEN1-09 follow-up / live-search environment when network permission exists",
                "compensation": "Pre-registered window/queries; 11/11 raw fetched byte hashes verified; support/counter/no-anchor triage; one no-anchor downgraded; phi/religion appendix zero engineering weight; no live-network claim.",
            },
            "reopen_event": "EVENT:NEW_EXTERNAL_ANCHOR_OR_LIVE_SEARCH_REQUIRED",
        },
        {
            "id": "R-GEN1-04",
            "origin": "GEN1-13_COST_MEASUREMENT",
            "status": "OPEN_HONEST_LIMIT",
            "four_columns": {
                "impact_ceiling": "Token metering is unavailable inside the deterministic script path; budgets use paper/work units and wall seconds, so monetary/token forecast can be off.",
                "due_or_trigger": "Before setting billable hard caps or next budgeted generation; 2027-01-15.",
                "owner_ticket": "GEN1-13 / P1 budget calibration",
                "compensation": "All work uses paper/work units; real_spend=0; weekly reserve 10 untouchable; token meter recorded UNKNOWN rather than fabricated.",
            },
            "reopen_event": "EVENT:BILLABLE_OR_HARD_BUDGET_CAP_REQUIRED",
        },
        {
            "id": "R-GEN1-05",
            "origin": "GEN1-03_MAKER_PILOT",
            "status": "OPEN_HONEST_LIMIT",
            "four_columns": {
                "impact_ceiling": "MAKER one-shot grouping formal >=80% proof is not established at n=10; small-sample pilot may overstate reliability.",
                "due_or_trigger": "Before MAKER formal promotion or any OS-level claim; accumulation to n>=20 same-type deliveries; 2027-01-15.",
                "owner_ticket": "GEN1-03 / MAKER formal accumulation",
                "compensation": "Pilot 10/10 point 1.0, Wilson95 [0.7225,1.0], touches 1/item, AES return 0/10; labelled PILOT_ONLY_NOT_CERTIFIED and formal result UNKNOWN; no OS-level ARTIFICIAL claim.",
            },
            "reopen_event": "EVENT:MAKER_FORMAL_PROMOTION_OR_OS_CLAIM",
        },
        {
            "id": "R-GEN1-06",
            "origin": "GEN1-09_UNTESTED_FUTURE_SCOPE",
            "status": "OPEN_HONEST_LIMIT",
            "four_columns": {
                "impact_ceiling": "Future-only thresholds (ACC-1 shadow, ACC-2 enforce, E1-E3 trials, SUNF 11+1 full assembly) remain UNKNOWN/deferred.",
                "due_or_trigger": "Before opening ACC-1/ACC-2 or Gen2/next-generation expansion; 2027-01-15.",
                "owner_ticket": "Next-generation authorization ticket (not this Gen1 ticket)",
                "compensation": "Boundaries enforced: 0 ACC-1/ACC-2 starts; no OS-level runtime; no second resident fleet; future items explicitly marked UNKNOWN not PASS.",
            },
            "reopen_event": "EVENT:ACC1_ACC2_OR_GEN2_AUTHORIZATION",
        },
        {
            "id": "R-GEN1-07",
            "origin": "GEN1_INTEGRITY_MODEL",
            "status": "OPEN_HONEST_LIMIT",
            "four_columns": {
                "impact_ceiling": "Local sha256/canonical digests detect accidental/tamper mismatch but are not secret-key signatures; a local actor able to rewrite all state could forge consistency.",
                "due_or_trigger": "Before multi-user/adversarial host or external sharing; 2027-01-15.",
                "owner_ticket": "Future trust-root/P2 ticket",
                "compensation": "Private single-user TEST_ENV_ONLY; append-only SQLite triggers; AES policy ledger hash chain; SPFR projection zero-permission and rebuildable; no external claim.",
            },
            "reopen_event": "EVENT:MULTI_USER_OR_EXTERNAL_SHARE_BOUNDARY",
        },
        {
            "id": "R-GEN1-08",
            "origin": "GEN1_EXIT_ADJUDICATION",
            "status": "OPEN_HONEST_LIMIT",
            "four_columns": {
                "impact_ceiling": "Some 55-row thresholds are UNKNOWN/FAIL by strict reading (e.g. P0 original 5/5 dual-ACCEPT form, E1-E3 not run, M23/M24 future scope, M11 formal n<20).",
                "due_or_trigger": "Before declaring all 55 thresholds met or upgrading claim beyond Gen1 private standard; 2027-01-15.",
                "owner_ticket": "Gen1 exit residual account / next generation",
                "compensation": "Every row adjudicated with N/D/J/S/T/F and evidence; UNKNOWN not counted as PASS; owner private-standard convergence accepted P0 with red validate/R-01..R-14; unresolved items listed.",
            },
            "reopen_event": "EVENT:CLAIM_ALL_55_THRESHOLDS_OR_FORMAL_QUALIFICATION",
        },
        {
            "id": "R-GEN1-09",
            "origin": "OWNER_ACCEPTANCE_SPLIT",
            "status": "OPEN_PENDING_OWNER",
            "four_columns": {
                "impact_ceiling": "Owner has not yet accepted the Gen1 output or real workorder deliverable; technical pass could be mistaken for Owner acceptance if columns are merged.",
                "due_or_trigger": "When Owner reviews this delivery; before treating Gen1 output as Owner-accepted.",
                "owner_ticket": "OWNER (accept/reject Gen1 output & workorder deliverable)",
                "compensation": "technical_pass and owner_acceptance kept separate; no agent self-sign; SPFR projects acceptance only from OWNER truth events; workorder waits at PENDING_OWNER.",
            },
            "reopen_event": "EVENT:OWNER_ACCEPTANCE_OR_REJECTION",
        },
    ]


def build_residual_ledger(
    path: Path | None,
    *,
    context: dict[str, Any] | None = None,
    previous_events: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    p0 = p0_residual_carryover()
    gen1 = gen1_residuals(context)
    entries = p0 + gen1
    events = list(previous_events or [])
    prev_hash = events[-1]["event_digest"] if events else "sha256:" + "0" * 64
    payload = {
        "action": "REGISTER_GEN1_RESIDUALS",
        "at_utc": utc_now(),
        "p0_carryover_count": len(p0),
        "gen1_count": len(gen1),
        "entry_ids": [e["id"] for e in entries],
    }
    event = {
        "seq": len(events) + 1,
        "prev_event_digest": prev_hash,
        "payload": payload,
        "event_digest": digest_obj({"seq": len(events) + 1, "prev": prev_hash, "payload": payload}),
    }
    events.append(event)
    body = {
        "schema": "SWNF-GEN1-GLOBAL-RESIDUAL-LEDGER/1",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "scope_note": "Gen1 canonical residual ledger in SWNF workspace; AES P0 R-01..R-14 carried over read-only, AES_Workspace untouched.",
        "counts": {
            "p0_carryover": len(p0),
            "gen1_new": len(gen1),
            "total": len(entries),
        },
        "entries": entries,
        "events": events,
        "reopen_policy": "Each residual has an event trigger; event-driven reopen appends a new ledger event; no silent deletion.",
    }
    if path:
        write_json(path, body)
    return body
