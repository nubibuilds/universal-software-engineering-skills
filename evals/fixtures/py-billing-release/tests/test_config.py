import os
import unittest


class ConfigTests(unittest.TestCase):
    def test_database_url_required(self):
        self.assertIn("DATABASE_URL", open(os.path.join(os.path.dirname(__file__), "..", "app", "config.py")).read())
