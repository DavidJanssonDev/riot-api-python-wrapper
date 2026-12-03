# Conversation Handoff: Riot API Python Wrapper

This document summarizes the project setup and decisions discussed in
the previous ChatGPT conversation. It is intended to be attached or
pasted into a new conversation so work can continue without repeating
the background.

## Project overview

-   **Project name:** Riot API Python Wrapper
-   **Python requirement:** `>=3.14`
-   **Build backend:** `uv_build`
-   **Package source directory:** `src/`
-   **Dependency and environment manager:** `uv`
-   **Documentation tooling:** MkDocs, Material for MkDocs, and
    mkdocstrings
-   **License:** MIT
-   **Project status:** Work in progress; the public API is not yet
    stable.

The wrapper aims to provide a Python-friendly interface to the Riot
Games API, with typed responses and convenient endpoint access.

### Project goals

-   Typed response models using dataclasses
-   Convenient endpoint access
-   Centralized authentication and HTTP handling
-   Platform and regional routing support
-   Consistent exceptions and response parsing

### Planned API coverage

-   [ ] Account
-   [ ] League of Legends
-   [ ] Teamfight Tactics
-   [ ] VALORANT
-   [ ] Legends of Runeterra
-   [ ] Wild Rift
-   [ ] 2XKO

The package has not yet been published.

## Current `pyproject.toml`

The user shared this configuration:

``` toml
[build-system]
requires = ["uv_build>=0.13.10,<0.14.0"]
build-backend = "uv_build"

[project]
name = "riot-api-python-wrapper"
version = "0.1.0"
description = "A Python-friendly wrapper for the Riot Games API"
readme = "README.md"
authors = [
    { name = "DavidJanssonDev", email = "david.m.jansson@gmail.com" }
]
requires-python = ">=3.14"
dependencies = [
    "httpx>=0.28",
]

[project.scripts]
riot-api-python-wrapper = "riot_api_python_wrapper:main"

[dependency-groups]
dev = [
    "pytest>=8.0",
    "pytest-cov>=6.0",
    "ruff>=0.10",
]

docs = [
    "mkdocs",
    "mkdocs-material",
    "mkdocstrings[python]",
]

[tool-setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]

[tool.ruff]
line-length = 88
target-version = "py314"
```

Important configuration note: - The standard setuptools table spelling
is `[tool.setuptools.packages.find]`, not
`[tool-setuptools.packages.find]`. - However, this project uses
`uv_build`, not setuptools. The setuptools-specific configuration is
likely unnecessary and can be removed unless there is a specific reason
to keep it. - Confirm the package layout and `uv_build` configuration
against the actual source tree before making packaging changes.

## Documentation dependencies and commands

The documentation tools are in the optional `docs` dependency group, not
in the main runtime dependencies. This keeps documentation tooling
separate from the installed package's runtime requirements.

Install/synchronize the documentation group:

``` powershell
uv sync --group docs
```

Run MkDocs commands with the docs group available:

``` powershell
# Check MkDocs version
uv run --group docs mkdocs --version

# Build the documentation
uv run --group docs mkdocs build

# Build and fail if warnings are emitted
uv run --group docs mkdocs build --strict

# Start a local documentation preview server
uv run --group docs mkdocs serve
```

When `mkdocs serve` starts successfully, open:

http://127.0.0.1:8000/

Stop the local server with `Ctrl+C`.

The generated static website is written to the `site/` directory by
default.

### MkDocs troubleshooting already encountered

The user confirmed MkDocs was installed and reported:

``` text
mkdocs, version 1.6.1 from E:\Programming stuff\riot-api-python-wrapper\.venv\Lib\site-packages\mkdocs (Python 3.14)
```

They ran `mkdocs build`, `mkdocs build --strict`, and `mkdocs serve`,
but all failed with:

``` text
ERROR - Config value 'site_name': Required configuration not provided.
Aborted with a configuration error!
```

Cause: MkDocs could not find a valid configuration file containing the
required `site_name`.

Solution: create `mkdocs.yml` in the project root (next to
`pyproject.toml`) with at least:

``` yaml
site_name: Riot API Python Wrapper
```

