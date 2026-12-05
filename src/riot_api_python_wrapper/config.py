"""Configuration for the Riot API client."""

# ==============================================
#                   IMPORTS
# ==============================================

import os
from dataclasses import dataclass, field
from typing import Self

from .exceptions import ConfigurationError

# ==============================================
#            GLOBAL & EXPORTS
# ==============================================

__all__ = [
    "API_KEY_ENV_VAR",
    "DEFAULT_MAX_RETRIES",
    "DEFAULT_TIMEOUT",
    "RiotConfig",
]

# ---------------- GLOBALS -------------------

API_KEY_ENV_VAR = "RIOT_API_KEY"
DEFAULT_TIMEOUT = 10.0
DEFAULT_MAX_RETRIES = 3

# ==============================================
#                   CLASSES
# ==============================================

@dataclass(frozen=True, slots=True, kw_only=True)
class RiotConfig:
    """
    Settings used by the Riot API client.

    Instances are immutable. Use :meth:`load` to build one from an explicit key
    or from the ``RIOT_API_KEY`` environment variable.

    Attributes:
        api_key: The Riot API key. Hidden from ``repr`` so it does not end up
            in logs or tracebacks.
        timeout: Seconds to wait for a response before giving up.
        max_retries: How many times a failed request may be retried.
    """

    api_key: str = field(repr=False)
    timeout: float = DEFAULT_TIMEOUT
    max_retries: int = DEFAULT_MAX_RETRIES

    def __post_init__(self) -> None:
        if not self.api_key.strip():
            raise ConfigurationError("The Riot API key must not be empty.")

        if self.timeout <= 0:
            raise ConfigurationError(f"timeout must be greater than 0 seconds, got {self.timeout}.")

        if self.max_retries < 0:
            raise ConfigurationError(f"max_retries must be 0 or more, got {self.max_retries}.")

    @classmethod
    def load(
        cls,
        api_key: str | None = None,
        *,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES
    ) -> Self:
        """
        Build a config, finding the API key if it was not passed.

        An explicitly passed key wins over the environment variable.

        Raises:
            ConfigurationError: If no usable key is found or a setting is invalid.
        """

        key = api_key if api_key is not None else os.environ.get(API_KEY_ENV_VAR)

        if key is None or not key.strip():
            raise ConfigurationError(f"No Riot API key found. Pass api_key=... or set the {API_KEY_ENV_VAR} environment variable.")

        return cls(api_key=key.strip(), timeout=timeout, max_retries=max_retries)