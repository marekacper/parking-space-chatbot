import pytest

from src import mcp_server


def test_write_reservation_appends_line(tmp_path, monkeypatch):
    file = tmp_path / 'res.txt'
    monkeypatch.setattr(mcp_server, 'RESERVATIONS_FILE', file)
    mcp_server.write_reservation(
        'Jan Test', 'WX12345', '2026-12-21 10:00 to 12:00', '2026-12-20 21:20'
    )
    expected = 'Jan Test | WX12345 | 2026-12-21 10:00 to 12:00 | 2026-12-20 21:20\n'
    assert file.read_text(encoding='utf-8') == expected


def test_forbidden_characters_are_rejected(tmp_path, monkeypatch):
    file = tmp_path / 'res.txt'
    monkeypatch.setattr(mcp_server, 'RESERVATIONS_FILE', file)
    with pytest.raises(ValueError):
        mcp_server.write_reservation('Jan | WX1', 'WX12345', 'period', 'time')
    assert not file.exists()
