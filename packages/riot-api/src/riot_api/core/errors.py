from game_studio_client_api import GameApiError, JsonValue


class RiotApiError(GameApiError):
    """Any error response from the Riot API."""


class AuthenticationError(RiotApiError):
    """401 or 403: missing, invalid or expired API key, or no access."""


class NotFoundError(RiotApiError):
    """404: the requested thing doesn't exist."""


class RateLimitError(RiotApiError):
    """429: rate limit exceeded."""

    def __init__(
        self,
        message: str,
        *,
        retry_after: float | None = None,
        status_code: int | None = 429,
        payload: JsonValue = None,
    ) -> None:
        super().__init__(message, status_code=status_code, payload=payload)
        self.retry_after = retry_after