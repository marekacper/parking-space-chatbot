from src import config


def test_proxy_headers_uses_session_id(monkeypatch):
    monkeypatch.setenv('PROXY_SESSION_ID', 'abc')
    assert config.proxy_headers() == {'x-session-id': 'abc'}


def test_proxy_headers_empty_without_session_id(monkeypatch):
    monkeypatch.delenv('PROXY_SESSION_ID', raising=False)
    assert config.proxy_headers() is None


def test_models_use_configured_names(monkeypatch):
    monkeypatch.setenv('OPENAI_API_KEY', 'test-key')
    assert config.get_chat_model().model_name == config.CHAT_MODEL
    assert config.get_embeddings().model == config.EMBEDDING_MODEL
