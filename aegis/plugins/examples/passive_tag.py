"""Example plugin that tags completed scans."""

from __future__ import annotations

from aegis.models.results import ScanResult
from aegis.plugins.base import AegisPlugin, PluginContext


class Plugin(AegisPlugin):
    name = "passive-tag"
    version = "0.1.0"

    async def on_scan_complete(self, result: ScanResult, context: PluginContext) -> None:
        result.statistics["plugin_passive_tag"] = "processed"
