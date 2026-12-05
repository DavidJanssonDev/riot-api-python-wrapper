# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- `RiotClient`, the main entry point, with API key from an argument or the
  `RIOT_API_KEY` environment variable.
- Account-V1 endpoints: `client.account.by_riot_id(...)` and
  `client.account.by_puuid(...)`, returning a typed `Account` model.
- `Platform` and `Region` routing enums, including the platform-to-region
  mapping and case-insensitive parsing.
- HTTP transport with retries: timeouts, connection failures, 429 (honouring
  `Retry-After`) and 5xx responses are retried with exponential backoff.
- Exception hierarchy rooted at `RiotError`, with one class per documented Riot
  status code and automatic registration for new ones.
- `ResponseFormatError` for successful responses with an unexpected shape.
- Type information (`py.typed`).
- Test suite for the transport layer and the Account endpoints.
- Documentation site built with Zensical.
