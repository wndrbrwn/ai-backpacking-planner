import sqlite3

DB_PATH = "backpacking.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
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
            start_date TEXT,
            end_date TEXT,
            water_sources TEXT NOT NULL DEFAULT ''
        )
        """
    )

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS trip_meal_plans (
            trip_id INTEGER PRIMARY KEY,
            plan_json TEXT NOT NULL,
            menu_json TEXT NOT NULL,
            food_g_per_person_total INTEGER NOT NULL,
            food_g_all INTEGER NOT NULL,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (trip_id) REFERENCES trips(id) ON DELETE CASCADE
        )
        """
    )

    columns = {
        row[1]
        for row in conn.execute("PRAGMA table_info(trips)").fetchall()
    }

    if "start_date" not in columns:
        conn.execute("ALTER TABLE trips ADD COLUMN start_date TEXT")

    if "end_date" not in columns:
        conn.execute("ALTER TABLE trips ADD COLUMN end_date TEXT")
    
    conn.commit()
    conn.close()