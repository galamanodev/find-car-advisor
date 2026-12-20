"""הגדרות שחלות על כל הבדיקות."""

import socket

import pytest

from src.data_loading.loader import SAMPLE_DATA_DIR
from src.ui import startup

# התיקייה שהאפליקציה טוענת כשמריצים אותה באמת, לפני שהבדיקות מחליפות אותה.
APP_DATA_DIR = startup.DATA_DIR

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


@pytest.fixture
def app_data_dir():
    return APP_DATA_DIR


@pytest.fixture(autouse=True)
def use_sample_data(monkeypatch, tmp_path):
    """האפליקציה בבדיקות טוענת את נתוני הדוגמה, ובונה לתיקייה זמנית."""
    monkeypatch.setattr(startup, "DATA_DIR", SAMPLE_DATA_DIR)
    monkeypatch.setattr(startup, "BUILD_DIR", tmp_path / "app-build")
    startup.load_app_data.clear()
