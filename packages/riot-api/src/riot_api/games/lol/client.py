from game_studio_client_api import GameClient

from riot_api.core.riot_core import RiotCore
from riot_api.core.routing import Route
from riot_api.games.lol.endpoints.summoner import SummonerEndpoint


class LeagueClient(GameClient[Route]):
    """Layer 4: everything for League of Legends."""

    def __init__(self, core: RiotCore) -> None:
        super().__init__(core)
        self.summoner = SummonerEndpoint(core)