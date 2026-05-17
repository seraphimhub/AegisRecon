"""Authorized scope enforcement."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from urllib.parse import urlparse

from aegis.core.exceptions import ScopeViolationError
from aegis.utils.validators import normalize_domain, registered_domain


@dataclass(frozen=True)
class Scope:
    roots: tuple[str, ...]
    include_patterns: tuple[str, ...] = ()
    exclude_patterns: tuple[str, ...] = ()
    allow_subdomains: bool = True
    _compiled_include: tuple[re.Pattern[str], ...] = field(init=False, repr=False)
    _compiled_exclude: tuple[re.Pattern[str], ...] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        normalized = tuple(normalize_domain(root) for root in self.roots)
        object.__setattr__(self, "roots", normalized)
        object.__setattr__(self, "_compiled_include", tuple(re.compile(p) for p in self.include_patterns))
        object.__setattr__(self, "_compiled_exclude", tuple(re.compile(p) for p in self.exclude_patterns))

    @classmethod
    def from_target(cls, target: str, *, include: list[str] | None = None, exclude: list[str] | None = None) -> "Scope":
        host = urlparse(target).hostname if "://" in target else target
        return cls((host or target,), tuple(include or ()), tuple(exclude or ()))

    def contains(self, value: str) -> bool:
        host = urlparse(value).hostname if "://" in value else value
        if not host:
            return False
        host = host.lower().rstrip(".")
        if any(pattern.search(value) for pattern in self._compiled_exclude):
            return False
        if self._compiled_include and not any(pattern.search(value) for pattern in self._compiled_include):
            return False
        if self.allow_subdomains:
            return any(host == root or host.endswith(f".{root}") for root in self.roots)
        return host in self.roots

    def require(self, value: str) -> None:
        if not self.contains(value):
            raise ScopeViolationError(f"Target is outside authorized scope: {value}")

    def root_registered_domain(self) -> str:
        return registered_domain(self.roots[0])
