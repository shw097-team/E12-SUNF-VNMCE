"""SPFR — zero-authority read-only projection face.

SPFR is the "face" of SWNF GENIE, not a second system of record.  It reads the
truth ledger (supplied by the caller as plain JSON-compatible events) and
materialises a deterministic, read-only projection:

    <out_dir>/projection.json
    <out_dir>/view.md
    <out_dir>/nameplates.json

Hard invariants implemented here:

* SPFR never writes the truth ledger and never transitions Owner decisions.
  Owner accept/reject is *projected* only from truth-ledger events whose actor
  is ``OWNER``; non-OWNER claims and SPFR-authored claims are never projected
  as decisions.
* Nameplates are labels, not agents.  A projected nameplate contains only
  ``label``, ``role``, ``lease_digest`` plus the zero-authority constants
  ``permissions=[]``, ``token=null``, ``authoritative=false``.  Injected
  permission/token/grant fields in truth events are dropped, never honoured.
* The projection directory can be deleted wholesale without losing truth;
  rebuilding from the same truth produces byte-identical files and the same
  projection digest.

All output is ``TEST_ENV_ONLY``; there is no network or OS-privilege activity.
"""

from __future__ import annotations

import json
import os
import shutil
import stat
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

from .common import CLAIM_CEILING, DIGEST_RE, digest_obj, sha256_bytes, sha256_text

SCHEMA_PROJECTION = "SPFR-PROJECTION/1"
SCHEMA_NAMEPLATES = "SPFR-NAMEPLATES/1"

PROJECTION_FILE = "projection.json"
VIEW_FILE = "view.md"
NAMEPLATES_FILE = "nameplates.json"
PROJECTION_FILES = (PROJECTION_FILE, VIEW_FILE, NAMEPLATES_FILE)

# Every projected nameplate has exactly these keys - nothing else survives.
NAMEPLATE_KEYS = (
    "label",
    "role",
    "lease_digest",
    "permissions",
    "token",
    "authoritative",
)


class SpfrRefusal(Exception):
    """Typed refusal envelope (G0-03 shape)."""

    def __init__(
        self,
        code: str,
        *,
        phase: str = "SPFR",
        subject_ref: str = "",
        reason: str = "",
        evidence_ref: str = "",
        retryable: bool = False,
    ) -> None:
        self.code = code
        self.phase = phase
        self.subject_ref = subject_ref
        self.reason = reason
        self.evidence_ref = evidence_ref
        self.retryable = bool(retryable)
        super().__init__(f"{code}: {reason}")

    def envelope(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "phase": self.phase,
            "subject_ref": self.subject_ref,
            "reason": self.reason,
            "evidence_ref": self.evidence_ref,
            "retryable": self.retryable,
        }

    as_envelope = envelope

    def __repr__(self) -> str:  # pragma: no cover - debugging helper
        return f"SpfrRefusal(code={self.code!r}, reason={self.reason!r})"


# ---------------------------------------------------------------------------
# Small normalisation helpers (never mutate the caller's truth events)
# ---------------------------------------------------------------------------


def _norm_token(value: Any) -> str:
    if isinstance(value, str):
        return value.strip().upper()
    if isinstance(value, Mapping):
        for key in ("id", "name", "role", "actor", "kind"):
            if key in value:
                got = _norm_token(value.get(key))
                if got:
                    return got
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(value).strip().upper()
    return ""


def _first_text(mapping: Mapping[str, Any], keys: Sequence[str]) -> str:
    for key in keys:
        if key in mapping:
            raw = mapping.get(key)
            if isinstance(raw, str):
                val = raw.strip()
                if val:
                    return val
            elif isinstance(raw, (int, float)) and not isinstance(raw, bool):
                return str(raw)
            elif isinstance(raw, Mapping):
                got = _norm_token(raw)
                if got:
                    return str(raw.get("id") or raw.get("subject_ref") or got)
    return ""


def _event_type(event: Mapping[str, Any], payload: Mapping[str, Any]) -> str:
    for key in ("type", "event_type", "kind", "event"):
        raw = event.get(key)
        if isinstance(raw, str) and raw.strip():
            return raw.strip().upper()
    ptype = payload.get("type")
    if isinstance(ptype, str) and ptype.strip():
        return ptype.strip().upper()
    return ""


def _payload_of(event: Mapping[str, Any]) -> Mapping[str, Any]:
    payload = event.get("payload")
    if isinstance(payload, Mapping):
        return payload
    data = event.get("data")
    if isinstance(data, Mapping):
        return data
    return {}


