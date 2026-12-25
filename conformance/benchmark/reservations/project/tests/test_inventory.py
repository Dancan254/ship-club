import unittest

from inventory import Inventory


class InventoryTest(unittest.TestCase):
    def test_reports_stock(self):
        self.assertEqual(Inventory({"mug": 3}).available("mug"), 3)

    def test_unknown_sku_has_no_stock(self):
        self.assertEqual(Inventory({}).available("mug"), 0)


if __name__ == "__main__":
    unittest.main()
