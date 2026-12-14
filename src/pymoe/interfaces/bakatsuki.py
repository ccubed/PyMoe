from collections.abc import Mapping
from typing import Any

from pymoe.baseclass import BaseAPI


class GetEndpoints:
    def __init__(self, parent: "BakatsukiAPI") -> None:
        self.parent = parent

    def light_novels(
        self,
        language: str = "English",
        cmcontinue: str | None = None,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        params = {
            "action": "query",
            "list": "categorymembers",
            "cmtitle": f"Category:Light_novel_({language.replace(' ', '_')})",
            "cmtype": "page",
            "cmlimit": "500",
            "format": "json"
        }
        if cmcontinue:
            params["cmcontinue"] = cmcontinue
            
        return self.parent._get(params=params, headers=headers)

    def teasers(
        self,
        language: str = "English",
        cmcontinue: str | None = None,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        params = {
            "action": "query",
            "list": "categorymembers",
            "cmtitle": f"Category:Teaser_({language.replace(' ', '_')})",
            "cmtype": "page",
            "cmlimit": "500",
            "format": "json"
        }
        if cmcontinue:
            params["cmcontinue"] = cmcontinue
            
        return self.parent._get(params=params, headers=headers)

    def web_novels(
        self,
        language: str = "English",
        cmcontinue: str | None = None,
        headers: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        params = {
            "action": "query",
            "list": "categorymembers",
            "cmtitle": f"Category:Web_novel_({language.replace(' ', '_')})",
            "cmtype": "page",
            "cmlimit": "500",
            "format": "json"
        }
        if cmcontinue:
            params["cmcontinue"] = cmcontinue
            
        return self.parent._get(params=params, headers=headers)

class BakatsukiAPI(BaseAPI):
    def __init__(self, web_client: Any) -> None:
        super().__init__(web_client, "https://www.baka-tsuki.org/project/api.php")
        self.apiheaders = {}
        self.get = GetEndpoints(self)

    def _get(self, **kwargs: Any) -> dict[str, Any]:
        url = self.base_url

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
