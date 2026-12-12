import tempfile
import unittest
from pathlib import Path

from orders import InvalidOrderError, total_from_csv


class OrderTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "orders.csv"

    def write(self, value):
        self.path.write_text(value, encoding="utf-8")

    def test_normal(self):
        self.write("name,quantity,unit_price\npen,2,500\nnotebook,1,1500\n")
        self.assertEqual(total_from_csv(self.path), 2500)

    def test_header_only(self):
        self.write("name,quantity,unit_price\n")
        self.assertEqual(total_from_csv(self.path), 0)

    def test_missing_header_or_empty_file(self):
        for content in ("name,quantity\npen,1\n", ""):
            with self.subTest(content=content):
                self.write(content)
                with self.assertRaises(InvalidOrderError):
                    total_from_csv(self.path)

    def test_number_error_preserves_cause_and_line(self):
        self.write("name,quantity,unit_price\npen,abc,500\n")
        with self.assertRaisesRegex(InvalidOrderError, "2행") as caught:
            total_from_csv(self.path)
        self.assertIsInstance(caught.exception.__cause__, ValueError)

    def test_invalid_range(self):
        self.write("name,quantity,unit_price\npen,0,500\n")
        with self.assertRaisesRegex(InvalidOrderError, "2행"):
            total_from_csv(self.path)

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            total_from_csv(self.path)
