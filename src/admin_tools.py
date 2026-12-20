import os 

import httpx 
from dotenv import load_dotenv
from langchain.tools import tool

load_dotenv()

def api_url(path):
    return os.getenv("ADMIN_API_URL", "http://127.0.0.1:8000") + path

def api_headers():
    return {"X-API-Key": os.getenv("ADMIN_API_KEY", "")}


@tool
def list_pending_reservations() -> str:
    """List parking reservatiions that are waitinig for the administrator's decision."""
    response = httpx.get(api_url("/reservations/pending"), headers=api_headers())
    if response.status_code != 200:
        return f"Could not get reservations, API returned {response.status_code}."
    return response.text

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