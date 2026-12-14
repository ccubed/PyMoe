from collections.abc import Callable
from typing import Any

import pytest

import pymoe
from pymoe import anilist, bakatsuki, kitsu, mal, mangaupdates, ranobe

EXPECTED_INTERFACES = {
    "anilist": anilist,
    "bakatsuki": bakatsuki,
    "kitsu": kitsu,
    "mal": mal,
    "mangaupdates": mangaupdates,
    "ranobe": ranobe,
}


def test_all_interfaces_reachable_and_exported() -> None:
    assert set(pymoe.__all__) == set(EXPECTED_INTERFACES)
    for name, module in EXPECTED_INTERFACES.items():
        assert getattr(pymoe, name) is module


@pytest.mark.parametrize(
    ("api_factory", "expected_get", "expected_search"),
    [
        (
            lambda client: anilist.AnilistAPI(client),
            {
                "anime",
                "streaming",
                "airing_schedule",
                "character",
                "staff",
                "studio",
                "manga",
            },
            {"season", "anime", "manga", "characters", "staff", "studios"},
        ),
        (
            lambda client: bakatsuki.BakatsukiAPI(client),
            {"light_novels", "teasers", "web_novels"},
            None,
        ),
        (
            lambda client: kitsu.KitsuAPI(client),
            {
                "character",
                "anime",
                "manga",
                "episode",
                "staff",
                "studio",
                "streaming",
            },
            {"manga", "anime", "characters", "season"},
        ),
        (
            lambda client: mal.MALAPI(client, client_id="test-client-id"),
            {"anime"},
            {"anime", "season"},
        ),
        (
            lambda client: mangaupdates.MangaupdatesAPI(client),
            {
                "manga",
                "review",
                "publisher",
                "group",
                "author",
                "manga_release_feed",
                "releases_feed",
                "manga_by_author",
                "groups_by_manga",
                "genres",
            },
            {"series", "reviews", "publishers", "groups", "authors", "categories"},
        ),
        (
            lambda client: ranobe.RanobeAPI(client),
            {"book", "series", "release", "staff", "publisher"},
            {"books", "series", "releases", "staff", "publishers", "tags"},
        ),
    ],
    ids=["anilist", "bakatsuki", "kitsu", "mal", "mangaupdates", "ranobe"],
)
def test_interface_endpoints_available(
    recorder: Any,
    api_factory: Callable[[Any], Any],
    expected_get: set[str],
    expected_search: set[str] | None,
) -> None:
    api = api_factory(recorder.client)

    actual_get = {
        name
        for name in dir(api.get)
        if not name.startswith("_") and callable(getattr(api.get, name))
    }
    assert actual_get == expected_get

    if expected_search is None:
        assert not hasattr(api, "search")
    else:
        actual_search = {
            name
            for name in dir(api.search)
            if not name.startswith("_") and callable(getattr(api.search, name))
        }
        assert actual_search == expected_search


@pytest.mark.parametrize(
    ("api_factory", "invoke", "expected_apiheaders"),
    [
        (
            lambda client: anilist.AnilistAPI(client),
            lambda api, headers: api.get.anime(1, headers=headers),
            {"content-type": "application/json", "accept": "application/json"},
        ),
        (
            lambda client: bakatsuki.BakatsukiAPI(client),
            lambda api, headers: api.get.light_novels(headers=headers),
            {},
        ),
        (
            lambda client: kitsu.KitsuAPI(client),
            lambda api, headers: api.get.anime(1, headers=headers),
            {
                "content-type": "application/vnd.api+json",
                "accept": "application/vnd.api+json",
            },
        ),
        (
            lambda client: mal.MALAPI(client, client_id="test-client-id"),
            lambda api, headers: api.get.anime(1, headers=headers),
            {
                "content-type": "application/json",
                "accept": "application/json",
                "x-mal-client-id": "test-client-id",
            },
        ),
        (
            lambda client: mangaupdates.MangaupdatesAPI(client),
            lambda api, headers: api.get.manga(1, headers=headers),
            {"content-type": "application/json", "accept": "application/json"},
        ),
        (
            lambda client: mangaupdates.MangaupdatesAPI(client),
            lambda api, headers: api.search.series("Naruto", headers=headers),
            {"content-type": "application/json", "accept": "application/json"},
        ),
        (
            lambda client: mangaupdates.MangaupdatesAPI(client),
            lambda api, headers: api.get.releases_feed(headers=headers),
            {"content-type": "application/rss+xml", "accept": "application/rss+xml"},
        ),
        (
            lambda client: ranobe.RanobeAPI(client),
            lambda api, headers: api.get.book(1, headers=headers),
            {"content-type": "application/json", "accept": "application/json"},
        ),
    ],
    ids=[
        "anilist",
        "bakatsuki",
        "kitsu",
        "mal",
        "mangaupdates-get",
        "mangaupdates-post",
        "mangaupdates-rss",
        "ranobe",
    ],
)
def test_custom_headers_preserve_apiheaders_and_do_not_leak(
    recorder: Any,
    api_factory: Callable[[Any], Any],
    invoke: Callable[[Any, dict[str, str] | None], Any],
    expected_apiheaders: dict[str, str],
) -> None:
    api = api_factory(recorder.client)
    original_apiheaders = api.apiheaders.copy()

    invoke(api, {"X-Custom-Header": "custom-value", "Authorization": "Bearer tok"})
    req = recorder.last_request

    assert type(req.raw_headers) is dict
    assert req.headers.get("x-custom-header") == "custom-value"
    assert req.headers.get("authorization") == "Bearer tok"
    assert req.headers.get("user-agent") == "pymoe-test/1.0"
    for key, value in expected_apiheaders.items():
        assert req.headers.get(key) == value

    # apiheaders must not be mutated and custom headers must not leak
    assert api.apiheaders == original_apiheaders

    invoke(api, None)
    next_req = recorder.last_request
    assert "x-custom-header" not in next_req.headers
    assert "authorization" not in next_req.headers
    for key, value in expected_apiheaders.items():
        assert next_req.headers.get(key) == value


