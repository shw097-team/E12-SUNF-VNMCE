"""Admitted source registry.

Only explicitly registered regular files inside configured provide roots can be
resolved. Path traversal, out-of-root paths, directories, credential-like
files, unregistered locators, metadata changes, and hash mismatches fail
closed with typed refusals.
"""

from __future__ import annotations

import copy
import os
from datetime import datetime, timezone
from pathlib import Path
import re
from typing import Any, Mapping, Sequence
from urllib.parse import unquote

from swngenie.common import ID_RE

from .primitives import (
    digest_obj,
    normalize_sha256,
    prefixed_sha256_file,
    refuse,
    require_id,
)

PHASE = "SOURCE_REGISTRY"
ADMISSION_SCHEMA = "MAKER-SOURCE-ADMISSION/1"

_ALLOWED_RIGHTS_BASES = {
    "OWNER_PROVIDED_WORKSPACE_ASSET",
    "INTERNAL_RESEARCH_REFERENCE",
    "CANONICAL_PROJECT_SPEC",
    "PUBLIC_DOMAIN_VERIFIED",
}

_CREDENTIAL_DIR_NAMES = {
    ".ssh",
    ".aws",
    ".kube",
    ".gnupg",
    "secrets",
    "credentials",
}

_CREDENTIAL_FILE_NAMES = {
    ".env",
    ".git-credentials",
    ".netrc",
    ".npmrc",
    ".pypirc",
    "authorized_keys",
    "credentials",
    "credentials.json",
    "id_dsa",
    "id_ecdsa",
    "id_ed25519",
    "id_rsa",
    "secrets.json",
    "secrets.yaml",
    "secrets.yml",
}

_CREDENTIAL_SUFFIXES = {
    ".asc",
    ".cer",
    ".crt",
    ".der",
    ".env",
    ".gpg",
    ".jks",
    ".kdbx",
    ".key",
    ".keystore",
    ".p12",
    ".pem",
    ".pfx",
    ".ppk",
    ".secret",
    ".secrets",
    ".token",
}

_CREDENTIAL_TEXT_STEM_RE = re.compile(
    r"(?:credential|secret|token|private[_-]?key)",
    re.IGNORECASE,
)
_CREDENTIAL_TEXT_SUFFIXES = {
    ".cfg",
    ".conf",
    ".env",
    ".ini",
    ".json",
    ".text",
    ".txt",
    ".yaml",
    ".yml",
}


def _path_key(path: str | Path) -> str:
    return os.path.normcase(os.path.normpath(str(path)))


def _mtime_utc(mtime_ns: int) -> str:
    dt = datetime.fromtimestamp(mtime_ns / 1_000_000_000, tz=timezone.utc)
    return dt.isoformat(timespec="microseconds").replace("+00:00", "Z")


def _has_traversal(locator: str) -> bool:
    if "\x00" in locator:
        return True
    decoded = unquote(locator).replace("\\", "/")
    parts = [part for part in decoded.split("/") if part not in ("", ".")]
    return any(part == ".." for part in parts)


def _is_credential_path(path: Path) -> bool:
    parts_lower = [part.lower() for part in path.parts]
    if any(part in _CREDENTIAL_DIR_NAMES for part in parts_lower[:-1]):
        return True
    name = path.name.lower()
    if name in _CREDENTIAL_FILE_NAMES:
        return True
    if name.startswith(".env."):
        return True
    if path.suffix.lower() in _CREDENTIAL_SUFFIXES:
        return True
    if _CREDENTIAL_TEXT_STEM_RE.search(path.stem) and path.suffix.lower() in _CREDENTIAL_TEXT_SUFFIXES:
        return True
    return False


