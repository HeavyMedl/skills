import unittest

from shop.catalog import _store, api


class CatalogTest(unittest.TestCase):
    def setUp(self):
        _store.ROWS = {"tent": ("Trail Tent", 19900, 4)}

    def test_cat_01_returns_the_product(self):
        self.assertEqual(
            api.get_products(["tent"])["tent"],
            api.Product("tent", "Trail Tent", 19900, 4),
        )

    def test_cat_02_rejects_unknown_sku(self):
        with self.assertRaises(api.UnknownSku):
            api.get_products(["boat"])
