# Authentication

Every request needs a Riot API key. Get one from the
[Riot developer portal](https://developer.riotgames.com/).

!!! warning
    Development keys expire after 24 hours. A sudden `403` is usually an
    expired key. Never commit a key to version control.

## Environment variable (recommended)

The client reads `RIOT_API_KEY` when you don't pass a key.

PowerShell:

```powershell
$env:RIOT_API_KEY = "RGAPI-your-key-here"
```

Bash:

```bash
export RIOT_API_KEY="RGAPI-your-key-here"
```

```python
from riot_api_python_wrapper import RiotClient

client = RiotClient()
```

## Passing the key directly

```python
client = RiotClient(api_key="RGAPI-your-key-here")
```

An explicitly passed key wins over the environment variable. If no key is
found, `ConfigurationError` is raised when the client is created, not on the
first request.

The library does not read `.env` files. If you use one, load it in your own
application first.
