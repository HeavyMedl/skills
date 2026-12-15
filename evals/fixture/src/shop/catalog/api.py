from dataclasses import dataclass

from shop.catalog import _store


class UnknownSku(Exception):
    pass


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    price_cents: int
    stock: int


# @behavior CAT-01 CAT-02
def get_products(skus):
    rows = _store.read_many(set(skus))
    for sku in skus:
        if sku not in rows:
            raise UnknownSku(sku)
    return {sku: Product(sku, *row) for sku, row in rows.items()}
