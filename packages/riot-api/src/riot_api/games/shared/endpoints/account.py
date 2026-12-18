from urllib.parse import quote

from game_studio_client_api import Endpoint

from riot_api.core.routing import Region, Route
from riot_api.games.shared.models.account import Account


class AccountEndpoint(Endpoint[Route]):
    """account-v1, shared by every Riot game."""

    def by_riot_id(self, region: Region, game_name: str, tag_line: str) -> Account:
        name = quote(game_name, safe="")
        tag = quote(tag_line, safe="")

        return self._get_object(
            region,
            f"/riot/account/v1/accounts/by-riot-id/{name}/{tag}",
            Account.from_payload,
        )