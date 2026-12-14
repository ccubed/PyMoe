from typing import Any

import pytest

from pymoe.interfaces.bakatsuki import BakatsukiAPI

BAKATSUKI_URL = "https://www.baka-tsuki.org/project/api.php"


@pytest.mark.parametrize(
    ("method_name", "category_prefix"),
    [
        ("light_novels", "Light_novel"),
        ("teasers", "Teaser"),
        ("web_novels", "Web_novel"),
    ],
)
def test_bakatsuki_endpoints_defaults(
    recorder: Any,
    method_name: str,
    category_prefix: str,
) -> None:
    api = BakatsukiAPI(recorder.client)
    result = getattr(api.get, method_name)()

    req = recorder.last_request
    assert result == {"ok": True}
    assert req.method == "GET"
    assert f"{req.url.scheme}://{req.url.host}{req.url.path}" == BAKATSUKI_URL
    assert dict(req.url.params) == {
        "action": "query",
        "list": "categorymembers",
        "cmtitle": f"Category:{category_prefix}_(English)",
        "cmtype": "page",
        "cmlimit": "500",
        "format": "json",
    }


@pytest.mark.parametrize(
    ("method_name", "category_prefix"),
    [
        ("light_novels", "Light_novel"),
        ("teasers", "Teaser"),
        ("web_novels", "Web_novel"),
    ],
)
def test_bakatsuki_endpoints_language_and_cmcontinue(
    recorder: Any,
    method_name: str,
    category_prefix: str,
) -> None:
    api = BakatsukiAPI(recorder.client)
    getattr(api.get, method_name)(language="Bahasa Indonesia", cmcontinue="page|123")

    req = recorder.last_request
    assert req.method == "GET"
    assert req.url.params["cmtitle"] == f"Category:{category_prefix}_(Bahasa_Indonesia)"
    assert req.url.params["cmcontinue"] == "page|123"
