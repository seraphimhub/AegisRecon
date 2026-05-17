"""WHOIS lookup via local whois client when available."""

from __future__ import annotations

import asyncio


async def lookup_whois(domain: str, timeout: float = 10.0) -> dict[str, str]:
    try:
        process = await asyncio.create_subprocess_exec(
            "whois",
            domain,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL,
        )
        stdout, _ = await asyncio.wait_for(process.communicate(), timeout=timeout)
    except (FileNotFoundError, TimeoutError):
        return {}
    text = stdout.decode("utf-8", errors="ignore")
    wanted = ("registrar", "creation date", "updated date", "registry expiry date", "name server")
    parsed: dict[str, str] = {}
    for line in text.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        lowered = key.strip().lower()
        if lowered in wanted and lowered not in parsed:
            parsed[lowered] = value.strip()
    return parsed
