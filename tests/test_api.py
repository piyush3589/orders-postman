"""API tests: status codes, response body, validation (equivalence classes and boundary values)."""
import pytest
import requests

from tests.helpers import DECLINED_CARD, PAST_EXPIRY, api_login, valid_order


def test_checkout_returns_201_and_correct_amount(base_url):
    response = api_login(base_url).post(f"{base_url}/api/checkout", json=valid_order(seats=2), timeout=5)
    assert response.status_code == 201
    assert response.json() == {"plan": "basic", "seats": 2, "amount": 398.0, "status": "active"}


def test_promo_save10_takes_ten_percent_off(base_url):
    order = valid_order(plan="pro", seats=1, promo="SAVE10")
    response = api_login(base_url).post(f"{base_url}/api/checkout", json=order, timeout=5)
    assert response.status_code == 201
    assert response.json()["amount"] == pytest.approx(449.10)    # 499 - 10%


def test_checkout_without_login_returns_401(base_url):
    response = requests.post(f"{base_url}/api/checkout", json=valid_order(), timeout=5)
    assert response.status_code == 401


def test_missing_card_number_returns_400_with_message(base_url):
    order = valid_order()
    del order["card_number"]
    response = api_login(base_url).post(f"{base_url}/api/checkout", json=order, timeout=5)
    assert response.status_code == 400
    assert response.json()["error"] == "Card number must be 16 digits"


def test_declined_card_returns_402(base_url):
    response = api_login(base_url).post(
        f"{base_url}/api/checkout", json=valid_order(card_number=DECLINED_CARD), timeout=5)
    assert response.status_code == 402
    assert response.json()["error"] == "Payment declined"


# Boundary value analysis on seats (valid range is 1 to 10): test both sides of each edge.
@pytest.mark.parametrize("seats, expected_status", [
    (0, 400),
    (1, 201),
    (10, 201),
    pytest.param(11, 400, marks=pytest.mark.bug("B2")),
    ("abc", 400),
    ("", 400),
])
def test_seats_boundaries(base_url, seats, expected_status):
    response = api_login(base_url).post(f"{base_url}/api/checkout", json=valid_order(seats=seats), timeout=5)
    assert response.status_code == expected_status


@pytest.mark.bug("B3")
def test_expired_card_is_rejected(base_url):
    response = api_login(base_url).post(
        f"{base_url}/api/checkout", json=valid_order(expiry=PAST_EXPIRY), timeout=5)
    assert response.status_code == 400
    assert response.json()["error"] == "Card has expired"
