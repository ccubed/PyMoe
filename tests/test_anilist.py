import json
from datetime import date
from typing import Any

import pytest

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
from pymoe.utilities.helpers import whatseason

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
    assert str(req.url) == ANILIST_URL
    assert json.loads(req.content) == {
        "query": expected_query,
        "variables": {"id": item_id},
    }


def test_anilist_get_airing_schedule(recorder: Any) -> None:
    api = AnilistAPI(recorder.client)

    api.get.airing_schedule(21)
    req = recorder.last_request
    assert req.method == "POST"
    assert str(req.url) == ANILIST_URL
    assert json.loads(req.content) == {
        "query": GET_ANIMEAIRINGSCHEDULE_QUERY,
        "variables": {"id": 21, "page": 1, "perPage": 24},
    }

    api.get.airing_schedule(21, page=2, per_page=10)
    assert json.loads(recorder.last_request.content) == {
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
    assert str(req.url) == ANILIST_URL
    assert json.loads(req.content) == {
        "query": expected_query,
        "variables": {"query": term, "page": 2, "perPage": 10},
    }


def test_anilist_search_season_explicit_and_default(recorder: Any) -> None:
    api = AnilistAPI(recorder.client)

    api.search.season(season="spring", year=2025, page=2, per_page=15)
    req = recorder.last_request
    assert req.method == "POST"
    assert str(req.url) == ANILIST_URL
    assert json.loads(req.content) == {
        "query": SEARCH_ANIMESEASON_QUERY,
        "variables": {
            "season": "SPRING",
            "seasonYear": 2025,
            "page": 2,
            "perPage": 15,
        },
    }

    today = date.today()
    api.search.season()
    assert json.loads(recorder.last_request.content) == {
        "query": SEARCH_ANIMESEASON_QUERY,
        "variables": {
            "season": whatseason(today.month).upper(),
            "seasonYear": today.year,
            "page": 1,
            "perPage": 3,
        },
    }
