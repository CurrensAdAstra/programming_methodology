import unittest

from average import average


class AverageTests(unittest.TestCase):
    def test_positive_values(self):
        self.assertEqual(average([2, 4, 6]), 4.0)

    def test_negative_and_single_value(self):
        self.assertEqual(average([-2, 2]), 0.0)
        self.assertEqual(average([5]), 5.0)

    def test_empty_list_is_rejected(self):
        with self.assertRaises(ValueError):
            average([])


if __name__ == "__main__":
    unittest.main()
