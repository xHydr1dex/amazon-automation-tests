# Amazon Automation Tests

Automated tests that search Amazon.in for an iPhone and a Samsung Galaxy device, add each to cart, and print the price to the console. Tests run in parallel.

**Stack:** Python + Playwright + pytest

---

## Requirements

- Python 3.8+
- Google Chrome installed (reduces bot detection compared to headless Chromium)
- pip

---

## Setup

```bash
pip install -r requirements.txt
playwright install chromium
```

---

## Running the tests

**Both tests in parallel (recommended):**

```bash
python -m pytest tests/ -n 2 -v -s
```

**Single test:**

```bash
python -m pytest tests/test_iphone.py -v -s
python -m pytest tests/test_galaxy.py -v -s
```

The device price is printed to the console during each run, e.g.:

```
[TC1] iPhone price: ₹89,900.00
[TC2] Galaxy device price: ₹13,999.00
```

> If your terminal doesn't display ₹ correctly, run with `PYTHONIOENCODING=utf-8` set.

---

## Test Cases

| Test | File | What it does |
|------|------|--------------|
| TC1 | `tests/test_iphone.py` | Searches "iPhone", finds first available result, attempts Add to Cart, prints price |
| TC2 | `tests/test_galaxy.py` | Searches "Samsung Galaxy phone", finds first available result, attempts Add to Cart, prints price |

Both tests iterate through search results and skip unavailable products automatically.

---

## LambdaTest (cloud execution)

1. Sign up at [lambdatest.com](https://www.lambdatest.com)
2. Copy your **Username** and **Access Key** from the dashboard
3. Set environment variables:

```bash
# Windows
set LT_USERNAME=your_username
set LT_ACCESS_KEY=your_access_key

# Mac/Linux
export LT_USERNAME=your_username
export LT_ACCESS_KEY=your_access_key
```

4. Run the tests — they will automatically use LambdaTest's cloud grid:

```bash
python -m pytest tests/ -n 2 -v -s
```

---

## Notes

- Tests run against **amazon.in** (India)
- Chrome (`channel="chrome"`) is used locally to reduce bot detection; Playwright's bundled Chromium is the fallback
- Add to Cart may redirect to a sign-in page — the price is still captured and the test passes
