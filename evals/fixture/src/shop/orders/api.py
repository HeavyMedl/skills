from shop.catalog.api import get_products


# @behavior ORD-01 ORD-02
def price_cart(cart):
    """cart maps SKU to quantity."""
    products = get_products(list(cart))
    return sum(products[sku].price_cents * count for sku, count in cart.items())
