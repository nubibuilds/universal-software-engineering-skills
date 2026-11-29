import sqlite3

DB_PATH = "shop.db"


def connect() -> sqlite3.Connection:
    return sqlite3.connect(DB_PATH)
