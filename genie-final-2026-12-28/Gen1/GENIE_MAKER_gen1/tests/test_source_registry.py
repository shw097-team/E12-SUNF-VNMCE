from __future__ import annotations

import hashlib
import os
from pathlib import Path

import pytest

from maker.primitives import MakerRefusal
from maker.registry import SourceRegistry


RIGHTS = {
    "decision": "ALLOW_READ_ONLY_CANDIDATE_REUSE",
    "basis": "OWNER_PROVIDED_WORKSPACE_ASSET",
    "source_owner": "registry test fixture",
    "external_publish_allowed": False,
    "notes": "unit test only",
}


def _code(fn) -> str:
    with pytest.raises(MakerRefusal) as excinfo:
        fn()
    return excinfo.value.code


def _make_root(tmp_path: Path) -> Path:
    root = tmp_path / "provide"
    root.mkdir()
    return root


def _write(path: Path, data: bytes = b"hello registry\n") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def test_registry_admits_and_resolves_real_file_with_hash_metadata(tmp_path):
    root = _make_root(tmp_path)
    file_path = _write(root / "notes.txt", "真實檔案內容\n".encode("utf-8"))
    expected = "sha256:" + hashlib.sha256(file_path.read_bytes()).hexdigest()
    registry = SourceRegistry([root])

    admitted = registry.register_source(
        "SRC-ALPHA",
        str(file_path),
        rights_gate=RIGHTS,
        expected_sha256=expected,
    )
    assert admitted["admitted"] is True
    assert admitted["locator"] == str(file_path.resolve())
    assert Path(admitted["locator"]).is_absolute()
    assert admitted["sha256"] == expected
    assert admitted["size"] == file_path.stat().st_size
    assert admitted["mtime_ns"] == file_path.stat().st_mtime_ns
    assert admitted["admission_id"].startswith("ADM-")
    assert admitted["rights_gate"]["decision"] == "ALLOW_READ_ONLY_CANDIDATE_REUSE"
    assert admitted["rights_gate"]["external_publish_allowed"] is False

    by_id = registry.resolve("SRC-ALPHA")
    by_path = registry.resolve(str(file_path))
    assert by_id["sha256"] == expected
    assert by_path["sha256"] == expected
    assert by_id["verification"]["hash_recomputed"] is True
    assert by_path["verification"]["admitted"] is True
    assert registry.snapshot_digest().startswith("sha256:")
    assert len(registry.list_admissions()) == 1


def test_registry_rejects_unadmitted_existing_path(tmp_path):
    root = _make_root(tmp_path)
    file_path = _write(root / "not_admitted.txt")
    registry = SourceRegistry([root])
    assert _code(lambda: registry.resolve(str(file_path))) == "SOURCE_NOT_ADMITTED"


def test_registry_rejects_path_traversal(tmp_path):
    root = _make_root(tmp_path)
    target = _write(root / "target.txt")
    registry = SourceRegistry([root])
    raw = str(root / "sub") + "\\..\\target.txt"
    assert target.exists()
    assert _code(
        lambda: registry.register_source("SRC-TRAV", raw, rights_gate=RIGHTS)
    ) == "SOURCE_PATH_TRAVERSAL"
    assert _code(lambda: registry.resolve(raw)) == "SOURCE_PATH_TRAVERSAL"

    encoded = str(root / "sub") + "/%2e%2e/target.txt"
    assert _code(lambda: registry.resolve(encoded)) == "SOURCE_PATH_TRAVERSAL"


def test_registry_rejects_outside_provide_root(tmp_path):
    root = _make_root(tmp_path)
    outside = _write(tmp_path / "outside" / "secret.txt")
    registry = SourceRegistry([root])
    assert _code(
        lambda: registry.register_source("SRC-OUT", str(outside), rights_gate=RIGHTS)
    ) == "SOURCE_OUTSIDE_PROVIDE_ROOTS"
    assert _code(lambda: registry.resolve(str(outside))) == "SOURCE_OUTSIDE_PROVIDE_ROOTS"


