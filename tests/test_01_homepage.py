from __future__ import annotations

import pytest

from pages.home_page import HomePage


@pytest.mark.smoke
def test_tc_01_homepage_loads_successfully(driver, base_url):
    home = HomePage(driver, base_url)
    home.open_home()

    assert home.homepage_loaded()


@pytest.mark.smoke
def test_tc_02_main_services_are_visible_on_homepage(driver, base_url):
    home = HomePage(driver, base_url)
    home.open_home()

    assert home.main_services_visible()
