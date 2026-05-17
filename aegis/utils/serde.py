"""JSON serialization with an orjson fast path and stdlib fallback."""

from __future__ import annotations

import json
from typing import Any

try:
    import orjson
except ModuleNotFoundError:  # pragma: no cover - exercised only in minimal environments
    orjson = None


def dumps_bytes(value: Any, *, indent: bool = False) -> bytes:
    if orjson is not None:
        option = orjson.OPT_INDENT_2 if indent else 0
        return orjson.dumps(value, option=option)
    return json.dumps(value, indent=2 if indent else None, default=str).encode("utf-8")


def loads_bytes(value: bytes) -> Any:
    if orjson is not None:
        return orjson.loads(value)
    return json.loads(value.decode("utf-8"))
