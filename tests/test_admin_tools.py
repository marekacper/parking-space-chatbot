from src.admin_tools import api_headers, api_url


def test_api_uses_address_from_env(monkeypatch):
    monkeypatch.setenv('ADMIN_API_URL', 'http://example.test')
    assert (
        api_url('/reservations/pending') == 'http://example.test/reservations/pending'
    )


def test_api_headers_contain_key_from_env(monkeypatch):
    monkeypatch.setenv('ADMIN_API_KEY', 'abc')
    assert api_headers() == {'X-API-Key': 'abc'}
