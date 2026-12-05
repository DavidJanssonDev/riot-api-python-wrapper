"""Tests for the Account-V1 endpoint, using a fake Riot."""

# ==============================================
#                   IMPORTS
# ==============================================

import httpx
import pytest

from riot_api_python_wrapper import (
    Account,
    Platform,
    Region,
    ResponseFormatError,
)
from riot_api_python_wrapper.config import RiotConfig
from riot_api_python_wrapper.endpoints import AccountAPI
from riot_api_python_wrapper.routing import Route
from riot_api_python_wrapper.transport import HTTPClient

# ==============================================
#                   GOBAL 
# ==============================================

BASE = "/riot/account/v1/accounts"
FULL_ACCOUNT = {"puuid": "puuid-123", "gameName": "Hide on bush", "tagLine": "KR1"}

# ==============================================
#                GLOBAL HELPERS
# ==============================================

class FakeRiot:
    """A fake Riot that answers every request the same way and records them."""

    def __init__(self, body: object = None) -> None:
        self.body = FULL_ACCOUNT if body is None else body
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        return httpx.Response(200, json=self.body)


def make_api(fake: FakeRiot) -> AccountAPI:
    config = RiotConfig(api_key="RGAPI-test")
    client = httpx.Client(transport=httpx.MockTransport(fake))
    return AccountAPI(HTTPClient(config, client=client))

# ==============================================
#                   TESTS
# ==============================================

# --- Parsing ----------------------------------------------------------------


def test_by_riot_id_returns_an_account() -> None:
    fake = FakeRiot()

    account = make_api(fake).by_riot_id("Hide on bush", "KR1", route=Platform.KR)

    assert account == Account(
        puuid="puuid-123", game_name="Hide on bush", tag_line="KR1"
    )
    assert account.riot_id == "Hide on bush#KR1"


def test_by_puuid_returns_an_account() -> None:
    fake = FakeRiot()

    account = make_api(fake).by_puuid("puuid-123", route=Platform.KR)

    assert account.puuid == "puuid-123"
    (request,) = fake.requests
    assert request.url.raw_path == f"{BASE}/by-puuid/puuid-123".encode()


def test_account_without_a_riot_id() -> None:
    fake = FakeRiot({"puuid": "puuid-123"})

    account = make_api(fake).by_puuid("puuid-123", route=Platform.EUW1)

    assert account.game_name is None
    assert account.tag_line is None
    assert account.riot_id is None


@pytest.mark.parametrize("body", [{"gameName": "NoPuuid"}, {"puuid": 42}, [], "text"])
def test_unexpected_response_shape_is_a_format_error(body: object) -> None:
    fake = FakeRiot(body)

    with pytest.raises(ResponseFormatError):
        make_api(fake).by_puuid("puuid-123", route=Platform.EUW1)

# --- Building the URL -------------------------------------------------------


@pytest.mark.parametrize(
    ("game_name", "encoded"),
    [
        ("Hide on bush", "Hide%20on%20bush"),
        ("a/b", "a%2Fb"),
        ("x#y", "x%23y"),
        ("Ünïcode", "%C3%9Cn%C3%AFcode"),
    ],
)
def test_names_are_percent_encoded(game_name: str, encoded: str) -> None:
    fake = FakeRiot()

    make_api(fake).by_riot_id(game_name, "TAG", route=Platform.EUW1)

    (request,) = fake.requests
    expected = f"{BASE}/by-riot-id/{encoded}/TAG"
    assert request.url.raw_path == expected.encode()


def test_request_carries_the_api_key() -> None:
    fake = FakeRiot()

    make_api(fake).by_puuid("puuid-123", route=Platform.EUW1)

    (request,) = fake.requests
    assert request.headers["X-Riot-Token"] == "RGAPI-test"


# --- Routing ----------------------------------------------------------------


@pytest.mark.parametrize(
    ("route", "host"),
    [
        (Platform.EUW1, "europe.api.riotgames.com"),
        (Platform.NA1, "americas.api.riotgames.com"),
        (Platform.KR, "asia.api.riotgames.com"),
        # Account-V1 does not accept SEA, so SEA is sent to ASIA instead.
        (Platform.OC1, "asia.api.riotgames.com"),
        (Region.SEA, "asia.api.riotgames.com"),
        (Region.EUROPE, "europe.api.riotgames.com"),
    ],
)
def test_requests_go_to_a_region_account_v1_accepts(route: Route, host: str) -> None:
    fake = FakeRiot()

    make_api(fake).by_puuid("puuid-123", route=route)

    (request,) = fake.requests
    assert request.url.host == host


# --- Bad arguments ----------------------------------------------------------


@pytest.mark.parametrize(
    ("game_name", "tag_line"),
    [("", "KR1"), ("Hide on bush", ""), ("Hide on bush", "   ")],
)
def test_empty_riot_id_parts_are_rejected(game_name: str, tag_line: str) -> None:
    fake = FakeRiot()

    with pytest.raises(ValueError, match="must not be empty"):
        make_api(fake).by_riot_id(game_name, tag_line, route=Platform.KR)

    assert fake.requests == []


def test_empty_puuid_is_rejected() -> None:
    fake = FakeRiot()

    with pytest.raises(ValueError, match="must not be empty"):
        make_api(fake).by_puuid("", route=Platform.KR)

    assert fake.requests == []