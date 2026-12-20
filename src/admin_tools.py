import os 

import httpx 
from dotenv import load_dotenv
from langchain.tools import tool

from src.validation import to_local_text

load_dotenv()

def api_url(path):
    return os.getenv("ADMIN_API_URL", "http://127.0.0.1:8000") + path

def api_headers():
    return {"X-API-Key": os.getenv("ADMIN_API_KEY", "")}


@tool
def list_pending_reservations() -> str:
    """List parking reservations that are waiting for the administrator's decision. Times are in Warsaw time."""
    response = httpx.get(api_url("/reservations/pending"), headers=api_headers())
    if response.status_code != 200:
        return f"Could not get reservations, API returned {response.status_code}."
    reservations = response.json()
    for r in reservations:
        r["start_at"] = to_local_text(r["start_at"])
        r["end_at"] = to_local_text(r["end_at"])
    return str(reservations)

@tool
def decide_reservation(reservation_id: str, decision: str) -> str:
    """Record the administrator's decision for a pending reservation.
       The decision must be 'confirmed' or 'rejected'."""
    response = httpx.post(
        api_url(f"/reservations/{reservation_id}/decision"),
        json={"status": decision},
        headers=api_headers(),
    )
    if response.status_code == 200:
        return f"Reservation {reservation_id} is now {decision}."
    if response.status_code == 409:
        return "Reservation not found or already decided."
    return f"Decision was not saved, APII returned {response.status_code}."