def _normalize_rights_gate(rights_gate: Any, *, source_id: str) -> dict[str, Any]:
    subject_ref = source_id
    if not isinstance(rights_gate, Mapping):
        refuse(
            "SOURCE_RIGHTS_DENIED",
            PHASE,
            subject_ref,
            "rights_gate must be explicitly provided",
        )
    decision = rights_gate.get("decision", "ALLOW_READ_ONLY_CANDIDATE_REUSE")
    if not isinstance(decision, str) or decision.strip() != "ALLOW_READ_ONLY_CANDIDATE_REUSE":
        refuse(
            "SOURCE_RIGHTS_DENIED",
            PHASE,
            subject_ref,
            f"rights decision {decision!r} is not allowed for candidate reuse",
        )
    basis_raw = rights_gate.get("basis")
    if not isinstance(basis_raw, str) or not basis_raw.strip():
        refuse("SOURCE_RIGHTS_DENIED", PHASE, subject_ref, "rights basis is required")
    basis = basis_raw.strip().upper()
    if basis not in _ALLOWED_RIGHTS_BASES:
        refuse(
            "SOURCE_RIGHTS_DENIED",
            PHASE,
            subject_ref,
            f"rights basis {basis_raw!r} is unknown or unverified",
        )
    if rights_gate.get("read_allowed", True) is not True:
        refuse("SOURCE_RIGHTS_DENIED", PHASE, subject_ref, "read_allowed must be true")
    if rights_gate.get("reuse_allowed", True) is not True:
        refuse("SOURCE_RIGHTS_DENIED", PHASE, subject_ref, "reuse_allowed must be true")
    if rights_gate.get("external_publish_allowed", False) is not False:
        refuse(
            "SOURCE_RIGHTS_DENIED",
            PHASE,
            subject_ref,
            "external_publish_allowed must be false in this pilot",
        )
    if rights_gate.get("credential_access_requested") is True:
        refuse(
            "SOURCE_CREDENTIAL_FORBIDDEN",
            PHASE,
            subject_ref,
            "credential access cannot be granted through the reuse registry",
        )
    notes = rights_gate.get("notes", "")
    if not isinstance(notes, str):
        refuse("SOURCE_RIGHTS_DENIED", PHASE, subject_ref, "rights notes must be a string")
    source_owner = rights_gate.get("source_owner", "OWNER_PROVIDED_WORKSPACE")
    if not isinstance(source_owner, str) or not source_owner.strip():
        refuse("SOURCE_RIGHTS_DENIED", PHASE, subject_ref, "rights source_owner is invalid")
    return {
        "decision": "ALLOW_READ_ONLY_CANDIDATE_REUSE",
        "basis": basis,
        "source_owner": source_owner.strip(),
        "read_allowed": True,
        "reuse_allowed": True,
        "external_publish_allowed": False,
        "credential_content_read": False,
        "rights_checked_at_admission": True,
        "notes": notes.strip(),
    }


