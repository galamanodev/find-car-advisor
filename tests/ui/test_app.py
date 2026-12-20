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
    assert "הדגמים והמודעות כאן אמיתיים" in notices
    assert "החיפוש, ניתוח התמונות וההמלצה עוד לא" in notices
