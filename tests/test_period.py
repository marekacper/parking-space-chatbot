from datetime import datetime, timedelta, timezone

import pytest

from src.validation import validate_period


def test_valid_period_does_not_raise():
    now = datetime.now(timezone.utc)
    start = (now + timedelta(days=2)).isoformat()
    end = (now + timedelta(days=2, hours=2)).isoformat()

    validate_period(start, end)


def test_end_before_start_raises():
    now = datetime.now(timezone.utc)
    start = (now + timedelta(days=2)).isoformat()
    end = (now + timedelta(days=1)).isoformat()

    with pytest.raises(ValueError, match='later than start'):
        validate_period(start, end)


def test_start_in_the_past_raises():
    now = datetime.now(timezone.utc)
    start = (now - timedelta(days=1)).isoformat()
    end = (now - timedelta(days=1) + timedelta(hours=2)).isoformat()

    with pytest.raises(ValueError, match='in the future'):
        validate_period(start, end)


def test_too_short_period_raises():
    now = datetime.now(timezone.utc)
    start = (now + timedelta(days=2)).isoformat()
    end = (now + timedelta(days=2, minutes=30)).isoformat()

    with pytest.raises(ValueError, match='Minimum'):
        validate_period(start, end)


def test_too_long_period_raises():
    now = datetime.now(timezone.utc)
    start = (now + timedelta(days=2)).isoformat()
    end = (now + timedelta(days=17)).isoformat()

    with pytest.raises(ValueError, match='Maximum'):
        validate_period(start, end)


def test_start_too_far_ahead_raises():
    now = datetime.now(timezone.utc)
    start = (now + timedelta(days=31)).isoformat()
    end = (now + timedelta(days=31, hours=2)).isoformat()

    with pytest.raises(ValueError, match='month'):
        validate_period(start, end)