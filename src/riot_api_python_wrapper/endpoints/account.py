"""Account-V1 endpoints."""

# ==============================================
#                   IMPORTS
# ==============================================

from urllib.parse import quote

from ..models import Account
from ..routing import Platform, Region, Route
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
    region = route.region if isinstance(route, Platform) else route
    return region.account_region

def _segment(name: str, value: str) -> str:
    """Validate a user-supplied path segment and perent-encode it"""
    if not value.strip():
        raise ValueError(f"{name} must not be empty")

    # safe="" also encodes "/" so a value can never change the URL's structure.
    return quote(value, safe="")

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
            f"{_segment('game_name', game_name)}/{_segment('tag_line', tag_line)}"
        )
        return Account.from_api(self._http.get(_account_region(route), path))

    def by_puuid(self, puuid: str, *, route: Route) -> Account:
        """
        Find an account from its PUUID.
        
        Raises:
            NotFoundError: No acount has this PUUID
            ValueError: ``puuid`` is empty.
        """
        path = f"{_BASE_PATH}/by-puuid/{_segment('puuid', puuid)}"
        return Account.from_api(self._http.get(_account_region(route), path))

