"""Concurrent HTTP/HTTPS probing."""

from __future__ import annotations

import asyncio
import time
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup
from loguru import logger

from aegis.config.settings import Settings
from aegis.core.rate_limiter import RateLimiter
from aegis.models.assets import Asset
from aegis.models.assets import WebAsset
from aegis.recon.headers import analyze_security_headers, extract_header_metadata
from aegis.recon.tech_detect import detect_technologies
from aegis.recon.waf import fingerprint_cdn, fingerprint_waf


class HTTPProbe:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.rate_limiter = RateLimiter(settings.rate_limit_per_second)

    async def probe_assets(self, assets: list[Asset]) -> list[WebAsset]:
        targets = [asset.value for asset in assets if asset.in_scope]
        return await self.probe_many(targets)

    async def probe_many(self, targets: list[str]) -> list[WebAsset]:
        limits = httpx.Limits(max_connections=self.settings.concurrency, max_keepalive_connections=self.settings.concurrency)
        timeout = httpx.Timeout(self.settings.timeout_seconds)
        headers = {"User-Agent": self.settings.user_agent, **self.settings.headers}
        async with httpx.AsyncClient(follow_redirects=True, verify=True, timeout=timeout, limits=limits, headers=headers) as client:
            semaphore = asyncio.Semaphore(self.settings.concurrency)

            async def run(target: str) -> list[WebAsset]:
                async with semaphore:
                    return await self.probe(target, client)

            nested = await asyncio.gather(*(run(target) for target in targets))
        return [item for group in nested for item in group]

    async def probe(self, target: str, client: httpx.AsyncClient) -> list[WebAsset]:
        candidates = [target] if target.startswith(("http://", "https://")) else [f"https://{target}", f"http://{target}"]
        found: list[WebAsset] = []
        for url in candidates:
            await self.rate_limiter.acquire()
            start = time.perf_counter()
            try:
                response = await client.get(url)
            except httpx.HTTPError as exc:
                logger.debug("http probe failed", url=url, error=str(exc))
                continue
            elapsed_ms = (time.perf_counter() - start) * 1000
            headers = dict(response.headers)
            html = response.text if "text/html" in response.headers.get("content-type", "") else ""
            soup = BeautifulSoup(html, "lxml") if html else None
            title_node = soup.find("title") if soup else None
            redirects = [str(item.url) for item in response.history]
            metadata = extract_header_metadata(headers)
            found.append(
                WebAsset(
                    url=str(response.url),
                    status_code=response.status_code,
                    title=title_node.get_text(strip=True)[:250] if title_node else None,
                    server=headers.get("server"),
                    technologies=detect_technologies(headers, html),
                    security_headers=analyze_security_headers(headers),
                    redirects=redirects,
                    response_ms=round(elapsed_ms, 2),
                    waf=fingerprint_waf(headers),
                    cdn=fingerprint_cdn(headers),
                    tls={"scheme": urlparse(str(response.url)).scheme, "http_version": response.http_version},
                )
            )
            found[-1].tls.update({"headers": metadata})
            if found and str(response.url).startswith("https://"):
                break
        return found
