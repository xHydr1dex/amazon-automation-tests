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
