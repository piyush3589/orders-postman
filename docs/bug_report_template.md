# Bug report template

One bug = one report. Someone who has never seen the app must be able to reproduce it from this text.

```
ID:            BUG-001
Title:         <what is wrong, in one line>
Build / env:   <which build, browser, date>
Severity:      Critical / High / Medium / Low   (why, in one line)
Steps to reproduce:
  1. ...
  2. ...
Expected result:  ...
Actual result:    ...
Evidence:      <screenshot name, response body, SQL output>
Notes:         <how often, workaround, related test>
Status:        New -> Assigned -> Fixed -> Retested -> Closed / Reopened
```

## Worked example

```
ID:            BUG-001
Title:         Declined payment still activates the subscription
Build / env:   BUGGY=1 build, Chromium, local
Severity:      High (user gets the service without paying)
Steps to reproduce:
  1. Log in as demo / demo123
  2. Choose Pro, pay with card 4111 1111 1111 0000, expiry 12/30, 1 seat
  3. See "Payment declined"
  4. Open Account
Expected result:  "No active subscription."
Actual result:    Plan Pro, status active, amount 499.00
Evidence:         SQL: SELECT status FROM subscriptions -> 'active'
Notes:            Automated: tests/test_db.py::test_declined_payment_does_not_activate_a_subscription
Status:           New
```

## Your bug reports

Write one report for every failed manual test case. Do not copy the example above.
