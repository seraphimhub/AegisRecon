"""Form analysis utilities."""

from __future__ import annotations


def summarize_forms(forms: list[dict[str, object]]) -> dict[str, int]:
    return {
        "total": len(forms),
        "post": sum(1 for form in forms if form.get("method") == "POST"),
        "get": sum(1 for form in forms if form.get("method") == "GET"),
    }
