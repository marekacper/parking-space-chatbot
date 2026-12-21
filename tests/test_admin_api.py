from fastapi.testclient import TestClient

from src.admin_api import app

client = TestClient(app)


def test_pending_requires_api_key():
    response = client.get('/reservations/pending')
    assert response.status_code == 401


def test_wrong_api_key_is_rejected(monkeypatch):
    monkeypatch.setenv('ADMIN_API_KEY', 'test-key')
    response = client.get('/reservations/pending', headers={'X-API-Key': 'wrong'})
    assert response.status_code == 401


def test_invalid_status_returns_422(monkeypatch):
    monkeypatch.setenv('ADMIN_API_KEY', 'test-key')
    response = client.post(
        '/reservations/anything/decision',
        json={'status': 'wrong status'},
        headers={'X-API-Key': 'test-key'},
    )
    assert response.status_code == 422
