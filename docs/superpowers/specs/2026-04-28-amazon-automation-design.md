# Amazon Automation Tests — Design Spec
**Date:** 2026-04-28  
**Stack:** Python + Playwright + pytest

---

## What We're Building

Two automated tests against Amazon.com:
- **TC1:** Search "iPhone", pick the first result, add to cart, print price
- **TC2:** Search "Galaxy", pick the first result, add to cart, print price

Both run in parallel via `pytest -n 2`. A LambdaTest config is included with placeholder credentials so tests can be pointed at the LT cloud grid without code changes.

---

## Project Structure

```
amazon-automation-tests/
├── tests/
│   ├── conftest.py          # browser fixture (local or LT remote)
│   ├── test_iphone.py       # TC1
│   └── test_galaxy.py       # TC2
├── utils/
│   └── helpers.py           # shared search + add-to-cart logic
├── lambdatest_config.py     # LT remote browser config (placeholders)
├── pytest.ini               # -n 2, timeout, markers
├── requirements.txt
└── README.md
```

---

## Architecture

**conftest.py** — provides a `page` fixture using `playwright` + `pytest-playwright`. When `LT_USERNAME` env var is set, it switches to a remote CDP session pointing at LambdaTest. Otherwise runs local Chromium headless.

**helpers.py** — two shared functions:
- `search_for(page, query)` — types into Amazon search bar, hits enter, waits for results
- `add_first_result_to_cart(page)` — clicks the first product, extracts the price, clicks Add to Cart, returns the price string

**test_iphone.py / test_galaxy.py** — each test calls helpers, asserts cart confirmation appears, and `print()`s the price to console.

**lambdatest_config.py** — builds the CDP endpoint URL from env vars `LT_USERNAME` and `LT_ACCESS_KEY`. Capability flags set browser to Chrome, platform to Windows 10.

---

## Parallel Execution

`pytest.ini` sets `addopts = -n 2`. Each test file runs in its own worker process — no shared browser state. Works locally and on LambdaTest (each worker opens a separate LT session).

---

## Key Constraints

- Amazon blocks headless scrapers aggressively. Playwright's stealth defaults help, but we use `channel="chrome"` (system Chrome) locally to reduce bot detection.
- Price extraction: Amazon has multiple price selectors depending on product type. We try `.a-price-whole` first, fall back to `.a-offscreen` (the accessible price string).
- No login required — tests operate as a guest user. Cart actions work without an account.
- LambdaTest bonus: code is cloud-ready via env vars. Sign up at lambdatest.com, grab username + access key, set env vars, rerun with `LT=true pytest`.

---


## Out of Scope

- Login flows
- Checkout beyond "Add to Cart"
- Cross-browser matrix
- CI/CD pipeline
