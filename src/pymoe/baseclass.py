from collections.abc import Mapping
from typing import Any


class ServerError(Exception):
    def __init__(self, content: Any) -> None:
        self.content = content
        super().__init__(content)


class BaseAPI:
    ServerError = ServerError

    def __init__(self, web_client: Any, base_url: str) -> None:
        self.web_client = web_client
        self.base_url = base_url

    @staticmethod
    def merge_headers(*mappings: Mapping[str, Any] | None) -> dict[str, Any]:
        merged: dict[str, Any] = {}
        key_map: dict[str, str] = {}
        for mapping in mappings:
            if not mapping:
                continue
            for key, value in mapping.items():
                lower = key.lower()
                if lower in key_map:
                    del merged[key_map[lower]]
                merged[key] = value
                key_map[lower] = key
        return merged
