"""SPA route rendering support."""

from __future__ import annotations

from playwright.async_api import Page


async def wait_for_spa_idle(page: Page) -> None:
    await page.wait_for_load_state("domcontentloaded")
    try:
        await page.wait_for_load_state("networkidle", timeout=10_000)
    except Exception:
        await page.wait_for_timeout(1500)
