"""Playwright rendering helpers."""

from __future__ import annotations

from pathlib import Path

from playwright.async_api import async_playwright


async def render_html_snapshot(url: str, output_path: Path, timeout_ms: int = 15_000) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        page = await browser.new_page()
        try:
            await page.goto(url, wait_until="networkidle", timeout=timeout_ms)
            output_path.write_text(await page.content(), encoding="utf-8")
        finally:
            await browser.close()
    return output_path
