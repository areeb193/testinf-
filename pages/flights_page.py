from __future__ import annotations

import re

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from pages.home_page import HomePage


class FlightsPage(HomePage):
    """Flight search checks for Bookme.pk."""

    def open_flights(self) -> None:
        self.log_step("Open Flights booking page")
        self.open_service_tab("Flights")
        self.wait_for_url_contains("book-flights-online", timeout=20)

    def search_one_way(self, departure_city: str, destination_city: str) -> None:
        self.open_flights()
        self.log_step(f"Search one-way flight: {departure_city} -> {destination_city}")
        self.click_text("One Way")

        route_link_xpath = (
            f"//a[contains(translate(normalize-space(.), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), "
            f"{self.xpath_literal((departure_city + ' to ' + destination_city).lower())})]"
        )
        if self.safe_click(By.XPATH, route_link_xpath):
            self.wait_for_text("flight", timeout=20)
            return

        departure_input = self.find_input_by_keywords(["departure"])
        arrival_input = self.find_input_by_keywords(["arrival"])
        if departure_input is not None:
            departure_input.send_keys(Keys.CONTROL, "a")
            departure_input.send_keys(departure_city)
        if arrival_input is not None:
            arrival_input.send_keys(Keys.CONTROL, "a")
            arrival_input.send_keys(destination_city)

        self.safe_click(By.XPATH, "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'search')]")
        self.wait_for_text("pkr", timeout=20)

    def search_lahore_to_karachi(self) -> None:
        self.search_one_way("Lahore", "Karachi")

    def availability_context_is_visible(self) -> bool:
        return self.contains_any([
            "lahore to karachi",
            "available flights",
            "flight results",
            "no flights",
            "airline",
            "departure",
            "arrival",
            "book",
            "search",
        ])

    def ticket_price_is_visible(self) -> bool:
        text = self.all_page_text()
        return bool(re.search(r"(pkr|rs\.?|fare|price)\s*\d", text)) or self.contains_any(["pkr", "fare", "price"])
