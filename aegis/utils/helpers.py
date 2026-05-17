"""Small deterministic helpers."""

from __future__ import annotations

import hashlib
from pathlib import Path
from urllib.parse import quote


def stable_id(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:16]


def safe_filename(value: str, suffix: str = "") -> str:
    encoded = quote(value, safe="").replace("%", "_")
    return f"{encoded[:120]}{suffix}"


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path
