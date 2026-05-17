"""Dynamic plugin discovery and execution."""

from __future__ import annotations

import importlib
from pathlib import Path

from loguru import logger

from aegis.core.exceptions import PluginError
from aegis.plugins.base import AegisPlugin, PluginContext


class PluginRegistry:
    def __init__(self) -> None:
        self.plugins: list[AegisPlugin] = []

    def register(self, plugin: AegisPlugin) -> None:
        self.plugins.append(plugin)

    async def emit_scan_start(self, target: str, context: PluginContext) -> None:
        for plugin in self.plugins:
            await plugin.on_scan_start(target, context)

    async def emit_scan_complete(self, result, context: PluginContext) -> None:
        for plugin in self.plugins:
            await plugin.on_scan_complete(result, context)


def load_plugin(module_path: str, class_name: str = "Plugin") -> AegisPlugin:
    try:
        module = importlib.import_module(module_path)
        plugin_cls = getattr(module, class_name)
        plugin = plugin_cls()
    except Exception as exc:
        raise PluginError(f"Unable to load plugin {module_path}:{class_name}: {exc}") from exc
    if not isinstance(plugin, AegisPlugin):
        raise PluginError(f"{module_path}:{class_name} is not an AegisPlugin")
    logger.info("loaded plugin", plugin=plugin.name, version=plugin.version)
    return plugin


def discover_plugins(paths: list[Path]) -> PluginRegistry:
    registry = PluginRegistry()
    for path in paths:
        if not path.exists():
            continue
        for file in path.glob("*.py"):
            if file.name.startswith("_"):
                continue
            module_name = file.stem
            registry.register(load_plugin(module_name))
    return registry
