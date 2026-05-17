"""Normalized asset models."""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field, HttpUrl, field_validator


class AssetType(StrEnum):
    DOMAIN = "domain"
    SUBDOMAIN = "subdomain"
    URL = "url"
    ENDPOINT = "endpoint"
    JAVASCRIPT = "javascript"
    API = "api"


class DNSRecord(BaseModel):
    record_type: str
    value: str
    ttl: int | None = None


class Asset(BaseModel):
    value: str
    asset_type: AssetType
    source: str
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    in_scope: bool = True
    metadata: dict[str, Any] = Field(default_factory=dict)
    dns_records: list[DNSRecord] = Field(default_factory=list)
    discovered_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    @field_validator("value")
    @classmethod
    def strip_value(cls, value: str) -> str:
        return value.strip()


class WebAsset(BaseModel):
    url: HttpUrl
    status_code: int | None = None
    title: str | None = None
    server: str | None = None
    technologies: list[str] = Field(default_factory=list)
    security_headers: dict[str, str] = Field(default_factory=dict)
    redirects: list[str] = Field(default_factory=list)
    response_ms: float | None = None
    waf: str | None = None
    cdn: str | None = None
    tls: dict[str, Any] = Field(default_factory=dict)
