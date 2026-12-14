from datetime import date
from typing import Any

import pytest

from pymoe.baseclass import BaseAPI, ServerError
from pymoe.interfaces import anilist as anilist_module
from pymoe.interfaces.anilist import AnilistAPI
from pymoe.utilities.anilist_queries import (
    GET_ANIME_QUERY,
    GET_ANIMEAIRINGSCHEDULE_QUERY,
    GET_ANIMESTREAMING_QUERY,
    GET_CHARACTER_QUERY,
    GET_MANGA_QUERY,
    GET_STAFF_QUERY,
    GET_STUDIO_QUERY,
    SEARCH_ANIME_QUERY,
    SEARCH_ANIMESEASON_QUERY,
    SEARCH_CHARACTER_QUERY,
    SEARCH_MANGA_QUERY,
    SEARCH_STAFF_QUERY,
    SEARCH_STUDIO_QUERY,
)

ANILIST_URL = "https://graphql.anilist.co"


@pytest.mark.parametrize(
    ("method_name", "item_id", "expected_query"),
    [
        ("anime", 1, GET_ANIME_QUERY),
        ("streaming", 2, GET_ANIMESTREAMING_QUERY),
        ("character", 3, GET_CHARACTER_QUERY),
        ("staff", 4, GET_STAFF_QUERY),
        ("studio", 5, GET_STUDIO_QUERY),
        ("manga", 6, GET_MANGA_QUERY),
    ],
    ids=["anime", "streaming", "character", "staff", "studio", "manga"],
)
def test_anilist_get_by_id_endpoints(
    recorder: Any,
    method_name: str,
    item_id: int,
    expected_query: str,
) -> None:
    api = AnilistAPI(recorder.client)
    result = getattr(api.get, method_name)(item_id)

    req = recorder.last_request
    assert result == {"ok": True}
    assert req.method == "POST"
    assert req.url == ANILIST_URL
    assert req.json == {
        "query": expected_query,
        "variables": {"id": item_id},
    }


def test_anilist_get_airing_schedule(recorder: Any) -> None:
    api = AnilistAPI(recorder.client)

    api.get.airing_schedule(21)
    req = recorder.last_request
    assert req.method == "POST"
    assert req.url == ANILIST_URL
    assert req.json == {
        "query": GET_ANIMEAIRINGSCHEDULE_QUERY,
        "variables": {"id": 21, "page": 1, "perPage": 24},
    }

    api.get.airing_schedule(21, page=2, per_page=10)
    assert recorder.last_request.json == {
        "query": GET_ANIMEAIRINGSCHEDULE_QUERY,
        "variables": {"id": 21, "page": 2, "perPage": 10},
    }


@pytest.mark.parametrize(
    ("method_name", "term", "expected_query"),
    [
        ("anime", "Cowboy Bebop", SEARCH_ANIME_QUERY),
        ("manga", "Berserk", SEARCH_MANGA_QUERY),
        ("characters", "Spike", SEARCH_CHARACTER_QUERY),
        ("staff", "Watanabe", SEARCH_STAFF_QUERY),
        ("studios", "Bones", SEARCH_STUDIO_QUERY),
    ],
    ids=["anime", "manga", "characters", "staff", "studios"],
)
def test_anilist_search_endpoints(
    recorder: Any,
    method_name: str,
    term: str,
    expected_query: str,
) -> None:
    api = AnilistAPI(recorder.client)
    getattr(api.search, method_name)(term, page=2, per_page=10)

    req = recorder.last_request
    assert req.method == "POST"
    assert req.url == ANILIST_URL
    assert req.json == {
        "query": expected_query,
        "variables": {"query": term, "page": 2, "perPage": 10},
    }


def test_anilist_search_season_explicit_and_default(
    recorder: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert "type: ANIME" in SEARCH_ANIMESEASON_QUERY
    api = AnilistAPI(recorder.client)

    api.search.season(season="  Spring! ", year=2025, page=2, per_page=15)
    req = recorder.last_request
    assert req.method == "POST"
    assert req.url == ANILIST_URL
    assert req.json == {
        "query": SEARCH_ANIMESEASON_QUERY,
        "variables": {
            "season": "SPRING",
            "seasonYear": 2025,
            "page": 2,
            "perPage": 15,
        },
    }

    class FixedDecemberDate(date):
        @classmethod
        def today(cls) -> date:
            return cls(2026, 12, 13)

    monkeypatch.setattr(anilist_module, "date", FixedDecemberDate)
    api.search.season()
    assert recorder.last_request.json == {
        "query": SEARCH_ANIMESEASON_QUERY,
        "variables": {
            "season": "FALL",
            "seasonYear": 2026,
            "page": 1,
            "perPage": 3,
        },
    }


def test_anilist_search_season_invalid_raises(recorder: Any) -> None:
    api = AnilistAPI(recorder.client)
    with pytest.raises(ValueError, match="Season not one of"):
        api.search.season(season="autumn", year=2026)


def test_anilist_graphql_errors_on_200_raises_server_error(recorder: Any) -> None:
    error_payload = {
        "data": {"Media": None},
        "errors": [{"message": "Not Found.", "status": 404}],
    }

    class ErrorResponse:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict[str, Any]:
            return error_payload

    recorder.set_response_factory(lambda _req: ErrorResponse())
    api = AnilistAPI(recorder.client)

    with pytest.raises(ServerError) as exc_info:
        api.get.anime(999999999)

    assert isinstance(exc_info.value, BaseAPI.ServerError)
    assert exc_info.value.content == error_payload
