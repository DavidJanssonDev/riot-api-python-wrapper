# Architecture

## Layers

| Layer | Module | Responsibility |
| --- | --- | --- |
| Entry point | `client.py` | `RiotClient`: builds the pieces and exposes endpoint groups |
| Endpoints | `endpoints/` | What to ask: paths, parameters, which route |
| Models | `models/` | What comes back: typed dataclasses and JSON parsing |
| Transport | `transport/` | How to ask: URLs, key header, retries, error mapping |
| Routing | `routing.py` | `Platform` and `Region` enums and the mapping between them |
| Config | `config.py` | Immutable settings: key, timeout, retries |
| Errors | `exceptions.py` | The exception hierarchy |

Dependencies point downward only: endpoints use transport and models, transport
uses config, routing and exceptions. Nothing below the entry point knows about
`RiotClient`.

## A request, step by step

1. `client.account.by_riot_id(...)` validates and percent-encodes its arguments.
2. The endpoint picks a route (for Account: the platform's region, with SEA
   mapped to ASIA, which Account-V1 requires).
3. `HTTPClient.get` builds `https://<route>.api.riotgames.com/<path>` and sends
   it with the `X-Riot-Token` header.
4. On success the JSON goes to the model's `from_api`, which raises
   `ResponseFormatError` if the shape is wrong.
5. On failure the status code becomes the most specific exception class.

## Retry policy

| Situation | Behaviour |
| --- | --- |
| Timeout or connection failure | Retried with exponential backoff |
| 429 | Retried after `Retry-After` seconds (or backoff if absent) |
| 5xx | Retried with exponential backoff |
| Any other 4xx | Raised immediately |
| 429 asking for more than 60 s | Raised immediately |

Retries stop after `max_retries` (default 3). Backoff doubles from 0.5 s.

## Design decisions

- **httpx errors are wrapped**, so users never import httpx and the transport
  can change without breaking `except` clauses.
- **Status codes register themselves.** A new exception class with a
  `STATUS_CODE` is picked up automatically.
- **Config is immutable** and the key is hidden from its text representation.
- **The library does not read `.env` files**; that belongs to the application.
- **Sync only for now.** The transport is kept separate from the endpoints so an
  async client can be added later.
