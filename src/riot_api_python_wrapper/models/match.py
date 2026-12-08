"""Models for the Match-V5 API."""

# ==============================================
#                   IMPORTS
# ==============================================

from enum import StrEnum

from ..exceptions import ResponseFormatError

# ==============================================
#                   EXPORTS
# ==============================================

__all__ = ["MatchType", "parse_match_ids"]

# ==============================================
#                   ENUMS
# ==============================================

class MatchType(StrEnum):
    """The kinds of match Riot can filter a match list by."""

    RANKED = "ranked"
    NORMAL = "normal"
    TOURNEY = "tourney"
    TUTORIAL = "tutorial"

# ==============================================
#               HELPER FUNCTIONS
# ==============================================

def parse_match_ids(data: object) -> list[str]:
    """
    Check that a response is a list of match ID strings.

    Raises:
        ResponseFormatError: If the data is not a list of strings.
    """
    if not isinstance(data, list):
        raise ResponseFormatError(f"Expected a list of match IDs, got: {data!r}")
    ids = [item for item in data if isinstance(item, str)]
    if len(ids) != len(data):
        raise ResponseFormatError(f"Expected a list of match IDs, got: {data!r}")
    return ids