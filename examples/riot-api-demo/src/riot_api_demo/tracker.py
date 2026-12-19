from collections.abc import Generator
from contextlib import contextmanager
from types import TracebackType
from typing import Self
from urllib.parse import urlsplit

from rich.console import Console
from rich.markup import escape
from rich.progress import (
    BarColumn,
    Progress,
    SpinnerColumn,
    TaskProgressColumn,
    TextColumn,
)
from rich.table import Column

from riot_api import HttpMethod


def _shorten(url: str) -> str:
    """Show host and path, with long segments (PUUIDs) cut short."""
    parts = urlsplit(url)
    segments = [s if len(s) <= 24 else f"{s[:8]}…" for s in parts.path.split("/")]
    return f"{parts.netloc}{'/'.join(segments)}"


class Tracker:
    """A progress bar whose status text follows what the code is doing."""

    def __init__(self, console: Console, steps: int) -> None:
        self._steps = steps
        self._label = ""
        self._progress = Progress(
            SpinnerColumn(),
            TextColumn(
                "{task.description}",
                table_column=Column(no_wrap=True, overflow="ellipsis", ratio=1),
            ),
            BarColumn(bar_width=24),
            TaskProgressColumn(),
            console=console,
            expand=True,
        )
        self._task = self._progress.add_task("Starting", total=steps)

    def __enter__(self) -> Self:
        self._progress.start()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        if exc_type is None:
            self._progress.update(
                self._task, completed=self._steps, description="[green]Done"
            )
        else:
            self._progress.update(self._task, description="[red]Failed")
        self._progress.stop()

    @contextmanager
    def step(self, label: str) -> Generator[None]:
        """One logical step: sets the status, advances the bar when it finishes."""
        self._label = label
        self._progress.update(self._task, description=escape(label))
        yield
        self._progress.advance(self._task)

    def request(self, method: HttpMethod, url: str) -> None:
        """Called by the HTTP layer right before a request is sent."""
        status = f"{escape(self._label)} [dim]{method.value} {escape(_shorten(url))}[/]"
        self._progress.update(self._task, description=status)
