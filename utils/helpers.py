import re
from playwright.sync_api import Page


def search_amazon(page: Page, query: str) -> None:
    page.goto("https://www.amazon.in", wait_until="domcontentloaded")
    page.locator('[name="field-keywords"]').fill(query)
    page.keyboard.press("Enter")
    # wait for at least one search result card to appear
    page.wait_for_selector('[data-component-type="s-search-result"]', timeout=15000)


def get_price_and_add_to_cart(page: Page) -> str:
    # collect unique ASINs from the search results page (up to 10)
    asins = page.evaluate("""
        () => {
            const seen = new Set();
            const result = [];
            for (const link of document.querySelectorAll('a[href*="/dp/"]')) {
                const m = link.href.match(/\/dp\/([A-Z0-9]{10})/);
                if (m && !seen.has(m[1])) {
                    seen.add(m[1]);
                    result.push(m[1]);
                    if (result.length >= 10) break;
                }
            }
            return result;
        }
    """)

    if not asins:
        raise RuntimeError("No products found in search results")

    for asin in asins:
        # use clean base URL — avoids th=1 variant params that force out-of-stock items
        url = f"https://www.amazon.in/dp/{asin}"
        try:
            page.goto(url, wait_until="domcontentloaded")
            try:
                page.wait_for_selector(".a-price, #add-to-cart-button", timeout=5000)
            except Exception:
                pass

            price = _extract_price(page)
            if price == "price not found":
                continue  # product is unavailable or has no listed price — try next

            # try add to cart
            atc = page.locator("#add-to-cart-button")
            try:
                atc.wait_for(state="visible", timeout=4000)
                atc.click()
                page.wait_for_load_state("domcontentloaded")
                if "signin" in page.url or "ap/signin" in page.url:
                    print("  (note: Add to Cart redirected to sign-in)")
            except Exception:
                print("  (note: Add to Cart not available — product may require login)")

            return price
        except Exception:
            continue

    raise RuntimeError("Could not find an available product with a price in search results")



def _extract_price(page: Page) -> str:
    try:
        whole = page.locator(".a-price-whole").first.inner_text(timeout=3000).strip().rstrip(".")
        fraction = page.locator(".a-price-fraction").first.inner_text(timeout=3000).strip()
        return f"₹{whole}.{fraction}"
    except Exception:
        pass

    try:
        return page.locator(".a-price .a-offscreen").first.inner_text(timeout=3000).strip()
    except Exception:
        return "price not found"
