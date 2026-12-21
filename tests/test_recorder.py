from src import recorder


def test_unknown_reservation_is_not_recorded(monkeypatch):
    monkeypatch.setattr(recorder, 'get_reservation', lambda reservation_id: None)
    assert recorder.record_approved('missing') is False


def test_pending_reservation_is_not_recorded(monkeypatch):
    pending = {
        'first_name': 'Jan',
        'last_name': 'Test',
        'plate_number': 'WX12345',
        'start_at': '2026-12-21T09:00:00+00:00',
        'end_at': '2026-12-21T11:00:00+00:00',
        'status': 'pending',
    }
    monkeypatch.setattr(recorder, 'get_reservation', lambda reservation_id: pending)
    assert recorder.record_approved('r1') is False
