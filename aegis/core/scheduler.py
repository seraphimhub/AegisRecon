"""Simple async task scheduler with bounded concurrency."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from typing import TypeVar

T = TypeVar("T")


class Scheduler:
    def __init__(self, concurrency: int) -> None:
        self._semaphore = asyncio.Semaphore(concurrency)

    async def run(self, tasks: list[Callable[[], Awaitable[T]]]) -> list[T]:
        async def guarded(task: Callable[[], Awaitable[T]]) -> T:
            async with self._semaphore:
                return await task()

        return await asyncio.gather(*(guarded(task) for task in tasks))
