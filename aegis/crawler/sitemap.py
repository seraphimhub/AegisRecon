"""Sitemap discovery and parsing."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from urllib.parse import urlparse, urlunparse

import aiohttp


async def fetch_sitemap_urls(session: aiohttp.ClientSession, base_url: str, timeout: float) -> list[str]:
    parsed = urlparse(base_url)
    sitemap_url = urlunparse((parsed.scheme, parsed.netloc, "/sitemap.xml", "", "", ""))
    try:
        async with session.get(sitemap_url, timeout=timeout) as response:
            if response.status >= 400:
                return []
            text = await response.text(errors="ignore")
    except aiohttp.ClientError:
        return []
    try:
        root = ET.fromstring(text)
    except ET.ParseError:
        return []
    urls: list[str] = []
    for node in root.iter():
        if node.tag.endswith("loc") and node.text:
            urls.append(node.text.strip())
    return urls
