from game_studio_client_api import Endpoint

from riot_api.core.routing import Platform, Route
from riot_api.games.lol.models.champion_mastery import ChampionMastery


class MasteryEndpoint(Endpoint[Route]):
    """champion-mastery-v4"""

    def top_by_puuid(
        self,
        platform: Platform,
        puuid: str,
        *,
        count: int = 3,
    ) -> list[ChampionMastery]:
        return self._get_objects(
            platform,
            f"/lol/champion-mastery/v4/champion-masteries/by-puuid/{puuid}/top",
            ChampionMastery.from_payload,
            params={"count": count},
        )
