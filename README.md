# veefly-qa-lab

A small QA practice project: a **subscription web app** (login, plans, checkout, account, REST API, SQLite database) built only to be tested, plus a test suite that covers it from the browser, the API and the database.

Everything runs on my own machine. The app has a `BUGGY=1` mode with seeded bugs, so I can check that my tests really catch bugs.

## What this project shows

| QA skill | Where |
| --- | --- |
| Test cases: positive, negative, boundary values, equivalence classes | `docs/test_cases.md` (manual), `tests/test_api.py` (parametrized) |
| UI automation with Playwright and Python (pytest), Page Object Model | `tests/test_ui.py`, `tests/pages.py` |
| API testing: status codes, response body, error handling | `tests/test_api.py` |
| SQL: validate backend data against the UI and the API (joins, aggregates) | `tests/test_db.py` |
| Payment and subscription flow, including failure cases (declined card) | all three test files |
| Clear, reproducible bug reports | `docs/bug_report_template.md` |
| Checking that a test can actually find a bug | `BUGGY=1` build + strict xfail (below) |

## How the two builds work

`tests/conftest.py` starts the app twice, once correct and once with `BUGGY=1`, and runs every test against both.

| Test type | Correct build | Buggy build |
| --- | --- | --- |
| Normal test | passes | passes |
| Test marked `@pytest.mark.bug("B1")` | passes | **xfailed** (bug found) |

If a bug-marked test passes on the buggy build, it cannot see the bug, and strict xfail reports a failure.

## Run it

Python 3.10+.

```bash
git clone https://github.com/<your-username>/veefly-qa-lab.git
cd veefly-qa-lab
python -m venv .venv
source .venv/bin/activate         # Windows: .venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
pytest
```

Expected output: `39 passed, 6 skipped, 5 xfailed`. The 6 skips are my 3 unfinished stubs, run once per build (see Status).

To explore by hand: `python -m app.server 8000` (correct) or `BUGGY=1 python -m app.server 8001` (PowerShell: `$env:BUGGY="1"; python -m app.server 8001`). Login `demo` / `demo123`.

To watch the browser: `pytest tests/test_ui.py --headed --slowmo 500`.

## Project layout

```
app/server.py            the app under test (Flask + SQLite)
tests/conftest.py        starts both builds, resets data before each test, xfail rule
tests/pages.py           Page Object Model
tests/test_ui.py         browser tests
tests/test_api.py        API tests
tests/test_db.py         database checks
tests/test_your_tests.py my own tests (stubs until I write them)
docs/test_cases.md       manual test cases
docs/bug_report_template.md   bug report format and one worked example
```

## Status

- _(Delete any line you did not do.)_
- Ran the suite on: _(date, Python version)_. Result: _(paste the last line of pytest)_.
- Manual test cases executed on both builds: _(how many of 16, and 5 added by me)_.
- Bug reports I wrote from manual testing: _(number)_.
- My own automated tests (`tests/test_your_tests.py`): _(number written)_.

## Limits

- The app is small and fake. Real products have more states, browsers and data.
- Playwright tests run in Chromium only.
- No CI yet (GitHub Actions would be the next step).
- AI helped build the app and the first tests. Running the manual test cases, the bug reports and the tests in `test_your_tests.py` are my own work.
