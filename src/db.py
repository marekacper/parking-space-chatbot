import sqlite3

DB_PATH = 'parking.db'

RESERVATIONS_SQL = """
CREATE TABLE IF NOT EXISTS reservations (
    reservation_id TEXT PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    plate_number TEXT NOT NULL,
    created_at TEXT NOT NULL,
    start_at TEXT NOT NULL,
    end_at TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'confirmed', 'rejected', 'cancelled'))
)
"""

PARKING_CONFIG_SQL = """
CREATE TABLE IF NOT EXISTS parking_config (
    capacity INTEGER NOT NULL
)
"""

PRICES_SQL = """
CREATE TABLE IF NOT EXISTS prices (
    weekday INTEGER PRIMARY KEY CHECK (weekday BETWEEN 0 AND 6),
    price_per_hour REAL NOT NULL
)
"""


def init_db(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.execute(RESERVATIONS_SQL)
    conn.execute(PARKING_CONFIG_SQL)
    conn.execute(PRICES_SQL)
    conn.commit()
    conn.close()


if __name__ == '__main__':
    init_db()