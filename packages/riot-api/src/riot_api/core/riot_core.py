from collections.abc import Mapping

from game_studio_client_api import HttpClient, HttpResponse, JsonValue, StudioCore

from riot_api.core.errors import (
    AuthenticationError,
    NotFoundError,
    RateLimitError,
    RiotApiError,
)
from riot_api.core.routing import Route


class RiotCore(StudioCore[Route]):
    """Layer 2 for Riot: host routing, the API key and Riot's error format."""

    def __init__(self, api_key: str, http: HttpClient) -> None:
        super().__init__(http)
        self._api_key = api_key

    def build_url(self, route: Route, path: str) -> str:
        return f"https://{route.value}.api.riotgames.com{path}"

    def auth_headers(self) -> Mapping[str, str]:
        return {"X-Riot-Token": self._api_key}

    def raise_for_error(self, response: HttpResponse) -> None:
        if response.ok:
            return

        status = response.status_code
        payload = response.payload
        message = _error_message(payload) or f"Riot API returned HTTP {status}"

        if status in (401, 403):
            raise AuthenticationError(message, status_code=status, payload=payload)

        if status == 404:
            raise NotFoundError(message, status_code=status, payload=payload)

        if status == 429:
            raise RateLimitError(
                message,
                retry_after=_retry_after(response),
                status_code=status,
                payload=payload
            )

        raise RiotApiError(message, status_code=status, payload=payload)

def _error_message(payload: JsonValue) -> str | None:
    if isinstance(payload, dict):
        status = payload.get("status")
        if isinstance(status, dict):
            message = status.get("message")
            if isinstance(message, str):
                return message
    return None

def _retry_after(response: HttpResponse) -> float | None:
    value = response.headers.get("Retry-After")
    if value is None:
        return None

    try:
        return float(value)
    except ValueError:
        return None