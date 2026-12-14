from typing import Any

import pytest

from pymoe.interfaces.mangaupdates import MangaupdatesAPI

MU_BASE = "https://api.mangaupdates.com/v1"


@pytest.mark.parametrize(
    ("method_name", "args", "expected_suffix"),
    [
        ("manga", (101,), "series/101"),
        ("review", (202,), "reviews/202"),
        ("publisher", (303,), "publishers/303"),
        ("group", (404,), "groups/404"),
        ("author", (505,), "authors/505"),
        ("groups_by_manga", (606,), "series/606/groups"),
        ("genres", (), "genres"),
    ],
)
def test_mangaupdates_get_json_endpoints(
    recorder: Any,
    method_name: str,
    args: tuple[Any, ...],
    expected_suffix: str,
) -> None:
    api = MangaupdatesAPI(recorder.client)
    result = getattr(api.get, method_name)(*args)

    req = recorder.last_request
    assert result == {"ok": True}
    assert req.method == "GET"
    assert req.url == f"{MU_BASE}/{expected_suffix}"


def test_mangaupdates_get_manga_by_author(recorder: Any) -> None:
    api = MangaupdatesAPI(recorder.client)
    result = api.get.manga_by_author(707)

    req = recorder.last_request
    assert result == {"ok": True}
    assert req.method == "POST"
    assert req.url == f"{MU_BASE}/authors/707/series"
    assert req.json == {"orderby": "title"}


@pytest.mark.parametrize(
    ("method_name", "args", "expected_suffix"),
    [
        ("manga_release_feed", (808,), "series/808/rss"),
        ("releases_feed", (), "releases/rss"),
    ],
)
def test_mangaupdates_rss_endpoints_and_headers(
    recorder: Any,
    method_name: str,
    args: tuple[Any, ...],
    expected_suffix: str,
) -> None:
    api = MangaupdatesAPI(recorder.client)

    text = getattr(api.get, method_name)(*args, headers={"X-Feed-Token": "abc"})
    req = recorder.last_request
    assert text == "<rss><channel/></rss>"
    assert req.method == "GET"
    assert req.url == f"{MU_BASE}/{expected_suffix}"
    assert req.headers.get_list("content-type") == ["application/rss+xml"]
    assert req.headers.get_list("accept") == ["application/rss+xml"]
    assert req.headers.get_list("x-feed-token") == ["abc"]

    # Explicit lowercase override replaces RSS Accept and keeps Content-Type
    getattr(api.get, method_name)(*args, headers={"accept": "application/xml"})
    override_req = recorder.last_request
    assert override_req.headers.get_list("accept") == ["application/xml"]
    assert override_req.headers.get_list("content-type") == ["application/rss+xml"]


@pytest.mark.parametrize(
    ("method_name", "first_arg", "expected_suffix", "expected_key"),
    [
        ("series", "Berserk", "series/search", "search"),
        ("reviews", 12345, "reviews/search", "series_id"),
        ("publishers", "Hakusensha", "publishers/search", "search"),
        ("groups", "Scans", "groups/search", "search"),
        ("authors", "Miura", "authors/search", "search"),
        ("categories", "Fantasy", "categories/search", "search"),
    ],
)
def test_mangaupdates_search_endpoints(
    recorder: Any,
    method_name: str,
    first_arg: Any,
    expected_suffix: str,
    expected_key: str,
) -> None:
    api = MangaupdatesAPI(recorder.client)
    options = {"orderby": "rating"}
    options_copy = options.copy()

    result = getattr(api.search, method_name)(
        first_arg, options=options, page=3, per_page=20
    )

    assert options == options_copy
    req = recorder.last_request
    assert result == {"ok": True}
    assert req.method == "POST"
    assert req.url == f"{MU_BASE}/{expected_suffix}"
    assert req.json == {
        "orderby": "rating",
        expected_key: first_arg,
        "page": 3,
        "perpage": 20,
    }
