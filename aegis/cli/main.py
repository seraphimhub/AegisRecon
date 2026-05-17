"""AegisRecon command line interface."""

from __future__ import annotations

import asyncio
from pathlib import Path

import httpx
import typer

from aegis.analyzers.api_mapper import catalog_openapi_routes, detect_openapi
from aegis.analyzers.javascript import JavaScriptAnalyzer
from aegis.browser.screenshot import capture_screenshots
from aegis.config.settings import load_settings
from aegis.core.engine import ReconEngine
from aegis.core.queue import CrawlStrategy
from aegis.crawler.scope import Scope
from aegis.exporters.csv_exporter import export_csv
from aegis.exporters.graph_exporter import export_graph
from aegis.exporters.html_exporter import export_html
from aegis.exporters.json_exporter import export_json
from aegis.exporters.markdown_exporter import export_markdown
from aegis.models.results import ScanResult
from aegis.recon.http_probe import HTTPProbe
from aegis.utils.serde import dumps_bytes, loads_bytes
from aegis.utils.logger import configure_logging
from aegis.cli.ui import console, print_disclaimer, print_result_summary


app = typer.Typer(help="AegisRecon safe-by-default reconnaissance toolkit.")


def _settings(profile: str | None, config: Path | None, debug: bool) -> object:
    settings = load_settings(config, profile)
    configure_logging(settings.output_dir, debug=debug)
    return settings


@app.callback()
def callback() -> None:
    print_disclaimer()


@app.command()
def scan(
    target: str,
    profile: str = typer.Option("balanced", help="Config profile: stealth, balanced, aggressive-safe."),
    config: Path | None = typer.Option(None, help="YAML config file."),
    debug: bool = typer.Option(False, help="Enable debug logging."),
) -> None:
    """Run passive recon, DNS resolution, and HTTP probing."""

    async def run() -> None:
        settings = _settings(profile, config, debug)
        result = await ReconEngine(settings).scan(target)
        output = settings.output_dir / "scan.json"
        export_json(result, output)
        print_result_summary(result)
        console.print(f"[green]Saved JSON report:[/green] {output}")

    asyncio.run(run())


@app.command()
def crawl(
    url: str,
    strategy: CrawlStrategy = typer.Option(CrawlStrategy.BFS, help="Crawl strategy."),
    profile: str = typer.Option("balanced", help="Config profile."),
    config: Path | None = typer.Option(None, help="YAML config file."),
    debug: bool = typer.Option(False, help="Enable debug logging."),
) -> None:
    """Crawl an authorized web target."""

    async def run() -> None:
        settings = _settings(profile, config, debug)
        result = await ReconEngine(settings).crawl(url, strategy=strategy)
        output = settings.output_dir / "crawl.json"
        export_json(result, output)
        print_result_summary(result)
        console.print(f"[green]Saved crawl report:[/green] {output}")

    asyncio.run(run())


@app.command()
def screenshot(
    target: str,
    profile: str = typer.Option("balanced", help="Config profile."),
    config: Path | None = typer.Option(None, help="YAML config file."),
    debug: bool = typer.Option(False, help="Enable debug logging."),
) -> None:
    """Capture responsive screenshots for an authorized target."""

    async def run() -> None:
        settings = _settings(profile, config, debug)
        url = target if target.startswith(("http://", "https://")) else f"https://{target}"
        Scope.from_target(url).require(url)
        paths = await capture_screenshots(url, settings.output_dir / "screenshots")
        for path in paths:
            console.print(f"[green]Saved screenshot:[/green] {path}")

    asyncio.run(run())


@app.command()
def discover(
    target: str,
    profile: str = typer.Option("stealth", help="Config profile."),
    config: Path | None = typer.Option(None, help="YAML config file."),
    debug: bool = typer.Option(False, help="Enable debug logging."),
) -> None:
    """Run safe content discovery against common paths only."""

    common_paths = ["/robots.txt", "/sitemap.xml", "/security.txt", "/.well-known/security.txt", "/api", "/admin", "/login"]

    async def run() -> None:
        settings = _settings(profile, config, debug)
        base = target if target.startswith(("http://", "https://")) else f"https://{target}"
        scope = Scope.from_target(base)
        probe = HTTPProbe(settings)
        urls = [f"{base.rstrip('/')}{path}" for path in common_paths if scope.contains(f"{base.rstrip('/')}{path}")]
        result = ScanResult(target=target, web_assets=await probe.probe_many(urls)).finish()
        export_json(result, settings.output_dir / "discover.json")
        print_result_summary(result)

    asyncio.run(run())


@app.command("api-map")
def api_map(
    target: str,
    profile: str = typer.Option("balanced", help="Config profile."),
    config: Path | None = typer.Option(None, help="YAML config file."),
    debug: bool = typer.Option(False, help="Enable debug logging."),
) -> None:
    """Detect OpenAPI/Swagger and catalog routes."""

    async def run() -> None:
        settings = _settings(profile, config, debug)
        base = target if target.startswith(("http://", "https://")) else f"https://{target}"
        document = await detect_openapi(base, timeout=settings.timeout_seconds)
        routes = catalog_openapi_routes(document or {})
        output = settings.output_dir / "api-map.json"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(dumps_bytes({"target": target, "routes": routes}, indent=True))
        console.print(f"[green]Cataloged {len(routes)} routes:[/green] {output}")

    asyncio.run(run())


@app.command("js-analyze")
def js_analyze(path_or_url: str, output: Path = typer.Option(Path("artifacts/js-analysis.json"))) -> None:
    """Analyze a local or remote JavaScript file."""

    async def run() -> None:
        if path_or_url.startswith(("http://", "https://")):
            async with httpx.AsyncClient(timeout=20) as client:
                content = (await client.get(path_or_url)).text
        else:
            content = Path(path_or_url).read_text(encoding="utf-8")
        analysis = JavaScriptAnalyzer().analyze(content, source_url=path_or_url)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(dumps_bytes(analysis.__dict__, indent=True))
        console.print(f"[green]Saved JS analysis:[/green] {output}")

    asyncio.run(run())


@app.command()
def report(results_json: Path, output_dir: Path = typer.Option(Path("artifacts/report"))) -> None:
    """Generate JSON, CSV, Markdown, HTML, and GraphML reports from a result JSON file."""

    payload = loads_bytes(results_json.read_bytes())
    result = ScanResult.model_validate(payload)
    export_json(result, output_dir / "report.json")
    export_csv(result, output_dir / "report.csv")
    export_markdown(result, output_dir / "report.md")
    export_html(result, output_dir / "report.html")
    export_graph(result, output_dir / "report.graphml")
    console.print(f"[green]Reports written to:[/green] {output_dir}")


if __name__ == "__main__":
    app()
