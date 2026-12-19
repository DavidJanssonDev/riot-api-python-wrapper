from dataclasses import dataclass
from typing import Self

from game_studio_client_api import JsonObject, get_bool, get_int, get_str


@dataclass(frozen=True, slots=True)
class Participant:
    puuid: str
    champion_name: str
    kills: int
    deaths: int
    assists: int
    win: bool
    team_position: str

    @classmethod
    def from_payload(cls, data: JsonObject) -> Self:
        return cls(
            puuid=get_str(data, "puuid"),
            champion_name=get_str(data, "championName"),
            kills=get_int(data, "kills"),
            deaths=get_int(data, "deaths"),
            assists=get_int(data, "assists"),
            win=get_bool(data, "win"),
            team_position=get_str(data, "teamPosition"),
        )
