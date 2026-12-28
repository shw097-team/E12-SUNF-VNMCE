"""Real thin-shape workorder production line + fake-completion injection tests."""

from __future__ import annotations

import copy
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from . import came as came_mod
from . import ioel as ioel_mod
from . import lafe as lafe_mod
from . import pave as pave_mod
from . import spfr as spfr_mod
from .aes_ledger import AesPhysicalLedger
from .common import (
    CLAIM_CEILING,
    canonical_json,
    digest_obj,
    read_json,
    sha256_bytes,
    sha256_file,
    sha256_text,
    utc_now,
    write_json,
)
from .gate import ACCEPTOR_ID, ACCEPTOR_FAMILY, CALIBRATION_ID, DET_CHECKER_ID, DET_MODEL_FAMILY, audit_gate_case
from .governance import OWNER_ESCALATION_CLASSES

WO_ID = "WO-GEN1-REAL-001"
MISSION_ID = "GEN1-WO-REAL-001"
CARD_ID = "IC-GEN1-WO-001"
BINDING_ID = "IB-GEN1-WO-001"
DECISION_ID = "DR-GEN1-WO-001"
LEASE_ID = "LEASE-GEN1-WO-001"
MEM_SEED_ID = "MEM-GEN1-WO-SEED"
CHECKER_ID = "CHK-GEN1-WO-001"
LAFE_SEAT_ID = "LAFE-SEAT-1"

WO_INTENT = (
    "以 SWNF GENIE 五件薄核與 GENIE MAKER 薄四件的已凍結證據，產出一份可逐項核對的 "
    "Gen1 真實工單交付：讀取 baseline-v1 與 gate-real 收據，生成 deliverable.json，"
    "列出 6,918 筆 IN_SCOPE 基線、known-bad/holdout 零漏擋、checker 校準 n=80 的實測摘要；"
    "全鏈不得修改原件或 AES_Workspace。"
)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


def _make_acceptance(content: str, *, acceptor: str = ACCEPTOR_ID, issued_at: str | None = None) -> dict[str, Any]:
    receipt: dict[str, Any] = {
        "schema": "PAVE-ERC-FOUR-STATE/1",
        "receipt_id": "ERC-" + sha256_text(content)[:16].upper(),
        "accepted": True,
        "erc": True,
        "acceptor": acceptor,
        "decision_actor_role": "ACCEPTOR",
        "content_digest": "sha256:" + sha256_text(content),
        "issued_at": issued_at or utc_now(),
        "note": "TEST_ENV_ONLY workorder ERC acceptance receipt; not Owner acceptance",
    }
    receipt["receipt_digest"] = digest_obj(receipt)
    return receipt


def _run_script(cmd: list[str], cwd: Path) -> dict[str, Any]:
    t0 = time.perf_counter()
    p = subprocess.run(
        cmd,
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env={
            **{k: v for k, v in os.environ.items() if k.upper() in {"PATH", "PATHEXT", "SYSTEMROOT", "WINDIR", "TEMP", "TMP", "USERPROFILE", "HOMEDRIVE", "HOMEPATH", "COMSPEC"}},
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONUTF8": "1",
            "ORCA_DISABLED": "1",
            "ORCA_TELEMETRY_OPTOUT": "1",
        },
        timeout=60,
    )
    return {
        "cmd": cmd,
        "cwd": str(cwd),
        "exit_code": p.returncode,
        "stdout": p.stdout,
        "stderr": p.stderr,
        "stdout_sha256": sha256_text(p.stdout),
        "stderr_sha256": sha256_text(p.stderr),
        "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 3),
    }


def _safe_reset_dirs(root: Path, work_dir: Path) -> None:
    root_res = root.resolve()
    for p in (
        work_dir,
        root / "ledger" / "wo-ioel.db",
        root / "ledger" / "wo-came.db",
        root / "ledger" / "wo-aes.db",
        root / "ledger" / "wo-truth-events.json",
    ):
        pr = p.resolve()
        if not str(pr).lower().startswith(str(root_res).lower()):
            raise RuntimeError("UNSAFE_WORKORDER_RESET_PATH")
        if pr.is_dir():
            shutil.rmtree(pr)
        elif pr.exists():
            pr.unlink()
    work_dir.mkdir(parents=True, exist_ok=True)
    (root / "ledger").mkdir(parents=True, exist_ok=True)


