"""HTML extraction helpers."""

from __future__ import annotations

from urllib.parse import urlparse

from bs4 import BeautifulSoup

from aegis.crawler.normalizer import normalize_url


def extract_links(html: str, base_url: str) -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    links: set[str] = set()
    for tag in soup.find_all(["a", "area"], href=True):
        links.add(normalize_url(str(tag["href"]), base_url))
    return sorted(links)


def extract_scripts(html: str, base_url: str) -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    scripts: set[str] = set()
    for tag in soup.find_all("script", src=True):
        scripts.add(normalize_url(str(tag["src"]), base_url))
    return sorted(scripts)


def extract_assets(html: str, base_url: str) -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    assets: set[str] = set()
    for tag, attr in [("img", "src"), ("link", "href"), ("source", "src"), ("video", "src")]:
        for node in soup.find_all(tag):
            value = node.get(attr)
            if value:
                assets.add(normalize_url(str(value), base_url))
    return sorted(assets)


def extract_forms(html: str) -> list[dict[str, object]]:
    soup = BeautifulSoup(html, "lxml")
    forms: list[dict[str, object]] = []
    for form in soup.find_all("form"):
        fields = []
        for field in form.find_all(["input", "textarea", "select"]):
            name = field.get("name")
            if name:
                fields.append({"name": name, "type": field.get("type", field.name)})
        forms.append(
            {
                "method": str(form.get("method", "get")).upper(),
                "action": form.get("action"),
                "fields": fields,
            }
        )
    return forms


def extract_parameters(urls: list[str]) -> list[str]:
    names: set[str] = set()
    for url in urls:
        query = urlparse(url).query
        for pair in query.split("&"):
            if "=" in pair:
                names.add(pair.split("=", 1)[0])
    return sorted(name for name in names if name)
