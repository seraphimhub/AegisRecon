"""Plugin SDK."""

from __future__ import annotations

from abc import ABC
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any

from aegis.models.results import ScanResult


Hook = Callable[[ScanResult], Awaitable[None]]


@dataclass
class PluginContext:
    settings: Any
    state: dict[str, Any] = field(default_factory=dict)


class AegisPlugin(ABC):
    name: str = "unnamed"
    version: str = "0.1.0"

    async def on_scan_start(self, target: str, context: PluginContext) -> None:
        return None

    async def on_scan_complete(self, result: ScanResult, context: PluginContext) -> None:
        return None