def _origins(event: Mapping[str, Any]) -> list[str]:
    found: list[str] = []
    for key in (
        "actor",
        "by",
        "principal",
        "source",
        "producer",
        "written_by",
        "emitter",
        "author",
        "module",
        "origin",
    ):
        if key in event:
            got = _norm_token(event.get(key))
            if got:
                found.append(got)
    return found


def _actor_of(event: Mapping[str, Any]) -> str:
    for key in ("actor", "by", "principal", "role"):
        if key in event:
            got = _norm_token(event.get(key))
            if got:
                return got
    # Some ledger emitters carry the actor only on a "source" field.
    return _norm_token(event.get("source"))


def _subject_ref(event: Mapping[str, Any]) -> str:
    return _first_text(
        event,
        (
            "subject_ref",
            "subject",
            "target_ref",
            "target",
            "workorder_id",
            "work_order_id",
            "task_id",
            "ref",
        ),
    )


def _event_id(event: Mapping[str, Any], index: int) -> str:
    raw = _first_text(event, ("event_id", "id", "event_uid", "uid"))
    return raw if raw else f"EVT-{index:06d}"


def _timestamp(event: Mapping[str, Any]) -> str:
    raw = _first_text(event, ("timestamp", "ts", "at", "time", "created_at", "recorded_at", "occurred_at"))
    return raw


def _decision_intent(etype: str, payload: Mapping[str, Any]) -> tuple[str | None, bool]:
    """Return (decision, looks_like_owner_decision) without trusting actor."""
    if not etype:
        return None, False

    if etype.startswith("SPFR_OWNER_") or (etype.startswith("SPFR") and "OWNER" in etype):
        return None, True

    if "OWNER" in etype and "ACCEPT" in etype and "REJECT" not in etype:
        return "ACCEPTED", True
    if "OWNER" in etype and "REJECT" in etype:
        return "REJECTED", True
    if etype in ("OWNER_DECISION", "OWNER_DECIDED") or etype.startswith("OWNER_DECISION_"):
        decision = payload.get("decision")
        if decision is None:
            decision = payload.get("owner_decision")
        if decision is None:
            decision = payload.get("verdict")
        if decision is None:
            decision = payload.get("accept")
        if decision is None:
            decision = payload.get("accepted")
        if isinstance(decision, bool):
            return ("ACCEPTED" if decision else "REJECTED"), True
        if isinstance(decision, str):
            token = decision.strip().upper()
            if token in {"ACCEPT", "ACCEPTED", "APPROVE", "APPROVED", "YES", "TRUE"}:
                return "ACCEPTED", True
            if token in {"REJECT", "REJECTED", "DECLINE", "DECLINED", "NO", "FALSE"}:
                return "REJECTED", True
        return None, True
    return None, False


def _is_nameplate_event(etype: str) -> bool:
    if not etype:
        return False
    if "NAMEPLATE" in etype:
        return True
    return etype in {"ROSTER_UPSERT", "ROSTER_NAMEPLATE_UPSERT", "SEAT_BADGE_ISSUED"}


def _is_revoke_event(etype: str) -> bool:
    return any(word in etype for word in ("REVOKE", "REVOKED", "RETIRE", "RETIRED", "REMOVE", "REMOVED"))


def sanitize_nameplate(raw: Mapping[str, Any] | Any) -> dict[str, Any] | None:
    """Return a zero-authority nameplate or ``None`` if label/role are invalid.

    Only ``label``, ``role`` and a syntactically valid ``lease_digest`` are
    copied.  Every other field (permissions, token, capabilities, grant,
    authoritative, ...) is dropped by construction.
    """
    if not isinstance(raw, Mapping):
        return None
    source: Mapping[str, Any] = raw
    inner = raw.get("nameplate")
    if isinstance(inner, Mapping):
        merged = dict(raw)
        merged.update(inner)
        source = merged

    label = source.get("label")
    if not isinstance(label, str) or not label.strip():
        label = source.get("display_name")
    role = source.get("role")
    if not isinstance(role, str) or not role.strip():
        role = source.get("seat_role")

    if not isinstance(label, str) or not label.strip():
        return None
    if not isinstance(role, str) or not role.strip():
        return None

    lease = source.get("lease_digest")
    if lease is None:
        lease_obj = source.get("lease")
        if isinstance(lease_obj, Mapping):
            lease = lease_obj.get("lease_digest")
    if isinstance(lease, str):
        lease = lease.strip()
        if not DIGEST_RE.fullmatch(lease):
            lease = None
    else:
        lease = None

    return {
        "label": label.strip(),
        "role": role.strip(),
        "lease_digest": lease,
        "permissions": [],
        "token": None,
        "authoritative": False,
    }


