from datetime import UTC, datetime

from rich.markup import escape
from rich.panel import Panel
from rich.table import Table

from riot_api import Account, Match

from .session import Session

QUEUE_NAMES = {
    "RANKED_SOLO_5x5": "Solo/Duo",
    "RANKED_FLEX_SR": "Flex 5v5",
}


def _title(account: Account) -> str:
    return f"[bold]{escape(account.game_name)}[/][dim]#{escape(account.tag_line)}[/]"


def account_lookup(session: Session) -> None:
    player = session.player

    with session.track(steps=2) as tracker:
        account = session.resolve_account(tracker)
        with tracker.step("Loading summoner profile"):
            summoner = session.client.lol.summoner.by_puuid(
                player.platform, account.puuid
            )

    platform = player.platform
    table = Table.grid(padding=(0, 2))
    table.add_column(style="bold cyan", no_wrap=True)
    table.add_column(overflow="fold")
    table.add_row("PUUID", account.puuid)
    table.add_row(
        "Platform", f"{platform.value} [dim](region {platform.region.value})[/]"
    )
    table.add_row("Level", str(summoner.summoner_level))
    table.add_row("Icon ID", str(summoner.profile_icon_id))
    session.console.print(
        Panel(table, title=_title(account), border_style="cyan", expand=False)
    )


def ranked_stats(session: Session) -> None:
    player = session.player

    with session.track(steps=2) as tracker:
        account = session.resolve_account(tracker)
        with tracker.step("Loading ranked entries"):
            entries = session.client.lol.league.entries_by_puuid(
                player.platform, account.puuid
            )

    if not entries:
        session.console.print("[yellow]No ranked entries: this player is unranked.[/]")
        return

    table = Table(title=f"Ranked stats for {escape(account.game_name)}")
    table.add_column("Queue")
    table.add_column("Rank")
    table.add_column("LP", justify="right")
    table.add_column("W/L", justify="right")
    table.add_column("Win rate", justify="right")
    for entry in entries:
        games = entry.wins + entry.losses
        win_rate = f"{entry.wins / games:.0%}" if games else "-"
        table.add_row(
            QUEUE_NAMES.get(entry.queue_type, entry.queue_type),
            f"{entry.tier.title()} {entry.rank}",
            str(entry.league_points),
            f"{entry.wins}/{entry.losses}",
            win_rate,
        )
    session.console.print(table)


def champion_mastery(session: Session) -> None:
    player = session.player

    with session.track(steps=2) as tracker:
        account = session.resolve_account(tracker)
        with tracker.step("Loading top champion mastery"):
            masteries = session.client.lol.mastery.top_by_puuid(
                player.platform, account.puuid, count=5
            )

    if not masteries:
        session.console.print("[yellow]No champion mastery found.[/]")
        return

    table = Table(title=f"Top champions for {escape(account.game_name)}")
    table.add_column("Champion ID", justify="right")
    table.add_column("Level", justify="right")
    table.add_column("Points", justify="right")
    table.add_column("Last played")
    for mastery in masteries:
        last_played = datetime.fromtimestamp(mastery.last_play_time / 1000, tz=UTC)
        table.add_row(
            str(mastery.champion_id),
            str(mastery.champion_level),
            f"{mastery.champion_points:,}",
            last_played.strftime("%Y-%m-%d"),
        )
    session.console.print(table)
    session.console.print(
        "[dim]Champion names need Riot's Data Dragon, so the demo shows IDs.[/]"
    )


def latest_match(session: Session) -> None:
    player = session.player
    region = player.platform.region
    match: Match | None = None

    with session.track(steps=3) as tracker:
        account = session.resolve_account(tracker)
        with tracker.step("Finding latest match ID"):
            match_ids = session.client.lol.match.ids_by_puuid(
                region, account.puuid, count=1
            )
        if match_ids:
            with tracker.step("Downloading match details"):
                match = session.client.lol.match.by_id(region, match_ids[0])

    if match is None:
        session.console.print("[yellow]No matches found for this player.[/]")
        return

    info = match.info
    minutes, seconds = divmod(info.game_duration, 60)
    me = next((p for p in info.participants if p.puuid == account.puuid), None)

    summary = Table.grid(padding=(0, 2))
    summary.add_column(style="bold cyan", no_wrap=True)
    summary.add_column()
    summary.add_row("Match", match.match_id)
    summary.add_row("Mode", f"{info.game_mode} [dim](queue {info.queue_id})[/]")
    summary.add_row("Duration", f"{minutes}:{seconds:02d}")
    if me is not None:
        result = "[green]Victory[/]" if me.win else "[red]Defeat[/]"
        summary.add_row("Result", result)
        summary.add_row(
            "You", f"{me.champion_name}  {me.kills}/{me.deaths}/{me.assists}"
        )
    session.console.print(
        Panel(summary, title=_title(account), border_style="cyan", expand=False)
    )

    players = Table(title="Participants")
    players.add_column("Champion")
    players.add_column("K/D/A", justify="right")
    players.add_column("Position")
    players.add_column("Result")
    for p in info.participants:
        players.add_row(
            p.champion_name,
            f"{p.kills}/{p.deaths}/{p.assists}",
            p.team_position or "-",
            "Win" if p.win else "Loss",
            style="bold" if p.puuid == account.puuid else None,
        )
    session.console.print(players)
