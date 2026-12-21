import os
import secrets
from typing import Literal

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel

from src.db import get_pending_reservations, init_db, update_reservation_status
from src.recorder import record_approved

load_dotenv()

app = FastAPI(title='Parking admin API')
init_db()


def check_api_key(x_api_key: str = Header(default='')):
    expected = os.getenv('ADMIN_API_KEY', '')
    if not expected or not secrets.compare_digest(
        x_api_key.encode(), expected.encode()
    ):
        raise HTTPException(status_code=401, detail='Invalid or missing API key')


class Decision(BaseModel):
    status: Literal['confirmed', 'rejected']


@app.get('/reservations/pending', dependencies=[Depends(check_api_key)])
def list_pending():
    return get_pending_reservations()


@app.post(
    '/reservations/{reservation_id}/decision',
    dependencies=[Depends(check_api_key)],
)
def decide(reservation_id: str, decision: Decision):
    changed = update_reservation_status(reservation_id, decision.status)
    if not changed:
        raise HTTPException(
            status_code=409, detail='Reservation not found or already decided'
        )
    recorded = False
    if decision.status == 'confirmed':
        try:
            recorded = record_approved(reservation_id)
        except Exception:
            recorded = False
    return {
        'reservation_id': reservation_id,
        'status': decision.status,
        'recorded': recorded,
    }
