"""ASN lookup using RIPE Stat public data API."""

from __future__ import annotations

import aiohttp


async def lookup_asn(ip_address: str, timeout: float = 10.0) -> dict[str, object]:
    url = f"https://stat.ripe.net/data/prefix-overview/data.json?resource={ip_address}"
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=timeout)) as session:
            async with session.get(url) as response:
                if response.status >= 400:
                    return {}
                payload = await response.json(content_type=None)
    except aiohttp.ClientError:
        return {}
    data = payload.get("data", {})
    asns = data.get("asns") or []
    return {"resource": data.get("resource"), "asns": asns}
