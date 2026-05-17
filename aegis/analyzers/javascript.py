"""JavaScript reconnaissance helpers."""

from __future__ import annotations

import re
from dataclasses import dataclass, field


URL_RE = re.compile(r"""(?:"|')((?:https?:)?//[^"']+|/[A-Za-z0-9_./?&=%:-]{2,})(?:"|')""")
FETCH_RE = re.compile(r"""\b(?:fetch|axios\.(?:get|post|put|delete)|XMLHttpRequest)\s*\(?\s*["']([^"']+)["']""")
IMPORT_RE = re.compile(r"""\bimport\s*\(\s*["']([^"']+)["']\s*\)""")
WS_RE = re.compile(r"""(?:"|')(wss?://[^"']+)(?:"|')""")
GRAPHQL_RE = re.compile(r"""(?i)(/graphql|graphql[._-]?endpoint|query\s+\w+\s*\{|mutation\s+\w+\s*\{)""")
SECRET_PATTERNS = {
    "aws_access_key_id": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "generic_api_key": re.compile(r"(?i)\b(api[_-]?key|token|secret)\b['\"\s:=]{1,8}[A-Za-z0-9_\-]{16,}"),
    "jwt": re.compile(r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b"),
}


@dataclass
class JavaScriptAnalysis:
    urls: list[str] = field(default_factory=list)
    api_routes: list[str] = field(default_factory=list)
    secret_matches: dict[str, int] = field(default_factory=dict)
    source_maps: list[str] = field(default_factory=list)
    dynamic_imports: list[str] = field(default_factory=list)
    websockets: list[str] = field(default_factory=list)
    graphql_indicators: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)


class JavaScriptAnalyzer:
    def analyze(self, content: str, *, source_url: str | None = None) -> JavaScriptAnalysis:
        urls = sorted({match for match in URL_RE.findall(content)})
        api_routes = sorted({match for match in FETCH_RE.findall(content)} | {url for url in urls if "/api/" in url.lower()})
        secret_matches = {name: len(pattern.findall(content)) for name, pattern in SECRET_PATTERNS.items()}
        secret_matches = {name: count for name, count in secret_matches.items() if count}
        source_maps = sorted({f"{source_url}.map"} if source_url and "sourceMappingURL" in content else set())
        source_maps.extend(re.findall(r"sourceMappingURL=([^\s*]+)", content))
        dependencies = sorted(set(re.findall(r"""from\s+["']([^."'][^"']+)["']""", content)))
        return JavaScriptAnalysis(
            urls=urls,
            api_routes=api_routes,
            secret_matches=secret_matches,
            source_maps=sorted(set(source_maps)),
            dynamic_imports=sorted(set(IMPORT_RE.findall(content))),
            websockets=sorted(set(WS_RE.findall(content))),
            graphql_indicators=sorted(set(GRAPHQL_RE.findall(content))),
            dependencies=dependencies,
        )