def test_registry_rejects_relative_locator(tmp_path):
    root = _make_root(tmp_path)
    _write(root / "relative.txt")
    registry = SourceRegistry([root])
    assert _code(
        lambda: registry.register_source("SRC-REL", "relative.txt", rights_gate=RIGHTS)
    ) == "SOURCE_PATH_NOT_ABSOLUTE"


def test_registry_rejects_directory(tmp_path):
    root = _make_root(tmp_path)
    directory = root / "adirectory"
    directory.mkdir()
    registry = SourceRegistry([root])
    assert _code(
        lambda: registry.register_source("SRC-DIR", str(directory), rights_gate=RIGHTS)
    ) == "SOURCE_DIRECTORY_FORBIDDEN"


@pytest.mark.parametrize(
    "relative_name",
    [
        ".env",
        "secrets.json",
        "id_rsa",
        "api.pem",
        "private.key",
        ".ssh/authorized_keys",
    ],
)
def test_registry_rejects_credential_files(tmp_path, relative_name):
    root = _make_root(tmp_path)
    credential = _write(root / relative_name, b"not-read-as-a-source")
    registry = SourceRegistry([root])
    assert _code(
        lambda: registry.register_source("SRC-CRED", str(credential), rights_gate=RIGHTS)
    ) == "SOURCE_CREDENTIAL_FORBIDDEN"


def test_registry_rejects_hash_mismatch_on_register_and_after_mutation(tmp_path):
    root = _make_root(tmp_path)
    file_path = _write(root / "doc.txt", b"original bytes")
    registry = SourceRegistry([root])
    wrong = "sha256:" + "0" * 64
    assert _code(
        lambda: registry.register_source(
            "SRC-HASH",
            str(file_path),
            rights_gate=RIGHTS,
            expected_sha256=wrong,
        )
    ) == "SOURCE_HASH_MISMATCH"

    admitted = registry.register_source(
        "SRC-HASH-OK",
        str(file_path),
        rights_gate=RIGHTS,
    )
    assert _code(
        lambda: registry.resolve("SRC-HASH-OK", expected_sha256=wrong)
    ) == "SOURCE_HASH_MISMATCH"

    file_path.write_bytes(b"tampered bytes with different content")
    assert _code(lambda: registry.resolve("SRC-HASH-OK")) == "SOURCE_HASH_MISMATCH"
    assert admitted["sha256"] != "sha256:" + hashlib.sha256(file_path.read_bytes()).hexdigest()


def test_registry_rejects_metadata_change_after_registration(tmp_path):
    root = _make_root(tmp_path)
    file_path = _write(root / "stable.txt", b"same content")
    registry = SourceRegistry([root])
    registry.register_source("SRC-STABLE", str(file_path), rights_gate=RIGHTS)
    stat = file_path.stat()
    os.utime(
        file_path,
        ns=(stat.st_atime_ns, stat.st_mtime_ns + 5_000_000_000),
    )
    assert _code(lambda: registry.resolve("SRC-STABLE")) == "SOURCE_METADATA_MISMATCH"


def test_registry_rejects_disallowed_rights_gate(tmp_path):
    root = _make_root(tmp_path)
    file_path = _write(root / "doc.txt")
    registry = SourceRegistry([root])
    unknown = dict(RIGHTS, basis="UNKNOWN")
    assert _code(
        lambda: registry.register_source("SRC-R1", str(file_path), rights_gate=unknown)
    ) == "SOURCE_RIGHTS_DENIED"
    denied = dict(RIGHTS, decision="DENY")
    assert _code(
        lambda: registry.register_source("SRC-R2", str(file_path), rights_gate=denied)
    ) == "SOURCE_RIGHTS_DENIED"
    publish = dict(RIGHTS, external_publish_allowed=True)
    assert _code(
        lambda: registry.register_source("SRC-R3", str(file_path), rights_gate=publish)
    ) == "SOURCE_RIGHTS_DENIED"
