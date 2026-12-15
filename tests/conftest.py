"""הגדרות שחלות על כל הבדיקות."""

import socket

import pytest

LOCAL_HOSTS = {"127.0.0.1", "::1", "localhost"}


class NetworkBlockedError(RuntimeError):
    """בדיקה ניסתה לפנות לאינטרנט."""


@pytest.fixture(autouse=True)
def block_network(monkeypatch):
    """הבדיקות רצות בלי אינטרנט: כל חיבור החוצה נכשל. חיבור בתוך המחשב מותר."""
    real_connect = socket.socket.connect

    def local_only_connect(self, address):
        if isinstance(address, tuple) and address[0] not in LOCAL_HOSTS:
            raise NetworkBlockedError(f"בדיקה ניסתה לפנות לאינטרנט: {address}")
        return real_connect(self, address)

    monkeypatch.setattr(socket.socket, "connect", local_only_connect)
