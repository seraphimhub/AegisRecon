"""Report configuration and output models."""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field


class ReportArtifact(BaseModel):
    format: str
    path: Path
    bytes_written: int


class ReportBundle(BaseModel):
    target: str
    artifacts: list[ReportArtifact] = Field(default_factory=list)
