# Roadmap

Work from the top down and finish one phase before starting the next. Tick the boxes as you go and commit the updated file together with the work.

## How to use this roadmap

- **One phase at a time.** Each phase has a goal, a task list and a "done when" line. Don't move on until the "done when" is true.
- **Small steps.** Every task should be one commit or a handful of them.
- **Before every commit**, run:

  ```bash
  uv run ruff check .
  uv run pyright
  uv run pytest
  ```

### Working agreements

These are the decisions the code is built on. Keep following them.

- Strict typing with no `Any`.
- At most one dataclass per file in `models/`.
- Absolute imports in the libraries.
- Tests use `httpx.MockTransport` and never call the real API.
- Generic code goes in `game-studio-client-api` and never imports `riot-api`.
- Anything new that Riot sends back gets a model and a test before it gets a demo.

---

## Phase 0: Foundation (done)

- [x] uv workspace with `game-studio-client-api`, `riot-api` and `riot-api-demo`
- [x] Four-layer design: HTTP core, studio core, endpoints, game clients
- [x] `HttpClient` on httpx with an `HttpMethod` enum and an `on_request` hook
- [x] Typed JSON (`JsonValue`) and payload helpers, with no `Any`
- [x] Routing (`Platform`, `Region`) and the Riot error hierarchy
- [x] Endpoints: account-v1, summoner-v4, league-v4, champion-mastery-v4, match-v5
- [x] Interactive demo with a menu and live progress bars
- [x] Tests with `MockTransport`

---

## Phase 1: Reliability (retries and rate limits)

**Goal:** a `429` or a flaky network no longer breaks a script.

- [ ] Add a frozen `RetryPolicy` dataclass in `game-studio-client-api` (max retries, base delay, max delay)
- [ ] Retry `TransportError` and `5xx` responses with exponential backoff and jitter
- [ ] On `429`, wait for `Retry-After` and retry
- [ ] Let `StudioCore` ask the studio core how long to wait (an overridable method), so Riot-specific header handling stays in `RiotCore`
- [ ] Make the sleep function injectable so tests run instantly
- [ ] Optional: a proactive limiter based on Riot's `X-App-Rate-Limit` and `X-App-Rate-Limit-Count` headers
- [ ] Tests: `429` then `200`, `5xx` then `200`, retries exhausted raises the last error, `Retry-After` is honoured
- [ ] Demo: show "waiting 3s (rate limited)" in the progress bar status

**Done when:** a loop of 50 calls with a development key finishes without a `RateLimitError`.

---

## Phase 2: Use it for real

**Goal:** a real consumer shows what the package is missing.

- [ ] Port your ADC + support stats script to use `riot_api`
- [ ] Write down every endpoint or field the script needs that doesn't exist yet
- [ ] Add those as models (one per file) and endpoints, each with a test
- [ ] Remove the script's own HTTP and JSON code

**Done when:** the script no longer imports `requests` or touches raw JSON.

---

## Phase 3: More coverage

**Goal:** the endpoints people reach for first.

- [ ] Data Dragon endpoint, so champion IDs turn into names (static data, no API key)
- [ ] Use champion names in the demo's mastery and match tables
- [ ] match-v5 timeline
- [ ] More league-v4 lookups (by tier and division)
- [ ] Spectator (live game)
- [ ] TFT client in `games/tft/`, with its own endpoints and models
- [ ] Valorant client in `games/valorant/` (needs a separate production key from Riot, so do it last)

**Done when:** every endpoint has a model, a test and, where it makes sense, a demo entry.

---

## Phase 4: Quality gates

**Goal:** mistakes get caught automatically.

- [ ] GitHub Actions workflow that runs `ruff`, `pyright` and `pytest` on every push and pull request
- [ ] `ruff format --check` in CI
- [ ] Test matrix on the oldest and newest Python the package supports
- [ ] Coverage report, with a minimum you pick
- [ ] A `CONTRIBUTING.md` that repeats the working agreements above

**Done when:** a pull request with a failing check can't be merged.

---

## Phase 5: Documentation

**Goal:** someone else can use the package without asking you.

- [ ] README quickstart verified on a clean clone
- [ ] Docstrings on every public class and method
- [ ] MkDocs site generated from the docstrings
- [ ] Pages for the architecture, error handling, routing and "add an endpoint"
- [ ] Examples folder with one short script per use case

**Done when:** a new user goes from install to a first call using only the docs.

---

## Phase 6: Release

**Goal:** the first version on PyPI.

- [ ] Lower `requires-python` in all `pyproject.toml` files, from `>=3.15` to what the code needs (the code was written for 3.12 features)
- [ ] Remove any syntax that needs a newer Python than that, and check with the test matrix from phase 4
- [ ] Check that `riot-api` and `game-studio-client-api` are free on PyPI, and rename if not
- [ ] Choose a license and add `LICENSE`
- [ ] Complete the metadata: authors, classifiers, project URLs, keywords
- [ ] Keep the "not endorsed by Riot Games" disclaimer in the README
- [ ] Set `game-studio-client-api>=0.1.0` as the dependency in `riot-api`
- [ ] Add `CHANGELOG.md` and use semantic versioning (stay on `0.x` while the API can still change)
- [ ] `uv build` both packages, install the wheels in a clean environment and import them
- [ ] Upload to TestPyPI and install from there
- [ ] Set up PyPI Trusted Publishing from GitHub Actions
- [ ] Publish `game-studio-client-api` first, then `riot-api`
- [ ] Tag `v0.1.0` and write the release notes

**Done when:** `pip install riot-api` works on a machine that has never seen this repo.

---

## Phase 7: Later

Ideas for after the first release. None of them are needed for it.

- [ ] Async client (`AsyncHttpClient` and an async `RiotClient`)
- [ ] Optional response caching, for static or rarely changing data
- [ ] Pagination helpers for match history
- [ ] Blizzard as a second studio package (`blizzard_api`), using `game-studio-client-api` as-is
- [ ] Move `game-studio-client-api` into its own repository if other people start contributing to it

---

## Open questions

Write down decisions here as you make them.

- [ ] Final PyPI names for the two packages
- [ ] Minimum supported Python version
- [ ] License
- [ ] Whether TFT and Valorant ship in the first release or later