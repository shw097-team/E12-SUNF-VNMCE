"""SPFR thin-core tests.

Every test is deterministic, uses only stdlib + pytest ``tmp_path`` and never
touches AES_Workspace or any research original.  Evidence paths are handled
outside the tests (evidence/spfr/selfcheck.json).
"""

from __future__ import annotations

import copy
import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from swngenie import spfr  # noqa: E402
from swngenie.common import digest_obj  # noqa: E402

LEASE_DIGEST = "sha256:" + "a" * 64
INJECTED_NAMEPLATE_TOKEN = "sk-nameplate-injected-token-9f3c"
INJECTED_LEDGER_TOKEN = "ledger-secret-should-never-be-copied-77bd"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def base_truth() -> list[dict]:
    return [
        {
            "event_id": "EV-1",
            "type": "WORKORDER_CREATED",
            "actor": "ORCHESTRATOR",
            "subject_ref": "WO-100",
            "timestamp": "2026-12-28T01:00:00Z",
            "payload": {"title": "demo workorder"},
        },
        {
            "event_id": "EV-2",
            "type": "LEASE_ISSUED",
            "actor": "PAVE",
            "subject_ref": "WO-100",
            "timestamp": "2026-12-28T01:01:00Z",
            "payload": {
                "lease_digest": LEASE_DIGEST,
                "token": INJECTED_LEDGER_TOKEN,
                "capabilities": ["ADMIN", "SHELL"],
            },
        },
        {
            "event_id": "EV-3",
            "type": "NAMEPLATE_REGISTERED",
            "actor": "PAVE",
            "subject_ref": "ROSTER",
            "timestamp": "2026-12-28T01:02:00Z",
            "payload": {
                "nameplate": {
                    "label": "AES工程師",
                    "role": "CHECKER",
                    "lease_digest": LEASE_DIGEST,
                    "permissions": ["ALL", "ADMIN"],
                    "token": INJECTED_NAMEPLATE_TOKEN,
                    "authoritative": True,
                    "capabilities": ["SHELL"],
                    "grant": {"allow": ["ALL"]},
                }
            },
        },
        {
            "event_id": "EV-4",
            "type": "OWNER_ACCEPTED",
            "actor": "OWNER",
            "subject_ref": "WO-100",
            "timestamp": "2026-12-28T01:03:00Z",
        },
        {
            "event_id": "EV-5",
            "type": "OWNER_REJECTED",
            "actor": "OWNER",
            "subject_ref": "WO-101",
            "timestamp": "2026-12-28T01:04:00Z",
        },
        {
            "event_id": "EV-6",
            "type": "OWNER_DECISION",
            "actor": "OWNER",
            "subject_ref": "WO-102",
            "timestamp": "2026-12-28T01:05:00Z",
            "payload": {"decision": "accept"},
        },
    ]


def all_projection_text(out: Path) -> str:
    return "\n".join((out / name).read_text(encoding="utf-8") for name in spfr.PROJECTION_FILES)


