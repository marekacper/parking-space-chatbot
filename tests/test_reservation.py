import sqlite3
from datetime import UTC, datetime, timedelta

import pytest

from src.db import init_db
from src.reservations import create_reservation


def test_create_reservation_returns_id(tmp_path):
    db_path = str(tmp_path / "test.db")
    init_db(db_path)
    now = datetime.now(UTC)
    start = (now + timedelta(days=2)).isoformat()
    end = (now + timedelta(days=2, hours=2)).isoformat()

    reservation_id = create_reservation("Jan", "Test", "wx 123ab", start, end, db_path)

    assert reservation_id


def test_existing_plate(tmp_path):
    db_path = str(tmp_path / "test.db")
    init_db(db_path)
    now = datetime.now(UTC)
    start = (now + timedelta(days=2)).isoformat()
    end = (now + timedelta(days=2, hours=2)).isoformat()

    create_reservation("Jan", "Test", "wx 123ab", start, end, db_path)

    with pytest.raises(ValueError, match="already has a reservation"):
        create_reservation("Jan", "Test", "WX-123AB", start, end, db_path)


def test_no_free_spots_raises(tmp_path):
    db_path = str(tmp_path / "test.db")
    init_db(db_path)
    conn = sqlite3.connect(db_path)
    conn.execute("UPDATE parking_config SET capacity = 1 WHERE id = 1")
    conn.commit()
    conn.close()
    now = datetime.now(UTC)
    start = (now + timedelta(days=2)).isoformat()
    end = (now + timedelta(days=2, hours=2)).isoformat()

    create_reservation("Jan", "Test", "wx 123ab", start, end, db_path)

    with pytest.raises(ValueError, match="No free parking spots"):
        create_reservation("Anna", "Test", "kr 456cd", start, end, db_path)
