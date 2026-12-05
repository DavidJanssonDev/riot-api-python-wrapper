# Contributing

## Setup

You need Python 3.14 or newer and [uv](https://docs.astral.sh/uv/).

```bash
git clone <repository-url>
cd riot-api-python-wrapper
uv sync --group dev --group docs
```

## Everyday commands

```bash
uv run pytest                          # run the tests
uv run ruff check                      # lint
uv run --group docs zensical serve     # preview the docs
uv run --group docs zensical build     # build the docs
```

Tests never touch the network. They use a fake Riot built on httpx's
`MockTransport`, so no API key is needed to run them.

To try the library against the real API, set `RIOT_API_KEY` in your shell and
run a throwaway script. Name it `scratch_*.py`; those files are git-ignored.
Never commit an API key.

## Project layout

```text
src/riot_api_python_wrapper/
├── client.py        RiotClient, the public entry point
├── config.py        Settings (key, timeout, retries)
├── exceptions.py    Exception hierarchy
├── routing.py       Platform and Region enums
├── transport/       HTTP requests, retries, error mapping
├── endpoints/       One class per Riot API (account, ...)
└── models/          Typed response dataclasses
```

See the Architecture page in the docs for how a request flows through these.

## Adding an endpoint

1. Add the response dataclass to `models/` with a `from_api` method that raises
   `ResponseFormatError` for unexpected data.
2. Add the endpoint class to `endpoints/`. It receives an `HTTPClient`,
   percent-encodes user-supplied path segments, and picks the right route.
3. Expose it as an attribute of `RiotClient`.
4. Add tests with a fake Riot, then update `docs/development/api-inventory.md`
   and the `CHANGELOG.md`.

## Supporting a new Riot status code

Subclass `RiotClientError` (4xx) or `RiotServerError` (5xx) in
`exceptions.py` and set `STATUS_CODE`. It registers itself automatically.

## Style

- Type hints everywhere; the package ships `py.typed`.
- Run `uv run ruff check` before committing.
- Add an entry under "Unreleased" in `CHANGELOG.md` for user-visible changes.