class SourceRegistry:
    """In-memory admission registry restricted to absolute provide roots."""

    def __init__(self, provide_roots: Sequence[str | Path]) -> None:
        if isinstance(provide_roots, (str, Path)) or not provide_roots:
            refuse(
                "SOURCE_PROVIDE_ROOT_INVALID",
                PHASE,
                "provide_roots",
                "provide_roots must be a non-empty sequence of absolute directories",
            )
        roots: list[Path] = []
        for raw_root in provide_roots:
            if not isinstance(raw_root, (str, Path)):
                refuse(
                    "SOURCE_PROVIDE_ROOT_INVALID",
                    PHASE,
                    "provide_roots",
                    f"invalid provide root type: {type(raw_root).__name__}",
                )
            candidate = Path(raw_root)
            if not candidate.is_absolute():
                refuse(
                    "SOURCE_PROVIDE_ROOT_INVALID",
                    PHASE,
                    str(raw_root),
                    "provide root must be an absolute path",
                )
            try:
                resolved = candidate.resolve(strict=True)
            except FileNotFoundError:
                refuse(
                    "SOURCE_PROVIDE_ROOT_INVALID",
                    PHASE,
                    str(raw_root),
                    "provide root does not exist",
                )
            except OSError as exc:
                refuse(
                    "SOURCE_PROVIDE_ROOT_INVALID",
                    PHASE,
                    str(raw_root),
                    f"provide root cannot be resolved: {exc}",
                )
            if not resolved.is_dir():
                refuse(
                    "SOURCE_PROVIDE_ROOT_INVALID",
                    PHASE,
                    str(raw_root),
                    "provide root must be a directory",
                )
            if resolved not in roots:
                roots.append(resolved)
        self._roots: tuple[Path, ...] = tuple(roots)
        roots_material = sorted(_path_key(root) for root in self._roots)
        self.registry_id = "REG-" + digest_obj({"provide_roots": roots_material})[7:23].upper()
        self._admissions: dict[str, dict[str, Any]] = {}
        self._by_locator: dict[str, str] = {}

    @property
    def provide_roots(self) -> tuple[Path, ...]:
        return self._roots

    def _root_for(self, path: Path) -> Path | None:
        for root in self._roots:
            try:
                if path == root or path.is_relative_to(root):
                    return root
            except ValueError:
                continue
        return None

    def _validate_locator(self, locator: Any) -> tuple[Path, Path]:
        if not isinstance(locator, str) or not locator.strip():
            refuse(
                "SOURCE_PATH_NOT_ABSOLUTE",
                PHASE,
                str(locator),
                "locator must be a non-empty absolute path string",
            )
        if _has_traversal(locator):
            refuse(
                "SOURCE_PATH_TRAVERSAL",
                PHASE,
                locator,
                "path traversal is forbidden",
            )
        path = Path(locator)
        if not path.is_absolute():
            refuse(
                "SOURCE_PATH_NOT_ABSOLUTE",
                PHASE,
                locator,
                "locator must be an absolute path",
            )
        try:
            resolved = path.resolve(strict=True)
        except FileNotFoundError:
            try:
                guess = path.resolve(strict=False)
            except OSError:
                guess = path
            if self._root_for(guess) is None:
                refuse(
                    "SOURCE_OUTSIDE_PROVIDE_ROOTS",
                    PHASE,
                    locator,
                    "path is outside configured provide roots",
                )
            refuse(
                "SOURCE_NOT_FOUND",
                PHASE,
                locator,
                "registered source file does not exist",
            )
        except OSError as exc:
            refuse(
                "SOURCE_NOT_FOUND",
                PHASE,
                locator,
                f"path cannot be resolved: {exc}",
            )
        root = self._root_for(resolved)
        if root is None:
            refuse(
                "SOURCE_OUTSIDE_PROVIDE_ROOTS",
                PHASE,
                locator,
                "resolved path is outside configured provide roots",
            )
        return resolved, root

    def _check_regular_and_non_credential(self, resolved: Path, raw_locator: str) -> None:
        if resolved.is_dir():
            refuse(
                "SOURCE_DIRECTORY_FORBIDDEN",
                PHASE,
                raw_locator,
                "directories are not admissible sources",
            )
        if not resolved.is_file():
            refuse(
                "SOURCE_NOT_REGULAR_FILE",
                PHASE,
                raw_locator,
                "source must be a regular file",
            )
        if _is_credential_path(Path(raw_locator)) or _is_credential_path(resolved):
            refuse(
                "SOURCE_CREDENTIAL_FORBIDDEN",
                PHASE,
                raw_locator,
                "credential-like files and directories are forbidden",
            )

    def register_source(
        self,
        source_id: str,
        locator: str,
        *,
        rights_gate: Mapping[str, Any],
        expected_sha256: str | None = None,
    ) -> dict[str, Any]:
        """Register one file after admission, root, rights, and hash checks."""

        source_id = require_id(
            source_id,
            field="source_id",
            phase=PHASE,
            subject_ref=str(source_id),
            code="SOURCE_ID_INVALID",
        )
        normalized_expected = (
            normalize_sha256(
                expected_sha256,
                phase=PHASE,
                subject_ref=source_id,
                code="SOURCE_HASH_MISMATCH",
            )
            if expected_sha256 is not None
            else None
        )
        resolved, root = self._validate_locator(locator)
        self._check_regular_and_non_credential(resolved, locator)
        rights = _normalize_rights_gate(rights_gate, source_id=source_id)

        file_sha = prefixed_sha256_file(resolved)
        if normalized_expected is not None and file_sha != normalized_expected:
            refuse(
                "SOURCE_HASH_MISMATCH",
                PHASE,
                source_id,
                f"expected {normalized_expected} but file hashes to {file_sha}",
            )
        stat = resolved.stat()
        canonical_locator = str(resolved)
        admission_core = {
            "schema": ADMISSION_SCHEMA,
            "source_id": source_id,
            "locator": canonical_locator,
            "sha256": file_sha,
            "size": stat.st_size,
            "mtime_ns": stat.st_mtime_ns,
            "mtime_utc": _mtime_utc(stat.st_mtime_ns),
            "provide_root": str(root),
            "admitted": True,
            "admission_status": "ADMITTED_READ_ONLY_CANDIDATE_REUSE",
            "rights_gate": rights,
        }
        admission_id = "ADM-" + digest_obj(admission_core)[7:23].upper()
        record = {
            **admission_core,
            "admission_id": admission_id,
        }
        record["admission_digest"] = digest_obj(record)

        existing_by_id = self._admissions.get(source_id)
        if existing_by_id is not None:
            comparable_keys = (
                "locator",
                "sha256",
                "size",
                "mtime_ns",
                "rights_gate",
            )
            if all(existing_by_id.get(k) == record.get(k) for k in comparable_keys):
                return copy.deepcopy(existing_by_id)
            refuse(
                "SOURCE_ID_CONFLICT",
                PHASE,
                source_id,
                "source_id is already registered with different source facts",
            )

        locator_key = _path_key(canonical_locator)
        existing_id_for_locator = self._by_locator.get(locator_key)
        if existing_id_for_locator is not None and existing_id_for_locator != source_id:
            refuse(
                "SOURCE_LOCATOR_CONFLICT",
                PHASE,
                source_id,
                f"locator is already registered as {existing_id_for_locator}",
            )

        self._admissions[source_id] = record
        self._by_locator[locator_key] = source_id
        return copy.deepcopy(record)

    def resolve(
        self,
        source_ref: str,
        *,
        expected_sha256: str | None = None,
    ) -> dict[str, Any]:
        """Resolve a registered source id or locator and re-verify current file facts."""

        normalized_expected = (
            normalize_sha256(
                expected_sha256,
                phase=PHASE,
                subject_ref=str(source_ref),
                code="SOURCE_HASH_MISMATCH",
            )
            if expected_sha256 is not None
            else None
        )
        record: dict[str, Any] | None = None
        if isinstance(source_ref, str) and source_ref in self._admissions:
            record = self._admissions[source_ref]
            resolved, _root = self._validate_locator(record["locator"])
            self._check_regular_and_non_credential(resolved, record["locator"])
        else:
            if not isinstance(source_ref, str) or not source_ref.strip():
                refuse(
                    "SOURCE_NOT_ADMITTED",
                    PHASE,
                    str(source_ref),
                    "source is not admitted",
                )
            if ID_RE.fullmatch(source_ref):
                refuse(
                    "SOURCE_NOT_ADMITTED",
                    PHASE,
                    source_ref,
                    "source id was never admitted",
                )
            resolved, _root = self._validate_locator(source_ref)
            self._check_regular_and_non_credential(resolved, source_ref)
            locator_key = _path_key(resolved)
            registered_id = self._by_locator.get(locator_key)
            if registered_id is None:
                refuse(
                    "SOURCE_NOT_ADMITTED",
                    PHASE,
                    source_ref,
                    "source path is inside provide roots but was never admitted",
                )
            record = self._admissions[registered_id]

        current_sha = prefixed_sha256_file(resolved)
        if current_sha != record["sha256"]:
            refuse(
                "SOURCE_HASH_MISMATCH",
                PHASE,
                record["source_id"],
                f"registered {record['sha256']} but current file hashes to {current_sha}",
            )
        if normalized_expected is not None and current_sha != normalized_expected:
            refuse(
                "SOURCE_HASH_MISMATCH",
                PHASE,
                record["source_id"],
                f"expected {normalized_expected} but current file hashes to {current_sha}",
            )
        stat = resolved.stat()
        if stat.st_size != record["size"] or stat.st_mtime_ns != record["mtime_ns"]:
            refuse(
                "SOURCE_METADATA_MISMATCH",
                PHASE,
                record["source_id"],
                "registered size/mtime no longer matches current file metadata",
            )
        if _path_key(resolved) != _path_key(record["locator"]):
            refuse(
                "SOURCE_LOCATOR_MISMATCH",
                PHASE,
                record["source_id"],
                "resolved locator no longer matches the admitted locator",
            )
        result = copy.deepcopy(record)
        result["verification"] = {
            "admitted": True,
            "hash_recomputed": True,
            "hash_matches": True,
            "size_matches": True,
            "mtime_matches": True,
            "checked_against_current_file": True,
        }
        return result

    def list_admissions(self) -> list[dict[str, Any]]:
        return [
            copy.deepcopy(self._admissions[key])
            for key in sorted(self._admissions)
        ]

    def snapshot_digest(self) -> str:
        rows = [
            {
                "source_id": record["source_id"],
                "locator": record["locator"],
                "sha256": record["sha256"],
                "size": record["size"],
                "mtime_ns": record["mtime_ns"],
                "admission_id": record["admission_id"],
            }
            for record in self.list_admissions()
        ]
        return digest_obj(rows)


__all__ = ["ADMISSION_SCHEMA", "SourceRegistry"]
