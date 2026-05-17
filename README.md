# AegisRecon

AegisRecon is a Python 3.12+ modular reconnaissance and crawling framework for authorized security assessments, internal asset inventory, bug bounty work within scope, blue-team reconnaissance, and defensive research.

**Legal disclaimer:** “This tool is intended strictly for authorized security testing, defensive reconnaissance, internal asset inventory, and lawful research activities. Users are solely responsible for ensuring they have explicit permission before scanning or crawling any target.”

## Safety Model

- Safe mode is enabled by default.
- Scope validation is performed before scanning and crawling.
- Robots.txt is respected by default for crawling.
- Rate limiting, bounded concurrency, retry caps, and depth/page limits are configured centrally.
- The project intentionally contains no exploitation, brute force, credential theft, authentication bypass, persistence, malware, or DDoS functionality.

## Install

```bash
cd AegisRecon
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
playwright install chromium
```

## CLI

```bash
aegis scan domain.com
aegis crawl https://target.com
aegis screenshot domain.com
aegis discover domain.com
aegis api-map domain.com
aegis js-analyze app.js
aegis report artifacts/scan.json
```

Profiles live in `aegis/config/profiles`: `stealth`, `balanced`, and `aggressive-safe`.

## Architecture

- `aegis/core`: orchestration, queueing, scheduling, rate limiting, graceful shutdown, exceptions.
- `aegis/crawler`: async BFS/DFS crawler, scope controls, URL normalization, robots.txt, sitemap, parsing, extraction.
- `aegis/recon`: passive subdomain enumeration, DNS, HTTP probing, headers, WAF/CDN, tech detection, WHOIS, ASN.
- `aegis/analyzers`: JavaScript, GraphQL, API mapping, forms, parameters, passive secret-pattern reporting.
- `aegis/browser`: Playwright screenshots, rendering, SPA support.
- `aegis/exporters`: JSON, CSV, Markdown, HTML, GraphML.
- `aegis/storage`: SQLAlchemy async database and repository layer.
- `aegis/plugins`: plugin SDK, dynamic loader, examples.
- `aegis/cli`: Typer and Rich command-line UX.

## Example

```bash
aegis scan example.com --profile stealth
aegis crawl https://example.com --profile balanced
aegis report artifacts/scan.json --output-dir artifacts/report
```

## Plugin Development

Create a module exposing `Plugin` that subclasses `AegisPlugin`:

```python
from aegis.plugins.base import AegisPlugin, PluginContext
from aegis.models.results import ScanResult

class Plugin(AegisPlugin):
    name = "my-plugin"

    async def on_scan_complete(self, result: ScanResult, context: PluginContext) -> None:
        result.statistics["my_plugin"] = "ok"
```

## Performance Notes

- Use `stealth` for low-noise scans and `balanced` for general work.
- Raise concurrency only for owned infrastructure and keep rate limits proportional.
- SQLite is the default persistence layer; use PostgreSQL for multi-worker or long-running inventory jobs.
- The crawler uses deduplication, connection pooling, bounded queues, and configurable backpressure controls.

## Docker

```bash
docker build -t aegisrecon .
docker run --rm -v "$PWD/artifacts:/app/artifacts" aegisrecon scan example.com
```