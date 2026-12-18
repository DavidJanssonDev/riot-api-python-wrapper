from types import TracebackType
from typing import Self

from game_studio_client_api import HttpClient

from riot_api.core.riot_core import RiotCore
from riot_api.games.lol.client import LeagueClient
from riot_api.games.shared.endpoints.account import AccountEndpoint


class RiotClient:
    """Entry point: one object with every Riot game Attached"""

    def __init__(self, api_key: str, *, http: HttpClient | None = None) -> None:
        self._http = http or HttpClient()
        core = RiotCore(api_key, self._http)
        self.account = AccountEndpoint(core)
        self.lol = LeagueClient(core)

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()