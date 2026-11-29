"""Creates a deterministic sample database: python3 -m report.sample_data PATH N_LOANS"""
import random
import sqlite3
import sys

SCHEMA = """
CREATE TABLE members (id INTEGER PRIMARY KEY, member_no TEXT NOT NULL, branch TEXT NOT NULL, suspended INTEGER NOT NULL DEFAULT 0);
CREATE TABLE loans (id INTEGER PRIMARY KEY, member_no TEXT NOT NULL, due TEXT NOT NULL, returned INTEGER NOT NULL DEFAULT 0);
"""


def build(path: str, n_loans: int, seed: int = 7) -> None:
    rng = random.Random(seed)
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    n_members = max(1, n_loans // 5)
    conn.executemany("INSERT INTO members VALUES (?, ?, ?, ?)",
                     [(i, f"M{i:06d}", rng.choice(["north", "south", "east", "west"]), int(rng.random() < 0.05)) for i in range(1, n_members + 1)])
    conn.executemany("INSERT INTO loans VALUES (?, ?, ?, ?)",
                     [(i, f"M{rng.randint(1, n_members):06d}", f"2026-{rng.randint(1, 4):02d}-{rng.randint(1, 28):02d}", int(rng.random() < 0.6))
                      for i in range(1, n_loans + 1)])
    conn.commit()
    conn.close()


if __name__ == "__main__":
    build(sys.argv[1], int(sys.argv[2]))
