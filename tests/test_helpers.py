import pytest

from pymoe.baseclass import BaseAPI, ServerError
from pymoe.utilities.helpers import base36decode, whatseason


def test_base36decode_known_value() -> None:
    assert base36decode("z1snr8p") == 76295985577


@pytest.mark.parametrize(
    ("month", "expected"),
    [
        (1, "winter"),
        (2, "winter"),
        (3, "winter"),
        (4, "spring"),
        (5, "spring"),
        (6, "spring"),
        (7, "summer"),
        (8, "summer"),
        (9, "summer"),
        (10, "fall"),
        (11, "fall"),
        (12, "fall"),
    ],
)
def test_whatseason_valid_months(month: int, expected: str) -> None:
    assert whatseason(month) == expected


@pytest.mark.parametrize("month", [0, -1, 13, 99])
def test_whatseason_invalid_month_raises(month: int) -> None:
    with pytest.raises(ValueError, match="Month out of range"):
        whatseason(month)


def test_baseapi_merge_headers_case_insensitive_and_pure_dict() -> None:
    base = {"Content-Type": "application/json", "Accept": "application/json"}
    override = {"accept": "text/plain", "X-Custom": "1"}

    merged = BaseAPI.merge_headers(base, None, {}, override)

    assert type(merged) is dict
    assert merged == {
        "Content-Type": "application/json",
        "accept": "text/plain",
        "X-Custom": "1",
    }
    # Inputs are never mutated
    assert base == {"Content-Type": "application/json", "Accept": "application/json"}
    assert override == {"accept": "text/plain", "X-Custom": "1"}


def test_server_error_exposed_on_baseapi_and_stores_content() -> None:
    payload = {"errors": [{"message": "Not Found", "status": 404}]}
    err = BaseAPI.ServerError(payload)

    assert isinstance(err, ServerError)
    assert err.content == payload
