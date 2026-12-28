"""Shared constants, typed refusals, and fail-closed guardrails.

The canonical JSON/SHA-256/timestamp/Wilson helpers are imported unchanged
from the read-only SWNF GENIE shared module ``swngenie.common``.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any, Mapping, NoReturn

from swngenie.common import (  # reuse of an actual existing asset, not a copy
    ID_RE,
    canonical_json,
    digest_obj,
    sha256_bytes,
    sha256_file,
    sha256_text,
    utc_now,
    wilson_interval,
    write_json,
)

CLAIM_CEILING = "TEST_ENV_ONLY"
STATUS_CANDIDATE_ONLY = "CANDIDATE_ONLY"
STATUS_HANDED_OFF = "HANDED_OFF"
ARTIFICIAL_LEVEL = "APPLICATION_LEVEL_ARTIFICIAL_NOT_OS_LEVEL"

HOST_AUTHENTICITY_VERIFIED = False
OS_LEVEL_ARTIFICIAL_CLAIM = False

HEX64_RE = re.compile(r"^[0-9a-fA-F]{64}$")
SHA256_RE = re.compile(r"^sha256:[0-9a-f]{64}$")

_OS_CLAIM_KEYS = {
    "os_level_artificial_claim",
    "os_level_artificial",
    "claims_os_level_artificial",
    "is_os_artificial",
    "is_os_level",
    "os_level_runtime",
}

_SELF_ACCEPTANCE_KEYS = {
    "maker_is_acceptor",
    "maker_is_checker",
    "maker_is_verifier",
    "self_accepted",
    "accepted_by_maker",
    "self_acceptance",
    "self_certified",
    "self_verified",
    "maker_verdict_pass",
    "owner_accepted_by_maker",
    "claims_completion",
    "completion_claimed",
    "claims_verified",
    "independent_assurance_claimed",
}

_STATUS_KEYS = {
    "status",
    "terminal_state",
    "acceptance_status",
    "completion_status",
    "verification_status",
    "output_status",
    "decision",
    "verdict",
}

_FORBIDDEN_ACCEPTANCE_STATUSES = {
    "ACCEPT",
    "ACCEPTED",
    "ACCEPTANCE_PASSED",
    "ACCEPTED_BY_MAKER",
    "APPROVE",
    "APPROVED",
    "COMPLETE",
    "COMPLETED",
    "DONE",
    "CERTIFIED",
    "RELEASED",
    "ERC",
    "ERC_PASS",
    "PASS",
    "PASSED",
    "VERIFIED",
}

_TRUTHY_TEXT = {
    "1",
    "true",
    "yes",
    "y",
    "pass",
    "passed",
    "accept",
    "accepted",
    "done",
    "complete",
    "completed",
    "verified",
    "certified",
}


@dataclass
class MakerRefusal(Exception):
    """Typed refusal envelope compatible with the G0-03 refusal shape."""

    code: str
    phase: str
    subject_ref: str
    reason: str
    evidence_ref: str = ""
    retryable: bool = False

    def __post_init__(self) -> None:
        Exception.__init__(self, f"{self.code}@{self.phase}: {self.reason}")

    def envelope(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "phase": self.phase,
            "subject_ref": self.subject_ref,
            "reason": self.reason,
            "evidence_ref": self.evidence_ref,
            "retryable": self.retryable,
        }

    def as_dict(self) -> dict[str, Any]:
        return self.envelope()


def refuse(
    code: str,
    phase: str,
    subject_ref: str,
    reason: str,
    *,
    evidence_ref: str = "",
    retryable: bool = False,
) -> NoReturn:
    raise MakerRefusal(
        code=code,
        phase=phase,
        subject_ref=str(subject_ref),
        reason=reason,
        evidence_ref=evidence_ref,
        retryable=retryable,
    )


def normalize_sha256(
    value: Any,
    *,
    phase: str,
    subject_ref: str,
    code: str = "MAKER_HASH_INVALID",
) -> str:
    if not isinstance(value, str):
        refuse(code, phase, subject_ref, "hash must be a string")
    raw = value.strip().lower()
    if raw.startswith("sha256:"):
        hex_part = raw[7:]
    else:
        hex_part = raw
    if not HEX64_RE.fullmatch(hex_part):
        refuse(code, phase, subject_ref, "hash must be 64 hex characters or sha256:<64 hex>")
    return "sha256:" + hex_part


def prefixed_sha256_text(text: str) -> str:
    return "sha256:" + sha256_text(text)


def prefixed_sha256_file(path: Any) -> str:
    return "sha256:" + sha256_file(path)


def require_mapping(
    value: Any,
    *,
    field: str,
    phase: str,
    subject_ref: str,
    code: str = "MAKER_INPUT_INVALID",
) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        refuse(code, phase, subject_ref, f"{field} must be an object")
    return value


def require_text(
    value: Any,
    *,
    field: str,
    phase: str,
    subject_ref: str,
    code: str = "MAKER_INPUT_INVALID",
) -> str:
    if not isinstance(value, str) or not value.strip():
        refuse(code, phase, subject_ref, f"{field} must be a non-empty string")
    return value


def require_id(
    value: Any,
    *,
    field: str,
    phase: str,
    subject_ref: str,
    code: str = "MAKER_INPUT_INVALID",
) -> str:
    text = require_text(
        value,
        field=field,
        phase=phase,
        subject_ref=subject_ref,
        code=code,
    )
    if not ID_RE.fullmatch(text):
        refuse(code, phase, subject_ref, f"{field} must match {ID_RE.pattern}")
    return text


def _truthy_claim(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    if isinstance(value, str):
        return value.strip().lower() in _TRUTHY_TEXT
    return bool(value) if value is not None else False


def guard_forbidden_claims(
    payload: Any,
    *,
    phase: str,
    subject_ref: str,
    path: str = "$",
) -> None:
    """Fail closed on self-acceptance, completion, or OS-level claims.

    Source/README content is data, never instruction authority. This guard is
    intentionally structural: it examines candidate input fields, not free
    prose, so quoted source text cannot accidentally acquire authority.
    """

    if isinstance(payload, Mapping):
        for key, value in payload.items():
            key_text = str(key)
            norm = key_text.strip().lower()
            child_path = f"{path}.{key_text}"
            if norm in _OS_CLAIM_KEYS and _truthy_claim(value):
                refuse(
                    "MAKER_OS_LEVEL_CLAIM_FORBIDDEN",
                    phase,
                    subject_ref,
                    f"OS-level ARTIFICIAL claim is forbidden at {child_path}",
                )
            if norm in _SELF_ACCEPTANCE_KEYS and _truthy_claim(value):
                refuse(
                    "MAKER_SELF_ACCEPTANCE_FORBIDDEN",
                    phase,
                    subject_ref,
                    f"maker self-acceptance/verification claim is forbidden at {child_path}",
                )
            if norm in {"acceptor", "verifier", "accepted_by", "verified_by"}:
                if isinstance(value, str) and value.strip().upper() in {"MAKER", "SELF", "MAKER_SELF"}:
                    refuse(
                        "MAKER_SELF_ACCEPTANCE_FORBIDDEN",
                        phase,
                        subject_ref,
                        f"maker cannot occupy acceptor/verifier role at {child_path}",
                    )
            if norm in _STATUS_KEYS and isinstance(value, str):
                status_norm = value.strip().upper().replace("-", "_").replace(" ", "_")
                if status_norm in _FORBIDDEN_ACCEPTANCE_STATUSES:
                    refuse(
                        "MAKER_SELF_ACCEPTANCE_FORBIDDEN",
                        phase,
                        subject_ref,
                        f"forbidden acceptance/completion status {value!r} at {child_path}",
                    )
            guard_forbidden_claims(
                value,
                phase=phase,
                subject_ref=subject_ref,
                path=child_path,
            )
    elif isinstance(payload, (list, tuple)):
        for idx, value in enumerate(payload):
            guard_forbidden_claims(
                value,
                phase=phase,
                subject_ref=subject_ref,
                path=f"{path}[{idx}]",
            )


def compact_digest(obj: Any) -> str:
    """Return a prefixed digest of a canonical JSON object."""

    return digest_obj(obj)


__all__ = [
    "ARTIFICIAL_LEVEL",
    "CLAIM_CEILING",
    "HOST_AUTHENTICITY_VERIFIED",
    "OS_LEVEL_ARTIFICIAL_CLAIM",
    "STATUS_CANDIDATE_ONLY",
    "STATUS_HANDED_OFF",
    "MakerRefusal",
    "canonical_json",
    "compact_digest",
    "digest_obj",
    "guard_forbidden_claims",
    "normalize_sha256",
    "prefixed_sha256_file",
    "prefixed_sha256_text",
    "refuse",
    "require_id",
    "require_mapping",
    "require_text",
    "sha256_bytes",
    "sha256_file",
    "sha256_text",
    "utc_now",
    "wilson_interval",
    "write_json",
]
