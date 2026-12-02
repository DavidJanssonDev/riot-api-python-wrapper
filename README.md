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

[http://127.0.0.1:8000/](http://127.0.0.1:8000/)

MkDocs automatically rebuilds the documentation when changes are made.

### Build Documentation

To build the documentation into a static website, run:

```bash
uv run --group docs mkdocs build
```

The generated website will be available in the `site/` directory.

To check for warnings and errors during the build, use:

```bash
uv run --group docs mkdocs build --strict
```

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.