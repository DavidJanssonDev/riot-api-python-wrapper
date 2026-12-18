from game_studio_client_api import Endpoint

from riot_api.core.routing import Platform, Route
from riot_api.games.lol.models.summoner import Summoner


class SummonerEndpoint(Endpoint[Route]):
    """summoner-v4"""

    def by_puuid(self, platform: Platform, puuid: str) -> Summoner:
        return self._get_object(
            platform,
            f"/lol/summoner/v4/summoners/by-puuid/{puuid}",
            Summoner.from_payload,
        )