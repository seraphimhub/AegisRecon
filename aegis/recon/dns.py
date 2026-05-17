"""Async DNS resolution."""

from __future__ import annotations

import asyncio
import socket

from loguru import logger

from aegis.config.settings import Settings
from aegis.models.assets import Asset, DNSRecord


class DNSResolver:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def resolve(self, hostname: str) -> list[DNSRecord]:
        loop = asyncio.get_running_loop()
        try:
            infos = await loop.getaddrinfo(hostname, None, type=socket.SOCK_STREAM)
        except socket.gaierror as exc:
            logger.debug("dns resolution failed", host=hostname, error=str(exc))
            return []
        values = sorted({info[4][0] for info in infos})
        return [DNSRecord(record_type="A" if "." in value else "AAAA", value=value) for value in values]

    async def resolve_assets(self, assets: list[Asset]) -> list[Asset]:
        semaphore = asyncio.Semaphore(self.settings.concurrency)

        async def resolve_one(asset: Asset) -> Asset:
            async with semaphore:
                asset.dns_records = await self.resolve(asset.value)
                asset.metadata["resolved"] = bool(asset.dns_records)
                return asset

        return await asyncio.gather(*(resolve_one(asset) for asset in assets))
