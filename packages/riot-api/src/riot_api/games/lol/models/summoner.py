from dataclasses import dataclass
from typing import Self

from game_studio_client_api import JsonObject, get_int, get_str


@dataclass(frozen=True, slots=True)
class Summoner:
    puuid: str
    profile_icon_id: int
    revision_date: int
    summoner_level: int

    @classmethod
    def from_payload(cls, data: JsonObject) -> Self:
        return cls(
            puuid=get_str(data, "puuid"),
            profile_icon_id=get_int(data, "profileIconId"),
            revision_date=get_int(data, "revisionDate"),
            summoner_level=get_int(data, "summonerLevel"),
        )