"""UI tests (Playwright + Page Object Model). Worked examples: read these, then write your own."""
import pytest
from playwright.sync_api import Page, expect

from tests.helpers import DECLINED_CARD, FUTURE_EXPIRY, VALID_CARD
from tests.pages import AccountPage, CheckoutPage, LoginPage, PlansPage


def log_in(page: Page, base_url: str, username="demo", password="demo123"):
    login = LoginPage(page, base_url)
    login.open()
    login.login(username, password)


def test_login_with_valid_credentials_shows_plans(page: Page, base_url):
    log_in(page, base_url)
    expect(page).to_have_url(f"{base_url}/plans")
    expect(page.get_by_role("heading", name="Choose a plan")).to_be_visible()


def test_login_with_wrong_password_shows_error(page: Page, base_url):
    log_in(page, base_url, password="wrong-password")
    expect(LoginPage(page, base_url).error).to_have_text("Invalid username or password")


def test_checkout_happy_path_activates_subscription(page: Page, base_url):
    log_in(page, base_url)
    PlansPage(page).choose("basic")
    CheckoutPage(page).pay(VALID_CARD, FUTURE_EXPIRY, seats=2)

    account = AccountPage(page)
    expect(account.notice).to_have_text("Subscription active.")
    expect(account.plan).to_have_text("Basic")
    expect(account.seats).to_have_text("2")
    expect(account.status).to_have_text("active")
    expect(account.amount).to_have_text("398.00")      # 2 seats x 199


def test_declined_card_shows_error_message(page: Page, base_url):
    log_in(page, base_url)
    PlansPage(page).choose("pro")
    CheckoutPage(page).pay(DECLINED_CARD, FUTURE_EXPIRY, seats=1)
    expect(CheckoutPage(page).error).to_have_text("Payment declined")


@pytest.mark.bug("B1")
def test_declined_card_leaves_account_without_subscription(page: Page, base_url):
    log_in(page, base_url)
    PlansPage(page).choose("pro")
    CheckoutPage(page).pay(DECLINED_CARD, FUTURE_EXPIRY, seats=1)

    page.goto(f"{base_url}/account")
    expect(AccountPage(page).no_subscription).to_be_visible()


@pytest.mark.bug("B2")
def test_eleven_seats_are_rejected_in_the_checkout_form(page: Page, base_url):
    log_in(page, base_url)
    PlansPage(page).choose("basic")
    CheckoutPage(page).pay(VALID_CARD, FUTURE_EXPIRY, seats=11)
    expect(CheckoutPage(page).error).to_have_text("Seats must be between 1 and 10")
