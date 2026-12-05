"""A Python-friendly wrapper for the Riot Games API."""

from .client import RiotClient
from .exceptions import (
    BadGatewayError,
    BadRequestError,
    ConfigurationError,
    ForbiddenError,
    GatewayTimeoutError,
    InternalServerError,
    MethodNotAllowedError,
    NotFoundError,
    RateLimitError,
    ResponseFormatError,
    RiotAPIError,
    RiotClientError,
    RiotConnectionError,
    RiotError,
    RiotServerError,
    RiotTimeoutError,
    RiotTransportError,
    ServiceUnavailableError,
    UnauthorizedError,
    UnsupportedMediaTypeError,
)
from .models import Account
from .routing import Platform, Region

__all__ = [
    "Account",
    "BadGatewayError",
    "BadRequestError",
    "ConfigurationError",
    "ForbiddenError",
    "GatewayTimeoutError",
    "InternalServerError",
    "MethodNotAllowedError",
    "NotFoundError",
    "Platform",
    "RateLimitError",
    "Region",
    "ResponseFormatError",
    "RiotAPIError",
    "RiotClient",
    "RiotClientError",
    "RiotConnectionError",
    "RiotError",
    "RiotServerError",
    "RiotTimeoutError",
    "RiotTransportError",
    "ServiceUnavailableError",
    "UnauthorizedError",
    "UnsupportedMediaTypeError",
]