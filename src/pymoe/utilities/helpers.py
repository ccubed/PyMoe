def base36decode(number: str) -> int:
    return int(number, 36)

def whatseason(month: int) -> str:
    if 1 <= month <= 12:
        if month in [12, 1, 2]:
            return "winter"
        elif month in [3, 4, 5]:
            return "spring"
        elif month in [6, 7, 8]:
            return "summer"
        else:
            return "fall"
    else:
        raise ValueError("Month out of range.")
