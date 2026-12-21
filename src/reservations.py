import uuid
from datetime import UTC, datetime

from src.db import (
    DB_PATH,
    get_available_spots,
    has_overlapping_reservation,
    insert_reservation,
)
from src.validation import normalize_plate, validate_period


def create_reservation(first_name, last_name, plate, start_at, end_at, db_path=DB_PATH):
    validate_period(start_at, end_at)
    plate = normalize_plate(plate)

    if has_overlapping_reservation(plate, start_at, end_at, db_path):
        raise ValueError('This vehicle already has a reservation in this period.')

    if get_available_spots(start_at, end_at, db_path) <= 0:
        raise ValueError('No free parking spots in this period.')

    reservation_id = str(uuid.uuid4())
    created_at = datetime.now(UTC).isoformat()
    insert_reservation(
        reservation_id,
        first_name,
        last_name,
        plate,
        created_at,
        start_at,
        end_at,
        db_path,
    )
    return reservation_id
