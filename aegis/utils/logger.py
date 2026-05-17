"""Loguru setup for console, JSON, and rotating file logs."""

from __future__ import annotations

import sys
from pathlib import Path

from loguru import logger


def configure_logging(output_dir: Path, debug: bool = False, json_logs: bool = False) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    logger.remove()
    logger.add(
        sys.stderr,
        level="DEBUG" if debug else "INFO",
        serialize=json_logs,
        enqueue=True,
        backtrace=debug,
        diagnose=debug,
    )
    logger.add(
        output_dir / "aegisrecon.log",
        level="DEBUG",
        rotation="10 MB",
        retention="14 days",
        serialize=True,
        enqueue=True,
    )
