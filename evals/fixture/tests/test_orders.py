import unittest

from shop.catalog import _store
from shop.orders.api import price_cart


class OrdersTest(unittest.TestCase):
    def setUp(self):
        _store.ROWS = {"tent": ("Trail Tent", 19900, 4), "mug": ("Camp Mug", 1200, 9)}
        _store.reads = 0

    def test_ord_01_totals_the_cart(self):
        self.assertEqual(price_cart({"tent": 1, "mug": 2}), 22300)

    def test_ord_02_reads_the_store_once(self):
        price_cart({"tent": 1, "mug": 2})
        self.assertEqual(_store.reads, 1)
