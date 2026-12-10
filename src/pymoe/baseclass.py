from collections.abc import Mapping, MutableMapping
from typing import Any


class BaseAPI:
    def __init__(self, web_client: Any, base_url: str) -> None:
        self.web_client = web_client
        self.base_url = base_url

    def _merge_headers(
        self, custom_headers: Mapping[str, Any] | None = None
    ) -> MutableMapping[str, Any]:
        if custom_headers:
            temp = self.web_client.headers.copy()
            temp.update(custom_headers)
            return temp
        else:
            return self.web_client.headers.copy()
