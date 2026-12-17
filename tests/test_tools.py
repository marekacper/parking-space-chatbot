from src.tools import check_availability, get_price


def test_get_price_rejects_invalid_date():
    result = get_price.invoke({'date': 'tomorrow'})
    assert 'Invalid date' in result


def test_check_availability_rejects_period_in_the_past():
    result = check_availability.invoke(
        {'start': '2020-01-01T10:00', 'end': '2020-01-01T12:00'}
    )
    assert 'Invalid period' in result
