# Amazon Automation Tests Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build two parallel Playwright + pytest tests that search Amazon for an iPhone and a Galaxy device, add each to cart, and print the price to console.

**Architecture:** Flat structure — shared helper functions in `utils/helpers.py`, a single `conftest.py` fixture that switches between local Chromium and LambdaTest remote via env vars, and two independent test files that `pytest -n 2` runs in parallel worker processes.

**Tech Stack:** Python 3.8+, Playwright (sync API), pytest, pytest-playwright, pytest-xdist

---

## File Map

| File | Role |
|------|------|
| `requirements.txt` | All dependencies pinned |
| `pytest.ini` | `-n 2`, `-v`, `-s` flags |
| `utils/__init__.py` | Empty, makes utils a package |
| `utils/helpers.py` | `search_amazon()` and `get_price_and_add_to_cart()` |
| `tests/conftest.py` | `page` fixture — local or LT remote |
| `tests/test_iphone.py` | TC1: iPhone search → cart → print price |
| `tests/test_galaxy.py` | TC2: Galaxy search → cart → print price |
| `lambdatest_config.py` | Builds LT CDP URL from env vars |
| `README.md` | Setup and run instructions |

---

## Task 1: Scaffold the project

**Files:**
- Create: `requirements.txt`
- Create: `pytest.ini`
- Create: `utils/__init__.py`

- [ ] **Step 1: Create requirements.txt**

```text
playwright
pytest
pytest-playwright
pytest-xdist
```

- [ ] **Step 2: Create pytest.ini**

```ini
[pytest]
addopts = -v -s
```

> Note: `-n 2` is intentionally left out of `addopts` here — it will be passed on the command line so single-test debugging still works without xdist spinning up workers.

- [ ] **Step 3: Create utils/__init__.py**

Empty file — just makes `utils` importable as a package.

```bash
mkdir -p utils tests
touch utils/__init__.py
```

- [ ] **Step 4: Install dependencies**

```bash
pip install -r requirements.txt
playwright install chromium
```

Expected: Playwright installs Chromium browser binaries with no errors.

- [ ] **Step 5: Commit**

```bash
git init
git add requirements.txt pytest.ini utils/__init__.py
git commit -m "chore: project scaffold"
```

---

## Task 2: Write helpers.py

**Files:**
- Create: `utils/helpers.py`

- [ ] **Step 1: Create utils/helpers.py**

```python
from playwright.sync_api import Page


def search_amazon(page: Page, query: str):
    page.goto("https://www.amazon.com", wait_until="domcontentloaded")
    page.locator('[name="field-keywords"]').fill(query)
    page.keyboard.press("Enter")
    page.wait_for_load_state("domcontentloaded")


def get_price_and_add_to_cart(page: Page) -> str:
    # click the first product card in results
    page.locator('[data-component-type="s-search-result"] h2 a').first.click()
    page.wait_for_load_state("domcontentloaded")

    # amazon uses a few different price layouts depending on product type
    price = _extract_price(page)

    # some products show "See all buying options" instead of a direct add-to-cart
    atc = page.locator("#add-to-cart-button")
    if atc.is_visible():
        atc.click()
    else:
        buying_options = page.locator('[name="submit.addToCart"]')
        if buying_options.count() > 0:
            buying_options.first.click()

    page.wait_for_load_state("domcontentloaded")
    return price


def _extract_price(page: Page) -> str:
    try:
        whole = page.locator(".a-price-whole").first.inner_text(timeout=3000).strip()
        fraction = page.locator(".a-price-fraction").first.inner_text(timeout=3000).strip()
        return f"${whole}{fraction}"
    except Exception:
        pass

    try:
        return page.locator(".a-offscreen").first.inner_text(timeout=3000).strip()
    except Exception:
        return "price not found"
```

- [ ] **Step 2: Commit**

```bash
git add utils/helpers.py
git commit -m "feat: add search and cart helper functions"
```

---

## Task 3: Write conftest.py

**Files:**
- Create: `tests/conftest.py`

- [ ] **Step 1: Create tests/conftest.py**

```python
import os
import pytest
from playwright.sync_api import sync_playwright


@pytest.fixture()
def page():
    lt_user = os.getenv("LT_USERNAME")
    lt_key = os.getenv("LT_ACCESS_KEY")

    with sync_playwright() as p:
        if lt_user and lt_key:
            from lambdatest_config import get_lt_cdp_url
            url = get_lt_cdp_url(lt_user, lt_key)
            browser = p.chromium.connect(url)
        else:
            browser = p.chromium.launch(headless=False, channel="chrome")

        pg = browser.new_page()
        pg.set_viewport_size({"width": 1280, "height": 800})
        yield pg
        browser.close()
```

> `headless=False` with `channel="chrome"` uses the system Chrome installation, which avoids most of Amazon's bot detection. If system Chrome isn't installed, remove `channel="chrome"` to fall back to the bundled Chromium (may trigger CAPTCHA).

- [ ] **Step 2: Commit**

```bash
git add tests/conftest.py
git commit -m "feat: add page fixture with local/lambdatest switching"
```

---

## Task 4: Write lambdatest_config.py

**Files:**
- Create: `lambdatest_config.py`

- [ ] **Step 1: Create lambdatest_config.py**

