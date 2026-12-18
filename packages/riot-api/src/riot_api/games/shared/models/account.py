from dataclasses import dataclass
from typing import Self

from game_studio_client_api import JsonObject, get_str


@dataclass(frozen=True, slots=True)
class Account:
    puuid: str
    game_name: str
    tag_line: str

    @classmethod
    def from_payload(cls, data: JsonObject) -> Self:
        return cls(
            puuid=get_str(data, "puuid"),
            game_name=get_str(data, "gameName"),
            tag_line=get_str(data, "tagLine"),
        )