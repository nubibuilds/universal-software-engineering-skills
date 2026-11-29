import unittest

from importer.parse import parse
from importer.validate import invalid_rows


class ValidateTests(unittest.TestCase):
    def test_reports_file_line_numbers(self):
        rows = parse("email,age\na@example.com,30\n,41\nc@example.com,abc\n")
        self.assertEqual(invalid_rows(rows), [(3, "missing email"), (4, "age is not a number")])
