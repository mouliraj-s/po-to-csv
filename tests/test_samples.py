"""Parse the sample POs that ship with the repo.

Run:  python -m unittest discover -s tests
"""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

from po_to_csv.cli import parse_file  # noqa: E402

SAMPLES = os.path.join(HERE, "samples")


def sample(name):
    return os.path.join(SAMPLES, name)


class InstamartSample(unittest.TestCase):
    def setUp(self):
        self.order = parse_file(sample("instamart_sample.pdf"))

    def test_header(self):
        self.assertEqual(self.order.platform, "Instamart")
        self.assertEqual(self.order.po_number, "SAMPO900001")
        self.assertEqual(self.order.po_date, "2026-02-03")
        self.assertEqual(self.order.po_expiry, "2026-02-12")
        self.assertEqual(self.order.po_value, "16380.00")
        self.assertEqual(self.order.facility, "BLR Ecom9")
        self.assertEqual(self.order.city, "Bengaluru")
        self.assertEqual(self.order.warnings, [])

    def test_lines(self):
        self.assertEqual(len(self.order.lines), 2)
        first = self.order.lines[0]
        self.assertEqual(first.sku_code, "100001")
        self.assertEqual(first.quantity, "120")
        self.assertEqual(first.line_total, "6300.00")


class ZeptoSample(unittest.TestCase):
    def setUp(self):
        self.order = parse_file(sample("zepto_sample.pdf"))

    def test_header(self):
        self.assertEqual(self.order.platform, "Zepto")
        self.assertEqual(self.order.po_number, "P9000001")
        self.assertEqual(self.order.po_date, "2026-02-03")
        self.assertEqual(self.order.po_expiry, "2027-01-20")
        self.assertEqual(self.order.po_value, "21420.00")
        self.assertEqual(self.order.facility, "CHN-DRY-MH1-SAMPLE")
        self.assertEqual(self.order.city, "Chennai")

    def test_lines(self):
        self.assertEqual(len(self.order.lines), 2)
        self.assertEqual(self.order.lines[1].sku_code, "90000002")
        self.assertEqual(self.order.lines[1].quantity, "400")

    def test_total_matches_lines(self):
        total = sum(float(line.line_total) for line in self.order.lines)
        self.assertAlmostEqual(total, float(self.order.po_value), places=2)


class FirstClubSample(unittest.TestCase):
    def setUp(self):
        self.order = parse_file(sample("firstclub_sample.pdf"))

    def test_header(self):
        self.assertEqual(self.order.platform, "FirstClub")
        self.assertEqual(self.order.po_number, "PO-900001-SAMPLE01")
        self.assertEqual(self.order.po_expiry, "2027-01-20")
        self.assertEqual(self.order.po_value, "25533.90")
        self.assertEqual(self.order.city, "Hyderabad")

    def test_lines(self):
        self.assertEqual(len(self.order.lines), 2)
        self.assertEqual(self.order.lines[0].sku_code, "SKU90000101")


if __name__ == "__main__":
    unittest.main()
