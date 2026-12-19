from collections.abc import Callable

import httpx
from game_studio_client_api import HttpClient

from riot_api import Platform, Region, RiotClient

type Handler = Callable[[httpx.Request], httpx.Response]


def make_client(handler: Handler) -> RiotClient:
    http = HttpClient(client=httpx.Client(transport=httpx.MockTransport(handler)))
    return RiotClient("test-key", http=http)

def test_league_entries_by_puuid() -> None:
    
    
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/lol/league/v4/entries/by-puuid/abc"
        return httpx.Response(
            200,
            json=[
                {
                    "queueType": "RANKED_SOLO_5x5",
                    "tier": "GOLD",
                    "rank": "II",
                    "leaguePoints": 45,
                    "wins": 10,
                    "losses": 8,
                }
            ],
        )

    entries = make_client(handler).lol.league.entries_by_puuid(Platform.EUW1, "abc")

    assert len(entries) == 1
    assert entries[0].tier == "GOLD"
    assert entries[0].wins == 10

def test_match_ids_and_match() -> None:
    
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/ids"):
            assert request.url.params["count"] == "1"
            return httpx.Response(200, json=["EUW1_1"])
        return httpx.Response(
            200,
            json={
                "metadata": {"matchId": "EUW1_1"},
                "info": {
                    "gameMode": "CLASSIC",
                    "gameDuration": 1800,
                    "queueId": 420,
                    "participants": [
                        {
                            "puuid": "abc",
                            "championName": "Ahri",
                            "kills": 5,
                            "deaths": 2,
                            "assists": 7,
                            "win": True,
                            "teamPosition": "MIDDLE",
                        }
                    ],
                },
            },
        )

    client = make_client(handler)
    match_ids = client.lol.match.ids_by_puuid(Region.EUROPE, "abc", count=1)
    match = client.lol.match.by_id(Region.EUROPE, match_ids[0])

    assert match_ids == ["EUW1_1"]
    assert match.match_id == "EUW1_1"
    assert match.info.participants[0].champion_name == "Ahri"
    assert match.info.participants[0].win is True