import pytest

from pymoe.utilities.helpers import base36decode, whatseason


def test_base36decode_known_value() -> None:
    assert base36decode("z1snr8p") == 76295985577


@pytest.mark.parametrize(
    ("month", "expected"),
    [
        (12, "winter"),
        (1, "winter"),
        (2, "winter"),
        (3, "spring"),
        (4, "spring"),
        (5, "spring"),
        (6, "summer"),
        (7, "summer"),
        (8, "summer"),
        (9, "fall"),
        (10, "fall"),
        (11, "fall"),
    ],
)
def test_whatseason_valid_months(month: int, expected: str) -> None:
    assert whatseason(month) == expected


@pytest.mark.parametrize("month", [0, -1, 13, 99])
def test_whatseason_invalid_month_raises(month: int) -> None:
    with pytest.raises(ValueError, match="Month out of range"):
        whatseason(month)
