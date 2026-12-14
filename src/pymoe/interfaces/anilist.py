from collections.abc import Mapping
from datetime import date
from typing import Any

from pymoe.baseclass import BaseAPI
from pymoe.utilities.anilist_queries import (
    # ANIME ENDPOINTS
    GET_ANIME_QUERY,
    GET_ANIMEAIRINGSCHEDULE_QUERY,
    GET_ANIMESTREAMING_QUERY,
    # SHARED ENDPOINTS
    GET_CHARACTER_QUERY,
    # MANGA ENDPOINTS
    GET_MANGA_QUERY,
    GET_STAFF_QUERY,
    GET_STUDIO_QUERY,
    SEARCH_ANIME_QUERY,
    SEARCH_ANIMESEASON_QUERY,
    SEARCH_CHARACTER_QUERY,
    SEARCH_MANGA_QUERY,
    SEARCH_STAFF_QUERY,
    SEARCH_STUDIO_QUERY,
)
from pymoe.utilities.helpers import whatseason


class GetEndpoints:
    def __init__(self, parent: "AnilistAPI") -> None:
        self.parent = parent

    # ANIME
    def anime(
        self, item_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._post(
            headers=headers,
            data = {
                "query": GET_ANIME_QUERY,
                "variables": {
                    "id": item_id
                }
            }
        )

    def streaming(
        self, item_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._post(
            headers=headers,
            data = {
                "query": GET_ANIMESTREAMING_QUERY,
                "variables": {
                    "id": item_id
                }
            }
        )

    def airing_schedule(
        self,
        item_id: int,
        page: int = 1,
        per_page: int = 24,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        return self.parent._post(
            headers=headers,
            data = {
                "query": GET_ANIMEAIRINGSCHEDULE_QUERY,
                "variables": {
                    "id": item_id,
                    "page": page,
                    "perPage": per_page
                }
            }
        )

    # SHARED
    def character(
        self, item_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._post(
            headers=headers,
            data = {
                "query": GET_CHARACTER_QUERY,
                "variables": {
                    "id": item_id
                }
            }
        )

    def staff(
        self, item_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._post(
            headers=headers,
            data = {
                "query": GET_STAFF_QUERY,
                "variables":{
                    "id": item_id
                }
            }
        )

    def studio(
        self, item_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._post(
            headers=headers,
            data = {
                "query": GET_STUDIO_QUERY,
                "variables": {
                    "id": item_id
                }
            }
        )

    # MANGA
    def manga(
        self, item_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._post(
            headers=headers,
            data = {
                "query": GET_MANGA_QUERY,
                "variables": {
                    "id": item_id
                }
            }
        )


class SearchEndpoints:
    def __init__(self, parent: "AnilistAPI") -> None:
        self.parent = parent

    # ANIME
    def season(
        self,
        season: str | None = None,
        year: int | None = None,
        page: int = 1,
        per_page: int = 3,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        myseason = whatseason(date.today().month).upper() if season is None else season.upper()
        myyear = date.today().year if year is None else year

        if season is not None:
            myseason = "".join(char for char in myseason if char.isalpha())
            if myseason.lower() not in ["winter", "spring", "summer", "fall"]:
                raise ValueError("Season not one of Winter, Spring, Summer, Fall.")

        return self.parent._post(
            headers=headers,
            data = {
                "query": SEARCH_ANIMESEASON_QUERY,
                "variables":{
                    "season": myseason,
                    "seasonYear": myyear,
                    "page": page,
                    "perPage": per_page
                }
            }
        )

    def anime(
        self,
        term: str,
        page: int = 1,
        per_page: int = 3,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        return self.parent._post(
            headers=headers,
            data = {
                "query": SEARCH_ANIME_QUERY,
                "variables": {
                    "query": term,
                    "page": page,
                    "perPage": per_page
                }
            }
        )

    # MANGA
    def manga(
        self,
        term: str,
        page: int = 1,
        per_page: int = 3,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        return self.parent._post(
            headers=headers,
            data = {
                "query": SEARCH_MANGA_QUERY,
                "variables": {
                    "query": term,
                    "page": page,
                    "perPage": per_page
                }
            }
        )

    # SHARED
    def characters(
        self,
        term: str,
        page: int = 1,
        per_page: int = 3,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        return self.parent._post(
            headers=headers,
            data = {
                "query": SEARCH_CHARACTER_QUERY,
                "variables": {
                    "query": term,
                    "page": page,
                    "perPage": per_page
                }
            }
        )

    def staff(
        self,
        term: str,
        page: int = 1,
        per_page: int = 3,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        return self.parent._post(
            headers=headers,
            data = {
                "query": SEARCH_STAFF_QUERY,
                "variables": {
                    "query": term,
                    "page": page,
                    "perPage": per_page
                }
            }
        )

    def studios(
        self,
        term: str,
        page: int = 1,
        per_page: int = 3,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        return self.parent._post(
            headers=headers,
            data = {
                "query": SEARCH_STUDIO_QUERY,
                "variables": {
                    "query": term,
                    "page": page,
                    "perPage": per_page
                }
            }
        )


class AnilistAPI(BaseAPI):
    def __init__(self, web_client: Any) -> None:
        super().__init__(web_client, "https://graphql.anilist.co")
        self.apiheaders = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        self.get = GetEndpoints(self)
        self.search = SearchEndpoints(self)

    def _post(self, **kwargs: Any) -> dict[str, Any]:
        url = self.base_url

        merged = self.merge_headers(self.apiheaders, kwargs.get("headers"))

        response = self.web_client.post(
            url,
            headers = merged,
            json = kwargs.get("data")
        )
        response.raise_for_status()

        content = response.json()

        if "errors" in content:
            raise self.ServerError(content)

        return content
