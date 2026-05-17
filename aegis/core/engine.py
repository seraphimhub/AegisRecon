"""High-level orchestration for the standard AegisRecon execution flow."""

from __future__ import annotations

from datetime import UTC, datetime

from aegis.config.settings import Settings
from aegis.core.queue import CrawlStrategy
from aegis.crawler.crawler import AsyncCrawler
from aegis.crawler.scope import Scope
from aegis.models.results import ScanResult
from aegis.recon.dns import DNSResolver
from aegis.recon.http_probe import HTTPProbe
from aegis.recon.subdomains import SubdomainEnumerator


class ReconEngine:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def scan(self, target: str) -> ScanResult:
        scope = Scope.from_target(target, include=self.settings.include_patterns, exclude=self.settings.exclude_patterns)
        scope.require(target)
        result = ScanResult(target=target)
        enumerator = SubdomainEnumerator(self.settings, scope)
        result.assets = await enumerator.enumerate(target)
        resolver = DNSResolver(self.settings)
        resolved = await resolver.resolve_assets(result.assets)
        result.assets = resolved
        probe = HTTPProbe(self.settings)
        result.web_assets = await probe.probe_assets(result.assets)
        result.completed_at = datetime.now(UTC)
        result.finish()
        return result

    async def crawl(self, url: str, strategy: CrawlStrategy = CrawlStrategy.BFS) -> ScanResult:
        scope = Scope.from_target(url, include=self.settings.include_patterns, exclude=self.settings.exclude_patterns)
        crawler = AsyncCrawler(self.settings, scope, strategy=strategy)
        result = ScanResult(target=url)
        result.pages = await crawler.crawl(url)
        return result.finish()
