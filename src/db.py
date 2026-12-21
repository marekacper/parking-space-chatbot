import os
import sqlite3

DB_PATH = os.getenv('PARKING_DB', 'parking.db')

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
    id INTEGER PRIMARY KEY CHECK (id = 1),
    capacity INTEGER NOT NULL
)
"""

PRICES_SQL = """
CREATE TABLE IF NOT EXISTS prices (
    weekday INTEGER PRIMARY KEY CHECK (weekday BETWEEN 0 AND 6),
    price_per_hour REAL NOT NULL
)
"""

DEFAULT_CAPACITY = 1000
DEFAULT_PRICES = [
    (0, 8.0),
    (1, 8.0),
    (2, 8.0),
    (3, 8.0),
    (4, 10.0),
    (5, 12.0),
    (6, 12.0),
]


def init_db(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.execute(RESERVATIONS_SQL)
    conn.execute(PARKING_CONFIG_SQL)
    conn.execute(PRICES_SQL)
    conn.execute(
        'INSERT OR IGNORE INTO parking_config (id, capacity) VALUES (?, ?)',
        (1, DEFAULT_CAPACITY),
    )
    conn.executemany(
        'INSERT OR IGNORE INTO prices (weekday, price_per_hour) VALUES (?, ?)',
        DEFAULT_PRICES,
    )
    conn.commit()
    conn.close()


def get_available_spots(new_start, new_end, db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    capacity = conn.execute(
        'SELECT capacity FROM parking_config WHERE id = 1'
    ).fetchone()[0]
    taken = conn.execute(
        """
        SELECT COUNT(*) FROM reservations
        WHERE start_at < ?
          AND end_at > ?
          AND status IN ('pending', 'confirmed')
        """,
        (new_end, new_start),
    ).fetchone()[0]
    conn.close()
    return capacity - taken


def has_overlapping_reservation(plate, new_start, new_end, db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    count = conn.execute(
        """
        SELECT COUNT(*) FROM reservations
        WHERE plate_number = ?
          AND start_at < ?
          AND end_at > ?
          AND status IN ('pending', 'confirmed')
        """,
        (plate, new_end, new_start),
    ).fetchone()[0]
    conn.close()
    return count > 0


def insert_reservation(
    reservation_id,
    first_name,
    last_name,
    plate,
    created_at,
    start_at,
    end_at,
    db_path=DB_PATH,
):
    conn = sqlite3.connect(db_path)
    conn.execute(
        """
        INSERT INTO reservations
            (reservation_id, first_name, last_name, plate_number,
             created_at, start_at, end_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (reservation_id, first_name, last_name, plate, created_at, start_at, end_at),
    )
    conn.commit()
    conn.close()


def get_pending_reservations(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    rows = conn.execute(
        """
        SELECT reservation_id, first_name, last_name, plate_number, start_at, end_at
        FROM reservations
        WHERE status = 'pending'
        ORDER BY created_at
        """
    ).fetchall()
    conn.close()
    columns = [
        'reservation_id',
        'first_name',
        'last_name',
        'plate_number',
        'start_at',
        'end_at',
    ]
    return [dict(zip(columns, row)) for row in rows]


def update_reservation_status(reservation_id, new_status, db_path=DB_PATH):
    if new_status not in ('confirmed', 'rejected'):
        raise ValueError("new_status must be 'confirmed' or 'rejected'")
    conn = sqlite3.connect(db_path)
    cursor = conn.execute(
        "UPDATE reservations SET status = ? WHERE reservation_id = ? AND status = 'pending'",
        (new_status, reservation_id),
    )
    conn.commit()
    changed = cursor.rowcount == 1
    conn.close()
    return changed


def get_price_per_hour(weekday, db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    row = conn.execute(
        'SELECT price_per_hour FROM prices WHERE weekday = ?', (weekday,)
    ).fetchone()
    conn.close()
    return row[0]


def get_reservation_status(reservation_id, plate, db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    row = conn.execute(
        'SELECT status FROM reservations WHERE reservation_id = ? AND plate_number = ?',
        (reservation_id, plate),
    ).fetchone()
    conn.close()
    if row is None:
        return None
    return row[0]


def get_reservation(reservation_id, db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    row = conn.execute(
        """
        SELECT first_name, last_name, plate_number, start_at, end_at, status
        FROM reservations
        WHERE reservation_id = ?
        """,
        (reservation_id,),
    ).fetchone()
    conn.close()
    if row is None:
        return None
    columns = [
        'first_name',
        'last_name',
        'plate_number',
        'start_at',
        'end_at',
        'status',
    ]
    return dict(zip(columns, row))


if __name__ == '__main__':
    init_db()
