from collections.abc import Mapping
from types import TracebackType
from typing import Self, TypedDict, Unpack

import httpx

from game_studio_client_api.http.exceptions import TransportError
from game_studio_client_api.http.method import HttpMethod
from game_studio_client_api.http.response import HttpResponse
from game_studio_client_api.json_types import JsonValue, QueryParams


class RequestOptions(TypedDict, total=False):
    headers: Mapping[str, str] | None
    params: QueryParams | None
    json: JsonValue

class HttpClient:
    """Layer 1: a thin wrapper around httpx. Knows nothing about any studio."""

    def __init__(
        self, 
        *, 
        timeout: float = 10.0, 
        client: httpx.Client | None = None
    ) -> None:
        self._client = client or httpx.Client(timeout=timeout)

    def request(
        self, 
        method: str, 
        url: str, 
        *, 
        headers: Mapping[str, str] | None = None,
        params: QueryParams | None = None,
        json: JsonValue = None,
    ) -> HttpResponse:
        try:
            response = self._client.request(
                method, url, headers=headers, params=params, json=json
            )
        except httpx.HTTPError as exc:
            raise TransportError(f"{method} {url} failed: {exc}") from exc

        return HttpResponse(
            status_code=response.status_code,
            headers=response.headers,
            payload=self._parse_payload(response),
        )

    @staticmethod
    def _parse_payload(response: httpx.Response) -> JsonValue:
        if not response.content:
            return None
        try: 
            payload: JsonValue = response.json()
        except ValueError:
            return response.text
        return payload

    def get(self, url: str, **options: Unpack[RequestOptions]) -> HttpResponse:
        return self.request(HttpMethod.GET, url, **options)

    def post(self, url: str, **options: Unpack[RequestOptions]) -> HttpResponse:
        return self.request(HttpMethod.POST, url, **options)

    def put(self, url: str, **options: Unpack[RequestOptions]) -> HttpResponse:
        return self.request(HttpMethod.PUT, url, **options)

    def patch(self, url: str, **options: Unpack[RequestOptions]) -> HttpResponse:
        return self.request(HttpMethod.PATCH, url, **options)

    def delete(self, url: str, **options: Unpack[RequestOptions]) -> HttpResponse:
        return self.request(HttpMethod.DELETE, url, **options)

    def head(self, url: str, **options: Unpack[RequestOptions]) -> HttpResponse:
        return self.request(HttpMethod.HEAD, url, **options)

    def options(self, url: str, **options: Unpack[RequestOptions]) -> HttpResponse:
        return self.request(HttpMethod.OPTIONS, url, **options)


    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self, 
        exc_type: type[BaseException] | None, 
        exc: BaseException | None, 
        tb: TracebackType | None
    ) -> None:
        self.close()