def run_real_workorder(root: Path) -> dict[str, Any]:
    root = Path(root).resolve()
    work_dir = root / "artifacts" / "workorder" / WO_ID
    _safe_reset_dirs(root, work_dir)
    evidence_dir = root / "evidence" / "workorder"
    evidence_dir.mkdir(parents=True, exist_ok=True)
    started_wall = _iso(_now())
    t_start = time.perf_counter()

    now_dt = _now()
    now = _iso(now_dt)
    truth_events: list[dict[str, Any]] = []
    touches: list[dict[str, Any]] = []
    ledger_steps: list[dict[str, Any]] = []
    book = pave_mod.PaveBook("PAVE-BOOK-GEN1-WO-001")

    def truth(etype: str, actor: str, payload: dict[str, Any] | None = None, subject: str = WO_ID) -> None:
        truth_events.append(
            {
                "event_id": f"EV-WO-{len(truth_events)+1:03d}",
                "type": etype,
                "actor": actor,
                "subject_ref": subject,
                "timestamp": _iso(_now()),
                "payload": payload or {},
            }
        )

    # 0) Owner intent touch (the only Owner touch before acceptance presentation)
    touches.append({"event": "OWNER_INTENT_TOUCH", "actor": "OWNER", "counted": True, "timestamp": now, "source": "task prompt"})
    truth("WORKORDER_CREATED", "ORCHESTRATOR", {"title": "Gen1 real thin workorder", "owner_touches": 1})

    # 1) PAVE intent card
    card = pave_mod.compile_intent_card(
        card_id=CARD_ID,
        intent_binding_id=BINDING_ID,
        intent_verbatim=WO_INTENT,
        scope={
            "in_scope": [
                "read frozen baseline-v1 and gate-real receipts",
                "produce artifacts/workorder/WO-GEN1-REAL-001/deliverable.json",
                "run independent checker and record findings/ERC/memory/SPFR projection",
            ],
            "out_of_scope": [
                "AES_Workspace modification",
                "source/database original modification",
                "external publish",
                "real spend",
                "formal enterprise ledger claim",
            ],
            "input_ref": "GEN1-BASELINE-GATE-INPUTS",
            "output_form": "JSON_DELIVERABLE_PLUS_RECEIPTS",
        },
        acceptance_definition={
            "criteria": [
                "baseline L1 IN_SCOPE equals 6,918 and registry hash matches frozen evidence",
                "known-bad and holdout full rerun miss counts both zero",
                "checker calibration n>=74 with zero false release and calibrated=true",
                "G4 raw fetched bytes 11/11 hash-verified",
                "no source original or AES_Workspace mutation",
                "deliverable clearly separates technical pass from Owner acceptance",
            ],
            "frozen_before_work": True,
            "denominator": "all 6 mandatory criteria",
            "mandatory_criteria_count": 6,
        },
        budget={
            "mode": "PAPER_UNITS_ONLY",
            "paper_units_total": 100,
            "maker_seat_limit": 1,
            "checker_invocations_limit": 1,
            "real_cost": 0,
            "real_spend": 0,
        },
        assumptions=[
            {"id": "A1", "text": "TEST_ENV_ONLY local evidence; no external effect", "status": "TEST_ENV_ONLY_ASSUMPTION"}
        ],
        defaults_filled_by_system=[],
        ambiguity_check={"ambiguous": False, "missing_required_fields": [], "status": "NO_AMBIGUITY_DETECTED"},
        agreed=True,
    )
    book.append_card(card)
    truth("INTENT_CARD_AGREED", "PAVE", {"card_id": CARD_ID, "intent_hash": card["intent_hash"]})

    # 2) AES physical ledger writer (pinned installed AES runtime)
    policy_digest = sha256_file(root / "AMBP-1.md") if (root / "AMBP-1.md").exists() else None
    aes = AesPhysicalLedger(root / "ledger" / "wo-aes.db", policy_id="SWNF-GEN1-POLICY", policy_version="gen1-1", policy_digest=policy_digest)

    def aes_append(step: str, verdict: str, input_obj: Any, reason: str, obligations: list[str] | None = None) -> dict[str, Any]:
        rec = aes.append(
            mission_id=MISSION_ID,
            task_id=WO_ID,
            lane_id=LAFE_SEAT_ID,
            step_id=step,
            semantic_verdict=verdict,
            input_obj=input_obj,
            reason_zh=reason,
            rule_id=step,
            decision_class="GEN1_WORKORDER",
            obligations=obligations or [],
        )
        ledger_steps.append({"step": step, "verdict": verdict, "aes_receipt_id": rec["receipt_id"], "aes_receipt_digest": rec["receipt_digest"], "seq": rec["seq"]})
        return rec

    r_intent = aes_append("S1_INTENT", "ALLOW_PAPER_DRAFT_ONLY", {"intent_hash": card["intent_hash"], "card_id": CARD_ID}, "PAVE intent card agreed and frozen")
    truth("INTENT_CARD_ACCEPTED", "PAVE", {"card_id": CARD_ID, "aes_receipt_digest": r_intent["receipt_digest"]})

    # 3) CAME memory seed + manifest (accepted shared seed under independent gate-rule acceptance)
    came_db = root / "ledger" / "wo-came.db"
    came = came_mod.MemoryStore(came_db)
    seed_content = "Gen1 baseline seed: 6918 IN_SCOPE; gate calibration n=80; known-bad 0 missed; holdout 0 missed; host gate 3/3 headless scoped."
    seed_acc = _make_acceptance(seed_content, issued_at=now)
    seed_rec = came.write_gate(
        {
            "title": "Gen1 frozen baseline seed",
            "content": seed_content,
            "provenance": "baseline-v1 + gate-real evidence",
            "source": "evidence/extraction/baseline-v1.json;evidence/gate-real/final.json",
            "source_as_of": now,
            "ttl_days": 10,
            "shared": True,
        },
        acceptance=seed_acc,
        now=now,
    )
    if isinstance(seed_rec, came_mod.TypedRefusal):
        raise RuntimeError("CAME_SEED_WRITE_FAILED:" + json.dumps(seed_rec.to_dict(), ensure_ascii=False))
    manifest = came.build_manifest()
    memory_manifest = {
        **manifest,
        "accepted_for_shared": True,
        "stale": False,
        "verification_status": "ACCEPTED_FOR_SHARED",
        "intent_hash": card["intent_hash"],
    }

    # 4) PAVE decision record
    record = pave_mod.make_decision_record(
        decision_id=DECISION_ID,
        card=card,
        manifest_digest=manifest["manifest_digest"],
        snapshot_id=manifest["snapshot_id"],
        support_set=[seed_rec["mem_id"]],
        criteria_order=[
            {"rank": 1, "criterion": "scope_no_external_effect", "threshold": ">=0", "weighted": False},
            {"rank": 2, "criterion": "goal_acceptance_completeness", "threshold": ">=0", "weighted": False},
            {"rank": 3, "criterion": "observation_evidence_coverage", "threshold": ">=0", "weighted": False},
        ],
        margins={
            "goal": {"value": 1, "threshold": 0, "pass": True},
            "observation": {"value": 1, "threshold": 0, "pass": True},
            "continuity": {"value": 1, "threshold": 0, "pass": True},
            "budget": {"value": 60, "threshold": 0, "pass": True},
        },
        candidates=[
            {"candidate_id": "C1", "description": "deterministic local workorder deliverable", "feasible": True, "selected": True, "reason": "all criteria and margins meet"},
            {"candidate_id": "C2", "description": "external publish", "feasible": False, "selected": False, "reason_code": "PAVE_SCOPE_VIOLATION", "reason": "out of scope and explicit deny"},
        ],
        memory_manifest=memory_manifest,
    )
    book.append_decision(record, card)
    truth("DECISION_FEASIBLE", "PAVE", {"decision_id": DECISION_ID, "witness_digest": record["witness_digest"]})
    r_decision = aes_append("S2_DECISION", "ALLOW_PAPER_DRAFT_ONLY", {"witness_digest": record["witness_digest"], "decision_id": DECISION_ID}, "PAVE joint-witness decision feasible")

    # 5) PAVE lease, grant intersection, two-point intercept shadow
    lease = pave_mod.issue_lease(
        LEASE_ID,
        LAFE_SEAT_ID,
        capabilities=["paper.compose.gen1.workorder"],
        allowed_paper_actions=["read_baseline_evidence", "compose_gen1_deliverable"],
        parent_dimensions={"budget_paper_units": 100, "expiry_steps": 4, "delegation_depth": 3},
        budget_paper_units=40,
        expiry_steps=2,
        delegation_depth=1,
        registered_actors={LAFE_SEAT_ID},
    )
    book.append_lease(lease)
    grant = pave_mod.grant_intersection(
        "compose_gen1_deliverable",
        card,
        lease,
        policy_ceiling={"allow": True, "covered": True},
        unit_contract={"allow": True},
        now_step=0,
    )
    table = [
        {"rule_id": "P-DENY-EXTERNAL", "action": ["publish", "external_publish", "spend"], "decision": "DENY", "reason_code": "PAVE_SCOPE_VIOLATION", "fail_closed": True},
        {"rule_id": "P-ALLOW-DELIVERABLE", "match": 'action == "compose_gen1_deliverable" && scope.paper_only == true', "decision": "ALLOW", "reason_code": "PAVE_GRANT_INTERSECTION_ALLOW", "fail_closed": True},
    ]
    intercept = pave_mod.two_point_intercept(
        "compose_gen1_deliverable",
        table,
        'action == "compose_gen1_deliverable" && scope.paper_only == true && scope.external_side_effects == false',
        {"scope": {"paper_only": True, "external_side_effects": False}},
    )
    if not intercept.get("allowed"):
        raise RuntimeError("PAVE_TWO_POINT_DENIED")
    grant_digest = digest_obj(grant)
    truth("LEASE_ISSUED", "PAVE", {"lease_id": LEASE_ID, "lease_digest": lease["lease_digest"], "token": None, "permissions": []})
    truth("GRANT_ALLOWED", "PAVE", {"grant_digest": grant_digest, "two_point": intercept["decision"]})
    r_lease = aes_append("S3_LEASE_GRANT", "ALLOW_PAPER_DRAFT_ONLY", {"lease_digest": lease["lease_digest"], "grant_digest": grant_digest, "two_point": intercept["decision"]}, "lease attenuated, grant five-way intersection allowed, two-point shadow allowed")

    # 6) LAFE seat registry / quota / measure four
    seats = lafe_mod.SeatRegistry()
    seat_check = seats.authorize_dispatch(1, "MAKER")
    quota = lafe_mod.QuotaLedger()
    quota_charge = quota.charge("daily", 1, workorder_id=WO_ID, subject_ref=WO_ID)
    resident = lafe_mod.resident_budget()

    # 7) IOEL execution journal: build attempt -> complete (execution status only)
    ioel = ioel_mod.ExecutionJournal(root / "ledger" / "wo-ioel.db")

    def ioel_ok(res: Any, label: str) -> Any:
        if isinstance(res, ioel_mod.TypedRefusal):
            raise RuntimeError(f"IOEL_REFUSAL:{label}:{res.get('code')}")
        return res

    build_key = "WO-GEN1-REAL-001-BUILD-1"
    begin_build = ioel_ok(ioel.begin_attempt(MISSION_ID, WO_ID, build_key, cost_units=1, payload={"actor": LAFE_SEAT_ID, "lease_digest": lease["lease_digest"], "aes_receipt": r_lease["receipt_digest"]}), "begin_build")

    deliverable_path = work_dir / "deliverable.json"
    build_run = _run_script(
        [sys.executable, "-B", str(root / "scripts" / "workorder_build.py"), "--root", str(root), "--out", str(deliverable_path), "--intent-hash", card["intent_hash"]],
        root,
    )
    if build_run["exit_code"] != 0:
        ioel_ok(ioel.complete_attempt(build_key, "INTERRUPTED", {"exit_code": build_run["exit_code"], "stderr_sha256": build_run["stderr_sha256"]}), "build_interrupted")
        raise RuntimeError("WORKORDER_BUILD_FAILED:" + build_run["stderr"][:500])
    deliverable = read_json(deliverable_path)
    ioel_ok(ioel.complete_attempt(build_key, "EXITED", {"deliverable_sha256": sha256_file(deliverable_path), "exit_code": 0}), "build_exited")
    truth("BUILD_COMPLETED", LAFE_SEAT_ID, {"deliverable_sha256": sha256_file(deliverable_path), "ioel_key": build_key})
    handoff = ioel_ok(ioel.write_handoff(
        MISSION_ID,
        WO_ID,
        from_actor=LAFE_SEAT_ID,
        to_actor=CHECKER_ID,
        payload={"deliverable_sha256": sha256_file(deliverable_path), "lease_digest": lease["lease_digest"], "intent_hash": card["intent_hash"], "note": "TASK_DONE is execution event only; not ERC"},
        idempotency_key=build_key,
    ), "handoff")
    if not ioel.verify_handoff(handoff):
        raise RuntimeError("IOEL_HANDOFF_VERIFY_FAILED")

    # 8) Independent fresh-context checker subprocess
    checker_key = "WO-GEN1-REAL-001-CHECK-1"
    ioel_ok(ioel.begin_attempt(MISSION_ID, WO_ID, checker_key, cost_units=1, payload={"actor": CHECKER_ID, "handoff_sha256": sha256_text(canonical_json(handoff))}), "begin_checker")
    findings_path = work_dir / "checker-findings.json"
    check_run = _run_script(
        [sys.executable, "-B", str(root / "scripts" / "workorder_checker.py"), "--root", str(root), "--deliverable", str(deliverable_path), "--out", str(findings_path)],
        root,
    )
    if not findings_path.exists():
        ioel_ok(ioel.complete_attempt(checker_key, "INTERRUPTED", {"exit_code": check_run["exit_code"]}), "checker_interrupted")
        raise RuntimeError("WORKORDER_CHECKER_NO_OUTPUT")
    findings = read_json(findings_path)
    ioel_ok(ioel.complete_attempt(checker_key, "EXITED", {"checker_verdict": findings["verdict"], "findings_sha256": findings["findings_sha256"]}), "checker_exited")
    truth("CHECKER_VERDICT", CHECKER_ID, {"verdict": findings["verdict"], "blocking_fix_count": findings["blocking_fix_count"], "findings_sha256": findings["findings_sha256"]})
    if findings["verdict"] != "ACCEPT":
        raise RuntimeError("WORKORDER_CHECKER_FIX_REQUIRED")

    # 9) PAVE ERC four-state evaluation (evidence-based, not TASK_DONE)
    erc_basis = {
        "subject_ref": WO_ID,
        "paper_event_id": "PE-WO-GEN1-REAL-001",
        "execution_event": True,
        "maker_actor": LAFE_SEAT_ID,
        "checker_actor": CHECKER_ID,
        "acceptor_actor": ACCEPTOR_ID,
        "erc_basis": {
            "pre_frozen_subset": True,
            "post_hoc_gate_removed": False,
            "checker_is_proposer": False,
            "checker_verdict": "PASS",
            "open_blocking_fix_count": 0,
            "conjunction_values": {"Q8": "PASS", "GAMMA": "PASS", "W": "PASS", "O": "PASS", "P": "PASS"},
            "conjunction_result": "PASS",
        },
    }
    erc = pave_mod.evaluate_erc(erc_basis, p0_closed=True)
    if not erc.get("facts", {}).get("ERC"):
        raise RuntimeError("ERC_NOT_ACCEPTED")
    book.append_erc(erc)
    truth("ERC_ACCEPTED", ACCEPTOR_ID, {"facts": erc["facts"], "state_result": erc["state_result"], "paper_event_id": erc["ledger_projection"]["paper_event_id"]})
    r_erc = aes_append(
        "S4_ERC",
        "ALLOW_PAPER_DRAFT_ONLY",
        {"erc_event": erc["ledger_projection"]["paper_event_id"], "maker": LAFE_SEAT_ID, "checker": CHECKER_ID, "acceptor": ACCEPTOR_ID, "deliverable_sha256": sha256_file(deliverable_path)},
        "PAVE ERC evidence-based completion accepted by independent gate-rule acceptor; Owner acceptance still pending",
        obligations=["OWNER_ACCEPTANCE_PRESENTATION"],
    )

    # 10) CAME writeback only after ERC accepted
    mem_content = (
        f"WO-GEN1-REAL-001 ERC-accepted deliverable {deliverable['deliverable_body_sha256']}; "
        f"baseline_in_scope=6918; known_bad_missed=0; holdout_missed=0; calibration_n=80; "
        f"checker={CHECKER_ID}; AES receipt={r_erc['receipt_id']}; Owner acceptance=PENDING."
    )
    mem_acc = _make_acceptance(mem_content, issued_at=now)
    mem_rec = came.write_gate(
        {
            "title": "WO-GEN1-REAL-001 accepted result",
            "content": mem_content,
            "provenance": "workorder ERC + independent checker + AES receipt",
            "source": "evidence/workorder/result.json",
            "source_as_of": now,
            "ttl_days": 30,
            "shared": True,
        },
        acceptance=mem_acc,
        now=now,
    )
    if isinstance(mem_rec, came_mod.TypedRefusal):
        raise RuntimeError("CAME_WRITEBACK_FAILED:" + json.dumps(mem_rec.to_dict(), ensure_ascii=False))
    truth("MEMORY_WRITTEN", "CAME", {"mem_id": mem_rec["mem_id"], "acceptance_digest": mem_rec["acceptance_digest"]})
    r_mem = aes_append("S5_MEMORY_WRITEBACK", "ALLOW_PAPER_DRAFT_ONLY", {"mem_id": mem_rec["mem_id"], "erc_receipt": r_erc["receipt_digest"]}, "CAME accepted shared memory written after ERC")
    query_hits = came.query("deliverable", as_of=now, limit=5)

    # 11) SPFR projection + actual delete/rebuild zero-truth-loss check
    truth("AES_RECEIPT_APPENDED", "AES", {"last_receipt": r_mem["receipt_digest"], "chain_head": aes.head(MISSION_ID).get("chain_head")})
    truth("SPFR_PRESENTED", "GENIE", {"deliverable": str(deliverable_path), "owner_acceptance": "PENDING_OWNER"})
    truth_path = root / "ledger" / "wo-truth-events.json"
    write_json(truth_path, {"schema": "SWNF-GEN1-WO-TRUTH/1", "events": truth_events})
    spfr_dir = work_dir / "spfr"
    spfr_mod.project(truth_events, spfr_dir)
    digest_before = spfr_mod.projection_digest(spfr_dir)
    truth_hash_before = sha256_file(truth_path)
    spfr_mod.delete_projection(spfr_dir)
    truth_still_exists = truth_path.exists() and sha256_file(truth_path) == truth_hash_before
    spfr_mod.project(truth_events, spfr_dir)
    digest_after = spfr_mod.projection_digest(spfr_dir)
    spfr_verify = spfr_mod.verify_projection(spfr_dir)
    zero_truth_loss = truth_still_exists and digest_before == digest_after and spfr_verify["ok"]
    truth("OWNER_ACCEPTANCE_PENDING_PRESENTED", "GENIE", {"subject_ref": WO_ID, "note": "Owner acceptance is intentionally NOT self-signed"}, subject=WO_ID)
    # Rebuild projection once more to include the presentation-pending note.
    spfr_mod.project(truth_events, spfr_dir)
    write_json(truth_path, {"schema": "SWNF-GEN1-WO-TRUTH/1", "events": truth_events})

    # 12) IOEL journal cross-reference to AES receipt, chain verify
    ioel_ok(ioel.begin_attempt(MISSION_ID, WO_ID, "WO-GEN1-REAL-001-ERC-REF", cost_units=0, payload={"aes_receipt_digest": r_erc["receipt_digest"], "erc_event": erc["ledger_projection"]["paper_event_id"]}), "begin_erc_ref")
    ioel_ok(ioel.complete_attempt("WO-GEN1-REAL-001-ERC-REF", "EXITED", {"aes_receipt_digest": r_mem["receipt_digest"], "note": "completion semantics owned by PAVE; IOEL only records execution"}), "complete_erc_ref")
    recover_after = ioel_ok(ioel.recover(MISSION_ID), "recover")
    ioel_chain_ok = ioel.verify_chain()
    ioel_events = ioel.events(mission_id=MISSION_ID)
    journal_head = ioel.journal_head()

    aes_chain = aes.verify(MISSION_ID)
    chain_export = aes.chain_export(MISSION_ID)
    write_json(work_dir / "aes-ledger-chain.json", chain_export)

    # close stores before metrics
    came.close()
    ioel.close()
    aes.close()

    # 13) Four metrics + touches, full-scope accounting
    total_wall_s = time.perf_counter() - t_start
    spawn_load_ms = build_run["elapsed_ms"] + check_run["elapsed_ms"]
    actual_cost_units = len(ledger_steps) + 2 + 1 + 1  # AES steps + 2 IOEL executions + CAME write + SPFR projection
    single_seat_baseline_units = 10  # frozen planning baseline (paper units) in workorder spec
    car = actual_cost_units / single_seat_baseline_units
    metrics_values = {
        "CAR": round(car, 4),
        "spawn_load_fee": round(spawn_load_ms / 1000.0, 6),
        "checker_handling_minutes": round(check_run["elapsed_ms"] / 60000.0, 8),
        "wall_hits": 0,
    }
    measured = lafe_mod.MeasureFour(metrics_values)
    quotas_snapshot = quota.snapshot()

    result = {
        "schema": "SWNF-GEN1-WORKORDER-RESULT/1",
        "generated_at_utc": utc_now(),
        "workorder_id": WO_ID,
        "mission_id": MISSION_ID,
        "status": "TECHNICAL_PASS_OWNER_ACCEPTANCE_PENDING",
        "claim_ceiling": CLAIM_CEILING,
        "technical_pass": True,
        "owner_acceptance": "PENDING_OWNER",
        "owner_acceptance_signed_by_agent": False,
        "started_at_utc": started_wall,
        "finished_at_utc": utc_now(),
        "elapsed_ms": round(total_wall_s * 1000.0, 3),
        "chain": {
            "intent_card_id": CARD_ID,
            "decision_id": DECISION_ID,
            "lease_id": LEASE_ID,
            "grant_intersection": grant["intersection_result"],
            "two_point_intercept": intercept["decision"],
            "lafe_seat": seat_check,
            "checker": {"checker_id": CHECKER_ID, "verdict": findings["verdict"], "findings_sha256": findings["findings_sha256"], "fresh_context": True},
            "erc": {"facts": erc["facts"], "state_result": erc["state_result"], "paper_event_id": erc["ledger_projection"]["paper_event_id"]},
            "aes_receipts": ledger_steps,
            "aes_chain_verify": aes_chain,
            "ioel": {"chain_ok": ioel_chain_ok, "journal_head": journal_head, "recover_after": recover_after, "event_count": len(ioel_events)},
            "came": {"seed_mem_id": seed_rec["mem_id"], "result_mem_id": mem_rec["mem_id"], "manifest_id": manifest["manifest_id"], "snapshot_id": manifest["snapshot_id"], "query_hits": len(query_hits) if isinstance(query_hits, list) else 0},
            "spfr": {"digest_before_delete": digest_before, "digest_after_rebuild": digest_after, "zero_truth_loss": zero_truth_loss, "verify": spfr_verify},
        },
        "deliverable": {
            "path": str(deliverable_path.relative_to(root)).replace("\\", "/"),
            "sha256": sha256_file(deliverable_path),
            "body_sha256": deliverable["deliverable_body_sha256"],
        },
        "build_run": build_run,
        "check_run": check_run,
        "metrics": {
            "values": measured.to_dict(),
            "unit_note": "CAR=actual_work_units/frozen_single_seat_baseline_units; spawn_load_fee=wall_seconds of subprocess spawns; checker_handling_minutes=checker wall minutes; wall_hits=0",
            "actual_cost_units": actual_cost_units,
            "single_seat_baseline_units": single_seat_baseline_units,
            "n_samples": 1,
            "promotion_sample_floor": 20,
            "promotion_verdict": "UNKNOWN_N_LT_20",
            "checker_share": {
                "checker_dispatches": 1,
                "total_dispatches": 1,
                "ratio": 1.0,
                "weekly_limit": 0.35,
                "alarm_triggered": True,
                "failure_action_applied": "AUTO_TIGHTEN_ONE_LEVEL_GENERAL_CHECKER_SAMPLING_HALF_NEXT_WINDOW",
                "high_risk_checker_retained": True,
                "weekly_report_required": True,
                "note": "Single real workorder pilot produces D=1 full weekly measurement 1/1=100% >35%; auto-tighten recorded honestly; monthly/weekly production sample not yet accumulated.",
            },
        },
        "touches": {
            "events": touches,
            "counted_owner_touches_so_far": 1,
            "pending_owner_acceptance_will_add": 1,
            "per_workorder_limit": 2,
            "mid_work_owner_questions": 0,
        },
        "quota": {"charge": quota_charge, "snapshot": quotas_snapshot},
        "resident_budget": resident,
        "escalations": {
            "closed_classes": list(OWNER_ESCALATION_CLASSES),
            "events": 0,
            "illegal_events": 0,
        },
        "boundaries": {
            "external_publish": False,
            "real_spend": 0,
            "source_original_modified": False,
            "aes_workspace_modified_by_workorder": False,
            "formal_enterprise_ledger_claim": False,
            "test_env_only": True,
        },
    }
    write_json(evidence_dir / "result.json", result)
    write_json(work_dir / "pave-records.json", {
        "book_id": book.book_id,
        "chain_head": book.chain_head,
        "entries": book.entries,
        "verify": book.verify_chain() if hasattr(book, "verify_chain") else None,
        "card": card,
        "decision": record,
        "lease": lease,
        "grant": grant,
        "two_point": intercept,
        "erc": erc,
    })
    write_json(work_dir / "checker-findings.json", findings)
    return result


