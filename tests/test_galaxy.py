from utils.helpers import search_amazon, get_price_and_add_to_cart


def test_galaxy_add_to_cart(page):
    search_amazon(page, "Samsung Galaxy phone")
    price = get_price_and_add_to_cart(page)

    print(f"\n[TC2] Galaxy device price: {price}")
    assert price != "price not found", "Could not extract Galaxy price from page"
