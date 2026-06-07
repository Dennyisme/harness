from src.csv_parser import parse_price


def test_parse_price():
    assert parse_price("12.5") == 12.5
