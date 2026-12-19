from dataclasses import dataclass
from typing import Self

from riot_api import Platform


@dataclass(frozen=True, slots=True)
class Player:
    game_name: str
    tag_line: str
    platform: Platform

    @property
    def label(self) -> str:
        return f"{self.game_name}#{self.tag_line}"

    @classmethod
    def parse(cls, riot_id: str, platform: Platform) -> Self:
        game_name, separator, tag_line = riot_id.strip().rpartition("#")
        if not separator or not game_name.strip() or not tag_line.strip():
            raise ValueError(f"'{riot_id}' is not a Riot ID, expected Name#TAG")
        return cls(game_name.strip(), tag_line.strip(), platform)
