import re
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo


def to_utc_iso(text):
    moment = datetime.fromisoformat(text)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=ZoneInfo('Europe/Warsaw'))
    return moment.astimezone(UTC).isoformat()


def validate_period(start_at, end_at):
    start = datetime.fromisoformat(start_at)
    end = datetime.fromisoformat(end_at)
    now = datetime.now(UTC)

    if end <= start:
        raise ValueError('End time must be later than start time.')

    if start < now:
        raise ValueError('Start time must be in the future.')

    if end - start < timedelta(hours=1):
        raise ValueError('Minimum reservation duration is 1 hour.')

    if end - start > timedelta(days=14):
        raise ValueError('Maximum reservation duration is 14 days.')

    if start - now > timedelta(days=30):
        raise ValueError('You can not make a reservation more than one month ahead')


def normalize_plate(plate):
    return re.sub(r'[^A-Za-z0-9]', '', plate).upper()


def to_local_text(iso_text):
    moment = datetime.fromisoformat(iso_text)
    local = moment.astimezone(ZoneInfo('Europe/Warsaw'))
    return local.strftime('%Y-%m-%d %H:%M')
