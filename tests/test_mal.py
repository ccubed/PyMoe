from datetime import date
from typing import Any

import pytest

from pymoe.interfaces import mal as mal_module
from pymoe.interfaces.mal import MALAPI

MAL_BASE = "https://api.myanimelist.net/v2"
DEFAULT_ANIME_FIELDS = (
    "id,title,main_picture,alternative_titles,start_date,end_date,synopsis,mean,"
    "rank,nsfw,genres,media_type,status,num_episodes,start_season,broadcast,"
    "source,rating,studios,related_anime,related_manga"
)


def test_mal_get_anime(recorder: Any) -> None:
    api = MALAPI(recorder.client, client_id="cid-1")
    result = api.get.anime(5114)

    req = recorder.last_request
    assert result == {"ok": True}
    assert req.method == "GET"
    assert req.url == f"{MAL_BASE}/anime/5114"
    assert req.query_params == {
        "nsfw": ["true"],
        "fields": [DEFAULT_ANIME_FIELDS],
    }

    api.get.anime(5114, fields="id,title", nsfw=False)
    assert recorder.last_request.query_params == {
        "nsfw": ["false"],
        "fields": ["id,title"],
    }


def test_mal_search_anime(recorder: Any) -> None:
    api = MALAPI(recorder.client, client_id="cid-1")
    api.search.anime("Frieren")

    req = recorder.last_request
    assert req.method == "GET"
    assert req.url == f"{MAL_BASE}/anime"
    assert req.query_params == {
        "q": ["Frieren"],
        "limit": ["10"],
        "offset": ["0"],
        "nsfw": ["false"],
        "fields": [DEFAULT_ANIME_FIELDS],
    }

    api.search.anime("Frieren", fields="id,title", limit=25, offset=5, nsfw=True)
    assert recorder.last_request.query_params == {
        "q": ["Frieren"],
        "limit": ["25"],
        "offset": ["5"],
        "nsfw": ["true"],
        "fields": ["id,title"],
    }


def test_mal_search_season_explicit_and_default(
    recorder: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    api = MALAPI(recorder.client, client_id="cid-1")
    api.search.season(season="Winter!", year=2026, limit=20, offset=4, nsfw=True)

    req = recorder.last_request
    assert req.method == "GET"
    assert req.url == f"{MAL_BASE}/anime/season/2026/winter"
    assert req.query_params == {
        "sort": ["anime_score"],
        "limit": ["20"],
        "offset": ["4"],
        "fields": ["id,title,main_picture,alternative_titles,start_date,broadcast"],
        "nsfw": ["true"],
    }

    class FixedDecemberDate(date):
        @classmethod
        def today(cls) -> date:
            return cls(2026, 12, 13)

    monkeypatch.setattr(mal_module, "date", FixedDecemberDate)
    api.search.season()
    default_req = recorder.last_request
    assert default_req.url == f"{MAL_BASE}/anime/season/2026/fall"
    assert default_req.param("nsfw") == "false"


def test_mal_search_season_invalid_raises(recorder: Any) -> None:
    api = MALAPI(recorder.client, client_id="cid-1")
    with pytest.raises(ValueError, match="Season not one of"):
        api.search.season(season="autumn", year=2026)


def test_mal_client_id_from_initializer(recorder: Any) -> None:
    api = MALAPI(recorder.client, client_id="init-client-id")

    api.get.anime(1)
    assert recorder.last_request.headers.get_list("x-mal-client-id") == [
        "init-client-id"
    ]
    assert recorder.last_request.headers.get_list("accept") == ["application/json"]

    api.search.anime("Naruto")
    assert recorder.last_request.headers.get_list("x-mal-client-id") == [
        "init-client-id"
    ]

    api.search.season(season="spring", year=2025)
    assert recorder.last_request.headers.get_list("x-mal-client-id") == [
        "init-client-id"
    ]


def test_mal_client_id_from_custom_header(recorder: Any) -> None:
    api = MALAPI(recorder.client, client_id="init-client-id")

    api.get.anime(1, headers={"X-MAL-CLIENT-ID": "custom-client-id"})
    req = recorder.last_request
    assert req.headers.get_list("x-mal-client-id") == ["custom-client-id"]
    assert req.headers.get_list("accept") == ["application/json"]
    assert req.headers.get_list("content-type") == ["application/json"]

    # Subsequent call without custom header reverts to initializer client id
    api.get.anime(1)
    assert recorder.last_request.headers.get_list("x-mal-client-id") == [
        "init-client-id"
    ]


def test_mal_custom_header_overrides_initializer_client_id(recorder: Any) -> None:
    api = MALAPI(recorder.client, client_id="init-client-id")

    api.search.anime(
        "Naruto",
        headers={"x-mal-client-id": "override-client-id", "accept": "text/plain"},
    )
    req = recorder.last_request
    assert req.headers.get_list("x-mal-client-id") == ["override-client-id"]
    assert req.headers.get_list("accept") == ["text/plain"]

    api.search.anime("Naruto")
    next_req = recorder.last_request
    assert next_req.headers.get_list("x-mal-client-id") == ["init-client-id"]
    assert next_req.headers.get_list("accept") == ["application/json"]
