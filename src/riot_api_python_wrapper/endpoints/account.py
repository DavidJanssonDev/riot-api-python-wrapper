"""Account-V1 endpoints."""

# ==============================================
#                   IMPORTS
# ==============================================

from .._params import path_segment
from ..models import Account
from ..routing import Region, Route, to_region
from ..transport import HTTPClient

# ==============================================
#                   EXPORTS
# ==============================================

__all__ = ["AccountAPI"]

# ==============================================
#               GLOBAL VARIABLE
# ==============================================

_BASE_PATH = "/riot/account/v1/accounts"

# ==============================================
#               HELPER FUNCTIONS
# ==============================================

def _account_region(route: Route) -> Region:
    """Pick the region Account-V1 should be sent to."""
    return to_region(route).account_region

# ==============================================
#                  CLASSES
# ==============================================

class AccountAPI:
    """Look up Riot accounts (shared across all Riot games)."""

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    def by_riot_id(self, game_name: str, tag_line: str, *, route: Route) -> Account:
        """Find an account from its Riot ID (``game_name#tag_line``).

        Args:
            game_name: The name part of the Riot ID.
            tag_line: The tag part of the Riot ID, without the ``#``.
            route: Where the player plays (a ``Platform``) or any ``Region``.
                Riot serves identical account data from every region, so this
                only chooses which server answers.

        Raises:
            NotFoundError: No account has this Riot ID.
            ValueError: An argument is empty.
        """

        path = (
            f"{_BASE_PATH}/by-riot-id/"
            f"{path_segment('game_name', game_name)}/"
            f"{path_segment('tag_line', tag_line)}"
        )
        return Account.from_api(self._http.get(_account_region(route), path))

    def by_puuid(self, puuid: str, *, route: Route) -> Account:
        """
        Find an account from its PUUID.
        
        Raises:
            NotFoundError: No acount has this PUUID
            ValueError: ``puuid`` is empty.
        """
        path = f"{_BASE_PATH}/by-puuid/{path_segment('puuid', puuid)}"
        return Account.from_api(self._http.get(_account_region(route), path))

