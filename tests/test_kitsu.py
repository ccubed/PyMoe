from datetime import date
from typing import Any

import pytest

from pymoe.interfaces import kitsu as kitsu_module
from pymoe.interfaces.kitsu import KitsuAPI

KITSU_BASE = "https://kitsu.app/api/edge"


@pytest.mark.parametrize(
    ("method_name", "item_id", "expected_suffix"),
    [
        ("character", 10, "characters/10"),
        ("anime", 11, "anime/11"),
        ("manga", 12, "manga/12"),
        ("episode", 13, "episodes/13"),
        ("staff", 14, "media-staff/14/person"),
        ("studio", 15, "anime-productions/15/producer"),
        ("streaming", 17, "anime/17/streaming-links"),
    ],
)
def test_kitsu_get_endpoints(
    recorder: Any,
    method_name: str,
    item_id: int,
    expected_suffix: str,
) -> None:
    api = KitsuAPI(recorder.client)
    result = getattr(api.get, method_name)(item_id)

    req = recorder.last_request
    assert result == {"ok": True}
    assert req.method == "GET"
    assert req.url == f"{KITSU_BASE}/{expected_suffix}"


@pytest.mark.parametrize(
    ("method_name", "expected_endpoint", "param_key", "term"),
    [
        ("manga", "manga", "filter[text]", "Spice and Wolf"),
        ("anime", "anime", "filter[text]", "Frieren"),
        ("characters", "characters", "filter[name]", "Holo"),
    ],
)
def test_kitsu_search_endpoints(
    recorder: Any,
    method_name: str,
    expected_endpoint: str,
    param_key: str,
    term: str,
) -> None:
    api = KitsuAPI(recorder.client)
    getattr(api.search, method_name)(term)

    req = recorder.last_request
    assert req.method == "GET"
    assert req.url == f"{KITSU_BASE}/{expected_endpoint}"
    assert req.query_params == {param_key: [term]}


def test_kitsu_search_season_explicit_and_default(
    recorder: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    api = KitsuAPI(recorder.client)

    api.search.season(season="  Fall! ", year=2024)
    req = recorder.last_request
    assert req.method == "GET"
    assert req.url == f"{KITSU_BASE}/anime"
    assert req.query_params == {
        "filter[season]": ["fall"],
        "filter[seasonYear]": ["2024"],
    }

    class FixedDecemberDate(date):
        @classmethod
        def today(cls) -> date:
            return cls(2026, 12, 13)

    monkeypatch.setattr(kitsu_module, "date", FixedDecemberDate)
    api.search.season()
    assert recorder.last_request.query_params == {
        "filter[season]": ["fall"],
        "filter[seasonYear]": ["2026"],
    }


def test_kitsu_search_season_invalid_raises(recorder: Any) -> None:
    api = KitsuAPI(recorder.client)
    with pytest.raises(ValueError, match="Season not one of"):
        api.search.season(season="monsoon", year=2025)
