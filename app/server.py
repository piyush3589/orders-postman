"""SubTrack: a tiny subscription app that exists only to be tested.

Run:      python -m app.server 8000
Buggy:    BUGGY=1 python -m app.server 8000      (seeded bugs, for practice)
Demo user: demo / demo123      Second user: other / other123
Local use only. Not production code.
"""
import os
import sqlite3
import sys
from datetime import date

from flask import Flask, jsonify, redirect, render_template_string, request, session

PLANS = {"basic": ("Basic", 199), "pro": ("Pro", 499)}  # price per seat per month
PROMOS = {"SAVE10": 10}                                  # percent off
MAX_SEATS = 10
BUGGY = os.environ.get("BUGGY") == "1"
TESTING = os.environ.get("TESTING") == "1"
DB_PATH = os.environ.get("DB_PATH", "subtrack.db")

app = Flask(__name__)
app.secret_key = "dev-only-not-a-real-secret"


# ---------- database ----------
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as c:
        c.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT);
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY, user_id INTEGER, plan TEXT, seats INTEGER,
                amount REAL, status TEXT);
            CREATE TABLE IF NOT EXISTS subscriptions (
                id INTEGER PRIMARY KEY, user_id INTEGER, plan TEXT, seats INTEGER,
                amount REAL, status TEXT);
            """
        )
        for name, pw in (("demo", "demo123"), ("other", "other123")):
            c.execute("INSERT OR IGNORE INTO users (username, password) VALUES (?, ?)", (name, pw))


# ---------- business rules ----------
def validate(plan, card, expiry, seats, promo):
    """Return an error message, or None when the input is valid."""
    if plan not in PLANS:
        return "Unknown plan"

    digits = card.replace(" ", "")
    if not (digits.isdigit() and len(digits) == 16):
        return "Card number must be 16 digits"

    try:
        month_text, year_text = expiry.split("/")
        month, year = int(month_text), 2000 + int(year_text)
    except ValueError:
        return "Expiry must be MM/YY"
    if not 1 <= month <= 12:
        return "Expiry must be MM/YY"
    today = date.today()
    expired = (year, month) < (today.year, today.month)
    if expired and not BUGGY:  # BUG B3 (buggy build): expired cards are accepted
        return "Card has expired"

    try:
        n = int(str(seats).strip())
    except ValueError:
        return "Seats must be a whole number"
    limit = MAX_SEATS + 1 if BUGGY else MAX_SEATS  # BUG B2 (buggy build): off by one
    if not 1 <= n <= limit:
        return "Seats must be between 1 and 10"

    if promo and promo.strip().upper() not in PROMOS:
        return "Invalid promo code"
    return None


def checkout(user_id, data):
    """Shared by the web form and the API. Returns (http_status, payload)."""
    plan = str(data.get("plan") or "").strip()
    card = str(data.get("card_number") or "").strip()
    expiry = str(data.get("expiry") or "").strip()
    seats = data.get("seats")
    promo = str(data.get("promo") or "").strip()

    error = validate(plan, card, expiry, "" if seats is None else seats, promo)
    if error:
        return 400, {"error": error}

    n = int(str(seats).strip())
    price = PLANS[plan][1]
    percent_off = PROMOS.get(promo.upper(), 0)
    amount = round(price * n * (100 - percent_off) / 100, 2)

    declined = card.replace(" ", "").endswith("0000")
    with db() as c:
        c.execute(
            "INSERT INTO payments (user_id, plan, seats, amount, status) VALUES (?,?,?,?,?)",
            (user_id, plan, n, amount, "failed" if declined else "success"),
        )
        activate = (not declined) or BUGGY  # BUG B1 (buggy build): declined payment still activates
        if activate:
            c.execute("UPDATE subscriptions SET status='replaced' WHERE user_id=? AND status='active'", (user_id,))
            c.execute(
                "INSERT INTO subscriptions (user_id, plan, seats, amount, status) VALUES (?,?,?,?,'active')",
                (user_id, plan, n, amount),
            )
    if declined:
        return 402, {"error": "Payment declined"}
    return 201, {"plan": plan, "seats": n, "amount": amount, "status": "active"}


def current_subscription(user_id):
    with db() as c:
        return c.execute(
            "SELECT * FROM subscriptions WHERE user_id=? AND status='active' ORDER BY id DESC LIMIT 1",
            (user_id,),
        ).fetchone()


def check_login(username, password):
    with db() as c:
        row = c.execute("SELECT id FROM users WHERE username=? AND password=?", (username, password)).fetchone()
    return row["id"] if row else None


# ---------- pages ----------
LAYOUT = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SubTrack</title>
<style>
body{font-family:system-ui,sans-serif;max-width:640px;margin:0 auto;padding:16px}
nav{display:flex;gap:16px;margin-bottom:16px}
.plans{display:flex;gap:12px}.plan{flex:1;border:1px solid #ccc;border-radius:8px;padding:12px}
@media (max-width:600px){.plans{flex-direction:column}}
label{display:block;margin:10px 0 2px}input{width:100%;padding:8px;box-sizing:border-box}
button,a.btn{display:inline-block;margin-top:12px;padding:10px 14px;border:0;border-radius:6px;
background:#2750d9;color:#fff;text-decoration:none;cursor:pointer;font-size:16px}
.error{color:#b00020}.notice{color:#0a7a2f}
</style></head><body>
<nav>{% if user %}<a href="/plans">Plans</a><a href="/account">Account</a><a href="/logout">Log out</a>{% endif %}</nav>
{{BODY}}
</body></html>"""

