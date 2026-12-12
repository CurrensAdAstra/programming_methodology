import unittest

from pricing import calculate_total


class PricingTests(unittest.TestCase):
    def test_total(self):
        self.assertEqual(calculate_total(1200, 3), 3600)

    def test_zero_price(self):
        self.assertEqual(calculate_total(0, 1), 0)

    def test_rejects_invalid_values(self):
        for price, quantity in [(-1, 1), (100, 0)]:
            with self.subTest(price=price, quantity=quantity):
                with self.assertRaises(ValueError):
                    calculate_total(price, quantity)
