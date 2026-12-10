from datetime import date
from typing import Any

from pymoe.baseclass import BaseAPI
from pymoe.utilities.helpers import whatseason


class GetEndpoints:
    def __init__(self, parent: "KitsuAPI") -> None:
        self.parent = parent

    def character(self, item_id: int) -> dict[str, Any]:
        return self.parent._get(
            endpoint = f"characters/{int(item_id)}"
        )

    def anime(self, item_id: int) -> dict[str, Any]:
        return self.parent._get(
            endpoint = f"anime/{int(item_id)}"
        )

    def manga(self, item_id: int) -> dict[str, Any]:
        return self.parent._get(
            endpoint = f"manga/{int(item_id)}"
        )

    def episode(self, item_id: int) -> dict[str, Any]:
        return self.parent._get(
            endpoint = f"episodes/{int(item_id)}"
        )

    def anime_staff(self, item_id: int) -> dict[str, Any]:
        return self.parent._get(
            endpoint = f"anime-staff/{int(item_id)}/person"
        )

    def manga_staff(self, item_id: int) -> dict[str, Any]:
        return self.parent._get(
            endpoint = f"manga-staff/{int(item_id)}/person"
        )

    def studio(self, item_id: int) -> dict[str, Any]:
        return self.parent._get(
            endpoint = f"anime-productions/{int(item_id)}/producer"
        )

    def producer(self, item_id: int) -> dict[str, Any]:
        return self.parent._get(
            endpoint = f"producers/{int(item_id)}"
        )

    def streaming(self, item_id: int) -> dict[str, Any]:
        return self.parent._get(
            endpoint = f"anime/{int(item_id)}/streaming-links"
        )

class SearchEndpoints:
    def __init__(self, parent: "KitsuAPI") -> None:
        self.parent = parent

    def manga(self, term: str) -> dict[str, Any]:
        return self.parent._get(
            endpoint = "manga",
            params = {
                "filter[text]": term
            }
        )

    def anime(self, term: str) -> dict[str, Any]:
        return self.parent._get(
            endpoint = "anime",
            params = {
                "filter[text]": term
            }
        )

    def characters(self, term: str) -> dict[str, Any]:
        return self.parent._get(
            endpoint = "characters",
            params = {
                "filter[name]": term
            }
        )

    def season(
        self, season: str | None = None, year: int | None = None
    ) -> dict[str, Any]:
        myseason = whatseason(date.today().month).lower() if season is None else season.lower()
        if season is not None:
            myseason = "".join(char for char in myseason if char.isalpha())
            if myseason not in ["winter", "spring", "summer", "fall"]:
                raise ValueError("Season not one of Winter, Spring, Summer, Fall.")
        
        myyear = date.today().year if year is None else int(year)
        
        return self.parent._get(
            endpoint = "anime",
            params = {
                "filter[season]": myseason,
                "filter[seasonYear]": myyear
            }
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
        response.raise_for_status()
        return response.json()