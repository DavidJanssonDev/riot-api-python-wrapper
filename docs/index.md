# Riot API Python Wrapper

A Python-frendly wrapper for the Riot Games API, focused on typed responses
and a convenient interface.

```python
from riot_api_python_wrapper import Platform, RiotClient

with RiotClient() as client:
    account = client.account.by_riot_id("Hide on bush", "KR1", route=Platform.KR)
    print(account.riot_id)
```

## What it deos for you

- **Typed results.** Responses are dataclasses, not dictionaries.
- **Routing handled.** Pass the platform a player plays on; the library works
  out the regional host when an endpoint needs one.
- **Consistent errors.** Every failure is a subclass of `RiotError`, with one
  class per Riot status code.
- **Retries built in.** Timeouts, rate limits and Riot-side errors are retried
  with backoff.

!!! note
    The project is a work i nprogress and the public API is not yet stable

Start with [Installation](getting-started/installation.md).
