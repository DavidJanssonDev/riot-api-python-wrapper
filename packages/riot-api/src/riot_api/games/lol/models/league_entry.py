from dataclasses import dataclass
from typing import Self

from game_studio_client_api import JsonObject, get_int, get_str


@dataclass(frozen=True, slots=True)
class LeagueEntry:
    queue_type: str
    tier: str
    rank: str
    league_points: int
    wins: int
    losses: int

    @classmethod
    def from_payload(cls, data: JsonObject) -> Self:
        return cls(
            queue_type=get_str(data, "queueType"),
            tier=get_str(data, "tier"),
            rank=get_str(data, "rank"),
            league_points=get_int(data, "leaguePoints"),
            wins=get_int(data, "wins"),
            losses=get_int(data, "losses"),
        )
