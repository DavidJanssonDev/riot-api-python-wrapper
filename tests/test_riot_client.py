from collections.abc import Callable

import httpx
import pytest
from game_studio_client_api import HttpClient, PayloadError
from riot_api import NotFoundError, Platform, RateLimitError, Region, RiotClient

type Handler = Callable[[httpx.Request], httpx.Response]


def make_client(handler: Handler) -> RiotClient:
    http = HttpClient(client=httpx.Client(transport=httpx.MockTransport(handler)))
    return RiotClient("test-key", http=http)

def test_account_by_riot_id() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["X-Riot-Token"] == "test-key"
        assert str(request.url) == (
            "https://europe.api.riotgames.com/riot/account/v1/accounts/by-riot-id/Name/EUW"
        )
        return httpx.Response(
            200, json={"puuid": "abc", "gameName": "Name", "tagLine": "EUW"}
        )

    account = make_client(handler).account.by_riot_id(Region.EUROPE, "Name", "EUW")

    assert account.puuid == "abc"
    assert account.game_name == "Name"


def test_summoner_by_puuid() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "euw1.api.riotgames.com"
        return httpx.Response(
            200,
            json={
                "puuid": "abc",
                "profileIconId": 1,
                "revisionDate": 123,
                "summonerLevel": 42,
            },
        )

    summoner = make_client(handler).lol.summoner.by_puuid(Platform.EUW1, "abc")

    assert summoner.summoner_level == 42


def test_wrong_field_type_raises_payload_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200, json={"puuid": 5, "gameName": "Name", "tagLine": "EUW"}
        )

    with pytest.raises(PayloadError, match="puuid"):
        make_client(handler).account.by_riot_id(Region.EUROPE, "Name", "EUW")


def test_not_found_raises() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            404, json={"status": {"message": "Data not found", "status_code": 404}}
        )

    with pytest.raises(NotFoundError, match="Data not found"):
        make_client(handler).account.by_riot_id(Region.EUROPE, "Nope", "0000")


def test_rate_limit_carries_retry_after() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, headers={"Retry-After": "7"}, json={})

    with pytest.raises(RateLimitError) as exc_info:
        make_client(handler).account.by_riot_id(Region.EUROPE, "Name", "EUW")

    assert exc_info.value.retry_after == 7.0