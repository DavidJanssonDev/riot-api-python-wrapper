from dataclasses import dataclass
from typing import Self

from game_studio_client_api import JsonObject, get_int


@dataclass(frozen=True, slots=True)
class ChampionMastery:
    champion_id: int
    champion_level: int
    champion_points: int
    last_play_time: int  # Unix time in milliseconds

    @classmethod
    def from_payload(cls, data: JsonObject) -> Self:
        return cls(
            champion_id=get_int(data, "championId"),
            champion_level=get_int(data, "championLevel"),
            champion_points=get_int(data, "championPoints"),
            last_play_time=get_int(data, "lastPlayTime"),
        )
