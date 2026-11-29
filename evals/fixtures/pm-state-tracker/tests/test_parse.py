import unittest

from importer.parse import parse


class ParseTests(unittest.TestCase):
    def test_line_numbers(self):
        rows = parse("email,age\na@example.com,30\nb@example.com,41\n")
        self.assertEqual([r["_line"] for r in rows], [2, 3])
