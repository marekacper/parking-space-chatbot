from datetime import datetime

from langchain.tools import tool

from src.db import get_available_spots, get_price_per_hour, get_reservation_status
from src.reservations import create_reservation
from src.retrieval import search_docs
from src.validation import normalize_plate, to_utc_iso, validate_period


@tool
def search_parking_info(question: str) -> str:
    """Search the parking knowledge base. Use it for any general question about the parking:
    rules, working hours, location and directions, allowed vehicles, payments,
    cancellation and the reservation process."""
    results = search_docs(question)
    return '\n\n'.join(result['text'] for result in results)


@tool
def check_availability(start: str, end: str) -> str:
    """Check how many parking spots are free in a given period.
    Use it before making a reservation or when the user asks about free spots.
    Both arguments are ISO 8601 date-times, for example 2026-12-20T10:00.
    Times without a timezone are treated as Warsaw local time."""
    try:
        start_utc = to_utc_iso(start)
        end_utc = to_utc_iso(end)
        validate_period(start_utc, end_utc)
    except ValueError as error:
        return f'Invalid period: {error}'
    spots = get_available_spots(start_utc, end_utc)
    return f'Free spots in this period: {spots}'


@tool
def get_price(date: str) -> str:
    """Get the parking price per hour for a given day. The price depends on the day of the week.
    The argument is a date in ISO format, for example 2026-12-20."""
    try:
        weekday = datetime.fromisoformat(date).weekday()
    except ValueError:
        return 'Invalid date. Use the format YYYY-MM-DD.'
    price = get_price_per_hour(weekday)
    return f'Price per hour on {date}: {price} PLN'


@tool
def request_reservation(
    first_name: str, last_name: str, plate: str, start: str, end: str
) -> str:
    """Create a reservation request. Call it only after the user has confirmed
    all details: first name, last name, number plate, start and end.
    Start and end are ISO 8601 date-times, for example 2026-12-20T10:00.
    Times without a timezone are treated as Warsaw local time.
    The request has status pending until the administrator confirms it."""
    try:
        reservation_id = create_reservation(
            first_name, last_name, plate, to_utc_iso(start), to_utc_iso(end)
        )
    except ValueError as error:
        return f'Reservation not created: {error}'
    return (
        f'Reservation request created, number {reservation_id}. '
        'Status: pending, waiting for administrator confirmation.'
    )


@tool
def check_reservation_status(reservation_id: str, plate: str) -> str:
    """Check the status of a parking reservation.
    Needs the reservation number and the car plate number."""
    try:
        plate = normalize_plate(plate)
    except ValueError as error:
        return f'Invalid plate: {error}'
    status = get_reservation_status(reservation_id.strip(), plate)
    if status is None:
        return 'No reservation found for this number and plate.'
    return f'Reservation status: {status}.'
