"""Screenshot capture using Playwright."""

from __future__ import annotations

from pathlib import Path

from playwright.async_api import async_playwright

from aegis.utils.helpers import safe_filename


RESPONSIVE_VIEWPORTS = {
    "desktop": {"width": 1440, "height": 1000},
    "tablet": {"width": 834, "height": 1112},
    "mobile": {"width": 390, "height": 844},
}


async def capture_screenshots(url: str, output_dir: Path, full_page: bool = True) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            for name, viewport in RESPONSIVE_VIEWPORTS.items():
                page = await browser.new_page(viewport=viewport)
                try:
                    await page.goto(url, wait_until="networkidle", timeout=20_000)
                    path = output_dir / safe_filename(f"{url}-{name}", ".png")
                    await page.screenshot(path=path, full_page=full_page)
                    paths.append(path)
                except Exception:
                    path = output_dir / safe_filename(f"{url}-{name}-error", ".png")
                    await page.screenshot(path=path, full_page=True)
                    paths.append(path)
                finally:
                    await page.close()
        finally:
            await browser.close()
    return paths
