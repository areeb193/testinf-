from __future__ import annotations

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class HomePage(BasePage):
    """Homepage actions and assertions for Bookme.pk."""

    def open_home(self) -> None:
        self.open("/")

    def open_login(self) -> None:
        self.log_step("Open login modal from homepage")
        self.open_home()
        self.safe_click(By.XPATH, "//button[normalize-space()='Login'] | //a[normalize-space()='Login']")

    def open_service_tab(self, service_name: str) -> None:
        self.log_step(f"Open service tab: {service_name}")
        service_urls = {
            "flights": "/book-flights-online",
            "bus": "/buy-bus-tickets-online",
            "hotel": "/book-hotels-online",
            "movies": "/movie-tickets-online",
            "events": "/events",
            "car rental": "/rent-a-car",
        }
        key = service_name.strip().lower()
        target = service_urls.get(key)
        if target:
            self.open(target)
            return

        self.open_home()
        self.safe_click(
            By.XPATH,
            f"//button[normalize-space()={self.xpath_literal(service_name)}] | //a[normalize-space()={self.xpath_literal(service_name)}]",
        )

    def homepage_loaded(self) -> bool:
        return self.contains_any(["bookme", "online tickets", "flights", "bus", "hotel", "movies"])

    def main_services_visible(self) -> bool:
        return self.contains_all(["flights", "bus"]) and self.contains_any(["hotel", "movies", "events", "trains"])

    def footer_is_visible(self) -> bool:
        self.scroll_to_bottom()
        return self.contains_any([
            "frequently asked questions",
            "support",
            "privacy policy",
            "terms of service",
            "contact us",
        ])
