from utils.helpers import search_amazon, get_price_and_add_to_cart


def test_iphone_add_to_cart(page):
    search_amazon(page, "iPhone")
    price = get_price_and_add_to_cart(page)

    print(f"\n[TC1] iPhone price: {price}")
    assert price != "price not found", "Could not extract iPhone price from page"
