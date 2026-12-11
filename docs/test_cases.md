# Manual test cases: SubTrack

Run the app (`python -m app.server 8000`, then open http://127.0.0.1:8000, user `demo` / `demo123`).
Do this **by hand first**, before reading `tests/`. Fill the Result column for both builds:
`BUGGY=1 python -m app.server 8001` is the second build. A failed case becomes a bug report (`docs/bug_report_template.md`).

Techniques: **EP** = equivalence partitioning, **BVA** = boundary value analysis, **NEG** = negative, **E2E** = end-to-end.

| ID | Area | Scenario | Steps | Expected | Technique | Result (build A) | Result (build B) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TC-01 | Login | Valid login | Log in as demo / demo123 | Plans page opens | EP |  |  |
| TC-02 | Login | Wrong password | Log in as demo / wrong | Error "Invalid username or password", stay on login | NEG |  |  |
| TC-03 | Login | Empty fields | Click Log in with both fields empty | Error shown, no crash | NEG |  |  |
| TC-04 | Checkout | Seats = 0 | Basic plan, valid card, seats 0 | Error "Seats must be between 1 and 10" | BVA |  |  |
| TC-05 | Checkout | Seats = 1 | Same, seats 1 | Subscription active, amount 199.00 | BVA |  |  |
| TC-06 | Checkout | Seats = 10 | Same, seats 10 | Subscription active, amount 1990.00 | BVA |  |  |
| TC-07 | Checkout | Seats = 11 | Same, seats 11 | Error "Seats must be between 1 and 10" | BVA |  |  |
| TC-08 | Checkout | Seats not a number | Seats "abc" | Error "Seats must be a whole number" | EP |  |  |
| TC-09 | Checkout | Card too short | Card "1234" | Error "Card number must be 16 digits" | EP |  |  |
| TC-10 | Checkout | Expired card | Expiry 01/20 | Error "Card has expired" | EP |  |  |
| TC-11 | Checkout | Declined card | Card ending 0000 | Error "Payment declined"; **Account page shows no subscription** | NEG |  |  |
| TC-12 | Checkout | Promo SAVE10 | Pro, 1 seat, promo SAVE10 | Amount 449.10 | EP |  |  |
| TC-13 | Checkout | Invalid promo | Promo FREE100 | Error "Invalid promo code" | NEG |  |  |
| TC-14 | E2E | Full journey | Login, choose Pro, pay with valid card, open Account | Plan Pro, status active, amount matches what you paid | E2E |  |  |
| TC-15 | UI | Mobile layout | Resize browser to 375 px wide, open Plans | Plans stack vertically, buttons readable and clickable | UI |  |  |
| TC-16 | Session | Logout | Click Log out, press Back, open /account | Redirected to login | NEG |  |  |

Add 5 cases of your own (think: what would a user do that the author did not expect?).
