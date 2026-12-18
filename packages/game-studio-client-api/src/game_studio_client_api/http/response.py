from collections.abc import Mapping
from dataclasses import dataclass

from game_studio_client_api.json_types import JsonValue


@dataclass(frozen=True, slots=True)
class HttpResponse:
    status_code: int
    headers: Mapping[str, str]
    payload: JsonValue = None

    @property
    def ok(self) -> bool:
        return 200 <= self.status_code < 300

