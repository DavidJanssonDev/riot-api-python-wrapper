"""Match-V5 endpoints."""

# ==============================================
#                   IMPORTS
# ==============================================

from datetime import datetime

from .._params import epoch_seconds, path_segment
from ..models.match import MatchType, parse_match_ids
from ..routing import Route, to_region
from ..transport import HTTPClient

# ==============================================
#                   EXPORTS
# ==============================================

__all__ = ["MatchAPI"]

# ==============================================
#                   GLOBALS 
# ==============================================

_BASE_PATH = "/lol/match/v5/matches"

# ==============================================
#                   CLASSES 
# ==============================================

class MatchAPI:
    """League of Legends match history (Match-V5)."""

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    def ids_by_puuid(
        self,
        puuid: str,
        *,
        route: Route,
        start: int | None = None,
        count: int | None = None,
        queue: int | None = None,
        match_type: MatchType | None = None,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
    ) -> list[str]:
        """List the IDs of a player's matches, newest first.

        Options left as ``None`` are not sent, so Riot's own defaults apply
        (currently ``start=0`` and ``count=20``, with ``count`` at most 100).
        Values are not checked here; Riot rejects invalid ones with a
        ``BadRequestError`` that explains why.

        Args:
            puuid: The player's PUUID (see ``client.account``).
            route: The player's ``Platform`` or any ``Region``. A platform is
                converted to the region that covers it.
            start: Index of the first match to return, for paging.
            count: How many match IDs to return.
            queue: Only return matches from this queue ID.
            match_type: Only return matches of this type. If ``queue`` is also
                given, a match must satisfy both.
            start_time: Only return matches after this time. Must be
                timezone-aware. Matches played before 16 June 2021 are left out
                whenever this is set.
            end_time: Only return matches before this time. Must be
                timezone-aware.

        Raises:
            ValueError: ``puuid`` is empty or a time has no timezone.
            BadRequestError: Riot rejected a parameter value.
        """
        path = f"{_BASE_PATH}/by-puuid/{path_segment('puuid', puuid)}/ids"
        params = {
            "start": start,
            "count": count,
            "queue": queue,
            "type": match_type.value if match_type is not None else None,
            "startTime": epoch_seconds("start_time", start_time),
            "endTime": epoch_seconds("end_time", end_time),
        }
        return parse_match_ids(self._http.get(to_region(route), path, params=params))
