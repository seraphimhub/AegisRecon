"""URL normalization and filtering."""

from __future__ import annotations

from urllib.parse import parse_qsl, urlencode, urljoin, urlparse, urlunparse


TRACKING_PARAMS = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "fbclid", "gclid"}


def normalize_url(url: str, base_url: str | None = None) -> str:
    resolved = urljoin(base_url, url) if base_url else url
    parsed = urlparse(resolved)
    scheme = (parsed.scheme or "https").lower()
    netloc = parsed.netloc.lower()
    path = parsed.path or "/"
    query_pairs = [(k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=True) if k not in TRACKING_PARAMS]
    query = urlencode(sorted(query_pairs), doseq=True)
    return urlunparse((scheme, netloc, path, "", query, ""))


def should_skip_url(url: str) -> bool:
    lowered = url.lower()
    blocked_extensions = (
        ".7z",
        ".avi",
        ".dmg",
        ".exe",
        ".iso",
        ".mp4",
        ".pdf",
        ".tar",
        ".zip",
    )
    return any(lowered.endswith(extension) for extension in blocked_extensions)
