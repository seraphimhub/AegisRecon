"""Passive secret-pattern reporting for defensive review."""

from __future__ import annotations

from aegis.analyzers.javascript import SECRET_PATTERNS


def count_secret_patterns(text: str) -> dict[str, int]:
    return {name: count for name, pattern in SECRET_PATTERNS.items() if (count := len(pattern.findall(text)))}
