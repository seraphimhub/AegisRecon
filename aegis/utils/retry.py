"""Async retry helper with exponential backoff."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from typing import TypeVar

from loguru import logger

T = TypeVar("T")


async def retry_async(
    operation: Callable[[], Awaitable[T]],
    *,
    retries: int,
    base_delay: float = 0.25,
    retry_exceptions: tuple[type[Exception], ...] = (Exception,),
) -> T:
    attempt = 0
    while True:
        try:
            return await operation()
        except retry_exceptions as exc:
            if attempt >= retries:
                raise
            delay = base_delay * (2**attempt)
            logger.debug("retrying operation after error", error=str(exc), delay=delay)
            await asyncio.sleep(delay)
            attempt += 1
