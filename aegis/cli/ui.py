"""Rich UI helpers."""

from __future__ import annotations

from rich.console import Console
from rich.table import Table

from aegis.models.results import ScanResult


console = Console()

DISCLAIMER = (
    "This tool is intended strictly for authorized security testing, defensive reconnaissance, internal asset "
    "inventory, and lawful research activities. Users are solely responsible for ensuring they have explicit "
    "permission before scanning or crawling any target."
)


def print_disclaimer() -> None:
    console.print(f"[bold yellow]{DISCLAIMER}[/bold yellow]")


def print_result_summary(result: ScanResult) -> None:
    table = Table(title=f"AegisRecon Summary: {result.target}")
    table.add_column("Metric")
    table.add_column("Value", justify="right")
    table.add_row("Assets", str(len(result.assets)))
    table.add_row("Web Assets", str(len(result.web_assets)))
    table.add_row("Crawled Pages", str(len(result.pages)))
    table.add_row("Findings", str(len(result.findings)))
    console.print(table)
