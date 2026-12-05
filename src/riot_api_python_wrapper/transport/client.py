"""
Low-level HTTP client for the Riot API.

Handles what every endpoint has in common: building the URL from a route,
authenticating, retrying temporary failures, and turning every failure into one
of this library's exceptions. It knows nothing about specific endpoints.
"""


# ==============================================
#                   IMPORTS
# ==============================================

import logging
import time
from collections.abc import Mapping
from types import TracebackType
from typing import Any, Self

import httpx

from ..config import RiotConfig
from ..exceptions import (
    RateLimitError,
    RiotAPIError,
    RiotConnectionError,
    RiotServerError,
    RiotTimeoutError,
    RiotTransportError,
    error_for_status,
)
from ..routing import Route

# ==============================================
#                   EXPORTS
# ==============================================

__all__ = [
    "HTTPClient",
    "QueryParams",
]

# ==============================================
#           GOBALS & LOGGING & TYPES
# ==============================================

logger = logging.getLogger(__name__)

type QueryParams = Mapping[str, str | int | float | bool | None]

_API_KEY_HEADER = "X-Riot-Token"
_BACKOFF_BASE_SECONDS = 0.5
_MAX_RETRY_WAIT_SECONDS = 60.0


# ------------- HELPER FUNCTIONS ---------------

def _backoff(attempt: int) -> float:
    """Exponential wait: 0.5s, 1ss, 2s, 4s, ... Capped at the maximum."""
    return min(_BACKOFF_BASE_SECONDS * (2**attempt), _MAX_RETRY_WAIT_SECONDS)

def _delay_before_retry(attempt: int, error: RiotAPIError) -> float | None:
    """Seconds to wait before retrying, or None if the error is not retryable."""
    if isinstance(error, RateLimitError):
        if error.retry_after is None:
            return _backoff(attempt)
        # Do not silently block for minutes; surface the error instead.
        if error.retry_after > _MAX_RETRY_WAIT_SECONDS:
            return None
        return error.retry_after

    if isinstance(error, RiotServerError):
        return _backoff(attempt)
    return None
        
def _riot_message(response: httpx.Response) -> str | None:
    """Extract Riot's own error text, which is nested under a "status" object."""
    try:
        body = response.json()
    except ValueError:
        return None
    if isinstance(body, dict):
        status = body.get("status")
        if isinstance(status, dict):
            message = status.get("message")
            if isinstance(message, str):
                return message
    return None



# ==============================================
#               CLASS DEFINITION
# ==============================================

class HTTPClient:
    """
    Sends authenticated GET requests to the Riot API.

    Args:
        config: Key, timeout and retry settings.
        client: An existing ``httpx.Client`` to use instead of creating one
            (useful for tests). A client passed in is never closed by this class.
    """

    def __init__(self, config: RiotConfig, *, client: httpx.Client | None = None) -> None:
        self._config = config
        self._client = client if client is not None else httpx.Client()
        self._owns_client = client is None


    def close(self) -> None:
        """Close the underlying HTTP client if this class owns it."""
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()

    def get(
        self,
        route: Route,
        path: str,
        *,
        params: QueryParams | None = None,
    ) -> Any:
        """Send a GET request and return the decoded JSON body.

        Args:
            route: The platform or region to send the request to.
            path: The endpoint path, starting with "/". Callers must percent-encode
                any user-supplied segment (such as a Riot ID) themselves.
            params: Query parameters. Entries whose value is None are left out.

        Raises:
            RiotAPIError: Riot answered with an error status (a more specific
                subclass such as NotFoundError or RateLimitError when known).
            RiotTransportError: No response was received (timeout or connection
                failure), after all retries were used.
        """

        if not path.startswith("/"):
            raise ValueError(f"path must start with '/', got {path!r}")

        url = f"https://{route.host}{path}"
        query = {
            key: value for key, value in (params or {}).items() if value is not None
        }

        attempt = 0
        while True:
            retries_left = attempt < self._config.max_retries

            try:
                response  = self._send(url, query)
            except RiotTransportError as trasnport_error:
                if not retries_left:
                    raise

                self._wait(attempt, _backoff(attempt), str(trasnport_error))
                attempt += 1
                continue

            if response.is_success:
                return self._decode(response, url)

            api_error = self._error_from(response)

            delay = _delay_before_retry(attempt, api_error)

            if delay is None or not retries_left:
                raise api_error

            self._wait(attempt, delay, str(api_error))
            attempt += 1

    def _send(self, url:str, query: Mapping[str, str | int | float | bool]) -> httpx.Response:
        """Send one request, converting httpx failures to our own exeptions"""
        try:
            return self._client.get(
                url,
                params=query,
                headers={_API_KEY_HEADER: self._config.api_key},
                timeout=self._config.timeout
            )
        except httpx.TimeoutException as exc:
            raise RiotTimeoutError("Request timed out", url=url) from exc

        except httpx.TransportError as exc:
            raise RiotConnectionError(f"Connection failed: {exc}", url=url) from exc

    @staticmethod
    def _decode(response: httpx.Response, url: str) -> Any:
        try:
            return response.json()
        except ValueError as exc:
            raise RiotAPIError(
                response.status_code,
                message="The response body was not valid JSON.",
                url=url,
                headers=response.headers
            ) from exc

    @staticmethod
    def _error_from(response: httpx.Response) -> RiotAPIError:
        return error_for_status(
            response.status_code,
            message=_riot_message(response),
            url=str(response.request.url),
            headers=response.headers
        )

    @staticmethod
    def _wait(attempt: int, delay: float, reason: str) -> None:
        logger.debug("Retry %d in %.1fs: %s", attempt + 1, delay, reason)
        time.sleep(delay)