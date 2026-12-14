import inspect
from typing import Any

import pytest

from pymoe.interfaces.ranobe import RanobeAPI

RANOBE_BASE = "https://ranobedb.org/api/v0"


@pytest.mark.parametrize(
    ("method_name", "item_id", "expected_suffix"),
    [
        ("book", 42, "book/42"),
        ("series", 7, "series/7"),
        ("release", 99, "release/99"),
        ("staff", 195, "staff/195"),
        ("publisher", 41, "publisher/41"),
    ],
)
def test_ranobe_get_endpoints(
    recorder: Any,
    method_name: str,
    item_id: int,
    expected_suffix: str,
) -> None:
    api = RanobeAPI(recorder.client)
    result = getattr(api.get, method_name)(item_id)

    req = recorder.last_request
    assert result == {"ok": True}
    assert req.method == "GET"
    assert str(req.url) == f"{RANOBE_BASE}/{expected_suffix}"


@pytest.mark.parametrize(
    ("method_name", "expected_suffix", "options"),
    [
        (
            "books",
            "books",
            {"rl": ["en", "ja"], "rll": "or", "rf": ["print"], "staff": [195]},
        ),
        (
            "series",
            "series",
            {"pubStatus": "ongoing", "tagsInclude": [1, 2], "til": "and"},
        ),
        (
            "releases",
            "releases",
            {"minDate": "2025-01-01", "maxDate": "2025-12-31"},
        ),
        (
            "staff",
            "staff",
            {"lang": ["ja"], "sort": "Name asc"},
        ),
        (
            "publishers",
            "publishers",
            {"lang": ["en"], "sort": "Name desc"},
        ),
    ],
)
def test_ranobe_search_endpoints_with_query_and_options(
    recorder: Any,
    method_name: str,
    expected_suffix: str,
    options: dict[str, Any],
) -> None:
    api = RanobeAPI(recorder.client)
    options_copy = dict(options)

    result = getattr(api.search, method_name)(
        query="seishun buta yarou",
        options=options,
        page=2,
        limit=50,
    )

    assert options == options_copy
    req = recorder.last_request
    assert result == {"ok": True}
    assert req.method == "GET"
    assert f"{req.url.scheme}://{req.url.host}{req.url.path}" == (
        f"{RANOBE_BASE}/{expected_suffix}"
    )
    assert req.url.params["q"] == "seishun buta yarou"
    assert req.url.params["page"] == "2"
    assert req.url.params["limit"] == "50"
    for key, value in options.items():
        if isinstance(value, list):
            assert req.url.params.get_list(key) == [str(v) for v in value]
        else:
            assert req.url.params[key] == str(value)

    # Without query or options -> omits 'q' and uses defaults
    getattr(api.search, method_name)()
    default_req = recorder.last_request
    assert "q" not in default_req.url.params
    assert default_req.url.params["page"] == "1"
    assert default_req.url.params["limit"] == "24"


def test_ranobe_search_tags_only_accepts_page_limit_and_headers(
    recorder: Any,
) -> None:
    api = RanobeAPI(recorder.client)
    sig = inspect.signature(api.search.tags)
    assert list(sig.parameters) == ["page", "limit", "headers"]

    result = api.search.tags(page=3, limit=50)
    req = recorder.last_request
    assert result == {"ok": True}
    assert req.method == "GET"
    assert f"{req.url.scheme}://{req.url.host}{req.url.path}" == f"{RANOBE_BASE}/tags"
    assert dict(req.url.params) == {"page": "3", "limit": "50"}
    assert "q" not in req.url.params
