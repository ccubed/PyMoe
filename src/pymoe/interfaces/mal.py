from collections.abc import Mapping
from datetime import date
from typing import Any

from pymoe.baseclass import BaseAPI
from pymoe.utilities.helpers import whatseason


class GetEndpoints:
    def __init__(self, parent: "MALAPI") -> None:
        self.parent = parent

    def anime(
        self,
        item_id: int,
        fields: str | None = None,
        nsfw: bool = True,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        params = {"nsfw": "true"} if nsfw else {"nsfw": "false"}
        if fields:
            params["fields"] = fields
        else:
            params["fields"] = "id,title,main_picture,alternative_titles,start_date,end_date,synopsis,mean,rank,nsfw,genres,media_type,status,num_episodes,start_season,broadcast,source,rating,studios,related_anime,related_manga"
            
        return self.parent._get(
            endpoint=f"anime/{int(item_id)}",
            params=params,
            headers=headers,
        )

class SearchEndpoints:
    def __init__(self, parent: "MALAPI") -> None:
        self.parent = parent

    def anime(
        self,
        term: str,
        fields: str | None = None,
        limit: int = 10,
        offset: int = 0,
        nsfw: bool = False,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        params = {
            "q": term,
            "limit": limit,
            "offset": offset,
            "nsfw": "true" if nsfw else "false"
        }
        if fields:
            params["fields"] = fields
        else:
            params["fields"] = "id,title,main_picture,alternative_titles,start_date,end_date,synopsis,mean,rank,nsfw,genres,media_type,status,num_episodes,start_season,broadcast,source,rating,studios,related_anime,related_manga"

        return self.parent._get(
            endpoint="anime",
            params=params,
            headers=headers,
        )

    def season(
        self,
        season: str | None = None,
        year: int | None = None,
        limit: int = 10,
        offset: int = 0,
        nsfw: bool = False,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        myseason = whatseason(date.today().month).lower() if season is None else season.lower()
        if season is not None:
            myseason = "".join(char for char in myseason if char.isalpha())
            if myseason not in ["winter", "spring", "summer", "fall"]:
                raise ValueError("Season not one of Winter, Spring, Summer, Fall.")

        myyear = date.today().year if year is None else int(year)
        
        return self.parent._get(
            endpoint=f"anime/season/{myyear}/{myseason}",
            params={
                "sort": "anime_score",
                "limit": limit,
                "offset": offset,
                "fields": "id,title,main_picture,alternative_titles,start_date,broadcast",
                "nsfw": "true" if nsfw else "false"
            },
            headers=headers,
        )

class MALAPI(BaseAPI):
    def __init__(self, web_client: Any, client_id: str | None = None) -> None:
        super().__init__(web_client, "https://api.myanimelist.net/v2")
        self.apiheaders = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        if client_id:
            self.apiheaders["X-MAL-CLIENT-ID"] = client_id
            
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
