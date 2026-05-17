"""Validation and normalization helpers."""

from __future__ import annotations

import ipaddress
from urllib.parse import urlparse

import tldextract
from pydantic import AnyHttpUrl, TypeAdapter, ValidationError


_URL_ADAPTER = TypeAdapter(AnyHttpUrl)


def normalize_domain(domain: str) -> str:
    cleaned = domain.strip().lower().rstrip(".")
    if "://" in cleaned:
        cleaned = urlparse(cleaned).hostname or cleaned
    try:
        return str(ipaddress.ip_address(cleaned))
    except ValueError:
        pass
    if cleaned == "localhost":
        return cleaned
    extracted = tldextract.extract(cleaned)
    if not extracted.domain or not extracted.suffix:
        raise ValueError(f"Invalid domain: {domain}")
    return ".".join(part for part in [extracted.subdomain, extracted.domain, extracted.suffix] if part)


def registered_domain(value: str) -> str:
    host = urlparse(value).hostname if "://" in value else value
    try:
        return str(ipaddress.ip_address(host or value))
    except ValueError:
        pass
    if (host or value) == "localhost":
        return "localhost"
    extracted = tldextract.extract(host or value)
    return ".".join(part for part in [extracted.domain, extracted.suffix] if part)


def is_valid_url(url: str) -> bool:
    try:
        _URL_ADAPTER.validate_python(url)
        return True
    except ValidationError:
        return False


def same_registered_domain(left: str, right: str) -> bool:
    return registered_domain(left) == registered_domain(right)
