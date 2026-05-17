"""Configuration loading with YAML files and environment overrides."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field, field_validator


PACKAGE_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = Path(__file__).with_name("defaults.yml")
PROFILE_DIR = Path(__file__).with_name("profiles")


class Settings(BaseModel):
    safe_mode: bool = True
    respect_robots_txt: bool = True
    concurrency: int = Field(default=10, ge=1, le=100)
    rate_limit_per_second: float = Field(default=2.0, gt=0.0, le=50.0)
    timeout_seconds: float = Field(default=15.0, gt=0.0)
    retries: int = Field(default=2, ge=0, le=5)
    user_agent: str = "AegisRecon/0.1 authorized-security-research"
    headers: dict[str, str] = Field(default_factory=dict)
    proxies: dict[str, str] = Field(default_factory=dict)
    database_url: str = "sqlite+aiosqlite:///aegisrecon.db"
    output_dir: Path = Path("artifacts")
    max_depth: int = Field(default=2, ge=0, le=10)
    max_pages: int = Field(default=200, ge=1, le=100_000)
    include_patterns: list[str] = Field(default_factory=list)
    exclude_patterns: list[str] = Field(default_factory=list)

    @field_validator("output_dir", mode="before")
    @classmethod
    def coerce_output_dir(cls, value: str | Path) -> Path:
        return Path(value)


def _read_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Config file must contain a mapping: {path}")
    return data


def _env_overrides() -> dict[str, Any]:
    mapping: dict[str, tuple[str, type]] = {
        "AEGIS_SAFE_MODE": ("safe_mode", bool),
        "AEGIS_RESPECT_ROBOTS": ("respect_robots_txt", bool),
        "AEGIS_CONCURRENCY": ("concurrency", int),
        "AEGIS_RATE_LIMIT": ("rate_limit_per_second", float),
        "AEGIS_TIMEOUT": ("timeout_seconds", float),
        "AEGIS_RETRIES": ("retries", int),
        "AEGIS_DATABASE_URL": ("database_url", str),
        "AEGIS_OUTPUT_DIR": ("output_dir", str),
    }
    values: dict[str, Any] = {}
    for env_name, (field_name, caster) in mapping.items():
        raw = os.getenv(env_name)
        if raw is None:
            continue
        if caster is bool:
            values[field_name] = raw.lower() in {"1", "true", "yes", "on"}
        else:
            values[field_name] = caster(raw)
    return values


def load_settings(config_path: Path | None = None, profile: str | None = None) -> Settings:
    data = _read_yaml(DEFAULT_CONFIG)
    if profile:
        data.update(_read_yaml(PROFILE_DIR / f"{profile}.yml"))
    if config_path:
        data.update(_read_yaml(config_path))
    data.update(_env_overrides())
    return Settings.model_validate(data)
