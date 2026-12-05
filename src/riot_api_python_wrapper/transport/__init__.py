"""HTTP transport layer: authenticated requests, retries and error mapping."""

from .client import HTTPClient, QueryParams

__all__ = ["HTTPClient", "QueryParams"]