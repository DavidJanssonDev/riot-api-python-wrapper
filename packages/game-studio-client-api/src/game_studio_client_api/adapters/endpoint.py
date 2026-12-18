from collections.abc import Callable

from game_studio_client_api.core.studio_core import StudioCore
from game_studio_client_api.http.exceptions import PayloadError
from game_studio_client_api.json_types import JsonObject, QueryParams


class Endpoint[RouteT]:
    """
    Layer 3: one API area (account, summoner, match...).

    Fetches JSON through the core and adapts it into a typed model.
    """

    def __init__(self, core: StudioCore[RouteT]) -> None:
        self._core = core

    def _get_object[ModelT](
        self,
        route: RouteT,
        path: str,
        adapt: Callable[[JsonObject], ModelT],
        params: QueryParams | None = None,
    ) -> ModelT:
        payload = self._core.get(route, path, params)
        if not isinstance(payload, dict):
            raise PayloadError("Expected a JSON object", payload=payload)
        return adapt(payload)