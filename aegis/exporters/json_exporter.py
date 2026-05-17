"""JSON exporter."""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel

from aegis.utils.serde import dumps_bytes


def export_json(model: BaseModel, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(dumps_bytes(model.model_dump(mode="json"), indent=True))
    return path
