import sqlite3

DB_PATH = "backpacking.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
    finally:
        conn.close()


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS gear (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            weight_g INTEGER NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 1
        )
        """
    )

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS trips (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            course TEXT NOT NULL DEFAULT '',
            days INTEGER NOT NULL,
            people INTEGER NOT NULL DEFAULT 1,
            season TEXT NOT NULL,
            water_sources TEXT NOT NULL DEFAULT ''
        )
        """
    )
    conn.commit()
    conn.close()