"""Async crawler engine."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator

import aiohttp
from loguru import logger

from aegis.config.settings import Settings
from aegis.core.queue import CrawlQueue, CrawlStrategy, CrawlTask
from aegis.core.rate_limiter import RateLimiter
from aegis.crawler.normalizer import normalize_url, should_skip_url
from aegis.crawler.parser import parse_html
from aegis.crawler.robots import RobotsPolicy, fetch_robots
from aegis.crawler.scope import Scope
from aegis.crawler.sitemap import fetch_sitemap_urls
from aegis.models.results import CrawlPage
from aegis.utils.retry import retry_async


class AsyncCrawler:
    def __init__(self, settings: Settings, scope: Scope, strategy: CrawlStrategy = CrawlStrategy.BFS) -> None:
        self.settings = settings
        self.scope = scope
        self.strategy = strategy
        self.rate_limiter = RateLimiter(settings.rate_limit_per_second)
        self.queue = CrawlQueue(strategy=strategy)
        self.pages: list[CrawlPage] = []
        self._stop = asyncio.Event()
        self._active_tasks = 0

    async def crawl(self, start_url: str) -> list[CrawlPage]:
        self.scope.require(start_url)
        await self.queue.put(CrawlTask(normalize_url(start_url), 0))
        timeout = aiohttp.ClientTimeout(total=self.settings.timeout_seconds)
        headers = {"User-Agent": self.settings.user_agent, **self.settings.headers}
        connector = aiohttp.TCPConnector(limit=self.settings.concurrency, ssl=False)
        async with aiohttp.ClientSession(timeout=timeout, headers=headers, connector=connector) as session:
            if self.settings.respect_robots_txt:
                robots = await fetch_robots(session, start_url, self.settings.user_agent, self.settings.timeout_seconds)
            else:
                robots = None
            for url in await fetch_sitemap_urls(session, start_url, self.settings.timeout_seconds):
                normalized = normalize_url(url)
                if self._can_enqueue(normalized, 1, robots):
                    await self.queue.put(CrawlTask(normalized, 1))
            workers = [asyncio.create_task(self._worker(session, robots)) for _ in range(self.settings.concurrency)]
            await self._wait_until_complete()
            self._stop.set()
            await asyncio.gather(*workers, return_exceptions=True)
        return self.pages

    async def stream(self, start_url: str) -> AsyncIterator[CrawlPage]:
        for page in await self.crawl(start_url):
            yield page

    async def _wait_until_complete(self) -> None:
        while (len(self.queue) > 0 or self._active_tasks > 0) and len(self.pages) < self.settings.max_pages:
            await asyncio.sleep(0.05)

    async def _worker(self, session: aiohttp.ClientSession, robots: RobotsPolicy | None) -> None:
        while not self._stop.is_set() and len(self.pages) < self.settings.max_pages:
            try:
                task = await asyncio.wait_for(self.queue.get(), timeout=0.25)
            except TimeoutError:
                continue
            try:
                self._active_tasks += 1
                page = await self._fetch_and_parse(session, task, robots)
                if page:
                    self.pages.append(page)
                    if task.depth < self.settings.max_depth:
                        for link in page.links:
                            normalized = normalize_url(link)
                            if self._can_enqueue(normalized, task.depth + 1, robots):
                                await self.queue.put(CrawlTask(normalized, task.depth + 1))
            finally:
                self._active_tasks -= 1
                self.queue.task_done()

    def _can_enqueue(self, url: str, depth: int, robots: RobotsPolicy | None) -> bool:
        if depth > self.settings.max_depth or should_skip_url(url):
            return False
        if not self.scope.contains(url):
            return False
        if robots and not robots.allowed(url):
            logger.debug("robots.txt disallowed url", url=url)
            return False
        return True

    async def _fetch_and_parse(
        self,
        session: aiohttp.ClientSession,
        task: CrawlTask,
        robots: RobotsPolicy | None,
    ) -> CrawlPage | None:
        if robots and not robots.allowed(task.url):
            return None

        async def request() -> CrawlPage | None:
            await self.rate_limiter.acquire()
            async with session.get(task.url, allow_redirects=True) as response:
                content_type = response.headers.get("content-type", "")
                if "text/html" not in content_type:
                    return CrawlPage(url=task.url, depth=task.depth, status_code=response.status)
                html = await response.text(errors="ignore")
                return parse_html(str(response.url), task.depth, response.status, html)

        try:
            return await retry_async(request, retries=self.settings.retries, retry_exceptions=(aiohttp.ClientError, TimeoutError))
        except Exception as exc:
            logger.warning("crawl request failed", url=task.url, error=str(exc))
            return None
