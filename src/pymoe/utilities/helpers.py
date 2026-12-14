def base36decode(number: str) -> int:
    return int(number, 36)

def whatseason(month: int) -> str:
    if 1 <= month <= 12:
        if month in [1, 2, 3]:
            return "winter"
        elif month in [4, 5, 6]:
            return "spring"
        elif month in [7, 8, 9]:
            return "summer"
        else:
            return "fall"
    else:
        raise ValueError("Month out of range.")
