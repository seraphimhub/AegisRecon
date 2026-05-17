"""HTML report exporter."""

from __future__ import annotations

from html import escape
from pathlib import Path

from aegis.models.results import ScanResult


def export_html(result: ScanResult, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = "\n".join(
        f"<tr><td>{escape(str(web.status_code))}</td><td>{escape(str(web.url))}</td><td>{escape(web.title or '')}</td></tr>"
        for web in result.web_assets
    )
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>AegisRecon Report</title>
<style>body{{font-family:system-ui;margin:2rem;max-width:1100px}}table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ddd;padding:.5rem;text-align:left}}</style>
</head><body><h1>AegisRecon Report: {escape(result.target)}</h1>
<p>Assets: {len(result.assets)} | Web assets: {len(result.web_assets)} | Pages: {len(result.pages)}</p>
<table><thead><tr><th>Status</th><th>URL</th><th>Title</th></tr></thead><tbody>{rows}</tbody></table>
</body></html>"""
    path.write_text(html, encoding="utf-8")
    return path