LOGIN = """<h1>Log in</h1>
{% if error %}<p id="error" class="error">{{ error }}</p>{% endif %}
<form method="post" action="/login">
<label for="username">Username</label><input id="username" name="username">
<label for="password">Password</label><input id="password" name="password" type="password">
<button id="login-btn" type="submit">Log in</button></form>"""

PLANS_PAGE = """<h1>Choose a plan</h1><div class="plans">
{% for key, plan in plans.items() %}
<div class="plan" data-plan="{{ key }}"><h2>{{ plan[0] }}</h2>
<p>INR {{ plan[1] }} per seat per month</p>
<a class="btn choose" href="/checkout?plan={{ key }}">Choose {{ plan[0] }}</a></div>
{% endfor %}</div>"""

CHECKOUT = """<h1>Checkout: {{ plan_name }}</h1>
{% if error %}<p id="error" class="error">{{ error }}</p>{% endif %}
<form method="post" action="/checkout">
<input type="hidden" name="plan" value="{{ plan }}">
<label for="card">Card number</label><input id="card" name="card_number" value="{{ f.card_number }}">
<label for="expiry">Expiry (MM/YY)</label><input id="expiry" name="expiry" value="{{ f.expiry }}">
<label for="seats">Seats (1 to 10)</label><input id="seats" name="seats" value="{{ f.seats }}">
<label for="promo">Promo code (optional)</label><input id="promo" name="promo" value="{{ f.promo }}">
<button id="pay-btn" type="submit">Pay</button></form>"""

ACCOUNT = """<h1>Your subscription</h1>
{% if notice %}<p id="notice" class="notice">{{ notice }}</p>{% endif %}
{% if sub %}<dl>
<dt>Plan</dt><dd id="sub-plan">{{ plan_name }}</dd>
<dt>Seats</dt><dd id="sub-seats">{{ sub['seats'] }}</dd>
<dt>Status</dt><dd id="sub-status">{{ sub['status'] }}</dd>
<dt>Amount paid (INR)</dt><dd id="sub-amount">{{ '%.2f' % sub['amount'] }}</dd></dl>
{% else %}<p id="no-sub">No active subscription.</p>{% endif %}"""


def page(body, status=200, **ctx):
    html = render_template_string(LAYOUT.replace("{{BODY}}", body), user=session.get("user_id"), **ctx)
    return html, status


@app.get("/")
def index():
    return redirect("/plans" if session.get("user_id") else "/login")


@app.get("/health")
def health():
    return {"ok": True}


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user_id = check_login(request.form.get("username", ""), request.form.get("password", ""))
        if user_id:
            session["user_id"] = user_id
            return redirect("/plans")
        return page(LOGIN, 401, error="Invalid username or password")
    return page(LOGIN)


@app.get("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.get("/plans")
def plans():
    if not session.get("user_id"):
        return redirect("/login")
    return page(PLANS_PAGE, plans=PLANS)


@app.route("/checkout", methods=["GET", "POST"])
def checkout_page():
    if not session.get("user_id"):
        return redirect("/login")
    form = request.form if request.method == "POST" else request.args
    plan = form.get("plan", "basic")
    fields = {k: form.get(k, "") if request.method == "POST" else "" for k in ("card_number", "expiry", "seats", "promo")}
    if request.method == "POST":
        status, result = checkout(session["user_id"], dict(request.form))
        if status == 201:
            return redirect("/account?paid=1")
        return page(CHECKOUT, status, plan=plan, plan_name=PLANS.get(plan, ("?",))[0], f=fields, error=result["error"])
    return page(CHECKOUT, plan=plan, plan_name=PLANS.get(plan, ("?",))[0], f=fields)


@app.get("/account")
def account():
    if not session.get("user_id"):
        return redirect("/login")
    sub = current_subscription(session["user_id"])
    notice = "Subscription active." if request.args.get("paid") else ""
    return page(ACCOUNT, sub=sub, notice=notice, plan_name=PLANS[sub["plan"]][0] if sub else "")


# ---------- API ----------
@app.post("/api/login")
def api_login():
    data = request.get_json(silent=True) or {}
    user_id = check_login(data.get("username", ""), data.get("password", ""))
    if not user_id:
        return jsonify(error="Invalid username or password"), 401
    session["user_id"] = user_id
    return jsonify(ok=True)


@app.post("/api/checkout")
def api_checkout():
    if not session.get("user_id"):
        return jsonify(error="Not logged in"), 401
    status, payload = checkout(session["user_id"], request.get_json(silent=True) or {})
    return jsonify(payload), status


@app.get("/api/subscription")
def api_subscription():
    if not session.get("user_id"):
        return jsonify(error="Not logged in"), 401
    sub = current_subscription(session["user_id"])
    if not sub:
        return jsonify(error="No active subscription"), 404
    return jsonify(plan=sub["plan"], seats=sub["seats"], amount=sub["amount"], status=sub["status"])


if TESTING:
    @app.post("/_reset")
    def reset():
        with db() as c:
            c.execute("DELETE FROM payments")
            c.execute("DELETE FROM subscriptions")
        return {"ok": True}


if __name__ == "__main__":
    init_db()
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    app.run(host="127.0.0.1", port=port, debug=False)
