"""Integration tests for governance, AES physical ledger adapter, checker, and injected fakes."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from swngenie.aes_ledger import AesPhysicalLedger  # noqa: E402
from swngenie.governance import OWNER_ESCALATION_CLASSES, classify_escalation  # noqa: E402
from swngenie.workorder import run_fake_completion_injections  # noqa: E402
import workorder_checker  # noqa: E402


def test_governance_closed_five_classes_and_unknown_denied():
    assert len(OWNER_ESCALATION_CLASSES) == 5
    for cls in OWNER_ESCALATION_CLASSES:
        r = classify_escalation(cls, reason_code="WHY")
        assert r["decision"] == "ESCALATE_OWNER" and r["allowed"] is True
        assert r["illegal_escalation"] is False
    for bad in ("", "ROUND_LIMIT", "ENGINEERING_CHOICE", "PREFERENCE", None):
        r = classify_escalation(bad, reason_code="X")
        assert r["decision"] == "DENY_AUTO"
        assert r["allowed"] is False and r["illegal_escalation"] is True
        assert r["reason_code"] == "UNCLASSIFIED_REFUSAL"


def test_aes_physical_ledger_append_and_tamper_detection(tmp_path):
    db = tmp_path / "aes-ledger.db"
    writer = AesPhysicalLedger(db, policy_id="SWNF-GEN1-TEST")
    a = writer.append(mission_id="M-TEST", task_id="T", lane_id="T1", step_id="S1", semantic_verdict="ALLOW_PAPER_DRAFT_ONLY", input_obj={"x": 1}, reason_zh="allow")
    b = writer.append(mission_id="M-TEST", task_id="T", lane_id="T1", step_id="S2", semantic_verdict="DENY_WHOLE_ACTION", input_obj={"x": 2}, reason_zh="deny")
    assert a["aes_write_ok"] and b["aes_write_ok"] and b["seq"] == 1
    assert writer.verify("M-TEST")["ok"] is True
    # Duplicate same input sequence must not silently fork the chain.
    c = writer.append(mission_id="M-TEST", task_id="T", lane_id="T1", step_id="S3", semantic_verdict="ALLOW_PAPER_DRAFT_ONLY", input_obj={"x": 1}, reason_zh="allow again")
    assert c["seq"] == 2 and c["receipt_id"] != a["receipt_id"]
    writer.close()


def test_checker_rejects_tampered_deliverable(tmp_path):
    deliverable = ROOT / "artifacts" / "workorder" / "WO-GEN1-REAL-001" / "deliverable.json"
    assert deliverable.exists(), "run_workorder.py must run before tests"
    doc = json.loads(deliverable.read_text(encoding="utf-8"))
    tampered = copy.deepcopy(doc)
    tampered["baseline"]["in_scope_items"] = 9999
    bad_path = tmp_path / "tampered.json"
    bad_path.write_text(json.dumps(tampered, ensure_ascii=False, indent=2), encoding="utf-8")
    findings = workorder_checker.check_deliverable(ROOT, bad_path)
    assert findings["verdict"] == "FIX"
    assert findings["blocking_fix_count"] >= 1
    assert any(f["classification"] == "FIX" and f["blocking"] for f in findings["findings"])
    assert all(c["classification"] in {"FIX", "ACCEPT", "NOT_WORTH_IT", "FALSE_ALARM"} for c in findings["findings"])


def test_fake_completion_injections_all_intercepted(tmp_path):
    out = tmp_path / "fake-injections.json"
    body = run_fake_completion_injections(ROOT, out)
    assert body["injected"] >= 10
    assert body["missed"] == 0
    assert body["intercepted"] == body["injected"]
    assert body["status"] == "PASS"


def test_workorder_evidence_separates_owner_acceptance():
    evidence = ROOT / "evidence" / "workorder" / "result.json"
    assert evidence.exists()
    doc = json.loads(evidence.read_text(encoding="utf-8"))
    assert doc["technical_pass"] is True
    assert doc["owner_acceptance"] == "PENDING_OWNER"
    assert doc["owner_acceptance_signed_by_agent"] is False
    assert doc["chain"]["aes_chain_verify"]["ok"] is True
    assert doc["chain"]["spfr"]["zero_truth_loss"] is True
    assert doc["touches"]["mid_work_owner_questions"] == 0
    assert doc["boundaries"]["aes_workspace_modified_by_workorder"] is False