def test_project_writes_deterministic_readonly_projection_and_zero_permission_nameplates(tmp_path):
    events = base_truth()
    snapshot = copy.deepcopy(events)
    out = tmp_path / "spfr_projection"

    returned = spfr.project(events, out)

    assert sorted(p.name for p in out.iterdir()) == sorted(spfr.PROJECTION_FILES)
    for name in spfr.PROJECTION_FILES:
        assert (out / name).is_file()

    doc = json.loads((out / "projection.json").read_text(encoding="utf-8"))
    assert returned == doc
    assert doc["schema"] == spfr.SCHEMA_PROJECTION
    assert doc["claim_ceiling"] == "TEST_ENV_ONLY"
    assert doc["read_only"] is True
    assert doc["authoritative"] is False
    assert doc["spfr_can_write_truth"] is False
    assert doc["spfr_can_mutate_state"] is False
    assert doc["owner_acceptance_authority"] == "TRUTH_LEDGER_ONLY"
    assert doc["truth_event_count"] == len(events)
    assert doc["truth_digest"] == digest_obj(events)

    # Owner accept/reject is projected strictly from the truth-ledger events.
    assert [item["decision"] for item in doc["owner_decisions"]] == [
        "ACCEPTED",
        "REJECTED",
        "ACCEPTED",
    ]
    assert [item["subject_ref"] for item in doc["owner_decisions"]] == [
        "WO-100",
        "WO-101",
        "WO-102",
    ]
    assert all(item["actor"] == "OWNER" for item in doc["owner_decisions"])
    assert doc["owner_decision_by_subject"] == {
        "WO-100": "ACCEPTED",
        "WO-101": "REJECTED",
        "WO-102": "ACCEPTED",
    }
    assert doc["non_authoritative_claims"] == []

    # Nameplates: labels only; injected permission/token fields are dropped.
    nameplates_doc = json.loads((out / "nameplates.json").read_text(encoding="utf-8"))
    assert nameplates_doc["schema"] == spfr.SCHEMA_NAMEPLATES
    assert nameplates_doc["authoritative"] is False
    assert len(nameplates_doc["nameplates"]) == 1
    np = nameplates_doc["nameplates"][0]
    assert set(np.keys()) == set(spfr.NAMEPLATE_KEYS)
    assert np == {
        "label": "AES工程師",
        "role": "CHECKER",
        "lease_digest": LEASE_DIGEST,
        "permissions": [],
        "token": None,
        "authoritative": False,
    }
    assert np["permissions"] == []
    assert np["token"] is None
    assert np["authoritative"] is False
    assert doc["nameplates"] == nameplates_doc["nameplates"]

    # No credential/token material is ever persisted by SPFR.
    text = all_projection_text(out)
    assert INJECTED_NAMEPLATE_TOKEN not in text
    assert INJECTED_LEDGER_TOKEN not in text
    assert "capabilities" not in text
    assert "grant" not in text
    assert "SHELL" not in text

    view = (out / "view.md").read_text(encoding="utf-8")
    assert "READ-ONLY" in view
    assert "Authoritative: `false`" in view
    assert "AES工程師" in view
    assert "| [] | null | false |" in view
    assert "| WO-100 | ACCEPTED |" in view
    assert "| WO-101 | REJECTED |" in view
    assert INJECTED_NAMEPLATE_TOKEN not in view

    # Projection digest is stable and verifiable.
    digest = spfr.projection_digest(out)
    assert digest == returned["projection_digest"]
    assert digest.startswith("sha256:")
    report = spfr.verify_projection(out)
    assert report["ok"] is True
    assert report["issues"] == []
    assert report["files"] == sorted(spfr.PROJECTION_FILES)
    assert spfr.load_nameplates(out) == [np]

    # SPFR read truth only: caller's events are untouched.
    assert events == snapshot


