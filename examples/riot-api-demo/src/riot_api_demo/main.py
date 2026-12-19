import os
from collections.abc import Callable

from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table

from riot_api import (
    AuthenticationError,
    NotFoundError,
    PayloadError,
    Platform,
    RateLimitError,
    RiotApiError,
    TransportError,
)

from .demos import account_lookup, champion_mastery, latest_match, ranked_stats
from .player import Player
from .session import Session

type Demo = Callable[[Session], None]

MENU: dict[str, tuple[str, Demo]] = {
    "1": ("Account lookup  [dim](account-v1, summoner-v4)[/]", account_lookup),
    "2": ("Ranked stats  [dim](league-v4)[/]", ranked_stats),
    "3": ("Champion mastery  [dim](champion-mastery-v4)[/]", champion_mastery),
    "4": ("Latest match  [dim](match-v5)[/]", latest_match),
}


def describe(exc: RiotApiError | TransportError | PayloadError) -> str:
    if isinstance(exc, NotFoundError):
        return "not found (check the Riot ID and platform)"
    if isinstance(exc, AuthenticationError):
        return "Riot rejected the API key (development keys expire after 24 hours)"
    if isinstance(exc, RateLimitError):
        return f"rate limited, retry after {exc.retry_after} seconds"
    if isinstance(exc, RiotApiError):
        return f"Riot API error (HTTP {exc.status_code}): {exc.message}"
    if isinstance(exc, TransportError):
        return f"network error: {exc.message}"
    return f"unexpected response shape: {exc.message}"


def ask_player(console: Console) -> Player:
    while True:
        riot_id = Prompt.ask("Riot ID [dim](Name#TAG)[/]", console=console)
        platform = Platform(
            Prompt.ask(
                "Platform",
                choices=[p.value for p in Platform],
                default=Platform.EUW1.value,
                console=console,
            )
        )
        try:
            return Player.parse(riot_id, platform)
        except ValueError as exc:
            console.print(f"[bold red]error:[/] {escape(str(exc))}")


def show_menu(console: Console, player: Player) -> None:
    table = Table.grid(padding=(0, 2))
    table.add_column(style="bold cyan", no_wrap=True)
    table.add_column()

    for key, (label, _) in MENU.items():
        table.add_row(key, label)

    table.add_row("p", "Change player")
    table.add_row("q", "Quit")

    title = f"[bold]{escape(player.label)}[/] [dim]{player.platform.value}[/]"

    console.print()
    console.print(Panel(table, title=title, border_style="cyan", expand=False))


def run(session: Session, demo: Demo) -> None:
    try:
        demo(session)
    except (RiotApiError, TransportError, PayloadError) as exc:
        session.console.print(f"[bold red]error:[/] {escape(describe(exc))}")


def main() -> int:
    console = Console()

    api_key = os.environ.get("RIOT_API_KEY")

    if not api_key:
        console.print("[bold red]error:[/] set the RIOT_API_KEY environment variable")
        return 2

    console.print(Panel("[bold]riot_api demo[/]", border_style="cyan", expand=False))

    try:
        session = Session(api_key, console, ask_player(console))
        try:
            while True:
                show_menu(console, session.player)
                choice = Prompt.ask(
                    "Choose",
                    choices=[*MENU, "p", "q"],
                    default="1",
                    console=console,
                )
                if choice == "q":
                    return 0
                if choice == "p":
                    session.set_player(ask_player(console))
                    continue
                console.print()
                run(session, MENU[choice][1])
        finally:
            session.close()
    except KeyboardInterrupt, EOFError:
        console.print("\n[dim]Bye.[/]")
        return 0
