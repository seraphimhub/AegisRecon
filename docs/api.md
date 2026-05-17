# Internal API

Primary entry points:

- `aegis.core.engine.ReconEngine.scan(target)` performs passive recon, DNS resolution, and HTTP probing.
- `aegis.core.engine.ReconEngine.crawl(url)` performs scoped crawling.
- `aegis.crawler.crawler.AsyncCrawler` exposes the lower-level crawler service.
- `aegis.recon.http_probe.HTTPProbe` probes URLs or normalized assets.
- `aegis.storage.repository.ScanRepository` persists normalized `ScanResult` objects.

All services accept explicit dependencies such as `Settings`, `Scope`, or session factories to keep testing and extension straightforward.
