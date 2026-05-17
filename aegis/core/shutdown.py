"""Graceful shutdown coordination."""

from __future__ import annotations

import asyncio
import signal
from types import FrameType

from loguru import logger


class ShutdownManager:
    def __init__(self) -> None:
        self.event = asyncio.Event()

    def install(self) -> None:
        loop = asyncio.get_running_loop()
        for signame in ("SIGINT", "SIGTERM"):
            sig = getattr(signal, signame, None)
            if sig is None:
                continue
            try:
                loop.add_signal_handler(sig, self.request_shutdown)
            except NotImplementedError:
                signal.signal(sig, self._sync_handler)

    def _sync_handler(self, signum: int, frame: FrameType | None) -> None:
        self.request_shutdown()

    def request_shutdown(self) -> None:
        logger.warning("shutdown requested")
        self.event.set()

    @property
    def requested(self) -> bool:
        return self.event.is_set()
