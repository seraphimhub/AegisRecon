"""Robots.txt support using the standard parser."""

from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlparse, urlunparse
from urllib.robotparser import RobotFileParser

import aiohttp


@dataclass
class RobotsPolicy:
    parser: RobotFileParser
    user_agent: str

    def allowed(self, url: str) -> bool:
        return self.parser.can_fetch(self.user_agent, url)


async def fetch_robots(session: aiohttp.ClientSession, base_url: str, user_agent: str, timeout: float) -> RobotsPolicy:
    parsed = urlparse(base_url)
    robots_url = urlunparse((parsed.scheme, parsed.netloc, "/robots.txt", "", "", ""))
    parser = RobotFileParser(robots_url)
    try:
        async with session.get(robots_url, timeout=timeout) as response:
            if response.status >= 400:
                parser.parse([])
            else:
                parser.parse((await response.text(errors="ignore")).splitlines())
    except aiohttp.ClientError:
        parser.parse([])
    return RobotsPolicy(parser=parser, user_agent=user_agent)
