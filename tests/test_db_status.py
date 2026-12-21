import pytest

from src.db import (
    get_pending_reservations,
    get_reservation_status,
    init_db,
    insert_reservation,
    update_reservation_status,
)


def make_db(tmp_path):
    db_path = str(tmp_path / 'test.db')
    init_db(db_path)
    insert_reservation(
        'r1',
        'Jan',
        'Test',
        'WX12345',
        '2026-12-20T08:00:00+00:00',
        '2026-12-21T08:00:00+00:00',
        '2026-12-21T10:00:00+00:00',
        db_path,
    )
    return db_path


def test_confirm_pending_reservation(tmp_path):
    db_path = make_db(tmp_path)
    assert update_reservation_status('r1', 'confirmed', db_path) is True
    assert get_pending_reservations(db_path) == []


def test_cannot_decide_twice(tmp_path):
    db_path = make_db(tmp_path)
    update_reservation_status('r1', 'confirmed', db_path)
    assert update_reservation_status('r1', 'rejected', db_path) is False


def test_invalid_status_raises(tmp_path):
    db_path = make_db(tmp_path)
    with pytest.raises(ValueError):
        update_reservation_status('r1', 'wrong status', db_path)


def test_status_is_returned_for_matching_number_and_plate(tmp_path):
    db_path = make_db(tmp_path)
    assert get_reservation_status('r1', 'WX12345', db_path) == 'pending'


def test_status_is_hidden_for_wrong_plate(tmp_path):
    db_path = make_db(tmp_path)
    assert get_reservation_status('r1', 'WX99999', db_path) is None
