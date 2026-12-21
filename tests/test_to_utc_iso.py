from src.validation import to_utc_iso


def test_winter_time_in_warsaw_is_one_hour_ahead_of_utc():
    assert to_utc_iso('2026-12-20T10:00') == '2026-12-20T09:00:00+00:00'


def test_summer_time_in_warsaw_is_two_hours_ahead_of_utc():
    assert to_utc_iso('2027-07-01T10:00') == '2027-07-01T08:00:00+00:00'


def test_explicit_offset_is_converted_to_utc():
    assert to_utc_iso('2026-12-20T10:00:00+02:00') == '2026-12-20T08:00:00+00:00'
