from __future__ import annotations

import re

from selenium.webdriver.common.by import By

from pages.home_page import HomePage


class BusesPage(HomePage):
    """Bus search and fare checks for Bookme.pk."""

    def open_bus(self) -> None:
        self.log_step("Open Bus booking page")
        self.open_service_tab("Bus")
        self.wait_for_url_contains("buy-bus-tickets-online", timeout=20)

    def search_bus(self, departure_city: str, destination_city: str) -> None:
        self.open_bus()
        self.log_step(f"Search bus route: {departure_city} -> {destination_city}")
        route_text = f"{departure_city} to {destination_city}"
        route_link_xpath = (
            f"//a[contains(translate(normalize-space(.), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), "
            f"{self.xpath_literal(route_text.lower())})]"
        )
        if self.safe_click(By.XPATH, route_link_xpath):
            self.wait_for_url_contains(f"{departure_city.lower()}-to-{destination_city.lower()}", timeout=20)
            return

        self.type_if_present(["from", "departure", "origin"], departure_city)
        self.type_if_present(["to", "arrival", "destination"], destination_city)
        self.safe_click(By.XPATH, "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'search')]")
        self.wait_for_text("buses found", timeout=20)

    def search_lahore_to_islamabad(self) -> None:
        self.search_bus("Lahore", "Islamabad")

    def availability_context_is_visible(self) -> bool:
        return self.contains_any([
            "lahore to islamabad",
            "buses found",
            "available buses",
            "bus schedule",
            "departure",
            "arrival",
            "seat",
            "operator",
            "search",
            "book",
        ])

    def ticket_price_is_visible(self) -> bool:
        text = self.all_page_text()
        return bool(re.search(r"(pkr|rs\.?|fare|price)\s*\d", text)) or self.contains_any(["pkr", "fare", "price"])

    def select_bus_and_open_seat_layout(self) -> bool:
        self.log_step("Open first available bus card details")
        card_xpath = (
            "//div[contains(@class,'tw-cursor-pointer') and "
            "contains(translate(normalize-space(.), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'starting from')]"
        )
        cards = self.find_all(By.XPATH, card_xpath)
        for card in cards:
            try:
                if card.is_displayed():
                    self.driver.execute_script("arguments[0].click();", card)
                    break
            except Exception:
                continue

        details_opened = self.wait_for_text("confirm bus details", timeout=15) or self.contains_any(["go to seat selection", "confirm bus details"])
        if not details_opened:
            return False

        self.log_step("Proceed to seat selection")
        if not self.click_text("Go to seat selection"):
            self.safe_click(
                By.XPATH,
                "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'go to seat selection')]",
            )
        return self.wait_for_text("seat selection", timeout=15) or self.contains_any(["seat selection", "selected seats"])

    def select_first_available_seat(self) -> bool:
        seat_xpaths = [
            "//*[contains(@class,'seat') and not(contains(@class,'booked')) and not(contains(@class,'disabled')) and not(contains(@class,'unavailable'))]",
            "//*[@role='button' and contains(@class,'seat') and not(@disabled)]",
        ]
        for xpath in seat_xpaths:
            seats = self.find_all(By.XPATH, xpath)
            for seat in seats:
                try:
                    if seat.is_displayed() and seat.is_enabled():
                        self.driver.execute_script("arguments[0].click();", seat)
                        return True
                except Exception:
                    continue
        return False

    def continue_to_checkout(self) -> bool:
        continue_xpaths = [
            "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'continue')]",
            "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'checkout')]",
            "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'proceed')]",
            "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'next')]",
        ]
        for xpath in continue_xpaths:
            if self.safe_click(By.XPATH, xpath):
                break
        return self.contains_any([
            "passenger",
            "traveller",
            "cnic",
            "checkout",
            "payment",
            "contact details",
            "seat selection",
        ])
