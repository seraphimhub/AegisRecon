# Architecture

AegisRecon follows clean architecture boundaries:

- CLI commands parse user intent and display Rich output.
- Service classes orchestrate workflows and accept `Settings` through dependency injection.
- Domain models are Pydantic objects.
- Storage is behind a repository layer.
- Exporters consume normalized `ScanResult` models.
- Plugins receive event hooks and cannot bypass scope controls built into the core services.

Execution flow:

1. Validate authorized scope.
2. Run passive recon.
3. Resolve DNS.
4. Probe HTTP/HTTPS.
5. Create crawl queue.
6. Crawl static and dynamic pages.
7. Analyze JavaScript and APIs.
8. Run safe content discovery.
9. Capture screenshots.
10. Normalize and persist data.
11. Export reports.
