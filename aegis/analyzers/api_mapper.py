"""API documentation discovery and route cataloging."""

from __future__ import annotations

from typing import Any

import httpx


OPENAPI_PATHS = ("/openapi.json", "/swagger.json", "/api-docs", "/v3/api-docs")


async def detect_openapi(base_url: str, timeout: float = 10.0) -> dict[str, Any] | None:
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
        for path in OPENAPI_PATHS:
            try:
                response = await client.get(f"{base_url.rstrip('/')}{path}")
            except httpx.HTTPError:
                continue
            if response.status_code < 400 and "json" in response.headers.get("content-type", ""):
                payload = response.json()
                if "openapi" in payload or "swagger" in payload:
                    return payload
    return None


def catalog_openapi_routes(document: dict[str, Any]) -> list[dict[str, str]]:
    routes: list[dict[str, str]] = []
    for path, methods in (document.get("paths") or {}).items():
        if not isinstance(methods, dict):
            continue
        for method, operation in methods.items():
            if method.lower() in {"get", "post", "put", "patch", "delete", "options", "head"}:
                routes.append(
                    {
                        "method": method.upper(),
                        "path": path,
                        "summary": str((operation or {}).get("summary", "")),
                    }
                )
    return routes
