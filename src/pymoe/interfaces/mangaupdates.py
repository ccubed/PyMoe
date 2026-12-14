from collections.abc import Mapping
from typing import Any

from pymoe.baseclass import BaseAPI


class GetEndpoints:
    def __init__(self, parent: "MangaupdatesAPI") -> None:
        self.parent = parent

    def manga(
        self, series_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(endpoint=f"series/{int(series_id)}", headers=headers)

    def review(
        self, review_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(endpoint=f"reviews/{int(review_id)}", headers=headers)

    def publisher(
        self, publisher_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(
            endpoint=f"publishers/{int(publisher_id)}", headers=headers
        )

    def group(
        self, group_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(endpoint=f"groups/{int(group_id)}", headers=headers)

    def author(
        self, author_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(endpoint=f"authors/{int(author_id)}", headers=headers)

    def manga_release_feed(
        self, series_id: int, headers: Mapping[str, Any] | None = None
    ) -> str:
        request_headers: dict[str, Any] = {
            "Content-Type": "application/rss+xml",
            "Accept": "application/rss+xml",
        }
        if headers:
            request_headers.update(headers)
        return self.parent._get(
            endpoint=f"series/{int(series_id)}/rss",
            headers=request_headers,
            raw_text=True,
        )

    def releases_feed(self, headers: Mapping[str, Any] | None = None) -> str:
        request_headers: dict[str, Any] = {
            "Content-Type": "application/rss+xml",
            "Accept": "application/rss+xml",
        }
        if headers:
            request_headers.update(headers)
        return self.parent._get(
            endpoint="releases/rss",
            headers=request_headers,
            raw_text=True,
        )

    def manga_by_author(
        self, author_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._post(
            endpoint=f"authors/{int(author_id)}/series",
            json={"orderby": "title"},
            headers=headers,
        )

    def groups_by_manga(
        self, series_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(
            endpoint=f"series/{int(series_id)}/groups", headers=headers
        )

    def genres(self, headers: Mapping[str, Any] | None = None) -> list[dict[str, Any]]:
        return self.parent._get(endpoint="genres", headers=headers)

class SearchEndpoints:
    def __init__(self, parent: "MangaupdatesAPI") -> None:
        self.parent = parent

    def series(
        self,
        title: str,
        options: dict[str, Any] | None = None,
        page: int = 1,
        per_page: int = 5,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        data = options.copy() if options else {}
        data.update({"search": title, "page": page, "perpage": per_page})
        return self.parent._post(endpoint="series/search", json=data, headers=headers)

    def reviews(
        self,
        series_id: int,
        options: dict[str, Any] | None = None,
        page: int = 1,
        per_page: int = 5,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        data = options.copy() if options else {}
        data.update({"series_id": int(series_id), "page": page, "perpage": per_page})
        return self.parent._post(endpoint="reviews/search", json=data, headers=headers)

    def publishers(
        self,
        title: str,
        options: dict[str, Any] | None = None,
        page: int = 1,
        per_page: int = 5,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        data = options.copy() if options else {}
        data.update({"search": title, "page": page, "perpage": per_page})
        return self.parent._post(
            endpoint="publishers/search", json=data, headers=headers
        )

    def groups(
        self,
        title: str,
        options: dict[str, Any] | None = None,
        page: int = 1,
        per_page: int = 5,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        data = options.copy() if options else {}
        data.update({"search": title, "page": page, "perpage": per_page})
        return self.parent._post(endpoint="groups/search", json=data, headers=headers)

    def authors(
        self,
        title: str,
        options: dict[str, Any] | None = None,
        page: int = 1,
        per_page: int = 5,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        data = options.copy() if options else {}
        data.update({"search": title, "page": page, "perpage": per_page})
        return self.parent._post(endpoint="authors/search", json=data, headers=headers)

    def categories(
        self,
        title: str,
        options: dict[str, Any] | None = None,
        page: int = 1,
        per_page: int = 5,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        data = options.copy() if options else {}
        data.update({"search": title, "page": page, "perpage": per_page})
        return self.parent._post(
            endpoint="categories/search", json=data, headers=headers
        )


class MangaupdatesAPI(BaseAPI):
    def __init__(self, web_client: Any) -> None:
        super().__init__(web_client, "https://api.mangaupdates.com/v1")
        self.apiheaders = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        self.get = GetEndpoints(self)
        self.search = SearchEndpoints(self)

    def _get(self, endpoint: str, **kwargs: Any) -> Any:
        url = f"{self.base_url}/{endpoint}"

        merged = self.apiheaders.copy()
        if kwargs.get("headers", False):
            merged.update(kwargs.get("headers"))

        response = self.web_client.get(
            url,
            headers = merged,
            params = kwargs.get("params", None)
        )
        if kwargs.get("raw_text", False):
            response.raise_for_status()
            return response.text
        response.raise_for_status()
        return response.json()

    def _post(self, endpoint: str, **kwargs: Any) -> dict[str, Any]:
        url = f"{self.base_url}/{endpoint}"

        merged = self.apiheaders.copy()
        if kwargs.get("headers", False):
            merged.update(kwargs.get("headers"))

        response = self.web_client.post(
            url,
            headers = merged,
            json = kwargs.get("json", None)
        )
        response.raise_for_status()
        return response.json()
