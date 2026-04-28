from playwright.sync_api import Page


def search_amazon(page: Page, query: str) -> None:
    page.goto("https://www.amazon.in", wait_until="domcontentloaded")
    page.locator('[name="field-keywords"]').fill(query)
    page.keyboard.press("Enter")
    page.wait_for_load_state("domcontentloaded")


def get_price_and_add_to_cart(page: Page) -> str:
    # Amazon changed layout: no longer uses h2 a, now uses .s-title-instructions-style a
    # Collect product URLs up-front so we can navigate directly (more reliable in parallel runs)
    link_locator = page.locator('[data-component-type="s-search-result"] .s-title-instructions-style a')
    count = min(link_locator.count(), 6)

    product_hrefs = []
    for i in range(count):
        href = link_locator.nth(i).get_attribute("href")
        if href and "/dp/" in href:
            # Build absolute URL if needed
            if href.startswith("/"):
                href = "https://www.amazon.in" + href
            product_hrefs.append(href)

    if not product_hrefs:
        raise RuntimeError("No product links found on the search results page")

    last_error = None
    first_price = None
    for href in product_hrefs:
        try:
            page.goto(href, wait_until="domcontentloaded")
            price = _extract_price(page)
            if price != "price not found" and first_price is None:
                first_price = price
            result = _try_add_to_cart(page)
            if result:
                page.wait_for_load_state("domcontentloaded")
                # Amazon may redirect to sign-in after clicking Add to Cart — price is already captured
                if "signin" in page.url or "ap/signin" in page.url:
                    print("  (note: Amazon redirected to sign-in after Add to Cart click)")
                return price
        except Exception as e:
            last_error = e
            continue

    # If we got a price but couldn't add to cart (e.g. login wall), return the price with a note
    if first_price:
        print("  (note: could not add to cart — Amazon may require login for this product)")
        return first_price

    raise RuntimeError(
        f"No add-to-cart button found on any of the first {len(product_hrefs)} product pages. "
        f"Last error: {last_error}"
    )


def _try_add_to_cart(page: Page) -> bool:
    """Attempt to click add-to-cart. Returns True on success, False if not available."""
    # Out of stock or cannot-ship — skip immediately
    if page.locator("#outOfStockBuyBox_feature_div").count() > 0:
        return False

    # Standard add-to-cart button
    atc = page.locator("#add-to-cart-button")
    try:
        atc.wait_for(state="visible", timeout=5000)
        atc.click()
        return True
    except Exception:
        pass

    # "See all buying options" / alternate add-to-cart submit button
    buying_options = page.locator('[name="submit.addToCart"]')
    if buying_options.count() > 0 and buying_options.first.is_visible():
        buying_options.first.click()
        return True

    return False


def _extract_price(page: Page) -> str:
    try:
        whole = page.locator(".a-price-whole").first.inner_text(timeout=3000).strip().rstrip(".")
        fraction = page.locator(".a-price-fraction").first.inner_text(timeout=3000).strip()
        return f"${whole}.{fraction}"
    except Exception:
        pass

    try:
        return page.locator(".a-price .a-offscreen").first.inner_text(timeout=3000).strip()
    except Exception:
        return "price not found"
