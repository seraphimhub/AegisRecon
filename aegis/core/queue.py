"""Typed async crawl queue with deduplication."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from enum import StrEnum


class CrawlStrategy(StrEnum):
    BFS = "bfs"
    DFS = "dfs"


@dataclass(frozen=True, slots=True)
class CrawlTask:
    url: str
    depth: int = 0


class CrawlQueue:
    def __init__(self, strategy: CrawlStrategy = CrawlStrategy.BFS, maxsize: int = 10_000) -> None:
        self.strategy = strategy
        self._queue: asyncio.Queue[CrawlTask] = asyncio.Queue(maxsize=maxsize)
        self._seen: set[str] = set()

    def __len__(self) -> int:
        return self._queue.qsize()

    @property
    def seen_count(self) -> int:
        return len(self._seen)

    async def put(self, task: CrawlTask) -> bool:
        if task.url in self._seen:
            return False
        self._seen.add(task.url)
        await self._queue.put(task)
        return True

    async def get(self) -> CrawlTask:
        if self.strategy == CrawlStrategy.BFS:
            return await self._queue.get()
        items: list[CrawlTask] = []
        while not self._queue.empty():
            items.append(self._queue.get_nowait())
        if not items:
            return await self._queue.get()
        task = items.pop()
        for item in items:
            self._queue.put_nowait(item)
        return task

    def task_done(self) -> None:
        self._queue.task_done()
