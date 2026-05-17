"""Passive subdomain enumeration from public sources."""

from __future__ import annotations

import re
from typing import Any

import aiohttp
from loguru import logger

from aegis.config.settings import Settings
from aegis.crawler.scope import Scope
from aegis.models.assets import Asset, AssetType
from aegis.utils.validators import normalize_domain


SUBDOMAIN_RE = re.compile(r"(?i)\b(?:[a-z0-9-]{1,63}\.)+[a-z]{2,63}\b")


class SubdomainEnumerator:
    def __init__(self, settings: Settings, scope: Scope) -> None:
        self.settings = settings
        self.scope = scope

    async def enumerate(self, domain: str) -> list[Asset]:
        root = normalize_domain(domain)
        timeout = aiohttp.ClientTimeout(total=self.settings.timeout_seconds)
        headers = {"User-Agent": self.settings.user_agent}
        async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
            results = await asyncio_gather_dict(
                {
                    "crtsh": self._crtsh(session, root),
                    "bufferover": self._bufferover(session, root),
                    "hackertarget": self._hackertarget(session, root),
                    "rapiddns": self._rapiddns(session, root),
                    "securitytrails_public": self._securitytrails_public(session, root),
                }
            )
        source_hits: dict[str, set[str]] = {}
        for source, names in results.items():
            for name in names:
                normalized = self._normalize_candidate(name, root)
                if normalized is None:
                    logger.debug("ignored invalid passive recon candidate", source=source, candidate=name)
                    continue
                if self.scope.contains(normalized):
                    source_hits.setdefault(normalized, set()).add(source)
        assets = [
            Asset(
                value=name,
                asset_type=AssetType.SUBDOMAIN if name != root else AssetType.DOMAIN,
                source=",".join(sorted(sources)),
                confidence=min(1.0, 0.45 + (0.15 * len(sources))),
                in_scope=True,
                metadata={"sources": sorted(sources)},
            )
            for name, sources in sorted(source_hits.items())
        ]
        if root not in source_hits:
            assets.insert(0, Asset(value=root, asset_type=AssetType.DOMAIN, source="target", confidence=1.0))
        return assets

    def _normalize_candidate(self, candidate: str, root: str) -> str | None:
        cleaned = candidate.strip().lower().replace("*.", "").strip(".,;:'\"()[]{}<>")
        if not cleaned or not (cleaned == root or cleaned.endswith(f".{root}")):
            return None
        try:
            return normalize_domain(cleaned)
        except ValueError:
            return None

    async def _json_get(self, session: aiohttp.ClientSession, url: str) -> Any:
        try:
            async with session.get(url) as response:
                if response.status >= 400:
                    return None
                return await response.json(content_type=None)
        except Exception as exc:
            logger.debug("passive source failed", url=url, error=str(exc))
            return None

    async def _text_get(self, session: aiohttp.ClientSession, url: str) -> str:
        try:
            async with session.get(url) as response:
                if response.status >= 400:
                    return ""
                return await response.text(errors="ignore")
        except Exception as exc:
            logger.debug("passive source failed", url=url, error=str(exc))
            return ""

    async def _crtsh(self, session: aiohttp.ClientSession, domain: str) -> set[str]:
        data = await self._json_get(session, f"https://crt.sh/?q=%25.{domain}&output=json")
        names: set[str] = set()
        if isinstance(data, list):
            for item in data:
                value = str(item.get("name_value", ""))
                names.update(SUBDOMAIN_RE.findall(value))
        return names

    async def _bufferover(self, session: aiohttp.ClientSession, domain: str) -> set[str]:
        data = await self._json_get(session, f"https://dns.bufferover.run/dns?q=.{domain}")
        names: set[str] = set()
        if isinstance(data, dict):
            for key in ("FDNS_A", "RDNS"):
                for row in data.get(key) or []:
                    names.update(SUBDOMAIN_RE.findall(str(row)))
        return names

    async def _hackertarget(self, session: aiohttp.ClientSession, domain: str) -> set[str]:
        text = await self._text_get(session, f"https://api.hackertarget.com/hostsearch/?q={domain}")
        return set(SUBDOMAIN_RE.findall(text))

    async def _rapiddns(self, session: aiohttp.ClientSession, domain: str) -> set[str]:
        text = await self._text_get(session, f"https://rapiddns.io/subdomain/{domain}?full=1")
        return set(SUBDOMAIN_RE.findall(text))

    async def _securitytrails_public(self, session: aiohttp.ClientSession, domain: str) -> set[str]:
        text = await self._text_get(session, f"https://securitytrails.com/list/apex_domain/{domain}")
        return set(SUBDOMAIN_RE.findall(text))


async def asyncio_gather_dict(tasks: dict[str, object]) -> dict[str, set[str]]:
    import asyncio

    keys = list(tasks)
    values = await asyncio.gather(*tasks.values(), return_exceptions=True)
    output: dict[str, set[str]] = {}
    for key, value in zip(keys, values, strict=True):
        output[key] = set() if isinstance(value, Exception) else set(value)
    return output
