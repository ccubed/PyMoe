from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import parse_qs, urlencode

import pytest


class FakeHeaders:
    """Case-insensitive header view matching requests/httpx override semantics.

    Request headers override client headers case-insensitively, while duplicate
    keys within request_headers itself are preserved so tests catch duplicates.
    """

    def __init__(
        self,
        client_headers: Mapping[str, Any] | None = None,
        request_headers: Mapping[str, Any] | None = None,
    ) -> None:
        self._items: list[tuple[str, str]] = []
        request_lower = {k.lower() for k in (request_headers or {})}
        for key, value in (client_headers or {}).items():
            if key.lower() not in request_lower:
                self._items.append((key, str(value)))
        for key, value in (request_headers or {}).items():
            self._items.append((key, str(value)))

    def get(self, key: str, default: str | None = None) -> str | None:
        values = self.get_list(key)
        return values[0] if values else default

    def get_list(self, key: str) -> list[str]:
        target = key.lower()
        return [v for k, v in self._items if k.lower() == target]

    def __contains__(self, key: object) -> bool:
        if not isinstance(key, str):
            return False
        return bool(self.get_list(key))


@dataclass
class RecordedRequest:
    method: str
    url: str
    headers: FakeHeaders
    raw_headers: Mapping[str, Any] | None = None
    params: Mapping[str, Any] | None = None
    json: Any = None

    @property
    def query_params(self) -> dict[str, list[str]]:
        if not self.params:
            return {}
        return parse_qs(urlencode(self.params, doseq=True), keep_blank_values=True)

    def param(self, key: str) -> str:
        return self.query_params[key][0]

    def param_list(self, key: str) -> list[str]:
        return self.query_params[key]


class FakeHTTPStatusError(Exception):
    pass


@dataclass
class FakeResponse:
    status_code: int = 200
    json_data: Any = field(default_factory=lambda: {"ok": True})
    text: str = ""

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise FakeHTTPStatusError(f"HTTP {self.status_code}")

    def json(self) -> Any:
        return self.json_data


class FakeClient:
    """Requests-compatible fake HTTP client for client-agnostic testing."""

    def __init__(
        self,
        headers: Mapping[str, Any] | None = None,
        response_factory: Callable[[RecordedRequest], FakeResponse] | None = None,
    ) -> None:
        self.headers: dict[str, Any] = dict(headers) if headers else {}
        self.requests: list[RecordedRequest] = []
        self._response_factory = response_factory

    def _record_and_respond(
        self,
        method: str,
        url: str,
        *,
        headers: Mapping[str, Any] | None = None,
        params: Mapping[str, Any] | None = None,
        json: Any = None,
    ) -> FakeResponse:
        recorded = RecordedRequest(
            method=method,
            url=url,
            headers=FakeHeaders(self.headers, headers),
            raw_headers=headers,
            params=params,
            json=json,
        )
        self.requests.append(recorded)
        if self._response_factory is not None:
            return self._response_factory(recorded)
        if url.endswith("/rss"):
            return FakeResponse(status_code=200, text="<rss><channel/></rss>")
        return FakeResponse(status_code=200, json_data={"ok": True})

    def get(
        self,
        url: str,
        *,
        headers: Mapping[str, Any] | None = None,
        params: Mapping[str, Any] | None = None,
    ) -> FakeResponse:
        return self._record_and_respond("GET", url, headers=headers, params=params)

    def post(
        self,
        url: str,
        *,
        headers: Mapping[str, Any] | None = None,
        params: Mapping[str, Any] | None = None,
        json: Any = None,
    ) -> FakeResponse:
        return self._record_and_respond(
            "POST", url, headers=headers, params=params, json=json
        )

    @property
    def last_request(self) -> RecordedRequest:
        assert self.requests, "No HTTP requests were recorded"
        return self.requests[-1]


@dataclass
class RequestRecorder:
    client: FakeClient = field(
        default_factory=lambda: FakeClient(headers={"User-Agent": "pymoe-test/1.0"})
    )

    @property
    def requests(self) -> list[RecordedRequest]:
        return self.client.requests

    @property
    def last_request(self) -> RecordedRequest:
        return self.client.last_request

    def set_response_factory(
        self, factory: Callable[[RecordedRequest], FakeResponse] | None
    ) -> None:
        self.client._response_factory = factory


@pytest.fixture
def recorder() -> RequestRecorder:
    return RequestRecorder()
