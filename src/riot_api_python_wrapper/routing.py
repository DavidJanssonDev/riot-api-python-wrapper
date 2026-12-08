"""Riot API routing values.

Riot serves requests from two kinds of hosts:

* Platform routes (``euw1``, ``na1``, ...) for most per-player League of
  Legends and TFT endpoints.
* Regional routes (``europe``, ``americas``, ...) for endpoints that combine
  several platforms, such as Match-V5 and Account-V1.

Both are used as the first part of the host name, for example
``euw1.api.riotgames.com`` or ``europe.api.riotgames.com``.
"""


# ==============================================
#                   IMPORTS
# ==============================================

from enum import StrEnum
from typing import Self

# ==============================================
#            GLOBAL & EXPORTS
# ==============================================

__all__ = [
    "Platform", 
    "Region", 
    "Route"
]

# ==============================================
#                   CLASSES
# ==============================================

class _RouteBase(StrEnum):
    """Shared behaviour for routing enums."""

    @classmethod
    def _missing_(cls, value: object) -> Self | None:
        # Allow case-insensitive lookups, e.g. Platform("EUW1").
        if isinstance(value, str):
            lowered = value.lower()
            for member in cls:
                if member.value == lowered:
                    return member
        return None

    @property
    def host(self) -> str:
        """The host name Riot serves this route from."""
        return f"{self.value}.api.riotgames.com"

class Region(_RouteBase):
    """Regional routing values."""

    AMERICAS = "americas"
    EUROPE = "europe"
    ASIA = "asia"
    SEA = "sea"

    @property
    def account_region(self) -> Region:
        """The region to use for Account-V1, which does not accept SEA.

        Riot serves identical account data from every cluster, so SEA maps to
        the nearest accepted one, ASIA.
        """
        return Region.ASIA if self is Region.SEA else self


class Platform(_RouteBase):
    """Platform routing values (one per game server)."""

    NA1 = "na1"
    BR1 = "br1"
    LA1 = "la1"
    LA2 = "la2"
    JP1 = "jp1"
    KR = "kr"
    ME1 = "me1"
    EUN1 = "eun1"
    EUW1 = "euw1"
    TR1 = "tr1"
    RU = "ru"
    OC1 = "oc1"
    PH2 = "ph2"
    SG2 = "sg2"
    TH2 = "th2"
    TW2 = "tw2"
    VN2 = "vn2"

    @property
    def region(self) -> Region:
        """The regional route that covers this platform (League of Legends
        Match-V5 and TFT match history)."""
        return _PLATFORM_REGIONS[self]


# Any value Riot accepts as the first part of an API host name.
type Route = Platform | Region

_PLATFORM_REGIONS: dict[Platform, Region] = {
    Platform.NA1: Region.AMERICAS,
    Platform.BR1: Region.AMERICAS,
    Platform.LA1: Region.AMERICAS,
    Platform.LA2: Region.AMERICAS,
    Platform.EUN1: Region.EUROPE,
    Platform.EUW1: Region.EUROPE,
    Platform.TR1: Region.EUROPE,
    Platform.RU: Region.EUROPE,
    Platform.ME1: Region.EUROPE,
    Platform.KR: Region.ASIA,
    Platform.JP1: Region.ASIA,
    Platform.OC1: Region.SEA,
    Platform.PH2: Region.SEA,
    Platform.SG2: Region.SEA,
    Platform.TH2: Region.SEA,
    Platform.TW2: Region.SEA,
    Platform.VN2: Region.SEA,
}

# Fail at import time if a platform is added without a region.
_unmapped = set(Platform) - set(_PLATFORM_REGIONS)
if _unmapped:
    raise RuntimeError(
        f"Platforms without a region: {sorted(p.name for p in _unmapped)}"
    )


def to_region(route: Route) -> Region:
    """Return the regional route for any route.

    A ``Platform`` is mapped to the region that covers it; a ``Region`` is
    returned unchanged.
    """
    return route.region if isinstance(route, Platform) else route