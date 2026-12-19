from game_studio_client_api import Endpoint

from riot_api.core.routing import Platform, Route
from riot_api.games.lol.models.league_entry import LeagueEntry


class LeagueEndpoint(Endpoint[Route]):
    """league-v4"""

    def entries_by_puuid(self, platform: Platform, puuid: str) -> list[LeagueEntry]:
        return self._get_objects(
            platform,
            f"/lol/league/v4/entries/by-puuid/{puuid}",
            LeagueEntry.from_payload,
        )
