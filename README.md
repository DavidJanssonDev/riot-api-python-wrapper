# riot-api-python-wrapper

A strictly typed Python client for the Riot Games API, built on a small generic core that other game studios' APIs can reuse.

> **Status:** early development. Not published on PyPI yet. See [ROADMAP.md](ROADMAP.md).

## Features

- Typed responses: every endpoint returns frozen dataclasses, never raw dictionaries.
- No `Any` anywhere in the code. Pyright runs in strict mode and Ruff bans `Any` annotations.
- Platform and regional routing handled for you (`Platform.EUW1` → `Region.EUROPE`).
- One exception hierarchy, with separate errors for bad keys, missing data, rate limits, network failures and unexpected response shapes.
- A generic HTTP layer on httpx that supports every HTTP method and has a request hook.
- Tests run without network access, using `httpx.MockTransport`.

### Implemented endpoints

| Riot API | Call |
|---|---|
| account-v1 | `client.account.by_riot_id(region, game_name, tag_line)` |
| summoner-v4 | `client.lol.summoner.by_puuid(platform, puuid)` |
| league-v4 | `client.lol.league.entries_by_puuid(platform, puuid)` |
| champion-mastery-v4 | `client.lol.mastery.top_by_puuid(platform, puuid, count=3)` |
| match-v5 | `client.lol.match.ids_by_puuid(region, puuid, count=5)` and `client.lol.match.by_id(region, match_id)` |

## Quick start

You need [uv](https://docs.astral.sh/uv/), Python 3.15 (see the roadmap for lowering this before release) and a Riot API key from <https://developer.riotgames.com>. Development keys expire after 24 hours.

```bash
git clone <your-repo-url>
cd riot-api-python-wrapper
uv sync --all-packages
```

Copy `.env.example` to `.env`, put your key in it, then run the interactive demo:

```bash
uv run --env-file .env riot-demo
```

The demo is a menu with a progress bar for each part: account lookup, ranked stats, champion mastery and latest match.

## Usage

```python
import os

from riot_api import NotFoundError, Platform, RiotClient

with RiotClient(os.environ["RIOT_API_KEY"]) as client:
    platform = Platform.EUW1

    try:
        account = client.account.by_riot_id(platform.region, "GameName", "TAG")
    except NotFoundError:
        raise SystemExit("No such Riot ID")

    summoner = client.lol.summoner.by_puuid(platform, account.puuid)
    print(summoner.summoner_level)

    for entry in client.lol.league.entries_by_puuid(platform, account.puuid):
        print(entry.queue_type, entry.tier, entry.rank, entry.league_points)
```

### Errors

All errors come from `riot_api` and share a base class.

| Exception | Meaning |
|---|---|
| `AuthenticationError` | 401 or 403: bad, expired or unauthorised API key |
| `NotFoundError` | 404: the thing doesn't exist |
| `RateLimitError` | 429: has `retry_after` in seconds |
| `RiotApiError` | any other error response (has `status_code` and `message`) |
| `TransportError` | the request never got a response (timeout, DNS, connection) |
| `PayloadError` | a response didn't have the shape the model expects |

## Architecture

Four layers. The generic ones live in `game-studio-client-api`, and everything Riot-specific lives in `riot-api`.

```
4. Game clients      LeagueClient             what users touch
3. Endpoints         SummonerEndpoint, ...    JSON -> typed models
2. Studio core       RiotCore                 API key, routing, error mapping
1. HTTP core         HttpClient (httpx)       all HTTP methods, timeouts, hooks
```

Dependencies only point downwards. `game-studio-client-api` never imports `riot-api`, so another studio can be added next to it without changing the generic code.

## Repository layout

```
riot-api-python-wrapper/
├── pyproject.toml                    uv workspace root, ruff, pyright, pytest
├── packages/
│   ├── game-studio-client-api/       generic: HttpClient, StudioCore, Endpoint, GameClient
│   │   └── src/game_studio_client_api/
│   │       ├── http/                 layer 1
│   │       ├── core/                 layer 2 base class
│   │       ├── adapters/             layer 3 base class
│   │       ├── clients/              layer 4 base class
│   │       ├── json_types.py         JsonValue, JsonObject, QueryParams
│   │       └── payload.py            get_str, get_int, get_bool, get_object, get_objects
│   └── riot-api/                     the Riot implementation
│       └── src/riot_api/
│           ├── client.py             RiotClient
│           ├── core/                 RiotCore, routing, errors
│           └── games/
│               ├── shared/           endpoints and models used by every game (account-v1)
│               └── lol/              endpoints/, models/ and client.py for League of Legends
├── examples/
│   └── riot-api-demo/                interactive demo built with rich
└── tests/                            pytest, no network needed
```

## Development

```bash
uv run ruff check .
uv run pyright
uv run pytest
```

Run all three before every commit. The project rules are:

- Strict typing with no `Any`.
- At most one dataclass per file in `models/`.
- Tests use `httpx.MockTransport` and never call the real API.

### Adding an endpoint

1. **Model.** Create `games/<game>/models/<name>.py` with one frozen dataclass and a `from_payload(cls, data: JsonObject) -> Self` method that reads fields with `get_str`, `get_int` and the other helpers.
2. **Endpoint.** Create `games/<game>/endpoints/<name>.py` with a class that extends `Endpoint[Route]` and calls `_get_object`, `_get_objects` or `_get_strings`.
3. **Attach it.** Add the endpoint as an attribute in `games/<game>/client.py`.
4. **Test it.** Add a test in `tests/` that answers with `httpx.MockTransport`.

### Adding another studio

Create a new package such as `blizzard_api` with the same shape as `riot_api`: a `core/` folder with a subclass of `StudioCore[RouteT]`, and a `games/` folder with endpoints, models and a client per game. It depends on `game-studio-client-api` and reuses the HTTP layer unchanged.

## Disclaimer

This project isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games and all associated properties are trademarks or registered trademarks of Riot Games, Inc.

## License

Not chosen yet. This is a task in [ROADMAP.md](ROADMAP.md), phase 6.