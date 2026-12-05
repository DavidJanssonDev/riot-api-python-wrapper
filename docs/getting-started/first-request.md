# Your first request

Look up an account by Riot ID (the `Name#TAG` shown in game):

```python
from riot_api_python_wrapper import NotFoundError, Platform, RiotClient

with RiotClient() as client:
    try:
        account = client.account.by_riot_id("Hide on bush", "KR1", route=Platform.KR)
    except NotFoundError:
        print("No such player")
    else:
        print(account.puuid)
        print(account.riot_id)  # "Hide on bush#KR1"
```

Use the `with` block so connections are released when you are done.

## Routes

`route` says which Riot server answers. Pass the `Platform` the player plays on
(for example `Platform.EUW1`) or a `Region` (for example `Region.EUROPE`).
Account data is identical on every region, so this only chooses the server.

## Handling errors

All errors derive from `RiotError`:

| Exception | Meaning |
| --- | --- |
| `NotFoundError` | The thing you asked for does not exist (404) |
| `UnauthorizedError`, `ForbiddenError` | Missing, unknown or expired key (401, 403) |
| `RateLimitError` | Too many requests (429); has `retry_after` |
| `RiotServerError` | Riot-side failure (5xx) |
| `RiotTimeoutError`, `RiotConnectionError` | No response was received |
| `ResponseFormatError` | Riot answered successfully but unexpectedly |

Timeouts, 429s and 5xx responses are retried automatically before the error
reaches you.
