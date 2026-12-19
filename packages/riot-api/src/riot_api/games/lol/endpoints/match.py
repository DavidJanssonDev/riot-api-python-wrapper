from game_studio_client_api import Endpoint

from riot_api.core.routing import Region, Route
from riot_api.games.lol.models.match import Match


class MatchEndpoint(Endpoint[Route]):
    """match-v5 (uses regional routing, not platform routing)"""

    def ids_by_puuid(
        self,
        region: Region,
        puuid: str,
        *,
        start: int = 0,
        count: int = 5,
    ) -> list[str]:
        return self._get_strings(
            region,
            f"/lol/match/v5/matches/by-puuid/{puuid}/ids",
            params={"start": start, "count": count},
        )

    def by_id(self, region: Region, match_id: str) -> Match:
        return self._get_object(
            region,
            f"/lol/match/v5/matches/{match_id}",
            Match.from_payload,
        )
