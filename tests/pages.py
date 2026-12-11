"""Page Object Model: one class per page, so tests read like user stories
and a changed locator is fixed in one place."""
from playwright.sync_api import Page


class LoginPage:
    def __init__(self, page: Page, base_url: str):
        self.page, self.base_url = page, base_url

    def open(self):
        self.page.goto(f"{self.base_url}/login")

    def login(self, username: str, password: str):
        self.page.fill("#username", username)
        self.page.fill("#password", password)
        self.page.click("#login-btn")

    @property
    def error(self):
        return self.page.locator("#error")


class PlansPage:
    def __init__(self, page: Page):
        self.page = page

    def choose(self, plan: str):
        self.page.click(f".plan[data-plan='{plan}'] a.choose")


class CheckoutPage:
    def __init__(self, page: Page):
        self.page = page

    def pay(self, card: str, expiry: str, seats, promo: str = ""):
        self.page.fill("#card", card)
        self.page.fill("#expiry", expiry)
        self.page.fill("#seats", str(seats))
        self.page.fill("#promo", promo)
        self.page.click("#pay-btn")

    @property
    def error(self):
        return self.page.locator("#error")


class AccountPage:
    def __init__(self, page: Page):
        self.page = page

    plan = property(lambda self: self.page.locator("#sub-plan"))
    seats = property(lambda self: self.page.locator("#sub-seats"))
    status = property(lambda self: self.page.locator("#sub-status"))
    amount = property(lambda self: self.page.locator("#sub-amount"))
    no_subscription = property(lambda self: self.page.locator("#no-sub"))
    notice = property(lambda self: self.page.locator("#notice"))
