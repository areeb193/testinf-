from __future__ import annotations

import os
import sys
from datetime import datetime
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.service import Service as ChromeService

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config.settings import SCREENSHOTS_DIR, SETTINGS  # noqa: E402
from utils.text_helpers import slugify  # noqa: E402

SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)


def resolve_chromedriver_path() -> str | None:
    env_path = os.getenv("CHROMEDRIVER_PATH")
    if env_path and Path(env_path).exists():
        return env_path

    cache_root = Path.home() / ".cache" / "selenium" / "chromedriver"
    if not cache_root.exists():
        return None

    candidates = sorted(cache_root.rglob("chromedriver.exe"), key=lambda path: path.stat().st_mtime, reverse=True)
    if not candidates:
        return None
    return str(candidates[0])


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--base-url", action="store", default=SETTINGS.base_url, help="Bookme base URL")
    parser.addoption("--headed", action="store_true", help="Run Chrome in visible mode")


@pytest.fixture(scope="session")
def base_url(request: pytest.FixtureRequest) -> str:
    return request.config.getoption("--base-url").rstrip("/")


@pytest.fixture(scope="session")
def login_credentials() -> dict[str, str]:
    return {
        "phone": SETTINGS.login_phone,
        "password": SETTINGS.login_password,
    }


@pytest.fixture
def driver(request: pytest.FixtureRequest):
    """Create a clean Chrome instance for every test case."""
    options = ChromeOptions()

    if not request.config.getoption("--headed"):
        options.add_argument("--headless=new")

    options.page_load_strategy = "eager"
    chrome_arguments = [
        f"--window-size={SETTINGS.window_size}",
        "--disable-gpu",
        "--disable-software-rasterizer",
        "--disable-dev-shm-usage",
        "--disable-notifications",
        "--disable-popup-blocking",
        "--disable-extensions",
        "--disable-background-networking",
        "--disable-sync",
        "--ignore-certificate-errors",
        "--log-level=3",
        "--lang=en-US",
    ]
    for argument in chrome_arguments:
        options.add_argument(argument)

    chromedriver_path = resolve_chromedriver_path()
    if chromedriver_path:
        browser = webdriver.Chrome(service=ChromeService(chromedriver_path), options=options)
    else:
        browser = webdriver.Chrome(options=options)

    browser.set_page_load_timeout(SETTINGS.page_load_timeout)
    browser.implicitly_wait(1)

    yield browser

    try:
        browser.quit()
    except Exception:
        # Avoid teardown crashes when Chrome is already closed after a network timeout.
        pass


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    """Save a screenshot after every test, including passed and failed cases."""
    outcome = yield
    report = outcome.get_result()

    if report.when != "call":
        return

    browser = item.funcargs.get("driver")
    if browser is None:
        return

    result = "passed" if report.passed else "failed"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{slugify(item.name)}_{result}_{timestamp}.png"

    try:
        browser.save_screenshot(str(SCREENSHOTS_DIR / filename))
    except Exception:
        pass
