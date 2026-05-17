"""Parameter analysis utilities."""

from __future__ import annotations


def deduplicate_parameters(parameters: list[str]) -> list[str]:
    return sorted({parameter for parameter in parameters if parameter})
