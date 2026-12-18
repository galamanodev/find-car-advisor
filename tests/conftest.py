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


class SampleClassifier:
    """תחליף למסווג הנזק בבדיקות המסכים: תמונה שבשם שלה יש broken או crushed פגועה.

    כמו המסווג האמיתי, קובץ שלא קיים הוא תמונה שאי אפשר לקרוא.
    """

    threshold = 0.5
    model_id = "sample"

    def damage_probability(self, image):
        from src.image_analysis.classifier import UnreadableImageError

        if not image.exists():
            raise UnreadableImageError(image)
        return 0.9 if any(word in image.name for word in ("broken", "crushed")) else 0.1

    def save_heatmap(self, image, target):
        from PIL import Image

        Image.new("RGB", (8, 8), "red").save(target)


@pytest.fixture(autouse=True)
def sample_classifier(monkeypatch, tmp_path):
    """המסכים משתמשים בתחליף, ולא מורידים את המודל האמיתי. מפות החום נשמרות בתיקייה זמנית."""
    from src.ui import startup

    monkeypatch.setattr(startup, "load_classifier", lambda token: SampleClassifier())
    startup.cached_classifier.clear()
    monkeypatch.setattr("src.ui.listings.load_app_classifier", lambda: SampleClassifier())
    monkeypatch.setattr("src.ui.listings.HEATMAP_DIR", tmp_path / "heatmaps")
