from collections.abc import Mapping
from datetime import date
from typing import Any

from pymoe.baseclass import BaseAPI
from pymoe.utilities.helpers import whatseason


class GetEndpoints:
    def __init__(self, parent: "KitsuAPI") -> None:
        self.parent = parent

    def character(
        self, item_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(
            endpoint=f"characters/{int(item_id)}",
            headers=headers,
        )

    def anime(
        self, item_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(
            endpoint=f"anime/{int(item_id)}",
            headers=headers,
        )

    def manga(
        self, item_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(
            endpoint=f"manga/{int(item_id)}",
            headers=headers,
        )

    def episode(
        self, item_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(
            endpoint=f"episodes/{int(item_id)}",
            headers=headers,
        )

    def staff(
        self, item_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(
            endpoint=f"media-staff/{int(item_id)}/person",
            headers=headers,
        )

    def studio(
        self, item_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(
            endpoint=f"anime-productions/{int(item_id)}/producer",
            headers=headers,
        )

    def streaming(
        self, item_id: int, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(
            endpoint=f"anime/{int(item_id)}/streaming-links",
            headers=headers,
        )

class SearchEndpoints:
    def __init__(self, parent: "KitsuAPI") -> None:
        self.parent = parent

    def manga(
        self, term: str, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(
            endpoint="manga",
            params={
                "filter[text]": term
            },
            headers=headers,
        )

    def anime(
        self, term: str, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(
            endpoint="anime",
            params={
                "filter[text]": term
            },
            headers=headers,
        )

    def characters(
        self, term: str, headers: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self.parent._get(
            endpoint="characters",
            params={
                "filter[name]": term
            },
            headers=headers,
        )

    def season(
        self,
        season: str | None = None,
        year: int | None = None,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        myseason = whatseason(date.today().month).lower() if season is None else season.lower()
        if season is not None:
            myseason = "".join(char for char in myseason if char.isalpha())
            if myseason not in ["winter", "spring", "summer", "fall"]:
                raise ValueError("Season not one of Winter, Spring, Summer, Fall.")
        
        myyear = date.today().year if year is None else int(year)
        
        return self.parent._get(
            endpoint="anime",
            params={
                "filter[season]": myseason,
                "filter[seasonYear]": myyear
            },
            headers=headers,
        )

class KitsuAPI(BaseAPI):
    def __init__(self, web_client: Any) -> None:
        super().__init__(web_client, "https://kitsu.app/api/edge")
        self.apiheaders = {
            "Content-Type": "application/vnd.api+json",
            "Accept": "application/vnd.api+json"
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
            headers = merged,
            params = kwargs.get("params", None)
        )
        response.raise_for_status()
        return response.json()