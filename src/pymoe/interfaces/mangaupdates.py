from typing import Any

from pymoe.baseclass import BaseAPI


class GetEndpoints:
    def __init__(self, parent: "MangaupdatesAPI") -> None:
        self.parent = parent

    def manga(self, series_id: int) -> dict[str, Any]:
        return self.parent._get(endpoint=f"series/{int(series_id)}")

    def review(self, review_id: int) -> dict[str, Any]:
        return self.parent._get(endpoint=f"reviews/{int(review_id)}")

    def publisher(self, publisher_id: int) -> dict[str, Any]:
        return self.parent._get(endpoint=f"publishers/{int(publisher_id)}")

    def group(self, group_id: int) -> dict[str, Any]:
        return self.parent._get(endpoint=f"groups/{int(group_id)}")

    def author(self, author_id: int) -> dict[str, Any]:
        return self.parent._get(endpoint=f"authors/{int(author_id)}")

    def manga_release_feed(self, series_id: int) -> str:
        return self.parent._get(
            endpoint=f"series/{int(series_id)}/rss",
            headers={
                "Content-Type": "application/rss+xml",
                "Accept": "application/rss+xml"
            },
            raw_text=True
        )

    def releases_feed(self) -> str:
        return self.parent._get(
            endpoint="releases/rss",
            headers={
                "Content-Type": "application/rss+xml",
                "Accept": "application/rss+xml"
            },
            raw_text=True
        )

    def manga_by_author(self, author_id: int) -> dict[str, Any]:
        return self.parent._post(
            endpoint=f"authors/{int(author_id)}/series",
            json={"orderby": "title"}
        )

    def groups_by_manga(self, series_id: int) -> dict[str, Any]:
        return self.parent._get(endpoint=f"series/{int(series_id)}/groups")

    def genres(self) -> list[dict[str, Any]]:
        return self.parent._get(endpoint="genres")

class SearchEndpoints:
    def __init__(self, parent: "MangaupdatesAPI") -> None:
        self.parent = parent

    def series(
        self,
        title: str,
        options: dict[str, Any] | None = None,
        page: int = 1,
        per_page: int = 5,
    ) -> dict[str, Any]:
        data = options.copy() if options else {}
        data.update({"search": title, "page": page, "perpage": per_page})
        return self.parent._post(endpoint="series/search", json=data)

    def reviews(
        self,
        series_id: int,
        options: dict[str, Any] | None = None,
        page: int = 1,
        per_page: int = 5,
    ) -> dict[str, Any]:
        data = options.copy() if options else {}
        data.update({"series_id": int(series_id), "page": page, "perpage": per_page})
        return self.parent._post(endpoint="reviews/search", json=data)

    def publishers(
        self,
        title: str,
        options: dict[str, Any] | None = None,
        page: int = 1,
        per_page: int = 5,
    ) -> dict[str, Any]:
        data = options.copy() if options else {}
        data.update({"search": title, "page": page, "perpage": per_page})
        return self.parent._post(endpoint="publishers/search", json=data)

    def groups(
        self,
        title: str,
        options: dict[str, Any] | None = None,
        page: int = 1,
        per_page: int = 5,
    ) -> dict[str, Any]:
        data = options.copy() if options else {}
        data.update({"search": title, "page": page, "perpage": per_page})
        return self.parent._post(endpoint="groups/search", json=data)

    def authors(
        self,
        title: str,
        options: dict[str, Any] | None = None,
        page: int = 1,
        per_page: int = 5,
    ) -> dict[str, Any]:
        data = options.copy() if options else {}
        data.update({"search": title, "page": page, "perpage": per_page})
        return self.parent._post(endpoint="authors/search", json=data)

    def categories(
        self,
        title: str,
        options: dict[str, Any] | None = None,
        page: int = 1,
        per_page: int = 5,
    ) -> dict[str, Any]:
        data = options.copy() if options else {}
        data.update({"search": title, "page": page, "perpage": per_page})
        return self.parent._post(endpoint="categories/search", json=data)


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

        merged = None
        if kwargs.get("headers", False):
            merged = self._merge_headers(self.apiheaders)
            merged.update(kwargs.get("headers", {}))
        else:
            merged = self._merge_headers(self.apiheaders)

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

        merged = None
        if kwargs.get("headers", False):
            merged = self._merge_headers(self.apiheaders)
            merged.update(kwargs.get("headers", {}))
        else:
            merged = self._merge_headers(self.apiheaders)

        response = self.web_client.post(
            url,
            headers = merged,
            json = kwargs.get("json", None)
        )
        response.raise_for_status()
        return response.json()
