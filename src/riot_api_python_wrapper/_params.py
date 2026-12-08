"""Helpers for turning caller-supplied values into request paths and parameters."""

# ==============================================
#                   IMPORTS
# ==============================================

from datetime import datetime
from urllib.parse import quote

# ==============================================
#                   EXPORTS
# ==============================================

__all__ = ["epoch_seconds", "path_segment"]

# ==============================================
#               HELPER FUNCTIONS
# ==============================================

def path_segment(name: str, value: str) -> str:
    """Validate a user-supplied path segment and percent-encode it."""
    if not value.strip():
        raise ValueError(f"{name} must not be empty.")
    # safe="" also encodes "/" so a value can never change the URL's structure.
    return quote(value, safe="")

def epoch_seconds(name: str, value: datetime | None) -> int | None:
    """
    Convert a timezone-aware datetime to the epoch seconds Riot expects.

    Naive datetimes are rejected because Python would silently treat them as
    local time, so the same code would behave differently on different machines.
    """
    if value is None:
        return None
    if value.utcoffset() is None:
        raise ValueError(f"{name} must be timezone-aware, for example datetime.now(UTC).")
    return int(value.timestamp())