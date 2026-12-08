"""Endpoint groups, one class per Riot API."""

from .account import AccountAPI
from .match import MatchAPI

__all__ = ["AccountAPI", "MatchAPI"]