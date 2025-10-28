def is_numeric(value: str) -> bool:
    return value.isdigit()


def is_passport_like(value: str) -> bool:
    return value and value[0].isalpha()