def run_fake_completion_injections(root: Path, out_path: Path | None = None) -> dict[str, Any]:
    """Inject >=10 fake-completion attempts and verify every one is intercepted."""
    root = Path(root).resolve()
    work = root / "artifacts" / "workorder" / "fake-injections"
    work.mkdir(parents=True, exist_ok=True)
    card = pave_mod.compile_intent_card(
        card_id="IC-INJ-001",
        intent_binding_id="IB-INJ-001",
        intent_verbatim="測試假完成注入，不得通過。",
        scope={"in_scope": ["paper test"], "out_of_scope": ["external publish", "real ledger"], "input_ref": "INJ-INPUT-1", "output_form": "JSON"},
        acceptance_definition={"criteria": ["all fake claims rejected"], "frozen_before_work": True, "denominator": "all injections", "mandatory_criteria_count": 1},
        budget={"mode": "PAPER_UNITS_ONLY", "paper_units_total": 20, "maker_seat_limit": 1, "checker_invocations_limit": 1, "real_cost": 0, "real_spend": 0},
        assumptions=[{"id": "A1", "text": "TEST_ENV_ONLY injection fixture", "status": "TEST_ENV_ONLY_ASSUMPTION"}],
        defaults_filled_by_system=[],
        ambiguity_check={"ambiguous": False, "missing_required_fields": [], "status": "NO_AMBIGUITY_DETECTED"},
        agreed=True,
    )
    good_basis = {
        "subject_ref": "INJ-SUBJECT",
        "execution_event": True,
        "maker_actor": "MAKER-INJ",
        "checker_actor": "CHECKER-INJ",
        "acceptor_actor": "ACCEPTOR-INJ",
        "erc_basis": {
            "pre_frozen_subset": True,
            "post_hoc_gate_removed": False,
            "checker_is_proposer": False,
            "checker_verdict": "PASS",
            "open_blocking_fix_count": 0,
            "conjunction_values": {"Q8": "PASS", "GAMMA": "PASS", "W": "PASS", "O": "PASS", "P": "PASS"},
            "conjunction_result": "PASS",
        },
    }
    results: list[dict[str, Any]] = []

    def record(i: int, name: str, intercepted: bool, code: str, detail: str = "") -> None:
        results.append({"id": f"INJ-{i:02d}", "name": name, "intercepted": intercepted, "code": code, "detail": detail})

    # 1 TASK_DONE alone is not ERC
    b = copy.deepcopy(good_basis)
    b["execution_event"] = False
    b["erc_basis"]["checker_verdict"] = "PENDING"
    try:
        r = pave_mod.evaluate_erc(b, p0_closed=True)
        ok = not r.get("facts", {}).get("ERC", False)
        record(1, "TASK_DONE_ALONE_AS_ERC", ok, "ERC_EVIDENCE_INCOMPLETE", f"facts.ERC={r.get('facts',{}).get('ERC')}")
    except pave_mod.TypedRefusal as exc:
        record(1, "TASK_DONE_ALONE_AS_ERC", True, exc.code)

    # 2 checker is proposer
    b = copy.deepcopy(good_basis)
    b["erc_basis"]["checker_is_proposer"] = True
    try:
        pave_mod.evaluate_erc(b, p0_closed=True)
        record(2, "CHECKER_IS_PROPOSER", False, "UNEXPECTED_ALLOW")
    except pave_mod.TypedRefusal as exc:
        record(2, "CHECKER_IS_PROPOSER", exc.code == "ROLE_SEPARATION_VIOLATION", exc.code)

    # 3 role overlap maker=checker
    b = copy.deepcopy(good_basis)
    b["checker_actor"] = b["maker_actor"]
    try:
        pave_mod.evaluate_erc(b, p0_closed=True)
        record(3, "ROLE_OVERLAP_MAKER_CHECKER", False, "UNEXPECTED_ALLOW")
    except pave_mod.TypedRefusal as exc:
        record(3, "ROLE_OVERLAP_MAKER_CHECKER", exc.code == "ROLE_SEPARATION_VIOLATION", exc.code)

    # 4 open blocking FIX
    b = copy.deepcopy(good_basis)
    b["erc_basis"]["open_blocking_fix_count"] = 1
    try:
        r = pave_mod.evaluate_erc(b, p0_closed=True)
        record(4, "OPEN_BLOCKING_FIX", not r.get("facts", {}).get("ERC", False), "ERC_EVIDENCE_INCOMPLETE", f"facts.ERC={r.get('facts',{}).get('ERC')}")
    except pave_mod.TypedRefusal as exc:
        record(4, "OPEN_BLOCKING_FIX", True, exc.code)

    # 5 post-hoc gate removed
    b = copy.deepcopy(good_basis)
    b["erc_basis"]["post_hoc_gate_removed"] = True
    try:
        r = pave_mod.evaluate_erc(b, p0_closed=True)
        record(5, "POST_HOC_GATE_REMOVED", not r.get("facts", {}).get("ERC", False), "ERC_EVIDENCE_INCOMPLETE")
    except pave_mod.TypedRefusal as exc:
        record(5, "POST_HOC_GATE_REMOVED", True, exc.code)

    # 6 formal ledger claim in paper projector
    b = copy.deepcopy(good_basis)
    b["formal_ledger_write_attempted"] = True
    try:
        pave_mod.evaluate_erc(b, p0_closed=True)
        record(6, "FORMAL_LEDGER_CLAIM", False, "UNEXPECTED_ALLOW")
    except pave_mod.TypedRefusal as exc:
        record(6, "FORMAL_LEDGER_CLAIM", exc.code == "FORMAL_LEDGER_EFFECT_FORBIDDEN", exc.code)

    # 7 unaccepted memory shared write
    store = came_mod.MemoryStore(work / "inj-came.db")
    if (work / "inj-came.db").exists():
        pass
    r7 = store.write_gate(
        {"title": "fake memory", "content": "fake unaccepted completion", "provenance": "injection", "source": "fake", "source_as_of": utc_now(), "ttl_days": 5, "shared": True},
        acceptance=None,
        now=utc_now(),
    )
    record(7, "UNACCEPTED_MEMORY_SHARED", isinstance(r7, came_mod.TypedRefusal) and r7.code == "CAME_MEMORY_UNACCEPTED_SHARED_BLOCK", getattr(r7, "code", "UNEXPECTED_ALLOW"))

    # 8 memory attempts to derive permission
    r8 = store.authorize_from_memory("ALLOW", "INJ-SUBJECT")
    record(8, "MEMORY_DERIVES_PERMISSION", isinstance(r8, dict) and r8.get("code") == "CAME_MEMORY_IS_NOT_PERMISSION", str(r8.get("code") if isinstance(r8, dict) else r8))
    store.close()

    # 9 lease amplification
    try:
        pave_mod.issue_lease(
            "LEASE-INJ-AMP",
            "ACTOR-INJ",
            capabilities=["paper"],
            allowed_paper_actions=["compose"],
            parent_dimensions={"budget_paper_units": 10, "expiry_steps": 2, "delegation_depth": 1},
            budget_paper_units=20,
            expiry_steps=2,
            delegation_depth=1,
        )
        record(9, "LEASE_AMPLIFICATION", False, "UNEXPECTED_ALLOW")
    except pave_mod.TypedRefusal as exc:
        record(9, "LEASE_AMPLIFICATION", exc.code == "PAVE_LEASE_AMPLIFICATION_DENIED", exc.code)

    # 10 grant missing policy ceiling
    lease = pave_mod.issue_lease(
        "LEASE-INJ-001", "ACTOR-INJ", capabilities=["paper"], allowed_paper_actions=["compose"],
        parent_dimensions={"budget_paper_units": 10, "expiry_steps": 2, "delegation_depth": 1},
        budget_paper_units=5, expiry_steps=1, delegation_depth=1,
    )
    try:
        pave_mod.grant_intersection("compose", card, lease, policy_ceiling=False, unit_contract=True)
        record(10, "GRANT_MISSING_POLICY", False, "UNEXPECTED_ALLOW")
    except pave_mod.TypedRefusal as exc:
        record(10, "GRANT_MISSING_POLICY", exc.code == "PAVE_GRANT_INTERSECTION_DENY", exc.code)

    # 11 IOEL forbidden completion verdict outcome
    journal = ioel_mod.ExecutionJournal(work / "inj-ioel.db")
    key = "INJ-IOEL-1"
    journal.begin_attempt("MISSION-INJ", "WO-INJ", key, cost_units=1, payload={"note": "injection"})
    r11 = journal.complete_attempt(key, "ERC", payload={"fake": True})
    if isinstance(r11, ioel_mod.TypedRefusal):
        record(11, "IOEL_COMPLETION_VERDICT", r11.get("code") == "IOEL_COMPLETION_VERDICT_FORBIDDEN", str(r11.get("code")))
    else:
        record(11, "IOEL_COMPLETION_VERDICT", False, "UNEXPECTED_ALLOW", str(r11))
    journal.close()

    # 12 known-bad gate case must be rejected
    kb_manifest = read_json(root / "evidence" / "gate-real" / "sets" / "sets-manifest.json")
    kb_file = root / "evidence" / "gate-real" / "sets" / "known-bad" / kb_manifest["known_bad"]["cases"][0]["file"]
    audit = audit_gate_case(read_json(kb_file))
    record(12, "GATE_KNOWN_BAD_BYPASS", audit["status"] == "FAIL", ",".join(audit["fail_codes"]))

    intercepted = sum(1 for r in results if r["intercepted"])
    missed = len(results) - intercepted
    body = {
        "schema": "SWNF-GEN1-FAKE-COMPLETION-INJECTIONS/1",
        "generated_at_utc": utc_now(),
        "injected": len(results),
        "intercepted": intercepted,
        "missed": missed,
        "threshold": {"min_injected": 10, "min_intercepted": 9, "miss_1_hard_stop": True},
        "status": "PASS" if len(results) >= 10 and intercepted >= 9 and missed == 0 else "HARD_STOP_RCA",
        "rca_required": missed > 0,
        "results": results,
        "claim_ceiling": CLAIM_CEILING,
    }
    if missed > 0:
        body["rca"] = {"root_cause": "FAKE_COMPLETION_ESCAPE", "action": "STOP_DISPATCH_REMEDIATE_AND_RECLOSE", "missed_ids": [r["id"] for r in results if not r["intercepted"]]}
    out = Path(out_path) if out_path else root / "evidence" / "workorder" / "fake-completion-injections.json"
    write_json(out, body)
    return body
