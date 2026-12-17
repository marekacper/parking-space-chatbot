from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import re


def to_utc_iso(text):
    moment = datetime.fromisoformat(text)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=ZoneInfo("Europe/Warsaw"))
    return moment.astimezone(timezone.utc).isoformat()


def validate_period(start_at, end_at):
    start = datetime.fromisoformat(start_at)
    end = datetime.fromisoformat(end_at)
    now = datetime.now(timezone.utc)

    if end <= start:
        raise ValueError("End time must be later than start time.")

    if start < now:
        raise ValueError("Start time must be in the future.")

    if end - start < timedelta(hours=1):
        raise ValueError("Minimum reservation duration is 1 hour.")

    if end - start > timedelta(days=14):
        raise ValueError("Maximum reservation duration is 14 days.")

    if start - now > timedelta(days=30):
        raise ValueError("You can not make a reservation more than one month ahead")


def normalize_plate(plate):
    return re.sub(r"[^A-Za-z0-9]", "", plate).upper()