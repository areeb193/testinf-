from __future__ import annotations

from collections.abc import Iterable
from urllib.parse import urljoin

from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.text_helpers import normalize_text


class BasePage:
    """Common reusable Selenium actions used by all page objects."""

    def __init__(self, driver: WebDriver, base_url: str, timeout: int = 10) -> None:
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(driver, timeout)

    def build_url(self, path: str = "") -> str:
        if path.startswith("http"):
            return path
        return urljoin(f"{self.base_url}/", path.lstrip("/"))

    def open(self, path: str = "") -> None:
        """Open a relative or absolute URL and continue safely if heavy assets timeout."""
        self.log_step(f"Open URL: {self.build_url(path)}")
        try:
            self.driver.get(self.build_url(path))
        except TimeoutException:
            self.stop_page_loading()
        self.dismiss_common_popups()

    def stop_page_loading(self) -> None:
        try:
            self.driver.execute_script("window.stop();")
        except WebDriverException:
            pass

    def scroll_to_bottom(self) -> None:
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

    def scroll_to_top(self) -> None:
        self.driver.execute_script("window.scrollTo(0, 0);")

    def find_all(self, by: str, locator: str) -> list[WebElement]:
        try:
            return self.driver.find_elements(by, locator)
        except WebDriverException:
            return []

    def visible_element(self, by: str, locator: str) -> WebElement:
        return self.wait.until(EC.visibility_of_element_located((by, locator)))

    def clickable_element(self, by: str, locator: str) -> WebElement:
        return self.wait.until(EC.element_to_be_clickable((by, locator)))

    def safe_click(self, by: str, locator: str) -> bool:
        """Click an element with normal click first, then JavaScript fallback."""
        try:
            element = self.clickable_element(by, locator)
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
            try:
                element.click()
            except WebDriverException:
                self.driver.execute_script("arguments[0].click();", element)
            self.dismiss_common_popups()
            return True
        except Exception:
            return False

    def wait_for_url_contains(self, text: str, timeout: int | None = None) -> bool:
        wait = WebDriverWait(self.driver, timeout or self.wait._timeout)
        try:
            wait.until(EC.url_contains(text))
            return True
        except Exception:
            return False

    def wait_for_text(self, text: str, timeout: int | None = None) -> bool:
        wait = WebDriverWait(self.driver, timeout or self.wait._timeout)
        lowered = normalize_text(text)
        try:
            wait.until(lambda _: lowered in self.all_page_text())
            return True
        except Exception:
            return False

    def click_text(self, text: str) -> bool:
        """Click link/button/tab by visible text using a case-insensitive XPath."""
        xpath = (
            "//*[self::a or self::button or @role='button' or contains(@class,'tab') or contains(@class,'nav')]"
            f"[contains(translate(normalize-space(.), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), {self.xpath_literal(text.lower())})]"
        )
        return self.safe_click(By.XPATH, xpath)

    def body_text(self) -> str:
        try:
            return self.driver.find_element(By.TAG_NAME, "body").text
        except WebDriverException:
            return ""

    def title_text(self) -> str:
        try:
            return self.driver.title or ""
        except WebDriverException:
            return ""

    def page_source_text(self) -> str:
        try:
            return self.driver.page_source or ""
        except WebDriverException:
            return ""

    def all_page_text(self) -> str:
        return normalize_text(f"{self.title_text()} {self.body_text()} {self.page_source_text()}")

    def contains_any(self, expected_words: Iterable[str]) -> bool:
        page_text = self.all_page_text()
        return any(normalize_text(word) in page_text for word in expected_words)

    def contains_all(self, expected_words: Iterable[str]) -> bool:
        page_text = self.all_page_text()
        return all(normalize_text(word) in page_text for word in expected_words)

    def find_input_by_keywords(self, keywords: Iterable[str]) -> WebElement | None:
        """Find an input by placeholder, aria-label, name, id, type, or visible metadata."""
        lowered = [normalize_text(word) for word in keywords]
        candidates = self.find_all(By.XPATH, "//input | //textarea | //*[@contenteditable='true']")
        for element in candidates:
            if not element.is_displayed():
                continue
            metadata = " ".join(
                filter(
                    None,
                    [
                        element.get_attribute("placeholder"),
                        element.get_attribute("aria-label"),
                        element.get_attribute("name"),
                        element.get_attribute("id"),
                        element.get_attribute("type"),
                        element.text,
                    ],
                )
            )
            metadata = normalize_text(metadata)
            if any(keyword in metadata for keyword in lowered):
                return element
        return None

    def type_if_present(self, keywords: Iterable[str], value: str) -> bool:
        element = self.find_input_by_keywords(keywords)
        if element is None:
            return False
        try:
            element.clear()
        except WebDriverException:
            pass
        element.send_keys(value)
        return True

    def dismiss_common_popups(self) -> None:
        """Close cookie/app/download popups if Bookme shows any during the run."""
        close_selectors = [
            "button[aria-label='close']",
            "button[aria-label='Close']",
            ".modal button.close",
            ".close",
            "[class*='close']",
        ]
        for css in close_selectors:
            for element in self.find_all(By.CSS_SELECTOR, css):
                try:
                    if element.is_displayed():
                        self.driver.execute_script("arguments[0].click();", element)
                except WebDriverException:
                    continue

    def log_step(self, message: str) -> None:
        print(f"[STEP] {message}")
        try:
            escaped = message.replace("\\", "\\\\").replace("'", "\\'")
            self.driver.execute_script(f"console.log('AUTOMATION: {escaped}')")
        except Exception:
            pass

    @staticmethod
    def xpath_literal(value: str) -> str:
        if "'" not in value:
            return f"'{value}'"
        if '"' not in value:
            return f'"{value}"'
        return "concat(" + ", \"'\", ".join(f"'{part}'" for part in value.split("'")) + ")"
