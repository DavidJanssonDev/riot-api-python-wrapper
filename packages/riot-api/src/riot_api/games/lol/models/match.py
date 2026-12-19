from dataclasses import dataclass
from typing import Self

from game_studio_client_api import JsonObject, get_object, get_str

from riot_api.games.lol.models.match_info import MatchInfo


@dataclass(frozen=True, slots=True)
class Match:
    match_id: str
    info: MatchInfo

    @classmethod
    def from_payload(cls, data: JsonObject) -> Self:
        metadata = get_object(data, "metadata")
        return cls(
            match_id=get_str(metadata, "matchId"),
            info=MatchInfo.from_payload(get_object(data, "info")),
        )
