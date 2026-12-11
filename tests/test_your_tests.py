"""YOUR TESTS. You write these, not me. They are the part you must be able to explain.

Rules:
1. Remove the @pytest.mark.skip line and fill the body.
2. Try it by hand in the browser first (python -m app.server 8000, open http://127.0.0.1:8000).
3. A test that detects a bug gets @pytest.mark.bug("Bx"). Other tests must pass on BOTH builds.
4. Copy the style of test_ui.py / test_api.py / test_db.py.
"""
import pytest


@pytest.mark.skip(reason="TODO (you): invalid promo code shows an error in the checkout form")
def test_invalid_promo_code_shows_error_in_checkout_form(page, base_url):
    # Hint: log in, choose a plan, pay with promo "FREE100", read CheckoutPage(page).error.
    # What exact message does the page show? Look at it by hand first.
    ...


@pytest.mark.skip(reason="TODO (you): the plans page works on a phone-sized screen")
def test_plans_are_usable_on_a_mobile_viewport(page, base_url):
    # Hint: page.set_viewport_size({"width": 375, "height": 667}) before you open the page.
    # Check both plans are visible and the 'Choose' buttons are clickable (no horizontal scroll needed).
    ...


@pytest.mark.skip(reason="TODO (you): SQL aggregate matches what the API returned")
def test_revenue_per_plan_in_database_matches_what_was_charged(base_url, sql):
    # Hint: buy 1 basic (seats 2) and 1 pro (seats 1) through the API, then
    # SELECT plan, SUM(amount) FROM payments WHERE status='success' GROUP BY plan
    # and compare with the amounts the API returned. Use the helpers in tests/helpers.py.
    ...
