"""Shared primitives: canonical JSON, digests, timestamps, percentiles/Wilson.

Stdlib only so every receipt is replayable with the pinned Python 3.12.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

CLAIM_CEILING = "TEST_ENV_ONLY"
ID_RE = re.compile(r"^[A-Z][A-Z0-9-]{2,63}$")
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


def local_now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def digest_obj(obj: Any) -> str:
    return "sha256:" + sha256_text(canonical_json(obj))


def sha256_file(path: os.PathLike[str] | str, chunk_size: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(chunk_size)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def write_json(path: os.PathLike[str] | str, obj: Any, *, indent: int = 2) -> str:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, ensure_ascii=False, indent=indent) + "\n"
    p.write_text(text, encoding="utf-8", newline="\n")
    return sha256_text(text)


def read_json(path: os.PathLike[str] | str) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def tree_manifest(root: os.PathLike[str] | str, *, exclude_dir_names: Iterable[str] = ()) -> dict[str, Any]:
    root = Path(root)
    excluded = set(exclude_dir_names)
    files: list[dict[str, Any]] = []
    total = 0
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if any(part in excluded for part in Path(rel).parts[:-1]):
            continue
        size = p.stat().st_size
        total += size
        files.append({"path": rel, "bytes": size, "sha256": sha256_file(p)})
    body = {"root": str(root), "file_count": len(files), "total_bytes": total, "files": files}
    body["tree_digest"] = digest_obj([{"path": f["path"], "bytes": f["bytes"], "sha256": f["sha256"]} for f in files])
    return body


def tree_digest(root: os.PathLike[str] | str, *, exclude_dir_names: Iterable[str] = ()) -> str:
    return str(tree_manifest(root, exclude_dir_names=exclude_dir_names)["tree_digest"])


def wilson_upper(successes: int, n: int, z: float = 1.959963984540054) -> float | None:
    """Upper bound of Wilson 95% interval for p."""
    if n <= 0:
        return None
    p = successes / n
    denom = 1 + z * z / n
    centre = p + z * z / (2 * n)
    rad = z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5
    return min(1.0, (centre + rad) / denom)


def wilson_lower(successes: int, n: int, z: float = 1.959963984540054) -> float | None:
    if n <= 0:
        return None
    p = successes / n
    denom = 1 + z * z / n
    centre = p + z * z / (2 * n)
    rad = z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5
    return max(0.0, (centre - rad) / denom)


def wilson_interval(successes: int, n: int, z: float = 1.959963984540054) -> dict[str, Any]:
    if n <= 0:
        return {"n": 0, "k": successes, "point": None, "lower": None, "upper": None, "status": "UNKNOWN"}
    return {
        "n": n,
        "k": successes,
        "point": successes / n,
        "lower": wilson_lower(successes, n, z),
        "upper": wilson_upper(successes, n, z),
        "status": "ESTIMATE_ONLY_NOT_CERTIFICATION" if n < 20 else "WILSON_95",
    }


class Stopwatch:
    def __init__(self) -> None:
        self.started = time.perf_counter()
        self.started_wall = time.time()

    def ms(self) -> float:
        return round((time.perf_counter() - self.started) * 1000.0, 3)