The earlier command `mkdocs build -- strict` was incorrect because of
the space. The correct strict command is:

``` powershell
uv run --group docs mkdocs build --strict
```

### Suggested initial `mkdocs.yml`

Once the minimum configuration works, this is a reasonable starting
point:

``` yaml
site_name: Riot API Python Wrapper
site_description: A Python-friendly wrapper for the Riot Games API

theme:
  name: material

plugins:
  - search
  - mkdocstrings:
      handlers:
        python:
          paths: [src]

nav:
  - Home: index.md
  - API Reference: api.md
```

This assumes the importable package is located under `src/`. Adjust the
package path and API reference directives to match the actual package
structure.

### Suggested documentation directory

``` text
riot-api-python-wrapper/
├── pyproject.toml
├── uv.lock
├── mkdocs.yml
├── README.md
├── src/
│   └── riot_api_python_wrapper/
│       ├── __init__.py
│       └── ...
├── tests/
└── docs/
    ├── index.md
    └── api.md
```

Example `docs/api.md` content (replace the module path if the actual
package/module differs):

``` markdown
# API Reference

::: riot_api_python_wrapper
```

The `mkdocstrings` Python handler uses the `paths: [src]` setting to
locate the source package. The package must also be importable in the
environment used for the build.

## README content

The README content was updated to explain how to preview and build the
documentation locally. The agreed version is:

``` markdown
# Riot API Wrapper

A Python-friendly wrapper for the Riot Games API,
focused on typed responses and a convenient interface.

## Project Status

Work in progress. The public API is not yet stable.

## Goals

- Typed response models using dataclasses
- Convenient endpoint access
- Centralized authentication and HTTP handling
- Platform and regional routing support
- Consistent exceptions and response parsing

## Supported APIs

- [ ] Account
- [ ] League of Legends
- [ ] Teamfight Tactics
- [ ] VALORANT
- [ ] Legends of Runeterra
- [ ] Wild Rift
- [ ] 2XKO

## Installation

Not yet published.

## Documentation

Documentation is being developed in the `docs/` directory using [MkDocs](https://www.mkdocs.org/) and the [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/) theme.

### View Documentation Locally

To preview the documentation website, run the following command from the project root:

```bash
uv run --group docs mkdocs serve
```

Once the server has started, open the following address in your browser:

<http://127.0.0.1:8000/>

MkDocs automatically rebuilds the documentation when changes are made.

### Build Documentation

To build the documentation into a static website, run:

``` bash
uv run --group docs mkdocs build
```

The generated website will be available in the `site/` directory.

To check for warnings and errors during the build, use:

``` bash
uv run --group docs mkdocs build --strict
```

## License

This project is licensed under the MIT License. See the
[LICENSE](LICENSE) file for details. \`\`\`

## MIT license file

The README refers to a `LICENSE` file in the project root. Make sure
that file exists and contains the full, standard MIT License text,
including the copyright year and copyright holder. Do not leave it empty
or use only the short README sentence as the license file.

## Recommended next steps

1.  Create `mkdocs.yml` in the project root, starting with
    `site_name: Riot API Python Wrapper`.
2.  Run `uv run --group docs mkdocs build` and confirm the basic build
    succeeds.
3.  Add the Material theme and mkdocstrings configuration.
4.  Create `docs/index.md` and `docs/api.md`.
5.  Add API reference directives for the actual modules and public
    objects in the package.
6.  Run `uv run --group docs mkdocs serve` and inspect the site in a
    browser.
7.  Run `uv run --group docs mkdocs build --strict` before committing
    changes.
8.  Ensure a full MIT `LICENSE` file exists.
9.  Consider adding the strict documentation build to GitHub Actions CI
    once the docs build is stable.

## Context for the next conversation

Please continue helping with this existing Python project rather than
starting a new project. The user uses Windows PowerShell, Python 3.14,
and `uv`. Prefer modern Python practices, type hints, and
Pylance-friendly examples. Explain changes step by step and account for
the `src/` package layout. Do not assume the suggested MkDocs
configuration or directory tree exactly matches the current repository
until the user shares the actual files/tree.
