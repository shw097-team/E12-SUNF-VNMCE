"""Small deterministic helpers shared by the temporary decode scaffold."""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCAFFOLD_DIR = Path(__file__).resolve().parent
SESSION_DIR = SCAFFOLD_DIR.parent
BP_ROOT = SESSION_DIR.parent
E12_ROOT = BP_ROOT.parent
WORKSPACE_ROOT = E12_ROOT.parent
PRIOR_TRACK2 = BP_ROOT / "track2-e12-decode-2026-12-28"
GEN1_SRC = E12_ROOT / "SWNF_Workspace" / "SWNF GENIE_Workspace" / "gen1" / "src"
if str(GEN1_SRC) not in sys.path:
    sys.path.insert(0, str(GEN1_SRC))

CLAIM_CEILING = "TEST_ENV_ONLY"
SUPPLY_CEILING = "DESIGN_ONLY"
OWNER_ACCEPTANCE = "PENDING_OWNER"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def local_now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_file_sha(path: Path) -> str:
    obj = json.loads(path.read_text(encoding="utf-8-sig"))
    return sha256_text(canonical_json(obj))


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, obj: Any) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(obj, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return sha256_file(path)


def write_text(path: Path, text: str) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return sha256_file(path)


def is_within(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except (ValueError, OSError):
        return False


def resolve_e12_source(rel: str) -> Path:
    if not rel.startswith("source/"):
        raise ValueError("SOURCE_PATH_MUST_BE_UNDER_SOURCE")
    p = (E12_ROOT / rel).resolve()
    if not is_within(p, (E12_ROOT / "source").resolve()):
        raise ValueError("SOURCE_PATH_ESCAPE")
    return p


def append_jsonl(path: Path, record: dict[str, Any]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(line)
    return sha256_text(line)
