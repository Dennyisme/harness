from src.password_validator import is_valid_password


def test_valid_password():
    assert is_valid_password("abc12345") is True


def test_short_password_is_invalid():
    assert is_valid_password("abc") is False


def test_medium_password_is_invalid():
    assert is_valid_password("abcd123") is False
