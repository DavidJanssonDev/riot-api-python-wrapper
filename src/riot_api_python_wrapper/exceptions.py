"""
Execptions raised by riot-api-python wrapper.

Hierarcky::

Hierarchy::

    RiotError
    ├── ConfigurationError
    ├── ResponseFormatError         (a successful response had an unexpected shape)
    ├── RiotTransportError          (no response was received)
    │   ├── RiotConnectionError
    │   └── RiotTimeoutError
    └── RiotAPIError                (Riot answered with an error status)
        ├── RiotClientError         (any 4xx)
        │   ├── BadRequestError             400
        │   ├── UnauthorizedError           401
        │   ├── ForbiddenError              403
        │   ├── NotFoundError               404
        │   ├── MethodNotAllowedError       405
        │   ├── UnsupportedMediaTypeError   415
        │   └── RateLimitError              429
        └── RiotServerError         (any 5xx)
            ├── InternalServerError         500
            ├── BadGatewayError             502
            ├── ServiceUnavailableError     503
            └── GatewayTimeoutError         504

To support a new Riot Status code, subclass RiotClientError or RiotServerError
and set ``STATUS_CODE``. The class registers itself automaticlly and
``error_for_status`` will start returning it.            
"""
# ==============================================
#                   IMPORTS
# ==============================================

from collections.abc import Mapping
from typing import ClassVar

# ==============================================
#                   EXPORTS
# ==============================================

__all__ = [
    "BadGatewayError",
    "BadRequestError",
    "ConfigurationError",
    "ForbiddenError",
    "GatewayTimeoutError",
    "InternalServerError",
    "MethodNotAllowedError",
    "NotFoundError",
    "RateLimitError",
    "ResponseFormatError",
    "RiotAPIError",
    "RiotClientError",
    "RiotConnectionError",
    "RiotError",
    "RiotServerError",
    "RiotTimeoutError",
    "RiotTransportError",
    "ServiceUnavailableError",
    "UnauthorizedError",
    "UnsupportedMediaTypeError",
    "error_for_status",
]

# ==============================================
#             EXCEPTOPMS CLASSES
# ==============================================

class RiotError(Exception):
    """Base class for every exception raised by this library."""

class ConfigurationError(RiotError):
    """The library was configured incorrectly (for example, a missing API key)."""

class ResponseFormatError(RiotError):
    """Riot answered successfully, but the body was not in the expected shape."""

class RiotTransportError(RiotError):
    """A request failed before any response was received."""

    def __init__(self, message: str, *, url: str | None = None) -> None:
        self.url = url
        super().__init__(f"{message} [{url}]" if url else message)

class RiotConnectionError(RiotTransportError):
    """The connection to Riot could not be established or was dropped."""

class RiotTimeoutError(RiotTransportError):
    """Riot did not answer within the configured timeout."""

class RiotAPIError(RiotError):
    """
    Riot Answered with an error status code

    Subclasses that define ``STATUS_CODE`` are registered automatically and are
    returned by :func: `error_for_status` for that status code.
    """

    # The status code a subclass handles. None means "not registerad".
    STATUS_CODE: ClassVar[int | None] = None
    # Optional advice appended to the error message.
    hint: ClassVar[str | None] = None

    _registry: ClassVar[dict[int, type[RiotAPIError]]] = {}

    def __init_subclass__(cls,**kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        # Read from cls.__dict__ so a subclass only registers a code it
        # defines itself, not one it merely inherits.
        status_code = cls.__dict__.get("STATUS_CODE")
        if status_code is None:
            return

        existing = RiotAPIError._registry.get(status_code)
        if existing is not None:
            raise TypeError(f"Status code {status_code} is already handled by {existing.__name__}; cannot register {cls.__name__}")

        RiotAPIError._registry[status_code] = cls

    def __init__(
            self, status_code: int, *,
            message: str | None = None,
            url: str | None = None,
            headers: Mapping[str, str] | None = None,
    ) -> None:
        self.status_code = status_code
        self.message = message
        self.url = url
        # lower-cased so lookups work whatever mapping type the caller passes.
        self.headers: dict[str, str] = {
            key.lower(): value for key, value in (headers or {}).items()
        }

        super().__init__(self._describe())

    def _describe(self) -> str:
        text = f"HTTP {self.status_code}"

        if self.message:
            text += f": {self.message}"

        if self.url:
            text += f" [{self.url}]"

        if self.hint:
            text += f". {self.hint}"

        return text 

class RiotClientError(RiotAPIError):
    """Any 4xx response: the request itself was rejected."""

class RiotServerError(RiotAPIError):
    """Any 5xx response: a problem on Riot's side. Often worth retrying."""

class BadRequestError(RiotClientError):
    STATUS_CODE = 400

class UnauthorizedError(RiotClientError):
    STATUS_CODE = 401
    hint = "No valid API key was sent with the request."

class ForbiddenError(RiotClientError):
    STATUS_CODE = 403
    hint = (
        "The API key is invalid, expired, or not allowed to use this endpoint. "
        "Development keys expire after 24 hours."
    )

class NotFoundError(RiotClientError):
    STATUS_CODE = 404

class MethodNotAllowedError(RiotClientError):
    STATUS_CODE = 405

class UnsupportedMediaTypeError(RiotClientError):
    STATUS_CODE = 415

class RateLimitError(RiotClientError):
    STATUS_CODE = 429

    @property
    def retry_after(self) -> float | None:
        """Seconds to wait before retrying, from the Retry-After header."""
        value = self.headers.get("retry-after")
        if value is None:
            return None

        try: 
            return float(value)
        except ValueError:
            return None

    @property
    def rate_limit_type(self) -> str | None:
        """Witch limit was hit (for example "application" or "method")."""
        return self.headers.get("x-rate-limit-type")

class InternalServerError(RiotServerError):
    STATUS_CODE = 500

class BadGatewayError(RiotServerError):
    STATUS_CODE = 502

class ServiceUnavailableError(RiotServerError):
    STATUS_CODE = 503

class GatewayTimeoutError(RiotServerError):
    STATUS_CODE = 504

# ==============================================
#               ERROR MAPPING
# ==============================================

def error_for_status(
    status_code: int, *,
    message: str | None = None,
    url: str | None = None,
    headers: Mapping[str, str] | None = None
) -> RiotAPIError:
    """
    Build the most specific exception for an HTTP error status.

    Lookup order: a class registerd for a the code, then RiotClientError'
    for other 4xx codes, then RiotServerError for other 5xx codes, then the 
    plain RiotAPIError.
    """
    error_class = RiotAPIError._registry.get(status_code)
    if error_class is None:
        if 400 <= status_code < 500:
            error_class = RiotClientError
        elif 500 <= status_code < 600:
            error_class = RiotServerError
        else:
            error_class = RiotAPIError

    return error_class(status_code, message=message, url=url, headers=headers)