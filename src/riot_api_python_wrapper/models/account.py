"""Models for the ACcount-V1 API."""

# ==============================================
#                   IMPORTS
# ==============================================

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Self

from ..exceptions import ResponseFormatError

# ==============================================
#                   EXPORTS
# ==============================================

__all__ = ["Account"]

# ==============================================
#               HELPER FUNCTIONS
# ==============================================

def _optional_str(value: object) -> str | None:
    return value if isinstance(value, str) else None


# ==============================================
#                  DATACLASSES
# ==============================================

@dataclass
class Account:
    """A Riot account.

    Attributes:
        puuid: The account's permanent unique identifier.
        game_name: The name part of the Riot ID (the part before the ``#``).
            Riot leaves it out for accounts that have no Riot ID.
        tag_line: The tag part of the Riot ID (the part after the ``#``), or
            None under the same condition.
    """

    puuid: str
    game_name: str | None = None
    tag_line: str | None = None

    @property
    def riot_id(self) -> str | None:
        """The full Riot ID as ``Name#TAG``, or None if the account has none."""
        if self.game_name is None or self.tag_line is None:
            return None

        return f"{self.game_name}#{self.tag_line}"

    @classmethod
    def from_api(cls, data: object) -> Self:
        """
        Build an Account from Riot's JSON.

        Raises:
            ResponseFormatError: If the data is not an object with a "puuid".
        """

        if not isinstance(data, Mapping):
            raise ResponseFormatError(f"Expected an Account object, got: {data!r}")

        puuid = data.get("puuid")

        if not isinstance(puuid, str):
            raise ResponseFormatError(f"Account response has no 'puuid': {data!r}")

        return cls(
            puuid=puuid,
            game_name=_optional_str(data.get("gameName")),
            tag_line=_optional_str(data.get("tagLine"))
        )