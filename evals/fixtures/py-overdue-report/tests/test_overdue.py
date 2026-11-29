import sqlite3
import unittest

from report import overdue, sample_data


class OverdueTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.executescript(sample_data.SCHEMA)
        self.conn.executemany("INSERT INTO members VALUES (?, ?, ?, ?)", [(1, "M1", "north", 0), (2, "M2", "south", 1), (3, "M3", "north", 0)])
        self.conn.executemany("INSERT INTO loans VALUES (?, ?, ?, ?)", [
            (1, "M1", "2026-01-01", 0), (2, "M1", "2026-01-05", 0), (3, "M2", "2026-01-01", 0),
            (4, "M3", "2026-12-01", 0), (5, "M3", "2026-01-01", 1)])

    def test_counts_exclude_suspended_returned_and_not_yet_due(self):
        self.assertEqual(overdue.overdue_by_branch(self.conn, "2026-02-01"), {"north": 2})
