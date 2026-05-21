from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.home_page import HomePage


class LoginPage(HomePage):
    """Login modal/page behavior for credential entry and validation checks."""

    PHONE_INPUT_XPATH = "//input[@placeholder='Enter a phone number' or contains(@class,'vti__input')]"
    PASSWORD_INPUT_XPATH = "//input[@placeholder='Enter Password' or @type='password']"

    def wait_for_login_form(self) -> bool:
        try:
            WebDriverWait(self.driver, 15).until(EC.visibility_of_element_located((By.XPATH, self.PHONE_INPUT_XPATH)))
            WebDriverWait(self.driver, 15).until(EC.visibility_of_element_located((By.XPATH, self.PASSWORD_INPUT_XPATH)))
            return True
        except Exception:
            return False

    def enter_phone(self, phone: str) -> bool:
        candidates = self.find_all(By.XPATH, self.PHONE_INPUT_XPATH)
        for element in candidates:
            try:
                if not element.is_displayed() or not element.is_enabled():
                    continue
                element.click()
                element.send_keys(Keys.CONTROL, "a")
                element.send_keys(phone)
                return True
            except Exception:
                continue
        typed = self.type_if_present(["phone", "mobile", "number"], phone)
        if typed:
            return True
        return self.type_if_present(["email"], phone)

    def enter_password(self, password: str) -> bool:
        candidates = self.find_all(By.XPATH, self.PASSWORD_INPUT_XPATH)
        for element in candidates:
            try:
                if not element.is_displayed() or not element.is_enabled():
                    continue
                element.click()
                element.send_keys(Keys.CONTROL, "a")
                element.send_keys(password)
                return True
            except Exception:
                continue
        return self.type_if_present(["password", "passcode"], password)

    def submit_login(self) -> None:
        submit_selectors = [
            "//button[normalize-space()='Sign in']",
            "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'sign in')]",
            "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'login')]",
            "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'continue')]",
            "//input[@type='submit']",
        ]
        for xpath in submit_selectors:
            if self.safe_click(By.XPATH, xpath):
                return
        password_input = self.find_input_by_keywords(["password"])
        if password_input is not None:
            password_input.send_keys(Keys.ENTER)

    def attempt_login(self, phone: str, password: str, force_invalid_password: bool = False) -> None:
        self.open_login()
        self.wait_for_login_form()
        self.log_step("Enter phone and password in login form")
        self.enter_phone(phone)
        password_to_use = f"{password}_wrong" if force_invalid_password else password
        self.enter_password(password_to_use)
        self.log_step("Submit login form")
        self.submit_login()

    def submit_empty_login(self) -> None:
        self.open_login()
        self.submit_login()

    def login_ui_is_visible(self) -> bool:
        return self.contains_any(["login", "sign in", "phone", "email", "password", "continue", "otp"])

    def validation_or_login_prompt_is_visible(self) -> bool:
        return self.contains_any([
            "required",
            "invalid",
            "incorrect",
            "wrong",
            "phone",
            "email",
            "password",
            "continue",
            "otp",
            "login",
        ])

    def login_button_still_visible(self) -> bool:
        return self.contains_any(["login", "sign in"])
