from __future__ import annotations

import pytest

from pages.buses_page import BusesPage


@pytest.mark.business
def test_tc_08_search_bus_ticket_lahore_to_islamabad(driver, base_url):
    buses = BusesPage(driver, base_url)
    buses.search_lahore_to_islamabad()

    assert buses.contains_any(["lahore", "islamabad", "bus", "search", "schedule", "seat"])


@pytest.mark.business
def test_tc_09_verify_bus_availability_and_ticket_price(driver, base_url):
    buses = BusesPage(driver, base_url)
    buses.search_lahore_to_islamabad()

    assert buses.availability_context_is_visible()
    assert buses.ticket_price_is_visible()


@pytest.mark.business
def test_tc_10_select_bus_seat_and_verify_checkout_or_passenger_page(driver, base_url):
    buses = BusesPage(driver, base_url)
    buses.search_lahore_to_islamabad()

    assert buses.select_bus_and_open_seat_layout()
    buses.select_first_available_seat()
    assert buses.continue_to_checkout()
