from app.utils.phone import clear_phone, validate_phone


def test_clear_phone():
    assert clear_phone("+998 (90) 123-45-67") == "998901234567"


def test_validate_phone():
    assert validate_phone("998901234567") is True
    assert validate_phone("123") is False
