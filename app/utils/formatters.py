def format_phone(number: str) -> str:
    if len(number) == 12 and number.startswith("998"):
        return f"+{number[:3]} ({number[3:5]}) {number[5:8]}-{number[8:10]}-{number[10:12]}"
    return number
