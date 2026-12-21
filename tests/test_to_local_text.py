from src.validation import to_local_text


def test_winter_time_is_one_hour_ahead_of_utc():
    assert to_local_text('2026-12-21T09:00:00+00:00') == '2026-12-21 10:00'


def test_summer_time_is_two_hours_ahead_of_utc():
    assert to_local_text('2027-07-01T08:00:00+00:00') == '2027-07-01 10:00'
