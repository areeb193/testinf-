from __future__ import annotations

from pages.login_page import LoginPage


def test_tc_03_login_modal_or_login_page_opens(driver, base_url):
    login = LoginPage(driver, base_url)
    login.open_login()

    assert login.login_ui_is_visible()


def test_tc_04_invalid_login_validation(driver, base_url, login_credentials):
    login = LoginPage(driver, base_url)
    login.attempt_login(
        phone=login_credentials["phone"],
        password=login_credentials["password"],
        force_invalid_password=True,
    )

    assert login.validation_or_login_prompt_is_visible()
    assert login.login_button_still_visible()
