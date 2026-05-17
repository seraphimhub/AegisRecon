"""Markdown report exporter."""

from __future__ import annotations

from pathlib import Path

from aegis.models.results import ScanResult


def export_markdown(result: ScanResult, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# AegisRecon Report: {result.target}",
        "",
        "## Summary",
        f"- Assets: {len(result.assets)}",
        f"- Web assets: {len(result.web_assets)}",
        f"- Crawled pages: {len(result.pages)}",
        f"- Findings: {len(result.findings)}",
        "",
        "## Web Assets",
    ]
    for web in result.web_assets:
        lines.append(f"- `{web.status_code}` {web.url} {web.title or ''}")
    lines.extend(["", "## Crawled Pages"])
    for page in result.pages:
        lines.append(f"- depth {page.depth}: {page.url} ({len(page.links)} links)")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path
