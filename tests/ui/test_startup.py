"""טעינת מסווג הנזק כשהאפליקציה עולה."""

import pytest

from src.ui import startup


@pytest.fixture(autouse=True)
def fresh_cache():
    startup.load_app_classifier.clear()
    yield
    startup.load_app_classifier.clear()


def test_classifier_that_fails_to_load_gives_none(monkeypatch):
    def broken_load(token):
        raise OSError("אין חיבור")

    monkeypatch.setattr(startup, "load_classifier", broken_load)

    assert startup.load_app_classifier() is None


def test_classifier_is_loaded_once(monkeypatch):
    calls = []

    def counting_load(token):
        calls.append(token)
        return object()

    monkeypatch.setattr(startup, "load_classifier", counting_load)
    first = startup.load_app_classifier()

    assert startup.load_app_classifier() is first
    assert len(calls) == 1


def test_token_comes_from_the_environment_first(monkeypatch):
    monkeypatch.setenv("HF_TOKEN", "test-token")

    assert startup._hf_token() == "test-token"
