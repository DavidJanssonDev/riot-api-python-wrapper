"""Account-V1 endpoints."""

# ==============================================
#                   IMPORTS
# ==============================================

from types import TracebackType
from typing import Self

from .config import DEFAULT_MAX_RETRIES, DEFAULT_TIMEOUT, RiotConfig
from .endpoints import AccountAPI, MatchAPI
from .transport import HTTPClient

# ==============================================
#                   EXPORTS
# ==============================================

__all__ = ["RiotClient"]

# ==============================================
#                  CLASSES
# ==============================================
class RiotClient:
    """Client for the Riot Games API.

    Create one, use its endpoint groups, and close it when done. The easiest way
    is a ``with`` block, which closes the connection pool automatically::

        with RiotClient() as client:
            account = client.account.by_riot_id("Name", "TAG", route=Platform.EUW1)

    Args:
        api_key: Your Riot API key. If omitted, the ``RIOT_API_KEY`` environment
            variable is used.
        timeout: Seconds to wait for a response before giving up.
        max_retries: How many times a temporarily failed request may be retried.

    Raises:
        ConfigurationError: If no API key is found or a setting is invalid.

    Attributes:
        account: Account-V1 lookups (:class:`AccountAPI`).
        match: Match-V5 history (:class:`MatchAPI`).
    """

    def __init__(
        self,
        api_key: str | None = None,
        *,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
    ) -> None:
        config = RiotConfig.load(api_key, timeout=timeout, max_retries=max_retries)
        self._http = HTTPClient(config)
        self.account = AccountAPI(self._http)
        self.match = MatchAPI(self._http)

    def close(self) -> None:
        """Release the underlying connections."""
        self._http.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()