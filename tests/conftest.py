"""Shared pytest fixures."""

# ==============================================
#                   IMPORTS
# ==============================================

import time

import pytest

# ==============================================
#                   TESTS
# ==============================================

@pytest.fixture(autouse=True)
def sleeps(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """
    Replace time.sleep so retry tests run instantly.

    This runs for every test, so no test can ever really wait. A test that wants
    to check how long the client *would* have waited can ask for ``sleeps`` by
    name and inspect the list.
    """
    recorded: list[float] = []
    monkeypatch.setattr(time,"sleep", recorded.append)
    return recorded