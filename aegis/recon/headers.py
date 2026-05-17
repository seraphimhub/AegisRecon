"""HTTP header analysis."""

from __future__ import annotations


SECURITY_HEADERS = {
    "content-security-policy": "CSP",
    "strict-transport-security": "HSTS",
    "x-content-type-options": "X-Content-Type-Options",
    "x-frame-options": "X-Frame-Options",
    "referrer-policy": "Referrer-Policy",
    "permissions-policy": "Permissions-Policy",
    "cross-origin-resource-policy": "CORP",
}


def analyze_security_headers(headers: dict[str, str]) -> dict[str, str]:
    lowered = {key.lower(): value for key, value in headers.items()}
    return {label: lowered[name] for name, label in SECURITY_HEADERS.items() if name in lowered}


def extract_header_metadata(headers: dict[str, str]) -> dict[str, object]:
    lowered = {key.lower(): value for key, value in headers.items()}
    return {
        "csp": lowered.get("content-security-policy"),
        "hsts": lowered.get("strict-transport-security"),
        "cookies": [value for key, value in headers.items() if key.lower() == "set-cookie"],
        "cache": {key: lowered.get(key) for key in ("cache-control", "etag", "expires") if key in lowered},
        "cors": {
            key: lowered.get(key)
            for key in (
                "access-control-allow-origin",
                "access-control-allow-credentials",
                "access-control-allow-methods",
            )
            if key in lowered
        },
    }
