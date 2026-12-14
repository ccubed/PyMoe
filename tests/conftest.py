from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import httpx
import pytest


@dataclass
class RequestRecorder:
    requests: list[httpx.Request] = field(default_factory=list)
    client: httpx.Client = field(init=False)
    _response_factory: Callable[[httpx.Request], httpx.Response] | None = None

    def __post_init__(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            self.requests.append(request)
            if self._response_factory is not None:
                return self._response_factory(request)
            if request.url.path.endswith("/rss"):
                return httpx.Response(200, text="<rss><channel/></rss>")
            return httpx.Response(200, json={"ok": True})

        self.client = httpx.Client(
            transport=httpx.MockTransport(handler),
            headers={"User-Agent": "pymoe-test/1.0"},
        )

    @property
    def last_request(self) -> httpx.Request:
        assert self.requests, "No HTTP requests were recorded"
        return self.requests[-1]

    def close(self) -> None:
        self.client.close()


@pytest.fixture
def recorder() -> Any:
    rec = RequestRecorder()
    try:
        yield rec
    finally:
        rec.close()