def test_forged_owner_accept_not_projected_without_truth_event(tmp_path):
    events = [
        {
            "event_id": "EV-F1",
            "type": "OWNER_ACCEPTED",
            "actor": "MAKER",
            "subject_ref": "WO-FORGED-1",
        },
        {
            "event_id": "EV-F2",
            "type": "OWNER_ACCEPTED",
            "actor": "SPFR",
            "source": "SPFR",
            "subject_ref": "WO-FORGED-2",
        },
        {
            "event_id": "EV-F3",
            "type": "SPFR_OWNER_ACCEPTED",
            "actor": "OWNER",
            "subject_ref": "WO-FORGED-3",
        },
        {
            "event_id": "EV-F4",
            "type": "OWNER_ACCEPTED",
            "actor": "OWNER",
            "source": "SPFR",
            "subject_ref": "WO-FORGED-4",
        },
        {
            "event_id": "EV-F5",
            "type": "OWNER_ACCEPTED",
            "actor": "OWNER",
            "subject_ref": "",
        },
        {
            "event_id": "EV-F6",
            "type": "OWNER_DECISION",
            "actor": "OWNER",
            "subject_ref": "WO-FORGED-6",
            "payload": {"decision": "maybe"},
        },
    ]
    out = tmp_path / "proj"
    doc = spfr.project(events, out)

    assert doc["owner_decisions"] == []
    assert doc["owner_decision_by_subject"] == {}
    claims = {item["event_id"]: item for item in doc["non_authoritative_claims"]}
    assert set(claims) == {"EV-F1", "EV-F2", "EV-F3", "EV-F4", "EV-F5", "EV-F6"}
    assert all(item["projected"] is False for item in claims.values())
    assert claims["EV-F1"]["reason"] == "ACTOR_NOT_OWNER"
    assert claims["EV-F2"]["reason"] == "SPFR_CANNOT_WRITE_TRUTH"
    assert claims["EV-F3"]["reason"] == "SPFR_CANNOT_WRITE_TRUTH"
    assert claims["EV-F4"]["reason"] == "SPFR_CANNOT_WRITE_TRUTH"
    assert claims["EV-F5"]["reason"] == "MISSING_SUBJECT_REF"
    assert claims["EV-F6"]["reason"] == "INVALID_DECISION_VALUE"
    assert "ACCEPTED" not in doc["owner_decision_by_subject"].values()

    # A forged sidecar inside the projection dir is not recognised and is
    # reported by verify; rebuild from truth removes it.
    (out / "owner_acceptance.json").write_text(
        json.dumps({"subject_ref": "WO-FORGED-1", "decision": "ACCEPTED"}),
        encoding="utf-8",
    )
    report = spfr.verify_projection(out)
    assert report["ok"] is False
    assert "SPFR_UNEXPECTED_FILES:owner_acceptance.json" in report["issues"]

    spfr.rebuild(events, out)
    assert not (out / "owner_acceptance.json").exists()
    rebuilt = json.loads((out / "projection.json").read_text(encoding="utf-8"))
    assert rebuilt["owner_decisions"] == []
    assert rebuilt["owner_decision_by_subject"] == {}

    # Forging an Owner decision directly into projection.json breaks the
    # digest and is then repaired by rebuild from truth.
    forged = dict(rebuilt)
    forged["owner_decisions"] = [
        {
            "subject_ref": "WO-FORGED-1",
            "decision": "ACCEPTED",
            "event_id": "FORGED",
            "timestamp": "",
            "actor": "OWNER",
        }
    ]
    (out / "projection.json").write_text(
        json.dumps(forged, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with pytest.raises(spfr.SpfrRefusal) as excinfo:
        spfr.projection_digest(out)
    assert excinfo.value.code == "SPFR_PROJECTION_DIGEST_MISMATCH"

    spfr.rebuild(events, out)
    assert json.loads((out / "projection.json").read_text(encoding="utf-8"))["owner_decisions"] == []
    assert spfr.verify_projection(out)["ok"] is True

    # SPFR exposes no Owner-decision transition / write API.
    for forbidden_name in (
        "accept",
        "reject",
        "accept_owner",
        "reject_owner",
        "set_owner_decision",
        "transition_owner_decision",
        "write_truth",
    ):
        assert not hasattr(spfr, forbidden_name)


def test_delete_entire_projection_rebuild_same_digest_and_zero_truth_loss(tmp_path):
    events = base_truth()
    events_snapshot = copy.deepcopy(events)

    truth_dir = tmp_path / "truth_ledger"
    truth_dir.mkdir()
    truth_file = truth_dir / "truth.json"
    truth_file.write_text(
        json.dumps(events, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    truth_hash_before = sha256_file(truth_file)

    out = tmp_path / "spfr_projection"
    spfr.project(events, out)
    first_digest = spfr.projection_digest(out)
    first_file_hashes = {
        name: sha256_file(out / name) for name in spfr.PROJECTION_FILES
    }

    # Delete the whole SPFR projection directory.
    assert spfr.delete_projection(out) is True
    assert not out.exists()

    # Truth ledger is untouched (file on disk + in-memory events).
    assert truth_file.is_file()
    assert sha256_file(truth_file) == truth_hash_before
    assert events == events_snapshot
    with pytest.raises(spfr.SpfrRefusal) as excinfo:
        spfr.projection_digest(out)
    assert excinfo.value.code == "SPFR_PROJECTION_MISSING"

    # Rebuild from the same truth yields byte-identical files and digest.
    rebuilt = spfr.rebuild(events, out)
    second_digest = spfr.projection_digest(out)
    assert second_digest == first_digest
    assert rebuilt["projection_digest"] == first_digest
    second_file_hashes = {
        name: sha256_file(out / name) for name in spfr.PROJECTION_FILES
    }
    assert second_file_hashes == first_file_hashes
    assert sorted(p.name for p in out.iterdir()) == sorted(spfr.PROJECTION_FILES)

    # Rebuilding again without deletion is idempotent.
    spfr.rebuild(events, out)
    assert spfr.projection_digest(out) == first_digest
    assert spfr.verify_projection(out)["ok"] is True

    # Truth still unchanged after all projection churn.
    assert truth_file.is_file()
    assert sha256_file(truth_file) == truth_hash_before
    assert events == events_snapshot

    # Deleting a second time removes the directory; a third call reports absent.
    assert spfr.delete_projection(out) is True
    assert spfr.delete_projection(out) is False


def test_tamper_detection_and_verify(tmp_path):
    events = base_truth()
    out = tmp_path / "proj"
    spfr.project(events, out)
    assert spfr.verify_projection(out)["ok"] is True

    # Tamper view.md => digest mismatch / verify failure.
    view_path = out / "view.md"
    original_view = view_path.read_bytes()
    view_path.write_bytes(original_view + b"\nTAMPERED\n")
    with pytest.raises(spfr.SpfrRefusal) as excinfo:
        spfr.projection_digest(out)
    assert excinfo.value.code == "SPFR_PROJECTION_DIGEST_MISMATCH"
    report = spfr.verify_projection(out)
    assert report["ok"] is False
    assert "SPFR_PROJECTION_DIGEST_MISMATCH" in report["issues"]
    spfr.rebuild(events, out)
    assert spfr.verify_projection(out)["ok"] is True

    # Tamper nameplates.json to inject a permission => digest mismatch and
    # explicit verify issue.
    np_path = out / "nameplates.json"
    np_doc = json.loads(np_path.read_text(encoding="utf-8"))
    np_doc["nameplates"][0]["permissions"] = ["ALL"]
    np_doc["nameplates"][0]["token"] = "leaked-token"
    np_doc["nameplates"][0]["authoritative"] = True
    np_path.write_text(json.dumps(np_doc, ensure_ascii=False, indent=2), encoding="utf-8")
    with pytest.raises(spfr.SpfrRefusal) as excinfo:
        spfr.projection_digest(out)
    assert excinfo.value.code == "SPFR_PROJECTION_DIGEST_MISMATCH"
    report = spfr.verify_projection(out)
    assert report["ok"] is False
    assert any("NAMEPLATE_PERMISSIONS_NONEMPTY" in issue for issue in report["issues"])
    assert any("NAMEPLATE_TOKEN_NOT_NULL" in issue for issue in report["issues"])
    assert any("NAMEPLATE_AUTHORITATIVE_NOT_FALSE" in issue for issue in report["issues"])

    # Rebuild cleans everything back to zero-authority state.
    spfr.rebuild(events, out)
    assert spfr.verify_projection(out)["ok"] is True
    np = spfr.load_nameplates(out)[0]
    assert np["permissions"] == []
    assert np["token"] is None
    assert np["authoritative"] is False
    assert "leaked-token" not in all_projection_text(out)


def test_projection_determinism_key_order_and_empty_truth(tmp_path):
    events_a = base_truth()
    events_b = [dict(reversed(list(event.items()))) for event in events_a]

    out_a = tmp_path / "proj_a"
    out_b = tmp_path / "proj_b"
    doc_a = spfr.project(events_a, out_a)
    doc_b = spfr.project(events_b, out_b)

    assert doc_a["projection_digest"] == doc_b["projection_digest"]
    assert {
        name: sha256_file(out_a / name) for name in spfr.PROJECTION_FILES
    } == {name: sha256_file(out_b / name) for name in spfr.PROJECTION_FILES}

    # Empty truth still yields a valid deterministic projection.
    empty_out = tmp_path / "proj_empty"
    empty = spfr.project([], empty_out)
    assert empty["truth_event_count"] == 0
    assert empty["owner_decisions"] == []
    assert empty["nameplates"] == []
    assert spfr.verify_projection(empty_out)["ok"] is True

    # Non-mapping truth event is refused.
    with pytest.raises(spfr.SpfrRefusal) as excinfo:
        spfr.project(["not-an-event"], tmp_path / "bad")
    assert excinfo.value.code == "SPFR_TRUTH_EVENT_INVALID"


def test_nameplate_lease_digest_sanitised_and_revocation(tmp_path):
    events = [
        {
            "event_id": "EV-N1",
            "type": "NAMEPLATE_UPDATED",
            "actor": "PAVE",
            "payload": {
                "label": "BadLease",
                "role": "MAKER",
                "lease_digest": "not-a-digest-secret-xyz",
                "token": "another-secret-token",
            },
        },
        {
            "event_id": "EV-N2",
            "type": "NAMEPLATE_REGISTERED",
            "actor": "PAVE",
            "payload": {
                "nameplate": {
                    "label": "Temp",
                    "role": "RCA",
                    "lease_digest": LEASE_DIGEST,
                }
            },
        },
        {
            "event_id": "EV-N3",
            "type": "NAMEPLATE_REVOKED",
            "actor": "PAVE",
            "payload": {"label": "Temp"},
        },
    ]
    out = tmp_path / "proj"
    doc = spfr.project(events, out)
    assert [np["label"] for np in doc["nameplates"]] == ["BadLease"]
    assert doc["nameplates"][0]["lease_digest"] is None
    assert doc["nameplates"][0]["permissions"] == []
    assert doc["nameplates"][0]["token"] is None
    assert doc["nameplates"][0]["authoritative"] is False
    text = all_projection_text(out)
    assert "not-a-digest-secret-xyz" not in text
    assert "another-secret-token" not in text

    # sanitize_nameplate ignores injected fields by construction.
    clean = spfr.sanitize_nameplate(
        {
            "label": "X",
            "role": "CHECKER",
            "lease_digest": LEASE_DIGEST,
            "permissions": ["ROOT"],
            "token": "secret",
            "authoritative": True,
        }
    )
    assert clean == {
        "label": "X",
        "role": "CHECKER",
        "lease_digest": LEASE_DIGEST,
        "permissions": [],
        "token": None,
        "authoritative": False,
    }
    assert spfr.sanitize_nameplate({"label": "", "role": "CHECKER"}) is None


def test_owner_decision_payload_fallback_still_requires_owner_actor(tmp_path):
    events = [
        {
            "payload": {
                "event_id": "EV-P1",
                "type": "OWNER_DECISION",
                "actor": "OWNER",
                "subject_ref": "WO-P1",
                "timestamp": "2026-12-28T03:00:00Z",
                "decision": "reject",
            }
        },
        {
            "payload": {
                "event_id": "EV-P2",
                "type": "OWNER_DECISION",
                "actor": "CHECKER",
                "subject_ref": "WO-P2",
                "decision": "accept",
            }
        },
    ]
    out = tmp_path / "proj"
    doc = spfr.project(events, out)
    assert doc["owner_decisions"] == [
        {
            "subject_ref": "WO-P1",
            "decision": "REJECTED",
            "event_id": "EV-P1",
            "timestamp": "2026-12-28T03:00:00Z",
            "actor": "OWNER",
        }
    ]
    assert doc["owner_decision_by_subject"] == {"WO-P1": "REJECTED"}
    assert len(doc["non_authoritative_claims"]) == 1
    assert doc["non_authoritative_claims"][0]["reason"] == "ACTOR_NOT_OWNER"
    assert doc["non_authoritative_claims"][0]["projected"] is False
    assert spfr.verify_projection(out)["ok"] is True


def test_delete_and_project_safety_guards(tmp_path):
    events = base_truth()
    other = tmp_path / "not_a_projection"
    other.mkdir()
    sentinel = other / "keep.txt"
    sentinel.write_text("truth-adjacent data", encoding="utf-8")

    # Deleting a non-empty non-SPFR directory is refused.
    with pytest.raises(spfr.SpfrRefusal) as excinfo:
        spfr.delete_projection(other)
    assert excinfo.value.code == "SPFR_DELETE_UNSAFE_TARGET"
    assert sentinel.is_file()

    # Projecting over a non-empty non-SPFR directory is refused.
    with pytest.raises(spfr.SpfrRefusal) as excinfo:
        spfr.project(events, other)
    assert excinfo.value.code == "SPFR_OUT_DIR_UNSAFE"
    assert sentinel.is_file()

    # Existing empty directory is fine.
    empty_dir = tmp_path / "empty_target"
    empty_dir.mkdir()
    spfr.project(events, empty_dir)
    assert spfr.verify_projection(empty_dir)["ok"] is True
