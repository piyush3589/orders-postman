"""Shared test data and small helpers."""
import requests

VALID_CARD = "4111 1111 1111 1111"
DECLINED_CARD = "4111 1111 1111 0000"   # ends in 0000: the app declines it
FUTURE_EXPIRY = "12/30"
PAST_EXPIRY = "01/20"


def valid_order(**changes):
    order = {"plan": "basic", "card_number": VALID_CARD, "expiry": FUTURE_EXPIRY, "seats": 2}
    order.update(changes)
    return order


def api_login(base_url, username="demo", password="demo123") -> requests.Session:
    """A requests session that is already logged in (the cookie is kept)."""
    session = requests.Session()
    response = session.post(f"{base_url}/api/login", json={"username": username, "password": password}, timeout=5)
    response.raise_for_status()
    return session
