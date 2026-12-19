from dataclasses import dataclass
from typing import Self

from game_studio_client_api import JsonObject, get_int, get_objects, get_str

from riot_api.games.lol.models.participant import Participant


@dataclass(frozen=True, slots=True)
class MatchInfo:
    game_mode: str
    game_duration: int  # seconds
    queue_id: int
    participants: tuple[Participant, ...]

    @classmethod
    def from_payload(cls, data: JsonObject) -> Self:
        return cls(
            game_mode=get_str(data, "gameMode"),
            game_duration=get_int(data, "gameDuration"),
            queue_id=get_int(data, "queueId"),
            participants=tuple(
                Participant.from_payload(item) for item in get_objects(data, "participants")
            ),
        )
