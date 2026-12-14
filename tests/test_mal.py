from datetime import date
from typing import Any

import pytest

from pymoe.interfaces.mal import MALAPI
from pymoe.utilities.helpers import whatseason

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
    assert (
        f"{req.url.scheme}://{req.url.host}{req.url.path}" == f"{MAL_BASE}/anime/5114"
    )
    assert dict(req.url.params) == {
        "nsfw": "true",
        "fields": DEFAULT_ANIME_FIELDS,
    }

    api.get.anime(5114, fields="id,title", nsfw=False)
    assert dict(recorder.last_request.url.params) == {
        "nsfw": "false",
        "fields": "id,title",
    }


def test_mal_search_anime(recorder: Any) -> None:
    api = MALAPI(recorder.client, client_id="cid-1")
    api.search.anime("Frieren")

    req = recorder.last_request
    assert req.method == "GET"
    assert f"{req.url.scheme}://{req.url.host}{req.url.path}" == f"{MAL_BASE}/anime"
    assert dict(req.url.params) == {
        "q": "Frieren",
        "limit": "10",
        "offset": "0",
        "nsfw": "false",
        "fields": DEFAULT_ANIME_FIELDS,
    }

    api.search.anime("Frieren", fields="id,title", limit=25, offset=5, nsfw=True)
    assert dict(recorder.last_request.url.params) == {
        "q": "Frieren",
        "limit": "25",
        "offset": "5",
        "nsfw": "true",
        "fields": "id,title",
    }


def test_mal_search_season_explicit_and_default(recorder: Any) -> None:
    api = MALAPI(recorder.client, client_id="cid-1")
    api.search.season(season="Winter!", year=2026, limit=20, offset=4, nsfw=True)

    req = recorder.last_request
    assert req.method == "GET"
    assert (
        f"{req.url.scheme}://{req.url.host}{req.url.path}"
        == f"{MAL_BASE}/anime/season/2026/winter"
    )
    assert dict(req.url.params) == {
        "sort": "anime_score",
        "limit": "20",
        "offset": "4",
        "fields": "id,title,main_picture,alternative_titles,start_date,broadcast",
        "nsfw": "true",
    }

    today = date.today()
    expected_season = whatseason(today.month).lower()
    api.search.season()
    default_req = recorder.last_request
    assert (
        f"{default_req.url.scheme}://{default_req.url.host}{default_req.url.path}"
        == f"{MAL_BASE}/anime/season/{today.year}/{expected_season}"
    )
    assert default_req.url.params["nsfw"] == "false"


def test_mal_search_season_invalid_raises(recorder: Any) -> None:
    api = MALAPI(recorder.client, client_id="cid-1")
    with pytest.raises(ValueError, match="Season not one of"):
        api.search.season(season="autumn", year=2026)


def test_mal_client_id_from_initializer(recorder: Any) -> None:
    api = MALAPI(recorder.client, client_id="init-client-id")

    api.get.anime(1)
    assert recorder.last_request.headers.get("x-mal-client-id") == "init-client-id"
    assert recorder.last_request.headers.get("accept") == "application/json"

    api.search.anime("Naruto")
    assert recorder.last_request.headers.get("x-mal-client-id") == "init-client-id"

    api.search.season(season="spring", year=2025)
    assert recorder.last_request.headers.get("x-mal-client-id") == "init-client-id"


def test_mal_client_id_from_custom_header(recorder: Any) -> None:
    api = MALAPI(recorder.client)
    assert "X-MAL-CLIENT-ID" not in api.apiheaders

    api.get.anime(1, headers={"X-MAL-CLIENT-ID": "custom-client-id"})
    req = recorder.last_request
    assert req.headers.get("x-mal-client-id") == "custom-client-id"
    assert req.headers.get("accept") == "application/json"
    assert req.headers.get("content-type") == "application/json"

    # Subsequent call without custom header must not retain previous custom client id
    api.get.anime(1)
    assert "x-mal-client-id" not in recorder.last_request.headers


def test_mal_custom_header_overrides_initializer_client_id(recorder: Any) -> None:
    api = MALAPI(recorder.client, client_id="init-client-id")

    api.search.anime("Naruto", headers={"X-MAL-CLIENT-ID": "override-client-id"})
    assert recorder.last_request.headers.get("x-mal-client-id") == "override-client-id"

    api.search.anime("Naruto")
    assert recorder.last_request.headers.get("x-mal-client-id") == "init-client-id"
