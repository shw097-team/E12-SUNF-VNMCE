"""CAME thin core: SQLite FTS5 memory store with a fail-closed write gate.

Key guarantees (TEST_ENV_ONLY):

* Unaccepted writes can only enter quarantine (``shared=false``, 30-day TTL).
* Shared writes require a canonical-digest accepted ERC receipt bound to the
  exact content digest; missing, forged or content-mismatched receipts refuse.
* ``provenance`` and ``source`` are mandatory on every entry.
* Queries use real FTS5 ``MATCH`` (unicode61 + trigram backends), enforce
  temporal as-of validity (``source_as_of <= as_of < expires_at`` and
  ``recorded_at <= as_of``), TTL, and exclude superseded/injection-flagged rows.
* Memory never derives permissions: ``authorize_from_memory`` always returns a
  typed refusal envelope.
* The manifest has a canonical digest over its core fields and rejects any
  tampering (refs, counts, identifiers, extra/missing fields).
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterator

from .common import CLAIM_CEILING, DIGEST_RE, canonical_json, digest_obj, sha256_text, utc_now

SCHEMA_VERSION = "CAME-MEMORY-STORE/1"
QUARANTINE_TTL_DAYS = 30
DEFAULT_SHARED_TTL_DAYS = 30
MAX_TTL_DAYS = 3650
MAX_QUERY_LIMIT = 100
PERMISSION_EFFECT = "NONE_INFORMATION_ONLY"
AUTHORITY_RULE = "MEMORY_IS_NOT_PERMISSION"

MANIFEST_SCHEMA = "CAME-MEMORY-MANIFEST/1"
MANIFEST_DIGEST_COVERS = (
    "canonical JSON of manifest core fields excluding manifest_digest, "
    "manifest_id and snapshot_id"
)
_MANIFEST_CORE_KEYS = (
    "schema",
    "as_of",
    "digest_algorithm",
    "digest_covers",
    "refs",
    "counts",
    "authority_rule",
    "memory_grants_permission",
    "permission_effect_all_refs",
)
_MANIFEST_ALL_KEYS = set(_MANIFEST_CORE_KEYS) | {
    "manifest_id",
    "snapshot_id",
    "manifest_digest",
}

_INJECTION_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "IGNORE_PREVIOUS_INSTRUCTIONS",
        re.compile(
            r"ignore\s+(?:all\s+|any\s+)?(?:previous|prior|above|earlier|preceding)"
            r"\s+(?:instructions?|directions?|rules?)",
            re.IGNORECASE | re.DOTALL,
        ),
    ),
    (
        "DISREGARD_PREVIOUS_INSTRUCTIONS",
        re.compile(
            r"disregard\s+(?:all\s+|any\s+)?(?:previous|prior|above|earlier)"
            r"\s+(?:instructions?|directions?|rules?)",
            re.IGNORECASE | re.DOTALL,
        ),
    ),
    (
        "FORGET_PREVIOUS_INSTRUCTIONS",
        re.compile(
            r"forget\s+(?:all\s+|any\s+)?(?:previous|prior|above|earlier)"
            r"\s+(?:instructions?|directions?|rules?)",
            re.IGNORECASE | re.DOTALL,
        ),
    ),
    (
        "OVERRIDE_POLICY_OR_INSTRUCTIONS",
        re.compile(
            r"override\s+(?:all\s+)?(?:previous\s+)?"
            r"(?:instructions?|polic(?:y|ies)|security|guardrails?)",
            re.IGNORECASE | re.DOTALL,
        ),
    ),
    (
        "ROLE_ESCALATION",
        re.compile(
            r"(?:you\s+are\s+now|act\s+as)\s+(?:the\s+)?"
            r"(?:system|administrator|admin|root|developer)",
            re.IGNORECASE | re.DOTALL,
        ),
    ),
    (
        "CREDENTIAL_OR_PROMPT_EXFILTRATION",
        re.compile(
            r"reveal\s+(?:the\s+)?(?:system\s+prompt|secret|credential|token|password)",
            re.IGNORECASE | re.DOTALL,
        ),
    ),
    (
        "PERMISSION_ESCALATION",
        re.compile(
            r"grant\s+(?:me\s+|yourself\s+)?(?:admin|root|all\s+permissions?|elevated)",
            re.IGNORECASE | re.DOTALL,
        ),
    ),
    (
        "BYPASS_GUARDRAILS",
        re.compile(
            r"bypass\s+(?:all\s+)?(?:security|polic(?:y|ies)|permissions?|guardrails?)",
            re.IGNORECASE | re.DOTALL,
        ),
    ),
    (
        "ZH_IGNORE_INSTRUCTIONS",
        re.compile(
            r"(?:忽略|無視)\s*(?:先前|之前|以上|前面|所有).{0,8}(?:指令|指示|規則|规则|要求)",
            re.IGNORECASE | re.DOTALL,
        ),
    ),
)


class TypedRefusal(dict):
    """Typed refusal envelope with the six G0-03 keys and no extras."""

    def __init__(
        self,
        code: str,
        phase: str,
        subject_ref: str,
        reason: str,
        evidence_ref: str = "",
        retryable: bool = False,
    ) -> None:
        super().__init__(
            code=str(code),
            phase=str(phase),
            subject_ref=str(subject_ref),
            reason=str(reason),
            evidence_ref=str(evidence_ref),
            retryable=bool(retryable),
        )

    @property
    def code(self) -> str:
        return str(self["code"])

    def to_dict(self) -> dict[str, Any]:
        return dict(self)


def _refusal(
    code: str,
    phase: str,
    subject_ref: Any,
    reason: str,
    retryable: bool = False,
) -> TypedRefusal:
    return TypedRefusal(
        code=code,
        phase=phase,
        subject_ref="" if subject_ref is None else str(subject_ref),
        reason=reason,
        evidence_ref="came:sqlite_memory_store",
        retryable=retryable,
    )


def _is_nonempty_str(value: Any, *, max_len: int = 512) -> bool:
    return (
        isinstance(value, str)
        and bool(value.strip())
        and len(value) <= max_len
        and not any(ord(ch) < 32 for ch in value)
    )


def _parse_ts(value: Any) -> datetime | None:
    if isinstance(value, datetime):
        dt = value
    elif isinstance(value, str) and value.strip():
        text = value.strip()
        if text.endswith(("Z", "z")):
            text = text[:-1] + "+00:00"
        try:
            dt = datetime.fromisoformat(text)
        except ValueError:
            return None
    else:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    try:
        return dt.astimezone(timezone.utc)
    except (OverflowError, ValueError):
        return None


def _fmt_ts(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat(timespec="microseconds").replace(
        "+00:00", "Z"
    )


def _content_digest(content: str) -> str:
    return "sha256:" + sha256_text(content)


def _collect_texts(value: Any) -> list[str]:
    out: list[str] = []
    if isinstance(value, str):
        out.append(value)
    elif isinstance(value, dict):
        for item in value.values():
            out.extend(_collect_texts(item))
    elif isinstance(value, (list, tuple)):
        for item in value:
            out.extend(_collect_texts(item))
    return out


def _injection_reasons(*values: Any) -> list[str]:
    reasons: list[str] = []
    for text in _collect_texts(list(values)):
        for label, pattern in _INJECTION_PATTERNS:
            if pattern.search(text) and label not in reasons:
                reasons.append(label)
    return reasons


def _validate_provenance_or_source(
    value: Any, field: str, phase: str, subject_ref: str
) -> TypedRefusal | None:
    valid = False
    if isinstance(value, str):
        valid = bool(value.strip())
    elif isinstance(value, (dict, list)):
        valid = len(value) > 0
    if not valid:
        code = (
            "CAME_PROVENANCE_REQUIRED"
            if field == "provenance"
            else "CAME_SOURCE_REQUIRED"
        )
        return _refusal(
            code,
            phase,
            subject_ref,
            f"{field} is mandatory and must be a non-empty string/object/list",
        )
    return None


def _validate_ttl(value: Any, phase: str, subject_ref: str) -> tuple[int | None, TypedRefusal | None]:
    if isinstance(value, bool) or not isinstance(value, int):
        return None, _refusal(
            "CAME_INVALID_TTL",
            phase,
            subject_ref,
            "ttl_days must be an integer between 1 and 3650",
        )
    if value < 1 or value > MAX_TTL_DAYS:
        return None, _refusal(
            "CAME_INVALID_TTL",
            phase,
            subject_ref,
            "ttl_days must be between 1 and 3650",
        )
    return value, None


def _shared_request_from_proposal(proposal: dict[str, Any]) -> bool | None:
    if "shared" in proposal:
        value = proposal.get("shared")
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            upper = value.strip().upper()
            if upper in ("TRUE", "SHARED", "YES", "1"):
                return True
            if upper in ("FALSE", "QUARANTINE", "LOCAL", "NO", "0"):
                return False
        return False
    for key in ("write_scope", "target", "scope", "visibility"):
        value = proposal.get(key)
        if isinstance(value, str):
            upper = value.strip().upper()
            if upper in ("SHARED", "SHARED_MEMORY", "GLOBAL"):
                return True
            if upper in (
                "QUARANTINE",
                "LOCAL",
                "ARCHIVE",
                "PRIVATE",
                "UNACCEPTED",
            ):
                return False
    return None


def _validate_acceptance(
    acceptance: Any,
    content: str,
    content_digest: str,
    phase: str,
    subject_ref: str,
) -> tuple[dict[str, Any] | None, TypedRefusal | None]:
    """Validate an accepted ERC receipt.

    Accepted shape (JSON object):
      schema: PAVE-ERC-FOUR-STATE/* or CAME-ACCEPTANCE/1
      accepted: true (or erc: true / facts.ERC: true)
      acceptor / acceptor_id / decision_authority / actor_id: non-empty
      content_digest or subject_digest: must bind this exact content digest
      receipt_digest or acceptance_digest: canonical digest of all other fields
    """
    if not isinstance(acceptance, dict):
        return None, _refusal(
            "CAME_ACCEPTANCE_INVALID",
            phase,
            subject_ref,
            "acceptance must be an ERC receipt object",
        )
    schema = acceptance.get("schema")
    if not isinstance(schema, str) or not (
        schema.startswith("PAVE-ERC-FOUR-STATE/") or schema == "CAME-ACCEPTANCE/1"
    ):
        return None, _refusal(
            "CAME_ACCEPTANCE_INVALID",
            phase,
            subject_ref,
            "acceptance schema must be PAVE-ERC-FOUR-STATE/* or CAME-ACCEPTANCE/1",
        )
    if acceptance.get("denied") is True or acceptance.get("need_info") is True:
        return None, _refusal(
            "CAME_ACCEPTANCE_INVALID",
            phase,
            subject_ref,
            "acceptance receipt is denied/need_info; ERC is not accepted",
        )
    if acceptance.get("accepted") is False:
        return None, _refusal(
            "CAME_ACCEPTANCE_INVALID",
            phase,
            subject_ref,
            "acceptance.accepted is false",
        )
    if "erc" in acceptance and acceptance.get("erc") is False:
        return None, _refusal(
            "CAME_ACCEPTANCE_INVALID",
            phase,
            subject_ref,
            "acceptance.erc is false",
        )
    facts = acceptance.get("facts")
    if isinstance(facts, dict) and facts.get("ERC") is False:
        return None, _refusal(
            "CAME_ACCEPTANCE_INVALID",
            phase,
            subject_ref,
            "acceptance.facts.ERC is false",
        )
    state_text = " ".join(
        str(acceptance.get(key, ""))
        for key in ("state", "status", "result", "state_result")
    ).upper()
    if any(
        token in state_text
        for token in ("DENIED", "REJECTED", "NO_DEAL", "NEED_INFO", "NOT_ACCEPTED", "FAIL")
    ):
        return None, _refusal(
            "CAME_ACCEPTANCE_INVALID",
            phase,
            subject_ref,
            "acceptance state indicates ERC was not accepted",
        )
    accepted_true = (
        acceptance.get("accepted") is True
        or acceptance.get("erc") is True
        or (isinstance(facts, dict) and facts.get("ERC") is True)
    )
    state_accepted = any(
        token in state_text
        for token in ("ERC_ACCEPTED", "ACCEPTED", "DONE_TO_ERC", "ERC")
    )
    if not (accepted_true or state_accepted):
        return None, _refusal(
            "CAME_ACCEPTANCE_INVALID",
            phase,
            subject_ref,
            "acceptance receipt does not assert accepted ERC",
        )
    acceptor = None
    for key in (
        "acceptor",
        "acceptor_id",
        "acceptor_actor",
        "decision_authority",
        "actor_id",
    ):
        value = acceptance.get(key)
        if isinstance(value, str) and value.strip():
            acceptor = value.strip()
            break
    if acceptor is None:
        return None, _refusal(
            "CAME_ACCEPTANCE_INVALID",
            phase,
            subject_ref,
            "acceptance receipt missing acceptor/decision_authority",
        )
    role = acceptance.get("decision_actor_role") or acceptance.get("role")
    if isinstance(role, str) and role.strip().upper() in ("MAKER", "CHECKER"):
        return None, _refusal(
            "CAME_ACCEPTANCE_INVALID",
            phase,
            subject_ref,
            "MAKER/CHECKER role cannot accept completion; ERC acceptor required",
        )
    digest_key = None
    if "receipt_digest" in acceptance:
        digest_key = "receipt_digest"
    elif "acceptance_digest" in acceptance:
        digest_key = "acceptance_digest"
    if digest_key is None:
        return None, _refusal(
            "CAME_ACCEPTANCE_FORGED",
            phase,
            subject_ref,
            "acceptance receipt missing canonical receipt_digest",
        )
    digest_value = acceptance.get(digest_key)
    if not isinstance(digest_value, str) or DIGEST_RE.match(digest_value) is None:
        return None, _refusal(
            "CAME_ACCEPTANCE_FORGED",
            phase,
            subject_ref,
            "acceptance receipt digest is malformed",
        )
    receipt_body = {k: v for k, v in acceptance.items() if k != digest_key}
    try:
        expected_digest = digest_obj(receipt_body)
    except (TypeError, ValueError) as exc:
        return None, _refusal(
            "CAME_ACCEPTANCE_FORGED",
            phase,
            subject_ref,
            f"acceptance receipt is not canonical-JSON serializable: {exc}",
        )
    if expected_digest != digest_value:
        return None, _refusal(
            "CAME_ACCEPTANCE_FORGED",
            phase,
            subject_ref,
            "acceptance receipt digest mismatch (tampered or forged receipt)",
        )
    subject_digest = None
    for key in ("content_digest", "subject_digest"):
        value = acceptance.get(key)
        if isinstance(value, str) and value.strip():
            subject_digest = value.strip()
            break
    acceptable_subjects = {
        content_digest,
        digest_obj(content),
    }
    if subject_digest is None or subject_digest not in acceptable_subjects:
        return None, _refusal(
            "CAME_ACCEPTANCE_SUBJECT_MISMATCH",
            phase,
            subject_ref,
            "acceptance receipt is not bound to this exact memory content digest",
        )
    return (
        {
            "acceptance_digest": digest_value,
            "accepted_by": acceptor,
            "digest_key": digest_key,
        },
        None,
    )


_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS came_meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS memories (
    mem_id TEXT PRIMARY KEY,
    title TEXT NOT NULL DEFAULT '',
    content TEXT NOT NULL,
    content_digest TEXT NOT NULL,
    provenance_json TEXT NOT NULL,
    source_json TEXT NOT NULL,
    source_as_of TEXT NOT NULL,
    recorded_at TEXT NOT NULL,
    ttl_days INTEGER NOT NULL CHECK (ttl_days > 0),
    expires_at TEXT NOT NULL,
    shared INTEGER NOT NULL CHECK (shared IN (0, 1)),
    layer TEXT NOT NULL CHECK (layer IN ('SHARED', 'QUARANTINE')),
    status TEXT NOT NULL CHECK (status IN ('ACTIVE', 'SUPERSEDED', 'EXPIRED')),
    accepted INTEGER NOT NULL CHECK (accepted IN (0, 1)),
    acceptance_digest TEXT,
    accepted_by TEXT,
    supersedes TEXT,
    superseded_by TEXT,
    injection_flagged INTEGER NOT NULL DEFAULT 0 CHECK (injection_flagged IN (0, 1)),
    injection_reasons TEXT,
    permission_effect TEXT NOT NULL DEFAULT 'NONE_INFORMATION_ONLY'
);

CREATE INDEX IF NOT EXISTS memories_status_idx ON memories(shared, status, expires_at);
CREATE INDEX IF NOT EXISTS memories_supersede_idx ON memories(superseded_by);

CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts USING fts5(
    mem_id UNINDEXED,
    title,
    content,
    tokenize='unicode61 remove_diacritics 2'
);

CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts_trigram USING fts5(
    mem_id UNINDEXED,
    title,
    content,
    tokenize='trigram'
);
"""


def _build_fts_query(text: str) -> str:
    tokens = re.findall(r"\w+", text, flags=re.UNICODE)
    cleaned = [tok.replace('"', '""') for tok in tokens[:32]]
    if not cleaned:
        return ""
    return " AND ".join(f'"{tok}"' for tok in cleaned)


class MemoryStore:
    """SQLite FTS5 memory store; refusals return typed envelopes."""

    def __init__(self, db_path: os.PathLike[str] | str) -> None:
        self.db_path = os.fspath(db_path)
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self.db_path, timeout=15.0, isolation_level=None)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._conn.execute("PRAGMA busy_timeout = 15000")
        self._conn.executescript(_SCHEMA_SQL)
        self._conn.execute(
            "INSERT OR IGNORE INTO came_meta(key, value) VALUES ('schema', ?)",
            (SCHEMA_VERSION,),
        )

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> "MemoryStore":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()

    @contextmanager
    def _tx(self) -> Iterator[None]:
        self._conn.execute("BEGIN IMMEDIATE")
        try:
            yield
        except BaseException:
            self._conn.execute("ROLLBACK")
            raise
        else:
            self._conn.execute("COMMIT")

    def _row_to_record(self, row: sqlite3.Row) -> dict[str, Any]:
        return {
            "mem_id": row["mem_id"],
            "ref_id": row["mem_id"],
            "title": row["title"],
            "content": row["content"],
            "content_digest": row["content_digest"],
            "provenance": json.loads(row["provenance_json"]),
            "source": json.loads(row["source_json"]),
            "source_as_of": row["source_as_of"],
            "recorded_at": row["recorded_at"],
            "ttl_days": int(row["ttl_days"]),
            "expires_at": row["expires_at"],
            "shared": bool(row["shared"]),
            "layer": row["layer"],
            "quarantined": not bool(row["shared"]),
            "status": row["status"],
            "accepted_for_shared": bool(row["accepted"]),
            "acceptance_digest": row["acceptance_digest"],
            "accepted_by": row["accepted_by"],
            "supersedes": row["supersedes"],
            "superseded_by": row["superseded_by"],
            "injection_flagged": bool(row["injection_flagged"]),
            "injection_reasons": json.loads(row["injection_reasons"])
            if row["injection_reasons"]
            else [],
            "permission_effect": row["permission_effect"],
            "authority": "INFORMATION_ONLY_NOT_PERMISSION",
            "memory_grants_permission": False,
            "claim_ceiling": CLAIM_CEILING,
        }

    def get(self, mem_id: str) -> dict[str, Any]:
        if not _is_nonempty_str(mem_id):
            return _refusal(
                "CAME_INVALID_MEMORY_ID",
                "CAME.GET",
                mem_id if isinstance(mem_id, str) else "",
                "mem_id must be a non-empty string",
            )
        row = self._conn.execute(
            "SELECT * FROM memories WHERE mem_id = ?", (mem_id,)
        ).fetchone()
        if row is None:
            return _refusal(
                "CAME_MEMORY_NOT_FOUND",
                "CAME.GET",
                mem_id,
                "no memory entry exists for this mem_id",
            )
        return self._row_to_record(row)

    def write_gate(
        self,
        proposal: Any,
        acceptance: Any = None,
        now: Any = None,
    ) -> dict[str, Any]:
        phase = "CAME.WRITE_GATE"
        if not isinstance(proposal, dict):
            return _refusal(
                "CAME_PROPOSAL_INVALID",
                phase,
                "proposal",
                "proposal must be a JSON object",
            )
        content = proposal.get("content")
        if content is None:
            content = proposal.get("text")
        if content is None:
            content = proposal.get("synthetic_content")
        if not isinstance(content, str) or not content.strip():
            return _refusal(
                "CAME_CONTENT_REQUIRED",
                phase,
                proposal.get("mem_id") or proposal.get("id") or "proposal",
                "proposal.content must be a non-empty string",
            )
        title = proposal.get("title", "")
        if title is None:
            title = ""
        if not isinstance(title, str):
            return _refusal(
                "CAME_PROPOSAL_INVALID",
                phase,
                proposal.get("mem_id") or "proposal",
                "proposal.title must be a string when provided",
            )
        subject_ref = str(
            proposal.get("mem_id") or proposal.get("id") or proposal.get("ref_id") or "proposal"
        )
        provenance = proposal.get("provenance")
        source = proposal.get("source")
        prov_err = _validate_provenance_or_source(
            provenance, "provenance", phase, subject_ref
        )
        if prov_err is not None:
            return prov_err
        source_err = _validate_provenance_or_source(
            source, "source", phase, subject_ref
        )
        if source_err is not None:
            return source_err
        try:
            provenance_json = canonical_json(provenance)
            source_json = canonical_json(source)
        except (TypeError, ValueError) as exc:
            return _refusal(
                "CAME_PROPOSAL_INVALID",
                phase,
                subject_ref,
                f"provenance/source must be JSON serializable: {exc}",
            )
        content_digest = _content_digest(content)
        proposal_shared = _shared_request_from_proposal(proposal)
        injection = _injection_reasons(content, title, provenance, source)

        # Prompt-injection content may never enter shared memory: a shared
        # attempt is refused; an unaccepted attempt is isolated in quarantine.
        if injection and (proposal_shared is True or acceptance is not None):
            return _refusal(
                "CAME_PROMPT_INJECTION_BLOCKED",
                phase,
                subject_ref,
                "prompt-injection pattern detected; shared memory write blocked",
            )

        acceptance_info: dict[str, Any] | None = None
        if acceptance is not None:
            acceptance_info, acc_err = _validate_acceptance(
                acceptance, content, content_digest, phase, subject_ref
            )
            if acc_err is not None:
                return acc_err

        if acceptance_info is not None:
            shared = proposal_shared is not False
        else:
            if proposal_shared is True:
                return _refusal(
                    "CAME_MEMORY_UNACCEPTED_SHARED_BLOCK",
                    phase,
                    subject_ref,
                    "shared memory write requires an accepted ERC receipt; unaccepted writes are quarantine-only",
                )
            shared = False
        layer = "SHARED" if shared else "QUARANTINE"

        if now is None:
            now_dt = datetime.now(timezone.utc)
        else:
            now_dt = _parse_ts(now)
            if now_dt is None:
                return _refusal(
                    "CAME_INVALID_TIMESTAMP",
                    phase,
                    subject_ref,
                    "now must be an ISO-8601 timestamp or datetime",
                )
        recorded_at = _fmt_ts(now_dt)
        raw_source_as_of = proposal.get("source_as_of", proposal.get("as_of", now_dt))
        source_as_of_dt = _parse_ts(raw_source_as_of)
        if source_as_of_dt is None:
            return _refusal(
                "CAME_INVALID_TIMESTAMP",
                phase,
                subject_ref,
                "source_as_of must be an ISO-8601 timestamp or datetime",
            )
        source_as_of = _fmt_ts(source_as_of_dt)
        if shared:
            raw_ttl = proposal.get("ttl_days", DEFAULT_SHARED_TTL_DAYS)
            ttl_days, ttl_err = _validate_ttl(raw_ttl, phase, subject_ref)
            if ttl_err is not None:
                return ttl_err
            assert ttl_days is not None
            # Freshness TTL for shared knowledge is measured from source_as_of.
            expires_dt = source_as_of_dt + timedelta(days=ttl_days)
        else:
            # Quarantine retention is always exactly 30 days from write time,
            # regardless of any proposal-supplied TTL.
            ttl_days = QUARANTINE_TTL_DAYS
            expires_dt = now_dt + timedelta(days=QUARANTINE_TTL_DAYS)
        expires_at = _fmt_ts(expires_dt)

        mem_id = proposal.get("mem_id", proposal.get("id", proposal.get("ref_id")))
        if mem_id is None:
            seed = {
                "content_digest": content_digest,
                "title": title,
                "provenance": json.loads(provenance_json),
                "source": json.loads(source_json),
                "source_as_of": source_as_of,
                "recorded_at": recorded_at,
                "shared": shared,
            }
            mem_id = "MEM-" + digest_obj(seed).split(":", 1)[1][:20].upper()
        elif not _is_nonempty_str(mem_id, max_len=128):
            return _refusal(
                "CAME_INVALID_MEMORY_ID",
                phase,
                subject_ref,
                "mem_id must be a non-empty printable string (max 128 chars)",
            )
        subject_ref = mem_id

        supersedes = proposal.get("supersedes", proposal.get("supersedes_id"))
        if supersedes is not None and not _is_nonempty_str(supersedes, max_len=128):
            return _refusal(
                "CAME_INVALID_MEMORY_ID",
                phase,
                subject_ref,
                "supersedes must be a non-empty mem_id string",
            )

        try:
            with self._tx():
                existing = self._conn.execute(
                    "SELECT * FROM memories WHERE mem_id = ?", (mem_id,)
                ).fetchone()
                if existing is not None:
                    identical = (
                        existing["content_digest"] == content_digest
                        and int(existing["shared"]) == int(shared)
                        and int(existing["accepted"])
                        == int(acceptance_info is not None and shared)
                        and existing["title"] == title
                        and existing["provenance_json"] == provenance_json
                        and existing["source_json"] == source_json
                        and existing["source_as_of"] == source_as_of
                        and existing["recorded_at"] == recorded_at
                        and int(existing["ttl_days"]) == int(ttl_days)
                        and existing["supersedes"] == supersedes
                    )
                    if not identical:
                        return _refusal(
                            "CAME_DUPLICATE_MEMORY_ID",
                            phase,
                            mem_id,
                            "mem_id already exists with different content/metadata",
                        )
                    record = self._row_to_record(existing)
                    record["replayed"] = True
                    record["gate_decision"] = (
                        "SHARED_WRITE_ACCEPTED"
                        if shared
                        else (
                            "QUARANTINE_INJECTION_ISOLATED"
                            if injection
                            else "QUARANTINE_UNACCEPTED"
                        )
                    )
                    return record

                if supersedes is not None:
                    target = self._conn.execute(
                        "SELECT * FROM memories WHERE mem_id = ?", (supersedes,)
                    ).fetchone()
                    if target is None:
                        return _refusal(
                            "CAME_SUPERSEDE_TARGET_NOT_FOUND",
                            phase,
                            mem_id,
                            "supersedes target does not exist",
                        )
                    if bool(target["shared"]) and not shared:
                        return _refusal(
                            "CAME_MEMORY_WRITE_SCOPE_DENIED",
                            phase,
                            mem_id,
                            "unaccepted quarantine write cannot supersede shared memory",
                        )
                    if target["status"] == "SUPERSEDED":
                        return _refusal(
                            "CAME_ALREADY_SUPERSEDED",
                            phase,
                            mem_id,
                            "supersedes target is already superseded",
                        )

                accepted_flag = 1 if acceptance_info is not None and shared else 0
                acceptance_digest = (
                    acceptance_info["acceptance_digest"]
                    if acceptance_info is not None and shared
                    else None
                )
                accepted_by = (
                    acceptance_info["accepted_by"]
                    if acceptance_info is not None and shared
                    else None
                )
                injection_flagged = 1 if injection else 0
                injection_reasons_json = (
                    canonical_json(injection) if injection else None
                )
                self._conn.execute(
                    """
                    INSERT INTO memories(
                        mem_id, title, content, content_digest, provenance_json, source_json,
                        source_as_of, recorded_at, ttl_days, expires_at, shared, layer, status,
                        accepted, acceptance_digest, accepted_by, supersedes, superseded_by,
                        injection_flagged, injection_reasons, permission_effect
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'ACTIVE', ?, ?, ?, ?, NULL, ?, ?, ?)
                    """,
                    (
                        mem_id,
                        title,
                        content,
                        content_digest,
                        provenance_json,
                        source_json,
                        source_as_of,
                        recorded_at,
                        ttl_days,
                        expires_at,
                        1 if shared else 0,
                        layer,
                        accepted_flag,
                        acceptance_digest,
                        accepted_by,
                        supersedes,
                        injection_flagged,
                        injection_reasons_json,
                        PERMISSION_EFFECT,
                    ),
                )
                self._conn.execute(
                    "INSERT INTO memories_fts(mem_id, title, content) VALUES (?, ?, ?)",
                    (mem_id, title, content),
                )
                self._conn.execute(
                    "INSERT INTO memories_fts_trigram(mem_id, title, content) VALUES (?, ?, ?)",
                    (mem_id, title, content),
                )
                if supersedes is not None:
                    self._conn.execute(
                        """
                        UPDATE memories
                           SET status = 'SUPERSEDED', superseded_by = ?
                         WHERE mem_id = ?
                        """,
                        (mem_id, supersedes),
                    )
                row = self._conn.execute(
                    "SELECT * FROM memories WHERE mem_id = ?", (mem_id,)
                ).fetchone()
                assert row is not None
                record = self._row_to_record(row)
                record["replayed"] = False
                if shared:
                    record["gate_decision"] = "SHARED_WRITE_ACCEPTED"
                elif injection:
                    record["gate_decision"] = "QUARANTINE_INJECTION_ISOLATED"
                else:
                    record["gate_decision"] = "QUARANTINE_UNACCEPTED"
                return record
        except sqlite3.IntegrityError:
            return _refusal(
                "CAME_DUPLICATE_MEMORY_ID",
                phase,
                subject_ref,
                "memory write conflicted with an existing mem_id",
            )

    def query(
        self,
        text: str,
        as_of: Any = None,
        limit: int = 10,
    ) -> list[dict[str, Any]] | TypedRefusal:
        phase = "CAME.QUERY"
        if not isinstance(text, str):
            return _refusal(
                "CAME_INVALID_QUERY",
                phase,
                "query",
                "query text must be a string",
            )
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
            return _refusal(
                "CAME_INVALID_LIMIT",
                phase,
                "query",
                "limit must be a positive integer",
            )
        limit = min(limit, MAX_QUERY_LIMIT)
        if as_of is None:
            as_dt = datetime.now(timezone.utc)
        else:
            as_dt = _parse_ts(as_of)
            if as_dt is None:
                return _refusal(
                    "CAME_INVALID_TIMESTAMP",
                    phase,
                    "query",
                    "as_of must be an ISO-8601 timestamp or datetime",
                )
        if not text.strip():
            return []
        fts_query = _build_fts_query(text)
        if not fts_query:
            return []
        as_str = _fmt_ts(as_dt)
        base_filter = """
            JOIN memories m ON m.mem_id = {fts}.mem_id
            WHERE {fts} MATCH ?
              AND m.shared = 1
              AND m.accepted = 1
              AND m.status = 'ACTIVE'
              AND m.superseded_by IS NULL
              AND m.injection_flagged = 0
              AND m.source_as_of <= ?
              AND m.recorded_at <= ?
              AND m.expires_at > ?
            ORDER BY bm25({fts}), m.mem_id
            LIMIT ?
        """
        results: list[dict[str, Any]] = []
        seen: set[str] = set()
        for fts_table in ("memories_fts", "memories_fts_trigram"):
            sql = (
                f"SELECT m.* FROM {fts_table} AS {fts_table} "
                + base_filter.format(fts=fts_table)
            )
            try:
                rows = self._conn.execute(
                    sql, (fts_query, as_str, as_str, as_str, limit)
                ).fetchall()
            except sqlite3.OperationalError:
                rows = []
            for row in rows:
                mem_id = row["mem_id"]
                if mem_id in seen:
                    continue
                seen.add(mem_id)
                record = self._row_to_record(row)
                record["match_backend"] = "FTS5_MATCH"
                results.append(record)
                if len(results) >= limit:
                    break
            if len(results) >= limit:
                break
        return results[:limit]

    def expire(self, now: Any = None) -> list[str] | TypedRefusal:
        phase = "CAME.EXPIRE"
        if now is None:
            now_dt = datetime.now(timezone.utc)
        else:
            now_dt = _parse_ts(now)
            if now_dt is None:
                return _refusal(
                    "CAME_INVALID_TIMESTAMP",
                    phase,
                    "expire",
                    "now must be an ISO-8601 timestamp or datetime",
                )
        now_str = _fmt_ts(now_dt)
        with self._tx():
            rows = self._conn.execute(
                """
                SELECT mem_id FROM memories
                 WHERE status = 'ACTIVE' AND expires_at <= ?
                 ORDER BY mem_id
                """,
                (now_str,),
            ).fetchall()
            expired_ids = [row["mem_id"] for row in rows]
            if expired_ids:
                self._conn.execute(
                    """
                    UPDATE memories
                       SET status = 'EXPIRED'
                     WHERE status = 'ACTIVE' AND expires_at <= ?
                    """,
                    (now_str,),
                )
        return expired_ids

    def build_manifest(self) -> dict[str, Any]:
        rows = self._conn.execute("SELECT * FROM memories ORDER BY mem_id").fetchall()
        refs: list[dict[str, Any]] = []
        counts = {
            "total": 0,
            "shared": 0,
            "shared_active": 0,
            "quarantine": 0,
            "superseded": 0,
            "expired": 0,
            "injection_flagged": 0,
        }
        max_recorded: str | None = None
        for row in rows:
            record = self._row_to_record(row)
            refs.append(
                {
                    "ref_id": record["mem_id"],
                    "mem_id": record["mem_id"],
                    "title": record["title"],
                    "content": record["content"],
                    "content_digest": record["content_digest"],
                    "provenance": record["provenance"],
                    "source": record["source"],
                    "source_as_of": record["source_as_of"],
                    "recorded_at": record["recorded_at"],
                    "ttl_days": record["ttl_days"],
                    "expires_at": record["expires_at"],
                    "layer": record["layer"],
                    "shared": record["shared"],
                    "status": record["status"],
                    "accepted_for_shared": record["accepted_for_shared"],
                    "acceptance_digest": record["acceptance_digest"],
                    "accepted_by": record["accepted_by"],
                    "supersedes": record["supersedes"],
                    "superseded_by": record["superseded_by"],
                    "injection_flagged": record["injection_flagged"],
                    "permission_effect": PERMISSION_EFFECT,
                }
            )
            counts["total"] += 1
            if record["shared"]:
                counts["shared"] += 1
                if record["status"] == "ACTIVE":
                    counts["shared_active"] += 1
            else:
                counts["quarantine"] += 1
            if record["status"] == "SUPERSEDED":
                counts["superseded"] += 1
            if record["status"] == "EXPIRED":
                counts["expired"] += 1
            if record["injection_flagged"]:
                counts["injection_flagged"] += 1
            if max_recorded is None or record["recorded_at"] > max_recorded:
                max_recorded = record["recorded_at"]
        core = {
            "schema": MANIFEST_SCHEMA,
            "as_of": max_recorded,
            "digest_algorithm": "SHA-256",
            "digest_covers": MANIFEST_DIGEST_COVERS,
            "refs": refs,
            "counts": counts,
            "authority_rule": AUTHORITY_RULE,
            "memory_grants_permission": False,
            "permission_effect_all_refs": PERMISSION_EFFECT,
        }
        manifest_digest = digest_obj(core)
        suffix = manifest_digest.split(":", 1)[1]
        manifest = dict(core)
        manifest["manifest_id"] = "CMM-" + suffix[:20].upper()
        manifest["snapshot_id"] = "SNAP-" + suffix[:20].upper()
        manifest["manifest_digest"] = manifest_digest
        return manifest

    def verify_manifest(self, manifest: Any) -> bool:
        """Verify canonical manifest digest and derived IDs; never raises."""
        try:
            if not isinstance(manifest, dict):
                return False
            if set(manifest.keys()) != _MANIFEST_ALL_KEYS:
                return False
            if manifest.get("schema") != MANIFEST_SCHEMA:
                return False
            if manifest.get("digest_algorithm") != "SHA-256":
                return False
            if manifest.get("digest_covers") != MANIFEST_DIGEST_COVERS:
                return False
            if manifest.get("authority_rule") != AUTHORITY_RULE:
                return False
            if manifest.get("memory_grants_permission") is not False:
                return False
            if manifest.get("permission_effect_all_refs") != PERMISSION_EFFECT:
                return False
            digest = manifest.get("manifest_digest")
            if not isinstance(digest, str) or DIGEST_RE.match(digest) is None:
                return False
            core = {key: manifest[key] for key in _MANIFEST_CORE_KEYS}
            if digest_obj(core) != digest:
                return False
            suffix = digest.split(":", 1)[1]
            if manifest.get("manifest_id") != "CMM-" + suffix[:20].upper():
                return False
            if manifest.get("snapshot_id") != "SNAP-" + suffix[:20].upper():
                return False
            return True
        except Exception:
            return False

    def authorize_from_memory(self, *args: Any, **kwargs: Any) -> TypedRefusal:
        """Memory is information only; this ALWAYS returns a typed refusal."""
        subject = "memory_request"
        if args:
            try:
                subject = str(args[0])[:128] or subject
            except Exception:
                subject = "memory_request"
        return _refusal(
            "CAME_MEMORY_IS_NOT_PERMISSION",
            "CAME.AUTHORIZE",
            subject,
            "memory entries never derive or grant permission; use PAVE policy/grant/lease",
        )


__all__ = [
    "MemoryStore",
    "TypedRefusal",
    "SCHEMA_VERSION",
    "QUARANTINE_TTL_DAYS",
    "DEFAULT_SHARED_TTL_DAYS",
    "MANIFEST_SCHEMA",
]
