import re

from app.core.config import get_settings


def clear_phone(number: str) -> str:
    return re.sub(r"\D", "", number or "")


def validate_phone(number: str) -> bool:
    return bool(re.fullmatch(get_settings().phone_regex, number))
