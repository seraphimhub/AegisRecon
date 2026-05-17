"""Conservative WAF and CDN fingerprinting."""

from __future__ import annotations


WAF_SIGNATURES = {
    "cloudflare": "Cloudflare",
    "akamai": "Akamai",
    "imperva": "Imperva",
    "incapsula": "Imperva",
    "sucuri": "Sucuri",
    "awsalb": "AWS ALB",
    "awselb": "AWS ELB",
    "barracuda": "Barracuda",
}

CDN_SIGNATURES = {
    "cloudflare": "Cloudflare",
    "akamai": "Akamai",
    "fastly": "Fastly",
    "cloudfront": "CloudFront",
    "cdn77": "CDN77",
    "stackpath": "StackPath",
}


def fingerprint_waf(headers: dict[str, str]) -> str | None:
    blob = " ".join(f"{key}: {value}" for key, value in headers.items()).lower()
    for needle, name in WAF_SIGNATURES.items():
        if needle in blob:
            return name
    return None


def fingerprint_cdn(headers: dict[str, str]) -> str | None:
    blob = " ".join(f"{key}: {value}" for key, value in headers.items()).lower()
    for needle, name in CDN_SIGNATURES.items():
        if needle in blob:
            return name
    return None
