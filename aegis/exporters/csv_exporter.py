"""CSV exporter."""

from __future__ import annotations

import csv
from pathlib import Path

from aegis.models.results import ScanResult


def export_csv(result: ScanResult, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["type", "value", "source", "confidence", "status"])
        for asset in result.assets:
            writer.writerow([asset.asset_type, asset.value, asset.source, asset.confidence, asset.metadata.get("resolved")])
        for web in result.web_assets:
            writer.writerow(["web", str(web.url), web.server or "", "", web.status_code])
    return path
