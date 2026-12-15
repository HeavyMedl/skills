# Public fields of Product that callers read. vulture cannot see that.
from shop.catalog.api import Product

Product.name
Product.stock
