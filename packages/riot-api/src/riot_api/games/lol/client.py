from game_studio_client_api import GameClient

from riot_api.core.riot_core import RiotCore
from riot_api.core.routing import Route
from riot_api.games.lol.endpoints.league import LeagueEndpoint
from riot_api.games.lol.endpoints.mastery import MasteryEndpoint
from riot_api.games.lol.endpoints.match import MatchEndpoint
from riot_api.games.lol.endpoints.summoner import SummonerEndpoint


class LeagueClient(GameClient[Route]):
    """Layer 4: everything for League of Legends."""

    def __init__(self, core: RiotCore) -> None:
        super().__init__(core)
        self.summoner = SummonerEndpoint(core)
        self.league = LeagueEndpoint(core)
        self.mastery = MasteryEndpoint(core)
        self.match = MatchEndpoint(core)
