from __future__ import annotations

import pytest

from pages.flights_page import FlightsPage


@pytest.mark.business
def test_tc_05_search_one_way_flight_lahore_to_karachi(driver, base_url):
    flights = FlightsPage(driver, base_url)
    flights.search_lahore_to_karachi()

    assert flights.contains_any(["lahore", "karachi", "flight", "search", "results", "available"])


@pytest.mark.business
def test_tc_06_verify_flight_availability_result_page(driver, base_url):
    flights = FlightsPage(driver, base_url)
    flights.search_lahore_to_karachi()

    assert flights.availability_context_is_visible()


@pytest.mark.business
def test_tc_07_verify_flight_ticket_price_is_visible(driver, base_url):
    flights = FlightsPage(driver, base_url)
    flights.search_lahore_to_karachi()

    assert flights.ticket_price_is_visible()
