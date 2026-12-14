from collections.abc import Mapping
from typing import Any

from pymoe.baseclass import BaseAPI


class GetEndpoints:
    def __init__(self, parent: "RanobeAPI") -> None:
        self.parent = parent

    def book(
        self, book_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(endpoint=f"book/{int(book_id)}", headers=headers)

    def series(
        self, series_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(endpoint=f"series/{int(series_id)}", headers=headers)

    def release(
        self, release_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(endpoint=f"release/{int(release_id)}", headers=headers)

    def staff(
        self, staff_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(endpoint=f"staff/{int(staff_id)}", headers=headers)

    def publisher(
        self, publisher_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(
            endpoint=f"publisher/{int(publisher_id)}", headers=headers
        )


class SearchEndpoints:
    def __init__(self, parent: "RanobeAPI") -> None:
        self.parent = parent

    @staticmethod
    def _build_params(
        query: str | None,
        options: Mapping[str, Any] | None,
        page: int,
        limit: int,
    ) -> dict[str, Any]:
        params: dict[str, Any] = dict(options) if options else {}
        params.update({"page": page, "limit": limit})
        if query:
            params["q"] = query
        return params

    def books(
        self,
        query: str | None = None,
        options: Mapping[str, Any] | None = None,
        page: int = 1,
        limit: int = 24,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        params = self._build_params(query, options, page, limit)
        return self.parent._get(endpoint="books", params=params, headers=headers)

    def series(
        self,
        query: str | None = None,
        options: Mapping[str, Any] | None = None,
        page: int = 1,
        limit: int = 24,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        params = self._build_params(query, options, page, limit)
        return self.parent._get(endpoint="series", params=params, headers=headers)

    def releases(
        self,
        query: str | None = None,
        options: Mapping[str, Any] | None = None,
        page: int = 1,
        limit: int = 24,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        params = self._build_params(query, options, page, limit)
        return self.parent._get(endpoint="releases", params=params, headers=headers)

    def staff(
        self,
        query: str | None = None,
        options: Mapping[str, Any] | None = None,
        page: int = 1,
        limit: int = 24,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        params = self._build_params(query, options, page, limit)
        return self.parent._get(endpoint="staff", params=params, headers=headers)

    def publishers(
        self,
        query: str | None = None,
        options: Mapping[str, Any] | None = None,
        page: int = 1,
        limit: int = 24,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        params = self._build_params(query, options, page, limit)
        return self.parent._get(endpoint="publishers", params=params, headers=headers)

    def tags(
        self,
        page: int = 1,
        limit: int = 24,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        params = self._build_params(None, None, page, limit)
        return self.parent._get(endpoint="tags", params=params, headers=headers)


class RanobeAPI(BaseAPI):
    def __init__(self, web_client: Any) -> None:
        super().__init__(web_client, "https://ranobedb.org/api/v0")
        self.apiheaders = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        self.get = GetEndpoints(self)
        self.search = SearchEndpoints(self)

    def _get(self, endpoint: str, **kwargs: Any) -> dict[str, Any]:
        url = f"{self.base_url}/{endpoint}"

        merged = self.apiheaders.copy()
        if kwargs.get("headers", False):
            merged.update(kwargs.get("headers"))

        response = self.web_client.get(
            url,
            headers=merged,
            params=kwargs.get("params", None),
        )
        response.raise_for_status()
        return response.json()
