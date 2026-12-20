from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_FILE = Path(__file__).parents[2] / "streamlit_app.py"


def test_app_opens_with_a_title():
    app = AppTest.from_file(APP_FILE).run()

    assert not app.exception
    assert len(app.title) == 1


def test_app_says_what_is_real_and_what_is_not_yet():
    app = AppTest.from_file(APP_FILE).run()

    notices = " ".join(notice.value for notice in app.info)
    assert "הדגמים, המודעות וסימון הנזק בתמונות כאן אמיתיים" in notices
    assert "החיפוש וההמלצה עוד לא" in notices


def test_damage_model_is_loaded_when_the_app_opens(monkeypatch):
    # כך הקונה הראשון לא מחכה להורדה של המודל כשהוא לוחץ "נתח את המודעה".
    from src.ui import startup

    loads = []
    monkeypatch.setattr(startup, "load_classifier", lambda token: loads.append(token) or "model")

    app = AppTest.from_file(APP_FILE).run()

    assert not app.exception
    assert len(loads) == 1


def test_failed_model_load_is_not_retried_on_every_click(monkeypatch):
    from src.ui import startup

    loads = []

    def failing_load(token):
        loads.append(token)
        raise OSError("אין חיבור")

    monkeypatch.setattr(startup, "load_classifier", failing_load)
    app = AppTest.from_file(APP_FILE).run()
    app.text_area(key="text").input("רכב משפחתי").run()
    app.button(key="continue_from_preferences").click().run()

    assert not app.exception
    assert len(loads) == 1
