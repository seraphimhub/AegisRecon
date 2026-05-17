"""HTTP response parsing."""

from __future__ import annotations

from bs4 import BeautifulSoup

from aegis.crawler.extractor import extract_forms, extract_links, extract_parameters, extract_scripts
from aegis.models.results import CrawlPage


def parse_html(url: str, depth: int, status_code: int | None, html: str) -> CrawlPage:
    soup = BeautifulSoup(html, "lxml")
    title_node = soup.find("title")
    links = extract_links(html, url)
    return CrawlPage(
        url=url,
        depth=depth,
        status_code=status_code,
        title=title_node.get_text(strip=True)[:250] if title_node else None,
        links=links,
        scripts=extract_scripts(html, url),
        forms=extract_forms(html),
        parameters=extract_parameters(links),
    )
