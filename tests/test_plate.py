from src.validation import normalize_plate


def test_normalize_plate_removes_spaces_and_uppercases():
    assert normalize_plate('wx 123ab') == 'WX123AB'


def test_normalize_plate_removes_dashes_and_uppercases():
    assert normalize_plate('wx-123ab') == 'WX123AB'