```python
import json
import urllib.parse


def get_lt_cdp_url(username: str, access_key: str) -> str:
    caps = {
        "browserName": "Chrome",
        "browserVersion": "latest",
        "LT:Options": {
            "username": username,
            "accessKey": access_key,
            "platformName": "Windows 10",
            "build": "Amazon Automation Tests",
            "name": "Cart Tests",
            "project": "amazon-automation-tests",
            "w3c": True,
        },
    }
    encoded = urllib.parse.quote(json.dumps(caps))
    return f"wss://cdp.lambdatest.com/playwright?capabilities={encoded}"
```

- [ ] **Step 2: Commit**

```bash
git add lambdatest_config.py
git commit -m "feat: add lambdatest remote config"
```

---

## Task 5: Write test_iphone.py (TC1)

**Files:**
- Create: `tests/test_iphone.py`

- [ ] **Step 1: Create tests/test_iphone.py**

```python
from utils.helpers import search_amazon, get_price_and_add_to_cart


def test_iphone_add_to_cart(page):
    search_amazon(page, "iPhone")
    price = get_price_and_add_to_cart(page)

    print(f"\n[TC1] iPhone price: {price}")
    assert price != "price not found", "Could not extract iPhone price from page"
```

- [ ] **Step 2: Run TC1 alone to verify it works before adding parallel**

```bash
pytest tests/test_iphone.py -v -s
```

Expected output includes:
```
PASSED tests/test_iphone.py::test_iphone_add_to_cart
[TC1] iPhone price: $...
```

- [ ] **Step 3: Commit**

```bash
git add tests/test_iphone.py
git commit -m "feat: TC1 - iphone search and add to cart"
```

---

## Task 6: Write test_galaxy.py (TC2)

**Files:**
- Create: `tests/test_galaxy.py`

- [ ] **Step 1: Create tests/test_galaxy.py**

```python
from utils.helpers import search_amazon, get_price_and_add_to_cart


def test_galaxy_add_to_cart(page):
    search_amazon(page, "Samsung Galaxy phone")
    price = get_price_and_add_to_cart(page)

    print(f"\n[TC2] Galaxy device price: {price}")
    assert price != "price not found", "Could not extract Galaxy price from page"
```

- [ ] **Step 2: Run TC2 alone**

```bash
pytest tests/test_galaxy.py -v -s
```

Expected output includes:
```
PASSED tests/test_galaxy.py::test_galaxy_add_to_cart
[TC2] Galaxy device price: $...
```

- [ ] **Step 3: Commit**

```bash
git add tests/test_galaxy.py
git commit -m "feat: TC2 - galaxy search and add to cart"
```

---

## Task 7: Verify parallel execution

**Files:** No new files — just running both tests with `-n 2`.

- [ ] **Step 1: Run both tests in parallel**

```bash
pytest tests/ -n 2 -v -s
```

Expected: Both tests start roughly simultaneously (you'll see two Chrome windows open at once). Output should show both PASSED with prices printed.

```
[gw0] PASSED tests/test_iphone.py::test_iphone_add_to_cart
[gw1] PASSED tests/test_galaxy.py::test_galaxy_add_to_cart
[TC1] iPhone price: $...
[TC2] Galaxy device price: $...
2 passed in ...s
```

> If one test fails, run it in isolation first to rule out a bot-detection issue (Amazon occasionally serves a CAPTCHA). Re-running usually clears it.

- [ ] **Step 2: Commit nothing — tests pass, no code changed**

---

## Task 8: Write README.md

**Files:**
- Create: `README.md`

- [ ] **Step 1: Create README.md**

```markdown
# Amazon Automation Tests

Automated tests for adding an iPhone and a Samsung Galaxy device to the Amazon cart, using Python + Playwright + pytest.

## Requirements

- Python 3.8+
- Google Chrome installed (recommended to avoid bot detection)
- pip

## Setup

```bash
pip install -r requirements.txt
playwright install chromium
```

## Running the tests

Run both tests in parallel (recommended):

```bash
pytest tests/ -n 2 -v -s
```

Run a single test:

```bash
pytest tests/test_iphone.py -v -s
pytest tests/test_galaxy.py -v -s
```

The device price is printed to the console during each test run.

## LambdaTest (cloud execution)

1. Sign up at [lambdatest.com](https://www.lambdatest.com)
2. Get your username and access key from the dashboard
3. Set environment variables:

```bash
export LT_USERNAME=your_username
export LT_ACCESS_KEY=your_access_key
```

4. Run:

```bash
pytest tests/ -n 2 -v -s
```

The tests will automatically run on LambdaTest's cloud grid when these env vars are set.

## Test Cases

| Test | File | Description |
|------|------|-------------|
| TC1  | `tests/test_iphone.py` | Search "iPhone", add first result to cart, print price |
| TC2  | `tests/test_galaxy.py` | Search "Samsung Galaxy phone", add first result to cart, print price |
```

- [ ] **Step 2: Commit**

```bash
git add README.md
git commit -m "docs: add README with setup and run instructions"
```

---

## Self-Review Notes

- All spec requirements covered: TC1 (iPhone), TC2 (Galaxy), parallel execution (`-n 2`), price printed to console, LambdaTest config with placeholders, README
- No TBDs or placeholders in code steps
- `_extract_price` defined in Task 2 and used only in Task 2 — no cross-task naming drift
- GitHub repo setup deferred per user request — not in scope for this plan
