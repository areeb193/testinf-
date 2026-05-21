from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
REPORTS_DIR = ROOT_DIR / "reports"
SCREENSHOTS_DIR = REPORTS_DIR / "screenshots"


@dataclass(frozen=True)
class TestSettings:
    """Central place for values used across the Selenium suite."""

    base_url: str = "https://bookme.pk"
    explicit_wait: int = 10
    page_load_timeout: int = 30
    window_size: str = "1440,1000"
    login_phone: str = os.getenv("BOOKME_LOGIN_PHONE", "+923344077054")
    login_password: str = os.getenv("BOOKME_LOGIN_PASSWORD", "areeb1114")


SETTINGS = TestSettings()