def _nameplate_candidates(event: Mapping[str, Any], payload: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    out: list[Mapping[str, Any]] = []
    for container in (payload, event):
        if not isinstance(container, Mapping):
            continue
        many = container.get("nameplates")
        if isinstance(many, (list, tuple)):
            out.extend(item for item in many if isinstance(item, Mapping))
        one = container.get("nameplate")
        if isinstance(one, Mapping):
            out.append(one)
    if out:
        return out

    merged: dict[str, Any] = {}
    for container in (event, payload):  # payload overrides event
        if not isinstance(container, Mapping):
            continue
        for key in ("label", "display_name", "role", "seat_role", "lease_digest", "lease"):
            if key in container:
                merged[key] = container[key]
    return [merged] if merged else []


def _revoke_label(event: Mapping[str, Any], payload: Mapping[str, Any]) -> str:
    for container in (payload.get("nameplate"), payload, event):
        if isinstance(container, Mapping):
            for key in ("label", "display_name"):
                value = container.get(key)
                if isinstance(value, str) and value.strip():
                    return value.strip()
    return ""


def _apply_nameplate_event(
    etype: str,
    event: Mapping[str, Any],
    payload: Mapping[str, Any],
    store: dict[str, dict[str, Any]],
) -> None:
    if _is_revoke_event(etype):
        label = _revoke_label(event, payload)
        if label:
            for key in [k for k, v in store.items() if v.get("label") == label]:
                store.pop(key, None)
        return

    for candidate in _nameplate_candidates(event, payload):
        clean = sanitize_nameplate(candidate)
        if clean is not None:
            store[clean["label"]] = clean


# ---------------------------------------------------------------------------
# Deterministic rendering / serialisation
# ---------------------------------------------------------------------------


def _dump_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def _write_utf8(path: Path, text: str) -> None:
    # Write exact bytes so hashes are identical on every platform/newline mode.
    path.write_bytes(text.encode("utf-8"))


def _md_cell(value: Any) -> str:
    if value is None:
        return ""
    text = str(value).replace("\r", " ").replace("\n", " ")
    return text.replace("|", "\\|")


def _nameplates_document(nameplates: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    # Re-sanitise defensively so derived files can never carry extra fields.
    clean_items: list[dict[str, Any]] = []
    for item in nameplates:
        clean = sanitize_nameplate(item)
        if clean is not None:
            clean_items.append(clean)
    clean_items.sort(key=lambda x: (x["label"], x["role"], x["lease_digest"] or ""))
    return {
        "schema": SCHEMA_NAMEPLATES,
        "claim_ceiling": CLAIM_CEILING,
        "authoritative": False,
        "zero_permission": True,
        "nameplates": clean_items,
    }


def _render_view(model: Mapping[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# SPFR Projection (READ-ONLY)")
    lines.append("")
    lines.append(f"- Claim ceiling: `{CLAIM_CEILING}`")
    lines.append("- Module: `SPFR` (projection face; zero authority)")
    lines.append("- Projection read-only: `true`")
    lines.append("- Authoritative: `false`")
    lines.append("- SPFR can write truth: `false`")
    lines.append("- SPFR can mutate state: `false`")
    lines.append(f"- Truth ledger digest: `{model.get('truth_digest', '')}`")
    lines.append(f"- Truth events: {model.get('truth_event_count', 0)}")
    lines.append(f"- Non-authoritative claims ignored: {len(model.get('non_authoritative_claims', []))}")
    lines.append("")
    lines.append("## Truth ledger events")
    lines.append("")
    events = model.get("events", [])
    if events:
        lines.append("| # | event_id | type | actor | subject_ref | timestamp |")
        lines.append("|---:|---|---|---|---|---|")
        for idx, ev in enumerate(events):
            lines.append(
                "| {idx} | {eid} | {typ} | {actor} | {subject} | {ts} |".format(
                    idx=idx,
                    eid=_md_cell(ev.get("event_id", "")),
                    typ=_md_cell(ev.get("type", "")),
                    actor=_md_cell(ev.get("actor", "")),
                    subject=_md_cell(ev.get("subject_ref", "")),
                    ts=_md_cell(ev.get("timestamp", "")),
                )
            )
    else:
        lines.append("_No truth events._")
    lines.append("")
    lines.append("## Owner decisions (projected from truth ledger only)")
    lines.append("")
    decisions = model.get("owner_decisions", [])
    if decisions:
        lines.append("| subject_ref | decision | event_id | timestamp |")
        lines.append("|---|---|---|---|")
        for item in decisions:
            lines.append(
                "| {subject} | {decision} | {eid} | {ts} |".format(
                    subject=_md_cell(item.get("subject_ref", "")),
                    decision=_md_cell(item.get("decision", "")),
                    eid=_md_cell(item.get("event_id", "")),
                    ts=_md_cell(item.get("timestamp", "")),
                )
            )
    else:
        lines.append("_No Owner decision present in truth ledger._")
    lines.append("")
    lines.append("## Nameplates (labels only; zero permissions; never authoritative)")
    lines.append("")
    nameplates = model.get("nameplates", [])
    if nameplates:
        lines.append("| label | role | lease_digest | permissions | token | authoritative |")
        lines.append("|---|---|---|---|---|---|")
        for item in nameplates:
            lines.append(
                "| {label} | {role} | {lease} | [] | null | false |".format(
                    label=_md_cell(item.get("label", "")),
                    role=_md_cell(item.get("role", "")),
                    lease=_md_cell(item.get("lease_digest") or ""),
                )
            )
    else:
        lines.append("_No nameplates projected._")
    lines.append("")
    lines.append("> This file is a derived, read-only projection. Truth is the append-only ledger;")
    lines.append("> deleting this projection directory loses zero truth. Owner accept/reject is")
    lines.append("> shown only when an OWNER-attributed truth-ledger event exists.")
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Model construction from truth events
# ---------------------------------------------------------------------------


def _coerce_truth_events(truth_events: Iterable[Mapping[str, Any]] | Sequence[Mapping[str, Any]]) -> list[Any]:
    if isinstance(truth_events, (str, bytes, Mapping)):
        raise SpfrRefusal(
            "SPFR_TRUTH_EVENTS_INVALID",
            phase="PROJECT",
            subject_ref="truth_ledger",
            reason="truth_events must be a sequence of event mappings",
        )
    try:
        events = list(truth_events)
    except TypeError as exc:
        raise SpfrRefusal(
            "SPFR_TRUTH_EVENTS_INVALID",
            phase="PROJECT",
            subject_ref="truth_ledger",
            reason=f"truth_events is not iterable: {exc}",
        ) from exc
    for idx, ev in enumerate(events):
        if not isinstance(ev, Mapping):
            raise SpfrRefusal(
                "SPFR_TRUTH_EVENT_INVALID",
                phase="PROJECT",
                subject_ref=f"event[{idx}]",
                reason="truth event must be a mapping",
            )
    return events


def _build_model(truth_events: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    try:
        truth_digest = digest_obj(list(truth_events))
    except (TypeError, ValueError) as exc:
        raise SpfrRefusal(
            "SPFR_TRUTH_NOT_SERIALIZABLE",
            phase="PROJECT",
            subject_ref="truth_ledger",
            reason=f"truth ledger is not canonical-JSON serialisable: {exc}",
        ) from exc

    normalized_events: list[dict[str, Any]] = []
    owner_decisions: list[dict[str, Any]] = []
    owner_by_subject: dict[str, str] = {}
    non_authoritative_claims: list[dict[str, Any]] = []
    nameplates: dict[str, dict[str, Any]] = {}

    for index, event in enumerate(truth_events):
        payload = _payload_of(event)
        etype = _event_type(event, payload)
        origins = _origins(event) + _origins(payload)
        actor = _actor_of(event) or _actor_of(payload)
        subject = _subject_ref(event) or _subject_ref(payload)
        eid = _event_id(event, index)
        if eid == f"EVT-{index:06d}":
            payload_eid = _first_text(payload, ("event_id", "id", "event_uid", "uid"))
            if payload_eid:
                eid = payload_eid
        ts = _timestamp(event) or _timestamp(payload)

        normalized_events.append(
            {
                "index": index,
                "event_id": eid,
                "type": etype,
                "actor": actor,
                "subject_ref": subject,
                "timestamp": ts,
            }
        )

        spfr_origin = "SPFR" in origins or etype.startswith("SPFR")

        decision, decision_like = _decision_intent(etype, payload)
        if decision_like:
            reason = ""
            if spfr_origin:
                reason = "SPFR_CANNOT_WRITE_TRUTH"
            elif actor != "OWNER":
                reason = "ACTOR_NOT_OWNER"
            elif decision is None:
                reason = "INVALID_DECISION_VALUE"
            elif not subject:
                reason = "MISSING_SUBJECT_REF"

            if reason:
                non_authoritative_claims.append(
                    {
                        "event_id": eid,
                        "type": etype,
                        "actor": actor,
                        "reason": reason,
                        "projected": False,
                    }
                )
            else:
                owner_decisions.append(
                    {
                        "subject_ref": subject,
                        "decision": decision,
                        "event_id": eid,
                        "timestamp": ts,
                        "actor": "OWNER",
                    }
                )
                owner_by_subject[subject] = str(decision)

        if _is_nameplate_event(etype):
            if spfr_origin:
                non_authoritative_claims.append(
                    {
                        "event_id": eid,
                        "type": etype,
                        "actor": actor,
                        "reason": "SPFR_CANNOT_WRITE_TRUTH",
                        "projected": False,
                    }
                )
            else:
                _apply_nameplate_event(etype, event, payload, nameplates)

    nameplate_list = sorted(
        nameplates.values(),
        key=lambda x: (x["label"], x["role"], x["lease_digest"] or ""),
    )

    return {
        "schema": SCHEMA_PROJECTION,
        "module": "SPFR",
        "claim_ceiling": CLAIM_CEILING,
        "read_only": True,
        "authoritative": False,
        "spfr_can_write_truth": False,
        "spfr_can_mutate_state": False,
        "owner_acceptance_authority": "TRUTH_LEDGER_ONLY",
        "truth_digest": truth_digest,
        "truth_event_count": len(truth_events),
        "events": normalized_events,
        "owner_decisions": owner_decisions,
        "owner_decision_by_subject": {key: owner_by_subject[key] for key in sorted(owner_by_subject)},
        "non_authoritative_claims": non_authoritative_claims,
        "nameplates": nameplate_list,
    }


# ---------------------------------------------------------------------------
# Path safety / file operations
# ---------------------------------------------------------------------------


def _coerce_out_dir(out_dir: os.PathLike[str] | str) -> Path:
    if isinstance(out_dir, str) and not out_dir.strip():
        raise SpfrRefusal(
            "SPFR_OUT_DIR_UNSAFE",
            phase="PROJECT",
            subject_ref="out_dir",
            reason="out_dir must not be empty",
        )
    path = Path(out_dir)
    if len(path.parts) == 0:
        raise SpfrRefusal(
            "SPFR_OUT_DIR_UNSAFE",
            phase="PROJECT",
            subject_ref=str(path),
            reason="out_dir must name a directory path",
        )
    return path


def _assert_safe_dir_path(path: Path, *, phase: str) -> Path:
    if path.is_symlink():
        raise SpfrRefusal(
            "SPFR_OUT_DIR_UNSAFE",
            phase=phase,
            subject_ref=str(path),
            reason="refusing to operate on a symlinked projection path",
        )
    resolved = path.resolve(strict=False)
    if resolved == Path(resolved.anchor):
        raise SpfrRefusal(
            "SPFR_OUT_DIR_UNSAFE",
            phase=phase,
            subject_ref=str(path),
            reason="refusing filesystem root as projection directory",
        )
    try:
        cwd = Path.cwd().resolve()
    except OSError:  # pragma: no cover - defensive
        cwd = None
    if cwd is not None and (resolved == cwd or resolved in cwd.parents):
        raise SpfrRefusal(
            "SPFR_OUT_DIR_UNSAFE",
            phase=phase,
            subject_ref=str(path),
            reason="refusing working directory or one of its ancestors as projection directory",
        )
    try:
        if resolved == Path.home().resolve():
            raise SpfrRefusal(
                "SPFR_OUT_DIR_UNSAFE",
                phase=phase,
                subject_ref=str(path),
                reason="refusing home directory as projection directory",
            )
    except OSError:  # pragma: no cover
        pass
    return resolved


def _looks_like_projection(directory: Path) -> bool:
    marker = directory / PROJECTION_FILE
    if not marker.is_file():
        return False
    try:
        doc = json.loads(marker.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return False
    return isinstance(doc, dict) and doc.get("schema") == SCHEMA_PROJECTION


def _on_rm_error(func: Any, path: str, exc_info: Any) -> None:  # pragma: no cover - Windows readonly path
    try:
        os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
        func(path)
    except Exception:
        raise


def _remove_projection_dir(directory: Path) -> None:
    shutil.rmtree(directory, onerror=_on_rm_error)


def _prepare_output_dir(path: Path) -> Path:
    resolved = _assert_safe_dir_path(path, phase="PROJECT")
    if resolved.exists():
        if not resolved.is_dir():
            raise SpfrRefusal(
                "SPFR_OUT_DIR_UNSAFE",
                phase="PROJECT",
                subject_ref=str(path),
                reason="out_dir exists and is not a directory",
            )
        entries = list(resolved.iterdir())
        if entries:
            if not _looks_like_projection(resolved):
                raise SpfrRefusal(
                    "SPFR_OUT_DIR_UNSAFE",
                    phase="PROJECT",
                    subject_ref=str(path),
                    reason="refusing to overwrite a non-empty directory that is not an SPFR projection",
                )
            _remove_projection_dir(resolved)
        else:
            # Empty target directory: acceptable.
            pass
    return resolved


def _projection_digest_from_parts(model: Mapping[str, Any], view_bytes: bytes, nameplates_bytes: bytes) -> str:
    return digest_obj(
        {
            "projection": dict(model),
            "files": {
                VIEW_FILE: sha256_bytes(view_bytes),
                NAMEPLATES_FILE: sha256_bytes(nameplates_bytes),
            },
        }
    )


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def project(
    truth_events: Iterable[Mapping[str, Any]] | Sequence[Mapping[str, Any]],
    out_dir: os.PathLike[str] | str,
) -> dict[str, Any]:
    """Materialise a deterministic, read-only SPFR projection from truth events.

    Returns the same object that is written to ``projection.json`` (including
    ``projection_digest``).  The truth ledger is only read, never written.
    """
    events = _coerce_truth_events(truth_events)
    model = _build_model(events)

    nameplates_doc = _nameplates_document(model["nameplates"])
    nameplates_text = _dump_json(nameplates_doc)
    view_text = _render_view(model)
    view_bytes = view_text.encode("utf-8")
    nameplates_bytes = nameplates_text.encode("utf-8")

    digest = _projection_digest_from_parts(model, view_bytes, nameplates_bytes)
    projection_doc = dict(model)
    projection_doc["projection_digest"] = digest
    projection_text = _dump_json(projection_doc)

    target = _prepare_output_dir(_coerce_out_dir(out_dir))
    target.mkdir(parents=True, exist_ok=True)
    _write_utf8(target / PROJECTION_FILE, projection_text)
    _write_utf8(target / VIEW_FILE, view_text)
    _write_utf8(target / NAMEPLATES_FILE, nameplates_text)
    return projection_doc


def projection_digest(out_dir: os.PathLike[str] | str) -> str:
    """Return the stored projection digest after verifying all three files.

    Raises :class:`SpfrRefusal` if any projection file is missing, malformed,
    tampered with, or if the stored digest does not match the file contents.
    """
    directory = _coerce_out_dir(out_dir)
    proj_path = directory / PROJECTION_FILE
    if not proj_path.is_file():
        raise SpfrRefusal(
            "SPFR_PROJECTION_MISSING",
            phase="VERIFY",
            subject_ref=str(proj_path),
            reason="projection.json missing",
        )
    try:
        doc = json.loads(proj_path.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        raise SpfrRefusal(
            "SPFR_PROJECTION_INVALID",
            phase="VERIFY",
            subject_ref=str(proj_path),
            reason=f"projection.json is not valid JSON: {exc}",
        ) from exc
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA_PROJECTION:
        raise SpfrRefusal(
            "SPFR_PROJECTION_INVALID",
            phase="VERIFY",
            subject_ref=str(proj_path),
            reason="projection.json schema mismatch",
        )
    stored = doc.get("projection_digest")
    if not isinstance(stored, str) or not DIGEST_RE.fullmatch(stored):
        raise SpfrRefusal(
            "SPFR_PROJECTION_DIGEST_MISSING",
            phase="VERIFY",
            subject_ref=str(proj_path),
            reason="projection_digest missing or malformed",
        )

    view_path = directory / VIEW_FILE
    nameplates_path = directory / NAMEPLATES_FILE
    for required in (view_path, nameplates_path):
        if not required.is_file():
            raise SpfrRefusal(
                "SPFR_PROJECTION_MISSING",
                phase="VERIFY",
                subject_ref=str(required),
                reason=f"required projection file missing: {required.name}",
            )
    try:
        view_bytes = view_path.read_bytes()
        nameplates_bytes = nameplates_path.read_bytes()
    except OSError as exc:  # pragma: no cover - defensive
        raise SpfrRefusal(
            "SPFR_PROJECTION_INVALID",
            phase="VERIFY",
            subject_ref=str(directory),
            reason=f"cannot read projection files: {exc}",
        ) from exc

    model = {key: value for key, value in doc.items() if key != "projection_digest"}
    computed = _projection_digest_from_parts(model, view_bytes, nameplates_bytes)
    if computed != stored:
        raise SpfrRefusal(
            "SPFR_PROJECTION_DIGEST_MISMATCH",
            phase="VERIFY",
            subject_ref=str(directory),
            reason="projection files were modified or the stored digest is not valid",
        )
    return stored


def delete_projection(out_dir: os.PathLike[str] | str) -> bool:
    """Delete the entire SPFR projection directory.

    Returns ``True`` when a directory was removed, ``False`` when it was already
    absent.  Refuses to delete a non-empty directory that is not recognisably an
    SPFR projection, and never touches anything outside ``out_dir`` (the truth
    ledger lives elsewhere and is never touched).
    """
    directory = _coerce_out_dir(out_dir)
    if not directory.exists():
        if directory.is_symlink():
            raise SpfrRefusal(
                "SPFR_OUT_DIR_UNSAFE",
                phase="DELETE",
                subject_ref=str(directory),
                reason="refusing to delete a symlinked projection path",
            )
        return False
    resolved = _assert_safe_dir_path(directory, phase="DELETE")
    if not resolved.is_dir():
        raise SpfrRefusal(
            "SPFR_OUT_DIR_UNSAFE",
            phase="DELETE",
            subject_ref=str(directory),
            reason="projection target exists and is not a directory",
        )
    entries = list(resolved.iterdir())
    if entries and not _looks_like_projection(resolved):
        raise SpfrRefusal(
            "SPFR_DELETE_UNSAFE_TARGET",
            phase="DELETE",
            subject_ref=str(directory),
            reason="refusing to delete a non-empty directory that is not an SPFR projection",
        )
    _remove_projection_dir(resolved)
    return True


def rebuild(
    truth_events: Iterable[Mapping[str, Any]] | Sequence[Mapping[str, Any]],
    out_dir: os.PathLike[str] | str,
) -> dict[str, Any]:
    """Rebuild the projection from truth (contract: ``rebuild == project``)."""
    return project(truth_events, out_dir)


def load_projection(out_dir: os.PathLike[str] | str) -> dict[str, Any]:
    """Load and digest-verify ``projection.json`` (read-only helper)."""
    directory = _coerce_out_dir(out_dir)
    projection_digest(directory)  # fail-closed on tamper/missing files
    doc = json.loads((directory / PROJECTION_FILE).read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise SpfrRefusal(
            "SPFR_PROJECTION_INVALID",
            phase="VERIFY",
            subject_ref=str(directory),
            reason="projection root is not an object",
        )
    return doc


def load_nameplates(out_dir: os.PathLike[str] | str) -> list[dict[str, Any]]:
    """Load the projected nameplates list after verifying the projection."""
    directory = _coerce_out_dir(out_dir)
    projection_digest(directory)
    doc = json.loads((directory / NAMEPLATES_FILE).read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA_NAMEPLATES:
        raise SpfrRefusal(
            "SPFR_PROJECTION_INVALID",
            phase="VERIFY",
            subject_ref=str(directory / NAMEPLATES_FILE),
            reason="nameplates.json schema mismatch",
        )
    items = doc.get("nameplates")
    if not isinstance(items, list):
        raise SpfrRefusal(
            "SPFR_PROJECTION_INVALID",
            phase="VERIFY",
            subject_ref=str(directory / NAMEPLATES_FILE),
            reason="nameplates list missing",
        )
    return items


def verify_projection(out_dir: os.PathLike[str] | str) -> dict[str, Any]:
    """Full integrity check of an SPFR projection directory.

    Returns a report ``{ok, projection_digest, issues, files}``.  Never raises
    for projection corruption (use :func:`projection_digest` when an exception
    is desired); it reports the issues instead.
    """
    directory = _coerce_out_dir(out_dir)
    issues: list[str] = []
    digest: str | None = None
    try:
        digest = projection_digest(directory)
    except SpfrRefusal as exc:
        issues.append(exc.code)

    files: list[str] = []
    if directory.is_dir():
        try:
            files = sorted(p.name for p in directory.iterdir())
        except OSError:  # pragma: no cover
            issues.append("SPFR_PROJECTION_UNREADABLE")
    unexpected = [name for name in files if name not in PROJECTION_FILES]
    missing = [name for name in PROJECTION_FILES if name not in files]
    if unexpected:
        issues.append("SPFR_UNEXPECTED_FILES:" + ",".join(unexpected))
    if missing:
        issues.append("SPFR_MISSING_FILES:" + ",".join(missing))

    projection_path = directory / PROJECTION_FILE
    if projection_path.is_file():
        try:
            doc = json.loads(projection_path.read_text(encoding="utf-8"))
        except (OSError, ValueError, UnicodeDecodeError):
            doc = None
        if isinstance(doc, dict) and doc.get("schema") == SCHEMA_PROJECTION:
            if doc.get("authoritative") is not False:
                issues.append("SPFR_AUTHORITATIVE_MUST_BE_FALSE")
            if doc.get("read_only") is not True:
                issues.append("SPFR_READ_ONLY_MUST_BE_TRUE")
            model = {key: value for key, value in doc.items() if key != "projection_digest"}
            try:
                expected_view = _render_view(model).encode("utf-8")
                expected_nameplates = _dump_json(_nameplates_document(model.get("nameplates", []))).encode("utf-8")
            except Exception:  # pragma: no cover - defensive
                expected_view = b""
                expected_nameplates = b""
            view_path = directory / VIEW_FILE
            nameplates_path = directory / NAMEPLATES_FILE
            if view_path.is_file() and view_path.read_bytes() != expected_view:
                issues.append("SPFR_VIEW_MISMATCH")
            if nameplates_path.is_file() and nameplates_path.read_bytes() != expected_nameplates:
                issues.append("SPFR_NAMEPLATES_MISMATCH")

            for idx, item in enumerate(model.get("nameplates", []) or []):
                if not isinstance(item, dict):
                    issues.append(f"SPFR_NAMEPLATE_NOT_OBJECT:{idx}")
                    continue
                if set(item.keys()) != set(NAMEPLATE_KEYS):
                    issues.append(f"SPFR_NAMEPLATE_EXTRA_OR_MISSING_KEYS:{idx}")
                if item.get("permissions") != []:
                    issues.append(f"SPFR_NAMEPLATE_PERMISSIONS_NONEMPTY:{idx}")
                if item.get("token") is not None:
                    issues.append(f"SPFR_NAMEPLATE_TOKEN_NOT_NULL:{idx}")
                if item.get("authoritative") is not False:
                    issues.append(f"SPFR_NAMEPLATE_AUTHORITATIVE_NOT_FALSE:{idx}")

            # Also inspect the derived nameplates.json itself: a tampered
            # derived file must be reported even if projection.json is clean.
            if nameplates_path.is_file():
                try:
                    actual_np_doc = json.loads(nameplates_path.read_text(encoding="utf-8"))
                except (OSError, ValueError, UnicodeDecodeError):
                    actual_np_doc = None
                    issues.append("SPFR_NAMEPLATES_INVALID")
                if isinstance(actual_np_doc, dict):
                    if actual_np_doc.get("authoritative") is not False:
                        issues.append("SPFR_NAMEPLATES_AUTHORITATIVE_MUST_BE_FALSE")
                    actual_items = actual_np_doc.get("nameplates")
                    if isinstance(actual_items, list):
                        for idx, item in enumerate(actual_items):
                            if not isinstance(item, dict):
                                issues.append(f"SPFR_NAMEPLATE_NOT_OBJECT:{idx}")
                                continue
                            if set(item.keys()) != set(NAMEPLATE_KEYS):
                                issues.append(f"SPFR_NAMEPLATE_EXTRA_OR_MISSING_KEYS:{idx}")
                            if item.get("permissions") != []:
                                issues.append(f"SPFR_NAMEPLATE_PERMISSIONS_NONEMPTY:{idx}")
                            if item.get("token") is not None:
                                issues.append(f"SPFR_NAMEPLATE_TOKEN_NOT_NULL:{idx}")
                            if item.get("authoritative") is not False:
                                issues.append(f"SPFR_NAMEPLATE_AUTHORITATIVE_NOT_FALSE:{idx}")
        elif doc is not None:
            issues.append("SPFR_PROJECTION_SCHEMA_MISMATCH")

    # De-duplicate while preserving order.
    deduped: list[str] = []
    for issue in issues:
        if issue not in deduped:
            deduped.append(issue)
    return {
        "ok": not deduped,
        "projection_digest": digest,
        "issues": deduped,
        "files": files,
    }


__all__ = [
    "SCHEMA_PROJECTION",
    "SCHEMA_NAMEPLATES",
    "PROJECTION_FILE",
    "VIEW_FILE",
    "NAMEPLATES_FILE",
    "PROJECTION_FILES",
    "NAMEPLATE_KEYS",
    "SpfrRefusal",
    "sanitize_nameplate",
    "project",
    "projection_digest",
    "delete_projection",
    "rebuild",
    "load_projection",
    "load_nameplates",
    "verify_projection",
]