@pytest.mark.parametrize(
    ("api_factory", "invoke", "expected_default_accept", "expected_default_ct"),
    [
        (
            lambda client: anilist.AnilistAPI(client),
            lambda api, headers: api.get.anime(1, headers=headers),
            "application/json",
            "application/json",
        ),
        (
            lambda client: bakatsuki.BakatsukiAPI(client),
            lambda api, headers: api.get.light_novels(headers=headers),
            "text/plain",
            "text/plain",
        ),
        (
            lambda client: kitsu.KitsuAPI(client),
            lambda api, headers: api.get.anime(1, headers=headers),
            "application/vnd.api+json",
            "application/vnd.api+json",
        ),
        (
            lambda client: mal.MALAPI(client, client_id="init-client-id"),
            lambda api, headers: api.get.anime(1, headers=headers),
            "application/json",
            "application/json",
        ),
        (
            lambda client: mangaupdates.MangaupdatesAPI(client),
            lambda api, headers: api.get.manga(1, headers=headers),
            "application/json",
            "application/json",
        ),
        (
            lambda client: mangaupdates.MangaupdatesAPI(client),
            lambda api, headers: api.search.series("Naruto", headers=headers),
            "application/json",
            "application/json",
        ),
        (
            lambda client: mangaupdates.MangaupdatesAPI(client),
            lambda api, headers: api.get.releases_feed(headers=headers),
            "application/rss+xml",
            "application/rss+xml",
        ),
        (
            lambda client: ranobe.RanobeAPI(client),
            lambda api, headers: api.get.book(1, headers=headers),
            "application/json",
            "application/json",
        ),
    ],
    ids=[
        "anilist",
        "bakatsuki",
        "kitsu",
        "mal",
        "mangaupdates-get",
        "mangaupdates-post",
        "mangaupdates-rss",
        "ranobe",
    ],
)
def test_header_inheritance_precedence(
    recorder: Any,
    api_factory: Callable[[Any], Any],
    invoke: Callable[[Any, dict[str, str] | None], Any],
    expected_default_accept: str,
    expected_default_ct: str,
) -> None:
    """Verify precedence: client headers < apiheaders (< endpoint defaults) < custom."""
    recorder.client.headers = {
        "User-Agent": "pymoe-test/1.0",
        "Accept": "text/plain",
        "Content-Type": "text/plain",
        "X-Shared": "from-client",
        "X-MAL-CLIENT-ID": "from-client",
    }
    api = api_factory(recorder.client)

    # 1. apiheaders (and endpoint defaults) override conflicting client headers
    invoke(api, None)
    req1 = recorder.last_request
    assert type(req1.raw_headers) is dict
    assert req1.headers.get_list("accept") == [expected_default_accept]
    assert req1.headers.get_list("content-type") == [expected_default_ct]
    assert req1.headers.get_list("x-shared") == ["from-client"]
    assert req1.headers.get_list("user-agent") == ["pymoe-test/1.0"]
    if isinstance(api, mal.MALAPI):
        assert req1.headers.get_list("x-mal-client-id") == ["init-client-id"]

    # 2. custom headers override both apiheaders and client headers
    #    even when header casing differs (no duplicate headers sent)
    custom = {
        "accept": "application/x-custom",
        "x-shared": "from-custom",
        "x-mal-client-id": "from-custom",
    }
    invoke(api, custom)
    req2 = recorder.last_request
    assert type(req2.raw_headers) is dict
    assert req2.headers.get_list("accept") == ["application/x-custom"]
    assert req2.headers.get_list("x-shared") == ["from-custom"]
    assert req2.headers.get_list("x-mal-client-id") == ["from-custom"]
    assert req2.headers.get_list("content-type") == [expected_default_ct]
    assert req2.headers.get_list("user-agent") == ["pymoe-test/1.0"]

    # 3. subsequent call reverts cleanly without mutating client or apiheaders
    invoke(api, None)
    req3 = recorder.last_request
    assert req3.headers.get_list("accept") == [expected_default_accept]
    assert req3.headers.get_list("x-shared") == ["from-client"]
    if isinstance(api, mal.MALAPI):
        assert req3.headers.get_list("x-mal-client-id") == ["init-client-id"]
    else:
        assert req3.headers.get_list("x-mal-client-id") == ["from-client"]


def test_stateless_requests_module_style_client_works() -> None:
    """Interfaces work with a bare requests-module-style client (no .headers)."""
    calls: list[dict[str, Any]] = []

    class DummyResponse:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict[str, Any]:
            return {"ok": True}

    class StatelessClient:
        def get(self, url: str, **kwargs: Any) -> DummyResponse:
            calls.append({"method": "GET", "url": url, **kwargs})
            return DummyResponse()

        def post(self, url: str, **kwargs: Any) -> DummyResponse:
            calls.append({"method": "POST", "url": url, **kwargs})
            return DummyResponse()

    client = StatelessClient()
    assert not hasattr(client, "headers")

    anilist.AnilistAPI(client).get.anime(1, headers={"accept": "text/plain"})
    mal.MALAPI(client, client_id="cid").get.anime(
        1, headers={"x-mal-client-id": "override"}
    )

    assert len(calls) == 2
    assert calls[0]["headers"] == {
        "Content-Type": "application/json",
        "accept": "text/plain",
    }
    assert calls[1]["headers"] == {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "x-mal-client-id": "override",
    }
