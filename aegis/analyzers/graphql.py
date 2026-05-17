"""GraphQL endpoint detection and safe introspection probe builder."""

from __future__ import annotations

import httpx


INTROSPECTION_QUERY = "query IntrospectionCheck { __schema { queryType { name } } }"


def discover_graphql_candidates(urls: list[str]) -> list[str]:
    candidates = {url for url in urls if "graphql" in url.lower()}
    for url in urls:
        if url.rstrip("/").endswith("/api"):
            candidates.add(f"{url.rstrip('/')}/graphql")
    return sorted(candidates)


async def safe_introspection_check(url: str, timeout: float = 10.0) -> bool:
    try:
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
            response = await client.post(url, json={"query": INTROSPECTION_QUERY})
    except httpx.HTTPError:
        return False
    if response.status_code >= 400:
        return False
    return "__schema" in response.text
