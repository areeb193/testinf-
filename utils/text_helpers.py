from __future__ import annotations

import re


def slugify(value: str, max_length: int = 90) -> str:
    """Create a safe filename from a pytest test name."""
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", value).strip("_")
    return (cleaned or "screenshot")[:max_length]


def normalize_text(value: str) -> str:
    """Normalize visible text before assertions."""
    return re.sub(r"\s+", " ", value or "").strip().lower()
