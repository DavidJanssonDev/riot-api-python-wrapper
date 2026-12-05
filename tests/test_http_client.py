"""Tests for the HTTP transport layer, using a scripted fake Riot."""

# ==============================================
#                   IMPORTS
# ==============================================

import httpx
import pytest

from riot_api_python_wrapper import (
    BadRequestError,
    ForbiddenError,
    InternalServerError,
    NotFoundError,
    Platform,
    RateLimitError,
    RiotAPIError,
    RiotConnectionError,
    RiotTimeoutError,
    ServiceUnavailableError,
    UnauthorizedError,
)
from riot_api_python_wrapper.config import RiotConfig
from riot_api_python_wrapper.transport import HTTPClient

# ==============================================
#                   GOBAL 
# ==============================================

OK_BODY = {"ok": True}

# ==============================================
#                GLOBAL HELPERS
# ==============================================

def reply(status: int, body: object = None, headers: dict[str, str] | None = None) -> httpx.Response:
    return httpx.Response(status, json=body, headers=headers)


class Script:
    """
    A fake Riot that answers each request with the next scripted step.

    A step is either a response or an exception to raise. When the steps run
    out, the last one repeats. Every request received is recorded.
    """

    def __init__(self, *steps: httpx.Response | Exception) -> None:
        self._steps = steps
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        step = self._steps[min(len(self.requests), len(self._steps)) - 1]
        if isinstance(step, Exception):
            raise step
        # Return a copy so a repeated step is never reused after being read.
        return httpx.Response(
            step.status_code, headers=step.headers, content=step.content
        )


def make_http(script: Script, *, max_retries: int = 3) -> HTTPClient:
    config = RiotConfig(api_key="RGAPI-test", max_retries=max_retries)
    client = httpx.Client(transport=httpx.MockTransport(script))
    return HTTPClient(config, client=client)

# ==============================================
#                   TESTS
# ==============================================

# --- Building the request ---------------------------------------------------


def test_get_sends_key_and_builds_url() -> None:
    script = Script(reply(200, OK_BODY))

    with make_http(script) as http:
        result = http.get(
            Platform.EUW1,
            "/lol/status/v4/platform-data",
            params={"count": 5, "skipped": None},
        )

    assert result == OK_BODY
    (request,) = script.requests
    assert request.url.host == "euw1.api.riotgames.com"
    assert request.url.path == "/lol/status/v4/platform-data"
    assert dict(request.url.params) == {"count": "5"}
    assert request.headers["X-Riot-Token"] == "RGAPI-test"


def test_path_must_start_with_slash() -> None:
    script = Script(reply(200, OK_BODY))

    with make_http(script) as http, pytest.raises(ValueError):
        http.get(Platform.EUW1, "lol/status")

    assert script.requests == []

# --- Errors that must not be retried ----------------------------------------


def test_not_found_carries_riots_message() -> None:
    body = {"status": {"message": "Data not found", "status_code": 404}}
    script = Script(reply(404, body))

    with make_http(script) as http, pytest.raises(NotFoundError) as error:
        http.get(Platform.EUW1, "/anything")

    assert error.value.status_code == 404
    assert error.value.message == "Data not found"


@pytest.mark.parametrize(
    ("status", "error_class"),
    [
        (400, BadRequestError),
        (401, UnauthorizedError),
        (403, ForbiddenError),
        (404, NotFoundError),
    ],
)
def test_client_errors_are_not_retried(
    status: int, error_class: type[RiotAPIError], sleeps: list[float]
) -> None:
    script = Script(reply(status))

    with make_http(script) as http, pytest.raises(error_class):
        http.get(Platform.EUW1, "/anything")

    assert len(script.requests) == 1
    assert sleeps == []


# --- Rate limiting ----------------------------------------------------------


def test_rate_limit_waits_for_retry_after(sleeps: list[float]) -> None:
    script = Script(reply(429, headers={"Retry-After": "2"}), reply(200, OK_BODY))

    with make_http(script) as http:
        result = http.get(Platform.EUW1, "/anything")

    assert result == OK_BODY
    assert len(script.requests) == 2
    assert sleeps == [2.0]


def test_rate_limit_without_header_uses_backoff(sleeps: list[float]) -> None:
    script = Script(reply(429), reply(200, OK_BODY))

    with make_http(script) as http:
        http.get(Platform.EUW1, "/anything")

    assert sleeps == [0.5]


def test_very_long_rate_limit_is_raised_not_waited(sleeps: list[float]) -> None:
    script = Script(reply(429, headers={"Retry-After": "120"}))

    with make_http(script) as http, pytest.raises(RateLimitError) as error:
        http.get(Platform.EUW1, "/anything")

    assert error.value.retry_after == 120.0
    assert len(script.requests) == 1
    assert sleeps == []

# --- Riot-side failures -----------------------------------------------------


def test_server_error_recovers_on_retry(sleeps: list[float]) -> None:
    script = Script(reply(500), reply(200, OK_BODY))

    with make_http(script) as http:
        result = http.get(Platform.EUW1, "/anything")

    assert result == OK_BODY
    assert sleeps == [0.5]


def test_server_error_gives_up_after_max_retries(sleeps: list[float]) -> None:
    script = Script(reply(503))

    with (
        make_http(script, max_retries=3) as http,
        pytest.raises(ServiceUnavailableError),
    ):
        http.get(Platform.EUW1, "/anything")

    # One first attempt plus three retries, with doubling waits in between.
    assert len(script.requests) == 4
    assert sleeps == [0.5, 1.0, 2.0]


def test_zero_max_retries_means_one_attempt(sleeps: list[float]) -> None:
    script = Script(reply(500))

    with (
        make_http(script, max_retries=0) as http,
        pytest.raises(InternalServerError),
    ):
        http.get(Platform.EUW1, "/anything")

    assert len(script.requests) == 1
    assert sleeps == []

# --- Network failures -------------------------------------------------------


def test_timeout_is_wrapped_retried_and_keeps_its_cause(
    sleeps: list[float],
) -> None:
    script = Script(httpx.ReadTimeout("slow"))

    with (
        make_http(script, max_retries=3) as http,
        pytest.raises(RiotTimeoutError) as error,
    ):
        http.get(Platform.EUW1, "/anything")

    assert isinstance(error.value.__cause__, httpx.ReadTimeout)
    assert len(script.requests) == 4
    assert sleeps == [0.5, 1.0, 2.0]


def test_timeout_then_success(sleeps: list[float]) -> None:
    script = Script(httpx.ConnectTimeout("slow"), reply(200, OK_BODY))

    with make_http(script) as http:
        result = http.get(Platform.EUW1, "/anything")

    assert result == OK_BODY
    assert sleeps == [0.5]


def test_connection_failure_is_wrapped() -> None:
    script = Script(httpx.ConnectError("refused"))

    with (
        make_http(script, max_retries=0) as http,
        pytest.raises(RiotConnectionError),
    ):
        http.get(Platform.EUW1, "/anything")


# --- Bad success responses --------------------------------------------------


def test_invalid_json_on_success_is_an_error() -> None:
    script = Script(httpx.Response(200, content=b"this is not json"))

    with make_http(script) as http, pytest.raises(RiotAPIError) as error:
        http.get(Platform.EUW1, "/anything")

    assert error.value.status_code == 200