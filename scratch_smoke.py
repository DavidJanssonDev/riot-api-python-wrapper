from datetime import UTC, datetime, timedelta

from rich.traceback import install

from riot_api_python_wrapper import BadRequestError, MatchType, Platform, RiotClient

install()

with RiotClient() as client:
    account = client.account.by_riot_id("Hide on bush", "KR1", route=Platform.KR)
    puuid = account.puuid

    latest = client.match.ids_by_puuid(puuid, route=Platform.KR, count=5)
    print("latest:", latest)

    ranked = client.match.ids_by_puuid(
        puuid, route=Platform.KR, count=5, match_type=MatchType.RANKED
    )
    print("ranked:", ranked)

    # The next page of 5. It should continue where `latest` stopped, unless
    # the player finished a game between the two requests.
    page_two = client.match.ids_by_puuid(puuid, route=Platform.KR, start=5, count=5)
    print("page 2:", page_two)

    last_week = client.match.ids_by_puuid(
        puuid,
        route=Platform.KR,
        start_time=datetime.now(UTC) - timedelta(days=7),
        count=100,
    )
    print("games in the last 7 days:", len(last_week))

    # The library does not check count itself; Riot's answer comes back as an error.
    try:
        client.match.ids_by_puuid(puuid, route=Platform.KR, count=500)
    except BadRequestError as error:
        print("Riot rejected count=500:", error)

    # A time without a timezone is rejected locally, before any request is sent.
    try:
        client.match.ids_by_puuid(puuid, route=Platform.KR, start_time=datetime.now())
    except ValueError as error:
        print("Rejected locally:", error)