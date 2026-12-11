"""Backend data checks: does the database agree with what the user sees and what the API says?"""
import pytest
from playwright.sync_api import Page, expect

from tests.helpers import DECLINED_CARD, FUTURE_EXPIRY, VALID_CARD, api_login, valid_order
from tests.pages import AccountPage, CheckoutPage, LoginPage, PlansPage


def test_amount_on_account_page_matches_database(page: Page, base_url, sql):
    login = LoginPage(page, base_url)
    login.open()
    login.login("demo", "demo123")
    PlansPage(page).choose("pro")
    CheckoutPage(page).pay(VALID_CARD, FUTURE_EXPIRY, seats=3, promo="SAVE10")

    shown = float(AccountPage(page).amount.inner_text())
    rows = sql("SELECT amount FROM payments WHERE status='success'")
    assert len(rows) == 1
    assert shown == rows[0][0] == 1347.30             # 3 x 499, minus 10%


def test_payment_belongs_to_the_logged_in_user(base_url, sql):
    api_login(base_url, "other", "other123").post(f"{base_url}/api/checkout", json=valid_order(), timeout=5)
    rows = sql("""SELECT u.username, p.status FROM payments p
                  JOIN users u ON u.id = p.user_id""")
    assert rows == [("other", "success")]


def test_declined_payment_is_recorded_as_failed(base_url, sql):
    api_login(base_url).post(f"{base_url}/api/checkout", json=valid_order(card_number=DECLINED_CARD), timeout=5)
    assert sql("SELECT status FROM payments") == [("failed",)]


@pytest.mark.bug("B1")
def test_declined_payment_does_not_activate_a_subscription(base_url, sql):
    api_login(base_url).post(f"{base_url}/api/checkout", json=valid_order(card_number=DECLINED_CARD), timeout=5)
    active = sql("SELECT COUNT(*) FROM subscriptions WHERE status='active'")[0][0]
    assert active == 0
