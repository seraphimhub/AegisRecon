"""Lightweight technology detection."""

from __future__ import annotations


def detect_technologies(headers: dict[str, str], html: str = "") -> list[str]:
    blob = (" ".join(f"{key}: {value}" for key, value in headers.items()) + " " + html[:20_000]).lower()
    signatures = {
        "wordpress": "WordPress",
        "wp-content": "WordPress",
        "drupal": "Drupal",
        "next.js": "Next.js",
        "__next": "Next.js",
        "react": "React",
        "vue": "Vue",
        "angular": "Angular",
        "nginx": "nginx",
        "apache": "Apache",
        "cloudflare": "Cloudflare",
    }
    return sorted({name for needle, name in signatures.items() if needle in blob})
