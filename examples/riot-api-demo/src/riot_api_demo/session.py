from collections.abc import Generator
from contextlib import contextmanager

from rich.console import Console

from riot_api import Account, HttpClient, HttpMethod, RiotClient

from .player import Player
from .tracker import Tracker


class Session:
    """The client, the chosen player and the progress bar that is currently active."""

    def __init__(self, api_key: str, console: Console, player: Player) -> None:
        self.console = console
        self.player = player
        self.account: Account | None = None
        self._tracker: Tracker | None = None
        self.client = RiotClient(api_key, http=HttpClient(on_request=self._on_request))

    def set_player(self, player: Player) -> None:
        self.player = player
        self.account = None

    def close(self) -> None:
        self.client.close()

    def _on_request(self, method: HttpMethod, url: str) -> None:
        if self._tracker is not None:
            self._tracker.request(method, url)

    @contextmanager
    def track(self, steps: int) -> Generator[Tracker]:
        with Tracker(self.console, steps) as tracker:
            self._tracker = tracker
            try:
                yield tracker
            finally:
                self._tracker = None

    def resolve_account(self, tracker: Tracker) -> Account:
        """Riot ID -> account. Cached, so only the first demo makes the call."""
        with tracker.step("Resolving Riot ID"):
            if self.account is None:
                self.account = self.client.account.by_riot_id(
                    self.player.platform.region,
                    self.player.game_name,
                    self.player.tag_line,
                )
            return self.account
