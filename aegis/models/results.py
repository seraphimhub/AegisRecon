"""Result models used across scanners, crawlers, and reporters."""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field

from aegis.models.assets import Asset, WebAsset


class Severity(StrEnum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Finding(BaseModel):
    title: str
    description: str
    severity: Severity = Severity.INFO
    target: str
    evidence: dict[str, Any] = Field(default_factory=dict)


class CrawlPage(BaseModel):
    url: str
    depth: int
    status_code: int | None = None
    title: str | None = None
    links: list[str] = Field(default_factory=list)
    scripts: list[str] = Field(default_factory=list)
    forms: list[dict[str, Any]] = Field(default_factory=list)
    parameters: list[str] = Field(default_factory=list)
    fetched_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class ScanResult(BaseModel):
    target: str
    started_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    completed_at: datetime | None = None
    assets: list[Asset] = Field(default_factory=list)
    web_assets: list[WebAsset] = Field(default_factory=list)
    pages: list[CrawlPage] = Field(default_factory=list)
    findings: list[Finding] = Field(default_factory=list)
    statistics: dict[str, Any] = Field(default_factory=dict)

    def finish(self) -> "ScanResult":
        self.completed_at = datetime.now(UTC)
        self.statistics.update(
            {
                "asset_count": len(self.assets),
                "web_asset_count": len(self.web_assets),
                "page_count": len(self.pages),
                "finding_count": len(self.findings),
            }
        )
        return self
