import os
import sys
import pytest
from playwright.sync_api import sync_playwright

# fix Windows console encoding so ₹ and other Unicode prints correctly
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")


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
        try:
            yield pg
        finally:
            browser.close()
