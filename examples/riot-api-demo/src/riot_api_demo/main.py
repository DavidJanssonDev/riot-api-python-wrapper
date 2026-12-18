import os
import sys

from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.table import Table
from riot_api import (
    AuthenticationError,
    NotFoundError,
    Platform,
    RateLimitError,
    RiotApiError,
    RiotClient,
    TransportError,
)

USAGE = 'usage: riot-demo "Name#TAG" [platform]   (platform defaults to euw1)'

console = Console()
error_console = Console(stderr=True)

def fail(message: str, code: int = 1) -> int:
    error_console.print(f"[bold red]error:[/] {escape(message)}")
    return code


def parse_riot_id(value: str) -> tuple[str, str]:
    game_name, separator, tag_line = value.rpartition("#")
    if not separator or not game_name or not tag_line:
        raise ValueError(f"'{value}' is not a Riot ID, expected Name#TAG")
    return game_name, tag_line


def main() -> int:
    args = sys.argv[1:]
    
    if not args:
        print(USAGE, file=sys.stderr)
        return 2

    API_KEY = os.environ.get("RIOT_API_KEY")
    if not API_KEY:
        return fail("set the RIOT_API_KEY enviroment variable", code=2)
    
    
    try:
        game_name, tag_line = parse_riot_id(args[0])
        platform = Platform(args[1].lower()) if len(args) > 1 else Platform.EUW1
    except ValueError as exc:
        return fail(str(exc), code=2)

    try:
        with RiotClient(API_KEY) as client, console.status("Looking up player..."): 
            account = client.account.by_riot_id(platform.region, game_name, tag_line)
            summoner = client.lol.summoner.by_puuid(platform, account.puuid)

    except NotFoundError:
        return fail(f"no account found for {game_name}#{tag_line}")
    except AuthenticationError:
        return fail("riot rejected the API key (development keys expire after 24 hours)")
    except RateLimitError as exc:
        return fail(f"rate limited, retry after {exc.retry_after} seconds")
    except RiotApiError as exc:
        return fail(f"Riot API error (HTTP {exc.status_code}): {exc.message}")
    except TransportError as exc:
        return fail(f"Network error: {exc.message}")

    table = Table.grid(padding=(0, 2))

    table.add_column(style="bold cyan", no_wrap=True)
    table.add_column(overflow="fold")

    table.add_row("PUUID", account.puuid)
    table.add_row("Platform", f"{platform.value} [dim](region {platform.region.value})[/]")
    table.add_row("Level", str(summoner.summoner_level))
    table.add_row("Icon ID", str(summoner.profile_icon_id))

    title = f"[bold]{escape(account.game_name)}[/][dim]#{escape(account.tag_line)}[/]"
    console.print(Panel(table, title=title, border_style="cyan", expand=False))
    return 0